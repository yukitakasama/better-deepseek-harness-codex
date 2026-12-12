# v3.2.1-pre-1 Release Notes

## 中文

### 摘要

- 基座 DSH 版本：`0.2.2-rc.5`。
- 整合包版本：`3.2.1-pre-1`；Git 标签：`pre`。
- 插件清单严格收敛为两个，顺序固定为 `dshmarket`、`dsh-billion-context`。
- `dshmarket` 固定为 `1.88.1`。
- `dsh-billion-context` 固定到 Git commit `0aeb85072b3c06594969eefc69ea5050b38e7e50`，来源为 `zrtzrt/dsh-billion-context-native`；该来源包实现原生进程内上下文压缩。
- 依赖、bundle、安装配置和打包元数据均不声明第三个插件。

### 验证

- `node docs/compat-check.cjs` 验证 bundle 与 dependency 完全相同且只包含上述两个插件，顺序不变，并检查 DSH 兼容声明。
- `node docs/check-release-notes.cjs` 验证本双语发布说明。
- `python3 scripts/build-dspack.py . <临时目录>` 验证 `.dspack` 与 SHA-256 sidecar。
- 使用隔离 `DSH_HOME` 和 DSH `0.2.2-rc.5` 执行 `dsh --dump-config`，验证真实启动退出码为 0；输出中的 bundle 列表只有官方 base/web 与上述两个插件。

## English

### Summary

- DSH host: `0.2.2-rc.5`.
- Pack version: `3.2.1-pre-1`; Git tag: `pre`.
- The plugin list is strictly reduced to two entries, in fixed order: `dshmarket`, then `dsh-billion-context`.
- `dshmarket` is pinned to `1.88.1`.
- `dsh-billion-context` is pinned to Git commit `0aeb85072b3c06594969eefc69ea5050b38e7e50` from `zrtzrt/dsh-billion-context-native`; the source package provides native in-process context compression.
- Dependencies, bundles, install configuration, and packed metadata declare no third plugin.

### Validation

- `node docs/compat-check.cjs` verifies that bundles and dependencies match exactly, contain only the two required plugins, preserve their order, and satisfy the DSH compatibility declarations.
- `node docs/check-release-notes.cjs` validates these bilingual release notes.
- `python3 scripts/build-dspack.py . <temporary-directory>` validates the `.dspack` archive and SHA-256 sidecar.
- With an isolated `DSH_HOME`, DSH `0.2.2-rc.5` runs `dsh --dump-config` and exits 0; the resulting bundle list contains only the official base/web bundles plus the two required plugins.
