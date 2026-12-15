<a id="factor07-stage1-result"></a>

# BIZ-PERF-FACTOR-07：PG17 候选查询 `RowCompareExpr` 索引上下界专项验证报告

## 1. 原始问题与任务背景

- **起点基线**：`095a30ad6c4923ef816bac0b65b8e9057d9cb4c0`（`master == origin/master`，工作区 `CLEAN`）。
- **FACTOR-06 遗留问题**：在 FACTOR-06 正式 12-Arm 配对 Wave `540fecc3` 中，`V11` 将 Medium PG17 临时文件溢写由 `4,761.18 MiB` 降至 `17.25 MiB`（`-99.64%`），并将按 `(trade_date, ts_code)` 单调序写入的 `trade_status.total` / `trend.total` 候选查询分别降低 `-78.11%` / `-82.71%`；但在块内按 `(ts_code, trade_date)` 非单调 `row_key` 序写入的 `factor.total`（`+4.09s`）与 `opportunity.total`（`+1.98s`）出现每块锯齿抵消收益，致 Medium E2E 几乎持平（`107.772s → 107.677s`，`-0.09%`）。
- **本轮验证假设**：将 `V11` 的分列范围条件改为 PostgreSQL 原生组合比较 `RowCompareExpr`，在真实隔离 PG17.12 中先验证执行计划与索引上下界行为；**严格遵守“第一阶段任一关键场景不通过即停止，不得修改正式业务代码”门禁**。

## 2. 三种 SQL 方案对比

| 方案 | `data_publication_row` 连接条件 | 设计意图 |
|---|---|---|
| **A. OFF**（R5 原始） | `LEFT JOIN data_publication_row c ON c.publication_id = :publication AND c.table_name = :table_name AND c.row_key = jsonb_build_array({key_sql})` | 完整主键等值；空表/陈旧统计下易被规划器选入 `Hash Left Join` 引发溢写 |
| **B. V11**（FACTOR-06 ON） | `LEFT JOIN LATERAL (... WHERE c.publication_id = :publication AND c.table_name >= :table_name AND c.table_name <= :table_name AND c.row_key >= jsonb_build_array({key_sql}) AND c.row_key <= jsonb_build_array({key_sql}) ORDER BY c.table_name, c.row_key LIMIT 1) c ON true` | 规避 Hash Join 与陈旧 MCV 误选二级索引；但分列范围导致部分场景退化 |
| **C. RowCompareExpr**（FACTOR-07 候选） | `LEFT JOIN LATERAL (... WHERE c.publication_id = :publication AND (c.table_name, c.row_key) >= (:table_name, jsonb_build_array({key_sql})) AND (c.table_name, c.row_key) <= (:table_name, jsonb_build_array({key_sql})) ORDER BY c.table_name, c.row_key LIMIT 1) c ON true` | 检验 PG17 复合 B-tree 主键 `(publication_id, table_name, row_key)` 是否对 `RowCompareExpr` 同时下推上下界停止键 |

## 3. 隔离 PG17 环境与资源合规

- **数据库与镜像**：复用既有镜像 `postgres:17-bookworm`（PG `17.12`）与 `ssh-stock-factor-recovery-app:20261117-01`，**0 新增镜像**、**0 公网端口**、内部隔离网络 `factor07-net-01`（`--internal`）、1 PG（2 CPU / 3 GiB，`shared_buffers=512MB`、`work_mem=4MB`、`max_connections=20`、`autovacuum=on`）+ 1 App（2 CPU / 4 GiB，`/workspace:ro`）+ 1 卷（`factor07-pg-vol-01`），启动前宿主机空闲内存 `12.179 GiB ≥ 11 GiB`。
- **数据与隔离**：100% 合成数据，Alembic 迁移至 `0058_data_publication`，未触碰任何生产库或历史容器/数据卷/FACTOR-06 证据；验证结束后两个容器均已安全停止（`RUNNING_CONTAINERS = 0`）。

## 4. PG17 实际执行计划与性能测试结果（`EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)`）

### 4.1 主矩阵结果（每批 500 键，A/B/C 输出 100% 一致）

