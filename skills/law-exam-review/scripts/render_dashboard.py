#!/usr/bin/env python3
"""Validate review_data.json and render self-contained interactive review HTML dashboard.

Standard library only (Python 3.9+).
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

VALID_PRIORITIES = {"high", "medium", "low"}
VALID_THEMES = (
    "classic",
    "minimal",
    "forest",
    "rose",
    "dark",
    "ink",
    "morandi",
    "obsidian",
    "celadon",
    "espresso",
)
VALID_TEXTURES = (
    "smooth",
    "paper",
    "kraft",
    "ruled",
    "dotgrid",
    "grid",
    "linen",
    "glass",
    "vellum",
    "woodblock",
)
VALID_FONTS = ("serif", "sans", "rounded")
VALID_RADII = ("sharp", "balanced", "soft")
VALID_FONT_SIZES = ("sm", "md", "lg")
VALID_DENSITIES = ("compact", "balanced", "spacious")
VALID_CUSTOM_COLOR_KEYS = ("bg", "surface", "primary", "accent", "text", "b0", "b1", "b2", "b3")
HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
DEFAULT_TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "dashboard-template.html"

DEFAULT_LEGAL_DISCLAIMER = (
    "本复习看板仅供个人法学课程期末备考参考，不构成正式法律意见或执业咨询；"
    "标有[资料明确]的法条已从上传资料核验，标有[待核对条文号]的拓展考点请考前以国家法律法规数据库现行有效文本核实。"
    "严禁用于闭卷考试作弊或未经授权二次分发课件真题。"
)

REPEALED_STATUTES: Dict[str, str] = {
    "合同法": "已于 2021-01-01 被《民法典》替代废止",
    "物权法": "已于 2021-01-01 被《民法典》替代废止",
    "侵权责任法": "已于 2021-01-01 被《民法典》替代废止",
    "婚姻法": "已于 2021-01-01 被《民法典》替代废止",
    "继承法": "已于 2021-01-01 被《民法典》替代废止",
    "担保法": "已于 2021-01-01 被《民法典》替代废止",
    "收养法": "已于 2021-01-01 被《民法典》替代废止",
    "民法总则": "已于 2021-01-01 被《民法典》替代废止",
    "民法通则": "已于 2021-01-01 被《民法典》替代废止",
    "治安管理处罚条例": "已被《治安管理处罚法》替代废止",
}

HISTORICAL_CONTEXT_RE = re.compile(r"(?:原\s*《|旧\s*《|已废止|废止前|原法|旧法|修订前|对比|演变)")
_LAW_TITLE_RE = re.compile(r"《([^》\n]{2,30})》")
_NUM_TOK = r"[一二三四五六七八九十百千零〇两0-9]+"
_ART_SPEC = rf"第({_NUM_TOK}(?:\s*(?:[-–—~～至]|、|/|，|,|和|及)\s*第?{_NUM_TOK})*)\s*条"
_FULL_CITE_SPEC_RE = re.compile(rf"《([^》\n]{{2,30}})》\s*{_ART_SPEC}")
_BARE_CITE_SPEC_RE = re.compile(rf"(?<!》){_ART_SPEC}")
_CN_DIGITS = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
_CN_UNITS = {"十": 10, "百": 100, "千": 1000}


def _cn_num_to_int(token: str) -> Optional[int]:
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
            seen = True
            if current == 0:
                current = 1
            total += current * _CN_UNITS[ch]
            current = 0
        else:
            return None
    return (total + current) if seen else None


def _expand_art_spec(law: str, spec: str) -> Set[str]:
    out: Set[str] = set()
    clean_law = re.sub(r"\s+", "", law)
    for raw_part in re.split(r"[、/，,和及]+", spec):
        part = raw_part.strip()
        if part.startswith("第"):
            part = part[1:].strip()
        if not part:
            continue
        rm = re.match(rf"^({_NUM_TOK})\s*[-–—~～至]\s*第?({_NUM_TOK})$", part)
        if rm:
            n1 = _cn_num_to_int(rm.group(1))
            n2 = _cn_num_to_int(rm.group(2))
            if n1 is not None and n2 is not None and n2 >= n1 and (n2 - n1) <= 15:
                for num in range(n1, n2 + 1):
                    out.add(f"《{clean_law}》第{num}条")
            elif n1 is not None:
                out.add(f"《{clean_law}》第{n1}条")
                if n2 is not None:
                    out.add(f"《{clean_law}》第{n2}条")
        else:
            n1 = _cn_num_to_int(part)
            if n1 is not None:
                out.add(f"《{clean_law}》第{n1}条")
    return out


def _extract_norm_citations(text: str) -> Set[str]:
    """Normalize explicit `《法典》第X条`, enumerations `第X、Y条`, and consecutive ranges `第X-Y条`."""
    out: Set[str] = set()
    for m in _FULL_CITE_SPEC_RE.finditer(text):
        out.update(_expand_art_spec(m.group(1), m.group(2)))
    return out


def _collect_all_statutes(data: Dict[str, Any]) -> List[str]:
    collected: List[str] = []

    def walk_node(node: Any) -> None:
        if not isinstance(node, dict):
            return
        for s in node.get("statutes") or []:
            if _is_non_empty_str(s):
                collected.append(s.strip())
        for ch in node.get("children") or []:
            walk_node(ch)

    walk_node(data.get("mindmap"))
    for fc in data.get("flashcards") or []:
        if isinstance(fc, dict):
            for s in fc.get("statutes") or []:
                if _is_non_empty_str(s):
                    collected.append(s.strip())
    for pred in data.get("predictions") or []:
        if isinstance(pred, dict):
            for s in pred.get("statutes") or []:
                if _is_non_empty_str(s):
                    collected.append(s.strip())
    return collected


def _index_text_citations(txt: str, cites: Set[str], laws: Set[str]) -> None:
    """Extract direct and paragraph-context normalized citations from raw text."""
    if not txt:
        return
    cites.update(_extract_norm_citations(txt))
    laws.update(_LAW_TITLE_RE.findall(txt))
    heading_law: Optional[str] = None
    for block in re.split(r"\n\s*\n", txt):
        bs = block.strip()
        if not bs:
            continue
        found_laws = _LAW_TITLE_RE.findall(bs)
        if found_laws:
            active_law: Optional[str] = found_laws[-1]
            if re.match(r"^(?:#{1,6}\s+|\[Slide\s+\d+\])", bs):
                heading_law = found_laws[0]
        else:
            active_law = heading_law
        if active_law:
            for bm in _BARE_CITE_SPEC_RE.finditer(bs):
                cites.update(_expand_art_spec(active_law, bm.group(1)))


def _build_corpus_citation_index(
    corpus: Optional[Dict[str, Any]],
    extra_texts: Optional[List[str]] = None,
) -> tuple[Set[str], Set[str]]:
    cites: Set[str] = set()
    laws: Set[str] = set()
    if isinstance(corpus, dict):
        signals = corpus.get("signals") or {}
        for item in signals.get("top_statutes") or []:
            if isinstance(item, dict) and isinstance(item.get("citation"), str):
                cites.update(_extract_norm_citations(item["citation"]))
                laws.update(_LAW_TITLE_RE.findall(item["citation"]))
        for rec in corpus.get("files") or []:
            if not isinstance(rec, dict):
                continue
            for key in ("statutes_found", "inferred_statutes_found"):
                for s in rec.get(key) or []:
                    if isinstance(s, str):
                        cites.update(_extract_norm_citations(s))
                        laws.update(_LAW_TITLE_RE.findall(s))
            txt = rec.get("text")
            if isinstance(txt, str) and txt:
                _index_text_citations(txt, cites, laws)
    if extra_texts:
        for extra_txt in extra_texts:
            if isinstance(extra_txt, str) and extra_txt.strip():
                _index_text_citations(extra_txt, cites, laws)
    return cites, laws


def audit_legal_compliance(
    data: Dict[str, Any],
    corpus: Optional[Dict[str, Any]] = None,
    extra_texts: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Audit statute provenance tags, abolished-law usage, and optional corpus cross-verification."""
    all_statutes = _collect_all_statutes(data)
    untagged: List[str] = []
    repealed: List[str] = []
    unverified_in_corpus: List[str] = []

    seen_untagged: Set[str] = set()
    seen_repealed: Set[str] = set()
    seen_unverified: Set[str] = set()

    has_corpus_scope = (corpus is not None and isinstance(corpus, dict)) or bool(extra_texts)
    corpus_cites: Set[str] = set()
    corpus_laws: Set[str] = set()
    if has_corpus_scope:
        corpus_cites, corpus_laws = _build_corpus_citation_index(corpus, extra_texts=extra_texts)

    verified_count = 0
    check_needed_count = 0

    for entry in all_statutes:
        has_verified = "[资料明确]" in entry
        has_check = "[待核对条文号]" in entry
        if has_verified:
            verified_count += 1
        if has_check:
            check_needed_count += 1
        if not has_verified and not has_check:
            if entry not in seen_untagged:
                seen_untagged.add(entry)
                untagged.append(entry)

        if not HISTORICAL_CONTEXT_RE.search(entry):
            for law in _LAW_TITLE_RE.findall(entry):
                clean_law = re.sub(r"\s+", "", law)
                if clean_law in REPEALED_STATUTES:
                    msg = f"{entry} ({REPEALED_STATUTES[clean_law]})"
                    if msg not in seen_repealed:
                        seen_repealed.add(msg)
                        repealed.append(msg)
                    break

        if has_corpus_scope and has_verified:
            entry_cites = _extract_norm_citations(entry)
            if entry_cites:
                if not entry_cites.issubset(corpus_cites):
                    if entry not in seen_unverified:
                        seen_unverified.add(entry)
                        unverified_in_corpus.append(entry)
            else:
                entry_laws = {re.sub(r"\s+", "", l) for l in _LAW_TITLE_RE.findall(entry)}
                if entry_laws and not entry_laws.issubset(corpus_laws):
                    if entry not in seen_unverified:
                        seen_unverified.add(entry)
                        unverified_in_corpus.append(entry)

    vision_queue_count = len(corpus.get("vision_queue") or []) if isinstance(corpus, dict) else 0
    has_merged_vision = bool(extra_texts and any(isinstance(t, str) and t.strip() for t in extra_texts))
    vision_queue_unmerged = bool(vision_queue_count > 0 and not has_merged_vision and unverified_in_corpus)

    status = "pass" if not (untagged or repealed or unverified_in_corpus) else "warning"
    return {
        "status": status,
        "total_statutes_checked": len(all_statutes),
        "verified_count": verified_count,
        "check_needed_count": check_needed_count,
        "untagged_statutes": untagged,
        "repealed_statutes": repealed,
        "unverified_in_corpus": unverified_in_corpus,
        "vision_queue_count": vision_queue_count,
        "vision_queue_unmerged": vision_queue_unmerged,
    }


