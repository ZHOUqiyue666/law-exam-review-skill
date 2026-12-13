#!/usr/bin/env python3
"""Zero-dependency multi-format legal study material extractor and signal analyzer.

Supports PPTX (true slide playback order, tables, notes, comments, emphasis),
DOCX (headings, Markdown tables, highlights/colors/underline, footnotes, endnotes, comments),
optional headless LibreOffice conversion for legacy .doc/.ppt, TXT/MD (UTF-8/GB18030/Big5),
Chinese numeral statute normalization + contextual bare-article resolution, and vision fallback.

Standard library only (Python 3.9+).
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# XML Namespaces
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".heic"}
TEXT_EXTS = {".txt", ".md", ".markdown", ".rst", ".csv"}
SUPPORTED_EXTS = {".pptx", ".ppt", ".docx", ".doc", ".pdf"} | TEXT_EXTS | IMAGE_EXTS

ROLE_ORDER = {"past_exam": 0, "slides": 1, "textbook": 2, "notes": 3}

# ZIP / XML Security Caps (ZIP Bomb & XXE/Entity Defense)
MAX_ZIP_XML_BYTES = 10 * 1024 * 1024
MAX_ZIP_TOTAL_BYTES = 100 * 1024 * 1024
MAX_ZIP_ENTRIES = 4000
FORBIDDEN_XML_RE = re.compile(rb"<!(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)

# PII Detection Patterns (Chinese ID card, phone, email, labeled student/exam/staff ID)
PII_ID_CARD_RE = re.compile(
    r"(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)"
)
PII_PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
PII_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PII_STUDENT_ID_RE = re.compile(r"(学号|考号|准考证号|工号)(\s*[:：]?\s*)([A-Za-z0-9]{6,18})")

ACCENT_SCHEME_COLORS = {
    "accent1",
    "accent2",
    "accent3",
    "accent4",
    "accent5",
    "accent6",
    "hlink",
    "folhlink",
}

# Role classification keyword patterns
PAST_EXAM_KEYWORDS = re.compile(
    r"(真题|试卷|考题|往年|历年|模拟卷|期末题|期中|考卷|exam|quiz|test|paper)",
    re.IGNORECASE,
)
SLIDES_KEYWORDS = re.compile(
    r"(课件|ppt|slide|lecture|第[一二三四五六七八九十百0-9]+讲)",
    re.IGNORECASE,
)
TEXTBOOK_KEYWORDS = re.compile(
    r"(教材|教科书|课本|法典|条文汇编|textbook|book)",
    re.IGNORECASE,
)
NOTES_KEYWORDS = re.compile(
    r"(笔记|板书|重点|汇总|大纲|复习|讲义|note|summary|outline)",
    re.IGNORECASE,
)

# Emphasis cue keywords commonly used by Chinese law professors
EMPHASIS_CUE_RE = re.compile(
    r"(重点|必考|掌握|熟悉|难点|易错|易混|区分|辨析|案例|真题|简答|论述|名词解释|★|⭐|考频|注意)"
)

# Statutory citation & exam signal regexes
LAW_NAME_RE = re.compile(r"《[^》\n]{2,30}》")
FULL_STATUTE_RE = re.compile(
    r"《[^》\n]{2,30}》\s*第[一二三四五六七八九十百千零〇两0-9]+条"
    r"(?:之[一二三四五六七八九十0-9]+)?"
    r"(?:第[一二三四五六七八九十0-9]+款)?(?:第[一二三四五六七八九十0-9]+项)?"
)
BARE_ARTICLE_RE = re.compile(
    r"(?<!》)第[一二三四五六七八九十百千零〇两0-9]+条"
    r"(?:之[一二三四五六七八九十0-9]+)?"
    r"(?:第[一二三四五六七八九十0-9]+款)?(?:第[一二三四五六七八九十0-9]+项)?"
)
STATUTE_TOKEN_RE = re.compile(
    r"《[^》\n]{2,30}》\s*第[一二三四五六七八九十百千零〇两0-9]+条"
    r"(?:之[一二三四五六七八九十0-9]+)?"
    r"(?:第[一二三四五六七八九十0-9]+款)?(?:第[一二三四五六七八九十0-9]+项)?"
    r"|(?<!》)第[一二三四五六七八九十百千零〇两0-9]+条"
    r"(?:之[一二三四五六七八九十0-9]+)?"
    r"(?:第[一二三四五六七八九十0-9]+款)?(?:第[一二三四五六七八九十0-9]+项)?"
    r"|《[^》\n]{2,30}》"
)
EXAM_YEAR_RE = re.compile(r"(?<!\d)(20[0-3][0-9])(?!\d)")

QUESTION_TYPE_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("名词解释", re.compile(r"名词解释题?")),
    ("不定项选择题", re.compile(r"不定项(?:选择题?)?")),
    ("多选题", re.compile(r"多项?选择题?")),
    ("单选题", re.compile(r"单项?选择题?")),
    ("判断题", re.compile(r"判断题?")),
    ("填空题", re.compile(r"填空题?")),
    ("辨析题", re.compile(r"辨析题?")),
    ("法条分析题", re.compile(r"法条分析题?")),
    ("简答题", re.compile(r"简答题?")),
    ("论述题", re.compile(r"论述题?")),
    ("案例分析题", re.compile(r"案例(?:分析)?题?")),
]
POINT_HINT_RE = re.compile(r"(?:每[小]?题\s*\d+\s*分|共\s*\d+\s*分|\d+\s*分/题)")

_CN_DIGITS = {
    "零": 0,
    "〇": 0,
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}
_CN_UNITS = {"十": 10, "百": 100, "千": 1000}


def _cn_num_to_int(token: str) -> Optional[int]:
    """Convert Arabic or Chinese numeral (up to thousands) to integer."""
    cleaned = token.strip()
    if not cleaned:
        return None
    if cleaned.isdigit():
        return int(cleaned)

    total = 0
    current = 0
    seen = False
    for ch in cleaned:
        if ch in _CN_DIGITS:
            current = _CN_DIGITS[ch]
            seen = True
        elif ch in _CN_UNITS:
            unit = _CN_UNITS[ch]
            seen = True
            if current == 0:
                current = 1
            total += current * unit
            current = 0
        else:
            return None
    if not seen:
        return None
    return total + current


def normalize_statute_citation(citation: str) -> str:
    """Normalize whitespace and convert Chinese numeral article/paragraph/item numbers to Arabic digits."""
    compact = re.sub(r"\s+", "", citation.strip())

    def _repl(match: re.Match[str]) -> str:
        prefix, num_tok, suffix = match.group(1), match.group(2), match.group(3)
        parsed = _cn_num_to_int(num_tok)
        if parsed is None:
            return match.group(0)
        return f"{prefix}{parsed}{suffix}"

    return re.sub(
        r"(第|之)([一二三四五六七八九十百千零〇两0-9]+)(条|款|项|(?=[第款项]|$))",
        _repl,
        compact,
    )


def extract_normalized_statutes(text: str) -> Tuple[List[str], List[str], List[str]]:
    """Extract normalized full citations, contextual bare-article inferences, and remaining bare articles."""
    full_citations: List[str] = []
    inferred_citations: List[str] = []
    unresolved_bare: List[str] = []

    blocks = re.split(r"\n\s*\n", text)
    heading_law: Optional[str] = None

    for block in blocks:
        block_stripped = block.strip()
        if not block_stripped:
            continue
        is_heading = bool(re.match(r"^(?:#{1,6}\s+|\[Slide\s+\d+\])", block_stripped))
        active_law: Optional[str] = heading_law

        for m in STATUTE_TOKEN_RE.finditer(block_stripped):
            tok = m.group(0)
            if tok.startswith("《"):
                law_m = LAW_NAME_RE.search(tok)
                if law_m:
                    active_law = law_m.group(0)
                if FULL_STATUTE_RE.fullmatch(tok):
                    full_citations.append(normalize_statute_citation(tok))
            else:
                norm_bare = normalize_statute_citation(tok)
                if active_law:
                    inferred_citations.append(f"{active_law}{norm_bare}")
                else:
                    unresolved_bare.append(norm_bare)

        if is_heading:
            laws_in_heading = LAW_NAME_RE.findall(block_stripped)
            heading_law = laws_in_heading[-1] if laws_in_heading else None
        elif LAW_NAME_RE.search(block_stripped):
            # Update gentle fallback only if heading did not already scope it
            pass

    return full_citations, inferred_citations, unresolved_bare


def _tag(ns: str, local: str) -> str:
    return f"{{{ns}}}{local}"


def _is_hidden_or_lock(path: Path, root: Optional[Path] = None) -> bool:
    """Ignore Office lock files (~$...) and hidden components starting with '.'."""
    name = path.name
    if name.startswith("~$"):
        return True
    try:
        parts = path.relative_to(root).parts if root else (path.name,)
    except ValueError:
        parts = (path.name,)
    return any(part.startswith(".") and part not in {".", ".."} for part in parts)


def classify_role(path: Path, explicit_role: Optional[str] = None) -> str:
    """Classify a file's pedagogical role."""
    if explicit_role:
        return explicit_role

    probe = f"{path.parent.name}/{path.name}"
    ext = path.suffix.lower()

    if PAST_EXAM_KEYWORDS.search(probe):
        return "past_exam"
    if SLIDES_KEYWORDS.search(probe):
        return "slides"
    if TEXTBOOK_KEYWORDS.search(probe):
        return "textbook"
    if NOTES_KEYWORDS.search(probe):
        # A PPTX named "复习重点.pptx" is still slides unless explicitly noted;
        # keep PDFs/DOCX/MD/images with notes keywords as notes.
        if ext in {".pptx", ".ppt"}:
            return "slides"
        return "notes"

    if ext in {".pptx", ".ppt"}:
        return "slides"
    if ext == ".pdf":
        return "textbook"
    return "notes"


