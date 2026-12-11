<a id="factor06-pg-query-optimization-01-result"></a>

# BIZ-PERF-FACTOR-06：PostgreSQL 查询归因、临时溢写治理与候选查询优化验收记录

## 1. 基线与执行身份

| 项目 | 实测事实 |
|---|---|
| 任务编号 | `BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01` |
| 业务代码提交 SHA | `7c91221680f50ba153c8c80235b934bc5041facd`（仅改 `backend/app/core/config.py`、`calculation_policy.py`、`data_publication.py`；`config/`、`migrations/` 零改动） |
| 正式执行代码 SHA | `afcc2fcfc3ac3bdbc545c0d3744f7f4c1f478129`（仅新增 `checkout_snapshot` 9p 父目录 `lstat()` 去重与 8 线程只读哈希，业务代码零改动） |
| 合同版本 | [v24 来源合同](factor02_measurement_sources_v24.json)、[AST v14](factor02_safety_ast_contract_v14.json)（9 模块 210 函数，0 删除）、[R1 业务来源 v7](r1_current_business_sources_v7.json)；全部历史合同（`v1`–`v23`、`AST v1`–`v13`、`r1 v2`–`v6`）原字节不变 |
| 生产默认优化开关 | 全部保持 `False`（含新增 `publication_candidate_lookup_optimization_enabled=False`） |
| 业务提交 4/4 CI (`7c912216`) | Main [48578093257](https://github.com/sssssssssh/ssh_stock/actions/runs/48578093257)（`9296 passed, 1 skipped, 0 failed`，覆盖率 **`90.03%`**）、A4-1 [48578093355](https://github.com/sssssssssh/ssh_stock/actions/runs/48578093355)、A4-2 [48578093311](https://github.com/sssssssssh/ssh_stock/actions/runs/48578093311)、Publication [48578093186](https://github.com/sssssssssh/ssh_stock/actions/runs/48578093186) — 全部 `attempt 1 SUCCESS` |
| 执行提交 4/4 CI (`afcc2fcf`) | Main [48599422471](https://github.com/sssssssssh/ssh_stock/actions/runs/48599422471)（**`9300 passed, 1 skipped, 0 failed`**，覆盖率 **`90.03%`**，Ruff / Docker build / 前端测试与构建全绿）、A4-1 [48599422465](https://github.com/sssssssssh/ssh_stock/actions/runs/48599422465)、A4-2 [48599423285](https://github.com/sssssssssh/ssh_stock/actions/runs/48599423285)、Publication [48599423869](https://github.com/sssssssssh/ssh_stock/actions/runs/48599423869) — 全部 `attempt 1 SUCCESS` |
| 正式 12-Arm Wave | **`540fecc3-cc8d-4f96-a65a-6f7d9c383820`**（`factor06-compare`，`12/12 COMPLETE`，总耗时 `1698.797s / 28800s`，VHDX `+0.2188 GiB`，证据 `7.11 MiB`，宿主机空闲内存 `10.71–12.21 GiB`） |
| 前置未完成 Wave（已封闭保留，不混入统计） | `2644352e-9099-46b4-9c65-f17502eeb7a9`（`FIRST_ARM_PREFLIGHT` `F02_RESOURCE_DEFERRED`，0 App）；`7c357aba-6afe-4d0b-9017-8b7389408502`（Arm 1 `CHECKOUT` `F02_CHECKOUT_TIMEOUT` 30.5s，促使修复 `checkout_snapshot` 并经负责人明确确认后执行 `540fecc3`） |

## 2. P0 隔离 PG17 归因与 `work_mem` 矩阵结论

1. **临时文件溢写真实来源（100% 证实）**：在独立合成 PG17 阶段采样与实时 `EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)` 中，约 **98%–99.6%** 的全库临时文件溢写来自 `PublicationWorkspace._lookup_batch()`（`candidate.lookup`）；后置 `output_digest` 仅占 `45.24 MiB`（`<1%`），`read.factors` 仅占 `~52 MiB`（`~1%`）。
2. **执行计划退化根因（100% 证实）**：`data_publication_row` 建库初期为空（`reltuples = -1`），单表 47,100 行在 `autovacuum_naptime=60s` 触发前写入，PG17 估算 `data_publication_row` 仅 1–4 行而 `jsonb_populate_recordset` 为 100 行，选择将 `data_publication_row` 置于 **`Hash Left Join` 内表**，每批 500 行全表扫描 `23k–47k` 行并在 `work_mem=4MB` 下溢写 `4–8` 个 Hash Batches（单批 `23.9–57.4 MiB`）。这也完整解释了 FACTOR-04 ON 提速后 `candidate.lookup` 反弹（`9.40s -> 16.68s`）的悖论：因子 CPU 加速使 100 批 `stock_factor_daily` 在 60s `autoanalyze` 触发前即跑完，持续滞留于 Hash Join。
3. **`work_mem` 矩阵验证**：在 `stock_state_daily b95`（47k 行、陈旧 MCV）仅会话级 `SET LOCAL work_mem` 测得：`4MB` `114.39ms`（5,512 临时块 / 8 Hash Batches）→ `8MB` `93.69ms` → `16MB` `89.52ms` → `32MB` `54.18ms`（0 临时块，峰值 35.6MB），但仍全扫 47k 行，证明 `work_mem=4MB` 是放大器而非根因。
4. **`candidate.store` 非 `ANALYZE` 计划**：确认 `INSERT ... ON CONFLICT (publication_id, table_name, row_key) DO UPDATE` 直接命中主键唯一索引，无排序/Hash 临时溢写风险。

### 2.1 临时文件统计口径核对（诊断样本 vs 正式 12 轮实验，严禁混用）

| 数据来源与样本性质 | 规模 / 开关 | `pg_stat_database.temp_files` | `pg_stat_database.temp_bytes` | 说明与差异原因 |
|---|---|---:|---:|---|
| P0 单次隔离诊断样本（`TEMP_SPILL_ATTRIBUTION.json`） | Medium OFF（含阶段内实时 `EXPLAIN` 探针，总耗时 `188.1s`） | `1,042`（根任务内 `1,037` + 后置 `output_digest` `5`） | `3,470.69 MiB`（根任务内 `3,425.45 MiB` + `output_digest` `45.24 MiB` 占 `1.30%`） | **仅用于归因诊断，不计入正式基线**；因插入实时 `EXPLAIN` 探针拉长耗时至 `188.1s`，PG17 `autovacuum_naptime=60s` 更早触发 `autoanalyze`，故 Hash Join 提前结束、总量低于无探针正式轮次（注：原始汇总备注曾将 `45.24 MiB` 近似写为 `~0.9%`，按该诊断总计 `3,470.69 MiB` 精确占比应为 `1.30%`） |
| FACTOR-05 正式 Wave `1afa2889`（中位数） | Medium OFF（`109.513s`，无探针） | `1,849` | `6,451.2 MiB`（`6.300 GiB`） | FACTOR-05 历史正式基线参考（不与 FACTOR-06 Wave 混算） |
| FACTOR-06 正式 12-Arm Wave `540fecc3`（中位数） | Medium OFF（`107.772s`，3 轮无探针） | **`1,377`**（Arm 8/9/12：`1,475 / 1,377 / 1,377`） | **`4,761.18 MiB`**（`4.650 GiB`；Arm 8/9/12：`5,218.7 / 4,761.2 / 4,761.2 MiB`） | **FACTOR-06 正式配对对照基准**；与 FACTOR-05 波动差异同样源自 60s `autoanalyze` 触发时刻在 `factor.total`/`trend.total` 批次间的微小偏移 |
| FACTOR-06 正式 12-Arm Wave `540fecc3`（中位数） | Medium ON（`107.677s`，3 轮无探针） | **`3`**（3/3 轮均为 `3`） | **`17.25 MiB`**（3/3 轮均为 `17.25 MiB`） | 较同 Wave OFF 中位数降 **`-99.78%`（文件数）/ `-99.64%`（字节量）** |
| FACTOR-06 正式 12-Arm Wave `540fecc3`（中位数） | Small OFF → ON（3 OFF vs 3 ON） | `90 → 2` | `255.80 → 6.43 MiB` | 较同 Wave OFF 中位数降 **`-97.78%` / `-97.49%`** |

## 3. 本轮最小化 SQL 方案与持久化

- **开关与持久化**：新增默认 `False` 配置 `publication_candidate_lookup_optimization_enabled`，`ExecutionPolicy` 升级至向后兼容的 `biz-perf-01.execution.v3`（无数据库迁移）：新任务显式持久化该开关，运行中修改触发 `guard()` 失败，恢复时严禁 OFF↔ON 互串，历史 `v1`/`v2` 元数据遇 OFF 原样保留、遇 ON 拒绝。
- **Gated SQL（`V11`）**：OFF 路径原字节保留 R5 `LEFT JOIN`；ON 路径在 `PublicationWorkspace._lookup_batch()` 中对 `data_publication_row` 改为：
  `LEFT JOIN LATERAL (... WHERE c.publication_id = :publication AND c.table_name >= :table_name AND c.table_name <= :table_name AND c.row_key >= jsonb_build_array({key_sql}) AND c.row_key <= jsonb_build_array({key_sql}) ORDER BY c.table_name, c.row_key LIMIT 1) c ON true`。
- **测试覆盖**：新增 41 项单元测试（`tests/unit/test_factor06_candidate_lookup_optimization.py`）、3 项真实 PG17 集成测试（`tests/integration/test_factor06_candidate_lookup_pg17.py`）及 4 项 `checkout_snapshot` 回归测试，覆盖率由 `90.01%` 恢复并提升至 **`90.03%`**。

## 4. 正式 12-Arm 单变量配对实测结果（Wave `540fecc3`）

固定控制变量：`source_verify_optimization_enabled=true`、`factor_cpu_optimization_enabled=true`、`factor_input_reuse_enabled=false`、`raw_preflight_batch_enabled=false`、`ab_merge_read_enabled=false`、`perf_diagnostics_enabled=false`、`worker_diagnostics_enabled=false`，固定 PG17 `work_mem=4MB` / `shared_buffers=512MB` / `autovacuum=on`。

### 4.1 规模中位数对照（3 OFF vs 3 ON）

| 规模 | 指标 | OFF 中位 | ON 中位 | 差值 (ON-OFF) | 变化幅度 |
|---|---|---:|---:|---:|---:|
| Small | `wall_seconds` | `34.223s` | `34.172s` | `-0.051s` | `-0.15%` |
| Small | `candidate.lookup` | `1.405s` | `1.405s` | `-0.000s` | `-0.00%` |
| Small | `pg_stat_database.temp_files` | `90` | `2` | `-88` | **`-97.78%`** |
| Small | `pg_stat_database.temp_bytes` | `255.80 MiB` | `6.43 MiB` | `-249.37 MiB` | **`-97.49%`** |
| Small | `sql_execute_wall_seconds` | `4.402s` | `4.424s` | `+0.022s` | `+0.49%` |
| Small | `pg_cpu_delta_seconds` | `9.026s` | `9.303s` | `+0.276s` | `+3.06%` |
| Small | `app_rss_peak_mib` / `pg_memory_peak_mib` | `267.42 / 424.02` | `267.26 / 422.74` | `-0.16 / -1.28` | `-0.06% / -0.30%` |
| Medium | `wall_seconds` | `107.772s` | `107.677s` | `-0.095s` | `-0.09%` |
| Medium | `candidate.lookup` | `13.750s` | `13.920s` | `+0.169s` | `+1.23%` |
| Medium | `candidate.store` | `7.521s` | `7.672s` | `+0.151s` | `+2.01%` |
| Medium | `pg_stat_database.temp_files` | `1,377` | `3` | `-1,374` | **`-99.78%`** |
| Medium | `pg_stat_database.temp_bytes` | `4,761.18 MiB` | `17.25 MiB` | `-4,743.93 MiB` | **`-99.64%`** |
| Medium | `pg_stat_database.tup_fetched` | `10,115,770` | `3,915,880` | `-6,199,890` | **`-61.29%`** |
| Medium | `pg_stat_database.tup_returned` | `12,482,601` | `6,472,053` | `-6,010,548` | **`-48.15%`** |
| Medium | `pg_stat_database.blks_hit` | `11,393,129` | `9,498,350` | `-1,894,779` | **`-16.63%`** |
| Medium | `sql_execute_wall_seconds` | `21.950s` | `22.508s` | `+0.557s` | `+2.54%` |
| Medium | `pg_cpu_delta_seconds` | `37.100s` | `37.566s` | `+0.466s` | `+1.26%` |
| Medium | `trend.total` | `21.222s` | `17.661s` | `-3.561s` | **`-16.78%`** |
| Medium | `opportunity.total` | `18.817s` | `20.941s` | `+2.124s` | `+11.29%` |
| Medium | `app_rss_peak_mib` / `pg_memory_peak_mib` | `411.66 / 1170.61` | `408.20 / 1170.61` | `-3.46 / 0.00` | `-0.84% / 0.00%` |

### 4.2 六组配对明细

| Scale | Pair | OFF Arm / 耗时 | ON Arm / 耗时 | E2E 变化 | Lookup OFF → ON | Temp Spill OFF → ON |
|---|---:|---|---|---:|---|---|
| Small | P1 | A1 `34.337s` | A2 `34.172s` | `-0.48%` | `1.532s → 1.405s` (`-8.28%`) | `255.8 → 6.4 MiB` (`-97.49%`) |
| Small | P2 | A4 `34.223s` | A3 `34.219s` | `-0.01%` | `1.398s → 1.426s` (`+2.00%`) | `255.8 → 6.4 MiB` (`-97.49%`) |
| Small | P3 | A5 `34.054s` | A6 `32.836s` | `-3.58%` | `1.405s → 1.362s` (`-3.05%`) | `255.8 → 6.4 MiB` (`-97.49%`) |
| Medium | P1 | A8 `109.687s` | A7 `109.987s` | `+0.27%` | `14.570s → 14.240s` (`-2.27%`) | `5218.7 → 17.2 MiB` (`-99.67%`) |
| Medium | P2 | A9 `107.772s` | A10 `107.677s` | `-0.09%` | `13.421s → 13.920s` (`+3.71%`) | `4761.2 → 17.2 MiB` (`-99.64%`) |
| Medium | P3 | A12 `107.481s` | A11 `107.438s` | `-0.04%` | `13.750s → 13.765s` (`+0.11%`) | `4761.2 → 17.2 MiB` (`-99.64%`) |

### 4.3 关键深层发现：为什么临时溢写降 `-99.64%` 而总 `candidate.lookup` 持平

按父业务阶段拆解 Medium `candidate.lookup` 中位数，发现截然相反的两组行为：
- **`trade_status.total`（95 批）**：`2.970s → 0.650s`（**`-78.11%`**，平稳 `~6.4 ms/批`）；
- **`trend.total`（95 批）**：`4.128s → 0.714s`（**`-82.71%`**，平稳 `~7.2 ms/批`）；
- **`factor.total`（100 批，15 个日期分块）**：`6.006s → 10.099s`（**`+68.15%`**，每块内部呈 `7ms → 43ms → 78ms → 115ms → 154ms → 186ms → 215ms` 线性锯齿，切至下一块立即重置为 `7.4ms`）；
- **`opportunity.total`（20 批，3 个分块）**：`0.269s → 2.251s`（**`+737.74%`**，同样每块呈 `7ms → 242ms → 重置 7.5ms` 锯齿）。

**精确机理**：`V11` 在 `(publication_id, table_name, row_key)` B-tree 主键上使用独立的分列不等式（`c.table_name >= :t AND c.table_name <= :t AND c.row_key >= K AND c.row_key <= K`）。由于第 2 列 `table_name` 为范围不等式而非等值条件，PG17 B-tree 仅能将 `(pub, :t, K)` 用作**下界定位键**，而 `c.row_key <= K` 退化为 **Index Filter** 而非上界停止键。对于按 `(trade_date, ts_code)` 单调递增写入的 `trade_status`/`trend`，新键 miss 直接落在索引最右端（0 行扫描，恒定 `6–7ms`）；而对于块内按 `(ts_code, trade_date)` 顺序写入的 `factor.total`/`opportunity.total`，新键 miss 落在本块已写入的后续日期行之前，不得不前向扫描本块剩余 `500–3,000` 行直至块尾才结束，恰好抵消了 `trade_status`/`trend` 节省的 `-5.73s`。

## 5. 金融等价性、安全退出与冻结门禁判定

1. **100% 金融输出等价性（PASS）**：12/12 Arm 在 `dataset_sha256`、`raw_snapshot`、`raw_daily_rows`、`windows`、全部 10 张业务表摘要 `tables`、`root_row_counts`、`financial_identity` 组内 OFF==ON 100% 一致，且跨 Wave 与 `FACTOR-02`（`181fb70d`）、`FACTOR-03`（`e07b67ff`）、`FACTOR-04`（`099b90ad`）、`FACTOR-05`（`1afa2889`）全部 100% 字节一致；`candidate_source_mismatches = 0`、`independent_rr_readers_no_candidate_leak = true`、`deadlocks = 0`、`conflicts = 0`。
2. **12/12 安全退出与清理（PASS）**：12/12 `JOB=SUCCESS / PUBLICATION=PUBLISHED / COMMIT=CONFIRMED / SESSION_DRAIN=CONFIRMED / CONFIRMED_OWNED_DATABASE_ABSENT / LEASE_REVOKED / ExitCode=0 / OOM=false`，0 `.pending` 残留，`RUNNING_CONTAINERS=0`，`factor02-active.lock` 已释放；历史容器/卷零删除（当前总保留 `128` 容器 / `31` 卷 / `5` 原镜像）。
3. **冻结三层验收门禁如实判定**：
   - 临时文件溢写降低 ≥50%：**PASS**（Medium `-99.64%`、Small `-97.49%`）；
   - Medium `candidate.lookup` 降低 ≥30%（且 ≥2/3 配对改善）：**NOT MET**（`+1.23%`，仅 `1/3` 配对改善）；
   - Small E2E 降低 ≥5% / Medium E2E 降低 ≥10%：**NOT MET**（`-0.15%` / `-0.09%`）；
   - 无任一规模 E2E 回退 >3%：**PASS**（最大 `-0.09%`）。
4. **最终定级**：**`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`**；生产默认开关 **`publication_candidate_lookup_optimization_enabled` 维持 `False`**；停止交 ChatGPT 独立审阅，建议 **FACTOR-07** 以组合 `RowCompareExpr` `(c.table_name, c.row_key) >= ... AND <= ...` 补齐 B-tree 上界停止键，彻底解锁 `candidate.lookup` 与 Medium E2E 收益。`FACTOR-07=NOT_STARTED`。
