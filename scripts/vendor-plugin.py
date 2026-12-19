#!/usr/bin/env python3
"""Vendor one or more npm plugins into self-contained vendor/*.tgz tarballs.

Each produced tarball is the published package (same package/ layout) with its
runtime dependencies physically installed under package/node_modules and the
dependency fields removed from package.json. scripts/build-dspack.py then
validates size/sha256 against manifest.vendored and the launcher installs the
tarball through file: so importing a pack never touches the registry.

Usage:
    python scripts/vendor-plugin.py dshmarket@1.88.5 dsh-context@0.97.0 [--vendor-dir vendor]

Requires: node/npm on PATH, network access to the npm registry.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

STRIP_FIELDS = ("dependencies", "devDependencies", "optionalDependencies", "bundledDependencies", "bundleDependencies")
SKIP_DIRS = {".bin"}
SKIP_FILES = {"package-lock.json", ".package-lock.json", ".npmrc"}
NPM_INSTALL_ARGS = [
    "install",
    "--omit=dev",
    "--omit=peer",
    "--legacy-peer-deps",
    "--ignore-scripts",
    "--no-audit",
    "--no-fund",
    "--no-package-lock",
]


def run(cmd, cwd=None):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", shell=(sys.platform == "win32"))
    if result.returncode != 0:
        raise SystemExit("command failed (%s): %s%s%s%s" % (result.returncode, " ".join(cmd), chr(10), result.stdout, result.stderr))
    return result.stdout


def flatten(name):
    return name.lstrip("@").replace("/", "-")


def parse_spec(spec):
    if "@" not in spec.lstrip("@"):
        raise SystemExit("vendor-plugin: expected name@version, got %r" % (spec,))
    at = spec.rindex("@")
    name, version = spec[:at], spec[at + 1 :]
    if not name or not version:
        raise SystemExit("vendor-plugin: expected name@version, got %r" % (spec,))
    return name, version


def vendor_one(spec, vendor_dir, work_root):
    name, version = parse_spec(spec)
    slug = "%s-%s" % (flatten(name), version)
    work = work_root / slug
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)

    pack_dir = work / "npm"
    pack_dir.mkdir()
    packed = run(["npm", "pack", spec, "--pack-destination", str(pack_dir)]).strip().splitlines()[-1].strip()
    tgz = pack_dir / packed

    with tarfile.open(tgz) as archive:
        archive.extractall(work, filter="data")
    package_dir = work / "package"
    if not package_dir.is_dir():
        raise SystemExit("vendor-plugin: %s has no package/ root" % tgz)

    print("[%s] installing runtime dependencies ..." % spec, flush=True)
    run(["npm"] + NPM_INSTALL_ARGS, cwd=package_dir)

    manifest_path = package_dir / "package.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("name") != name:
        raise SystemExit("vendor-plugin: package name mismatch: %s != %s" % (manifest.get("name"), name))
    if manifest.get("version") != version:
        raise SystemExit("vendor-plugin: package version mismatch: %s != %s" % (manifest.get("version"), version))
    for field in STRIP_FIELDS:
        manifest.pop(field, None)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + chr(10), encoding="utf-8")

    vendor_dir.mkdir(parents=True, exist_ok=True)
    out = vendor_dir / ("%s.tgz" % slug)
    with tarfile.open(out, "w:gz") as archive:
        for path in sorted(package_dir.rglob("*")):
            rel = path.relative_to(package_dir)
            parts = rel.parts
            if any(part in SKIP_DIRS for part in parts):
                continue
            if path.name in SKIP_FILES:
                continue
            if not path.is_file():
                continue
            info = archive.gettarinfo(str(path), arcname="package/%s" % rel.as_posix())
            info.mtime = 0
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            with path.open("rb") as handle:
                archive.addfile(info, handle)

    data = out.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    nm = package_dir / "node_modules"
    deps = sorted(p.name for p in nm.iterdir()) if nm.is_dir() else []
    print("[%s] -> %s  (%d bytes)  sha256 %s" % (spec, out, len(data), digest))
    print("[%s] bundled node_modules: %s" % (spec, ", ".join(deps) if deps else "(none)"))


def main():
    args = sys.argv[1:]
    vendor_dir = Path("vendor")
    if "--vendor-dir" in args:
        index = args.index("--vendor-dir")
        vendor_dir = Path(args[index + 1])
        del args[index : index + 2]
    specs = args
    if not specs:
        raise SystemExit(__doc__)
    work_root = Path(tempfile.mkdtemp(prefix="dsh-vendor-"))
    try:
        for spec in specs:
            vendor_one(spec, vendor_dir.resolve(), work_root)
    finally:
        shutil.rmtree(work_root, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
