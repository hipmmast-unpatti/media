#!/usr/bin/env python3
"""Periksa aturan Pull Request: editor_pick admin-only, slug/folder permanen, dan penghapusan artikel."""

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
            return tomllib.loads("".join(lines[1:idx]))
    return {}


def is_article_index(rel_path: str) -> bool:
    parts = Path(rel_path).parts
    return len(parts) == 4 and parts[0] == "content" and parts[1] == "artikel" and parts[3] == "index.md"


def article_folder_from_path(rel_path: str) -> str:
    return Path(rel_path).parts[2]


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


def check_pr_changes(
    *,
    pr_author: str,
    admin_logins: list[str],
    changes: list[ChangedFile],
    get_base_text,
    get_head_text,
) -> list[str]:
    errors: list[str] = []
    author_norm = pr_author.strip().lower()
    admins_norm = {a.strip().lower() for a in admin_logins if isinstance(a, str) and a.strip()}
    is_admin = bool(author_norm) and author_norm in admins_norm

    deleted_articles: dict[str, dict] = {}
    added_articles: dict[str, dict] = {}

    for ch in changes:
        if ch.status == "R":
            if ch.old_path and is_article_index(ch.old_path):
                base_raw = get_base_text(ch.old_path)
                base_fm = split_front_matter(base_raw) if base_raw else {}
                if base_fm.get("draft") is False:
                    errors.append(
                        f"ERROR [{ch.old_path} -> {ch.path}]: Nama folder artikel yang sudah terbit tidak boleh diubah."
                    )
            if is_article_index(ch.path):
                head_raw = get_head_text(ch.path)
                head_fm = split_front_matter(head_raw) if head_raw else {}
                if head_fm.get("extra", {}).get("editor_pick") is True and not is_admin:
                    errors.append(
                        f"ERROR [{ch.path}] (extra.editor_pick): Hanya admin (admin_logins) yang boleh menyetel editor_pick = true."
                    )
            continue

        if not is_article_index(ch.path):
            continue

        if ch.status == "D":
            base_raw = get_base_text(ch.path)
            base_fm = split_front_matter(base_raw) if base_raw else {}
            deleted_articles[ch.path] = base_fm
            if not is_admin:
                errors.append(
                    f"ERROR [{ch.path}]: Penghapusan file artikel hanya diizinkan untuk admin. Penulis biasa harus menyetel 'draft = true' (Tarik dari publik)."
                )
        elif ch.status == "A":
            head_raw = get_head_text(ch.path)
            head_fm = split_front_matter(head_raw) if head_raw else {}
            added_articles[ch.path] = head_fm
            if head_fm.get("extra", {}).get("editor_pick") is True and not is_admin:
                errors.append(
                    f"ERROR [{ch.path}] (extra.editor_pick): Hanya admin (admin_logins) yang boleh menyetel editor_pick = true."
                )
        elif ch.status == "M":
            base_raw = get_base_text(ch.path)
            head_raw = get_head_text(ch.path)
            base_fm = split_front_matter(base_raw) if base_raw else {}
            head_fm = split_front_matter(head_raw) if head_raw else {}

            base_pick = bool(base_fm.get("extra", {}).get("editor_pick", False))
            head_pick = bool(head_fm.get("extra", {}).get("editor_pick", False))
            if head_pick and not base_pick and not is_admin:
                errors.append(
                    f"ERROR [{ch.path}] (extra.editor_pick): Hanya admin (admin_logins) yang boleh mengaktifkan editor_pick = true."
                )

            if base_fm.get("draft") is False:
                base_slug = base_fm.get("slug")
                head_slug = head_fm.get("slug")
                if base_slug and head_slug and base_slug != head_slug:
                    errors.append(
                        f"ERROR [{ch.path}] (slug): Slug artikel yang sudah terbit ('{base_slug}') tidak boleh diubah menjadi '{head_slug}'."
                    )

    # Also detect delete+add (without git rename detection) that changes folder of a published article with same title/author or slug
    if deleted_articles and added_articles:
        for del_path, del_fm in deleted_articles.items():
            if del_fm.get("draft") is not False:
                continue
            del_slug = del_fm.get("slug") or article_folder_from_path(del_path)
            for add_path, add_fm in added_articles.items():
                add_slug = add_fm.get("slug") or article_folder_from_path(add_path)
                if del_slug == add_slug and del_path != add_path:
                    errors.append(
                        f"ERROR [{del_path} -> {add_path}]: Folder artikel terbit tidak boleh dipindahkan."
                    )

    return errors


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Periksa aturan PR konten HIPMMAST Media.")
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--base-ref", default=os.environ.get("BASE_REF", "origin/main"))
    parser.add_argument("--head-ref", default="HEAD")
    parser.add_argument("--pr-author", default=os.environ.get("PR_AUTHOR", ""))
    args = parser.parse_args(argv)

    repo_root = args.repo_root.resolve()
    cfg_path = repo_root / "config.toml"
    cfg = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
    admin_logins = cfg.get("extra", {}).get("admin_logins", [])

    changes = get_changed_files(repo_root, args.base_ref, args.head_ref)
    errors = check_pr_changes(
        pr_author=args.pr_author,
        admin_logins=admin_logins,
        changes=changes,
        get_base_text=lambda p: git_show(repo_root, args.base_ref, p),
        get_head_text=lambda p: git_show(repo_root, args.head_ref, p),
    )

    if errors:
        is_ci = bool(os.environ.get("GITHUB_ACTIONS"))
        for err in errors:
            if is_ci:
                print(f"::error title=Aturan PR dilanggar::{err}", file=sys.stderr)
            print(err, file=sys.stderr)
        return 1

    print(f"Aturan PR lolos ({len(changes)} file berubah diperiksa untuk PR_AUTHOR='{args.pr_author}').")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