def _is_non_empty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def _is_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def _validate_str_list(val: Any, path: str, errors: List[str], required_non_empty: bool = False) -> None:
    if not isinstance(val, list):
        errors.append(f"{path} 必须是字符串数组")
        return
    if required_non_empty and len(val) == 0:
        errors.append(f"{path} 不能为空数组")
        return
    for idx, item in enumerate(val):
        if not _is_non_empty_str(item):
            errors.append(f"{path}[{idx}] 必须是非空字符串")


def _validate_mindmap_node(
    node: Any,
    path: str,
    seen_ids: Set[str],
    priority_counts: Dict[str, int],
    errors: List[str],
) -> None:
    if not isinstance(node, dict):
        errors.append(f"{path} 必须是对象")
        return

    node_id = node.get("id")
    if not _is_non_empty_str(node_id):
        errors.append(f"{path}.id 必须是非空字符串")
    elif node_id in seen_ids:
        errors.append(f"{path}.id 存在重复值: {node_id!r}")
    else:
        seen_ids.add(node_id)

    if not _is_non_empty_str(node.get("title")):
        errors.append(f"{path}.title 必须是非空字符串")

    prio = node.get("priority")
    if prio not in VALID_PRIORITIES:
        errors.append(f"{path}.priority 必须是 {sorted(VALID_PRIORITIES)} 之一，当前为 {prio!r}")
    else:
        priority_counts[prio] += 1

    for opt_list in ("statutes", "question_types", "subpoints"):
        if opt_list in node and node[opt_list] is not None:
            _validate_str_list(node[opt_list], f"{path}.{opt_list}", errors, required_non_empty=False)

    children = node.get("children")
    if children is not None:
        if not isinstance(children, list):
            errors.append(f"{path}.children 必须是数组")
        else:
            for idx, child in enumerate(children):
                _validate_mindmap_node(
                    child,
                    f"{path}.children[{idx}]",
                    seen_ids,
                    priority_counts,
                    errors,
                )


