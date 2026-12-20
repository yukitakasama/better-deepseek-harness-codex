# Better DeepSeek Harness (Codex Style)

简体中文 | English

A DeepSeek Harness (DSH) modpack for coding workflows. Current version **3.3.2**, based on **DSH 0.3.0-rc.4**. Every release ships both an offline and an online `.dspack`.

> **Repository renamed**: GitHub moved from `yukitakasama/better-deepseek-harness-codex` to [`yukitakasama/better-deepseekharness`](https://github.com/yukitakasama/better-deepseekharness). The modpack identifier `better-deepseek-harness-codex` (`manifest.name`, `profileName` and `.dspack` filename prefix) is unchanged so existing installs and import records keep working.

## Highlights (3.3.2)

- Rebuilt as **3.3.2** from the supplied `deepseek-harness-codex-3.3.1.dspack` configuration reference: the referenced bundle order and dependency versions are preserved. Only `dsh-timekeeper` was removed as requested; `dsh-context`, `dsh-ci-diet`, `dsh-approval-consult` and `dsh-codinput` from the reference list are kept/included.
- Host stays DSH **0.3.0-rc.4**; the profile mounts **25 bundles** = 12 official DSH bundles + **13 third-party plugins**.
- **Offline edition**: `.dspack` v4 + manifest v6. All 13 plugins are embedded as self-contained `vendor/*.tgz` tarballs; import needs neither npm nor GitHub.
- **Online edition**: `.dspack` v3 + manifest v5 with exactly five container entries. All 13 plugins are pinned to exact npm versions (zero GitHub commit pins); the launcher installs them from the npm registry.
- This rebuild replaces the earlier incorrect 3.3.2 publication; the old tag, release and assets were replaced by this release.

## Plugins (13, in manifest order)

| Plugin | Version | Purpose | Source |
| --- | --- | --- | --- |
| `dshmarket` | 1.88.5 | Visual community plugin market: browse, search and one-click install | npm |
| `dsh-flash-presets` | 0.4.2 | Flash lean presets (lean-v3 / lean-v3-balance) and plan-mode component | npm |
| `dsh-mobile-plugin` | 0.5.207 | DSH mobile API and relay client (desktop profile build) | npm |
| `dsh-better-sidebar` | 0.35.1 | Customizable sidebar and bottom workbench | npm |
| `billion-context` | 0.1.219 | Context compression and long-session management (includes `dsh-compaction-gate`) | npm |
| `dsh-windows-mcp` | 0.2.22 | Windows desktop-automation MCP bridge (stays disabled until its installer runs) | npm |
| `dsh-whale-widget` | 0.4.2 | Balance/usage whale widget for the web UI | npm |
| `dsh-context` | 0.97.0 | Context insight and management dashboard plus context command | npm |
| `dsh-blender-plugin` | 3.1.0-alpha.1 | Direct Blender tools: sessions, operators, screenshots and headless jobs | npm |
| `@nanmicoder/dsh-agent-teams` | 0.1.34 | Multi-agent team collaboration with captains, members, dependency tasks and messaging | npm |
| `dsh-ci-diet` | 0.44.0 | Finds wasted GitHub Actions runner time and proposes reviewable local patches | npm |
| `dsh-approval-consult` | 1.5.1 | Approval consultation panel with parallel executor/reviewer AI channels | npm |
| `dsh-codinput` | 0.7.2 | Replaces the chat input with a CodeMirror 6 editor, floating/sidebar modes and Markdown preview | npm |

Excluded: `dsh-timekeeper`, removed from the reference list as requested. It appears in no bundle, dependency, offline vendor entry or installed online package.

## Download

Release page: [GitHub Release v3.3.2](https://github.com/yukitakasama/better-deepseekharness/releases/tag/v3.3.2)

- Offline: `better-deepseek-harness-codex-3.3.2.dspack` plus `.sha256`
- Online: `better-deepseek-harness-codex-3.3.2-online.dspack` plus `.sha256`

### Published asset checksums

| Asset | Size (bytes) | SHA-256 |
| --- | ---: | --- |
| `better-deepseek-harness-codex-3.3.2.dspack` | 67,101,656 | `1cd8fec606aea09124e0848544431a78a2bfb11dc9892968f9d412cf0a1153bf` |
| `better-deepseek-harness-codex-3.3.2-online.dspack` | 3,195 | `738080ab900e9429fd7331b1bdfa77db452d8930e5b486c8d68d8a0e41954c57` |

Each `.sha256` asset is 64 lowercase hexadecimal characters with no trailing newline and matches the SHA-256 of its `.dspack`.

## Package layout

The offline ZIP has 18 entries in write order: `dspack.json`, `manifest.json`, `package.json`, `pnpm-workspace.yaml`, `overrides/cordis.patch.yml`, and 13 plugin tarballs under `vendor/`. `manifest.dependencies`, `manifest.vendored` and the root `package.json` dependencies and `dsh.profile.bundles` are kept in sync.

The online ZIP contains exactly five entries: `dspack.json` (`{"format":"dspack","version":3}`), `manifest.json` (v5), `package.json`, `pnpm-workspace.yaml` and `overrides/cordis.patch.yml`. `online/manifest.json` dependencies match `online/package.json`; `minimumReleaseAgeExclude` lists all 13 exact versions; there is no `vendor/`, `vendored` or `offline` field.

## Verification

The final local build passed the following checks (Windows, Node/pnpm 11.21.0, DSH 0.3.0-rc.4 CLI):

- `node docs/compat-check.cjs`: **13** mounted plugins, **0 failures**, **0 known-incompatibility warnings**; 8 PASS by declaration and 5 INFO/isolated-mount checks (`billion-context`, `dsh-windows-mcp`, `dsh-whale-widget`, `dsh-blender-plugin`, `dsh-codinput`). It also enforces the exact order of all 25 bundles and 13 dependencies and rejects removed plugins.
- `node docs/check-release-notes.cjs`: passed (bilingual `docs/release-notes-v3.3.2.md`).
- **Isolated offline test**: extracted the final offline `.dspack` into a separate `DSH_HOME` and ran `pnpm install --offline` with a cold store: exit 0, `Packages: +13`, all 13 direct dependencies from extracted local `file:` tarballs, pnpm reported 4.7 s. Peer-dependency warnings were emitted but were non-fatal.
- **Offline config composition**: DSH 0.3.0-rc.4 CLI `--profile better-deepseek-harness-codex --dump-config` in that environment: exit 0, 0 stderr bytes, 2,201 stdout lines, 267 top-level `- id:` entries. The composed config contains all 13 third-party plugins and their contributions (`billion-context/dsh-compaction-gate`, `dsh-flash-presets/fl-bash`, `ciDiet.bootstrap`, `approval-consult`, `dsh-codinput`, and others) with no `dsh-timekeeper` or other excluded plugin.
- **Isolated online test**: extracted the final online `.dspack` into another isolated `DSH_HOME` and installed from npm with a brand-new cold store: exit 0, `Packages: +137`, 5.6 s. Every installed direct dependency matches its pinned version; the lockfile has **0** `git+` entries and no `dsh-timekeeper`.
- **Online config composition**: the same DSH 0.3.0-rc.4 CLI `--dump-config` exited 0 with 0 stderr bytes, 2,201 stdout lines and 267 top-level entries. Its output is line-for-line identical to the offline dump.
- The official host's `@deepseek-ai/dsh-ptc-runtime-node` still appears in the dump: it is an official DSH package, not a third-party plugin and not an excluded item.

**Scope**: checks cover static compatibility, package structure, isolated installation and real DSH CLI config composition. They do not exercise every interactive feature of all 13 plugins end-to-end. Platform-specific plugins such as `dsh-windows-mcp` keep their own platform and installation prerequisites.

## Repository scripts

- `python scripts/build-dspack.py . <out-dir>`: build the offline edition and its `.sha256`.
- `python scripts/build-dspack-online.py . <out-dir>`: build the online edition and its `.sha256`.
- `python scripts/vendor-plugin.py`: rebuild self-contained plugin tarballs in `vendor/`.
- `node docs/compat-check.cjs`: verify manifest order, dependency versions and DSH compatibility declarations.

See [`docs/release-notes-v3.3.2.md`](docs/release-notes-v3.3.2.md) for release notes (bilingual) and [`online/README.md`](online/README.md) for online-edition details.
