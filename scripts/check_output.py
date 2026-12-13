#!/usr/bin/env python3
"""Verify built Zola output under public/ against architecture, SEO, a11y, and subpath rules."""

from __future__ import annotations

import argparse
import gzip
import json
import pathlib
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

FORBIDDEN_TEXT_MARKERS = [
    ("cdn.tailwindcss.com", "cdn.tailwindcss.com ditemukan di output"),
    ("fonts.googleapis.com", "fonts.googleapis.com ditemukan di output"),
    ("fonts.gstatic.com", "fonts.gstatic.com ditemukan di output"),
    ("googleusercontent.com", "googleusercontent.com ditemukan di output"),
    ("fetch(", "fetch( ditemukan di output publik"),
    ("XMLHttpRequest", "XMLHttpRequest ditemukan di output publik"),
    ("innerHTML", "innerHTML ditemukan di output publik"),
    ("eval(", "eval( ditemukan di output publik"),
    ("localhost", "URL localhost ditemukan di output"),
]

TERA_MARKER_RE = re.compile(r"\{\{|\}\}|\{%|%\}")
MAX_CSS_GZIP_BYTES = 60 * 1024


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang: str | None = None
        self.h1_count = 0
        self.in_title = False
        self.title_parts: list[str] = []
        self.meta_description: str | None = None
        self.links: list[tuple[str, str]] = []  # (attr_context, url)
        self.scripts: list[str] = []
        self.stylesheets: list[str] = []
        self.images: list[dict[str, str | None]] = []
        self.in_json_script = False
        self.current_json_id: str | None = None
        self.current_json_parts: list[str] = []
        self.json_blocks: list[tuple[str | None, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        tag_lower = tag.lower()

        if tag_lower == "html":
            self.html_lang = attr_map.get("lang")
        elif tag_lower == "h1":
            self.h1_count += 1
        elif tag_lower == "title":
            self.in_title = True
        elif tag_lower == "meta":
            name = (attr_map.get("name") or "").lower()
            if name == "description":
                self.meta_description = attr_map.get("content") or ""
            prop = (attr_map.get("property") or "").lower()
            if prop in {"og:url", "og:image"} and attr_map.get("content"):
                self.links.append((f"meta[{prop}]", attr_map["content"] or ""))
            if name == "twitter:image" and attr_map.get("content"):
                self.links.append(("meta[twitter:image]", attr_map["content"] or ""))
        elif tag_lower == "a":
            href = attr_map.get("href")
            if href is not None:
                self.links.append(("a[href]", href))
        elif tag_lower == "link":
            href = attr_map.get("href")
            rel = (attr_map.get("rel") or "").lower()
            if href is not None:
                self.links.append((f"link[rel={rel}]", href))
                if "stylesheet" in rel.split():
                    self.stylesheets.append(href)
        elif tag_lower == "script":
            src = attr_map.get("src")
            if src is not None:
                self.scripts.append(src)
                self.links.append(("script[src]", src))
            script_type = (attr_map.get("type") or "").lower()
            if script_type == "application/json":
                self.in_json_script = True
                self.current_json_id = attr_map.get("id")
                self.current_json_parts = []
        elif tag_lower == "img":
            src = attr_map.get("src")
            if src is not None:
                self.links.append(("img[src]", src))
            self.images.append(
                {
                    "src": src,
                    "alt": attr_map.get("alt"),
                    "width": attr_map.get("width"),
                    "height": attr_map.get("height"),
                }
            )

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()
        if tag_lower == "title":
            self.in_title = False
        elif tag_lower == "script" and self.in_json_script:
            self.in_json_script = False
            self.json_blocks.append((self.current_json_id, "".join(self.current_json_parts)))
            self.current_json_id = None
            self.current_json_parts = []

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_json_script:
            self.current_json_parts.append(data)


def normalize_base_url(base_url: str) -> tuple[str, str, str]:
    parsed = urlparse(base_url)
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"
    if not path.endswith("/"):
        path += "/"
    return scheme, netloc, path


def resolve_internal_target(
    url: str,
    rel_file: pathlib.Path,
    out_dir: pathlib.Path,
    base_scheme: str,
    base_netloc: str,
    base_path: str,
) -> tuple[bool, str | None]:
    """Return (is_internal, error_message_if_invalid)."""
    raw = url.strip()
    if raw == "" or raw == "#":
        return True, f"Tautan kosong atau href='#' ditemukan: '{url}'"

    if raw.startswith("#"):
        return True, None

    if raw.startswith("//"):
        return False, f"Protocol-relative URL dilarang: '{url}'"

    parsed = urlparse(raw)
    if parsed.scheme in {"mailto", "tel", "javascript", "data"}:
        if parsed.scheme == "javascript":
            return True, f"javascript: URL dilarang: '{url}'"
        return False, None

    if parsed.scheme:
        if parsed.scheme.lower() != base_scheme or parsed.netloc.lower() != base_netloc:
            return False, None
        path_only = unquote(parsed.path or "/")
    else:
        if raw.startswith("/"):
            return True, f"Path root-absolute '{url}' keluar dari base path '{base_path}'"
        # Relative URL resolved from rel_file directory
        rel_dir = "/" if rel_file.parent == pathlib.Path(".") else "/" + rel_file.parent.as_posix() + "/"
        joined = pathlib.PurePosixPath(rel_dir + unquote(parsed.path or ""))
        parts: list[str] = []
        for part in joined.parts:
            if part in ("", "/"):
                continue
            if part == ".":
                continue
            if part == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        target_rel = "/".join(parts)
        return _check_file_exists(out_dir, target_rel, url)

    base_trimmed = base_path.rstrip("/")
    if base_trimmed != "":
        if path_only != base_trimmed and not path_only.startswith(base_path):
            return True, f"URL internal '{url}' keluar dari base path '{base_path}'"
        sub_rel = path_only[len(base_trimmed) :].lstrip("/")
    else:
        sub_rel = path_only.lstrip("/")

    return _check_file_exists(out_dir, sub_rel, url)


def _check_file_exists(out_dir: pathlib.Path, sub_rel: str, orig_url: str) -> tuple[bool, str | None]:
    if sub_rel == "":
        candidate = out_dir / "index.html"
        if candidate.is_file():
            return True, None
        return True, f"Tautan internal rusak '{orig_url}' (index.html tidak ada)"

    target = out_dir / sub_rel
    if target.is_file():
        return True, None
    if (target / "index.html").is_file():
        return True, None
    return True, f"Tautan internal rusak '{orig_url}' -> '{sub_rel}' tidak ditemukan"


def check_output_dir(out_dir: pathlib.Path, base_url: str) -> list[str]:
    errors: list[str] = []
    if not out_dir.is_dir():
        return [f"Direktori output tidak ditemukan: {out_dir}"]

    base_scheme, base_netloc, base_path = normalize_base_url(base_url)
    check_loopback_leak = base_netloc.split(":")[0] != "127.0.0.1"

    css_file = out_dir / "css" / "app.css"
    if css_file.is_file():
        gz_size = len(gzip.compress(css_file.read_bytes()))
        if gz_size >= MAX_CSS_GZIP_BYTES:
            errors.append(f"css/app.css terlalu besar: {gz_size} bytes gzipped (batas {MAX_CSS_GZIP_BYTES})")

    robots = out_dir / "robots.txt"
    if not robots.is_file():
        errors.append("robots.txt tidak ditemukan di output")
    else:
        robots_text = robots.read_text(encoding="utf-8", errors="replace")
        if "/admin/" not in robots_text:
            errors.append("robots.txt harus menyertakan Disallow: /admin/")
        if "/tulis/" not in robots_text:
            errors.append("robots.txt harus menyertakan Disallow: /tulis/")

    sitemap = out_dir / "sitemap.xml"
    if sitemap.is_file():
        sitemap_text = sitemap.read_text(encoding="utf-8", errors="replace")
        if "/admin/" in sitemap_text:
            errors.append("sitemap.xml tidak boleh menyertakan /admin/")
        if "/tulis/" in sitemap_text:
            errors.append("sitemap.xml tidak boleh menyertakan /tulis/")

    for path in sorted(out_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(out_dir)
        if rel.parts and rel.parts[0] in {"admin", "tulis"}:
            continue

        suffix = path.suffix.lower()
        if suffix not in {".html", ".js", ".css", ".xml", ".txt"}:
            continue

        text = path.read_text(encoding="utf-8", errors="replace")
        for needle, msg in FORBIDDEN_TEXT_MARKERS:
            if needle in text:
                errors.append(f"{rel}: {msg}")

        if check_loopback_leak and "127.0.0.1" in text:
            errors.append(f"{rel}: alamat 127.0.0.1 bocor pada build base_url {base_url}")

        if suffix in {".html", ".js"} and TERA_MARKER_RE.search(text):
            errors.append(f"{rel}: marker Tera belum ter-render ditemukan")

        if suffix != ".html":
            continue

        inspector = PageInspector()
        inspector.feed(text)
        inspector.close()

        title_text = "".join(inspector.title_parts).strip()
        is_zola_redirect = (
            title_text == "Redirect"
            and 'http-equiv="refresh"' in text
            and "window.location.replace" in text
        )

        if not is_zola_redirect:
            if inspector.html_lang != "id":
                errors.append(f"{rel}: atribut <html lang=\"id\"> tidak ditemukan (terbaca: {inspector.html_lang!r})")
            if inspector.h1_count != 1:
                errors.append(f"{rel}: harus memiliki tepat 1 <h1> (ditemukan {inspector.h1_count})")
            if not title_text:
                errors.append(f"{rel}: <title> kosong")
            if not (inspector.meta_description or "").strip():
                errors.append(f"{rel}: <meta name=\"description\"> kosong atau tidak ada")

        for img in inspector.images:
            if img["alt"] is None or img["alt"].strip() == "":
                errors.append(f"{rel}: <img> tanpa alt non-kosong ({img['src']})")
            if not img["width"] or not img["height"]:
                errors.append(f"{rel}: <img> tanpa width/height ({img['src']})")

        for src in inspector.scripts:
            parsed = urlparse(src)
            if parsed.scheme and (parsed.scheme.lower() != base_scheme or parsed.netloc.lower() != base_netloc):
                errors.append(f"{rel}: skrip eksternal dilarang di halaman publik: {src}")

        for href in inspector.stylesheets:
            parsed = urlparse(href)
            if parsed.scheme and (parsed.scheme.lower() != base_scheme or parsed.netloc.lower() != base_netloc):
                errors.append(f"{rel}: stylesheet eksternal dilarang di halaman publik: {href}")

        for ctx, url in inspector.links:
            is_internal, err = resolve_internal_target(
                url, rel, out_dir, base_scheme, base_netloc, base_path
            )
            if is_internal and err:
                errors.append(f"{rel} ({ctx}): {err}")

        for block_id, payload in inspector.json_blocks:
            try:
                parsed_json = json.loads(payload)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}: JSON tidak valid pada #{block_id}: {exc}")
                continue

            if block_id == "article-index" and isinstance(parsed_json, list):
                for entry in parsed_json:
                    if not isinstance(entry, dict):
                        continue
                    for key in ("url", "cover"):
                        val = entry.get(key)
                        if isinstance(val, str) and val != "":
                            is_internal, err = resolve_internal_target(
                                val, rel, out_dir, base_scheme, base_netloc, base_path
                            )
                            if is_internal and err:
                                errors.append(f"{rel} (#article-index.{key}): {err}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periksa output HTML Zola di public/.")
    parser.add_argument("--dir", default="public", help="Direktori output Zola (default: public)")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:1111/",
        help="Base URL yang digunakan saat zola build",
    )
    args = parser.parse_args(argv)

    out_dir = pathlib.Path(args.dir).resolve()
    errors = check_output_dir(out_dir, args.base_url)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"Gagal: {len(errors)} kesalahan output ditemukan di {out_dir}.", file=sys.stderr)
        return 1

    print(f"OK: seluruh pemeriksaan output lulus di {out_dir} (base_url={args.base_url}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