def _mindmap_stats(node: Any) -> tuple[int, int]:
    """Return (max_depth, total_node_count) for a validated mindmap tree."""
    if not isinstance(node, dict):
        return 0, 0
    children = node.get("children") or []
    if not isinstance(children, list) or not children:
        return 1, 1
    max_child_depth = 0
    total_nodes = 1
    for ch in children:
        ch_depth, ch_count = _mindmap_stats(ch)
        if ch_depth > max_child_depth:
            max_child_depth = ch_depth
        total_nodes += ch_count
    return 1 + max_child_depth, total_nodes


def _mindmap_quality_audit(node: Any) -> Dict[str, Any]:
    """Collect advisory richness metrics (depth, node count, subpoints coverage) for mindmap."""
    max_depth, total_nodes = _mindmap_stats(node)
    nodes_with_subpoints = 0
    subpoints_total = 0

    def walk(n: Any) -> None:
        nonlocal nodes_with_subpoints, subpoints_total
        if not isinstance(n, dict):
            return
        sp = n.get("subpoints")
        if isinstance(sp, list):
            valid_sp = [item for item in sp if _is_non_empty_str(item)]
            if valid_sp:
                nodes_with_subpoints += 1
                subpoints_total += len(valid_sp)
        for ch in n.get("children") or []:
            walk(ch)

    walk(node)
    quality_warnings: List[str] = []
    if max_depth < 4:
        quality_warnings.append(
            f"思维导图深度仅 {max_depth} 层（建议细化至 4–5 层：总纲 → 编章 → 核心考点 → 要件/情形/例外子分支）"
        )
    if total_nodes < 12:
        quality_warnings.append(
            f"思维导图节点总数偏少（仅 {total_nodes} 个，建议覆盖全课核心章节与细分要件）"
        )
    if nodes_with_subpoints == 0:
        quality_warnings.append(
            "尚未填写任何节点 subpoints 小点数组（建议为关键考点补充 2–4 条可直接背诵的要件/期限/例外小点）"
        )
    return {
        "max_depth": max_depth,
        "total_nodes": total_nodes,
        "nodes_with_subpoints": nodes_with_subpoints,
        "subpoints_total": subpoints_total,
        "quality_warnings": quality_warnings,
    }


