#!/usr/bin/env python3
"""Download and verify pinned Zola, Tailwind CSS CLI, and optional actionlint into .tools/."""

from __future__ import annotations

import hashlib
import os
import platform
import stat
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / ".tools"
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


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "hipmmast-media-setup/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        dest.write_bytes(resp.read())


def ensure_zola(versions: dict[str, str]) -> None:
    version = versions["ZOLA_VERSION"]
    expected_sha = versions["ZOLA_SHA256_LINUX_X64"]
    target_bin = TOOLS_DIR / "zola"
    marker = TOOLS_DIR / f".zola-{version}.ok"
    if target_bin.exists() and marker.exists():
        return

    arch = platform.machine()
    if arch not in ("x86_64", "AMD64"):
        raise RuntimeError(f"Unsupported architecture for pinned Zola checksum: {arch}")

    url = (
        f"https://github.com/getzola/zola/releases/download/v{version}/"
        f"zola-v{version}-x86_64-unknown-linux-gnu.tar.gz"
    )
    archive = TOOLS_DIR / f"zola-v{version}.tar.gz"
    print(f"Downloading Zola v{version}...")
    download_file(url, archive)
    actual_sha = sha256_file(archive)
    if actual_sha != expected_sha:
        archive.unlink(missing_ok=True)
        raise RuntimeError(
            f"Zola SHA-256 mismatch: expected {expected_sha}, got {actual_sha}"
        )

    with tarfile.open(archive, "r:gz") as tf:
        member = tf.getmember("zola")
        extracted = tf.extractfile(member)
        if extracted is None:
            raise RuntimeError("Could not extract zola binary from archive")
        target_bin.write_bytes(extracted.read())
    target_bin.chmod(target_bin.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    archive.unlink(missing_ok=True)
    marker.write_text(actual_sha + "\n", encoding="utf-8")
    print(f"Installed Zola v{version} to {target_bin}")


def ensure_tailwind(versions: dict[str, str]) -> None:
    version = versions["TAILWIND_VERSION"]
    expected_sha = versions["TAILWIND_SHA256_LINUX_X64"]
    target_bin = TOOLS_DIR / "tailwindcss"
    marker = TOOLS_DIR / f".tailwindcss-{version}.ok"
    if target_bin.exists() and marker.exists():
        return

    arch = platform.machine()
    if arch not in ("x86_64", "AMD64"):
        raise RuntimeError(f"Unsupported architecture for pinned Tailwind checksum: {arch}")

    url = (
        f"https://github.com/tailwindlabs/tailwindcss/releases/download/v{version}/"
        "tailwindcss-linux-x64"
    )
    tmp_bin = TOOLS_DIR / "tailwindcss.download"
    print(f"Downloading Tailwind CSS v{version}...")
    download_file(url, tmp_bin)
    actual_sha = sha256_file(tmp_bin)
    if actual_sha != expected_sha:
        tmp_bin.unlink(missing_ok=True)
        raise RuntimeError(
            f"Tailwind SHA-256 mismatch: expected {expected_sha}, got {actual_sha}"
        )

    os.replace(tmp_bin, target_bin)
    target_bin.chmod(target_bin.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    marker.write_text(actual_sha + "\n", encoding="utf-8")
    print(f"Installed Tailwind CSS v{version} to {target_bin}")


def ensure_actionlint(versions: dict[str, str]) -> None:
    version = versions["ACTIONLINT_VERSION"]
    expected_sha = versions["ACTIONLINT_SHA256_LINUX_X64"]
    target_bin = TOOLS_DIR / "actionlint"
    marker = TOOLS_DIR / f".actionlint-{version}.ok"
    if target_bin.exists() and marker.exists():
        return

    url = (
        f"https://github.com/rhysd/actionlint/releases/download/v{version}/"
        f"actionlint_{version}_linux_amd64.tar.gz"
    )
    archive = TOOLS_DIR / f"actionlint-{version}.tar.gz"
    print(f"Downloading actionlint v{version}...")
    download_file(url, archive)
    actual_sha = sha256_file(archive)
    if actual_sha != expected_sha:
        archive.unlink(missing_ok=True)
        raise RuntimeError(
            f"actionlint SHA-256 mismatch: expected {expected_sha}, got {actual_sha}"
        )

    with tarfile.open(archive, "r:gz") as tf:
        member = tf.getmember("actionlint")
        extracted = tf.extractfile(member)
        if extracted is None:
            raise RuntimeError("Could not extract actionlint binary from archive")
        target_bin.write_bytes(extracted.read())
    target_bin.chmod(target_bin.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    archive.unlink(missing_ok=True)
    marker.write_text(actual_sha + "\n", encoding="utf-8")
    print(f"Installed actionlint v{version} to {target_bin}")


def main(argv: list[str]) -> int:
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    versions = load_versions()
    ensure_zola(versions)
    ensure_tailwind(versions)
    if "--with-actionlint" in argv:
        ensure_actionlint(versions)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