def _is_accent_rgb(hex_val: Optional[str]) -> bool:
    """Return True if 6-hex RGB color is visibly chromatic (not black/white/gray)."""
    if not hex_val:
        return False
    cleaned = hex_val.strip().lstrip("#")
    if len(cleaned) != 6:
        return False
    try:
        r = int(cleaned[0:2], 16)
        g = int(cleaned[2:4], 16)
        b = int(cleaned[4:6], 16)
    except ValueError:
        return False
    return (max(r, g, b) - min(r, g, b)) >= 40


def _drawingml_rpr_is_emphasized(rpr: Optional[ET.Element]) -> bool:
    """Return True if DrawingML a:rPr applies bold, underline, highlight, or accent color."""
    if rpr is None:
        return False
    b_attr = (rpr.attrib.get("b") or "").lower()
    if b_attr in {"1", "true"}:
        return True
    u_attr = (rpr.attrib.get("u") or "").lower()
    if u_attr and u_attr != "none":
        return True
    if rpr.find(_tag(A_NS, "highlight")) is not None:
        return True
    solid_fill = rpr.find(_tag(A_NS, "solidFill"))
    if solid_fill is not None:
        srgb = solid_fill.find(_tag(A_NS, "srgbClr"))
        if srgb is not None and _is_accent_rgb(srgb.attrib.get("val")):
            return True
        scheme = solid_fill.find(_tag(A_NS, "schemeClr"))
        if scheme is not None and (scheme.attrib.get("val") or "").lower() in ACCENT_SCHEME_COLORS:
            return True
    return False


def _extract_a_paragraphs(root: ET.Element) -> Tuple[List[str], List[str]]:
    """Extract paragraphs and emphasized (bold/underline/highlight/colored) snippets from DrawingML XML."""
    paragraphs: List[str] = []
    emphasized: List[str] = []

    for p_el in root.iter(_tag(A_NS, "p")):
        chunks: List[str] = []
        p_emph: List[str] = []
        for child in p_el:
            if child.tag in {_tag(A_NS, "r"), _tag(A_NS, "fld")}:
                t_el = child.find(_tag(A_NS, "t"))
                txt = t_el.text if (t_el is not None and t_el.text) else ""
                if not txt:
                    continue
                chunks.append(txt)

                rpr = child.find(_tag(A_NS, "rPr"))
                if _drawingml_rpr_is_emphasized(rpr) and txt.strip():
                    p_emph.append(txt.strip())
            elif child.tag == _tag(A_NS, "br"):
                chunks.append("\n")

        line = "".join(chunks).strip()
        if line:
            paragraphs.append(line)
        if p_emph:
            joined = " ".join(p_emph).strip()
            if joined and joined not in emphasized:
                emphasized.append(joined)

    return paragraphs, emphasized