def validate_review_data(data: Any) -> List[str]:
    """Validate review_data.json structure and populate missing priority_counts."""
    errors: List[str] = []
    if not isinstance(data, dict):
        return ["顶层 JSON 必须是对象 (object)"]

    # 1. meta
    meta = data.get("meta")
    if not isinstance(meta, dict):
        errors.append("缺少 meta 对象")
    else:
        if not _is_non_empty_str(meta.get("course_name")):
            errors.append("meta.course_name 必须是非空字符串")
        if "sources_summary" in meta and meta["sources_summary"] is not None:
            _validate_str_list(meta["sources_summary"], "meta.sources_summary", errors)
        if "default_theme" in meta and meta["default_theme"] is not None:
            if meta["default_theme"] not in VALID_THEMES:
                errors.append(
                    f"meta.default_theme 必须是 {list(VALID_THEMES)} 之一，当前为 {meta['default_theme']!r}"
                )
        if "default_texture" in meta and meta["default_texture"] is not None:
            if meta["default_texture"] not in VALID_TEXTURES:
                errors.append(
                    f"meta.default_texture 必须是 {list(VALID_TEXTURES)} 之一，当前为 {meta['default_texture']!r}"
                )
        for field_name, allowed in (
            ("default_font", VALID_FONTS),
            ("default_radius", VALID_RADII),
            ("default_font_size", VALID_FONT_SIZES),
            ("default_density", VALID_DENSITIES),
        ):
            if field_name in meta and meta[field_name] is not None:
                if meta[field_name] not in allowed:
                    errors.append(
                        f"meta.{field_name} 必须是 {list(allowed)} 之一，当前为 {meta[field_name]!r}"
                    )
        if "study_motto" in meta and meta["study_motto"] is not None:
            if not isinstance(meta["study_motto"], str):
                errors.append("meta.study_motto 必须是字符串")
            elif len(meta["study_motto"].strip()) > 80:
                errors.append("meta.study_motto 长度不能超过 80 字")
        if "default_warmth" in meta and meta["default_warmth"] is not None:
            w = meta["default_warmth"]
            if isinstance(w, bool) or not isinstance(w, int) or w < 0 or w > 35:
                errors.append("meta.default_warmth 必须是 0–35 的整数")
        if "exam_date" in meta and meta["exam_date"] is not None:
            ed = meta["exam_date"]
            if not isinstance(ed, str) or not re.match(r"^\d{4}-\d{2}-\d{2}$", ed.strip()):
                errors.append("meta.exam_date 必须是 YYYY-MM-DD 格式日期字符串")
            else:
                try:
                    datetime.date.fromisoformat(ed.strip())
                except ValueError:
                    errors.append(f"meta.exam_date 不是有效公历日期: {ed!r}")
        if "custom_colors" in meta and meta["custom_colors"] is not None:
            cc = meta["custom_colors"]
            if not isinstance(cc, dict):
                errors.append("meta.custom_colors 必须是键值对象")
            else:
                for k, v in cc.items():
                    if k not in VALID_CUSTOM_COLOR_KEYS:
                        errors.append(
                            f"meta.custom_colors 不支持的色板键 {k!r}，允许值为 {list(VALID_CUSTOM_COLOR_KEYS)}"
                        )
                    elif not isinstance(v, str) or not HEX_COLOR_RE.match(v.strip()):
                        errors.append(
                            f"meta.custom_colors[{k!r}] 必须是 #RRGGBB 六位十六进制颜色，当前为 {v!r}"
                        )

    # 2. stats
    stats = data.get("stats")
    if not isinstance(stats, dict):
        errors.append("缺少 stats 对象")
    else:
        qtypes = stats.get("question_types")
        if not isinstance(qtypes, list) or len(qtypes) == 0:
            errors.append("stats.question_types 必须是非空数组")
        else:
            for idx, qt in enumerate(qtypes):
                if not isinstance(qt, dict):
                    errors.append(f"stats.question_types[{idx}] 必须是对象")
                    continue
                if not _is_non_empty_str(qt.get("type")):
                    errors.append(f"stats.question_types[{idx}].type 必须是非空字符串")
                if not _is_number(qt.get("weight_pct")):
                    errors.append(f"stats.question_types[{idx}].weight_pct 必须是数字")

    # 3. mindmap
    priority_counts = {"high": 0, "medium": 0, "low": 0}
    mindmap = data.get("mindmap")
    if not isinstance(mindmap, dict):
        errors.append("缺少 mindmap 根节点对象")
    else:
        _validate_mindmap_node(mindmap, "mindmap", set(), priority_counts, errors)
        if isinstance(stats, dict) and not stats.get("priority_counts"):
            stats["priority_counts"] = priority_counts

    # 4. flashcards
    flashcards = data.get("flashcards")
    if not isinstance(flashcards, list) or len(flashcards) == 0:
        errors.append("flashcards 必须是非空数组")
    else:
        seen_fc: Set[str] = set()
        for idx, fc in enumerate(flashcards):
            p = f"flashcards[{idx}]"
            if not isinstance(fc, dict):
                errors.append(f"{p} 必须是对象")
                continue
            fc_id = fc.get("id")
            if not _is_non_empty_str(fc_id):
                errors.append(f"{p}.id 必须是非空字符串")
            elif fc_id in seen_fc:
                errors.append(f"{p}.id 存在重复值: {fc_id!r}")
            else:
                seen_fc.add(fc_id)
            for req_str in ("chapter", "question_type", "front"):
                if not _is_non_empty_str(fc.get(req_str)):
                    errors.append(f"{p}.{req_str} 必须是非空字符串")
            if fc.get("priority") not in VALID_PRIORITIES:
                errors.append(f"{p}.priority 必须是 {sorted(VALID_PRIORITIES)} 之一")
            _validate_str_list(fc.get("back_points"), f"{p}.back_points", errors, required_non_empty=True)
            if "statutes" in fc and fc["statutes"] is not None:
                _validate_str_list(fc["statutes"], f"{p}.statutes", errors)

    # 5. predictions
    predictions = data.get("predictions")
    if not isinstance(predictions, list) or len(predictions) == 0:
        errors.append("predictions 必须是非空数组")
    else:
        seen_pred: Set[str] = set()
        for idx, pred in enumerate(predictions):
            p = f"predictions[{idx}]"
            if not isinstance(pred, dict):
                errors.append(f"{p} 必须是对象")
                continue
            pr_id = pred.get("id")
            if not _is_non_empty_str(pr_id):
                errors.append(f"{p}.id 必须是非空字符串")
            elif pr_id in seen_pred:
                errors.append(f"{p}.id 存在重复值: {pr_id!r}")
            else:
                seen_pred.add(pr_id)
            for req_str in ("question_type", "title", "rationale", "question", "model_answer"):
                if not _is_non_empty_str(pred.get(req_str)):
                    errors.append(f"{p}.{req_str} 必须是非空字符串")
            if pred.get("priority") not in VALID_PRIORITIES:
                errors.append(f"{p}.priority 必须是 {sorted(VALID_PRIORITIES)} 之一")
            _validate_str_list(pred.get("scoring_points"), f"{p}.scoring_points", errors, required_non_empty=True)
            if "statutes" in pred and pred["statutes"] is not None:
                _validate_str_list(pred["statutes"], f"{p}.statutes", errors)

    # 6. optional conflicts
    conflicts = data.get("conflicts")
    if conflicts is not None:
        if not isinstance(conflicts, list):
            errors.append("conflicts 必须是数组")
        else:
            for idx, cf in enumerate(conflicts):
                p = f"conflicts[{idx}]"
                if not isinstance(cf, dict):
                    errors.append(f"{p} 必须是对象")
                    continue
                for req_str in ("topic", "instructor_view", "textbook_view", "exam_advice"):
                    if not _is_non_empty_str(cf.get(req_str)):
                        errors.append(f"{p}.{req_str} 必须是非空字符串")

    # 7. optional sprint_plan
    sprint_plan = data.get("sprint_plan")
    if sprint_plan is not None:
        if not isinstance(sprint_plan, list):
            errors.append("sprint_plan 必须是数组")
        else:
            for idx, sp in enumerate(sprint_plan):
                p = f"sprint_plan[{idx}]"
                if not isinstance(sp, dict):
                    errors.append(f"{p} 必须是对象")
                    continue
                for req_str in ("day", "focus"):
                    if not _is_non_empty_str(sp.get(req_str)):
                        errors.append(f"{p}.{req_str} 必须是非空字符串")
                _validate_str_list(sp.get("tasks"), f"{p}.tasks", errors, required_non_empty=True)

    return errors


