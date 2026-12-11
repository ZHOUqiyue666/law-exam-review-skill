#!/usr/bin/env python3
"""Automated unit and integration tests for law-exam-review skill scripts and assets."""

from __future__ import annotations

import json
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

        # Verify all 5 themes, 6 textures, Appearance Studio drawer, mind map SVG, and 3D flipper exist in rendered template
        for theme in ("classic", "minimal", "forest", "rose", "dark"):
            self.assertIn(f'data-theme="{theme}"', rendered)
        for tex in ("smooth", "paper", "kraft", "grid", "linen", "glass"):
            self.assertIn(f'data-texture="{tex}"', rendered)
        self.assertIn('id="gmapSvg"', rendered)
        self.assertIn("fc-flipper", rendered)
        self.assertIn('id="appearanceDrawer"', rendered)
        self.assertIn('data-color-key="bg"', rendered)
        self.assertIn('id="texIntensityRange"', rendered)

        # Verify invalid meta.default_theme fails validation
        bad_theme_payload = json.loads(json.dumps(xss_payload))
        bad_theme_payload["meta"]["default_theme"] = "neon"
        bad_errs = render_dashboard.validate_review_data(bad_theme_payload)
        self.assertTrue(any("meta.default_theme" in e for e in bad_errs))

        # Verify invalid meta.default_texture and invalid meta.custom_colors hex fail validation
        bad_tex_payload = json.loads(json.dumps(xss_payload))
        bad_tex_payload["meta"]["default_texture"] = "marble"
        bad_tex_payload["meta"]["custom_colors"] = {"bg": "not-a-hex", "badkey": "#123456"}
        tex_errs = render_dashboard.validate_review_data(bad_tex_payload)
        self.assertTrue(any("meta.default_texture" in e for e in tex_errs))
        self.assertTrue(any("meta.custom_colors" in e for e in tex_errs))

        # Verify --theme, --texture, and --palette CLI options work across all supported values
        with tempfile.TemporaryDirectory() as tmp:
            json_path = Path(tmp) / "data.json"
            json_path.write_text(json.dumps(xss_payload, ensure_ascii=False), encoding="utf-8")
            for theme in ("classic", "minimal", "forest", "rose", "dark"):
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

            for tex in ("smooth", "paper", "kraft", "grid", "linen", "glass"):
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
            corpus = json.loads((Path(tmp) / "extracted_corpus.json").read_text(encoding="utf-8"))
            self.assertEqual(corpus["signals"]["total_files"], 3)
            self.assertEqual(corpus["signals"]["exam_years_detected"], ["2023", "2024", "2025"])

        proc2 = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "render_dashboard.py"),
                str(DEMO_DIR / "output" / "review_data.json"),
                "--validate-only",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc2.returncode, 0, msg=proc2.stderr)
        val_out = json.loads(proc2.stdout)
        self.assertEqual(val_out["status"], "valid")
        self.assertGreaterEqual(val_out["flashcards"], 12)
        self.assertGreaterEqual(val_out["predictions"], 6)


if __name__ == "__main__":
    unittest.main()