| 场景 | OFF 耗时 / 索引 / 临时块 | V11 耗时 / 索引 / 缓冲命中 / Filter 移除 | RowCompareExpr 耗时 / 索引 / 缓冲命中 / Filter 移除 |
|---|---|---|---|
| `R1_never_analyzed_47k_0pct_monotonic` (`reltuples=-1`) | `26.63 ms` / `idx_date` (Hash) / `tw=624` | `2.96 ms` / `pk` / `1,500` / `0` | `2.67 ms` / `pk` / `1,500` / `0` |
| `R1_never_analyzed_47k_0pct_nonmonotonic` | `3.26 ms` / `pk` / `tw=0` (`1,500` hits) | **`6,175.09 ms`** / `pk` / `270,500` / `0` | **`6,241.59 ms`** / `pk` / **`270,500`** / `0` |
| `R1_never_analyzed_47k_100pct_hit` | `4.33 ms` / `pk` / `tw=0` | `9.55 ms` / `pk` / `2,000` / `0` | `9.81 ms` / `pk` / `2,000` / `0` |
| `R1_never_analyzed_47k_50pct_mixed` | `3.75 ms` / `pk` / `tw=0` | `2,929.08 ms` / `pk` / `136,250` / `0` | `3,093.53 ms` / `pk` / `136,250` / `0` |
| `R2_stale_mcv_47k_state_0pct_nonmonotonic` | `27.97 ms` / `idx_date` (Hash) / `tw=632` | **`6,213.36 ms`** / `pk` / `527,350` / `0` | **`6,397.50 ms`** / `pk` / **`527,350`** / `0` |
| `R2_stale_mcv_47k_state_100pct_hit` | `3.87 ms` / `pk` / `tw=0` | `6.66 ms` / `pk` / `2,000` / `0` | `6.69 ms` / `pk` / `2,000` / `0` |
| `R2_stale_mcv_47k_state_50pct_mixed` | `3.31 ms` / `pk` / `tw=0` | `3,101.68 ms` / `pk` / `~265k` / `0` | `3,417.30 ms` / `pk` / `~265k` / `0` |
| `R3_analyzed_multitable_factor_0pct_nonmonotonic` | `3.50 ms` / `pk` / `tw=0` | `6,115.72 ms` / `pk` / `483,650` / `0` | **`6,278.35 ms`** / `pk` / **`483,650`** / `0` |
| `R3_analyzed_multitable_factor_100pct_hit` | `4.30 ms` / `pk` / `tw=0` | `7.71 ms` / `pk` / `2,000` / `0` | `7.55 ms` / `pk` / `2,000` / `0` |
| `R3_analyzed_multitable_opportunity_0pct_nonmonotonic` | `3.16 ms` / `pk` / `tw=0` | `1,346.36 ms` / `pk` / `100,750` / `0` | **`1,246.20 ms`** / `pk` / `100,750` / `0` |
| `R3_analyzed_multitable_opportunity_100pct_hit` | `3.85 ms` / `pk` / `tw=0` | `6.97 ms` / `pk` / `2,000` / `0` | `6.89 ms` / `pk` / `2,000` / `0` |
| `UNCOMMITTED_9K_0pct_nonmonotonic` | `5.51 ms` / `idx_entity` / `tw=0` (`9,124` hits) | `3,682.22 ms` / `idx_entity` / `4,562,000` / `frem=9,000` | **`1,135.75 ms`** / `pk` / `49,000` / `0` |
| `UNCOMMITTED_9K_100pct_hit` | `6.74 ms` / `idx_entity` / `tw=0` | `3,192.38 ms` / `idx_entity` / `frem=8,999` | `10.35 ms` / `pk` / `2,000` / `0` |

### 4.2 非单调 `(ts_code, trade_date)` 分块锯齿复现（Chunk 2，每批 500 键）

| 批次 | 已写入本块行数 | OFF (`idx_date`) | V11 (`idx_date`, `frem` 递增) | RowCompareExpr (`pk`, `frem=0`, 但叶页扫描递增) |
|---|---:|---|---|---|
| `SAWTOOTH_chunk2_batch1` | `0` | `2.92 ms` | `762.50 ms` (`frem=3,150`) | `2.96 ms` (`1,500` hits) |
| `SAWTOOTH_chunk2_batch2` | `500` | `3.02 ms` | `916.31 ms` (`frem=3,650`) | **`37.82 ms`** |
| `SAWTOOTH_chunk2_batch3` | `1,000` | `3.16 ms` | `1,088.29 ms` (`frem=4,150`) | **`70.98 ms`** |
| `SAWTOOTH_chunk2_batch4` | `1,500` | `3.66 ms` | `1,244.17 ms` (`frem=4,650`) | **`104.19 ms`** |
| `SAWTOOTH_chunk2_batch5` | `2,000` | `3.63 ms` | `1,412.51 ms` (`frem=5,150`) | **`139.01 ms`** (`8,414` hits) |
| `SAWTOOTH_chunk2_batch6` | `2,500` | `3.90 ms` | `1,588.02 ms` (`frem=5,650`, `2.13M` hits) | **`183.57 ms`** (`11,604` hits) |

### 4.3 索引上下界验证与精确根因

