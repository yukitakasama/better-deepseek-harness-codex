# better-deepseek-harness-codex v3.3.2 发布说明

## 中文

本次发布依据提供的 `deepseek-harness-codex-3.3.1.dspack` 配置参考重建 **3.3.2**，同时发布离线版与在线版。GitHub 仓库由 `yukitakasama/better-deepseek-harness-codex` 更名为 [`yukitakasama/better-deepseekharness`](https://github.com/yukitakasama/better-deepseekharness)；整合包标识 `better-deepseek-harness-codex`（`manifest.name`、`profileName` 与文件名前缀）保持不变。

### 基座与插件

- 基座：DSH **0.3.0-rc.4**。共 **25 个 bundle**：12 个 `@deepseek-ai/*` 官方 bundle + **13 个第三方插件**，保持参考清单的顺序。
- 插件与精确版本：`dshmarket` 1.88.5、`dsh-flash-presets` 0.4.2、`dsh-mobile-plugin` 0.5.207、`dsh-better-sidebar` 0.35.1、`billion-context` 0.1.219、`dsh-windows-mcp` 0.2.22、`dsh-whale-widget` 0.4.2、`dsh-context` 0.97.0、`dsh-blender-plugin` 3.1.0-alpha.1、`@nanmicoder/dsh-agent-teams` 0.1.34、`dsh-ci-diet` 0.44.0、`dsh-approval-consult` 1.5.1、`dsh-codinput` 0.7.2。
- **移除 `dsh-timekeeper`**：不列入 bundle、依赖、离线 vendor 或在线安装结果。其余参考插件保留，包括 `dsh-context`、`dsh-ci-diet`、`dsh-approval-consult`、`dsh-codinput`。
- 本次发布取代早先内容不符的 3.3.2 发布；旧标签、旧 Release 与旧附件已清理并以本版重建。

### 发布资产与结构

| 附件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `better-deepseek-harness-codex-3.3.2.dspack`（离线） | 67,101,656 | `1cd8fec606aea09124e0848544431a78a2bfb11dc9892968f9d412cf0a1153bf` |
| `better-deepseek-harness-codex-3.3.2-online.dspack`（在线） | 3,195 | `738080ab900e9429fd7331b1bdfa77db452d8930e5b486c8d68d8a0e41954c57` |

各 `.dspack.sha256` 为 64 字节小写十六进制无换行文本，与对应附件 SHA-256 一致。

- **离线版**：`.dspack` v4、manifest v6；ZIP 共 18 条目，含 `dspack.json`、`manifest.json`、`package.json`、`pnpm-workspace.yaml`、`overrides/cordis.patch.yml` 与 `vendor/` 下 13 个自包含插件 tarball。根 `package.json` 的 13 个依赖与 `dsh.profile.bundles` 已与 manifest 严格对齐。
- **在线版**：`.dspack` v3、manifest v5；ZIP 恰 5 条目（`dspack.json`、`manifest.json`、`package.json`、`pnpm-workspace.yaml`、`overrides/cordis.patch.yml`），无 `vendor/`。13 个插件全部钉死为 npm 精确版本，GitHub commit 依赖 0；`minimumReleaseAgeExclude` 逐条列出这 13 个版本，安装时由启动器访问 npm registry。

### 兼容性与实测

- `node docs/compat-check.cjs`：**13** 个挂载插件、**0 失败**、**0 已知不兼容警告**；8 项声明判定 PASS，5 项为 INFO 并已由隔离挂载实测覆盖。清单顺序校验同时拒绝已移除插件。
- **离线版隔离验证**：从最终本地包解压到独立 `DSH_HOME`，以冷 store 运行 `pnpm install --offline`：退出码 0，`Packages: +13`，直接依赖全部来自包内 `vendor/*.tgz`，约 4.7 秒完成；存在非致命 peer 依赖提示。
- **在线版隔离验证**：从最终本地包解压到另一独立 `DSH_HOME`，以全新冷 store 从 npm 安装：退出码 0，`Packages: +137`，约 5.6 秒完成；13 个直接依赖实际版本逐一符合清单，lockfile 中 `git+` 条目为 **0**，存在非致命 peer 依赖提示。
- **DSH CLI 配置装配**：用 DSH 0.3.0-rc.4 对两套隔离 profile 分别执行 `--dump-config`，均退出码 0、stderr 为 0 字节、stdout 2,201 行、267 个顶层 `- id:` 项，两者逐行一致。配置含全部 13 个插件及其贡献项（如 `ciDiet.bootstrap`、`approval-consult`、`dsh-codinput`、`billion-context/dsh-compaction-gate`、`dsh-flash-presets/fl-bash`），不含 `dsh-timekeeper` 或已排除插件。官方基座自带的 `@deepseek-ai/dsh-ptc-runtime-node` 属于 DSH 官方包，不在排除范围。
- **范围说明**：以上覆盖兼容性声明、包结构、离线/在线隔离安装及真实 CLI 配置组合；未对全部插件的每个交互功能做端到端界面测试。在线版按设计需要 npm registry 网络访问，不依赖 GitHub；Windows 专用插件仍受自身平台与安装前提约束。

## English

This release rebuilds **3.3.2** from the supplied `deepseek-harness-codex-3.3.1.dspack` configuration reference and publishes both an offline and an online edition. The GitHub repository was renamed from `yukitakasama/better-deepseek-harness-codex` to [`yukitakasama/better-deepseekharness`](https://github.com/yukitakasama/better-deepseekharness). The modpack identifier `better-deepseek-harness-codex` (`manifest.name`, `profileName` and filename prefix) is unchanged.

### Base and plugins

- Host: DSH **0.3.0-rc.4**. There are **25 bundles**: 12 official `@deepseek-ai/*` bundles + **13 third-party plugins**, keeping the reference order.
- Plugins and exact versions: `dshmarket` 1.88.5, `dsh-flash-presets` 0.4.2, `dsh-mobile-plugin` 0.5.207, `dsh-better-sidebar` 0.35.1, `billion-context` 0.1.219, `dsh-windows-mcp` 0.2.22, `dsh-whale-widget` 0.4.2, `dsh-context` 0.97.0, `dsh-blender-plugin` 3.1.0-alpha.1, `@nanmicoder/dsh-agent-teams` 0.1.34, `dsh-ci-diet` 0.44.0, `dsh-approval-consult` 1.5.1, `dsh-codinput` 0.7.2.
- **`dsh-timekeeper` removed**: it is absent from bundles, dependencies, offline vendor files and online installation results. The other reference plugins are retained, including `dsh-context`, `dsh-ci-diet`, `dsh-approval-consult` and `dsh-codinput`.
- This release supersedes the earlier incorrect 3.3.2 publication; the old tag, release and assets were removed and rebuilt as this version.

### Published assets and layout

| Asset | Bytes | SHA-256 |
| --- | ---: | --- |
| `better-deepseek-harness-codex-3.3.2.dspack` (offline) | 67,101,656 | `1cd8fec606aea09124e0848544431a78a2bfb11dc9892968f9d412cf0a1153bf` |
| `better-deepseek-harness-codex-3.3.2-online.dspack` (online) | 3,195 | `738080ab900e9429fd7331b1bdfa77db452d8930e5b486c8d68d8a0e41954c57` |

Each `.dspack.sha256` is a 64-byte lowercase hexadecimal text file without a trailing newline and matches its archive's SHA-256.

- **Offline**: `.dspack` v4, manifest v6. The ZIP has 18 entries: `dspack.json`, `manifest.json`, `package.json`, `pnpm-workspace.yaml`, `overrides/cordis.patch.yml` and 13 self-contained plugin tarballs under `vendor/`. The root `package.json` 13 dependencies and `dsh.profile.bundles` are aligned exactly with the manifest.
- **Online**: `.dspack` v3, manifest v5. The ZIP contains exactly five entries (`dspack.json`, `manifest.json`, `package.json`, `pnpm-workspace.yaml`, `overrides/cordis.patch.yml`) and no `vendor/`. All 13 plugins are pinned to exact npm versions with zero GitHub commit pins; `minimumReleaseAgeExclude` lists all 13 versions. The launcher contacts the npm registry during installation.

### Compatibility and verification

- `node docs/compat-check.cjs`: **13** mounted plugins, **0 failures**, **0 known-incompatibility warnings**. Eight items pass by declaration; five are INFO and were covered by isolated mount tests. Order validation also rejects removed plugins.
- **Isolated offline verification**: extracted the final local archive into a separate `DSH_HOME` and ran `pnpm install --offline` with a cold store: exit 0, `Packages: +13`, every direct dependency came from the bundled `vendor/*.tgz` files, completed in about 4.7 s with non-fatal peer-dependency warnings.
- **Isolated online verification**: extracted the final local archive into another separate `DSH_HOME` and installed from npm with a brand-new cold store: exit 0, `Packages: +137`, completed in about 5.6 s. Every installed direct dependency version matched the list, and the lockfile contained **0** `git+` entries. Peer-dependency warnings were non-fatal.
- **DSH CLI config composition**: ran DSH 0.3.0-rc.4 `--dump-config` against both isolated profiles. Both exited 0 with 0 stderr bytes, 2,201 stdout lines and 267 top-level `- id:` entries; outputs were line-for-line identical. They included all 13 plugins and their contributions (for example `ciDiet.bootstrap`, `approval-consult`, `dsh-codinput`, `billion-context/dsh-compaction-gate`, `dsh-flash-presets/fl-bash`) and no `dsh-timekeeper` or other excluded plugin. `@deepseek-ai/dsh-ptc-runtime-node`, shipped by the official host, is not an excluded package.
- **Scope**: these checks cover compatibility declarations, archive layout, isolated offline/online installation and real CLI config composition; they are not end-to-end UI tests of every interactive feature. By design the online edition requires npm registry network access, not GitHub. Windows-specific plugins retain their own platform and installation prerequisites.
