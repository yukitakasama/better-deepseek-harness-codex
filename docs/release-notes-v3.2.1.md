# v3.2.1

## 中文

**正式版（Latest）｜离线整合包｜基座 DSH 0.2.2-rc.5**

本版把整合包从“只记插件坐标、导入时联网拉取”改为**完全离线**：9 个插件全部以自包含 tarball 形式随 `.dspack` 发放，插件的运行依赖（`node_modules`）已经打进各自的 tarball，包内 `dependencies` 为空。启动器导入时走 `vendor/` → `.dspack-sources` → `file:` 依赖链路，`pnpm install` 只做本地链接；实测在**冷 pnpm store + `--offline`** 条件下 9/9 安装成功，不访问 npm registry，也不访问 GitHub。

- 容器格式升级为 `.dspack` v4、`manifestVersion: 6`（启动器读取 `vendored{}` 的现行格式）。
- 新增 9 个挂载插件：`dshmarket@1.88.1`、`dsh-mobile-plugin@0.5.183`、`dsh-better-sidebar@0.34.0`、`billion-context@0.1.219`、`dsh-windows-mcp@0.2.22`、`dsh-whale-widget@0.4.2`、`dsh-context@0.94.1`、`dsh-blender-plugin@3.1.0-alpha.1`、`@nanmicoder/dsh-agent-teams@0.1.33`。
- 压缩插件最终改用 [`ranxianglei/billion-context`](https://github.com/ranxianglei/billion-context) `0.1.219`（DSH 原生 bundle，运行依赖已内嵌）：`dsh-compaction-weave@0.8.18` 实际使用效果不佳，已从依赖、bundle 与包体中移除。
- 包体约 60 MB（mobile 的多平台二进制、billion-context 的图像处理依赖、better-sidebar 与 whale 的资源占主要体积）。
- 已知兼容性：`dsh-better-sidebar@0.34.0` 声明 `engines.dsh >=0.3.0-rc.1`，在 DSH 0.2.2-rc.5 上启动时会被 DSH 跳过（包仍会正常安装；升级 DSH 或授予 exact-version 豁免后可启用）。`billion-context` 仅声明 `engines.node >=20`、自带 `dsh.bundle.patch.yml`，已在 0.2.2-rc.5 上通过挂载验证；`dsh-blender-plugin` 使用已发布的 3.1.0-alpha.1。
- 验证：`docs/compat-check.cjs` 静态门禁通过（better-sidebar 记为已知不兼容警告）；`scripts/build-dspack.py` 在 CI 中构建并校验 `vendor/` 的 size/sha256；导入流程在临时 DSH_HOME 上用冷 store 复演通过，`dsh --dump-config` 退出码 0。
- 安装前提：DSH 0.2.2-rc.5 必须已由启动器安装；导入本身不再联网。

## English

**Stable release (Latest) | Offline modpack | DSH 0.2.2-rc.5 base**

This release turns the pack from "plugin coordinates only, fetch at import time" into a **fully offline** package: all nine plugins ship as self-contained tarballs inside the `.dspack`, and each plugin's runtime dependencies (`node_modules`) are bundled inside its own tarball while the pack's `dependencies` are empty. On import the launcher goes through `vendor/` → `.dspack-sources` → `file:` dependencies, so `pnpm install` only links local files. Verified with a **cold pnpm store and `--offline`**: 9/9 packages installed, no npm registry access and no GitHub access.

- Container upgraded to `.dspack` v4 with `manifestVersion: 6` (the launcher's current `vendored{}` format).
- Mounts nine plugins: `dshmarket@1.88.1`, `dsh-mobile-plugin@0.5.183`, `dsh-better-sidebar@0.34.0`, `billion-context@0.1.219`, `dsh-windows-mcp@0.2.22`, `dsh-whale-widget@0.4.2`, `dsh-context@0.94.1`, `dsh-blender-plugin@3.1.0-alpha.1`, `@nanmicoder/dsh-agent-teams@0.1.33`.
- Compaction now uses [`ranxianglei/billion-context`](https://github.com/ranxianglei/billion-context) `0.1.219` (native DSH bundle with runtime deps bundled): `dsh-compaction-weave@0.8.18` did not perform well in real use and is removed from dependencies, bundles and the package.
- Package size is about 60 MB, dominated by the mobile plugin's multi-platform binaries, billion-context's image-processing dependencies, and the better-sidebar / whale assets.
- Known compatibility: `dsh-better-sidebar@0.34.0` declares `engines.dsh >=0.3.0-rc.1`, so DSH 0.2.2-rc.5 skips that bundle at boot (the package still installs; upgrade DSH or grant the exact-version exemption to enable it). `billion-context` only declares `engines.node >=20` and ships its own `dsh.bundle.patch.yml`; it was verified to mount on 0.2.2-rc.5; `dsh-blender-plugin` uses the published 3.1.0-alpha.1.
- Verification: the static `docs/compat-check.cjs` gate passes (better-sidebar is recorded as a known-incompatibility warning); `scripts/build-dspack.py` builds the archive in CI and re-checks every `vendor/` size/sha256; the import flow was replayed against a temporary DSH_HOME with a cold store and `dsh --dump-config` exited 0.
- Prerequisite: DSH 0.2.2-rc.5 must already be installed by the launcher; importing the pack needs no network.
