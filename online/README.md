# 在线版整合包（online）

本目录是 `better-deepseek-harness-codex` **3.3.2 在线版**的源文件，与仓库根目录的离线版并列。在线版不在包内携带 `vendor/*.tgz`：`.dspack` 只记录插件清单、npm 精确版本与 profile 机器文件，导入/安装时由启动器从 npm registry 下载。

- 仓库：[`yukitakasama/better-deepseekharness`](https://github.com/yukitakasama/better-deepseekharness)（原 `better-deepseek-harness-codex` 仓库更名；整合包标识不变）
- 基座：DSH **0.3.0-rc.4**；manifest v5，`.dspack` v3；`type: profile`，`profileName: better-deepseek-harness-codex`
- 产物：`better-deepseek-harness-codex-3.3.2-online.dspack` 与 64 字节无换行 `.sha256`

## 容器条目（恰 5 个）

`dspack.json`（`{"format":"dspack","version":3}`）、`manifest.json`、`package.json`、`pnpm-workspace.yaml`、`overrides/cordis.patch.yml`。后四者与 `online/` 源文件内容一致；发布工作流在 Linux 检出，`overrides/cordis.patch.yml` 采用 LF，与 Git 提交内容相同（Windows 工作树可能显示 CRLF）。不含 `vendor/`、`vendored` 或 `offline`。

## 插件清单（13 个，全部来自 npm 精确版本）

| 插件 | 版本 |
| --- | --- |
| `dshmarket` | 1.88.5 |
| `dsh-flash-presets` | 0.4.2 |
| `dsh-mobile-plugin` | 0.5.207 |
| `dsh-better-sidebar` | 0.35.1 |
| `billion-context` | 0.1.219 |
| `dsh-windows-mcp` | 0.2.22 |
| `dsh-whale-widget` | 0.4.2 |
| `dsh-context` | 0.97.0 |
| `dsh-blender-plugin` | 3.1.0-alpha.1 |
| `@nanmicoder/dsh-agent-teams` | 0.1.34 |
| `dsh-ci-diet` | 0.44.0 |
| `dsh-approval-consult` | 1.5.1 |
| `dsh-codinput` | 0.7.2 |

`manifest.bundles` 共 25 项：12 个 `@deepseek-ai/*` 官方 bundle + 上述 13 个第三方插件。`manifest.dependencies` 与 `online/package.json.dependencies` 相等；`online/package.json.dsh.profile.bundles` 等于 `manifest.bundles`。GitHub 固定 commit 依赖 0 个；`dsh-timekeeper` 不在任何清单中。

`pnpm-workspace.yaml` 设置 `nodeLinker: hoisted`、`autoInstallPeers: false`，并将 13 个精确版本逐条写入 `minimumReleaseAgeExclude`，避免新发布版本被 pnpm 默认 1440 分钟最小发布年龄拦截。

## 隔离实测（本地最终构建）

- 解压 `.dspack` 到独立 `DSH_HOME` 的 profile，使用全新冷 pnpm store 从 npm 安装：退出码 0，`Packages: +137`，5.6 秒；13 个直接依赖的实际安装版本与清单完全一致；lockfile 的 `git+` 条目为 0。
- DSH 0.3.0-rc.4 CLI `--profile better-deepseek-harness-codex --dump-config`：退出码 0、stderr 0 字节、stdout 2,201 行、267 个顶层 `- id:` 项；与离线版配置输出逐行一致，含 13 个插件贡献项，不含 `dsh-timekeeper` 或被排除插件。
- `node docs/compat-check.cjs`：13 个插件、0 失败、0 已知不兼容警告。
- 在线安装仍会访问 npm registry，这是在线版的设计前提；它不依赖 GitHub。验证范围限于安装与配置组合，不含所有插件的端到端界面测试。

## 发布附件校验

GitHub Release：<https://github.com/yukitakasama/better-deepseekharness/releases/tag/v3.3.2>

| 附件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `better-deepseek-harness-codex-3.3.2-online.dspack` | 3,195 | `738080ab900e9429fd7331b1bdfa77db452d8930e5b486c8d68d8a0e41954c57` |

`better-deepseek-harness-codex-3.3.2-online.dspack.sha256` 为 64 字节小写十六进制、无换行，内容与包体 SHA-256 相等。

## English

This directory holds the **3.3.2 online** source for `better-deepseek-harness-codex`. The online `.dspack` ships no vendor tarballs: it records only the plugin list, exact npm versions and profile machine files, and the launcher downloads packages from the npm registry on import.

- Repository: `yukitakasama/better-deepseekharness` (renamed from `better-deepseek-harness-codex`; modpack identifier unchanged). Base: DSH **0.3.0-rc.4**; manifest v5, `.dspack` v3, profile `better-deepseek-harness-codex`.
- The archive contains exactly five entries: `dspack.json` (`{"format":"dspack","version":3}`), `manifest.json`, `package.json`, `pnpm-workspace.yaml` and `overrides/cordis.patch.yml`. The four source files match `online/` in content; the Linux release runner packs `overrides/cordis.patch.yml` with LF line endings, identical to the committed blob (Windows checkouts may show CRLF). There is no `vendor/`, `vendored` or `offline` field.
- Thirteen exact npm plugins, in order: `dshmarket` 1.88.5, `dsh-flash-presets` 0.4.2, `dsh-mobile-plugin` 0.5.207, `dsh-better-sidebar` 0.35.1, `billion-context` 0.1.219, `dsh-windows-mcp` 0.2.22, `dsh-whale-widget` 0.4.2, `dsh-context` 0.97.0, `dsh-blender-plugin` 3.1.0-alpha.1, `@nanmicoder/dsh-agent-teams` 0.1.34, `dsh-ci-diet` 0.44.0, `dsh-approval-consult` 1.5.1, `dsh-codinput` 0.7.2. `dsh-timekeeper` is excluded. There are 25 bundles in total (12 official `@deepseek-ai/*` + 13 plugins) and zero GitHub commit pins.
- `online/package.json.dependencies` matches `manifest.dependencies`; its `dsh.profile.bundles` matches `manifest.bundles`. `pnpm-workspace.yaml` uses hoisted linking, disables auto-installed peers, and lists all 13 exact versions in `minimumReleaseAgeExclude`.

### Local verification

- Extracted into an isolated `DSH_HOME` profile and installed from npm with a fresh cold pnpm store: exit 0, `Packages: +137`, 5.6 s. All 13 installed direct versions matched the manifest, and the lockfile had 0 `git+` entries.
- DSH 0.3.0-rc.4 CLI `--dump-config`: exit 0, 0 stderr bytes, 2,201 stdout lines, 267 top-level `- id:` entries. Output was line-for-line identical to the offline dump, included all 13 plugin contributions, and contained no `dsh-timekeeper` or other excluded plugin.
- `node docs/compat-check.cjs`: 13 plugins, 0 failures, 0 known-incompatibility warnings.
- Installing the online edition requires npm registry access by design; it does not depend on GitHub. Verification covers installation and config composition, not end-to-end UI testing of every plugin.

### Published asset checksum

| Asset | Bytes | SHA-256 |
| --- | ---: | --- |
| `better-deepseek-harness-codex-3.3.2-online.dspack` | 3,195 | `738080ab900e9429fd7331b1bdfa77db452d8930e5b486c8d68d8a0e41954c57` |

The `.sha256` sidecar is 64 lowercase hexadecimal bytes with no trailing newline and matches the archive.
