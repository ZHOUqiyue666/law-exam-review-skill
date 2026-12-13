#!/usr/bin/env python3
"""Automated unit and integration tests for law-exam-review skill scripts and assets."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.sax.saxutils as sax
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "law-exam-review"
SCRIPTS_DIR = SKILL_DIR / "scripts"
DEMO_DIR = REPO_ROOT / "examples" / "civil-law-demo"

sys.path.insert(0, str(SCRIPTS_DIR))
import extract_materials  # noqa: E402
import render_dashboard  # noqa: E402


def _make_pptx(path: Path, slides: list[tuple[int, str, str, bool, str]]) -> None:
    """Create a minimal valid PPTX archive with explicit slide numbers, text, notes, bold & color."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            "</Types>",
        )
        zf.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
            "</Relationships>",
        )
        zf.writestr("ppt/presentation.xml", "<p:presentation xmlns:p='http://schemas.openxmlformats.org/presentationml/2006/main'/>")

        for num, text, note, bold, rgb in slides:
            b_attr = ' b="1"' if bold else ""
            fill = f'<a:solidFill><a:srgbClr val="{rgb}"/></a:solidFill>' if rgb else ""
            slide_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree><p:sp><p:txBody><a:bodyPr/>"
                f"<a:p><a:r><a:rPr{b_attr}>{fill}</a:rPr><a:t>{sax.escape(text)}</a:t></a:r></a:p>"
                "</p:txBody></p:sp></p:spTree></p:cSld></p:sld>"
            )
            zf.writestr(f"ppt/slides/slide{num}.xml", slide_xml)

            rels_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{num}.xml"/>'
                "</Relationships>"
            )
            zf.writestr(f"ppt/slides/_rels/slide{num}.xml.rels", rels_xml)

            notes_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree><p:sp><p:txBody><a:bodyPr/>"
                f"<a:p><a:r><a:t>{sax.escape(note)}</a:t></a:r></a:p>"
                f"<a:p><a:r><a:t>{num}</a:t></a:r></a:p>"
                "</p:txBody></p:sp></p:spTree></p:cSld></p:notes>"
            )
            zf.writestr(f"ppt/notesSlides/notesSlide{num}.xml", notes_xml)


def _make_docx(path: Path) -> None:
    """Create a minimal valid DOCX with headings, paragraph, table, and footnote."""
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>"
        '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>第一章 总论</w:t></w:r></w:p>'
        '<w:p><w:r><w:rPr><w:b/></w:rPr><w:t>重点考点：</w:t></w:r><w:r><w:t>依据《民法典》第143条。</w:t></w:r></w:p>'
        "<w:tbl>"
        "<w:tr><w:tc><w:p><w:r><w:t>概念</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>规则</w:t></w:r></w:p></w:tc></w:tr>"
        "<w:tr><w:tc><w:p><w:r><w:t>定金</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>上限20%|不退</w:t></w:r></w:p></w:tc></w:tr>"
        "</w:tbl>"
        '<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr><w:r><w:t>第二节 代理</w:t></w:r></w:p>'
        "</w:body></w:document>"
    )
    fn_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<w:footnotes xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:t>---</w:t></w:r></w:p></w:footnote>'
        '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:r><w:t>===</w:t></w:r></w:p></w:footnote>'
        '<w:footnote w:id="1"><w:p><w:r><w:t>参见《民法典》第172条表见代理。</w:t></w:r></w:p></w:footnote>'
        "</w:footnotes>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", doc_xml)
        zf.writestr("word/footnotes.xml", fn_xml)