def safe_json_for_script(obj: Any) -> str:
    """Serialize JSON safely for inline <script> embedding, preventing </script> breakout."""
    raw = json.dumps(obj, ensure_ascii=False, indent=2)
    return (
        raw.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def render_dashboard_html(data: Dict[str, Any], template_path: Path) -> str:
    """Render self-contained HTML dashboard from validated data and template."""
    template = template_path.read_text(encoding="utf-8")
    if "/*__REVIEW_DATA_JSON__*/null" not in template:
        raise ValueError(f"模板缺少数据占位符 /*__REVIEW_DATA_JSON__*/null: {template_path}")

    payload = dict(data)
    meta = dict(data.get("meta") or {})
    if not _is_non_empty_str(meta.get("disclaimer")):
        meta["disclaimer"] = DEFAULT_LEGAL_DISCLAIMER
    payload["meta"] = meta

    course_name = meta["course_name"]
    page_title = html.escape(f"《{course_name}》期末复习交互看板", quote=True)
    safe_json = safe_json_for_script(payload)

    rendered = template.replace("__PAGE_TITLE__", page_title)
    rendered = rendered.replace("/*__REVIEW_DATA_JSON__*/null", safe_json, 1)
    return rendered


def _parse_palette_arg(raw: str) -> Dict[str, str]:
    """Parse --palette JSON object or comma-separated key=#RRGGBB pairs."""
    text = raw.strip()
    if not text:
        raise ValueError("--palette 不能为空")
    parsed: Dict[str, str] = {}
    if text.startswith("{"):
        try:
            obj = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"--palette JSON 解析失败: {exc}") from exc
        if not isinstance(obj, dict) or not obj:
            raise ValueError("--palette JSON 必须是非空对象")
        items = list(obj.items())
    else:
        items = []
        for seg in text.split(","):
            seg = seg.strip()
            if not seg:
                continue
            if "=" not in seg:
                raise ValueError(f"--palette 格式错误: {seg!r}，应为 key=#RRGGBB")
            k, v = seg.split("=", 1)
            items.append((k.strip(), v.strip()))
        if not items:
            raise ValueError("--palette 未包含有效配色项")

    for k, v in items:
        if k not in VALID_CUSTOM_COLOR_KEYS:
            raise ValueError(
                f"--palette 不支持的键 {k!r}，允许值为 {list(VALID_CUSTOM_COLOR_KEYS)}"
            )
        if not isinstance(v, str) or not HEX_COLOR_RE.match(v.strip()):
            raise ValueError(f"--palette[{k!r}] 必须是 #RRGGBB 十六进制颜色，当前为 {v!r}")
        parsed[k] = v.strip().lower()
    return parsed


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="校验 review_data.json 并渲染自包含、零外部依赖的法学期末复习交互看板 HTML。"
    )
    parser.add_argument("data_json", help="review_data.json 文件路径")
    parser.add_argument("--out", help="输出 HTML 文件路径（非 --validate-only 模式下必填）")
    parser.add_argument(
        "--template",
        default=str(DEFAULT_TEMPLATE),
        help="自定义 HTML 模板路径（默认使用内置 templates/dashboard-template.html）",
    )
    parser.add_argument(
        "--theme",
        choices=VALID_THEMES,
        default=None,
        help="默认视觉主题（classic 法典鎏金 / minimal 清岚极简 / forest 书院墨韵 / rose 蔷薇手账 / dark 暗夜星辰 / ink 徽墨宣纸 / morandi 莫兰迪雾蓝 / obsidian 黑金典藏 / celadon 天青汝窑 / espresso 深焙书房）",
    )
    parser.add_argument(
        "--texture",
        choices=VALID_TEXTURES,
        default=None,
        help="默认页面与卡片质感（smooth 丝滑釉面 / paper 宣纸书页 / kraft 羊皮卷宗 / ruled 横线法学本 / dotgrid 点阵康奈尔 / grid 方格手账 / linen 亚麻布纹 / glass 琉璃磨砂 / vellum 硫酸描图 / woodblock 古籍雕版）",
    )
    parser.add_argument(
        "--palette",
        default=None,
        help="自定义配色覆盖（JSON 对象或逗号分隔 key=#RRGGBB，如 'bg=#f4ead5,primary=#6b2d1f'）",
    )
    parser.add_argument(
        "--font",
        choices=VALID_FONTS,
        default=None,
        help="默认字体风格（serif 书卷衬线 / sans 现代黑体 / rounded 柔和圆体）",
    )
    parser.add_argument(
        "--radius",
        choices=VALID_RADII,
        default=None,
        help="默认卡片圆角（sharp 利落直边 / balanced 经典圆角 / soft 柔雾大圆）",
    )
    parser.add_argument(
        "--font-size",
        dest="font_size",
        choices=VALID_FONT_SIZES,
        default=None,
        help="默认字号（sm 紧凑 / md 标准 / lg 舒适）",
    )
    parser.add_argument(
        "--density",
        choices=VALID_DENSITIES,
        default=None,
        help="默认排版疏密（compact 高密度 / balanced 均衡 / spacious 舒展）",
    )
    parser.add_argument(
        "--warmth",
        type=int,
        default=None,
        help="默认护眼暖光滤镜强度百分比（0–35 整数）",
    )
    parser.add_argument(
        "--exam-date",
        dest="exam_date",
        default=None,
        help="默认期末考试倒计时日期（YYYY-MM-DD 格式）",
    )
    parser.add_argument(
        "--motto",
        default=None,
        help="个人考前座右铭（最多80字，显示在总览铭牌中）",
    )
    parser.add_argument(
        "--corpus",
        default=None,
        help="extracted_corpus.json 路径（启用后自动交叉核验 [资料明确] 法条是否出自原资料）",
    )
    parser.add_argument(
        "--vision-notes",
        dest="vision_notes",
        action="append",
        default=[],
        help="多模态视觉转录文本路径（.md/.txt，可重复传入）；自动并入 --corpus 法条交叉核验，避免图片/扫描件法条被 --strict-legal 误拦",
    )
    parser.add_argument(
        "--strict-legal",
        dest="strict_legal",
        action="store_true",
        help="法律合规严格模式：若检测到未标来源标签、未核实废止旧法或语料不匹配的法条则返回非零退出码",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="仅校验 review_data.json 格式，不写出 HTML 文件",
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
    data_path = Path(args.data_json).expanduser().resolve()
    if not data_path.is_file():
        print(f"错误：找不到 JSON 文件: {data_path}", file=sys.stderr)
        return 1

    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"错误：JSON 解析失败: {exc}", file=sys.stderr)
        return 1

    corpus_obj: Optional[Dict[str, Any]] = None
    if args.corpus:
        corpus_path = Path(args.corpus).expanduser().resolve()
        if not corpus_path.is_file():
            print(f"错误：找不到提取语料文件: {corpus_path}", file=sys.stderr)
            return 1
        try:
            corpus_obj = json.loads(corpus_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"错误：extracted_corpus.json 解析失败: {exc}", file=sys.stderr)
            return 1

    vision_texts: List[str] = []
    for vp in args.vision_notes:
        vpath = Path(vp).expanduser().resolve()
        if not vpath.is_file():
            print(f"错误：找不到视觉转录文件: {vpath}", file=sys.stderr)
            return 1
        vision_texts.append(vpath.read_text(encoding="utf-8"))

    if isinstance(data, dict):
        meta = data.get("meta")
        if isinstance(meta, dict):
            if args.theme:
                meta["default_theme"] = args.theme
            if args.texture:
                meta["default_texture"] = args.texture
            if args.font:
                meta["default_font"] = args.font
            if args.radius:
                meta["default_radius"] = args.radius
            if args.font_size:
                meta["default_font_size"] = args.font_size
            if args.density:
                meta["default_density"] = args.density
            if args.warmth is not None:
                meta["default_warmth"] = args.warmth
            if args.exam_date is not None:
                trimmed_date = args.exam_date.strip()
                if trimmed_date:
                    meta["exam_date"] = trimmed_date
            if args.motto is not None:
                trimmed_motto = args.motto.strip()
                if trimmed_motto:
                    meta["study_motto"] = trimmed_motto
            if args.palette is not None:
                try:
                    palette_map = _parse_palette_arg(args.palette)
                except ValueError as exc:
                    print(f"错误：{exc}", file=sys.stderr)
                    return 1
                existing = meta.get("custom_colors")
                merged = dict(existing) if isinstance(existing, dict) else {}
                merged.update(palette_map)
                meta["custom_colors"] = merged

    errors = validate_review_data(data)
    if errors:
        print("校验失败，发现以下字段问题：", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    legal_audit = audit_legal_compliance(
        data,
        corpus=corpus_obj,
        extra_texts=vision_texts or None,
    )
    if legal_audit["status"] != "pass":
        print("[WARN] 法律合规审查发现需核实项：", file=sys.stderr)
        for item in legal_audit["untagged_statutes"]:
            print(f"  - [缺少来源标签] {item}", file=sys.stderr)
        for item in legal_audit["repealed_statutes"]:
            print(f"  - [疑似已废止旧法未标历史对比] {item}", file=sys.stderr)
        for item in legal_audit["unverified_in_corpus"]:
            print(f"  - [语料交叉核验未命中] {item}", file=sys.stderr)
        if legal_audit.get("vision_queue_unmerged"):
            vq_cnt = legal_audit.get("vision_queue_count", 0)
            print(
                f"  [TIP] extracted_corpus.json 包含 {vq_cnt} 份待视觉转录的图片/扫描件；若未命中法条来自图片转录，请将转录文本保存后通过 --vision-notes <file> 传入核验。",
                file=sys.stderr,
            )
        if args.strict_legal:
            print("[ERROR] --strict-legal 严格模式已拦截：请先修正上述法条标注或核对原文后重试。", file=sys.stderr)
            return 1

    mindmap_quality = _mindmap_quality_audit(data.get("mindmap"))
    for tip in mindmap_quality["quality_warnings"]:
        print(f"[TIP] {tip}", file=sys.stderr)

    if args.validate_only:
        mm_depth, mm_count = mindmap_quality["max_depth"], mindmap_quality["total_nodes"]
        print(
            json.dumps(
                {
                    "status": "valid",
                    "course_name": data["meta"]["course_name"],
                    "priority_counts": data["stats"].get("priority_counts"),
                    "mindmap_max_depth": mm_depth,
                    "mindmap_nodes": mm_count,
                    "mindmap_quality": mindmap_quality,
                    "flashcards": len(data["flashcards"]),
                    "predictions": len(data["predictions"]),
                    "legal_audit": legal_audit,
                },
                ensure_ascii=False,
            )
        )
        return 0

    if not args.out:
        print("错误：渲染模式下必须指定 --out <output.html>", file=sys.stderr)
        return 1

    template_path = Path(args.template).expanduser().resolve()
    if not template_path.is_file():
        print(f"错误：找不到模板文件: {template_path}", file=sys.stderr)
        return 1

    rendered_html = render_dashboard_html(data, template_path)
    out_path = Path(args.out).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered_html, encoding="utf-8")
    print(f"已成功生成离线交互复习看板: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
