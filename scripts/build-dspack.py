#!/usr/bin/env python3
"""Build a fully offline DSH ``.dspack`` (container v4, manifest v6) plus its SHA-256 sidecar.

The pack ships every mounted plugin as a *self-contained* tarball under ``vendor/``:
its runtime dependencies are physically bundled in ``package/node_modules`` and its
``dependencies`` are empty, so the launcher's vendored install path
(``.dspack-sources/<sha>.tgz`` + ``file:`` deps) needs no network at all.

Produced artifacts (named ``<manifest.name>-<manifest.version>.<ext>``):

* ``.dspack`` — a ZIP (DEFLATED) containing these entries, in order:
    - ``dspack.json``             (synthetic, container version 4)
    - ``manifest.json``
    - ``package.json``
    - ``pnpm-workspace.yaml``
    - ``overrides/cordis.patch.yml``
    - ``vendor/*.tgz``            (every vendored plugin tarball declared in manifest.vendored)
    - ``home/skills/<name>/...``  (zero or more, copied onto DSH_HOME on import)
* ``.dspack.sha256`` — lowercase hex SHA-256 of the ``.dspack`` file, 64 bytes,
  **no** trailing newline.

Every ``vendor/`` tarball must be declared in ``manifest.vendored`` with matching
``version`` / ``size`` / ``sha256``; undeclared files or stale hashes abort the build.

Usage:
    python scripts/build-dspack.py [REPO_ROOT] [OUT_DIR]

Defaults: REPO_ROOT = repo root (parent of this script's dir),
OUT_DIR   = current working directory.
"""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

# Container marker: v4 is what dsh-launcher reads/writes for manifest v6 packs.
DSPACK_JSON = b'{\n  "format": "dspack",\n  "version": 4\n}\n'

# (archive path, source path relative to repo root); dspack.json is synthetic.
ENTRIES = [
    ("manifest.json", "manifest.json"),
    ("package.json", "package.json"),
    ("pnpm-workspace.yaml", "pnpm-workspace.yaml"),
    ("overrides/cordis.patch.yml", "overrides/cordis.patch.yml"),
]

# Directory (relative to repo root) whose contents are shipped verbatim under
# the same path inside the dspack. The launcher copies ``home/`` onto the
# DSH_HOME root on import, so ``home/skills/<name>`` lands at
# ``<DSH_HOME>/skills/<name>``.
HOME_PAYLOAD_DIR = "home"
VENDOR_DIR = "vendor"


def collect_home_entries(repo_root: Path) -> list[tuple[str, str]]:
    """Return (arcname, src_rel) pairs for every file under HOME_PAYLOAD_DIR."""
    out: list[tuple[str, str]] = []
    base = repo_root / HOME_PAYLOAD_DIR
    if not base.is_dir():
        return out
    for p in sorted(base.rglob("*")):
        if p.is_file():
            rel = p.relative_to(repo_root).as_posix()
            out.append((rel, rel))
    _reject_nested_home(out)
    return out


def _reject_nested_home(entries: list[tuple[str, str]]) -> None:
    """Fail fast on nested ``home/`` directories inside the payload."""
    prefix = f"{HOME_PAYLOAD_DIR}/"
    inner = f"/{HOME_PAYLOAD_DIR}/"
    polluted = [
        arcname
        for arcname, _ in entries
        if arcname.startswith(prefix) and inner in arcname[len(prefix):]
    ]
    if not polluted:
        return
    shown = "\n".join(f"  - {arcname}" for arcname in polluted[:20])
    more = len(polluted) - 20
    raise SystemExit(
        f"build-dspack: {len(polluted)} payload file(s) live under a nested "
        "'home/' directory (e.g. home/skills/<name>/home/...). The launcher "
        "maps 'home/' onto the DSH_HOME root, so these would become dead "
        f"duplicates under <DSH_HOME>:\n{shown}"
        + (f"\n  ... and {more} more" if more > 0 else "")
        + "\nFix: remove the nested home/ tree(s), e.g. `git rm -r "
        "home/skills/<name>/home`."
    )


