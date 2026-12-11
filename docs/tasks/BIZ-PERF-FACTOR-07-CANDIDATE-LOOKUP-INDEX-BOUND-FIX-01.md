# BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01：PG17 候选查询 `RowCompareExpr` 索引上下界专项验证

## 1. 任务目标与停止门禁

- **起点基线**：`095a30ad6c4923ef816bac0b65b8e9057d9cb4c0`（`master == origin/master`，工作区 `CLEAN`）。
- **核心原则**：先在隔离 PG17 容器中实测证明 `RowCompareExpr`（`(c.table_name, c.row_key) >= ... AND <= ...`）在所有关键场景均消除无效索引扫描，**只有第一阶段全部通过才允许修改正式代码**；若任一关键场景无法证明有效，立即停止于第一阶段、保留全部证据、严禁修改正式业务代码。
- **范围约束**：不执行 12 轮正式业务性能实验、不修改数据结构/索引/迁移/金融算法、生产优化开关保持 `False`、不进入 `FACTOR-08`。

## 2. 第一阶段实测结论（已触发停止门禁）

在隔离 Docker PG17.12（`shared_buffers=512MB`、`work_mem=4MB`、`max_connections=20`、`autovacuum=on`，1 PG + 1 App + 1 卷 + 1 内部网络，0 新镜像/0 公网端口）上，对 **OFF**、**V11**、**RowCompareExpr** 三种 SQL 方案完成全部 22 组场景（R1 Never Analyzed 47K、R2 Stale MCV 47K、R3 Multi-table Analyzed、9K 未提交候选、非单调 `(ts_code, trade_date)` 分块锯齿 Batch 1–6 及多自然键/Tombstone/公共回退等价性）的 `EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)` 实测：

- **结果等价性**：22/22 场景三种方案返回结果 100% 一致；`RowCompareExpr` 在所有场景均使用 `pk_data_publication_row`、`Temp Written Blocks = 0`、`Sort = 0`、`Rows Removed by Filter = 0`。
- **关键失败项（第一阶段标准 #3 与 #4 不通过）**：PG17 B-tree 索引访问方法对双侧组合不等式 `ROW(table_name, row_key) >= ... AND ROW(table_name, row_key) <= ...` 仅将下界 `>=` 用于定位起始叶页，**上界 `<=` 未能触发 `continuescan = false` 终止扫描**。在非单调 miss 场景下，`RowCompareExpr` 依然向后扫描至该 `table_name` 的索引末端：
  - `R1_never_analyzed_47k_0pct_nonmonotonic`：`6,241.59 ms`（`270,500` Shared Hit Blocks，vs OFF `3.26 ms` / `1,500` hits）；
  - `R2_stale_mcv_47k_state_0pct_nonmonotonic`：`6,397.50 ms`（`527,350` Shared Hit Blocks）；
  - `R3_analyzed_multitable_factor_0pct_nonmonotonic`：`6,278.35 ms`；
  - `UNCOMMITTED_9K_0pct_nonmonotonic`：`1,135.75 ms`；
  - `SAWTOOTH_chunk2_batch1..6`：仍呈线性增长 **`2.96 → 37.82 → 70.98 → 104.19 → 139.01 → 183.57 ms`**（`1,500 → 11,604` hits）。

## 3. 执行结果与当前状态

- **状态**：**`STAGE1_SQL_VERIFICATION_FAILED_STOP / NO_CODE_CHANGE / INDEPENDENT_REVIEW_PENDING`**。
- **代码改动**：**0 行生产业务代码修改**（未进入第二、三阶段；无数据库迁移；生产默认开关全部保持 `False`）。
- **文档与证据**：完成 FACTOR-06 临时文件统计口径勘误与 FACTOR-07 完整验证验收报告（见 [FACTOR-07 验收记录](../acceptance/BIZ_PERF_FACTOR_07_CANDIDATE_LOOKUP_INDEX_BOUND_FIX.md#factor07-stage1-result)），交 ChatGPT 独立审阅后再决定下一阶段优化方案。`FACTOR-08 = NOT_STARTED`。
