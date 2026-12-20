# 在线版（非离线）整合包

本目录是 `better-deepseek-harness-codex` 的**在线版**源文件：与仓库根目录的离线版并列，
但不在包内携带任何 `vendor/*.tgz`。`.dspack` 里只有插件清单与固定依赖坐标，
导入时由启动器从 npm registry 解析并安装依赖。

- 格式：`.dspack` v3（纯 ZIP + 根 `dspack.json`）承载 `manifest` v5，遵循
  [DSH-PackForge](https://github.com/DSH-PackForge/DSH-PackForge) 现行规范。
- 版本：**3.3.2**。基座：DSH `0.3.0-rc.4`（`dshVersion` 精确锁定，`dshVersions` 只列实测版本）。
- 与离线版的区别：包体约 2.8 KB（离线版约 62.8 MB），不内嵌插件 tarball 或 `vendor/`；
  导入时只需访问 npm registry（npmmirror 可整体替代），不再需要访问 GitHub。

## 插件清单（11 个，全部来自 npm）

| 插件 | 版本 | 来源 | 上游仓库 |
|---|---|---|---|
| `dshmarket` | 1.88.5 | [npm](https://www.npmjs.com/package/dshmarket/v/1.88.5) | [dsh-market/dsh-market](https://github.com/dsh-market/dsh-market) |
| `dsh-flash-presets` | 0.4.2 | [npm](https://www.npmjs.com/package/dsh-flash-presets/v/0.4.2) | [LarryE135/dsh-flash-presets](https://github.com/LarryE135/dsh-flash-presets) |
| `dsh-mobile-plugin` | 0.5.204 | [npm](https://www.npmjs.com/package/dsh-mobile-plugin/v/0.5.204) | [WNLUO/dsh-mobile-plugin](https://github.com/WNLUO/dsh-mobile-plugin) |
| `dsh-better-sidebar` | 0.35.1 | [npm](https://www.npmjs.com/package/dsh-better-sidebar/v/0.35.1) | [omdsh-dev/DSH-better-sidebar](https://github.com/omdsh-dev/DSH-better-sidebar) |
| `billion-context` | 0.1.219 | [npm](https://www.npmjs.com/package/billion-context/v/0.1.219) | [ranxianglei/billion-context](https://github.com/ranxianglei/billion-context) |
| `dsh-windows-mcp` | 0.2.22 | [npm](https://www.npmjs.com/package/dsh-windows-mcp/v/0.2.22) | [helloHub1212/dsh-windows-mcp](https://github.com/helloHub1212/dsh-windows-mcp) |
| `dsh-whale-widget` | 0.4.2 | [npm](https://www.npmjs.com/package/dsh-whale-widget/v/0.4.2) | [MeteorNOX/DeepSeek-Balance-Whale-Widget](https://github.com/MeteorNOX/DeepSeek-Balance-Whale-Widget) |
| `cremator-dsh` | 0.2.7 | [npm](https://www.npmjs.com/package/cremator-dsh/v/0.2.7) | [zman406986/Agent-Memory-CREMATOR](https://github.com/zman406986/Agent-Memory-CREMATOR) |
| `dsh-blender-plugin` | 3.1.0-alpha.1 | [npm](https://www.npmjs.com/package/dsh-blender-plugin/v/3.1.0-alpha.1) | [sixtysevenlf/dsh-blender-plugin](https://github.com/sixtysevenlf/dsh-blender-plugin) |
| `@nanmicoder/dsh-agent-teams` | 0.1.34 | [npm](https://www.npmjs.com/package/@nanmicoder/dsh-agent-teams/v/0.1.34) | [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) |
| `dsh-ptc-python-win` | 0.1.0 | [npm](https://www.npmjs.com/package/dsh-ptc-python-win/v/0.1.0) | [yukitakasama/dsh-ptc-python-win](https://github.com/yukitakasama/dsh-ptc-python-win) |

本版相对 3.3.1 的清单变化：移除 `dsh-context@0.97.0` 与 `dsh-rea@1.6.1`（连同其 `github:Fanqi89/dsh-rea` 坐标）；
新增 `cremator-dsh@0.2.7` 与 `dsh-ptc-python-win@0.1.0`。11 个版本均已确认存在于 npm 与 npmmirror 且 integrity 一致；
`pnpm-workspace.yaml` 的 `minimumReleaseAgeExclude` 逐条登记全部 11 个版本，避免首次安装被 pnpm 的
`minimumReleaseAge`（默认 1 天）拦下。本版没有任何 GitHub 固定 commit 依赖。

`manifest.dependencies` 遵循 PackForge v5 的「坐标 → 固定版本」写法，本版 11 项均直接是包名到精确版本
（如 `"cremator-dsh": "0.2.7"`、`"dsh-ptc-python-win": "0.1.0"`）。`package.json.dependencies` 与之一致，
`package.json.dsh.profile.bundles` 与 `manifest.bundles` 相同（2 个官方基座 + 11 个插件）。

## 构建

```bash
python3 scripts/build-dspack-online.py . dist
```

产物：

- `dist/better-deepseek-harness-codex-3.3.2-online.dspack`（GitHub Release 附件实测 2,810 字节，SHA-256 `4d82ada7563ba5df9152d1da0b02e62a022ad3265065c473c730f0ccb47165b4`）
- `dist/better-deepseek-harness-codex-3.3.2-online.dspack.sha256`（64 字节，无换行）

脚本会先校验清单（manifest v5/profile、精确 npm 版本、`package.json.dependencies` 等于由坐标推导的包名/规格、
`bundles` 与派生的 11 个插件包名一致、无 `vendored`/`offline`/本地或浮动规格），再写包；校验失败不会留下半成品。

## 导入

1. 在支持 PackForge v5 的启动器中导入 `.dspack`（或按清单重建 profile 后安装依赖）。
2. 启动器会为 11 个 npm 依赖访问 registry；本版不再访问 GitHub。
3. 国内网络可把 npm registry 指向 npmmirror（`https://registry.npmmirror.com`），它可完整替代 npm 访问。

## 兼容性

- 明确声明 / 覆盖 0.3.0 线：`dsh-better-sidebar@0.35.1`（`engines.dsh >=0.3.0-rc.1 <0.4.0`）、
  `dsh-mobile-plugin@0.5.204` 与 `dshmarket@1.88.5`（peer 含 `^0.3.0-alpha.1` / `^0.3.0-0`）、
  `dsh-flash-presets@0.4.2`（上游已验证 0.3.0-alpha.1 / rc.1 / rc.2）、
  `@nanmicoder/dsh-agent-teams@0.1.34`（`compatibility.json` 把 0.3.0-rc.1 列为 preview host）。
- `cremator-dsh@0.2.7`：无 `engines.dsh`，唯一 DSH 声明是可选 peer `@deepseek-ai/dsh >=0.0.0-0`（覆盖 0.3.0-rc.4）；
  `engines.node >=22.16.0 <23.0.0 || >=24.0.0`。上游 README 基准基于 DSH 0.2.3；本版以该范围加隔离实测纳入，
  运行时 `evaluatePluginCompatibility` 返回 `undefined`，`--dump-config` 组合出 `cremator` / `cremator-client`。
  **上游 main 的 0.2.8 尚未发布 npm（无 tag/发行包，仓库不含 dist），本包用 npm latest 0.2.7；只验证安装、依赖解析与配置组合，不认证压缩效果。**
- `dsh-ptc-python-win@0.1.0`：仅 Windows 的 CPython PTC 运行时 provider；只声明 `engines.node >=20`，无 `engines.dsh`/peer，
  运行时求值返回 `undefined`，`--dump-config` 组合出 `preset-ptc-python` 与 `ptc-python-client`。需要本机 CPython；
  无文件沙箱约束（`sandboxMode` 为 `undefined`），每次 `run_code` 新起进程。
- 上游暂无 0.3.0 适配、保留原版：`dsh-windows-mcp@0.2.22`、`dsh-whale-widget@0.4.2`、`dsh-blender-plugin@3.1.0-alpha.1`、
  `billion-context@0.1.219`（均无 `engines.dsh` 声明，四者在 DSH 0.3.0-rc.4 上实测可挂载）。
- 静态口径以仓库 `docs/compat-check.cjs` 为准：11 个插件、0 失败、0 已知不兼容警告。

## 验证（3.3.2，基于 GitHub Release 发布附件）

- 离线与在线容器由仓库 Release 工作流构建并发布，已下载附件复核：离线附件 62,809,037 字节（SHA-256 `1563769a97dbc99196b0c007ab5f2bc8858d4e29d587aee999fc05e359a91b7d`），内容与本地重建逐条目一致；
  在线容器 2,810 字节（SHA-256 `4d82ada7563ba5df9152d1da0b02e62a022ad3265065c473c730f0ccb47165b4`）、manifest v5 / `.dspack` v3，ZIP 恰含 `dspack.json` 与 4 份 profile 文件，无 `vendor/`，profile 文件与 `online/` 源字节一致，64 字节 sidecar 与包体 SHA-256 一致。
- 隔离临时 `DSH_HOME` 中解出在线 `.dspack`，冷 store 下 `pnpm install` 退出码 0（+131 个包）；
  lockfile 记录 `cremator-dsh@0.2.7`、`@cremator/core@0.2.7`、`dsh-ptc-python-win@0.1.0`，`git+` 条目为 0。
- 同一隔离 profile 上 DSH 0.3.0-rc.4 CLI `--dump-config`：退出码 0、stderr 0 行、250 条顶层配置项，
  13 个 bundle 顺序末尾为 `dsh-ptc-python-win`，含 `cremator`、`cremator-client`、`preset-ptc-python`、`ptc-python-client`，
  不含 `dsh-context`、`dsh-rea`、`rea-mcp`、`rea-linux`。本次验证只访问 npm registry，未访问 GitHub。

## English

This directory is the **online** source of `better-deepseek-harness-codex`, parallel to the fully offline pack
at the repository root. It ships no tarballs: the `.dspack` (v3 container, manifest v5) records the eleven
plugins and exact npm versions, and the launcher resolves them on import. Build with
`python3 scripts/build-dspack-online.py . dist`; the artifact is
`better-deepseek-harness-codex-3.3.2-online.dspack` (measured at 2,810 bytes from the published GitHub Release asset, SHA-256
`4d82ada7563ba5df9152d1da0b02e62a022ad3265065c473c730f0ccb47165b4`) plus its SHA-256 sidecar.

All eleven plugins are exact npm versions: `dshmarket` 1.88.5, `dsh-flash-presets` 0.4.2,
`dsh-mobile-plugin` 0.5.204, `dsh-better-sidebar` 0.35.1, `billion-context` 0.1.219,
`dsh-windows-mcp` 0.2.22, `dsh-whale-widget` 0.4.2, `cremator-dsh` 0.2.7,
`dsh-blender-plugin` 3.1.0-alpha.1, `@nanmicoder/dsh-agent-teams` 0.1.34 and `dsh-ptc-python-win` 0.1.0.
Compared with 3.3.1, `dsh-context@0.97.0` and `dsh-rea@1.6.1` (and its `github:Fanqi89/dsh-rea` coordinate)
were removed, and `cremator-dsh@0.2.7` and `dsh-ptc-python-win@0.1.0` were added. Both new packages were
confirmed on npm and npmmirror with identical integrity, and `minimumReleaseAgeExclude` registers all eleven
exact versions. This version has no GitHub-pinned dependency.

`manifest.dependencies` maps each package name directly to an exact version (for example
`"cremator-dsh": "0.2.7"` and `"dsh-ptc-python-win": "0.1.0"`); `package.json.dependencies` matches it and
`package.json.dsh.profile.bundles` equals `manifest.bundles` (two official base bundles plus eleven plugins).

Importing requires only the npm registry (npmmirror can substitute completely); GitHub is no longer contacted.

Compatibility: `dsh-better-sidebar@0.35.1`, `dsh-mobile-plugin@0.5.204`, `dshmarket@1.88.5`,
`dsh-flash-presets@0.4.2` and `@nanmicoder/dsh-agent-teams@0.1.34` declare or were verified against the
0.3.0 line. `cremator-dsh@0.2.7` has no `engines.dsh`, only the optional peer `@deepseek-ai/dsh >=0.0.0-0`
(admits 0.3.0-rc.4); its upstream README benchmarks used DSH 0.2.3, and it is included here on that range
plus isolated validation (runtime evaluation `undefined`, `--dump-config` composes `cremator` and
`cremator-client`). Upstream `main`'s 0.2.8 is not yet on npm and ships no `dist`; the pack uses npm latest
0.2.7 and validates installation, resolution and config composition only, not compaction quality.
`dsh-ptc-python-win@0.1.0` is a Windows-only CPython PTC runtime provider declaring only `engines.node >=20`;
runtime evaluation is `undefined` and `--dump-config` composes `preset-ptc-python` and `ptc-python-client`.
It needs a local CPython interpreter, has no file sandbox constraints (`sandboxMode` is `undefined`), and
starts a fresh process per `run_code`. `dsh-windows-mcp@0.2.22`, `dsh-whale-widget@0.4.2`,
`dsh-blender-plugin@3.1.0-alpha.1` and `billion-context@0.1.219` stay at their current versions because
upstream publishes no 0.3.0 adaptation; all four mount on DSH 0.3.0-rc.4 in practice.

Verification of the published GitHub Release assets: the online container is 2,810 bytes with manifest v5 / `.dspack` v3, exactly
`dspack.json` plus four profile files matching the `online/` source bytes, and a 64-byte sidecar matching
the package SHA-256. In an isolated temporary `DSH_HOME` the extracted profile installed with pnpm 11.21.0
from a cold store: exit 0, 131 packages added; the lockfile records `cremator-dsh@0.2.7`,
`@cremator/core@0.2.7` and `dsh-ptc-python-win@0.1.0` with zero `git+` entries. `--dump-config` on that
profile exited 0 with 0 stderr lines and 250 top-level config entries, `dsh-ptc-python-win` last in the
13-bundle order, including `cremator`, `cremator-client`, `preset-ptc-python` and `ptc-python-client` and
excluding `dsh-context`, `dsh-rea`, `rea-mcp` and `rea-linux`. The online validation accessed npm only.
