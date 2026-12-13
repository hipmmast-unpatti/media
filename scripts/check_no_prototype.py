#!/usr/bin/env python3
"""Scan repository paths for sample prototype content from design/prototype-denylist.txt."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DENYLIST = ROOT / "design" / "prototype-denylist.txt"

SCAN_TARGETS = (
    "content",
    "templates",
    "static",
    "scripts",
    "fixtures",
    "tests",
    "docs",
    "config.toml",
    ".github",
)

EXCLUDED_DIRS = {".git", ".tools", "public", "__pycache__"}
EXCLUDED_STATIC_SUBPATHS = {Path("static/admin/sveltia-cms.js"), Path("static/admin/chunks")}
BINARY_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".woff2", ".woff", ".ttf", ".tgz", ".gz", ".zip"}


def load_denylist(denylist_path: Path) -> list[str]:
    entries: list[str] = []
    for raw in denylist_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        entries.append(line)
    return entries


def is_excluded(path: Path, root: Path) -> bool:
    rel = path.relative_to(root)
    if any(part in EXCLUDED_DIRS for part in rel.parts):
        return True
    for ex in EXCLUDED_STATIC_SUBPATHS:
        if rel == ex or ex in rel.parents:
            return True
    if path.suffix.lower() in BINARY_EXTS:
        return True
    return False


def scan_files(root: Path, denylist: list[str]) -> list[tuple[Path, int, str]]:
    hits: list[tuple[Path, int, str]] = []
    files_to_scan: list[Path] = []
    for target in SCAN_TARGETS:
        tp = root / target
        if not tp.exists():
            continue
        if tp.is_file():
            files_to_scan.append(tp)
        else:
            for p in sorted(tp.rglob("*")):
                if p.is_file() and not is_excluded(p, root):
                    files_to_scan.append(p)

    lowered_deny = [(item, item.lower()) for item in denylist]
    for file_path in files_to_scan:
        try:
            text = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            line_low = line.lower()
            for orig, low in lowered_deny:
                if low in line_low:
                    hits.append((file_path.relative_to(root), lineno, orig))
    return hits


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Check that no prototype sample content leaked.")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--denylist", type=Path, default=DEFAULT_DENYLIST)
    args = parser.parse_args(argv)

    root = args.root.resolve()
    denylist_path = args.denylist.resolve()
    if not denylist_path.exists():
        print(f"Error: denylist tidak ditemukan di {denylist_path}", file=sys.stderr)
        return 1

    denylist = load_denylist(denylist_path)
    hits = scan_files(root, denylist)
    if hits:
        print(f"GAGAL: Ditemukan {len(hits)} konten prototipe di luar design/ dan _input/:", file=sys.stderr)
        for rel, lineno, term in hits:
            print(f"  - {rel}:{lineno}: cocok dengan '{term}'", file=sys.stderr)
        return 1

    print(f"OK: 0 konten prototipe ditemukan ({len(denylist)} entri denylist diperiksa).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
