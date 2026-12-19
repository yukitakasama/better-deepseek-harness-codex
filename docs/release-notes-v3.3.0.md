# v3.3.0

**正式版（Latest）｜离线整合包｜基座 DSH 0.3.0-rc.4**

## 中文

本版把整合包整体迁到 DSH 0.3.0 线的最新 RC：基座由 `0.2.2-rc.5` 升级为 `0.3.0-rc.4`（npm `latest`），并把能在 0.3.0 上使用的插件全部更新到位。

- **基座**：`dshVersion` / `dshVersions` 精确锁定 `0.3.0-rc.4`；安装前提同步改为「启动器已安装 DSH 0.3.0-rc.4」（该版本要求 Node `^24.22.3 || >=26.13.1`）。
- **插件更新（5 个）**：`dshmarket` 1.88.5、`dsh-mobile-plugin` 0.5.204、`dsh-better-sidebar` 0.35.1、`dsh-context` 0.97.0、`@nanmicoder/dsh-agent-teams` 0.1.34。这五个都来自上游明确声明支持 0.3.0 线的版本（`engines.dsh`、`dsh.compatibility` 或 peer 范围里带 `0.3.0-rc.*` / `^0.3.0-alpha.1`）。
- **新增预设插件（1 个）**：`dsh-flash-presets` 0.4.2，精简预设 lean-v3 / lean-v3 balance + 计划模式，插件总数 9 → 10。
- **deepPTC / DSHOPS**：本包 v3.2.x 的正式清单里从来没有 `dsh-deep-ptc-mode` 与 `dsh-ops`（只有历史变更日志提到过），所以没有可删条目；预设/工具增强这一位置由 `dsh-flash-presets` 承担。
- **上游暂无 0.3.0 适配、保留原版本的 4 个插件**：`dsh-windows-mcp` 0.2.22（npm 最新 0.2.24 未提 0.3.0）、`dsh-whale-widget` 0.4.2（最新 0.4.3 未提 0.3.0）、`dsh-blender-plugin` 3.1.0-alpha.1（已是发布最新，peer 范围按严格 semver 不覆盖 0.3.0-rc.4）、`billion-context` 0.1.219（已是 npm latest，无 `engines.dsh`）。
- **验证**：全部 12 层 bundle 在 DSH 0.3.0-rc.4 上 `--dump-config` 组合成功（247 条配置项，退出码 0），web 宿主实际启动并返回 HTTP 200；`node docs/compat-check.cjs` 退出码 0（10 个插件，0 failure，0 known-incompatibility）。
- **离线链路不变**：10 个插件全部以自包含 tarball 内嵌，`pnpm install` 只做本地 `file:` 链接；包体约 64 MB。
- **发布产物**：`better-deepseek-harness-codex-3.3.0.dspack` 与同名 `.sha256`；容器 `.dspack` v4 + `manifestVersion: 6`。

## English

This release moves the pack onto the newest RC of the DSH 0.3.0 line: the base goes from `0.2.2-rc.5` to `0.3.0-rc.4` (npm `latest`), and every plugin that has a 0.3.0-ready release is bumped.

- **Base**: `dshVersion` / `dshVersions` pin `0.3.0-rc.4`; the prerequisite becomes "the launcher has already installed DSH 0.3.0-rc.4" (which needs Node `^24.22.3 || >=26.13.1`).
- **Five plugin updates**: `dshmarket` 1.88.5, `dsh-mobile-plugin` 0.5.204, `dsh-better-sidebar` 0.35.1, `dsh-context` 0.97.0, `@nanmicoder/dsh-agent-teams` 0.1.34 — all of them upstream releases that explicitly declare the 0.3.0 line (`engines.dsh`, `dsh.compatibility`, or peer ranges containing `0.3.0-rc.*` / `^0.3.0-alpha.1`).
- **One new preset plugin**: `dsh-flash-presets` 0.4.2 (lean-v3 / lean-v3 balance presets plus plan mode), taking the pack from 9 to 10 plugins.
- **deepPTC / DSHOPS**: no v3.2.x manifest of this pack ever listed `dsh-deep-ptc-mode` or `dsh-ops` (only the historical changelog mentions them), so there was nothing to remove; `dsh-flash-presets` now covers the preset/tooling slot.
- **Four plugins kept at their current version because upstream publishes no 0.3.0 adaptation**: `dsh-windows-mcp` 0.2.22 (npm's 0.2.24 never mentions 0.3.0), `dsh-whale-widget` 0.4.2 (0.4.3 never mentions 0.3.0), `dsh-blender-plugin` 3.1.0-alpha.1 (already newest; its peer ranges do not admit `0.3.0-rc.4` under strict semver), `billion-context` 0.1.219 (npm latest, no `engines.dsh`).
- **Verification**: all 12 bundle layers compose on DSH 0.3.0-rc.4 via `--dump-config` (247 entries, exit code 0); the web host boots and returns HTTP 200; `node docs/compat-check.cjs` exits 0 (10 plugins, 0 failures, 0 known-incompatibility).
- **Offline path unchanged**: all ten plugins are embedded as self-contained tarballs and `pnpm install` only links local `file:` deps; the package is about 64 MB.
- **Artifacts**: `better-deepseek-harness-codex-3.3.0.dspack` plus its `.sha256`; container `.dspack` v4 with `manifestVersion: 6`.
