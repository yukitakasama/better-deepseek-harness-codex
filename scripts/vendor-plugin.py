#!/usr/bin/env python3
"""Vendor one or more plugins into self-contained vendor/*.tgz tarballs.

Each produced tarball is the published package (same package/ layout) with its
runtime dependencies physically installed under package/node_modules and the
dependency fields removed from package.json. scripts/build-dspack.py then
validates size/sha256 against manifest.vendored and the launcher installs the
tarball through file: so importing a pack never touches the registry.

Each argument is either an npm ``name@version`` spec or an immutable GitHub
commit spec of the form ``github:owner/repo#<40-character-commit-sha>``. Tags,
branches and abbreviated SHAs are rejected so a vendored tarball always comes
from a reproducible commit. GitHub specs are packed on the fly and therefore
also need ``git`` available while vendoring; importing a produced pack never
needs GitHub.

Usage:
    python scripts/vendor-plugin.py dshmarket@1.88.5 github:owner/repo#<40-hex-sha> [--vendor-dir vendor]

Requires: node/npm (and git for GitHub specs) on PATH, network access to the npm
registry / GitHub at vendoring time.
"""
from __future__ import annotations

import hashlib
import json
import re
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
GITHUB_SPEC_RE = re.compile(r"^github:([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)#([0-9a-f]{40})$")
SAFE_PACKAGE_NAME_RE = re.compile(r"^(?:@[A-Za-z0-9_.-]+/)?[A-Za-z0-9_.-]+$")
SAFE_PACKAGE_VERSION_RE = re.compile(
    r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z][0-9A-Za-z.-]*)?(?:\+[0-9A-Za-z][0-9A-Za-z.-]*)?$"
)


def run(cmd, cwd=None):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", shell=(sys.platform == "win32"))
    if result.returncode != 0:
        raise SystemExit("command failed (%s): %s%s%s%s" % (result.returncode, " ".join(cmd), chr(10), result.stdout, result.stderr))
    return result.stdout


def flatten(name):
    return name.lstrip("@").replace("/", "-")


def parse_spec(spec):
    if spec.startswith("github:"):
        match = GITHUB_SPEC_RE.fullmatch(spec)
        if not match:
            raise SystemExit(
                "vendor-plugin: GitHub specs must pin a full 40-character lowercase commit SHA "
                "as github:owner/repo#<sha>, got %r" % (spec,)
            )
        owner, repo, commit = match.groups()
        return None, None, "github-%s-%s-%s" % (owner, repo, commit[:12])
    if "@" not in spec.lstrip("@"):
        raise SystemExit("vendor-plugin: expected name@version, got %r" % (spec,))
    at = spec.rindex("@")
    name, version = spec[:at], spec[at + 1 :]
    if not name or not version:
        raise SystemExit("vendor-plugin: expected name@version, got %r" % (spec,))
    return name, version, "%s-%s" % (flatten(name), version)


def vendor_one(spec, vendor_dir, work_root):
    name, version, slug = parse_spec(spec)
    work = work_root / slug
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)

    pack_dir = work / "npm"
    pack_dir.mkdir()
    packed = run(["npm", "pack", "--ignore-scripts", spec, "--pack-destination", str(pack_dir)]).strip().splitlines()[-1].strip()
    tgz = pack_dir / packed

    with tarfile.open(tgz) as archive:
        archive.extractall(work, filter="data")
    package_dir = work / "package"
    if not package_dir.is_dir():
        raise SystemExit("vendor-plugin: %s has no package/ root" % tgz)

    manifest_path = package_dir / "package.json"
    if not manifest_path.is_file():
        raise SystemExit("vendor-plugin: %s has no package/package.json" % spec)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if name is None:
        name, version = manifest.get("name"), manifest.get("version")
        if not isinstance(name, str) or not SAFE_PACKAGE_NAME_RE.fullmatch(name):
            raise SystemExit("vendor-plugin: %s has an unsupported package name %r" % (spec, name))
        if not isinstance(version, str) or not SAFE_PACKAGE_VERSION_RE.fullmatch(version):
            raise SystemExit("vendor-plugin: %s has an unsupported package version %r" % (spec, version))
        slug = "%s-%s" % (flatten(name), version)
        print("[%s] packed package %s@%s" % (spec, name, version), flush=True)

    print("[%s] installing runtime dependencies ..." % spec, flush=True)
    run(["npm"] + NPM_INSTALL_ARGS, cwd=package_dir)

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
