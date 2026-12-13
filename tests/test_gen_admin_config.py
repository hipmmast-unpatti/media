"""Unit tests for scripts/gen_admin_config.py (owner + per-author CMS)."""

from __future__ import annotations

import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gen_admin_config  # noqa: E402

TEMPLATE = """<!DOCTYPE html>
<html lang="id"><head><title>__AUTHOR_NAME__</title>
<meta name="robots" content="noindex, nofollow">
<link href="./config.yml" type="text/yaml" rel="cms-config-url">
</head><body><h1>__AUTHOR_NAME__ (__AUTHOR_ID__)</h1>
<script src="../../admin/sveltia-cms.js" defer></script></body></html>
"""


def penulis_md(title: str, author_id: str, role: str, login: str) -> str:
    return (
        "+++\n"
        f'title = "{title}"\n'
        f'slug = "{author_id}"\n'
        "\n[extra]\n"
        f'author_id = "{author_id}"\n'
        'divisi = "Divisi Uji"\n'
        "angkatan = 2023\n"
        f'role = "{role}"\n'
        f'github_login = "{login}"\n'
        'bio = ""\ninstagram = ""\ntiktok = ""\nanggota_id = ""\n'
        "+++\n"
    )


CONFIG_TOML = textwrap.dedent(
    """
    base_url = "https://example.test/media"
    title = "HIPMMAST Media"

    [extra]
    site_name = "HIPMMAST Media"
    github_owner = "pemilik-uji"
    github_repo = "hipmmast-media"
    branch = "main"
    sorotan_max = 4
    admin_logins = ["admin-uji"]

    [[extra.kategori]]
    slug = "kampus"
    nama = "Kampus"

    [[extra.kategori]]
    slug = "opini"
    nama = "Opini"
    """
)


def build_root(tmp: Path) -> Path:
    root = tmp / "site"
    root.mkdir()
    (root / "config.toml").write_text(CONFIG_TOML, encoding="utf-8")
    (root / "data").mkdir()
    (root / "data/sorotan.toml").write_text("slugs = []\n", encoding="utf-8")
    penulis = root / "content/penulis"
    penulis.mkdir(parents=True)
    (penulis / "a-0001.md").write_text(
        penulis_md("Penulis Satu", "a-0001", "author", "penulis-satu"), encoding="utf-8"
    )
    (penulis / "a-0002.md").write_text(
        penulis_md("Admin Dua", "a-0002", "admin", "admin-dua"), encoding="utf-8"
    )
    (penulis / "redaksi.md").write_text(
        penulis_md("Redaksi", "redaksi", "redaksi", ""), encoding="utf-8"
    )
    tulis = root / "static/tulis"
    tulis.mkdir(parents=True)
    (tulis / "template.html").write_text(TEMPLATE, encoding="utf-8")
    return root


class GenAdminConfigTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = build_root(Path(self._tmp.name))
        self.assertEqual(gen_admin_config.main(["--root", str(self.root)]), 0)
        self.owner = (self.root / "static/admin/config.yml").read_text(encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _author_config(self, author_id: str = "a-0001") -> str:
        return (self.root / "static/tulis" / author_id / "config.yml").read_text(encoding="utf-8")

    def test_owner_config_has_simple_and_editorial_workflow(self) -> None:
        self.assertIn("publish_mode: simple", self.owner)
        self.assertIn("publish_mode: editorial_workflow", self.owner)
        self.assertIn("repo: \"pemilik-uji/hipmmast-media\"", self.owner)
        self.assertIn("auth_methods:\n    - token", self.owner)

    def test_owner_article_is_view_delete_only_and_readonly(self) -> None:
        self.assertIn("create: false", self.owner)
        self.assertIn("delete: true", self.owner)
        self.assertNotIn("readonly: false", self.owner)
        self.assertIn("readonly: true", self.owner)
        self.assertNotIn("editor_pick", self.owner)

    def test_owner_has_sorotan_file_collection_with_max(self) -> None:
        self.assertIn("name: sorotan", self.owner)
        self.assertIn("file: data/sorotan.toml", self.owner)
        self.assertIn("max: 4", self.owner)
        self.assertIn("allow_reorder: true", self.owner)
        self.assertIn("widget: relation", self.owner)

    def test_owner_includes_metadata_collections(self) -> None:
        for name in ("penulis", "agenda", "pengumuman", "halaman"):
            self.assertIn(f"name: {name}", self.owner)

    def test_per_author_page_is_generated_only_for_role_author(self) -> None:
        self.assertTrue((self.root / "static/tulis/a-0001/index.html").is_file())
        self.assertFalse((self.root / "static/tulis/a-0002").exists())
        self.assertFalse((self.root / "static/tulis/redaksi").exists())

    def test_per_author_page_shares_bundle_and_sets_config_link(self) -> None:
        page = (self.root / "static/tulis/a-0001/index.html").read_text(encoding="utf-8")
        self.assertIn('rel="cms-config-url"', page)
        self.assertIn('href="./config.yml"', page)
        self.assertIn("../../admin/sveltia-cms.js", page)
        self.assertIn("Penulis Satu", page)
        self.assertIn("a-0001", page)
        self.assertNotIn("__AUTHOR_", page)
        self.assertIn('name="robots" content="noindex, nofollow"', page)

    def test_author_config_is_filtered_and_editorial(self) -> None:
        cfg = self._author_config()
        self.assertIn("create: true", cfg)
        self.assertIn("delete: false", cfg)
        self.assertIn("filter:\n      field: \"extra.author_id\"\n      value: \"a-0001\"", cfg)
        self.assertIn("type: editorial_workflow", cfg)
        self.assertIn("allow_incomplete_drafts: false", cfg)
        self.assertIn("default: \"a-0001\"", cfg)
        self.assertIn("readonly: true", cfg)
        self.assertNotIn("editor_pick", cfg)

    def test_author_config_has_no_metadata_collections(self) -> None:
        cfg = self._author_config()
        for name in ("name: penulis", "name: agenda", "name: pengumuman", "name: halaman", "name: sorotan"):
            self.assertNotIn(name, cfg)


if __name__ == "__main__":
    unittest.main()
