<a id="factor05-input-reuse-01-result"></a>

# FACTOR-05 因子输入复用优化正式单变量配对验收：LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET（Wave 1afa2889）

本验收记录对应任务 [BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01](../tasks/BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01.md)，承接 [FACTOR-04 验收记录](BIZ_PERF_FACTOR_04_CPU_OPTIMIZATION.md#factor04-cpu-optimization-01-result)、[FACTOR-03 验收记录](BIZ_PERF_FACTOR_03_SOURCE_VERIFY.md#factor03-source-verify-optimization-01-result) 与 [FACTOR-02 9/9 基线](BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-pass-9-of-9-result)。

- **候选代码执行 SHA**：`4fe2731a4be67ab80a9747faa31a9777c904f398`（`backend/`、`config/`、`migrations/` 较 FACTOR-04 `23dcf985` 零改动；仅最小适配 `factor05-compare` 模式与零侵入被动观测）
- **单变量实验配置**：唯一自变量为 `factor_input_reuse_enabled`（`OFF=false` vs `ON=true`）；固定控制变量 `source_verify_optimization_enabled = true`、`factor_cpu_optimization_enabled = true`，其余 4 项开关全部固定 `false`
- **生产默认开关状态**：全部优化开关（含 `factor_input_reuse_enabled`、`factor_cpu_optimization_enabled`、`source_verify_optimization_enabled`）继续保持 `False` 未改
- **合同版本**：[factor02.measurement-sources.v22](factor02_measurement_sources_v22.json)、[factor02.safety-ast.v12](factor02_safety_ast_contract_v12.json)（9 模块 209 函数，0 删除）、[r1.current-business-sources.v6](r1_current_business_sources_v6.json)（未改）；全部历史合同（`v1`–`v21`、`AST v1`–`v11`、`r1 v2`–`v6`）原字节不变
- **候选代码 4/4 GitHub Actions CI（全部 `attempt 1 SUCCESS`）**：Main [48497405424](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405424)（直接核验 **`9222 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**，Ruff 全绿）、A4-1 [48497405606](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405606)、A4-2 [48497405617](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405617)、Publication V1.3 [48497405465](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405465)
- **正式配对实验 Wave**：`1afa2889-7c15-475c-9334-6121df5268e1`（`factor05-compare`，1 PG17 + 1 独占卷 + 12 串行 App，固定策略 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`，总耗时 `1786.734s / 28800s`，VHDX 增长 `+0.469 GiB / 8 GiB`，证据 `7.16 MiB / 256 MiB`，宿主机可用内存 `11.74–12.90 GiB`）

## 1. 单变量 OFF vs ON 12 轮完整性能对比（每规模 3 OFF + 3 ON，中位数口径）

| 指标（3 轮中位数） | Small OFF | Small ON | Small 变化率 | Medium OFF | Medium ON | Medium 变化率 |
|---|---:|---:|---:|---:|---:|---:|
| **业务端到端耗时 (`wall_seconds`)** | **32.592s** | **33.405s** | **+2.49%（未达 -5%）** | **109.513s** | **108.491s** | **-0.93%（未达 -5%）** |
| **因子输入读取总计 (`read.factors.*`)** | **4.033s** | **0.901s** | **-77.67%（PASS）** | **14.218s** | **2.384s** | **-83.23%（PASS）** |
| ↳ 5 表 SQL 读取 (`read.factors.<5 tables>`) | 4.033s | 0.620s | -84.64% | 14.218s | 1.720s | -87.91% |
| ↳ 块重建 DataFrame (`read.factors.input_frame`) | 0.000s | 0.279s | +0.279s | 0.000s | 0.658s | +0.658s |
| **输入锁验 (`validate.factors.input_verify`)** | **0.000s (0次)** | **3.319s (14次)** | **+3.319s（抵消 106%）** | **0.000s (0次)** | **11.854s (16次)** | **+11.854s（抵消 100.2%）** |
| 因子总阶段 (`factor.total`) | 14.935s | 14.863s | -0.48% | 48.482s | 47.086s | -2.88% |
| 因子引擎 (`engine.factors.compute`) | 4.653s | 4.483s | -3.66% | 15.232s | 15.144s | -0.57% |
| 趋势总阶段 (`trend.total`) | 5.079s | 5.178s | +1.96% | 20.798s | 20.684s | -0.55% |
| 机会总阶段 (`opportunity.total`) | 2.205s | 2.390s | +8.42% | 18.440s | 18.230s | -1.14% |
| **候选查询 (`candidate.lookup`，236 / 696 次)** | 1.368s (5.80ms) | 1.356s (5.75ms) | -0.87% | **16.860s (24.22ms)** | **17.045s (24.49ms)** | **+1.10%** |
| 候选写入 (`candidate.store`) | 1.999s | 2.018s | +0.95% | 7.284s | 7.340s | +0.77% |
| Publication 总阶段 (`publication.total`) | 2.834s | 3.142s | +10.88% | 4.239s | 4.913s | +15.91% |
| **因子块 SQL 读取次数 / 行数** | 65 / 531,698 | 53 / 73,440 | **-18.5% / -86.19%** | 75 / 1,859,919 | 61 / 235,413 | **-18.7% / -87.34%** |
| **因子块复用行数 / 缓存块峰值 / 缓存峰值** | 0 / 0 / 0 MiB | **458,258 / 57 / 1.49 MiB** | 有效复用 | 0 / 0 / 0 MiB | **1,624,506 / 71 / 4.52 MiB** | 有效复用 |
| **SQL 总次数 / 业务 SQL / `LOCK TABLE`** | 6,770 / 5,998 / 0 | 6,931 / 6,091 / 14 | +2.4% / +1.6% / +14 | 10,609 / 8,900 / 0 | 10,571 / 9,005 / 16 | -0.4% / +1.2% / +16 |
| **SQL 执行总耗时 (`sql_execute_wall_seconds`)** | **4.114s** | **7.523s** | **+82.86% (+3.41s)** | **25.067s** | **36.549s** | **+45.81% (+11.48s)** |
| **SQL 读取总行数 / 写入总行数** | 636,232 / 4,784 | 177,974 / 4,784 | **-72.03%** / 0% | 2,299,707 / 38,912 | 675,201 / 38,912 | **-70.64%** / 0% |
| **App 进程 CPU / 容器 CPU** | 22.045s / 38.038s | 19.693s / 35.408s | **-10.67% / -6.92%** | 75.034s / 96.630s | 64.528s / 85.945s | **-14.00% / -11.06%** |
| **App 内存峰值 / RSS 峰值** | 229.97 / 266.66 MiB | 229.81 / 266.75 MiB | -0.07% / +0.04% | 371.36 / 408.40 MiB | 381.69 / 417.79 MiB | +2.78% / +2.30% |
| **PG CPU 增量 / 内存峰值** | **7.932s** / 475.91 MiB | **10.423s** / 475.09 MiB | **+31.40%** / -0.17% | **36.417s** / 1209.79 MiB | **45.901s** / 1225.13 MiB | **+26.04%** / +1.27% |
| **PG 临时溢写 (`temp_files` / `temp_GiB`)** | 90 / 0.250 GiB | 110 / 0.398 GiB | +22% / +59% | **1,849 / 6.300 GiB** | **1,867 / 6.798 GiB** | +1% / +8% |

## 2. 全部 6 组交替配对明细

| 规模 | Pair | 顺序 | OFF Wall | ON Wall | E2E 变化 | OFF `read.factors.*` | ON `read.factors.*` | 读取降低 | ON `input_verify` | OFF/ON `candidate.lookup` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Small | 1 | Arm 1 (OFF)→Arm 2 (ON) | 32.592s | 33.405s | +2.49% | 4.000s | 0.842s | **-78.96%** | 3.291s | 1.377s / 1.356s |
| Small | 2 | Arm 3 (ON)→Arm 4 (OFF) | 33.103s | 33.437s | +1.01% | 4.515s | 0.928s | **-79.44%** | 3.319s | 1.368s / 1.344s |
| Small | 3 | Arm 5 (OFF)→Arm 6 (ON) | 32.078s | 33.189s | +3.46% | 4.033s | 0.901s | **-77.67%** | 3.361s | 0.937s / 1.376s |
| Medium | 1 | Arm 7 (ON)→Arm 8 (OFF) | 109.610s | 110.027s | +0.38% | 14.218s | 2.377s | **-83.28%** | 11.854s | 17.347s / 17.290s |
| Medium | 2 | Arm 9 (OFF)→Arm 10 (ON) | 105.148s | 108.491s | +3.18% | 14.443s | 2.384s | **-83.49%** | 11.558s | 13.488s / 17.045s |
| Medium | 3 | Arm 11 (ON)→Arm 12 (OFF) | 109.513s | 107.187s | -2.12% | 14.087s | 2.395s | **-83.00%** | 11.968s | 16.860s / 16.450s |

## 3. 金融正确性、安全退出与两项核心技术发现

- **金融输出 100% 等价（PASS）**：12/12 `dataset_sha256`、`raw_snapshot`、`raw_daily_rows`、`windows`、全部 10 张业务表摘要、`root_row_counts`、`financial_identity` 在 Wave 内部 OFF vs ON 及跨 Wave 对比 FACTOR-04 `099b90ad`、FACTOR-03 `e07b67ff` 与 FACTOR-02 `181fb70d` **100% 字节一致**；12/12 `candidate_source_mismatches == 0`、`independent_rr_readers_no_candidate_leak == True`。
- **12/12 安全退出与资源合规（PASS）**：12/12 `JOB=SUCCESS`、`PUBLICATION=PUBLISHED`、`COMMIT=CONFIRMED`、`LEASE_REVOCATION=CONFIRMED`、`DATABASE_CLEANUP=CONFIRMED_OWNED_DATABASE_ABSENT`、`session_drain=CONFIRMED`（全部 2 次轮询）、`ExitCode=0`、0 `.pending`、0 OOM；退出后运行中容器 0、总保留 109 容器 / 27 卷（历史资源零删除）、`factor02-active.lock` 已释放。
- **核心发现 1（`_verify()` 100% 抵消读取收益）**：`FactorInputWindow._verify()` 在每块开始（13/15 次）及发布前（1 次）均对扩张窗口 `[self.start, self.end]` 执行 `LOCK TABLE ... IN SHARE MODE` + 6 条 `to_jsonb(a)::text` SHA256 聚合查询，Medium 单次从 `0.561s` 增长至 `0.967s`，16 次总耗 **`11.854s`**，恰好 100.2% 抵消 `read.factors.*` 节省的 `-11.834s`（Small 14 次 `3.319s` 抵消 106%），并推高 PG CPU `+26%`–`+31%`。
- **核心发现 2（PG17 大规模临时文件溢写与 `candidate.lookup` 强相关）**：全部 12 轮 `deadlocks = 0`、`conflicts = 0`、共享缓冲命中 `>99.998%`，但 Medium 单轮在 `work_mem=4MB` 下产生 **`1,849` 个临时文件 / `6.30 GiB` 临时磁盘溢写**（ON `1,867` 个 / `6.80 GiB`），且样本间溢写量与 `candidate.lookup` 耗时高度正相关（Medium Arm 9 溢写 `4.65 GiB` → `lookup 13.49s` vs Arm 8/12 溢写 `6.30 GiB` → `lookup 17.35s / 16.86s`）。

## 4. 验收分级、不可获取指标与 FACTOR-06 建议

- **官方验收分级**：**`LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`**（第一层输入读取 `-77.67% / -83.23%` 远超 `-20%` 目标；第二层端到端 `+2.49% / -0.93%` 未达 `-5%` 目标；第三层 PG SQL/CPU 负载显著上升）。**不建议当前在生产开启 `factor_input_reuse_enabled`**。
- **未获取指标如实标注**：未开启 `pg_stat_statements` 或后台锁等待轮询（避免修改 PG 配置或引入额外负载），故细粒度 `wait_event` 等待时长标为 `NOT_MEASURED`（已证实 `deadlocks=0`、`conflicts=0`、`LOCK TABLE` 总耗 `<0.01s`）。
- **FACTOR-06 建议（当前 `FACTOR-06=NOT_STARTED`）**：优先开展数据库查询与临时溢写专项诊断（对 `candidate.lookup` / `candidate.store` 在隔离 PG17 中采集只读 `EXPLAIN (ANALYZE, BUFFERS)` 查明 `6.30 GiB` 溢写算子），并同步评估更轻量的 `FactorInputWindow._verify()` 替代校验及 `trend.total`（`20.8s`）CPU 剖析。长期百万行目标仍为 **`PERFORMANCE_OPEN`**；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false`。
