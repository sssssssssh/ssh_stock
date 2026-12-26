# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#storage-retention-warmup-reuse-01-current) 和 [任务索引](tasks/README.md#storage-retention-warmup-reuse-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段演进一览（生产默认开关当前全部仍为 `False`）**：
   - **FACTOR-02**（9/9 基线 Wave `181fb70d`）：Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03 / 04 / 08 & R1**（F03 源码优化 + F04 因子 CPU + F08 趋势/机会/回撤裁剪）：Medium E2E 累计较 F02 降 **`-65.6%`**（`233.793 → 80.513s`）。
   - **FACTOR-05/06/07/07-R2**：输入复用与三套纯 SQL 候选查询方案（`V11`/`RowCompareExpr`/`B1`）均保持关闭。
   - **FACTOR-09**（SHA `d163a782`）：取消防阻塞（`CANCEL-LOCK-01`）、原子发布精确归因、`data_publication.py` 键校验加固及本地 Docker 编排。
   - **FACTOR-10 Part 1 + Part 2**（SHA `03727fe8`）：因子引擎 28 处 `groupby.transform(lambda)` 向量化 + `calculation_frame.py` 元组直建 DataFrame，80 股隔离 PG17 常规对照端到端再降 **`-36.84%`**（`46.9361 → 29.6427 s`）。
   - **STORAGE-RETENTION-01 & WARMUP-REUSE-01（当前最新，代码+CI 验收 SHA `9a1a5fb450b8639e4baa0f6c30c19330f33716e8`）**：
     - 迁移 `0059_publication_row_retention` + 受控分批清理 CLI（`publication-row-purge`）+ 本地 PG17 调优（`1GB/32MB/512MB/4GB`），本地 `stock_db_local` 实测回收 `83.9 GB`（`90 GB → 6.13 GB`，4 张审计表与全部业务表 100% 保留）。
     - `backend/app/services/warmup_reuse.py` fail-closed 预热复用（门控于 `recalculation_latency_optimization_enabled`，默认 `False`），消除 10× 预热暂存写放大，隔离 PG17 7 张发布表 100% 零差异等价。
     - 4/4 GitHub Actions CI `attempt 1 SUCCESS`（Main `51802914493` `9,409 passed / 1 skipped / 90.21%`、A4-1 `51802914516`、A4-2 `51802914580`、Publication V1.3 `51802914693`）。详见 [阶段 1+2 验收报告](acceptance/STORAGE_RETENTION_AND_WARMUP_REUSE_01.md#storage-retention-warmup-reuse-01-result)。
3. **技术环境与资源现场**：
   - Python 3.12 + PostgreSQL 17（Alembic head `0059_publication_row_retention`）；前端 Vue 3 + TypeScript + Vite；测试优先使用 Docker 与 GitHub Actions。
   - 当前最新代码与 CI 验收基线：`9a1a5fb450b8639e4baa0f6c30c19330f33716e8`（合同 `v26`/`AST v16`/`r1 v11`）。
   - 推荐下一阶段：验证本地日常增量补算表现，逐步将精力回归选股策略、因子研究、历史回测与前端产品能力（长期百万行 `-30%` 合同仍 `PERFORMANCE_OPEN`）。

`STORAGE_RETENTION_AND_WARMUP_REUSE_COMPLETE`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V11 execution_authorized=false`。