def _pptx_table_markdown(tbl_el: ET.Element) -> Tuple[str, List[str]]:
    """Convert a DrawingML a:tbl element into a Markdown table and extract emphasized terms."""
    rows: List[List[str]] = []
    emph_terms: List[str] = []
    for tr in tbl_el.findall(_tag(A_NS, "tr")):
        cells: List[str] = []
        for tc in tr.findall(_tag(A_NS, "tc")):
            cell_paras, cell_emph = _extract_a_paragraphs(tc)
            for item in cell_emph:
                if item not in emph_terms:
                    emph_terms.append(item)
            cell_text = " / ".join(cell_paras).replace("|", "\\|").replace("\n", " ")
            cells.append(cell_text)
        if cells:
            rows.append(cells)

    if not rows:
        return "", emph_terms
    col_count = max(len(r) for r in rows)
    normalized_rows = [r + [""] * (col_count - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(normalized_rows[0]) + " |",
        "| " + " | ".join(["---"] * col_count) + " |",
    ]
    for row in normalized_rows[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines), emph_terms


def _extract_slide_sp_tree(sp_tree: ET.Element) -> Tuple[List[str], List[str], int]:
    """Recursively extract shapes, nested groups, and Markdown tables from a slide spTree."""
    paragraphs: List[str] = []
    emphasized: List[str] = []
    table_count = 0

    for child in sp_tree:
        if child.tag == _tag(P_NS, "sp"):
            p_list, e_list = _extract_a_paragraphs(child)
            paragraphs.extend(p_list)
            for item in e_list:
                if item not in emphasized:
                    emphasized.append(item)
        elif child.tag == _tag(P_NS, "grpSp"):
            g_paras, g_emph, g_tables = _extract_slide_sp_tree(child)
            paragraphs.extend(g_paras)
            table_count += g_tables
            for item in g_emph:
                if item not in emphasized:
                    emphasized.append(item)
        elif child.tag == _tag(P_NS, "graphicFrame"):
            tbls = child.findall(f".//{_tag(A_NS, 'tbl')}")
            if tbls:
                for tbl in tbls:
                    md_tbl, t_emph = _pptx_table_markdown(tbl)
                    if md_tbl:
                        table_count += 1
                        paragraphs.append(md_tbl)
                    for item in t_emph:
                        if item not in emphasized:
                            emphasized.append(item)
            else:
                p_list, e_list = _extract_a_paragraphs(child)
                paragraphs.extend(p_list)
                for item in e_list:
                    if item not in emphasized:
                        emphasized.append(item)

    return paragraphs, emphasized, table_count


def _check_zip_safety(zf: zipfile.ZipFile) -> None:
    """Reject ZIP archives exceeding entry-count or uncompressed-size limits (ZIP bomb guard)."""
    infos = zf.infolist()
    if len(infos) > MAX_ZIP_ENTRIES:
        raise ValueError(
            f"ZIP 安全拦截：压缩包条目数 ({len(infos)}) 超过安全上限 {MAX_ZIP_ENTRIES}"
        )
    total_size = sum(max(0, info.file_size) for info in infos)
    if total_size > MAX_ZIP_TOTAL_BYTES:
        raise ValueError(
            f"ZIP 安全拦截：压缩包解压总体积超过 {MAX_ZIP_TOTAL_BYTES // (1024 * 1024)}MB 安全限制"
        )


def _safe_read_xml(zf: zipfile.ZipFile, member: str) -> ET.Element:
    """Safely read and parse an XML entry with per-file size cap and XXE DOCTYPE/ENTITY guard."""
    info = zf.getinfo(member)
    if info.file_size > MAX_ZIP_XML_BYTES:
        raise ValueError(
            f"XML 安全拦截：{member} 申报体积 ({info.file_size}B) 超过 {MAX_ZIP_XML_BYTES // (1024 * 1024)}MB 限制"
        )
    with zf.open(info, "r") as fp:
        raw = fp.read(MAX_ZIP_XML_BYTES + 1)
    if len(raw) > MAX_ZIP_XML_BYTES:
        raise ValueError(
            f"XML 安全拦截：{member} 实际解压体积超过 {MAX_ZIP_XML_BYTES // (1024 * 1024)}MB 限制"
        )
    if FORBIDDEN_XML_RE.search(raw):
        raise ValueError(f"XML 安全拦截：{member} 包含禁止的 DOCTYPE/ENTITY 声明")
    return ET.fromstring(raw)


def scan_and_redact_pii(text: str, redact: bool = False) -> Tuple[str, Dict[str, int]]:
    """Detect (and optionally mask) Chinese ID cards, mobile phones, emails, and student/exam IDs."""
    counts: Dict[str, int] = {
        "id_card": len(PII_ID_CARD_RE.findall(text)),
        "phone": len(PII_PHONE_RE.findall(text)),
        "email": len(PII_EMAIL_RE.findall(text)),
        "student_id": len(PII_STUDENT_ID_RE.findall(text)),
    }
    if not redact:
        return text, counts
    cleaned = PII_ID_CARD_RE.sub("[已脱敏身份证]", text)
    cleaned = PII_PHONE_RE.sub("[已脱敏手机号]", cleaned)
    cleaned = PII_EMAIL_RE.sub("[已脱敏邮箱]", cleaned)
    cleaned = PII_STUDENT_ID_RE.sub(r"\1\2[已脱敏]", cleaned)
    return cleaned, counts


def apply_pii_scan(records: List[Dict[str, Any]], redact: bool = False) -> Dict[str, Any]:
    """Scan all extracted records for PII and mask sensitive tokens across fields if redact=True."""
    total_counts: Dict[str, int] = {"id_card": 0, "phone": 0, "email": 0, "student_id": 0}
    files_with_pii: List[str] = []

    for rec in records:
        txt = rec.get("text", "")
        new_txt, counts = scan_and_redact_pii(txt, redact=redact)
        hits = sum(counts.values())
        for k, v in counts.items():
            total_counts[k] += v
        if hits > 0:
            files_with_pii.append(rec.get("file_name", ""))
        if redact and hits > 0:
            rec["text"] = new_txt
            rec["char_count"] = len(new_txt)
            for list_key in ("cue_lines", "emphasis_highlights", "footnotes", "endnotes", "comments"):
                if isinstance(rec.get(list_key), list):
                    rec[list_key] = [
                        scan_and_redact_pii(item, redact=True)[0] if isinstance(item, str) else item
                        for item in rec[list_key]
                    ]
            if isinstance(rec.get("slides"), list):
                for sl in rec["slides"]:
                    if isinstance(sl, dict):
                        for sk in ("paragraphs", "notes", "comments"):
                            if isinstance(sl.get(sk), list):
                                sl[sk] = [
                                    scan_and_redact_pii(it, redact=True)[0] if isinstance(it, str) else it
                                    for it in sl[sk]
                                ]

    return {
        "total_hits": sum(total_counts.values()),
        "redacted": bool(redact),
        "counts": total_counts,
        "files_with_pii": files_with_pii,
    }


def _resolve_ppt_slide_order(zf: zipfile.ZipFile, namelist_set: Set[str]) -> List[Tuple[int, str]]:
    """Resolve true slide playback order via ppt/presentation.xml p:sldIdLst; fallback to numeric slideN.xml."""
    slide_re = re.compile(r"^ppt/slides/slide(\d+)\.xml$")
    if "ppt/presentation.xml" in namelist_set and "ppt/_rels/presentation.xml.rels" in namelist_set:
        try:
            pres_root = _safe_read_xml(zf, "ppt/presentation.xml")
            rels_root = _safe_read_xml(zf, "ppt/_rels/presentation.xml.rels")
            rid_to_path: Dict[str, str] = {}
            for rel in rels_root.iter():
                if rel.tag.endswith("Relationship"):
                    rid = rel.attrib.get("Id", "")
                    target = rel.attrib.get("Target", "")
                    if not rid or not target:
                        continue
                    if target.startswith("/"):
                        norm = target.lstrip("/")
                    else:
                        norm = posixpath.normpath(posixpath.join("ppt", target))
                    rid_to_path[rid] = norm

            ordered_paths: List[str] = []
            sld_id_lst = pres_root.find(_tag(P_NS, "sldIdLst"))
            if sld_id_lst is not None:
                for sld_id in sld_id_lst.findall(_tag(P_NS, "sldId")):
                    rid = sld_id.attrib.get(_tag(R_NS, "id"), "")
                    zip_path = rid_to_path.get(rid, "")
                    if zip_path in namelist_set and slide_re.match(zip_path) and zip_path not in ordered_paths:
                        ordered_paths.append(zip_path)

            if ordered_paths:
                return [(idx + 1, p) for idx, p in enumerate(ordered_paths)]
        except ET.ParseError:
            pass

    fallback_entries: List[Tuple[int, str]] = []
    for name in namelist_set:
        m = slide_re.match(name)
        if m:
            fallback_entries.append((int(m.group(1)), name))
    fallback_entries.sort(key=lambda item: item[0])
    return fallback_entries


def _resolve_slide_rel_targets(
    zf: zipfile.ZipFile, slide_xml_path: str, namelist_set: Set[str]
) -> Tuple[Optional[str], List[str]]:
    """Resolve speaker notes XML path and comment XML paths for a given slide XML path."""
    slide_base = posixpath.basename(slide_xml_path)
    rels_path = f"ppt/slides/_rels/{slide_base}.rels"
    notes_path: Optional[str] = None
    comment_paths: List[str] = []

    if rels_path in namelist_set:
        try:
            rels_root = _safe_read_xml(zf, rels_path)
            for rel in rels_root.iter():
                if rel.tag.endswith("Relationship"):
                    target = rel.attrib.get("Target", "")
                    rel_type = rel.attrib.get("Type", "")
                    if not target.endswith(".xml"):
                        continue
                    normalized = (
                        target.lstrip("/")
                        if target.startswith("/")
                        else posixpath.normpath(posixpath.join("ppt/slides", target))
                    )
                    if normalized not in namelist_set:
                        continue
                    if ("notesSlide" in target or "notesSlide" in rel_type) and notes_path is None:
                        notes_path = normalized
                    elif "comment" in target.lower() or "comment" in rel_type.lower():
                        if normalized not in comment_paths:
                            comment_paths.append(normalized)
        except ET.ParseError:
            pass

    if notes_path is None:
        m = re.match(r"slide(\d+)\.xml$", slide_base)
        if m:
            fallback = f"ppt/notesSlides/notesSlide{int(m.group(1))}.xml"
            if fallback in namelist_set:
                notes_path = fallback

    return notes_path, comment_paths


def extract_pptx(path: Path) -> Dict[str, Any]:
    """Extract slides in playback order, tables, speaker notes, comments, emphasis, and cues from PPTX."""
    slides_output: List[Dict[str, Any]] = []
    full_text_parts: List[str] = []
    emphasis_highlights: List[str] = []
    cue_lines: List[str] = []
    total_tables = 0

    with zipfile.ZipFile(path, "r") as zf:
        _check_zip_safety(zf)
        namelist_set = set(zf.namelist())
        slide_entries = _resolve_ppt_slide_order(zf, namelist_set)

        for slide_num, slide_xml_path in slide_entries:
            slide_root = _safe_read_xml(zf, slide_xml_path)
            csld = slide_root.find(_tag(P_NS, "cSld"))
            sp_tree = csld.find(_tag(P_NS, "spTree")) if csld is not None else None
            if sp_tree is not None:
                paras, emph, slide_tables = _extract_slide_sp_tree(sp_tree)
                total_tables += slide_tables
            else:
                paras, emph = _extract_a_paragraphs(slide_root)

            notes_paras: List[str] = []
            comments_paras: List[str] = []
            notes_xml_path, comment_paths = _resolve_slide_rel_targets(zf, slide_xml_path, namelist_set)
            if notes_xml_path:
                notes_root = _safe_read_xml(zf, notes_xml_path)
                raw_notes, notes_emph = _extract_a_paragraphs(notes_root)
                # Filter out standalone slide number strings commonly stored in notes placeholders
                notes_paras = [
                    p for p in raw_notes if not (p.isdigit() and p == str(slide_num))
                ]
                for item in notes_emph:
                    if item not in emph:
                        emph.append(item)

            for cpath in comment_paths:
                try:
                    c_root = _safe_read_xml(zf, cpath)
                    for cm in c_root.iter(_tag(P_NS, "cm")):
                        t_el = cm.find(_tag(P_NS, "text"))
                        c_txt = (t_el.text or "").strip() if t_el is not None else ""
                        if c_txt:
                            comments_paras.append(c_txt)
                except ET.ParseError:
                    pass

            slide_block_lines = [f"[Slide {slide_num}]"]
            slide_block_lines.extend(paras)
            if notes_paras:
                slide_block_lines.append("[讲师备注] " + " | ".join(notes_paras))
            if comments_paras:
                slide_block_lines.append("[幻灯片批注] " + " | ".join(comments_paras))
            slide_text = "\n".join(slide_block_lines)
            full_text_parts.append(slide_text)

            for item in emph:
                if item not in emphasis_highlights:
                    emphasis_highlights.append(item)
            for line in paras + notes_paras + comments_paras:
                if EMPHASIS_CUE_RE.search(line) and line not in cue_lines:
                    cue_lines.append(line)

            slides_output.append(
                {
                    "slide_number": slide_num,
                    "slide_file": slide_xml_path,
                    "paragraphs": paras,
                    "speaker_notes": notes_paras,
                    "comments": comments_paras,
                    "emphasized_terms": emph,
                }
            )

    return {
        "extraction_method": "pptx_xml",
        "needs_vision": False,
        "page_count": len(slides_output),
        "table_count": total_tables,
        "text": "\n\n".join(full_text_parts),
        "slides": slides_output,
        "emphasis_highlights": emphasis_highlights,
        "cue_lines": cue_lines,
    }


def _docx_heading_level(p_el: ET.Element) -> Optional[int]:
    ppr = p_el.find(_tag(W_NS, "pPr"))
    if ppr is None:
        return None
    pstyle = ppr.find(_tag(W_NS, "pStyle"))
    if pstyle is None:
        return None
    val = (pstyle.attrib.get(_tag(W_NS, "val")) or "").strip()
    m = re.match(r"^(?:heading\s*|标题\s*)([1-6])$", val, re.IGNORECASE)
    if m:
        return int(m.group(1))
    if val in {"1", "2", "3", "4", "5", "6"}:
        return int(val)
    return None


def _docx_rpr_is_emphasized(rpr: Optional[ET.Element]) -> bool:
    """Return True if Word w:rPr has bold, underline, highlight, or chromatic font color."""
    if rpr is None:
        return False
    b_el = rpr.find(_tag(W_NS, "b"))
    if b_el is not None:
        b_val = (b_el.attrib.get(_tag(W_NS, "val")) or "1").lower()
        if b_val not in {"0", "false"}:
            return True
    u_el = rpr.find(_tag(W_NS, "u"))
    if u_el is not None:
        u_val = (u_el.attrib.get(_tag(W_NS, "val")) or "single").lower()
        if u_val != "none":
            return True
    hl_el = rpr.find(_tag(W_NS, "highlight"))
    if hl_el is not None:
        hl_val = (hl_el.attrib.get(_tag(W_NS, "val")) or "yellow").lower()
        if hl_val != "none":
            return True
    clr_el = rpr.find(_tag(W_NS, "color"))
    if clr_el is not None:
        clr_val = (clr_el.attrib.get(_tag(W_NS, "val")) or "").strip().lower()
        if clr_val not in {"", "auto", "000000", "ffffff"} and _is_accent_rgb(clr_val):
            return True
    return False


def _docx_paragraph_text(p_el: ET.Element) -> Tuple[str, List[str]]:
    """Extract full paragraph text and emphasized segments from a Word w:p element."""
    parts: List[str] = []
    bold_segments: List[str] = []

    for node in p_el.iter():
        if node.tag == _tag(W_NS, "r"):
            r_texts: List[str] = []
            for child in node:
                if child.tag == _tag(W_NS, "t") and child.text:
                    r_texts.append(child.text)
                elif child.tag == _tag(W_NS, "tab"):
                    r_texts.append("\t")
                elif child.tag in {_tag(W_NS, "br"), _tag(W_NS, "cr")}:
                    r_texts.append("\n")
            run_str = "".join(r_texts)
            if not run_str:
                continue
            parts.append(run_str)

            rpr = node.find(_tag(W_NS, "rPr"))
            if _docx_rpr_is_emphasized(rpr) and run_str.strip():
                bold_segments.append(run_str.strip())

    return "".join(parts).strip(), bold_segments


def _docx_table_markdown(tbl_el: ET.Element) -> str:
    """Convert a Word w:tbl element into a Markdown table."""
    rows: List[List[str]] = []
    for tr in tbl_el.findall(_tag(W_NS, "tr")):
        cells: List[str] = []
        for tc in tr.findall(_tag(W_NS, "tc")):
            cell_paras: List[str] = []
            for p in tc.findall(_tag(W_NS, "p")):
                txt, _ = _docx_paragraph_text(p)
                if txt:
                    cell_paras.append(txt)
            cell_text = " / ".join(cell_paras).replace("|", "\\|").replace("\n", " ")
            cells.append(cell_text)
        if cells:
            rows.append(cells)

    if not rows:
        return ""
    col_count = max(len(r) for r in rows)
    normalized_rows = [r + [""] * (col_count - len(r)) for r in rows]

    lines = [
        "| " + " | ".join(normalized_rows[0]) + " |",
        "| " + " | ".join(["---"] * col_count) + " |",
    ]
    for row in normalized_rows[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def extract_docx(path: Path) -> Dict[str, Any]:
    """Extract headings, paragraphs, Markdown tables, footnotes, endnotes, and comments from DOCX."""
    lines: List[str] = []
    emphasis_highlights: List[str] = []
    cue_lines: List[str] = []
    footnotes: List[str] = []
    endnotes: List[str] = []
    comments: List[str] = []
    table_count = 0

    with zipfile.ZipFile(path, "r") as zf:
        _check_zip_safety(zf)
        namelist_set = set(zf.namelist())
        if "word/document.xml" not in namelist_set:
            raise ValueError("Missing word/document.xml in DOCX archive")

        doc_root = _safe_read_xml(zf, "word/document.xml")
        body = doc_root.find(_tag(W_NS, "body"))
        if body is not None:
            for child in body:
                if child.tag == _tag(W_NS, "p"):
                    txt, bolds = _docx_paragraph_text(child)
                    if not txt:
                        continue
                    lvl = _docx_heading_level(child)
                    if lvl is not None:
                        lines.append(f"{'#' * min(lvl, 6)} {txt}")
                    else:
                        lines.append(txt)
                    for b in bolds:
                        if b not in emphasis_highlights:
                            emphasis_highlights.append(b)
                    if EMPHASIS_CUE_RE.search(txt) and txt not in cue_lines:
                        cue_lines.append(txt)
                elif child.tag == _tag(W_NS, "tbl"):
                    md_tbl = _docx_table_markdown(child)
                    if md_tbl:
                        table_count += 1
                        lines.append(md_tbl)

        if "word/footnotes.xml" in namelist_set:
            fn_root = _safe_read_xml(zf, "word/footnotes.xml")
            for fn in fn_root.findall(_tag(W_NS, "footnote")):
                fn_type = (fn.attrib.get(_tag(W_NS, "type")) or "").strip()
                fn_id = (fn.attrib.get(_tag(W_NS, "id")) or "").strip()
                if fn_type in {"separator", "continuationSeparator"} or fn_id in {"-1", "0"}:
                    continue
                fn_parts: List[str] = []
                for p in fn.findall(_tag(W_NS, "p")):
                    txt, bolds = _docx_paragraph_text(p)
                    if txt:
                        fn_parts.append(txt)
                    for b in bolds:
                        if b not in emphasis_highlights:
                            emphasis_highlights.append(b)
                if fn_parts:
                    note_str = f"[脚注 {fn_id}] " + " ".join(fn_parts)
                    footnotes.append(note_str)
                    if EMPHASIS_CUE_RE.search(note_str) and note_str not in cue_lines:
                        cue_lines.append(note_str)

        if "word/endnotes.xml" in namelist_set:
            en_root = _safe_read_xml(zf, "word/endnotes.xml")
            for en in en_root.findall(_tag(W_NS, "endnote")):
                en_type = (en.attrib.get(_tag(W_NS, "type")) or "").strip()
                en_id = (en.attrib.get(_tag(W_NS, "id")) or "").strip()
                if en_type in {"separator", "continuationSeparator"} or en_id in {"-1", "0"}:
                    continue
                en_parts: List[str] = []
                for p in en.findall(_tag(W_NS, "p")):
                    txt, bolds = _docx_paragraph_text(p)
                    if txt:
                        en_parts.append(txt)
                    for b in bolds:
                        if b not in emphasis_highlights:
                            emphasis_highlights.append(b)
                if en_parts:
                    en_str = f"[尾注 {en_id}] " + " ".join(en_parts)
                    endnotes.append(en_str)
                    if EMPHASIS_CUE_RE.search(en_str) and en_str not in cue_lines:
                        cue_lines.append(en_str)

        if "word/comments.xml" in namelist_set:
            cm_root = _safe_read_xml(zf, "word/comments.xml")
            for cm in cm_root.findall(_tag(W_NS, "comment")):
                cm_id = (cm.attrib.get(_tag(W_NS, "id")) or "").strip()
                author = (cm.attrib.get(_tag(W_NS, "author")) or cm_id).strip()
                cm_parts: List[str] = []
                for p in cm.findall(_tag(W_NS, "p")):
                    txt, bolds = _docx_paragraph_text(p)
                    if txt:
                        cm_parts.append(txt)
                    for b in bolds:
                        if b not in emphasis_highlights:
                            emphasis_highlights.append(b)
                if cm_parts:
                    cm_str = f"[批注 {author}] " + " ".join(cm_parts)
                    comments.append(cm_str)
                    if EMPHASIS_CUE_RE.search(cm_str) and cm_str not in cue_lines:
                        cue_lines.append(cm_str)

    if footnotes:
        lines.append("## 脚注引注")
        lines.extend(footnotes)
    if endnotes:
        lines.append("## 尾注引注")
        lines.extend(endnotes)
    if comments:
        lines.append("## 批注内容")
        lines.extend(comments)

    return {
        "extraction_method": "docx_xml",
        "needs_vision": False,
        "page_count": None,
        "table_count": table_count,
        "footnotes": footnotes,
        "endnotes": endnotes,
        "comments": comments,
        "text": "\n\n".join(lines),
        "emphasis_highlights": emphasis_highlights,
        "cue_lines": cue_lines,
    }


def extract_text(path: Path) -> Dict[str, Any]:
    """Read plain text or Markdown trying UTF-8 BOM, UTF-8, GB18030, and Big5."""
    raw = path.read_bytes()
    used_encoding = "utf-8"
    text = ""
    decoded = False
    for enc in ("utf-8-sig", "utf-8", "gb18030", "big5"):
        try:
            text = raw.decode(enc)
            used_encoding = enc
            decoded = True
            break
        except UnicodeDecodeError:
            continue
    if not decoded:
        text = raw.decode("utf-8", errors="replace")
        used_encoding = "utf-8-replace"

    cue_lines: List[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and EMPHASIS_CUE_RE.search(stripped) and stripped not in cue_lines:
            cue_lines.append(stripped)

    return {
        "extraction_method": f"text_{used_encoding}",
        "needs_vision": False,
        "page_count": None,
        "text": text,
        "emphasis_highlights": [],
        "cue_lines": cue_lines,
    }


def extract_pdf(path: Path) -> Dict[str, Any]:
    """Extract PDF text using optional backends or gracefully delegate to agent vision."""
    text = ""
    page_count: Optional[int] = None
    backend_used: Optional[str] = None

    # 1. pypdf / PyPDF2
    for mod_name in ("pypdf", "PyPDF2"):
        try:
            mod = __import__(mod_name)
            reader = mod.PdfReader(str(path))
            page_count = len(reader.pages)
            pages_txt = [(p.extract_text() or "") for p in reader.pages]
            text = "\n\n".join(pages_txt).strip()
            backend_used = mod_name
            break
        except Exception:
            continue

    # 2. PyMuPDF (fitz)
    if backend_used is None:
        try:
            fitz = __import__("fitz")
            doc = fitz.open(str(path))
            page_count = len(doc)
            text = "\n\n".join(page.get_text() for page in doc).strip()
            doc.close()
            backend_used = "pymupdf"
        except Exception:
            pass

    # 3. pdfplumber
    if backend_used is None:
        try:
            pdfplumber = __import__("pdfplumber")
            with pdfplumber.open(str(path)) as pdf:
                page_count = len(pdf.pages)
                text = "\n\n".join((p.extract_text() or "") for p in pdf.pages).strip()
            backend_used = "pdfplumber"
        except Exception:
            pass

    # 4. pdftotext CLI
    if backend_used is None:
        pdftotext_bin = shutil.which("pdftotext")
        if pdftotext_bin:
            try:
                proc = subprocess.run(
                    [pdftotext_bin, "-layout", str(path), "-"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=False,
                )
                if proc.returncode == 0:
                    text = proc.stdout.strip()
                    backend_used = "pdftotext"
            except Exception:
                pass

    if backend_used is None:
        return {
            "extraction_method": "delegate_to_agent_vision",
            "needs_vision": True,
            "vision_reason": "环境未安装本地 PDF 解析库（pypdf/fitz/pdftotext），请使用多模态读图工具读取该 PDF。",
            "page_count": None,
            "text": "",
            "emphasis_highlights": [],
            "cue_lines": [],
        }

    non_ws_len = len(re.sub(r"\s+", "", text))
    sparse_by_page = bool(page_count and page_count > 0 and (non_ws_len / page_count) < 40)
    if non_ws_len < 80 or sparse_by_page:
        return {
            "extraction_method": "text_sparse_needs_vision",
            "needs_vision": True,
            "vision_reason": f"PDF({backend_used}) 文本层过少（有效字符 {non_ws_len}），疑似扫描件，请用多模态视觉逐页读取。",
            "page_count": page_count,
            "text": text,
            "emphasis_highlights": [],
            "cue_lines": [],
        }

    cue_lines = [
        ln.strip()
        for ln in text.splitlines()
        if ln.strip() and EMPHASIS_CUE_RE.search(ln)
    ]
    return {
        "extraction_method": f"pdf_{backend_used}",
        "needs_vision": False,
        "page_count": page_count,
        "text": text,
        "emphasis_highlights": [],
        "cue_lines": cue_lines[:50],
    }


def extract_image(path: Path) -> Dict[str, Any]:
    """Queue image files for native agent multimodal transcription."""
    return {
        "extraction_method": "delegate_to_agent_vision",
        "needs_vision": True,
        "vision_reason": "图片/扫描件文件（真题照片或板书截图），请使用多模态视觉能力直接读取转录。",
        "page_count": 1,
        "text": "",
        "emphasis_highlights": [],
        "cue_lines": [],
    }


def _extract_legacy_via_soffice(path: Path) -> Optional[Dict[str, Any]]:
    """Attempt headless LibreOffice conversion for legacy .doc/.ppt files when soffice is installed."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    ext = path.suffix.lower()
    target_ext = "docx" if ext == ".doc" else "pptx"
    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            proc = subprocess.run(
                [soffice, "--headless", "--convert-to", target_ext, "--outdir", tmpdir, str(path)],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            converted = Path(tmpdir) / f"{path.stem}.{target_ext}"
            if proc.returncode == 0 and converted.exists():
                info = extract_docx(converted) if target_ext == "docx" else extract_pptx(converted)
                info["converted_from"] = ext
                info["extraction_method"] = f"{info.get('extraction_method', target_ext)}_via_soffice"
                return info
        except (OSError, subprocess.SubprocessError):
            return None
    return None


def extract_single_file(path: Path, role: str) -> Dict[str, Any]:
    """Dispatch extraction by file extension while isolating per-file errors."""
    ext = path.suffix.lower()
    base: Dict[str, Any] = {
        "file_path": str(path),
        "file_name": path.name,
        "extension": ext,
        "role": role,
        "size_bytes": path.stat().st_size if path.exists() else 0,
        "error": None,
    }
    try:
        if ext == ".pptx":
            info = extract_pptx(path)
        elif ext == ".docx":
            info = extract_docx(path)
        elif ext in TEXT_EXTS:
            info = extract_text(path)
        elif ext == ".pdf":
            info = extract_pdf(path)
        elif ext in IMAGE_EXTS:
            info = extract_image(path)
        elif ext in {".ppt", ".doc"}:
            converted_info = _extract_legacy_via_soffice(path)
            if converted_info is not None:
                info = converted_info
            else:
                info = {
                    "extraction_method": "legacy_binary_unsupported",
                    "needs_vision": True,
                    "vision_reason": f"旧版二进制格式 ({ext}) 无法用纯标准库直接解析，请先转为 .pptx/.docx/.pdf 或截图后读取。",
                    "page_count": None,
                    "text": "",
                    "emphasis_highlights": [],
                    "cue_lines": [],
                }
        else:
            info = {
                "extraction_method": "unsupported_extension",
                "needs_vision": False,
                "page_count": None,
                "text": "",
                "emphasis_highlights": [],
                "cue_lines": [],
            }
    except (zipfile.BadZipFile, ET.ParseError, OSError, ValueError) as exc:
        info = {
            "extraction_method": "error",
            "needs_vision": False,
            "page_count": None,
            "text": "",
            "emphasis_highlights": [],
            "cue_lines": [],
        }
        base["error"] = f"{type(exc).__name__}: {exc}"

    base.update(info)
    txt = base.get("text", "")
    base["char_count"] = len(txt)
    full_cites, inferred_cites, unresolved_bare = extract_normalized_statutes(txt)
    base["statutes_found"] = full_cites
    base["inferred_statutes_found"] = inferred_cites
    base["bare_articles_found"] = unresolved_bare
    return base


def analyze_signals(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate statutory citation counts, exam years, question types, and cues."""
    statute_counter: Counter[str] = Counter()
    bare_article_counter: Counter[str] = Counter()
    exam_years: Counter[str] = Counter()
    qtype_counter: Counter[str] = Counter()
    point_hints: List[str] = []
    inferred_count = 0

    for rec in records:
        txt = rec.get("text", "")
        for s in rec.get("statutes_found", []):
            normalized = normalize_statute_citation(s)
            statute_counter[normalized] += 1
        for inf in rec.get("inferred_statutes_found", []):
            normalized = normalize_statute_citation(inf)
            statute_counter[normalized] += 1
            inferred_count += 1
        for b in rec.get("bare_articles_found", []):
            bare_article_counter[normalize_statute_citation(b)] += 1

        if rec.get("role") == "past_exam" or PAST_EXAM_KEYWORDS.search(rec.get("file_name", "")):
            for yr in EXAM_YEAR_RE.findall(txt):
                exam_years[yr] += 1
            for line in txt.splitlines():
                for canonical, pat in QUESTION_TYPE_PATTERNS:
                    if pat.search(line):
                        qtype_counter[canonical] += 1
                for hint in POINT_HINT_RE.findall(line):
                    if hint not in point_hints:
                        point_hints.append(hint)
        else:
            # Also detect explicit exam question types mentioned inside slides/notes
            for line in txt.splitlines():
                for canonical, pat in QUESTION_TYPE_PATTERNS:
                    if pat.search(line):
                        qtype_counter[canonical] += 1

    return {
        "total_files": len(records),
        "role_counts": dict(Counter(r["role"] for r in records)),
        "top_statutes": [
            {"citation": k, "count": v} for k, v in statute_counter.most_common(30)
        ],
        "top_bare_articles": [
            {"article": k, "count": v} for k, v in bare_article_counter.most_common(20)
        ],
        "inferred_statute_mentions": inferred_count,
        "exam_years_detected": sorted(exam_years.keys()),
        "question_type_mentions": dict(qtype_counter.most_common()),
        "point_hints_detected": point_hints[:20],
    }


def collect_input_files(
    positional: List[str],
    role_groups: Dict[str, List[str]],
) -> List[Tuple[Path, str]]:
    """Collect and deduplicate input files preserving explicit role precedence."""
    selected: Dict[Path, str] = {}

    def add_path(raw_str: str, explicit_role: Optional[str]) -> None:
        p = Path(raw_str).expanduser()
        if not p.exists():
            print(f"[WARNING] 路径不存在，已跳过: {raw_str}", file=sys.stderr)
            return
        if p.is_file():
            if _is_hidden_or_lock(p):
                return
            if p.suffix.lower() not in SUPPORTED_EXTS:
                return
            resolved = p.resolve()
            if resolved not in selected or explicit_role is not None:
                selected[resolved] = classify_role(resolved, explicit_role)
        elif p.is_dir():
            root_resolved = p.resolve()
            for dirpath, dirnames, filenames in os.walk(root_resolved):
                # Prune hidden directories
                dirnames[:] = sorted(
                    d for d in dirnames if not d.startswith(".")
                )
                for fn in sorted(filenames):
                    fp = Path(dirpath) / fn
                    if _is_hidden_or_lock(fp, root_resolved):
                        continue
                    if fp.suffix.lower() not in SUPPORTED_EXTS:
                        continue
                    resolved = fp.resolve()
                    if resolved not in selected or explicit_role is not None:
                        selected[resolved] = classify_role(resolved, explicit_role)

    # First positional paths, then explicit flags so explicit flags always override
    for item in positional:
        add_path(item, None)
    for role_name, paths in role_groups.items():
        for item in paths:
            add_path(item, role_name)

    ordered = sorted(
        selected.items(),
        key=lambda kv: (ROLE_ORDER.get(kv[1], 99), str(kv[0])),
    )
    return ordered


def build_corpus_summary_md(
    records: List[Dict[str, Any]],
    signals: Dict[str, Any],
    vision_queue: List[Dict[str, Any]],
    max_digest_chars: int,
) -> str:
    """Render a concise Markdown digest for the LLM to inspect."""
    out: List[str] = [
        "# 法学复习资料提取摘要 (`corpus_summary`)",
        "",
        "## 1. 文件清单与提取状态",
        "",
        "| 文件名 | 角色 | 提取方式 | 字符数 | 需视觉转录 | 异常 |",
        "| :--- | :--- | :--- | ---: | :---: | :--- |",
    ]
    for r in records:
        err = r.get("error") or "-"
        vis = "是" if r.get("needs_vision") else "否"
        out.append(
            f"| {r['file_name']} | {r['role']} | {r['extraction_method']} | {r['char_count']} | {vis} | {err} |"
        )

    out.append("")
    out.append("## 2. 视觉转录待办队列 (`vision_queue`)")
    if not vision_queue:
        out.append("- 无需要视觉转录的扫描 PDF 或图片。")
    else:
        for item in vision_queue:
            out.append(f"- `{item['file_path']}` ({item['role']}): {item['vision_reason']}")

    pii_info = signals.get("pii_summary") or {}
    if pii_info.get("total_hits", 0) > 0:
        counts = pii_info.get("counts") or {}
        status_label = (
            "已自动脱敏 (`--redact-pii`)"
            if pii_info.get("redacted")
            else "未脱敏（如需分享学习包，建议加 `--redact-pii` 参数重新提取）"
        )
        out.append("")
        out.append("## 2.5 隐私与敏感信息扫描提示")
        out.append(
            f"- 共检测到 **{pii_info['total_hits']} 处**个人隐私信息（状态：{status_label}）"
        )
        out.append(
            f"- 分类命中：身份证 `{counts.get('id_card', 0)}` | 手机号 `{counts.get('phone', 0)}` | "
            f"个人邮箱 `{counts.get('email', 0)}` | 学号/考号 `{counts.get('student_id', 0)}`"
        )
        if pii_info.get("files_with_pii"):
            out.append("- 涉及文件：" + "、".join(f"`{fn}`" for fn in pii_info["files_with_pii"]))

    out.append("")
    out.append("## 3. 高频法条与考试信号统计")
    if signals["top_statutes"]:
        out.append("### 完整法条引用 TOP 20")
        for s in signals["top_statutes"][:20]:
            out.append(f"- `{s['citation']}`: {s['count']} 次")
    else:
        out.append("- 未检测到完整《法律名称》第X条格式引用（可检查裸条号或课件文本）。")

    if signals["exam_years_detected"] or signals["question_type_mentions"]:
        out.append("")
        out.append("### 真题年份与题型信号")
        if signals["exam_years_detected"]:
            out.append(f"- 检测到真题年份: {', '.join(signals['exam_years_detected'])}")
        if signals["question_type_mentions"]:
            qt_str = " | ".join(
                f"{k}({v})" for k, v in signals["question_type_mentions"].items()
            )
            out.append(f"- 题型出现频次: {qt_str}")
        if signals["point_hints_detected"]:
            out.append(f"- 分值提示片段: {', '.join(signals['point_hints_detected'])}")

    out.append("")
    out.append("## 4. 课件/笔记强调重点与线索摘要")
    for r in records:
        emph = r.get("emphasis_highlights", [])
        cues = r.get("cue_lines", [])
        if emph or cues:
            out.append(f"### {r['file_name']} ({r['role']})")
            if emph:
                out.append("- **加粗/标色重点片段**: " + " / ".join(emph[:25]))
            if cues:
                out.append("- **老师课堂提示句**:")
                for c in cues[:15]:
                    out.append(f"  - {c}")

    out.append("")
    out.append("## 5. 资料正文摘录")
    remaining = max(max_digest_chars, 2000)
    per_file_cap = max(1200, remaining // max(1, len(records)))
    for r in records:
        txt = r.get("text", "").strip()
        if not txt:
            continue
        out.append(f"### [{r['role']}] {r['file_name']}")
        if len(txt) > per_file_cap:
            snippet = txt[:per_file_cap] + "\n\n...(已截断，完整内容请查看 extracted_corpus.json)..."
        else:
            snippet = txt
        out.append(snippet)
        out.append("")

    return "\n".join(out)


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="提取中国高校法学复习资料（PPTX/DOCX/PDF/MD/TXT/图片）并统计法条与真题信号。"
    )
    parser.add_argument(
        "inputs",
        nargs="*",
        help="资料文件或文件夹路径（可混合多个路径，脚本将自动识别角色）",
    )
    parser.add_argument("--slides", action="append", default=[], help="显式指定课件/PPT路径")
    parser.add_argument("--textbooks", action="append", default=[], help="显式指定教材/法典路径")
    parser.add_argument("--exams", action="append", default=[], help="显式指定往年真题路径")
    parser.add_argument("--notes", action="append", default=[], help="显式指定笔记/板书路径")
    parser.add_argument("--out", required=True, help="输出目录路径")
    parser.add_argument(
        "--max-digest-chars",
        type=int,
        default=60000,
        help="corpus_summary.md 正文摘录总字符上限（默认 60000）",
    )
    parser.add_argument(
        "--redact-pii",
        action="store_true",
        help="自动对提取文本中的身份证号、手机号、个人邮箱与学号/考号执行隐私脱敏",
    )
    return parser.parse_args(argv)


def _configure_stdio_utf8() -> None:
    """Ensure stdout/stderr never crash on Windows GBK consoles when printing UTF-8."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def main(argv: Optional[List[str]] = None) -> int:
    _configure_stdio_utf8()
    args = parse_args(argv)
    role_groups = {
        "slides": args.slides,
        "textbook": args.textbooks,
        "past_exam": args.exams,
        "notes": args.notes,
    }
    discovered = collect_input_files(args.inputs, role_groups)
    if not discovered:
        print(
            "错误：未发现任何可处理的复习资料文件（支持 .pptx/.docx/.pdf/.md/.txt 及常见图片格式）。",
            file=sys.stderr,
        )
        return 1

    records = [extract_single_file(fp, role) for fp, role in discovered]
    pii_summary = apply_pii_scan(records, redact=bool(args.redact_pii))
    signals = analyze_signals(records)
    signals["pii_summary"] = pii_summary
    vision_queue = [
        {
            "file_path": r["file_path"],
            "file_name": r["file_name"],
            "role": r["role"],
            "extraction_method": r["extraction_method"],
            "vision_reason": r.get("vision_reason", "需要视觉转录"),
        }
        for r in records
        if r.get("needs_vision")
    ]

    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    corpus_payload = {
        "signals": signals,
        "vision_queue": vision_queue,
        "files": records,
    }
    corpus_json_path = out_dir / "extracted_corpus.json"
    summary_md_path = out_dir / "corpus_summary.md"

    corpus_json_path.write_text(
        json.dumps(corpus_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    summary_md = build_corpus_summary_md(
        records, signals, vision_queue, args.max_digest_chars
    )
    summary_md_path.write_text(summary_md, encoding="utf-8")

    result_brief = {
        "status": "ok",
        "total_files": signals["total_files"],
        "role_counts": signals["role_counts"],
        "vision_queue_count": len(vision_queue),
        "top_statutes_count": len(signals["top_statutes"]),
        "pii_hits": pii_summary["total_hits"],
        "pii_redacted": pii_summary["redacted"],
        "outputs": {
            "json": str(corpus_json_path),
            "summary_md": str(summary_md_path),
        },
    }
    print(json.dumps(result_brief, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
