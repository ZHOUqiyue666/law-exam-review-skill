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

    course_name = data["meta"]["course_name"]
    page_title = html.escape(f"《{course_name}》期末复习交互看板", quote=True)
    safe_json = safe_json_for_script(data)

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
        "--validate-only",
        action="store_true",
        help="仅校验 review_data.json 格式，不写出 HTML 文件",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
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

    if args.validate_only:
        mm_depth, mm_count = _mindmap_stats(data["mindmap"])
        print(
            json.dumps(
                {
                    "status": "valid",
                    "course_name": data["meta"]["course_name"],
                    "priority_counts": data["stats"].get("priority_counts"),
                    "mindmap_max_depth": mm_depth,
                    "mindmap_nodes": mm_count,
                    "flashcards": len(data["flashcards"]),
                    "predictions": len(data["predictions"]),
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