在 `R1_never_analyzed_47k_0pct_nonmonotonic` 与 `SAWTOOTH_chunk2_batch6` 上，PG17 为 `RowCompareExpr` 生成的精确 `Index Cond` 为：
```text
Index Scan using pk_data_publication_row on data_publication_row c
  Index Cond: ((publication_id = ...)
               AND (ROW((table_name)::text, row_key) >= ROW('stock_factor_daily'::text, jsonb_build_array(...)))
               AND (ROW((table_name)::text, row_key) <= ROW('stock_factor_daily'::text, jsonb_build_array(...))))
  Filter: None   Rows Removed by Filter: 0   Temp Written Blocks: 0
```
**关键机理证实**：尽管 `EXPLAIN` 显示 `Index Name = pk_data_publication_row` 且 `Filter = None`、`Rows Removed by Filter = 0`，实际 `Shared Hit Blocks` 却高达 **`270,500`（`541` 叶页/循环）至 `527,350`（`1,055` 叶页/循环）**，证明 PostgreSQL 17 B-tree 索引访问方法对同一前缀上的双侧 `RowCompareExpr`（`>=` 与 `<=`）**仅将下界 `>=` 用作起始定位键，未将上界 `<=` 设为 `continuescan = false` 终止条件**。凡是非单调 miss 键落在该 `table_name` 已有行之前，均被迫在 B-tree 内部继续向后扫描至该表全部剩余叶页。

*(注：补充只读诊断探测 `P1–P6` 同时证实，在 `UNCOMMITTED_9K` `reltuples=0` 场景下，即使改用纯等值 `c.publication_id = :pub AND c.table_name = :t AND c.row_key = K` 搭配 `LATERAL OFFSET 0` 或 `ORDER BY c.row_key LIMIT 1`，PG17 仍因三索引共享前缀 `(publication_id, table_name)` 且 `idx_publication_row_entity` 物理更窄而误选 `idx_publication_row_entity`，扫描 `4,562,000` 块耗时 `2.29–3.64s`。)*

## 5. 输出等价性与测试结果

- **输出等价性（PASS）**：全部 22 组场景（含 `stock_factor_daily` 覆写/Tombstone/新增/miss、`data_quality_daily` `entity_key=NULL` + Tombstone、`strategy_signal` 4 列自然键、`stock_state_daily`/`stock_opportunity_daily` 3 列自然键）下，OFF == V11 == RowCompareExpr 返回行 **100% 完全一致**。
- **第一阶段 8 项门禁逐条判定**：
  1. 使用现有 `pk_data_publication_row`：PASS
  2. `publication_id` 等值有效：PASS
  3. `(table_name, row_key)` 组合上下界有效用于索引访问：**FAIL**（上界 `<=` 未能终止 B-tree 扫描）
  4. 不再出现随候选数据增长的无效扫描：**FAIL**（`SAWTOOTH` `2.96→183.57 ms`、`9K` `1,135.75 ms`、`47K` `6,241–6,397 ms`）
  5. 不产生新的 Hash Join 溢写：PASS（`Temp Written Blocks = 0`）
  6. 0% 及 100% 命中场景正确：PASS
  7. 不同自然键顺序正确：PASS
  8. 输出与 OFF/V11 完全一致：PASS
- **总判定**：**`STAGE1_SQL_VERIFICATION_FAILED_STOP`**。严格执行停止门禁：**未修改任何生产业务代码，未执行第二/第三阶段，无数据库迁移，无 12 轮性能实验**。

## 6. 遗留问题与下一阶段建议

1. **当前遗留问题**：
   - `publication_candidate_lookup_optimization_enabled` 生产默认保持 `False`（`V11` 在非单调写入表上存在块内锯齿，不建议开启）；
   - `RowCompareExpr` 虽解决了 `V11` 在 `UNCOMMITTED_9K` 与 `SAWTOOTH` 中误选 `idx_publication_row_entity`/`idx_publication_row_date` 的问题，但受限于 PG17 B-tree 双侧 `RowCompareExpr` 上界扫描行为，仍无法消除非单调 miss 场景的 O(N) 叶页扫描。
2. **下一阶段高把握候选方向（待独立审阅后立项验证）**：
   - **方向 1（零 Schema 改动、零规划器 Hack）**：在 `PublicationWorkspace.upsert()`（或 `factor.total` / `opportunity.total` 写入端）将每个批次/分块的 `payload` 按 `row_key` 升序排列后再分 500 行批次查询写入，使全链路写入天然满足单调 `row_key` 序——结合已验证的 `V11` 或 `RowCompareExpr`，预计可将 `factor.total`（`10.10s`）与 `opportunity.total`（`2.25s`）同步压至与 `trade_status`/`trend` 同等的 `~6–7ms/批`（预计总 `candidate.lookup` `13.75s → ~1.8s`、临时溢写 `-99.64%`、Medium E2E `-11%`–`-12%`）。
   - **方向 2（事务级执行计划约束验证）**：在隔离 PG17 中验证保留 OFF 原始三列等值 SQL（实测 `3.26–3.90ms`、`1,500` hits）并仅在该单条查询作用域内施加 `SET LOCAL enable_hashjoin = off`（或结合一次轻量 `ANALYZE`），评估在 R1/R2/R3/9K 下是否全场景稳定选中 `pk_data_publication_row` Nested Loop 且零溢写。
   - **方向 3（未来 Schema/索引演进，仅在需要迁移时评估）**：消除 `(publication_id, table_name)` 三索引前缀打平竞争（如评估将 `pk_data_publication_row` 移至更高区分度前导列或按需调整辅助索引策略）。
