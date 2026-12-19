#!/usr/bin/env python3
"""Build the online (dependency-resolving) DSH ``.dspack``: container v3 + manifest v5.

Unlike ``scripts/build-dspack.py`` (the fully offline pack), this pack ships **no**
tarballs. The archive only contains the plugin list, pinned dependency coordinates
and the profile machine files; the launcher resolves them on import. That is the
PackForge v5 / ``.dspack`` v3 contract:

    dspack.json               {"format": "dspack", "version": 3}
    manifest.json             manifest v5, type "profile"
    package.json              profile machine file
    pnpm-workspace.yaml       install settings
    overrides/cordis.patch.yml

``manifest.dependencies`` maps coordinates to pinned versions:
  * npm packages use their exact semver (ranges, tags and local specs are rejected);
  * GitHub packages use ``github:<owner>/<repo>`` (optionally ``#path:/<subdir>``)
    pinned to a full 40-character lowercase commit SHA. PackForge rewrites them to
    package-name dependencies (``github:<owner>/<repo>#<sha>[&path:<subdir>]``);
    ``online/package.json`` must contain that derived snapshot.

Usage:
    python scripts/build-dspack-online.py [REPO_ROOT] [OUT_DIR]

Defaults: REPO_ROOT = repo root (parent of this script's dir),
OUT_DIR   = current working directory.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

# Container marker required by the PackForge v3 pack structure.
DSPACK_JSON = b'{\n  "format": "dspack",\n  "version": 3\n}\n'

SOURCE_DIR = "online"

# (archive path, source path relative to SOURCE_DIR). dspack.json is synthetic.
ENTRIES = [
    ("manifest.json", "manifest.json"),
    ("package.json", "package.json"),
    ("pnpm-workspace.yaml", "pnpm-workspace.yaml"),
    ("overrides/cordis.patch.yml", "overrides/cordis.patch.yml"),
]

# npm dependencies must be exact semver (prereleases allowed, e.g. 3.1.0-alpha.1).
EXACT_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z][0-9A-Za-z.-]*)?$")
COMMIT_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
GITHUB_COORD_RE = re.compile(
    r"^github:([A-Za-z0-9][A-Za-z0-9-]*)/([A-Za-z0-9][A-Za-z0-9._-]*)(?:#path:/(.+))?$"
)
PATH_SEGMENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
NPM_NAME_RE = re.compile(r"^(?:@[A-Za-z0-9][A-Za-z0-9._-]*/)?[A-Za-z0-9][A-Za-z0-9._-]*$")
OFFICIAL_PREFIX = "@deepseek-ai/"


def fail(message: str) -> None:
    raise SystemExit(f"build-dspack-online: {message}")


def load_manifest(source: Path) -> dict:
    path = source / "manifest.json"
    if not path.is_file():
        fail(f"missing {path}")
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        fail(f"manifest.json is not valid JSON: {error}")
    if not isinstance(manifest, dict):
        fail("manifest.json must be a JSON object")
    return manifest


def map_dependency(coord: str, pinned: object) -> tuple[str, str]:
    """Map a PackForge v5 manifest coordinate to (package.json name, pnpm spec)."""
    if not isinstance(coord, str) or not isinstance(pinned, str):
        fail(f"dependency {coord!r} must map to a string pin")

    if coord.startswith("github:"):
        match = GITHUB_COORD_RE.match(coord)
        if not match:
            fail(f"GitHub dependency {coord!r} must be github:<owner>/<repo>[#path:/<subdir>]")
        owner, repo, subdir = match.groups()
        if not COMMIT_SHA_RE.match(pinned):
            fail(f"dependencies[{coord!r}] must pin a full 40-character lowercase commit SHA, got {pinned!r}")
        package_name = repo
        package_spec = f"github:{owner}/{repo}#{pinned}"
        if subdir is not None:
            segments = subdir.split("/")
            if any(not PATH_SEGMENT_RE.match(segment) for segment in segments):
                fail(f"GitHub dependency {coord!r} has an unsafe subdirectory")
            package_name = segments[-1]
            package_spec += f"&path:{subdir}"
        return package_name, package_spec

    if ":" in coord:
        fail(f"unsupported dependency coordinate: {coord!r}; only npm names and github: coordinates are supported")
    if not NPM_NAME_RE.match(coord):
        fail(f"invalid npm dependency name: {coord!r}")
    if not EXACT_VERSION_RE.match(pinned):
        fail(f"dependencies[{coord!r}] must be an exact npm version, got {pinned!r}")
    return coord, pinned


def derive_package_dependencies(dependencies: dict) -> dict[str, str]:
    expected: dict[str, str] = {}
    for coord, pinned in dependencies.items():
        package_name, package_spec = map_dependency(coord, pinned)
        if package_name in expected:
            fail(f"dependency coordinates derive the same package name: {package_name!r}")
        expected[package_name] = package_spec
    return expected


def validate(manifest: dict, source: Path) -> dict[str, str]:
    if manifest.get("manifestVersion") != 5:
        fail("manifest.manifestVersion must be 5")
    if manifest.get("type") != "profile":
        fail('manifest.type must be "profile"')
    name = manifest.get("name")
    version = manifest.get("version")
    if not isinstance(name, str) or not name.strip():
        fail("manifest.name is required")
    if not isinstance(version, str) or not version.strip():
        fail("manifest.version is required")

    dependencies = manifest.get("dependencies")
    if not isinstance(dependencies, dict) or not dependencies:
        fail("manifest.dependencies must be a non-empty object")
    bundles = manifest.get("bundles")
    if not isinstance(bundles, list) or not bundles:
        fail("manifest.bundles must be a non-empty array")

    for forbidden in ("vendored", "offline"):
        if forbidden in manifest:
            fail(f"manifest must not declare {forbidden!r} in the online pack")

    expected_package_deps = derive_package_dependencies(dependencies)

    plugins = [item for item in bundles if isinstance(item, str) and not item.startswith(OFFICIAL_PREFIX)]
    if sorted(plugins) != sorted(expected_package_deps):
        fail("manifest.bundles plugins must match the package names derived from manifest.dependencies")
    if len(plugins) != len(set(plugins)):
        fail("manifest.bundles contains duplicate plugins")

    package_path = source / "package.json"
    if not package_path.is_file():
        fail(f"missing {package_path}")
    try:
        package = json.loads(package_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        fail(f"package.json is not valid JSON: {error}")
    if not isinstance(package, dict):
        fail("package.json must be a JSON object")
    if package.get("dependencies") != expected_package_deps:
        fail("package.json dependencies must equal the package names/specs derived from manifest.dependencies")
    package_bundles = (package.get("dsh") or {}).get("profile", {}).get("bundles")
    if package_bundles != bundles:
        fail("package.json dsh.profile.bundles must equal manifest.bundles")

    for _, rel in ENTRIES:
        if not (source / rel).is_file():
            fail(f"missing {rel}")
    return expected_package_deps


def build(repo_root: Path, out_dir: Path) -> tuple[Path, str]:
    source = repo_root / SOURCE_DIR
    manifest = load_manifest(source)
    validate(manifest, source)

    name = manifest["name"]
    version = manifest["version"]
    dspack_name = f"{name}-{version}-online.dspack"

    out_dir.mkdir(parents=True, exist_ok=True)
    dspack_path = out_dir / dspack_name

    with zipfile.ZipFile(dspack_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("dspack.json", DSPACK_JSON)
        for arcname, rel in ENTRIES:
            archive.writestr(arcname, (source / rel).read_bytes())

    digest = hashlib.sha256(dspack_path.read_bytes()).hexdigest()
    (out_dir / f"{dspack_name}.sha256").write_text(digest)  # 64 bytes, no newline
    return dspack_path, digest


def main() -> int:
    here = Path(__file__).resolve().parent
    repo_root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else here.parent
    out_dir = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path.cwd()

    dspack_path, digest = build(repo_root, out_dir)
    manifest = json.loads((repo_root / SOURCE_DIR / "manifest.json").read_text(encoding="utf-8"))
    print(f"built  {dspack_path}  ({dspack_path.stat().st_size} bytes)")
    print(f"sha256 {digest}")
    print(f"sidecar {(out_dir / (dspack_path.name + '.sha256'))}")
    print(f"plugins {len(manifest['dependencies'])} (online, npm/GitHub coordinates, no vendored files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
