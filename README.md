# 更好的 deepseek harness（codex 风格）

[English](README.en.md) | 简体中文

面向 Coding 用户的 DeepSeek Harness（DSH）整合包，当前版本 **3.3.2**，基座 **DSH 0.3.0-rc.4**。每次发布同时提供离线版与在线版 `.dspack`。

> **仓库已更名**：GitHub 仓库由 `yukitakasama/better-deepseek-harness-codex` 改为 [`yukitakasama/better-deepseekharness`](https://github.com/yukitakasama/better-deepseekharness)。整合包标识 `better-deepseek-harness-codex`（`manifest.name`、`profileName` 与 `.dspack` 文件名前缀）保持不变，以免破坏已有安装与导入记录。

## 本版要点（3.3.2）

- 以提供的 `deepseek-harness-codex-3.3.1.dspack` 为配置参考更新到 **3.3.2**：完整保留参考清单的 bundle 顺序与依赖版本，仅按要求移除 `dsh-timekeeper`，并保留/纳入参考清单中的 `dsh-context`、`dsh-ci-diet`、`dsh-approval-consult`、`dsh-codinput`。
- 基座保持 DSH **0.3.0-rc.4**；共挂载 **25 个 bundle** = 12 个官方 bundle + **13 个第三方插件**。
- **离线版**：`.dspack` v4 + manifest v6，内嵌全部 13 个插件的 `vendor/*.tgz`（含运行依赖），导入阶段不访问 npm/GitHub。
- **在线版**：`.dspack` v3 + manifest v5，仅含 5 个容器条目，13 个插件全部钉死为 npm 精确版本（GitHub 固定 commit 依赖为 0），导入时由启动器访问 npm registry 安装。
- 本版重新构建并取代早先内容有误的 3.3.2 发布；旧标签、旧 Release 与旧附件已由本次发布替换。

## 插件清单（13 个，按清单顺序）

| 插件 | 版本 | 说明 | 来源 |
| --- | --- | --- | --- |
| `dshmarket` | 1.88.5 | 可视化插件市场：浏览、搜索与一键安装社区插件 | npm |
| `dsh-flash-presets` | 0.4.2 | Flash 精简预设（lean-v3 / lean-v3-balance）与计划模式组件 | npm |
| `dsh-mobile-plugin` | 0.5.207 | DSH 移动端 API 与中继客户端（桌面 profile 构建） | npm |
| `dsh-better-sidebar` | 0.35.1 | 可自定义的侧栏与底部工作台 | npm |
| `billion-context` | 0.1.219 | 上下文压缩、长会话管理（含 `dsh-compaction-gate`） | npm |
| `dsh-windows-mcp` | 0.2.22 | Windows 桌面自动化 MCP 桥接（安装器运行前保持禁用） | npm |
| `dsh-whale-widget` | 0.4.2 | Web 界面余额/用量小鲸鱼挂件 | npm |
| `dsh-context` | 0.97.0 | 上下文洞察与管理面板、上下文命令 | npm |
| `dsh-blender-plugin` | 3.1.0-alpha.1 | Blender 直连工具集：会话、算子、截图、无头作业 | npm |
| `@nanmicoder/dsh-agent-teams` | 0.1.34 | 多智能体团队协作：队长、成员、依赖任务与消息 | npm |
| `dsh-ci-diet` | 0.44.0 | 发现 GitHub Actions 浪费并提供可审查的本地补丁 | npm |
| `dsh-approval-consult` | 1.5.1 | 审批咨询面板：等待审批时并行咨询执行/审查 AI | npm |
| `dsh-codinput` | 0.7.2 | 以 CodeMirror 6 替换聊天输入框，支持悬浮/侧栏与 Markdown 预览 | npm |

未包含：`dsh-timekeeper`（按要求从参考清单去掉）。`dsh-timekeeper` 不在任何 bundle、依赖、离线 vendor 或在线安装结果中。

## 下载

发布页：[GitHub Release v3.3.2](https://github.com/yukitakasama/better-deepseekharness/releases/tag/v3.3.2)

- 离线版：`better-deepseek-harness-codex-3.3.2.dspack` 及 `.sha256`
- 在线版：`better-deepseek-harness-codex-3.3.2-online.dspack` 及 `.sha256`

### 发布附件校验

| 附件 | 大小（字节） | SHA-256 |
| --- | ---: | --- |
| `better-deepseek-harness-codex-3.3.2.dspack` | 67,101,656 | `1cd8fec606aea09124e0848544431a78a2bfb11dc9892968f9d412cf0a1153bf` |
| `better-deepseek-harness-codex-3.3.2-online.dspack` | 3,195 | `738080ab900e9429fd7331b1bdfa77db452d8930e5b486c8d68d8a0e41954c57` |

每个 `.sha256` 附件为 64 字节小写十六进制文本、无换行，与对应 `.dspack` 的 SHA-256 一致。

## 包结构

离线版 ZIP 含 18 个条目（按写入顺序）：`dspack.json`、`manifest.json`、`package.json`、`pnpm-workspace.yaml`、`overrides/cordis.patch.yml`，以及 `vendor/` 下 13 个插件 tarball。`manifest.dependencies`、`manifest.vendored` 与根 `package.json` 的依赖、`dsh.profile.bundles` 保持同步。

在线版 ZIP 恰含 5 个条目：`dspack.json`（`{"format":"dspack","version":3}`）、`manifest.json`（v5）、`package.json`、`pnpm-workspace.yaml`、`overrides/cordis.patch.yml`。`online/manifest.json` 的 `dependencies` 与 `online/package.json` 一致；`minimumReleaseAgeExclude` 逐条登记全部 13 个精确版本；不含 `vendor/`、`vendored` 或 `offline` 字段。

## 验证结果

最终本地构建经以下检查（Windows，Node/pnpm 11.21.0，DSH 0.3.0-rc.4 CLI）：

- `node docs/compat-check.cjs`：挂载 **13** 个插件，**0 失败**，**0 已知不兼容警告**；8 项由声明判定 PASS，5 项仅凭 INFO/隔离实测挂载（`billion-context`、`dsh-windows-mcp`、`dsh-whale-widget`、`dsh-blender-plugin`、`dsh-codinput`）。`compat-check` 同时校验 25 个 bundle 与 13 个依赖的精确顺序，并拒绝已移除的插件。
- `node docs/check-release-notes.cjs`：通过（`docs/release-notes-v3.3.2.md` 中英双语章节）。
- **离线版隔离实测**：解压最终离线 `.dspack` 到独立 `DSH_HOME`，以冷 pnpm store 执行 `pnpm install --offline`，退出码 0，`Packages: +13`（13 个直接依赖均来自解压的本地 `file:` tarball），pnpm 报告 4.7 秒完成；有 peer 依赖提示（非致命）。
- **离线版配置装配**：同一隔离环境运行 DSH 0.3.0-rc.4 CLI `--profile better-deepseek-harness-codex --dump-config`，退出码 0、stderr 0 字节、stdout 2,201 行、267 个顶层 `- id:` 配置项。组合结果含全部 13 个第三方插件及其贡献项（`billion-context/dsh-compaction-gate`、`dsh-flash-presets/fl-bash`、`ciDiet.bootstrap`、`approval-consult`、`dsh-codinput` 等），不含 `dsh-timekeeper` 或任何已排除插件的配置。
- **在线版隔离实测**：解压最终在线 `.dspack` 到另一独立 `DSH_HOME`，以全新冷 store 从 npm 安装，退出码 0，`Packages: +137`，5.6 秒完成；13 个直接依赖安装版本与清单逐一相等，lockfile 中 `git+` 条目数为 **0**，也无 `dsh-timekeeper`。
- **在线版配置装配**：同一 DSH 0.3.0-rc.4 CLI `--dump-config` 退出码 0、stderr 0 字节、stdout 2,201 行、267 个顶层配置项，输出与离线版逐行一致。
- 官方基座自带的 `@deepseek-ai/dsh-ptc-runtime-node` 仍会出现在配置中，它属于 DSH 官方包，不是第三方插件，也不是本次排除的对象。

**验证边界**：以上覆盖静态兼容性检查、离线/在线包结构、隔离安装与真实 DSH CLI 的配置组合；未对 13 个插件的所有交互功能做端到端界面测试。Windows 专用插件（如 `dsh-windows-mcp`）仍受其自身平台与安装前提约束。

## 仓库脚本

- `python scripts/build-dspack.py . <输出目录>`：构建离线版及其 `.sha256`。
- `python scripts/build-dspack-online.py . <输出目录>`：构建在线版及其 `.sha256`。
- `python scripts/vendor-plugin.py`：重新打包 `vendor/` 中的自包含插件 tarball。
- `node docs/compat-check.cjs`：核对 manifest 顺序、依赖版本与 DSH 兼容声明。

发布说明见 [`docs/release-notes-v3.3.2.md`](docs/release-notes-v3.3.2.md)，在线版细节见 [`online/README.md`](online/README.md)。