class LawExamReviewTests(unittest.TestCase):
    def test_pptx_extraction_order_notes_emphasis(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "slides.pptx"
            # Intentionally create slide10 alongside slide1 and slide2 to test numeric sort
            _make_pptx(
                p,
                [
                    (10, "第十页 重点总结", "备注十：注意《民法典》第588条", False, ""),
                    (2, "第二页 必考红字标出", "备注二：老师采诱因说", True, "FF0000"),
                    (1, "第一页 导论", "备注一", False, "222222"),
                ],
            )
            res = extract_materials.extract_pptx(p)
            nums = [s["slide_number"] for s in res["slides"]]
            self.assertEqual(nums, [1, 2, 10])
            self.assertIn("备注二：老师采诱因说", res["text"])
            self.assertNotIn("\n2\n", res["text"])
            self.assertIn("第二页 必考红字标出", res["emphasis_highlights"])
            self.assertNotIn("第一页 导论", res["emphasis_highlights"])
            self.assertTrue(any("重点" in ln or "必考" in ln for ln in res["cue_lines"]))

    def test_docx_extraction_headings_tables_footnotes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "book.docx"
            _make_docx(p)
            res = extract_materials.extract_docx(p)
            txt = res["text"]
            self.assertIn("# 第一章 总论", txt)
            self.assertIn("## 第二节 代理", txt)
            # Table must preserve order between Heading1 and Heading2 and escape pipe
            idx_h1 = txt.index("# 第一章 总论")
            idx_tbl = txt.index("| 概念 | 规则 |")
            idx_h2 = txt.index("## 第二节 代理")
            self.assertTrue(idx_h1 < idx_tbl < idx_h2)
            self.assertIn("上限20%\\|不退", txt)
            # Separator footnotes skipped; real footnote included
            self.assertEqual(len(res["footnotes"]), 1)
            self.assertIn("《民法典》第172条", res["footnotes"][0])
            self.assertIn("重点考点：", res["emphasis_highlights"])

    def test_text_gb18030_and_utf8_bom(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            gb_file = Path(tmp) / "gb_notes.txt"
            bom_file = Path(tmp) / "bom_notes.md"
            gb_content = "重点提醒：善意取得需符合《民法典》第311条。"
            bom_content = "必考：《民法典》第597条无权处分合同有效。"
            gb_file.write_bytes(gb_content.encode("gb18030"))
            bom_file.write_bytes(b"\xef\xbb\xbf" + bom_content.encode("utf-8"))

            r1 = extract_materials.extract_text(gb_file)
            r2 = extract_materials.extract_text(bom_file)
            self.assertIn("善意取得", r1["text"])
            self.assertEqual(r1["extraction_method"], "text_gb18030")
            self.assertTrue(r2["text"].startswith("必考："))
            self.assertEqual(r2["extraction_method"], "text_utf-8-sig")

    def test_pdf_and_image_vision_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_pdf = Path(tmp) / "scan_textbook.pdf"
            fake_pdf.write_bytes(b"%PDF-1.4\n%fake scanned pdf without text layer\n%%EOF")
            img_file = Path(tmp) / "2024真题照片.png"
            img_file.write_bytes(b"\x89PNG\r\n\x1a\n")

            out_dir = Path(tmp) / "out"
            rc = extract_materials.main([str(fake_pdf), str(img_file), "--out", str(out_dir)])
            self.assertEqual(rc, 0)
            payload = json.loads((out_dir / "extracted_corpus.json").read_text(encoding="utf-8"))
            self.assertEqual(len(payload["vision_queue"]), 2)
            for item in payload["vision_queue"]:
                self.assertIn(item["file_name"], {"scan_textbook.pdf", "2024真题照片.png"})
            img_rec = next(f for f in payload["files"] if f["file_name"] == "2024真题照片.png")
            self.assertEqual(img_rec["role"], "past_exam")
            self.assertTrue(img_rec["needs_vision"])

    def test_office_lockfile_ignored_and_corrupt_zip_handled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            in_dir = Path(tmp) / "in"
            in_dir.mkdir()
            (in_dir / "~$lecture_slides.pptx").write_bytes(b"lockfile")
            (in_dir / "corrupt.pptx").write_bytes(b"not a zip file")
            (in_dir / "valid_note.md").write_text("重点：《民法典》第143条。", encoding="utf-8")

            out_dir = Path(tmp) / "out"
            rc = extract_materials.main([str(in_dir), "--out", str(out_dir)])
            self.assertEqual(rc, 0)
            payload = json.loads((out_dir / "extracted_corpus.json").read_text(encoding="utf-8"))
            names = [f["file_name"] for f in payload["files"]]
            self.assertNotIn("~$lecture_slides.pptx", names)
            self.assertIn("corrupt.pptx", names)
            self.assertIn("valid_note.md", names)
            corrupt_rec = next(f for f in payload["files"] if f["file_name"] == "corrupt.pptx")
            self.assertIsNotNone(corrupt_rec["error"])

    def test_legal_signal_extraction(self) -> None:
        records = [
            {
                "file_name": "2024真题.md",
                "role": "past_exam",
                "text": (
                    "2024年期末试卷\n名词解释（每题4分）\n简答题：依据《民法典》第172条和《民法典》第172条分析。\n"
                    "案例分析题：结合《民法典》第597条作答。\n"
                ),
                "statutes_found": ["《民法典》第172条", "《民法典》第172条", "《民法典》第597条"],
                "bare_articles_found": [],
            },
            {
                "file_name": "2023真题.md",
                "role": "past_exam",
                "text": "2023年期末试卷\n论述题（共18分）：《民法典》第172条。",
                "statutes_found": ["《民法典》第172条"],
                "bare_articles_found": [],
            },
        ]
        sig = extract_materials.analyze_signals(records)
        self.assertEqual(sig["exam_years_detected"], ["2023", "2024"])
        self.assertEqual(sig["top_statutes"][0], {"citation": "《民法典》第172条", "count": 3})
        self.assertIn("名词解释", sig["question_type_mentions"])
        self.assertIn("简答题", sig["question_type_mentions"])
        self.assertIn("论述题", sig["question_type_mentions"])
        self.assertIn("案例分析题", sig["question_type_mentions"])

    def test_dashboard_validation_and_xss_escaping(self) -> None:
        # Invalid missing fields
        errs = render_dashboard.validate_review_data({"meta": {}})
        self.assertGreaterEqual(len(errs), 4)
        self.assertTrue(any("meta.course_name" in e for e in errs))

        # Valid minimal data with XSS breakout attempt inside strings
        xss_payload = {
            "meta": {
                "course_name": "测试</script><img src=x onerror=alert(1)>法学",
            },
            "stats": {
                "question_types": [{"type": "简答题", "weight_pct": 100}],
            },
            "mindmap": {
                "id": "root",
                "title": "根节点</script>",
                "priority": "high",
                "summary": "<script>alert(1)</script>",
            },
            "flashcards": [
                {
                    "id": "fc1",
                    "chapter": "第一章",
                    "question_type": "简答题",
                    "priority": "high",
                    "front": "问题</script>",
                    "back_points": ["要点1<script>evil()</script>"],
                }
            ],
            "predictions": [
                {
                    "id": "p1",
                    "question_type": "简答题",
                    "title": "押题1",
                    "priority": "high",
                    "rationale": "高频",
                    "question": "简述测试",
                    "scoring_points": ["采分点1"],
                    "model_answer": "答：</script>",
                }
            ],
        }
        self.assertEqual(render_dashboard.validate_review_data(xss_payload), [])
        rendered = render_dashboard.render_dashboard_html(
            xss_payload,
            SKILL_DIR / "templates" / "dashboard-template.html",
        )
        # Ensure injected payload did not create any extra </script> or external http(s) script/link
        self.assertEqual(len(re.findall(r"</script>", rendered, re.IGNORECASE)), 1)
        self.assertNotRegex(rendered, r"<(?:script|link)\b[^>]+https?://")
        self.assertIn("\\u003c/script\\u003e", rendered)

        # Verify all 10 themes, 10 textures, Studio v2.1, Quick Search, Statute Index, Readiness, Focus Mode, Mock Report, and Export Hub markers exist
        for theme in ("classic", "minimal", "forest", "rose", "dark", "ink", "morandi", "obsidian", "celadon", "espresso"):
            self.assertIn(f'data-theme="{theme}"', rendered)
        for tex in ("smooth", "paper", "kraft", "ruled", "dotgrid", "grid", "linen", "glass", "vellum", "woodblock"):
            self.assertIn(f'data-texture="{tex}"', rendered)
        for marker in (
            'id="gmapSvg"',
            "fc-flipper",
            'id="appearanceDrawer"',
            'data-color-key="bg"',
            'id="texIntensityRange"',
            'id="warmthRange"',
            'id="paletteContrastBadge"',
            'id="examDateInput"',
            'id="readinessRingWrap"',
            'id="quickSearchModal"',
            'id="statuteIndexPanel"',
            'id="fcFocusBtn"',
            'id="exportMockReportBtn"',
            'id="resetMockBtn"',
            'id="zoomFitBtn"',
            'id="customMottoInput"',
            'id="savePresetBtn"',
            'id="applyImportBtn"',
            'id="exportMenu"',
            'data-export="anki"',
            'data-export="mindmap-png"',
            'id="mockTimerDisplay"',
            'id="mockScorePill"',
            "depth-3",
            "depth-4",
            'id="mmSubpointsToggle"',
            'id="expandTopicsBtn"',
            "gmap-subpoints",
            "tree-subpoints",
            "detail-subpoints-list",
        ):
            self.assertIn(marker, rendered)

        # Verify invalid meta.default_theme fails validation
        bad_theme_payload = json.loads(json.dumps(xss_payload))
        bad_theme_payload["meta"]["default_theme"] = "neon"
        bad_errs = render_dashboard.validate_review_data(bad_theme_payload)
        self.assertTrue(any("meta.default_theme" in e for e in bad_errs))

        # Verify invalid meta.default_texture, invalid font/density/motto, invalid warmth/exam_date, and invalid custom_colors hex fail validation
        bad_tex_payload = json.loads(json.dumps(xss_payload))
        bad_tex_payload["meta"]["default_texture"] = "marble"
        bad_tex_payload["meta"]["default_font_size"] = "xxl"
        bad_tex_payload["meta"]["default_density"] = "ultra"
        bad_tex_payload["meta"]["study_motto"] = "长" * 85
        bad_tex_payload["meta"]["default_warmth"] = 50
        bad_tex_payload["meta"]["exam_date"] = "2027-02-30"
        bad_tex_payload["meta"]["custom_colors"] = {"bg": "not-a-hex", "badkey": "#123456"}
        tex_errs = render_dashboard.validate_review_data(bad_tex_payload)
        self.assertTrue(any("meta.default_texture" in e for e in tex_errs))
        self.assertTrue(any("meta.default_font_size" in e for e in tex_errs))
        self.assertTrue(any("meta.default_density" in e for e in tex_errs))
        self.assertTrue(any("meta.study_motto" in e for e in tex_errs))
        self.assertTrue(any("meta.default_warmth" in e for e in tex_errs))
        self.assertTrue(any("meta.exam_date" in e for e in tex_errs))
        self.assertTrue(any("meta.custom_colors" in e for e in tex_errs))

        # Verify boolean and negative default_warmth and malformed exam_date fail validation
        bad_warmth_payload = json.loads(json.dumps(xss_payload))
        bad_warmth_payload["meta"]["default_warmth"] = True
        bad_warmth_payload["meta"]["exam_date"] = "not-a-date"
        w_errs = render_dashboard.validate_review_data(bad_warmth_payload)
        self.assertTrue(any("meta.default_warmth" in e for e in w_errs))
        self.assertTrue(any("meta.exam_date" in e for e in w_errs))

        bad_neg_warmth = json.loads(json.dumps(xss_payload))
        bad_neg_warmth["meta"]["default_warmth"] = -1
        self.assertTrue(any("meta.default_warmth" in e for e in render_dashboard.validate_review_data(bad_neg_warmth)))

        # Verify valid warmth, exam_date & v2.2 granular subpoints pass validation, while invalid subpoints fail
        good_v21_payload = json.loads(json.dumps(xss_payload))
        good_v21_payload["meta"]["default_warmth"] = 18
        good_v21_payload["meta"]["exam_date"] = "2027-01-12"
        good_v21_payload["mindmap"]["children"] = [
            {"id": "c1", "title": "章1", "priority": "high", "subpoints": ["细点1", "细点2"]}
        ]
        self.assertEqual(render_dashboard.validate_review_data(good_v21_payload), [])

        for bad_sp in ("not-a-list", [123], [""]):
            bad_sp_payload = json.loads(json.dumps(xss_payload))
            bad_sp_payload["mindmap"]["subpoints"] = bad_sp
            sp_errs = render_dashboard.validate_review_data(bad_sp_payload)
            self.assertTrue(any("subpoints" in e for e in sp_errs), msg=f"Expected subpoints error for {bad_sp!r}")

        # Verify --theme, --texture, --palette, --font-size, --density, --warmth, --exam-date, and --motto CLI options work across all supported values
        with tempfile.TemporaryDirectory() as tmp:
            json_path = Path(tmp) / "data.json"
            json_path.write_text(json.dumps(xss_payload, ensure_ascii=False), encoding="utf-8")
            for theme in ("classic", "minimal", "forest", "rose", "dark", "ink", "morandi", "obsidian", "celadon", "espresso"):
                out_html = Path(tmp) / f"out_{theme}.html"
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPTS_DIR / "render_dashboard.py"),
                        str(json_path),
                        "--theme",
                        theme,
                        "--out",
                        str(out_html),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, msg=proc.stderr)
                html_txt = out_html.read_text(encoding="utf-8")
                self.assertIn(f'"default_theme": "{theme}"', html_txt)

            for tex in ("smooth", "paper", "kraft", "ruled", "dotgrid", "grid", "linen", "glass", "vellum", "woodblock"):
                out_html = Path(tmp) / f"out_tex_{tex}.html"
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPTS_DIR / "render_dashboard.py"),
                        str(json_path),
                        "--texture",
                        tex,
                        "--palette",
                        "bg=#f4ead5,primary=#6b2d1f",
                        "--font-size",
                        "lg",
                        "--density",
                        "spacious",
                        "--warmth",
                        "18",
                        "--exam-date",
                        "2027-01-20",
                        "--motto",
                        "法学高分冲刺",
                        "--out",
                        str(out_html),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, msg=proc.stderr)
                html_txt = out_html.read_text(encoding="utf-8")
                self.assertIn(f'"default_texture": "{tex}"', html_txt)
                self.assertIn('"default_font_size": "lg"', html_txt)
                self.assertIn('"default_density": "spacious"', html_txt)
                self.assertIn('"default_warmth": 18', html_txt)
                self.assertIn('"exam_date": "2027-01-20"', html_txt)
                self.assertIn('"study_motto": "法学高分冲刺"', html_txt)
                self.assertIn('"custom_colors"', html_txt)
                self.assertIn('"#f4ead5"', html_txt)
                self.assertIn('"#6b2d1f"', html_txt)

            json_palette_html = Path(tmp) / "out_palette_json.html"
            proc_json = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(json_path),
                    "--palette",
                    '{"surface":"#fcf6e8","accent":"#b45309"}',
                    "--out",
                    str(json_palette_html),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_json.returncode, 0, msg=proc_json.stderr)
            json_pal_txt = json_palette_html.read_text(encoding="utf-8")
            self.assertIn('"#fcf6e8"', json_pal_txt)
            self.assertIn('"#b45309"', json_pal_txt)

    def test_skill_structure_and_links(self) -> None:
        skill_md = SKILL_DIR / "SKILL.md"
        self.assertTrue(skill_md.is_file())
        content = skill_md.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
        self.assertIsNotNone(m, "SKILL.md must start with YAML frontmatter")
        fm = m.group(1)
        self.assertIn("name: law-exam-review", fm)
        for required_key in (
            "display_name:",
            "display_name_en:",
            "description:",
            "description_zh:",
            "description_en:",
            "version:",
            "author:",
            "user-invocable:",
        ):
            self.assertIn(required_key, fm, f"Missing WorkBuddy/TRAE frontmatter key: {required_key}")

        # Verify every relative ./ link in SKILL.md resolves to an existing file
        links = re.findall(r"\]\((\./[^)#]+)\)", content)
        self.assertGreaterEqual(len(links), 5)
        for rel in links:
            target = (SKILL_DIR / rel).resolve()
            self.assertTrue(target.is_file(), f"Broken relative link in SKILL.md: {rel}")

    def test_workbuddy_zip_package(self) -> None:
        pkg_script = REPO_ROOT / "scripts" / "package_skill.py"
        self.assertTrue(pkg_script.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            tmp_zip = Path(tmp) / "law-exam-review.zip"
            proc = subprocess.run(
                [sys.executable, str(pkg_script), "--out", str(tmp_zip)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertTrue(tmp_zip.is_file())
            with zipfile.ZipFile(tmp_zip, "r") as zf:
                names = zf.namelist()

        expected_entries = {
            "law-exam-review/SKILL.md",
            "law-exam-review/templates/dashboard-template.html",
            "law-exam-review/scripts/extract_materials.py",
            "law-exam-review/scripts/render_dashboard.py",
            "law-exam-review/references/chinese-law-frameworks.md",
            "law-exam-review/references/exam-prediction-rubric.md",
            "law-exam-review/references/output-templates.md",
        }
        self.assertTrue(expected_entries.issubset(set(names)))
        for entry in names:
            self.assertNotIn("__pycache__", entry)
            self.assertFalse(entry.endswith(".pyc"))

        repo_zip = REPO_ROOT / "packages" / "law-exam-review.zip"
        self.assertTrue(repo_zip.is_file())
        with zipfile.ZipFile(repo_zip, "r") as zf:
            repo_names = set(zf.namelist())
        self.assertEqual(repo_names, set(names))

    def test_civil_law_demo_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc1 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "extract_materials.py"),
                    str(DEMO_DIR / "input"),
                    "--out",
                    tmp,
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc1.returncode, 0, msg=proc1.stderr)
            corpus_path = Path(tmp) / "extracted_corpus.json"
            corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
            self.assertEqual(corpus["signals"]["total_files"], 3)
            self.assertEqual(corpus["signals"]["exam_years_detected"], ["2023", "2024", "2025"])

            proc2 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(DEMO_DIR / "output" / "review_data.json"),
                    "--corpus",
                    str(corpus_path),
                    "--strict-legal",
                    "--validate-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc2.returncode, 0, msg=proc2.stderr)
            val_out = json.loads(proc2.stdout)
            self.assertEqual(val_out["status"], "valid")
            self.assertGreaterEqual(val_out["mindmap_max_depth"], 4)
            self.assertGreaterEqual(val_out["mindmap_nodes"], 60)
            self.assertGreaterEqual(val_out["flashcards"], 12)
            self.assertGreaterEqual(val_out["predictions"], 6)
            self.assertEqual(val_out["legal_audit"]["status"], "pass")

    def test_v2_pptx_playback_order_tables_scheme_comments(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "v2_slides.pptx"
            pres_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                '<p:sldIdLst><p:sldId id="256" r:id="rId2"/><p:sldId id="257" r:id="rId1"/></p:sldIdLst>'
                "</p:presentation>"
            )
            pres_rels = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide2.xml"/>'
                "</Relationships>"
            )
            slide1_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree><p:sp><p:txBody><a:bodyPr/>"
                '<a:p><a:r><a:rPr u="sng"/><a:t>第二顺序页面：下划线核心</a:t></a:r></a:p>'
                "</p:txBody></p:sp></p:spTree></p:cSld></p:sld>"
            )
            slide2_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree>"
                "<p:sp><p:txBody><a:bodyPr/>"
                '<a:p><a:r><a:rPr><a:solidFill><a:schemeClr val="accent1"/></a:solidFill></a:rPr><a:t>第一顺序页面：主题色重点</a:t></a:r></a:p>'
                "</p:txBody></p:sp>"
                "<p:graphicFrame><a:tbl>"
                "<a:tr><a:tc><a:txBody><a:bodyPr/><a:p><a:r><a:t>体系</a:t></a:r></a:p></a:txBody></a:tc>"
                "<a:tc><a:txBody><a:bodyPr/><a:p><a:r><a:t>结论</a:t></a:r></a:p></a:txBody></a:tc></a:tr>"
                "<a:tr><a:tc><a:txBody><a:bodyPr/><a:p><a:r><a:t>四要件</a:t></a:r></a:p></a:txBody></a:tc>"
                "<a:tc><a:txBody><a:bodyPr/><a:p><a:r><a:t>主口径</a:t></a:r></a:p></a:txBody></a:tc></a:tr>"
                "</a:tbl></p:graphicFrame>"
                "</p:spTree></p:cSld></p:sld>"
            )
            slide2_rels = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId9" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="../comments/comment1.xml"/>'
                "</Relationships>"
            )
            cm_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<p:cmLst xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                '<p:cm authorId="1"><p:text>必考批注：案例先定四要件</p:text></p:cm>'
                "</p:cmLst>"
            )
            with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("ppt/presentation.xml", pres_xml)
                zf.writestr("ppt/_rels/presentation.xml.rels", pres_rels)
                zf.writestr("ppt/slides/slide1.xml", slide1_xml)
                zf.writestr("ppt/slides/slide2.xml", slide2_xml)
                zf.writestr("ppt/slides/_rels/slide2.xml.rels", slide2_rels)
                zf.writestr("ppt/comments/comment1.xml", cm_xml)

            res = extract_materials.extract_pptx(p)
            self.assertEqual([s["slide_file"] for s in res["slides"]], ["ppt/slides/slide2.xml", "ppt/slides/slide1.xml"])
            self.assertEqual([s["slide_number"] for s in res["slides"]], [1, 2])
            self.assertIn("| 体系 | 结论 |", res["text"])
            self.assertIn("[幻灯片批注] 必考批注：案例先定四要件", res["text"])
            self.assertIn("第一顺序页面：主题色重点", res["emphasis_highlights"])
            self.assertIn("第二顺序页面：下划线核心", res["emphasis_highlights"])

    def test_v2_docx_highlight_color_underline_endnotes_comments(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "v2_book.docx"
            doc_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                "<w:body>"
                '<w:p><w:r><w:rPr><w:highlight w:val="yellow"/></w:rPr><w:t>黄底高亮重点</w:t></w:r>'
                '<w:r><w:rPr><w:color w:val="C00000"/></w:rPr><w:t>红字重点</w:t></w:r>'
                '<w:r><w:rPr><w:u w:val="single"/></w:rPr><w:t>下划线重点</w:t></w:r></w:p>'
                "</w:body></w:document>"
            )
            en_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<w:endnotes xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:endnote w:type="separator" w:id="0"><w:p><w:r><w:t>---</w:t></w:r></w:p></w:endnote>'
                '<w:endnote w:id="1"><w:p><w:r><w:t>重点尾注：《刑法》第二十条指导意见</w:t></w:r></w:p></w:endnote>'
                "</w:endnotes>"
            )
            cm_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:comment w:id="1" w:author="教授"><w:p><w:r><w:t>必考：采法定符合说</w:t></w:r></w:p></w:comment>'
                "</w:comments>"
            )
            with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("word/document.xml", doc_xml)
                zf.writestr("word/endnotes.xml", en_xml)
                zf.writestr("word/comments.xml", cm_xml)

            res = extract_materials.extract_docx(p)
            self.assertIn("黄底高亮重点", res["emphasis_highlights"])
            self.assertIn("红字重点", res["emphasis_highlights"])
            self.assertIn("下划线重点", res["emphasis_highlights"])
            self.assertIn("[尾注 1] 重点尾注：《刑法》第二十条指导意见", res["endnotes"])
            self.assertIn("[批注 教授] 必考：采法定符合说", res["comments"])
            self.assertIn("## 尾注引注", res["text"])
            self.assertIn("## 批注内容", res["text"])

    def test_v2_chinese_numeral_statute_normalization_and_context(self) -> None:
        sample = (
            "依据《民法典》 第一百七十二条规定了表见代理，同时第171条涉及狭义无权代理。\n\n"
            "在《刑法》第二十条中规定了正当防卫；此外第二十一条规范紧急避险。"
        )
        full_cites, inferred_cites, bare = extract_materials.extract_normalized_statutes(sample)
        self.assertEqual(full_cites, ["《民法典》第172条", "《刑法》第20条"])
        self.assertEqual(inferred_cites, ["《民法典》第171条", "《刑法》第21条"])
        self.assertEqual(bare, [])

        sig = extract_materials.analyze_signals([
            {
                "file_name": "note.md",
                "role": "notes",
                "text": sample,
                "statutes_found": full_cites,
                "inferred_statutes_found": inferred_cites,
                "bare_articles_found": bare,
            }
        ])
        top_map = {item["citation"]: item["count"] for item in sig["top_statutes"]}
        self.assertEqual(top_map["《民法典》第172条"], 1)
        self.assertEqual(top_map["《民法典》第171条"], 1)
        self.assertEqual(top_map["《刑法》第20条"], 1)
        self.assertEqual(top_map["《刑法》第21条"], 1)

    def test_criminal_law_demo_end_to_end(self) -> None:
        crim_dir = REPO_ROOT / "examples" / "criminal-law-demo"
        with tempfile.TemporaryDirectory() as tmp:
            proc1 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "extract_materials.py"),
                    str(crim_dir / "input"),
                    "--out",
                    tmp,
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc1.returncode, 0, msg=proc1.stderr)
            corpus_path = Path(tmp) / "extracted_corpus.json"
            corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
            self.assertEqual(corpus["signals"]["total_files"], 3)
            self.assertEqual(corpus["signals"]["exam_years_detected"], ["2023", "2024", "2025"])
            top_citations = [x["citation"] for x in corpus["signals"]["top_statutes"]]
            self.assertIn("《刑法》第20条", top_citations)

            proc2 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(crim_dir / "output" / "review_data.json"),
                    "--corpus",
                    str(corpus_path),
                    "--strict-legal",
                    "--validate-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc2.returncode, 0, msg=proc2.stderr)
            val_out = json.loads(proc2.stdout)
            self.assertEqual(val_out["status"], "valid")
            self.assertEqual(val_out["course_name"], "刑法总论")
            self.assertGreaterEqual(val_out["mindmap_max_depth"], 4)
            self.assertGreaterEqual(val_out["mindmap_nodes"], 42)
            self.assertEqual(val_out["legal_audit"]["status"], "pass")

        # Verify docs Showcase & Demo pages have zero external HTTP CDN tags and strict CSP header
        for doc_name in ("index.html", "demo-civil.html", "demo-criminal.html"):
            doc_path = REPO_ROOT / "docs" / doc_name
            self.assertTrue(doc_path.is_file(), f"Missing docs/{doc_name}")
            doc_html = doc_path.read_text(encoding="utf-8")
            self.assertNotRegex(doc_html, r"<(?:script|link)\b[^>]+https?://")
            self.assertIn('http-equiv="Content-Security-Policy"', doc_html)

    def test_v23_zip_bomb_and_xxe_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            xxe_docx = Path(tmp) / "xxe_evil.docx"
            with zipfile.ZipFile(xxe_docx, "w") as zf:
                zf.writestr(
                    "word/document.xml",
                    '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe "boom">]>'
                    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    "<w:body><w:p><w:r><w:t>&xxe;</w:t></w:r></w:p></w:body></w:document>",
                )
            rec = extract_materials.extract_single_file(xxe_docx, "notes")
            self.assertIsNotNone(rec["error"])
            self.assertIn("XML 安全拦截", rec["error"])

            big_docx = Path(tmp) / "oversize_xml.docx"
            with zipfile.ZipFile(big_docx, "w") as zf:
                zf.writestr(
                    "word/document.xml",
                    '<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    "<w:body><w:p><w:r><w:t>" + ("法学" * 200) + "</w:t></w:r></w:p></w:body></w:document>",
                )
            orig_limit = extract_materials.MAX_ZIP_XML_BYTES
            try:
                extract_materials.MAX_ZIP_XML_BYTES = 120
                rec2 = extract_materials.extract_single_file(big_docx, "notes")
            finally:
                extract_materials.MAX_ZIP_XML_BYTES = orig_limit
            self.assertIsNotNone(rec2["error"])
            self.assertIn("XML 安全拦截", rec2["error"])

    def test_v23_pii_detection_and_redaction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            note_file = Path(tmp) / "class_notes.md"
            note_file.write_text(
                "联系老师：prof@law.edu.cn 手机13800138000 身份证110101199901011234 学号:2024010123。\n"
                "重要考点：《民法典》第172条表见代理。\n",
                encoding="utf-8",
            )
            out1 = Path(tmp) / "out_raw"
            rc1 = extract_materials.main([str(note_file), "--out", str(out1)])
            self.assertEqual(rc1, 0)
            c1 = json.loads((out1 / "extracted_corpus.json").read_text(encoding="utf-8"))
            self.assertEqual(c1["signals"]["pii_summary"]["total_hits"], 4)
            self.assertFalse(c1["signals"]["pii_summary"]["redacted"])
            self.assertEqual(c1["signals"]["pii_summary"]["counts"]["id_card"], 1)
            self.assertEqual(c1["signals"]["pii_summary"]["counts"]["phone"], 1)
            self.assertEqual(c1["signals"]["pii_summary"]["counts"]["email"], 1)
            self.assertEqual(c1["signals"]["pii_summary"]["counts"]["student_id"], 1)

            out2 = Path(tmp) / "out_redacted"
            rc2 = extract_materials.main([str(note_file), "--redact-pii", "--out", str(out2)])
            self.assertEqual(rc2, 0)
            c2 = json.loads((out2 / "extracted_corpus.json").read_text(encoding="utf-8"))
            self.assertTrue(c2["signals"]["pii_summary"]["redacted"])
            redacted_txt = c2["files"][0]["text"]
            for secret in ("prof@law.edu.cn", "13800138000", "110101199901011234", "2024010123"):
                self.assertNotIn(secret, redacted_txt)
            self.assertIn("[已脱敏身份证]", redacted_txt)
            self.assertIn("[已脱敏手机号]", redacted_txt)
            self.assertIn("[已脱敏邮箱]", redacted_txt)
            self.assertIn("学号:[已脱敏]", redacted_txt)
            self.assertIn("《民法典》第172条", redacted_txt)
            summary_md = (out2 / "corpus_summary.md").read_text(encoding="utf-8")
            self.assertIn("隐私与敏感信息扫描提示", summary_md)

    def test_v23_legal_audit_repealed_untagged_and_corpus_cross_check(self) -> None:
        base_payload = {
            "meta": {"course_name": "合宪合规测试课程"},
            "stats": {"question_types": [{"type": "简答题", "weight_pct": 100}]},
            "mindmap": {
                "id": "r",
                "title": "民法表见代理",
                "priority": "high",
                "statutes": [
                    "《民法典》第172条 [资料明确]",
                    "原《合同法》第51条 [资料明确]",
                    "《合同法》第49条 [资料明确]",
                    "《民法典》第999条 [资料明确]",
                    "《民法典》第171条",
                ],
            },
            "flashcards": [
                {
                    "id": "fc1",
                    "chapter": "第一章",
                    "question_type": "简答题",
                    "priority": "high",
                    "front": "问题",
                    "back_points": ["要点1"],
                }
            ],
            "predictions": [
                {
                    "id": "p1",
                    "question_type": "简答题",
                    "title": "押题",
                    "priority": "high",
                    "rationale": "重点",
                    "question": "简述表见代理",
                    "scoring_points": ["要点"],
                    "model_answer": "答",
                }
            ],
        }
        fake_corpus = {
            "signals": {"top_statutes": [{"citation": "《民法典》第172条", "count": 2}]},
            "files": [
                {
                    "text": "PPT：依据《民法典》第172条与原《合同法》第51条讲解。",
                    "statutes_found": ["《民法典》第172条", "《合同法》第51条"],
                    "inferred_statutes_found": [],
                }
            ],
        }
        audit = render_dashboard.audit_legal_compliance(base_payload, corpus=fake_corpus)
        self.assertEqual(audit["status"], "warning")
        self.assertIn("《民法典》第171条", audit["untagged_statutes"])
        self.assertTrue(any("《合同法》第49条" in x for x in audit["repealed_statutes"]))
        self.assertFalse(any("原《合同法》第51条" in x for x in audit["repealed_statutes"]))
        self.assertIn("《民法典》第999条 [资料明确]", audit["unverified_in_corpus"])

        with tempfile.TemporaryDirectory() as tmp:
            data_path = Path(tmp) / "bad_legal.json"
            corpus_path = Path(tmp) / "corpus.json"
            data_path.write_text(json.dumps(base_payload, ensure_ascii=False), encoding="utf-8")
            corpus_path.write_text(json.dumps(fake_corpus, ensure_ascii=False), encoding="utf-8")
            proc_fail = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(data_path),
                    "--corpus",
                    str(corpus_path),
                    "--strict-legal",
                    "--validate-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(proc_fail.returncode, 0)

            clean_payload = json.loads(json.dumps(base_payload))
            clean_payload["mindmap"]["statutes"] = [
                "《民法典》第172条 [资料明确]",
                "原《合同法》第51条 [资料明确]",
                "《民法典》第171条 [待核对条文号]",
            ]
            clean_path = Path(tmp) / "good_legal.json"
            clean_path.write_text(json.dumps(clean_payload, ensure_ascii=False), encoding="utf-8")
            proc_ok = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(clean_path),
                    "--corpus",
                    str(corpus_path),
                    "--strict-legal",
                    "--validate-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_ok.returncode, 0, msg=proc_ok.stderr)
            self.assertEqual(json.loads(proc_ok.stdout)["legal_audit"]["status"], "pass")

        rendered = render_dashboard.render_dashboard_html(
            base_payload,
            SKILL_DIR / "templates" / "dashboard-template.html",
        )
        self.assertIn(render_dashboard.DEFAULT_LEGAL_DISCLAIMER, rendered)
        self.assertIn('http-equiv="Content-Security-Policy"', rendered)
        self.assertIn('class="legal-footer"', rendered)

    def test_v231_vision_notes_merges_into_strict_legal_audit(self) -> None:
        payload = {
            "meta": {"course_name": "民法视觉转录测试"},
            "stats": {"question_types": [{"type": "简答题", "weight_pct": 100}]},
            "mindmap": {
                "id": "r",
                "title": "诉讼时效",
                "priority": "high",
                "statutes": ["《民法典》第188条 [资料明确]"],
            },
            "flashcards": [
                {
                    "id": "fc1",
                    "chapter": "第一章",
                    "question_type": "简答题",
                    "priority": "high",
                    "front": "普通诉讼时效期间？",
                    "back_points": ["3年"],
                }
            ],
            "predictions": [
                {
                    "id": "p1",
                    "question_type": "简答题",
                    "title": "押题",
                    "priority": "high",
                    "rationale": "板书重点",
                    "question": "简述普通诉讼时效期间",
                    "scoring_points": ["3年"],
                    "model_answer": "《民法典》第188条规定普通诉讼时效为3年。",
                }
            ],
        }
        vision_corpus = {
            "signals": {"top_statutes": []},
            "vision_queue": [
                {
                    "file_path": "/tmp/board.jpg",
                    "file_name": "board.jpg",
                    "role": "notes",
                    "extraction_method": "delegate_to_agent_vision",
                    "vision_reason": "图片文件",
                }
            ],
            "files": [
                {
                    "file_name": "board.jpg",
                    "role": "notes",
                    "text": "",
                    "statutes_found": [],
                    "inferred_statutes_found": [],
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            data_path = tmp_dir / "review.json"
            corpus_path = tmp_dir / "corpus.json"
            vision_path = tmp_dir / "vision_notes.md"
            data_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            corpus_path.write_text(json.dumps(vision_corpus, ensure_ascii=False), encoding="utf-8")
            vision_path.write_text(
                "## board.jpg 板书转录\n老师红笔强调《民法典》第188条：普通诉讼时效三年。\n",
                encoding="utf-8",
            )

            proc_no_vision = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(data_path),
                    "--corpus",
                    str(corpus_path),
                    "--strict-legal",
                    "--validate-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(proc_no_vision.returncode, 0)
            self.assertIn("--vision-notes", proc_no_vision.stderr)

            proc_with_vision = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(data_path),
                    "--corpus",
                    str(corpus_path),
                    "--vision-notes",
                    str(vision_path),
                    "--strict-legal",
                    "--validate-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_with_vision.returncode, 0, msg=proc_with_vision.stderr)
            out_json = json.loads(proc_with_vision.stdout)
            self.assertEqual(out_json["legal_audit"]["status"], "pass")

    def test_v231_mindmap_quality_audit_and_gbk_safe_stderr(self) -> None:
        shallow_payload = {
            "meta": {"course_name": "浅层导图测试"},
            "stats": {"question_types": [{"type": "简答题", "weight_pct": 100}]},
            "mindmap": {
                "id": "r",
                "title": "浅层总纲",
                "priority": "high",
                "statutes": ["《民法典》第172条"],
            },
            "flashcards": [
                {
                    "id": "fc1",
                    "chapter": "一",
                    "question_type": "简答题",
                    "priority": "high",
                    "front": "问",
                    "back_points": ["答"],
                }
            ],
            "predictions": [
                {
                    "id": "p1",
                    "question_type": "简答题",
                    "title": "押",
                    "priority": "high",
                    "rationale": "依",
                    "question": "题",
                    "scoring_points": ["点"],
                    "model_answer": "答",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            data_path = Path(tmp) / "shallow.json"
            data_path.write_text(json.dumps(shallow_payload, ensure_ascii=False), encoding="utf-8")

            proc_shallow = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(data_path),
                    "--validate-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_shallow.returncode, 0, msg=proc_shallow.stderr)
            shallow_res = json.loads(proc_shallow.stdout)
            self.assertGreaterEqual(len(shallow_res["mindmap_quality"]["quality_warnings"]), 3)
            self.assertIn("[TIP]", proc_shallow.stderr)

            gbk_env = {**os.environ, "PYTHONIOENCODING": "gbk"}
            proc_gbk = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "render_dashboard.py"),
                    str(data_path),
                    "--strict-legal",
                    "--validate-only",
                ],
                capture_output=True,
                env=gbk_env,
                check=False,
            )
            self.assertEqual(proc_gbk.returncode, 1)
            stderr_txt = proc_gbk.stderr.decode("utf-8", errors="replace")
            self.assertNotIn("UnicodeEncodeError", stderr_txt)
            self.assertIn("[ERROR]", stderr_txt)

        civil_json = DEMO_DIR / "output" / "review_data.json"
        proc_civil = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "render_dashboard.py"),
                str(civil_json),
                "--validate-only",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_civil.returncode, 0, msg=proc_civil.stderr)
        civil_res = json.loads(proc_civil.stdout)
        self.assertEqual(civil_res["mindmap_quality"]["quality_warnings"], [])
        self.assertGreaterEqual(civil_res["mindmap_quality"]["max_depth"], 4)
        self.assertGreater(civil_res["mindmap_quality"]["nodes_with_subpoints"], 0)


if __name__ == "__main__":
    unittest.main()
