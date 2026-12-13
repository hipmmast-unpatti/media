#!/usr/bin/env python3
"""Periksa otorisasi Pull Request konten HIPMMAST Media.

Aturan:
- PR_AUTHOR yang tercatat di config.toml [extra].admin_logins boleh mengubah apa pun
  (tetap divalidasi oleh scripts/validate.py).
- Penulis non-admin hanya boleh menambah/mengubah file di dalam
  content/artikel/<slug>/, tidak boleh menghapus/mengganti nama, dan article
  author_id harus cocok dengan penulis yang github_login-nya sama dengan PR_AUTHOR.
- author_id dan slug artikel yang sudah ada tidak boleh berubah.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class ChangedFile:
    status: str  # A, M, D, R...
    path: str
    old_path: str | None = None


def split_front_matter(text: str) -> dict:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "+++":
        return {}
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "+++":
            try:
                return tomllib.loads("".join(lines[1:idx]))
            except tomllib.TOMLDecodeError:
                return {}
    return {}


def article_slug_from_path(rel_path: str) -> str | None:
    parts = Path(rel_path).parts
    if len(parts) >= 4 and parts[0] == "content" and parts[1] == "artikel":
        return parts[2]
    return None


def article_index_path(slug: str) -> str:
    return f"content/artikel/{slug}/index.md"


def git_show(repo_root: Path, ref: str, rel_path: str) -> str | None:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), "show", f"{ref}:{rel_path}"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return None
    return proc.stdout


def get_changed_files(repo_root: Path, base_ref: str, head_ref: str) -> list[ChangedFile]:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), "diff", "--name-status", "--find-renames", base_ref, head_ref],
        capture_output=True,
        text=True,
        check=True,
    )
    items: list[ChangedFile] = []
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        cols = line.split("\t")
        status = cols[0]
        if status.startswith("R") and len(cols) >= 3:
            items.append(ChangedFile(status="R", old_path=cols[1], path=cols[2]))
        elif len(cols) >= 2:
            items.append(ChangedFile(status=status[0], path=cols[1]))
    return items


def load_author_logins(root: Path) -> dict[str, set[str]]:
    """Map github_login (lowercase) -> set of author_id from a checkout."""
    mapping: dict[str, set[str]] = {}
    penulis_dir = root / "content" / "penulis"
    if not penulis_dir.exists():
        return mapping
    for path in sorted(penulis_dir.glob("*.md")):
        data = split_front_matter(path.read_text(encoding="utf-8"))
        extra = data.get("extra")
        if not isinstance(extra, dict):
            continue
        author_id = extra.get("author_id", path.stem)
        login = extra.get("github_login", "")
        if not isinstance(author_id, str) or not author_id:
            continue
        if not isinstance(login, str) or not login.strip():
            continue
        mapping.setdefault(login.strip().lower(), set()).add(author_id)
    return mapping


def merge_author_logins(base: dict[str, set[str]], head: dict[str, set[str]]) -> dict[str, set[str]]:
    merged = {login: set(ids) for login, ids in base.items()}
    for login, ids in head.items():
        merged.setdefault(login, set()).update(ids)
    return merged


def check_pr_changes(
    *,
    pr_author: str,
    admin_logins: list[str],
    changes: list[ChangedFile],
    get_base_text,
    get_head_text,
    author_logins: dict[str, set[str]] | None = None,
) -> list[str]:
    errors: list[str] = []
    author_norm = pr_author.strip().lower()
    admins_norm = {a.strip().lower() for a in admin_logins if isinstance(a, str) and a.strip()}
    if not author_norm:
        return ["ERROR [PR_AUTHOR]: Username GitHub penulis Pull Request tidak tersedia; otorisasi tidak dapat diperiksa."]
    if author_norm in admins_norm:
        # Admin boleh mengubah apa pun; validasi konten tetap dilakukan terpisah.
        return errors

    login_authors = set((author_logins or {}).get(author_norm, set()))

    for ch in changes:
        path = ch.path
        if ch.status == "R":
            errors.append(
                f"ERROR [{ch.old_path} -> {path}]: Penamaan ulang atau pemindahan file ditolak; penulis non-admin tidak boleh mengganti nama file/folder artikel."
            )
            continue

        if ch.status == "D":
            errors.append(
                f"ERROR [{path}]: Penghapusan file ditolak; penulis non-admin tidak boleh menghapus artikel. Gunakan draft = true (Tarik dari publik) atau ajukan hapus permanen kepada admin."
            )
            continue

        slug = article_slug_from_path(path)
        if slug is None:
            errors.append(
                f"ERROR [{path}]: File di luar content/artikel/<slug>/ ditolak; penulis non-admin hanya boleh mengubah file artikel miliknya sendiri."
            )
            continue

        index_path = article_index_path(slug)
        if ch.status == "A":
            head_raw = get_head_text(index_path)
            head_fm = split_front_matter(head_raw) if head_raw else {}
            if not head_fm:
                errors.append(
                    f"ERROR [{path}]: Artikel baru '{slug}' harus memiliki file {index_path} yang valid."
                )
                continue
            article_fm = head_fm
        else:
            base_raw = get_base_text(index_path)
            base_fm = split_front_matter(base_raw) if base_raw else {}
            head_raw = get_head_text(index_path)
            head_fm = split_front_matter(head_raw) if head_raw else {}
            if not base_fm:
                errors.append(
                    f"ERROR [{path}]: Artikel '{slug}' tidak ditemukan pada versi BASE ({index_path}); penulis non-admin tidak boleh membuat artikel lewat perubahan ini."
                )
                continue
            article_fm = base_fm

        extra = article_fm.get("extra") if isinstance(article_fm.get("extra"), dict) else {}
        author_id = extra.get("author_id") if isinstance(extra, dict) else None
        if not isinstance(author_id, str) or not author_id:
            errors.append(
                f"ERROR [{path}]: Artikel '{slug}' tidak memiliki extra.author_id yang valid."
            )
            continue

        if not login_authors:
            errors.append(
                f"ERROR [{path}]: Akun GitHub '{pr_author}' tidak terdaftar pada extra.github_login penulis mana pun; perubahan ditolak."
            )
            continue

        if author_id not in login_authors:
            errors.append(
                f"ERROR [{path}]: Artikel '{slug}' memiliki author_id '{author_id}', bukan milik penulis dengan github_login '{pr_author}'."
            )
            continue

        if ch.status != "A":
            base_slug = article_fm.get("slug")
            head_slug = head_fm.get("slug") if head_fm else None
            if base_slug and head_slug and base_slug != head_slug:
                errors.append(
                    f"ERROR [{path}] (slug): Slug artikel '{base_slug}' tidak boleh diubah menjadi '{head_slug}'."
                )
            head_extra = head_fm.get("extra") if isinstance(head_fm.get("extra"), dict) else {}
            head_author_id = head_extra.get("author_id") if isinstance(head_extra, dict) else None
            if head_author_id and head_author_id != author_id:
                errors.append(
                    f"ERROR [{path}] (extra.author_id): author_id artikel tidak boleh diubah dari '{author_id}' menjadi '{head_author_id}'."
                )

    return errors


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Periksa otorisasi PR konten HIPMMAST Media.")
    parser.add_argument("--repo-root", type=Path, default=ROOT, help="Checkout PR (tempat git diff dijalankan).")
    parser.add_argument(
        "--base-root",
        type=Path,
        default=None,
        help="Checkout BASE (config.toml dan content/penulis yang dipercaya). Default: --repo-root.",
    )
    parser.add_argument("--base-ref", default=os.environ.get("BASE_REF", "origin/main"))
    parser.add_argument("--head-ref", default="HEAD")
    parser.add_argument("--pr-author", default=os.environ.get("PR_AUTHOR", ""))
    args = parser.parse_args(argv)

    repo_root = args.repo_root.resolve()
    base_root = args.base_root.resolve() if args.base_root else repo_root
    cfg_path = base_root / "config.toml"
    cfg = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
    admin_logins = cfg.get("extra", {}).get("admin_logins", [])
    if not isinstance(admin_logins, list):
        admin_logins = []

    author_logins = merge_author_logins(
        load_author_logins(base_root),
        load_author_logins(repo_root),
    )

    changes = get_changed_files(repo_root, args.base_ref, args.head_ref)
    errors = check_pr_changes(
        pr_author=args.pr_author,
        admin_logins=admin_logins,
        changes=changes,
        get_base_text=lambda p: git_show(repo_root, args.base_ref, p),
        get_head_text=lambda p: git_show(repo_root, args.head_ref, p),
        author_logins=author_logins,
    )

    if errors:
        is_ci = bool(os.environ.get("GITHUB_ACTIONS"))
        for err in errors:
            if is_ci:
                print(f"::error title=Aturan PR dilanggar::{err}", file=sys.stderr)
            print(err, file=sys.stderr)
        return 1

    print(
        f"Aturan PR lolos ({len(changes)} file berubah diperiksa untuk PR_AUTHOR='{args.pr_author}')."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
