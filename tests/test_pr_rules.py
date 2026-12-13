"""Unit tests for scripts/check_pr_rules.py."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_pr_rules  # noqa: E402


def article_toml(slug: str, draft: bool = False, editor_pick: bool = False) -> str:
    return (
        "+++\n"
        'title = "Artikel Uji"\n'
        'description = "Ringkasan uji"\n'
        "date = 2026-12-01\n"
        f'slug = "{slug}"\n'
        f"draft = {str(draft).lower()}\n"
        "[taxonomies]\n"
        'kategori = ["kampus"]\n'
        "[extra]\n"
        'author_id = "a-0001"\n'
        'cover = "cover.png"\n'
        'cover_alt = "Sampul uji"\n'
        f"editor_pick = {str(editor_pick).lower()}\n"
        "+++\n\nIsi artikel.\n"
    )


class PrRulesTestCase(unittest.TestCase):
    def test_editor_pick_only_admins(self) -> None:
        path = "content/artikel/uji-satu/index.md"
        changes = [check_pr_rules.ChangedFile(status="A", path=path)]

        errs_author = check_pr_rules.check_pr_changes(
            pr_author="penulis-biasa",
            admin_logins=["AdminSatu"],
            changes=changes,
            get_base_text=lambda _p: None,
            get_head_text=lambda _p: article_toml("uji-satu", editor_pick=True),
        )
        self.assertTrue(any("editor_pick" in e for e in errs_author))

        errs_admin = check_pr_rules.check_pr_changes(
            pr_author="adminsatu",
            admin_logins=["AdminSatu"],
            changes=changes,
            get_base_text=lambda _p: None,
            get_head_text=lambda _p: article_toml("uji-satu", editor_pick=True),
        )
        self.assertEqual(errs_admin, [])

    def test_published_slug_and_folder_immutable(self) -> None:
        path = "content/artikel/uji-satu/index.md"
        errs_slug = check_pr_rules.check_pr_changes(
            pr_author="admin-satu",
            admin_logins=["admin-satu"],
            changes=[check_pr_rules.ChangedFile(status="M", path=path)],
            get_base_text=lambda _p: article_toml("uji-satu", draft=False),
            get_head_text=lambda _p: article_toml("uji-ganti", draft=False),
        )
        self.assertTrue(any("Slug artikel" in e for e in errs_slug))

        errs_rename = check_pr_rules.check_pr_changes(
            pr_author="admin-satu",
            admin_logins=["admin-satu"],
            changes=[
                check_pr_rules.ChangedFile(
                    status="R",
                    old_path="content/artikel/uji-satu/index.md",
                    path="content/artikel/uji-dua/index.md",
                )
            ],
            get_base_text=lambda _p: article_toml("uji-satu", draft=False),
            get_head_text=lambda _p: article_toml("uji-dua", draft=False),
        )
        self.assertTrue(any("Nama folder artikel" in e for e in errs_rename))

    def test_delete_allowed_only_for_admins_while_withdraw_allowed_for_author(self) -> None:
        path = "content/artikel/uji-satu/index.md"
        errs_del_author = check_pr_rules.check_pr_changes(
            pr_author="penulis-biasa",
            admin_logins=["admin-satu"],
            changes=[check_pr_rules.ChangedFile(status="D", path=path)],
            get_base_text=lambda _p: article_toml("uji-satu", draft=False),
            get_head_text=lambda _p: None,
        )
        self.assertTrue(any("Penghapusan file artikel" in e for e in errs_del_author))

        errs_del_admin = check_pr_rules.check_pr_changes(
            pr_author="admin-satu",
            admin_logins=["admin-satu"],
            changes=[check_pr_rules.ChangedFile(status="D", path=path)],
            get_base_text=lambda _p: article_toml("uji-satu", draft=False),
            get_head_text=lambda _p: None,
        )
        self.assertEqual(errs_del_admin, [])

        errs_withdraw = check_pr_rules.check_pr_changes(
            pr_author="penulis-biasa",
            admin_logins=["admin-satu"],
            changes=[check_pr_rules.ChangedFile(status="M", path=path)],
            get_base_text=lambda _p: article_toml("uji-satu", draft=False),
            get_head_text=lambda _p: article_toml("uji-satu", draft=True),
        )
        self.assertEqual(errs_withdraw, [])

    def test_git_diff_integration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Tester"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "noreply@github.com"], cwd=repo, check=True)

            (repo / "config.toml").write_text('[extra]\nadmin_logins = ["ketua"]\n', encoding="utf-8")
            art = repo / "content/artikel/berita-uji/index.md"
            art.parent.mkdir(parents=True)
            art.write_text(article_toml("berita-uji", draft=False, editor_pick=False), encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=repo, check=True, capture_output=True)

            subprocess.run(["git", "checkout", "-b", "pr-branch"], cwd=repo, check=True, capture_output=True)
            art.write_text(article_toml("berita-uji", draft=False, editor_pick=True), encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-m", "try editor pick"], cwd=repo, check=True, capture_output=True)

            changes = check_pr_rules.get_changed_files(repo, "main", "HEAD")
            errs = check_pr_rules.check_pr_changes(
                pr_author="penulis-biasa",
                admin_logins=["ketua"],
                changes=changes,
                get_base_text=lambda p: check_pr_rules.git_show(repo, "main", p),
                get_head_text=lambda p: check_pr_rules.git_show(repo, "HEAD", p),
            )
            self.assertTrue(errs)


if __name__ == "__main__":
    unittest.main()
