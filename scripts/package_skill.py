#!/usr/bin/env python3
"""Package skills/law-exam-review into a clean distributable ZIP bundle.

Produces packages/law-exam-review.zip with top-level folder `law-exam-review/`
compatible with Tencent WorkBuddy, ByteDance TRAE, CodeBuddy, and Antigravity.

Standard library only (Python 3.9+).
"""

from __future__ import annotations

import argparse
import os
import sys
import zipfile
from pathlib import Path
from typing import List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILL_DIR = REPO_ROOT / "skills" / "law-exam-review"
DEFAULT_OUT_ZIP = REPO_ROOT / "packages" / "law-exam-review.zip"

EXCLUDED_DIRS = {"__pycache__", ".git", ".pytest_cache", ".venv", "venv"}
EXCLUDED_FILES = {".DS_Store", "Thumbs.db"}
EXCLUDED_EXTS = {".pyc", ".pyo", ".tmp"}


def should_skip(rel_parts: tuple[str, ...], file_name: str) -> bool:
    """Return True if path belongs to caches, dotfiles, or OS artifacts."""
    if file_name in EXCLUDED_FILES:
        return True
    if any(part in EXCLUDED_DIRS or part.startswith(".") for part in rel_parts):
        return True
    if Path(file_name).suffix.lower() in EXCLUDED_EXTS:
        return True
    return False


def build_skill_zip(skill_dir: Path, out_zip: Path) -> List[str]:
    """Package skill_dir into out_zip under top-level `law-exam-review/` folder."""
    skill_dir = skill_dir.resolve()
    if not (skill_dir / "SKILL.md").is_file():
        raise FileNotFoundError(f"找不到 SKILL.md: {skill_dir}")

    collected: List[tuple[Path, str]] = []
    for root_str, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = sorted(
            d for d in dirnames if d not in EXCLUDED_DIRS and not d.startswith(".")
        )
        root_path = Path(root_str)
        for fn in sorted(filenames):
            fp = root_path / fn
            rel = fp.relative_to(skill_dir)
            if should_skip(rel.parts, fn):
                continue
            arcname = f"{skill_dir.name}/{rel.as_posix()}"
            collected.append((fp, arcname))

    collected.sort(key=lambda item: item[1])
    out_zip = out_zip.resolve()
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for fp, arcname in collected:
            zf.write(fp, arcname=arcname)

    return [arc for _, arc in collected]


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="将 skills/law-exam-review 打包为干净的 WorkBuddy / TRAE 可直接导入 ZIP 包。"
    )
    parser.add_argument(
        "--skill-dir",
        default=str(DEFAULT_SKILL_DIR),
        help="Skill 源目录路径（默认 skills/law-exam-review）",
    )
    parser.add_argument(
        "--out",
        default=str(DEFAULT_OUT_ZIP),
        help="输出 ZIP 文件路径（默认 packages/law-exam-review.zip）",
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
    archived = build_skill_zip(Path(args.skill_dir), Path(args.out))
    print(f"已成功打包 {len(archived)} 个文件到: {Path(args.out).resolve()}")
    for item in archived:
        print(f"  - {item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
