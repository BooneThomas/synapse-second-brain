#!/usr/bin/env python3
"""Download and vendor three.js from the npm registry with integrity check."""

from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import sys
import tarfile
from pathlib import Path

import requests

VENDOR_DIR = Path(__file__).resolve().parent.parent / "site" / "vendor" / "three"

# Files we need from the three.js npm package
NEEDED_FILES = {
    "build/three.module.js",
    "build/three.core.js",
    "examples/jsm/controls/OrbitControls.js",
    "examples/jsm/postprocessing/EffectComposer.js",
    "examples/jsm/postprocessing/RenderPass.js",
    "examples/jsm/postprocessing/UnrealBloomPass.js",
    "examples/jsm/postprocessing/OutputPass.js",
    "examples/jsm/postprocessing/Pass.js",
    "examples/jsm/postprocessing/ShaderPass.js",
    "examples/jsm/postprocessing/MaskPass.js",
    "examples/jsm/shaders/LuminosityHighPassShader.js",
    "examples/jsm/shaders/CopyShader.js",
    "examples/jsm/shaders/OutputShader.js",
    "examples/jsm/renderers/CSS2DRenderer.js",
    "LICENSE",
}


def get_latest_version() -> tuple[str, str, str]:
    """Get the latest stable version, tarball URL and integrity hash."""
    resp = requests.get(
        "https://registry.npmjs.org/three",
        headers={"Accept": "application/json"},
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    version = data["dist-tags"]["latest"]
    dist = data["versions"][version]["dist"]
    tarball_url: str = dist["tarball"]
    integrity: str = dist.get("integrity", "")
    return version, tarball_url, integrity


def download_and_verify(url: str, expected_integrity: str) -> bytes:
    """Download tarball and verify its integrity (SHA-512)."""
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    content = resp.content

    if expected_integrity and expected_integrity.startswith("sha512-"):
        import base64
        expected_b64 = expected_integrity.split("-", 1)[1]
        actual_hash = base64.b64encode(hashlib.sha512(content).digest()).decode()
        if actual_hash != expected_b64:
            print(f"INTEGRITY MISMATCH: expected {expected_b64}, got {actual_hash}", file=sys.stderr)
            sys.exit(1)
        print(f"Integrity check passed (sha512)")
    return content


def extract_files(tarball_bytes: bytes, version: str) -> None:
    """Extract needed files from the npm tarball."""
    if VENDOR_DIR.exists():
        shutil.rmtree(VENDOR_DIR)
    VENDOR_DIR.mkdir(parents=True, exist_ok=True)

    extracted = set()
    with tarfile.open(fileobj=io.BytesIO(tarball_bytes), mode="r:gz") as tar:
        for member in tar.getmembers():
            # npm tarballs have a "package/" prefix
            rel = member.name
            if rel.startswith("package/"):
                rel = rel[len("package/"):]

            if rel in NEEDED_FILES:
                dest = VENDOR_DIR / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                f = tar.extractfile(member)
                if f is not None:
                    dest.write_bytes(f.read())
                    extracted.add(rel)
                    print(f"  extracted: {rel}")

    missing = NEEDED_FILES - extracted
    if missing:
        print(f"WARNING: missing files: {missing}", file=sys.stderr)

    # Write VERSION file
    (VENDOR_DIR / "VERSION").write_text(f"{version}\n")
    print(f"Vendored three.js v{version} to {VENDOR_DIR}")


def main() -> None:
    print("Fetching latest three.js version from npm registry...")
    version, tarball_url, integrity = get_latest_version()
    print(f"Version: {version}")
    print(f"Tarball: {tarball_url}")

    print("Downloading and verifying...")
    tarball_bytes = download_and_verify(tarball_url, integrity)

    print("Extracting needed files...")
    extract_files(tarball_bytes, version)


if __name__ == "__main__":
    main()
