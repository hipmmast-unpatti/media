"""Unit tests for scripts/check_no_prototype.py."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_no_prototype  # noqa: E402


class NoPrototypeTestCase(unittest.TestCase):
    def test_real_repo_has_zero_prototype_hits(self) -> None:
        denylist = check_no_prototype.load_denylist(ROOT / "design" / "prototype-denylist.txt")
        self.assertGreater(len(denylist), 20)
        hits = check_no_prototype.scan_files(ROOT, denylist)
        self.assertEqual(hits, [], f"Prototype hits found: {hits}")

    def test_detects_prototype_leak_and_ignores_design_dir(self) -> None:
        denylist = check_no_prototype.load_denylist(ROOT / "design" / "prototype-denylist.txt")
        sample_term = denylist[-1]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            (tmp_root / "design").mkdir()
            (tmp_root / "design" / "sample.html").write_text(sample_term, encoding="utf-8")
            (tmp_root / "content").mkdir()
            (tmp_root / "content" / "leak.md").write_text(f"Teks uji {sample_term}", encoding="utf-8")

            hits = check_no_prototype.scan_files(tmp_root, [sample_term])
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0][0].as_posix(), "content/leak.md")


if __name__ == "__main__":
    unittest.main()
