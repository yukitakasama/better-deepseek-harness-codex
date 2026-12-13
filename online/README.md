# 在线版（非离线）整合包

本目录是 `better-deepseek-harness-codex` 的**在线版**源文件：与仓库根目录的离线版并列，
但不在包内携带任何 `vendor/*.tgz`。`.dspack` 里只有插件清单、精确版本和来源记录，导入时由
启动器从 npm registry 下载并安装。

- 格式：`.dspack` v3（纯 ZIP + 根 `dspack.json`）承载 `manifest` v5，遵循
  [DSH-PackForge](https://github.com/DSH-PackForge/DSH-PackForge) 现行规范。
- 基座：DSH `0.2.2-rc.5`（`dshVersion` 精确锁定，`dshVersions` 只列实测版本）。
- 与离线版的区别：包体约 3 KB（离线版约 60 MB）；导入时必须能访问 npm registry；
  不访问 GitHub（所有坐标都是 npm 精确版本）。

## 插件清单（9 个）

| 插件 | 版本 | 来源（npm） | 上游仓库 |
|---|---|---|---|
| `dshmarket` | 1.88.1 | [npm](https://www.npmjs.com/package/dshmarket/v/1.88.1) | [dsh-market/dsh-market](https://github.com/dsh-market/dsh-market) |
| `dsh-mobile-plugin` | 0.5.183 | [npm](https://www.npmjs.com/package/dsh-mobile-plugin/v/0.5.183) | [WNLUO/dsh-mobile-plugin](https://github.com/WNLUO/dsh-mobile-plugin) |
| `dsh-better-sidebar` | 0.34.0 | [npm](https://www.npmjs.com/package/dsh-better-sidebar/v/0.34.0) | [omdsh-dev/DSH-better-sidebar](https://github.com/omdsh-dev/DSH-better-sidebar) |
| `billion-context` | 0.1.219 | [npm](https://www.npmjs.com/package/billion-context/v/0.1.219) | [ranxianglei/billion-context](https://github.com/ranxianglei/billion-context) |
| `dsh-windows-mcp` | 0.2.22 | [npm](https://www.npmjs.com/package/dsh-windows-mcp/v/0.2.22) | [helloHub1212/dsh-windows-mcp](https://github.com/helloHub1212/dsh-windows-mcp) |
| `dsh-whale-widget` | 0.4.2 | [npm](https://www.npmjs.com/package/dsh-whale-widget/v/0.4.2) | [MeteorNOX/DeepSeek-Balance-Whale-Widget](https://github.com/MeteorNOX/DeepSeek-Balance-Whale-Widget) |
| `dsh-context` | 0.94.1 | [npm](https://www.npmjs.com/package/dsh-context/v/0.94.1) | [bowenliang123/dsh-context](https://github.com/bowenliang123/dsh-context) |
| `dsh-blender-plugin` | 3.1.0-alpha.1 | [npm](https://www.npmjs.com/package/dsh-blender-plugin/v/3.1.0-alpha.1) | [sixtysevenlf/dsh-blender-plugin](https://github.com/sixtysevenlf/dsh-blender-plugin) |
| `@nanmicoder/dsh-agent-teams` | 0.1.33 | [npm](https://www.npmjs.com/package/@nanmicoder/dsh-agent-teams/v/0.1.33) | [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) |

所有版本都已确认存在于 npm 与 npmmirror（国内镜像）。`pnpm-workspace.yaml` 用
`minimumReleaseAgeExclude` 逐条登记这 9 个精确版本，避免首次安装被 pnpm 的
`minimumReleaseAge`（默认 1 天）拦下。

## 构建

```bash
python3 scripts/build-dspack-online.py . dist
```

产物：

- `dist/better-deepseek-harness-codex-3.2.1-online.dspack`
- `dist/better-deepseek-harness-codex-3.2.1-online.dspack.sha256`（64 字节，无换行）

脚本会先校验清单（manifest v5、9 个精确版本、`bundles` 与 `dependencies` 一致、
无 `vendored`/`offline`/本地路径），再写包；校验失败不会留下半成品。

## 导入

1. 在启动器里导入 `.dspack`（或 `dsh --profile better-deepseek-harness-codex` 配合清单安装）。
2. 启动器按 `dependencies` 解析 9 个 npm 包；首次导入需要联网，之后走本地 pnpm store。
3. 国内网络可把 npm registry 指向 npmmirror（本机默认已是 `https://registry.npmmirror.com`）。

## 兼容性

与离线版使用同一组版本，已知结论一致：

- `dsh-better-sidebar@0.34.0` 声明 `engines.dsh >=0.3.0-rc.1`，在 DSH 0.2.2-rc.5 上启动时会被
  DSH 跳过（包仍正常安装；升级 DSH 或授予 exact-version 豁免后可启用）。
- `billion-context@0.1.219` 未声明 `engines.dsh`（仅要求 Node ≥20），自带
  `dsh.bundle.patch.yml`，已在 0.2.2-rc.5 上通过挂载验证。
- `dsh-blender-plugin@3.1.0-alpha.1`、`@nanmicoder/dsh-agent-teams@0.1.33` 使用已发布版本；
  peer 兼容性以仓库 `docs/compat-check.cjs` 的静态口径为准。

## English

This directory is the **online** source of `better-deepseek-harness-codex`, parallel to the
fully offline pack at the repository root. It ships no tarballs: the `.dspack` (v3 container,
manifest v5) records the nine plugins, their exact npm versions and upstream sources, and the
launcher downloads them from the registry on import. Build with
`python3 scripts/build-dspack-online.py . dist`; the artifact is
`better-deepseek-harness-codex-3.2.1-online.dspack` plus its SHA-256 sidecar. Importing
requires network access to npm (npmmirror works); GitHub is not contacted.
