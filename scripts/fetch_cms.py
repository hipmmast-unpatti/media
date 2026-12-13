#!/usr/bin/env python3
"""Download, integrity-verify, and extract Sveltia CMS dist files to static/admin/."""

from __future__ import annotations

import base64
import hashlib
import os
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / ".tools"
ADMIN_DIR = ROOT / "static" / "admin"
VERSIONS_FILE = ROOT / "tools.versions"


def load_versions() -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in VERSIONS_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, val = line.partition("=")
        if sep:
            values[key.strip()] = val.strip()
    return values


def compute_sri_sha512(data: bytes) -> str:
    digest = hashlib.sha512(data).digest()
    return "sha512-" + base64.b64encode(digest).decode("ascii")


def verify_tarball_and_extracted(tarball_path: Path, expected_integrity: str) -> bool:
    if not tarball_path.exists():
        return False
    data = tarball_path.read_bytes()
    actual_integrity = compute_sri_sha512(data)
    if actual_integrity != expected_integrity:
        raise RuntimeError(
            f"Sveltia CMS tarball integrity mismatch: expected {expected_integrity}, got {actual_integrity}"
        )
    bundle_path = ADMIN_DIR / "sveltia-cms.js"
    if not bundle_path.exists():
        return False
    with tarfile.open(tarball_path, "r:gz") as tf:
        member = tf.getmember("package/dist/sveltia-cms.js")
        extracted = tf.extractfile(member)
        if extracted is None:
            return False
        if extracted.read() != bundle_path.read_bytes():
            raise RuntimeError("static/admin/sveltia-cms.js does not match verified tarball")
    return True


def extract_dist(tarball_path: Path) -> None:
    ADMIN_DIR.mkdir(parents=True, exist_ok=True)
    chunks_dir = ADMIN_DIR / "chunks"
    if chunks_dir.exists():
        shutil.rmtree(chunks_dir)

    with tarfile.open(tarball_path, "r:gz") as tf:
        for member in tf.getmembers():
            if not member.isfile():
                continue
            if member.name.endswith(".map"):
                continue
            if member.name == "package/dist/sveltia-cms.js":
                out_path = ADMIN_DIR / "sveltia-cms.js"
            elif member.name.startswith("package/dist/chunks/"):
                rel = member.name.removeprefix("package/dist/chunks/")
                out_path = chunks_dir / rel
            else:
                continue
            out_path.parent.mkdir(parents=True, exist_ok=True)
            src = tf.extractfile(member)
            if src is None:
                continue
            out_path.write_bytes(src.read())


def main(argv: list[str]) -> int:
    versions = load_versions()
    version = versions["SVELTIA_VERSION"]
    expected_integrity = versions["SVELTIA_INTEGRITY"]
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    tarball_path = TOOLS_DIR / f"sveltia-cms-{version}.tgz"

    if "--verify" in argv:
        ok = verify_tarball_and_extracted(tarball_path, expected_integrity)
        if not ok:
            print(
                "Error: Sveltia CMS belum terpasang atau tidak cocok. Jalankan `make setup`.",
                file=sys.stderr,
            )
            return 1
        print(f"Verified Sveltia CMS v{version} ({expected_integrity})")
        return 0

    if not tarball_path.exists():
        url = f"https://registry.npmjs.org/@sveltia/cms/-/cms-{version}.tgz"
        print(f"Downloading @sveltia/cms@{version}...")
        req = urllib.request.Request(url, headers={"User-Agent": "hipmmast-media-setup/1.0"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read()
        actual_integrity = compute_sri_sha512(data)
        if actual_integrity != expected_integrity:
            raise RuntimeError(
                f"Sveltia CMS integrity mismatch: expected {expected_integrity}, got {actual_integrity}"
            )
        tarball_path.write_bytes(data)
    else:
        data = tarball_path.read_bytes()
        actual_integrity = compute_sri_sha512(data)
        if actual_integrity != expected_integrity:
            tarball_path.unlink(missing_ok=True)
            raise RuntimeError(
                f"Cached Sveltia CMS tarball integrity mismatch: expected {expected_integrity}, got {actual_integrity}"
            )

    extract_dist(tarball_path)
    print(f"Installed Sveltia CMS v{version} into {ADMIN_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
