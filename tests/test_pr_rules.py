"""Unit tests for scripts/check_pr_rules.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_pr_rules  # noqa: E402

ARTICLE_PATH = "content/artikel/uji-satu/index.md"
AUTHOR_LOGINS = {
    "penulis-satu": {"2023101"},
    "penulis-dua": {"2023102"},
}


def article_toml(slug: str, author_id: str = "2023101", draft: bool = False) -> str:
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
        f'author_id = "{author_id}"\n'
        'cover = "cover.png"\n'
        'cover_alt = "Sampul uji"\n'
        "+++\n\nIsi artikel.\n"
    )


def getters(base: dict[str, str] | None = None, head: dict[str, str] | None = None):
    base = base or {}
    head = head or {}
    return (
        lambda path: base.get(path),
        lambda path: head.get(path),
    )


def run_check(
    *,
    pr_author: str,
    changes: list[check_pr_rules.ChangedFile],
    base: dict[str, str] | None = None,
    head: dict[str, str] | None = None,
    admin_logins: list[str] | None = None,
    author_logins: dict[str, set[str]] | None = None,
) -> list[str]:
    get_base_text, get_head_text = getters(base, head)
    return check_pr_rules.check_pr_changes(
        pr_author=pr_author,
        admin_logins=admin_logins if admin_logins is not None else ["admin-satu"],
        changes=changes,
        get_base_text=get_base_text,
        get_head_text=get_head_text,
        author_logins=AUTHOR_LOGINS if author_logins is None else author_logins,
    )


class PrRulesTestCase(unittest.TestCase):
    def test_author_can_create_and_edit_own_article(self) -> None:
        errs_create = run_check(
            pr_author="Penulis-Satu",
            changes=[check_pr_rules.ChangedFile(status="A", path=ARTICLE_PATH)],
            head={ARTICLE_PATH: article_toml("uji-satu")},
        )
        self.assertEqual(errs_create, [])

        errs_edit = run_check(
            pr_author="penulis-satu",
            changes=[check_pr_rules.ChangedFile(status="M", path=ARTICLE_PATH)],
            base={ARTICLE_PATH: article_toml("uji-satu")},
            head={ARTICLE_PATH: article_toml("uji-satu", draft=True)},
        )
        self.assertEqual(errs_edit, [])

    def test_author_cannot_edit_other_authors_article(self) -> None:
        errs = run_check(
            pr_author="penulis-satu",
            changes=[check_pr_rules.ChangedFile(status="M", path=ARTICLE_PATH)],
            base={ARTICLE_PATH: article_toml("uji-satu", author_id="2023102")},
            head={ARTICLE_PATH: article_toml("uji-satu", author_id="2023102")},
        )
        self.assertTrue(any("bukan milik penulis" in e for e in errs))

    def test_wrong_author_id_on_create_is_rejected(self) -> None:
        errs = run_check(
            pr_author="penulis-satu",
            changes=[check_pr_rules.ChangedFile(status="A", path=ARTICLE_PATH)],
            head={ARTICLE_PATH: article_toml("uji-satu", author_id="2023102")},
        )
        self.assertTrue(any("bukan milik penulis" in e for e in errs))

    def test_file_outside_article_folder_is_rejected(self) -> None:
        path = "content/agenda/agenda-uji.md"
        errs = run_check(
            pr_author="penulis-satu",
            changes=[check_pr_rules.ChangedFile(status="A", path=path)],
            head={path: "+++\ntitle = \"Agenda\"\n+++\n"},
        )
        self.assertTrue(any("di luar content/artikel/<slug>/" in e for e in errs))

    def test_deletion_is_rejected(self) -> None:
        errs = run_check(
            pr_author="penulis-satu",
            changes=[check_pr_rules.ChangedFile(status="D", path=ARTICLE_PATH)],
            base={ARTICLE_PATH: article_toml("uji-satu")},
        )
        self.assertTrue(any("Penghapusan file ditolak" in e for e in errs))

    def test_rename_is_rejected(self) -> None:
        new_path = "content/artikel/uji-dua/index.md"
        errs = run_check(
            pr_author="penulis-satu",
            changes=[
                check_pr_rules.ChangedFile(status="R", old_path=ARTICLE_PATH, path=new_path)
            ],
            base={ARTICLE_PATH: article_toml("uji-satu")},
            head={new_path: article_toml("uji-dua")},
        )
        self.assertTrue(any("Penamaan ulang" in e for e in errs))

    def test_admin_is_allowed_to_change_anything(self) -> None:
        errs = run_check(
            pr_author="Admin-Satu",
            admin_logins=["admin-satu"],
            changes=[
                check_pr_rules.ChangedFile(status="D", path=ARTICLE_PATH),
                check_pr_rules.ChangedFile(status="M", path="config.toml"),
                check_pr_rules.ChangedFile(status="A", path="content/penulis/2023109.md"),
            ],
            base={ARTICLE_PATH: article_toml("uji-satu")},
        )
        self.assertEqual(errs, [])

    def test_unknown_login_is_rejected(self) -> None:
        errs = run_check(
            pr_author="tidak-dikenal",
            changes=[check_pr_rules.ChangedFile(status="A", path=ARTICLE_PATH)],
            head={ARTICLE_PATH: article_toml("uji-satu")},
        )
        self.assertTrue(any("tidak terdaftar" in e for e in errs))

    def test_author_id_and_slug_cannot_change_on_edit(self) -> None:
        changes = [check_pr_rules.ChangedFile(status="M", path=ARTICLE_PATH)]
        base = {ARTICLE_PATH: article_toml("uji-satu", author_id="2023101")}

        errs_slug = run_check(
            pr_author="penulis-satu",
            changes=changes,
            base=base,
            head={ARTICLE_PATH: article_toml("uji-ganti", author_id="2023101")},
        )
        self.assertTrue(any("Slug artikel" in e for e in errs_slug))

        errs_author = run_check(
            pr_author="penulis-satu",
            changes=changes,
            base=base,
            head={ARTICLE_PATH: article_toml("uji-satu", author_id="2023102")},
            author_logins={"penulis-satu": {"2023101", "2023102"}},
        )
        self.assertTrue(any("author_id artikel tidak boleh diubah" in e for e in errs_author))

    def test_git_diff_integration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Tester"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "noreply@github.com"], cwd=repo, check=True)

            (repo / "config.toml").write_text(
                '[extra]\nadmin_logins = ["ketua"]\n', encoding="utf-8"
            )
            penulis = repo / "content/penulis/2023101.md"
            penulis.parent.mkdir(parents=True)
            penulis.write_text(
                "+++\ntitle = \"Penulis Uji\"\nslug = \"2023101\"\n"
                "[extra]\nauthor_id = \"2023101\"\nbidang = \"Bidang Uji\"\njabatan = \"Anggota\"\nangkatan = 2023\n"
                "role = \"author\"\ngithub_login = \"penulis-satu\"\n+++\n",
                encoding="utf-8",
            )
            art = repo / ARTICLE_PATH
            art.parent.mkdir(parents=True)
            art.write_text(article_toml("uji-satu"), encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=repo, check=True, capture_output=True)

            subprocess.run(["git", "checkout", "-b", "pr-branch"], cwd=repo, check=True, capture_output=True)
            art.write_text(article_toml("uji-satu", draft=True), encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-m", "withdraw"], cwd=repo, check=True, capture_output=True)

            changes = check_pr_rules.get_changed_files(repo, "main", "HEAD")
            self.assertEqual(len(changes), 1)
            errs = run_check(
                pr_author="penulis-satu",
                changes=changes,
                base={ARTICLE_PATH: check_pr_rules.git_show(repo, "main", ARTICLE_PATH) or ""},
                head={ARTICLE_PATH: check_pr_rules.git_show(repo, "HEAD", ARTICLE_PATH) or ""},
            )
            self.assertEqual(errs, [])

            errs_unknown = run_check(
                pr_author="orang-lain",
                changes=changes,
                base={ARTICLE_PATH: check_pr_rules.git_show(repo, "main", ARTICLE_PATH) or ""},
                head={ARTICLE_PATH: check_pr_rules.git_show(repo, "HEAD", ARTICLE_PATH) or ""},
            )
            self.assertTrue(errs_unknown)


if __name__ == "__main__":
    unittest.main()
