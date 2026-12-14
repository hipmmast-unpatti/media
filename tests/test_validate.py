"""Unit tests for scripts/validate.py and tests/fixtures-validate/."""

from __future__ import annotations

import re
import shutil
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate  # noqa: E402

FIXTURES_DIR = ROOT / "tests" / "fixtures-validate"

EXPECTED_INVALID_FIELDS = {
    "article-slug-mismatch": ("slug", "harus sama dengan nama folder"),
    "article-slug-not-kebab": ("slug", "kebab-case"),
    "article-description-too-long": ("description", "200 karakter"),
    "article-invalid-category": ("taxonomies.kategori", "tidak terdaftar"),
    "article-multiple-categories": ("taxonomies.kategori", "tepat satu"),
    "article-unknown-author": ("extra.author_id", "tidak ditemukan"),
    "article-missing-cover": ("extra.cover", "tidak ditemukan"),
    "article-cover-too-large": ("extra.cover", "500 KB"),
    "article-missing-cover-alt": ("extra.cover_alt", "wajib diisi"),
    "article-unknown-key": ("extra.kunci_asing", "tidak dikenal"),
    "article-bad-date": ("date", "tanggal valid"),
    "article-stray-file": ("struktur", "page bundle"),
    "author-bad-id": ("extra.author_id", "7 digit"),
    "author-id-filename-mismatch": ("extra.author_id", "sama dengan nama file"),
    "author-bad-angkatan": ("extra.angkatan", "bilangan bulat"),
    "author-bad-role": ("extra.role", "salah satu dari"),
    "author-bio-too-long": ("extra.bio", "160 karakter"),
    "author-handle-with-at": ("extra.instagram", "username polos"),
    "author-missing-github-login": ("extra.github_login", "wajib diisi"),
    "author-invalid-github-login": ("extra.github_login", "username GitHub valid"),
    "author-duplicate-github-login": ("extra.github_login", "duplikat"),
    "article-editor-pick": ("extra.editor_pick", "tidak dikenal"),
    "sorotan-unknown-slug": ("slugs", "tidak ditemukan"),
    "sorotan-duplicate-slug": ("slugs", "duplikat"),
    "sorotan-draft": ("slugs", "berstatus draf"),
    "sorotan-too-many": ("slugs", "melebihi batas maksimal"),
    "agenda-missing-location": ("extra.location", "wajib diisi"),
    "pengumuman-bad-pinned": ("extra.pinned", "boolean"),
    "content-file-over-1mb": ("ukuran_file", "1 MB"),
}


class ValidateTestCase(unittest.TestCase):
    def test_real_repo_passes_standard_and_fails_release(self) -> None:
        errs = validate.validate_repo(ROOT, release=False)
        self.assertEqual(errs, [], f"Unexpected errors on real repo: {errs}")

        placeholder_dir = FIXTURES_DIR / "release-placeholder"
        self.assertEqual(
            validate.validate_repo(placeholder_dir, release=False),
            [],
            "Fixture placeholder harus lolos validasi standar.",
        )
        rel_errs = validate.validate_repo(placeholder_dir, release=True)
        fields = {e.field for e in rel_errs}
        self.assertEqual(
            fields,
            {"extra.placeholder", "extra.github_owner", "extra.admin_logins"},
            f"Mode rilis harus mendeteksi seluruh placeholder. Got: {rel_errs}",
        )

    def test_real_repo_passes_release_after_about_placeholder_removed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp) / "site"
            tmp_root.mkdir()
            shutil.copy2(ROOT / "config.toml", tmp_root / "config.toml")
            shutil.copytree(ROOT / "content", tmp_root / "content")
            shutil.copytree(ROOT / "data", tmp_root / "data")

            about = tmp_root / "content" / "organisasi" / "tentang.md"
            self.assertTrue(about.is_file(), f"Halaman about tidak ditemukan: {about}")
            about.write_text(
                re.sub(
                    r"(?m)^placeholder\s*=\s*true\s*$",
                    "placeholder = false",
                    about.read_text(encoding="utf-8"),
                ),
                encoding="utf-8",
            )

            self.assertEqual(validate.validate_repo(tmp_root, release=True), [])

    def test_valid_fixture_passes_standard_and_release(self) -> None:
        valid_dir = FIXTURES_DIR / "valid"
        self.assertEqual(validate.validate_repo(valid_dir, release=False), [])
        self.assertEqual(validate.validate_repo(valid_dir, release=True), [])

    def test_all_invalid_fixtures_fail_with_indonesian_message(self) -> None:
        invalid_dir = FIXTURES_DIR / "invalid"
        found_cases = {p.name for p in invalid_dir.iterdir() if p.is_dir()}
        self.assertEqual(found_cases, set(EXPECTED_INVALID_FIELDS.keys()))

        for case_name, (expected_field, expected_phrase) in EXPECTED_INVALID_FIELDS.items():
            with self.subTest(case=case_name):
                errs = validate.validate_repo(invalid_dir / case_name, release=False)
                self.assertTrue(errs, f"Expected validation failure for {case_name}")
                matching = [
                    e for e in errs
                    if e.field == expected_field and expected_phrase.lower() in e.message.lower()
                ]
                self.assertTrue(
                    matching,
                    f"Case {case_name} did not report ({expected_field}) containing '{expected_phrase}'. Got: {errs}",
                )

    def test_pii_and_secrets_and_release_fixture_flags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp) / "site"
            shutil.copytree(FIXTURES_DIR / "valid", tmp_root)

            # Construct synthetic test values dynamically so no PII/secret literals live in test source
            email_val = "uji-kontak" + "@" + "contoh.invalid"
            author_file = tmp_root / "content" / "penulis" / "2023101.md"
            orig_author = author_file.read_text(encoding="utf-8")
            author_file.write_text(orig_author + f"\nKontak: {email_val}\n", encoding="utf-8")
            errs = validate.validate_repo(tmp_root, release=False)
            self.assertTrue(any(e.field == "body" and "email" in e.message.lower() for e in errs))

            # Phone pattern in author body
            phone_val = "+62" + "812" + "99887766"
            author_file.write_text(orig_author + f"\nHubungi {phone_val}\n", encoding="utf-8")
            errs = validate.validate_repo(tmp_root, release=False)
            self.assertTrue(any(e.field == "body" and "telepon" in e.message.lower() for e in errs))
            author_file.write_text(orig_author, encoding="utf-8")

            # Secret token pattern in content
            fake_tok = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2"
            art_file = tmp_root / "content" / "artikel" / "artikel-uji-valid" / "index.md"
            orig_art = art_file.read_text(encoding="utf-8")
            art_file.write_text(orig_art + f"\n{fake_tok}\n", encoding="utf-8")
            errs = validate.validate_repo(tmp_root, release=False)
            self.assertTrue(any(e.field == "rahasia" for e in errs))

            # Fixture flag rejected in release mode
            art_file.write_text(
                orig_art.replace(
                    'cover_alt = "Gambar uji berwarna indigo."',
                    'cover_alt = "Gambar uji berwarna indigo."\nfixture = true',
                ),
                encoding="utf-8",
            )
            self.assertEqual(validate.validate_repo(tmp_root, release=False), [])
            rel_errs = validate.validate_repo(tmp_root, release=True)
            self.assertTrue(any(e.field == "extra.fixture" for e in rel_errs))


if __name__ == "__main__":
    unittest.main()
