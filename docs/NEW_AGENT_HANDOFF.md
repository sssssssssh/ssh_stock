# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor07-candidate-lookup-index-bound-fix-01-current) 和 [任务索引](tasks/README.md#factor07-candidate-lookup-index-bound-fix-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段演进一览（生产默认开关当前全部仍为 `False`）**：
   - **FACTOR-02**（9/9 正式基线 Wave `181fb70d`）：独立验收通过；Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03**（重复源码检查优化 Wave `e07b67ff`）：12/12 配对达标；Small `110.773s → 46.571s`（`-57.96%`）、Medium `225.002s → 152.603s`（`-32.18%`）。
   - **FACTOR-04**（因子引擎 CPU 优化 Wave `099b90ad`）：12/12 配对达标；Small `47.587s → 31.971s`（`-32.81%`，较 F02 累计 `-71.68%`）、Medium `154.401s → 106.687s`（`-30.90%`，较 F02 累计 `-54.37%`），`engine.factors.compute` 降 `-77.55% / -78.65%`。
   - **FACTOR-05**（因子输入复用 Wave `1afa2889`）：12/12 `LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`（`read.factors.*` 降 `-77.7% / -83.2%`，被 `_verify()` 抵消；保持关闭）。
   - **FACTOR-06**（PG17 临时溢写治理与 `V11` 候选查询优化 Wave `540fecc3`，业务代码 `7c912216` / 执行代码 `afcc2fcf`，`v24`/`AST v14`/`r1 v7`，4/4 CI `9300 passed / 90.03%`）：12/12 `FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`；Medium PG17 临时溢写由 `4,761.18 MiB` 降至 `17.25 MiB`（`-99.64%`），`trade_status`/`trend` lookup 降 `-78.11% / -82.71%`，但非 `row_key` 序分块写入的 `factor.total`/`opportunity.total` 出现锯齿抵消，E2E `-0.15% / -0.09%`，保持关闭。
   - **FACTOR-07（本轮最新）**：子任务 [BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01](tasks/BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01.md) 在第一阶段隔离 PG17.12 实测中证伪 `RowCompareExpr` 上界终止假设，严格触发停止门禁 **`STAGE1_SQL_VERIFICATION_FAILED_STOP`**（**0 行业务代码修改**，无迁移、无 12 轮实验），现停止等待 ChatGPT 独立审阅，切勿擅自开启生产开关或启动 FACTOR-08。
3. **FACTOR-07 第一阶段关键实测事实（起点基线 `095a30ad`，见 [FACTOR-07 验收报告](acceptance/BIZ_PERF_FACTOR_07_CANDIDATE_LOOKUP_INDEX_BOUND_FIX.md#factor07-stage1-result)）**：
   - 在隔离 Docker PG17.12（`work_mem=4MB`、`shared_buffers=512MB`、`autovacuum=on`）完成 22 组场景（R1 Never Analyzed 47K、R2 Stale MCV 47K、R3 Multi-table Analyzed、9K 未提交、非单调 `(ts_code, trade_date)` 分块锯齿 Batch 1–6、多自然键/Tombstone）对 OFF / V11 / `RowCompareExpr` 的 `EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)` 实测。
   - `RowCompareExpr` 虽达成 22/22 输出一致、全场景使用 `pk_data_publication_row`、0 临时溢写、0 Sort、0 Filter 移除，但 **PG17 B-tree 未将双侧 `ROW(table_name, row_key) <= ...` 上界设为 `continuescan = false` 终止条件**，导致非单调 miss 仍扫尽该表全部剩余叶页：R1/R2/R3 47K 耗时 `6,241–6,397 ms`（`270k–527k` hits，vs OFF `3.26–3.50 ms`）、9K 未提交 `1,135.75 ms`、分块锯齿仍线性增长 `2.96 → 183.57 ms`（`1,500 → 11,604` hits）。
   - 补充只读探测同时证实，在 `UNCOMMITTED_9K`（`reltuples=0`）下，纯等值 `LATERAL` 变体（`P1–P6`）仍会因三索引共享前缀 `(publication_id, table_name)` 而误选更窄的 `idx_publication_row_entity`（`4.56M` hits / `2.29–3.64s`）。
   - 同步在 [FACTOR-06 验收记录](acceptance/BIZ_PERF_FACTOR_06_PG_QUERY_OPTIMIZATION.md#factor06-pg-query-optimization-01-result) 补齐诊断样本（`3,470.69 MiB`，`output_digest` 占 `1.30%`）与正式 12 轮 Wave（`4,761.18 → 17.25 MiB`）及 FACTOR-05（`6.30 GiB`）的临时文件口径核对。
4. **下一阶段高把握候选方向（待独立审阅后立项，当前未启动）**：
   - **方向 1（零 Schema 改动）**：在 `PublicationWorkspace.upsert()`（或 `factor.total`/`opportunity.total` 写入端）将每个批次/分块按 `row_key` 升序排列后再查询写入，使全链路天然单调化并释放 `-78%/-83%` lookup 与 `-99.64%` 临时溢写收益；
   - **方向 2（单语句执行计划约束验证）**：验证保留 OFF 三列等值查询（`3.26–3.90 ms`）并仅在单语句内使用 `SET LOCAL enable_hashjoin = off`（或轻量 `ANALYZE`）是否全场景消除溢写与锯齿。
5. **技术环境与资源现场**：
   - Python 3.12 + PostgreSQL 17（Docker 隔离实验，严禁 Windows 宿主机安装业务依赖）；前端 Vue 3 + TypeScript + Vite；测试优先使用 Docker 与 GitHub Actions。
   - 当前最新代码执行基线仍为 `afcc2fcfc3ac3bdbc545c0d3744f7f4c1f478129`（`9300 passed / 1 skipped / 90.03%`，合同 `v24`/`AST v14`/`r1 v7`）。
   - 当前 Docker 现场：运行中容器 `0`（本轮隔离验证用 `factor07-pg17-01` 与 `factor07-app-01` 已安全停止，历史资源零删除；总保留 `130` 容器 / `32` 卷 / `5` 原镜像，`factor02-active.lock` 已释放）。
   - 剩余未确认项：固定性能镜像跨电脑完整构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`；生产库、TuShare、百万行级实测与对外部署均未获权。

`STAGE1_SQL_VERIFICATION_FAILED_STOP`、`PERFORMANCE_OPEN`、`FACTOR-08=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false`。
