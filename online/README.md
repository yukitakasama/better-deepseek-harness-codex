# 在线版（非离线）整合包

本目录是 `better-deepseek-harness-codex` 的**在线版**源文件：与仓库根目录的离线版并列，
但不在包内携带任何 `vendor/*.tgz`。`.dspack` 里只有插件清单、固定依赖坐标和来源记录，
导入时由启动器从 npm registry 与 GitHub 解析并安装依赖。

- 格式：`.dspack` v3（纯 ZIP + 根 `dspack.json`）承载 `manifest` v5，遵循
  [DSH-PackForge](https://github.com/DSH-PackForge/DSH-PackForge) 现行规范。
- 基座：DSH `0.3.0-rc.4`（`dshVersion` 精确锁定，`dshVersions` 只列实测版本）。
- 与离线版的区别：包体约 3 KB（离线版约 64 MB），不内嵌插件 tarball 或 `vendor/`；
  导入时必须能访问 npm registry，并且 `dsh-rea` 需要从 GitHub 拉取固定 commit。
  这与离线版的“导入及依赖完全自包含”不同。

## 插件清单（11 个）

| 插件 | 版本 | 来源 | 上游仓库 |
|---|---|---|---|
| `dshmarket` | 1.88.5 | [npm](https://www.npmjs.com/package/dshmarket/v/1.88.5) | [dsh-market/dsh-market](https://github.com/dsh-market/dsh-market) |
| `dsh-flash-presets` | 0.4.2 | [npm](https://www.npmjs.com/package/dsh-flash-presets/v/0.4.2) | [LarryE135/dsh-flash-presets](https://github.com/LarryE135/dsh-flash-presets) |
| `dsh-mobile-plugin` | 0.5.204 | [npm](https://www.npmjs.com/package/dsh-mobile-plugin/v/0.5.204) | [WNLUO/dsh-mobile-plugin](https://github.com/WNLUO/dsh-mobile-plugin) |
| `dsh-better-sidebar` | 0.35.1 | [npm](https://www.npmjs.com/package/dsh-better-sidebar/v/0.35.1) | [omdsh-dev/DSH-better-sidebar](https://github.com/omdsh-dev/DSH-better-sidebar) |
| `billion-context` | 0.1.219 | [npm](https://www.npmjs.com/package/billion-context/v/0.1.219) | [ranxianglei/billion-context](https://github.com/ranxianglei/billion-context) |
| `dsh-windows-mcp` | 0.2.22 | [npm](https://www.npmjs.com/package/dsh-windows-mcp/v/0.2.22) | [helloHub1212/dsh-windows-mcp](https://github.com/helloHub1212/dsh-windows-mcp) |
| `dsh-whale-widget` | 0.4.2 | [npm](https://www.npmjs.com/package/dsh-whale-widget/v/0.4.2) | [MeteorNOX/DeepSeek-Balance-Whale-Widget](https://github.com/MeteorNOX/DeepSeek-Balance-Whale-Widget) |
| `dsh-context` | 0.97.0 | [npm](https://www.npmjs.com/package/dsh-context/v/0.97.0) | [bowenliang123/dsh-context](https://github.com/bowenliang123/dsh-context) |
| `dsh-blender-plugin` | 3.1.0-alpha.1 | [npm](https://www.npmjs.com/package/dsh-blender-plugin/v/3.1.0-alpha.1) | [sixtysevenlf/dsh-blender-plugin](https://github.com/sixtysevenlf/dsh-blender-plugin) |
| `@nanmicoder/dsh-agent-teams` | 0.1.34 | [npm](https://www.npmjs.com/package/@nanmicoder/dsh-agent-teams/v/0.1.34) | [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) |
| `dsh-rea` | 1.6.1 | [GitHub commit f0af7f9](https://github.com/Fanqi89/dsh-rea/commit/f0af7f9bec0d27880b678e116f00889a73c4d4d4)（未发布 npm） | [Fanqi89/dsh-rea](https://github.com/Fanqi89/dsh-rea) |

前 10 个是 npm 精确版本，均已确认存在于 npm 与 npmmirror；`pnpm-workspace.yaml` 的
`minimumReleaseAgeExclude` 逐条登记这 10 个版本，避免首次安装被 pnpm 的
`minimumReleaseAge`（默认 1 天）拦下。`dsh-rea@1.6.1` 只从 GitHub 获取，按完整 commit
`f0af7f9bec0d27880b678e116f00889a73c4d4d4` 固定，不使用分支、tag 或短 SHA；它不在
`minimumReleaseAgeExclude` 中，因为 Git 依赖不按 npm 发布年龄计算。

`manifest.dependencies` 遵循 PackForge v5 的「坐标 → 固定版本」写法：npm 项是包名到精确
版本，GitHub 项是 `"github:Fanqi89/dsh-rea": "f0af7f9bec0d27880b678e116f00889a73c4d4d4"`。
`package.json.dependencies` 是启动器据此重建后的包名快照，因此写成
`"dsh-rea": "github:Fanqi89/dsh-rea#f0af7f9bec0d27880b678e116f00889a73c4d4d4"`；
两份清单与 `package.json` 的 `bundles` 均包含 `dsh-rea`。

## 构建

```bash
python3 scripts/build-dspack-online.py . dist
```

产物：

- `dist/better-deepseek-harness-codex-3.3.1-online.dspack`
- `dist/better-deepseek-harness-codex-3.3.1-online.dspack.sha256`（64 字节，无换行）

脚本会先校验清单（manifest v5/profile、10 个精确 npm 版本与 1 个 GitHub 固定 commit、
`package.json.dependencies` 等于由坐标推导的包名/规格、`bundles` 与派生的 11 个插件包名
一致、无 `vendored`/`offline`/本地或浮动规格），再写包；校验失败不会留下半成品。

## 导入

1. 在支持 PackForge v5 的启动器中导入 `.dspack`（或按清单重建 profile 后安装依赖）。
2. 启动器会为 10 个 npm 依赖访问 registry，并为 `dsh-rea` 访问 GitHub 拉取上述 commit；
   首次导入需要联网。
3. 国内网络可把 npm registry 指向 npmmirror（本机默认已是 `https://registry.npmmirror.com`）；
   该镜像设置不替代对 GitHub 的访问。

## 兼容性

npm 插件与离线版使用同一组版本；`dsh-rea@1.6.1` 同样随本版纳入：

- 明确支持 0.3.0 线：`dsh-better-sidebar@0.35.1`（`engines.dsh >=0.3.0-rc.1 <0.4.0`）、
  `dsh-context@0.97.0`（`>=0.3.0-rc.2`）、`dsh-mobile-plugin@0.5.204` 与 `dshmarket@1.88.5`
  （peer 含 `^0.3.0-alpha.1` / `^0.3.0-0`）、`dsh-flash-presets@0.4.2`（上游已验证
  0.3.0-alpha.1 / rc.1 / rc.2）、`@nanmicoder/dsh-agent-teams@0.1.34`（`compatibility.json`
  把 0.3.0-rc.1 列为 preview host）。
- `dsh-rea@1.6.1`：configuration-only bundle，通过 `@deepseek-ai/dsh-mcp-client` 接入本地 REA
  MCP 服务器；`engines.dsh >=0.2.1-rc.2`（覆盖 0.3.0-rc.4），可选 peer
  `@deepseek-ai/dsh-mcp-client >=0.2.1-rc.2`。上游 `docs/COMPAT-VERSIONS.md` 只审计到
  `0.2.2-rc.1`，没有 0.3.0 线的上游声明，本版以 engine 范围及隔离实测纳入。REA 引擎本身
  不随包提供：首次启用优先使用本地 `~/.rea/dsh/agents/6.9.0`，否则经
  `npx -y rea-agents@6.9.0 mcp` 联网获取；可用上游 `scripts/setup-rea-tools.ps1` / `.sh` 预装。
- 上游暂无 0.3.0 适配、保留原版：`dsh-windows-mcp@0.2.22`（最新 0.2.24 未提 0.3.0）、
  `dsh-whale-widget@0.4.2`（最新 0.4.3 未提 0.3.0）、`dsh-blender-plugin@3.1.0-alpha.1`
  （已是发布最新，peer 范围按严格 semver 不覆盖 0.3.0-rc.4）、`billion-context@0.1.219`
  （npm latest，无 `engines.dsh`，自带 `dsh.bundle.patch.yml`）。四者均在 DSH 0.3.0-rc.4
  上实测可挂载。
- 静态口径以仓库 `docs/compat-check.cjs` 为准；本次修改的隔离安装与配置组合结果见根目录
  `README.md` 的验证章节。

## English

This directory is the **online** source of `better-deepseek-harness-codex`, parallel to the
fully offline pack at the repository root. It ships no tarballs: the `.dspack` (v3 container,
manifest v5) records the eleven plugins, pinned dependency coordinates and upstream sources,
and the launcher resolves them on import. Build with
`python3 scripts/build-dspack-online.py . dist`; the artifact is
`better-deepseek-harness-codex-3.3.1-online.dspack` plus its SHA-256 sidecar.

Ten plugins are exact npm versions: `dshmarket` 1.88.5, `dsh-flash-presets` 0.4.2,
`dsh-mobile-plugin` 0.5.204, `dsh-better-sidebar` 0.35.1, `billion-context` 0.1.219,
`dsh-windows-mcp` 0.2.22, `dsh-whale-widget` 0.4.2, `dsh-context` 0.97.0,
`dsh-blender-plugin` 3.1.0-alpha.1 and `@nanmicoder/dsh-agent-teams` 0.1.34. The eleventh,
`dsh-rea` 1.6.1, is published only on GitHub, so `manifest.dependencies` pins the PackForge
coordinate `"github:Fanqi89/dsh-rea": "f0af7f9bec0d27880b678e116f00889a73c4d4d4"` and
`package.json` contains the launcher-derived snapshot
`"dsh-rea": "github:Fanqi89/dsh-rea#f0af7f9bec0d27880b678e116f00889a73c4d4d4"`. A full
forty-character commit is required; branches, tags and short SHAs are rejected.

Importing requires network access to npm (npmmirror works for npm packages) **and** GitHub
for the pinned `dsh-rea` commit; Git dependencies do not use npm's release-age exemptions.
`dsh-rea` is a configuration-only bridge: it inserts the enabled `rea-mcp` row and disabled
WSL `rea-linux` row, and contributes the `reverse-engineer-anything` skill. The REA engine is
not bundled. On first enablement the bridge prefers a local `~/.rea/dsh/agents/6.9.0` and
otherwise fetches `rea-agents@6.9.0` via `npx -y rea-agents@6.9.0 mcp`, which needs network
unless preinstalled with upstream `scripts/setup-rea-tools.ps1` / `.sh`.

The base is DSH `0.3.0-rc.4`. `dsh-rea` declares `engines.dsh >=0.2.1-rc.2` with optional peer
`@deepseek-ai/dsh-mcp-client >=0.2.1-rc.2`; upstream compatibility audits only go through
`0.2.2-rc.1`, so inclusion relies on that engine range and isolated validation. `dshmarket`
1.88.5, `dsh-mobile-plugin` 0.5.204, `dsh-better-sidebar` 0.35.1, `dsh-context` 0.97.0 and
`@nanmicoder/dsh-agent-teams` 0.1.34 explicitly declare the 0.3.0 line, and
`dsh-flash-presets` 0.4.2 was verified upstream on 0.3.0-alpha.1 / rc.1 / rc.2.
`dsh-windows-mcp` 0.2.22, `dsh-whale-widget` 0.4.2, `dsh-blender-plugin` 3.1.0-alpha.1 and
`billion-context` 0.1.219 are kept because upstream publishes no 0.3.0 adaptation; all four
mount on DSH 0.3.0-rc.4 in practice.