def collect_vendor_entries(repo_root: Path, manifest: dict) -> list[tuple[str, str]]:
    """Validate manifest.vendored against vendor/ and return (arcname, src_rel)."""
    vendored = manifest.get("vendored")
    if not isinstance(vendored, dict) or not vendored:
        raise SystemExit("build-dspack: manifest.vendored must declare the vendored plugin tarballs")
    dependencies = manifest.get("dependencies")
    if not isinstance(dependencies, dict):
        raise SystemExit("build-dspack: manifest.dependencies must be an object")

    declared: dict[str, dict] = {}
    for pid, meta in vendored.items():
        if not isinstance(meta, dict):
            raise SystemExit(f"build-dspack: vendored[{pid}] must be an object")
        rel = meta.get("path")
        if not isinstance(rel, str) or not rel.startswith(VENDOR_DIR + "/") or not rel.endswith(".tgz"):
            raise SystemExit(f"build-dspack: vendored[{pid}].path must be under vendor/ and end with .tgz")
        if rel in declared:
            raise SystemExit(f"build-dspack: duplicate vendored path {rel}")
        if dependencies.get(pid) != meta.get("version"):
            raise SystemExit(f"build-dspack: vendored[{pid}].version must equal dependencies[{pid}]")
        declared[rel] = meta

    base = repo_root / VENDOR_DIR
    files = sorted(p.relative_to(repo_root).as_posix() for p in base.rglob("*.tgz") if p.is_file()) if base.is_dir() else []
    if not files:
        raise SystemExit("build-dspack: vendor/ contains no .tgz files")

    undeclared = [rel for rel in files if rel not in declared]
    if undeclared:
        raise SystemExit(
            "build-dspack: vendor/ contains tarballs not declared in manifest.vendored:\n  "
            + "\n  ".join(undeclared)
        )

    out: list[tuple[str, str]] = []
    for rel in files:
        meta = declared[rel]
        path = repo_root / rel
        data = path.read_bytes()
        if len(data) != meta.get("size"):
            raise SystemExit(f"build-dspack: {rel} size {len(data)} != manifest {meta.get('size')}")
        digest = hashlib.sha256(data).hexdigest()
        if digest != meta.get("sha256"):
            raise SystemExit(f"build-dspack: {rel} sha256 {digest} != manifest {meta.get('sha256')}")
        out.append((rel, rel))

    missing = [rel for rel in declared if rel not in files]
    if missing:
        raise SystemExit("build-dspack: manifest.vendored references missing files:\n  " + "\n  ".join(missing))
    return out


def build(repo_root: Path, out_dir: Path) -> tuple[Path, str]:
    manifest = json.loads((repo_root / "manifest.json").read_text(encoding="utf-8"))
    name = manifest["name"]
    version = manifest["version"]
    dspack_name = f"{name}-{version}.dspack"

    out_dir.mkdir(parents=True, exist_ok=True)
    dspack_path = out_dir / dspack_name

    # Collect (and validate) payload entries *before* touching the output files,
    # so a rejection leaves no partial dspack.
    home_entries = collect_home_entries(repo_root)
    vendor_entries = collect_vendor_entries(repo_root, manifest)

    with zipfile.ZipFile(dspack_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("dspack.json", DSPACK_JSON)
        for arcname, src in ENTRIES:
            zf.writestr(arcname, (repo_root / src).read_bytes())
        for arcname, src in vendor_entries:
            zf.writestr(arcname, (repo_root / src).read_bytes())
        for arcname, src in home_entries:
            zf.writestr(arcname, (repo_root / src).read_bytes())

    digest = hashlib.sha256(dspack_path.read_bytes()).hexdigest()
    (out_dir / f"{dspack_name}.sha256").write_text(digest)  # 64 bytes, no newline

    return dspack_path, digest


def main() -> int:
    here = Path(__file__).resolve().parent
    repo_root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else here.parent
    out_dir = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path.cwd()

    dspack_path, digest = build(repo_root, out_dir)
    size = dspack_path.stat().st_size
    print(f"built  {dspack_path}  ({size} bytes)")
    print(f"sha256 {digest}")
    print(f"sidecar {(out_dir / (dspack_path.name + '.sha256'))}")

    manifest = json.loads((repo_root / "manifest.json").read_text(encoding="utf-8"))
    print(f"vendored {len(manifest.get('vendored', {}))}")
    skill_count = len({
        e[0].split("/")[2]
        for e in collect_home_entries(repo_root)
        if e[0].startswith("home/skills/") and len(e[0].split("/")) > 3
    })
    print(f"skills {skill_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
