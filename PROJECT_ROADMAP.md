# 当前阶段：STORAGE-RETENTION-01 与 WARMUP-REUSE-01 双阶段收口（4/4 CI 全绿），回归核心投资研究主线

当前代码与 CI 验收基线 SHA `9a1a5fb450b8639e4baa0f6c30c19330f33716e8`（阶段 1 迁移 `0059_publication_row_retention` + 终态暂存分批清理 + 本地 PG17 调优 `92926e53`；阶段 2 fail-closed 预热复用 `f2adc9e4` / `9a1a5fb4`；4/4 GitHub Actions CI `attempt 1 SUCCESS`，Main `51802914493` `9,409 passed / 1 skipped / 90.21%`；全部 11 项生产默认开关保持 `False`），唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#storage-retention-warmup-reuse-01-current) 与 [STORAGE_RETENTION_AND_WARMUP_REUSE_01](docs/acceptance/STORAGE_RETENTION_AND_WARMUP_REUSE_01.md#storage-retention-warmup-reuse-01-result)。本地业务库已从 `90 GB` 瘦身至 `6.13 GB`（回收 `83.9 GB` / `55,690,189` 行废载荷），并从源头消除了增量补算 10× 预热暂存写放大（隔离 PG17 7 表零差异等价）。

后续路线（按业务价值排序）：
1. **本地日常增量补算实测**：在升级后的本地 Docker（`6.1 GB` 健康库 + `PG17 1GB` + `F03/F04/F08/F10` + `WARMUP-REUSE-01`）上验证日常单日/单月补算耗时与磁盘稳定性。
2. **回归核心产品目标（`PROJECT_CHARTER.md`）**：在底层算得快、存得稳、可随时取消后，将开发重心转回选股策略迭代、因子有效性分析、历史回测/样本外验证与前端研究体验。
3. **长期正式容量验收**：在合适窗口规划百万行 1/3/12 月 `-30%` 长期性能合同验收（当前仍 `PERFORMANCE_OPEN`）。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V11 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-10（Part 1 + Part 2）常规热点优化入库并通过 4/4 CI 全绿

当前代码与 CI 验收基线 SHA `03727fe8ccd694e167f30f6260e0e21d364e691a`（含 Part 1 `a31e905e` 因子引擎向量化 + Part 2 `2341b250` 计算帧元组直建 DataFrame + 治理锚点修复 `03727fe8`；4/4 GitHub Actions CI `attempt 1 SUCCESS`，Main `51631959050` `9,398 passed / 1 skipped / 90.21%`；全部 11 项生产默认开关保持 `False`），唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor10-part1-part2-current) 与 [BIZ_PERF_FACTOR_10_PART1_PART2](docs/acceptance/BIZ_PERF_FACTOR_10_PART1_PART2.md#factor10-part1-part2-result)。隔离 PG17 80 股常规对照中，端到端耗时由 `46.9361 s` 降至 **`29.6427 s`（`-36.84%`）**，`factors_compute` 降 **`-66.10%`**，`gc_gen2` 降 `-1.30 s`，10/10 表业务输出 100% 等价。

后续路线（按 ROI 排序）：
1. **高确定性收益落地评估**：在获准范围内只读核查本地业务环境配置与历史 4 次发布超时 / 1 次范围核对超时日志，评估分步验证已验收的 **F03 + F04 + F08（含 FACTOR-10 Part 1 + Part 2）** 的安全启用与回退方案。
2. **`FACTOR-10` Part 3（剩余常规热点深挖）**：针对 80 股剩余 `29.64 s` 中的 Python GC gen2（`2.98 s`）、`raw_prereq` 与 `stock_factor_daily.store` 写入链路继续剖析优化（不盲目启用无净端到端收益的 `raw_preflight_batch_enabled`）。
3. **长期正式容量验收**：在常规热点与现场核验完成后，规划百万行 1/3/12 月 `-30%` 长期性能合同验收（当前仍 `PERFORMANCE_OPEN`）。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V10 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-09 工程与可靠性收口完成（4/4 CI 全绿），转向高 ROI 双轨攻坚

当前收口基线 SHA `d163a78221c2fcb0b06f4e04b41deef1a01c34bc`（4/4 GitHub Actions CI `attempt 1 SUCCESS`，R1 `v10` 接续，生产默认开关全部保持 `False`），唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor09-closeout-01-current) 与 [BIZ_PERF_FACTOR_09_CLOSEOUT](docs/acceptance/BIZ_PERF_FACTOR_09_CLOSEOUT.md#factor09-closeout-01-result)。本阶段已将取消防阻塞（`CANCEL-LOCK-01`）、原子发布语句级归因、`data_publication` 强类型/`int4`/`int8` 范围/载荷/SQL `CASE` 短路键校验加固及默认关闭的实体查找护盾洁净入库，并通过 FETCH-01-R5 80 股双向配对证实实体查找在常规场景仅省 `-1.49%`（尖峰省 `-46.38%`），据此正式停止实体查找单分支继续投入。

后续路线（按 ROI 排序）：
1. **高确定性收益落地评估**：在获准范围内只读核查本地业务环境配置与历史 4 次发布超时 / 1 次范围核对超时日志，评估分步核验已 12/12 验收的 **F03 + F04 + F08**（Medium 累计 `-65.6%`）的安全启用与回退方案。
2. **新性能专项 `FACTOR-10`（攻克常规场景 TOP 瓶颈）**：按 R5 常规 32.9 s 归因，优先推进低风险高收益的 **`raw_prerequisites.query` 272 次 SQL 批量化**（`1.80 s`），随后开展 **全作业 Python GC gen2（`3.48 s`）与 `factors.compute.compute`（`4.81 s`）对象生命周期/计算热点专项优化**，以及 `stock_factor_daily.store` 写入优化。
3. **长期正式容量验收**：在常规热点优化落地后，规划百万行 1/3/12 月 `-30%` 长期性能合同验收（当前仍 `PERFORMANCE_OPEN`）。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V10 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-08-R1 独立审阅整改（P0-1/P0-2/P1）完成，待复审

当前子任务 [BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01](docs/tasks/BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01.md)，唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor08-r1-review-fix-01-current)。代码修复 SHA `f9c78234a29e2d64fd2b76d318ddcc521b46cc3f`（`v26`/`AST v16`，`R1 v9` 与全部历史合同原字节不变，生产默认开关全部保持 `False`）完成三项独立审阅整改：（1）P0-1 修复 `factor02_runner.py:build_plan()` 按模式分派 `factor08_business_sources_verified`（宿主机 `680 passed`）；（2）P0-2 修复 `factors/engine.py:_max_drawdown60_output_only()` 非有限值 `+inf`/`-inf`/`NaN` `np.isfinite(window).all()` 边界（锁定 App 容器 `pandas 3.0.5 / numpy 2.3.3` `42 passed`，`check_exact=True`）；（3）P1 只读复算 Wave `c4b47157` 撤回 PG CPU `+21.82%` 累计口径并明确共享 PG `memory.peak` 不可独立判定。本轮未启动新 12-Arm 正式实验，保留 FACTOR-08 既有 12/12 成果（Small `-17.70%` / Medium `-23.50%`）。

后续路线：（1）ChatGPT 独立复审 FACTOR-08-R1 代码/文档 4/4 CI 与三项整改；（2）按获准范围在非生产/现场核验 F03/F04/F08 开关（现场当前 `UNKNOWN`）；（3）规划正式百万行 1/3/12 月 `-30%` 长期合同验收（`PERFORMANCE_OPEN`）。当前 `S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-08 因子计算与完整补算提速 12/12 单变量实测五层全通过，待独立审阅

当前任务 [BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01](docs/tasks/BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01.md)，唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor08-recalculation-latency-01-current)。Wave 执行 SHA `e36880a` 与隔离修复 SHA `b69dbb0`（`backend/` 业务代码零字节差异，`v25`/`AST v15`/`r1 v9`，生产默认全 `False`）在单开关 `recalculation_latency_optimization_enabled`（`EXECUTION_SCHEMA_V4`）下交付 B1（仅输出行计算 `max_drawdown60` + `low20` 复用）、B2（pandas 原生 Cython `rolling.rank` + 向量化 + 提前裁剪）与 B3（向量化趋势打分 + 提前裁剪 + 排序字典状态推进）。

正式 12-Arm `factor08-compare` Wave **`c4b47157-a198-428b-b663-f77112af7db5`** 达成 **12/12 COMPLETE**，全部五层门禁 PASS：Small E2E **`32.065s → 26.390s`（-17.70%，3/3 改善）**，Medium E2E **`105.252s → 80.513s`（-23.50%，净省 24.739s，3/3 改善）**，Medium `engine.factors.compute` **`-23.33%`**、`factor.total` **`-7.82%`**、`trend.total` **`-53.53%`**、`opportunity.total` **`-57.75%`**，12/12 金融输出与 F06 100% 一致，业务 SQL 0 增加，12/12 安全退出全确认。已同步交付独立可采用的 F03/F04 启用核验卡（现场配置仍 `UNKNOWN`）。

后续路线：（1）ChatGPT 独立审阅 FACTOR-08 实测、`b69dbb0` 4/4 CI 及 F03/F04 核验卡；（2）按获准范围在非生产/现场核验 F03/F04/F08 开关；（3）继续规划正式百万行 1/3/12 月 `-30%` 长期合同验收（`PERFORMANCE_OPEN`）。当前 `S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-07-R2 候选等值查询 `B1` 实测回退停机（生产默认 `False`），待审定 FACTOR-08 转向计算热点

当前任务 [BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01](docs/tasks/BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01.md)，唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor07-r2-candidate-exact-lookup-01-current)。代码执行 SHA `6c73e6e`（4/4 CI `attempt 1 SUCCESS`，Main `49584023950` `9308 passed / 1 skipped / 90.04%`，`v24`/`AST v14`/`r1 v8`）完成全部 4 项 P0 遗留项（自动性能门禁、`R3` 勘误、`ExitCode=137` 根因、`PROJECT_STATUS.md` 归档至 `48.02 KiB`）并接入 `B1_BOUND_JSONB_ARRAY_SAOP`。

正式单变量 Wave **`9e4259d6-be6d-43c0-b917-af1aa7062254`** 完成 7/12 Arms 后于 Arm 8 前检触发 `F02_RESOURCE_DEFERRED` 安全关闭（0 替代 Wave，7/7 金融等价与安全退出全确认），实测证实无统计信息新表下 PG17 误选 `idx_publication_row_entity` 执行 `O(N × 500)` CPU 过滤导致 Small `+78.53%`（`33.929s → 60.571s`）、Medium Arm 7 ON `250.256s`（`trade_status 122.37s`）。定级 **`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`**，生产默认保持 `False`。

后续路线：（1）ChatGPT 独立审阅 FACTOR-07-R2 全量证据；（2）建议停止在现有索引结构上的纯 SQL 候选查询方案，**FACTOR-08** 优先转向 Python 计算热点（`trend.total 20.4s` + `opportunity.total 18.1s` = `38.5s`，约占 Medium `107.8s` 的 36%）；如未来需重访 `candidate.lookup`，另行通过 Schema/索引 ADR 评估。当前 `FACTOR-08=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7/V8 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-07 第一阶段 PG17 `RowCompareExpr` 实测证伪并安全停机（零代码修改），待审定下一步方案

当前任务 [BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01](docs/tasks/BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01.md)，唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor07-candidate-lookup-index-bound-fix-01-current)。起点基线 `095a30ad`（工作区 `CLEAN`）。在隔离 PG17.12 上对 OFF、V11、`RowCompareExpr` 完成 22 组场景（R1/R2/R3 47K、9K 未提交、非单调 `(ts_code, trade_date)` 分块锯齿 Batch 1–6、多自然键/Tombstone）的 `EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)` 验证：虽然 `RowCompareExpr` 达成 22/22 输出等价、全场景选用 `pk_data_publication_row` 且零临时溢写，但实测证实 **PG17 B-tree 并未将双侧 `RowCompareExpr` 上界 `<=` 用作扫描终止条件**，非单调 miss 仍扫描至该表索引末端（R1/R2/R3 47K 耗时 `6,241–6,397 ms`、`270k–527k` 缓冲命中，9K 未提交 `1,135.75 ms`，分块锯齿 `2.96→183.57 ms`），未通过第一阶段门禁 #3/#4。

严格遵守“先证明执行计划改善、再改正式代码”原则，本轮定级 **`STAGE1_SQL_VERIFICATION_FAILED_STOP`**，**0 行业务代码修改**，无数据库迁移、无 12 轮实验、生产默认优化开关全部保持 `False`，并同步修正 FACTOR-06 文档中诊断样本与正式 12 轮实验的临时文件统计口径区分。

后续路线：（1）ChatGPT 独立审阅 FACTOR-07 第一阶段原始执行计划证据；（2）获准后评估并验证真正可行的零溢写 + O(log N) 方案——优先候选包括 **方向 1（写入前按 `row_key` 升序排列批次使全链路单调化，复用已验证的 `-78%/-83%` + `-99.64%` 路径）** 与 **方向 2（保留 OFF 三列等值查询并验证单语句 `SET LOCAL enable_hashjoin = off`）**；（3）验证执行计划彻底过关后再推进代码、12 轮配对实验及后续 `trend`/`opportunity`/百万行目标。当前 `FACTOR-08=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-06 PG17 临时溢写消除 -99.64% 实测收口（局部达标、E2E 未达目标），待审进入 FACTOR-07 上界键补全

当前任务 [BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01](docs/tasks/BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01.md)，唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor06-pg-query-optimization-01-current)。本轮业务代码 SHA `7c912216`（仅改 3 个允许的 `backend/` 文件，默认 `publication_candidate_lookup_optimization_enabled=False`，`EXECUTION_SCHEMA_V3` 持久化）与执行 SHA `afcc2fcf`（修复 `checkout_snapshot` 9p 30s 启动超时，`v24`/`AST v14`/`r1 v7`，4/4 CI `attempt 1 SUCCESS`，`9300 passed` / `90.03%`）在正式单变量配对 Wave **`540fecc3-cc8d-4f96-a65a-6f7d9c383820`** 达成 **12/12 COMPLETE**，100% 金融输出等价（组内与 F02/F03/F04/F05 全一致），12/12 安全退出。

实测结论：**`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`**。P0 归因与实测双重证实 `candidate.lookup` 占全库临时溢写 `99.6%+`；`V11` 将 Medium PG17 临时溢写由 **`4,761.18 MiB / 1,377 文件` 降至 `17.25 MiB / 3 文件`（-99.64% / -99.78%）**、Small 降 **`-97.49%`**、`tup_fetched` 降 **`-61.29%`**，并将按 `row_key` 序写入的 `trade_status`/`trend` lookup 压低 **`-78.11%` / `-82.71%`**；但分列不等式导致非 `row_key` 序分块写入的 `factor.total`/`opportunity.total` 在 B-tree 上界退化为 `Filter`，回补 `+4.09s / +1.98s` 锯齿抵消收益，致汇总 `candidate.lookup` `+1.23%`、端到端 `-0.15% / -0.09%` 未达 `-30% / -5% / -10%` 门禁，当前不建议生产开启。

后续路线：（1）ChatGPT 独立审阅 FACTOR-06 归因、12/12 实测与 B-tree 上界机理；（2）获准后立项 **FACTOR-07**：第一步将 `_lookup_batch()` 中 `V11` 分列不等式升级为 PostgreSQL 原生组合 `RowCompareExpr` `(c.table_name, c.row_key) >= ... AND <= ...` 补齐 B-tree 上界停止键，彻底释放 Medium `candidate.lookup`（预计 `-85%+`）与 E2E（预计 `-11%`–`-12%`）收益；（3）随后继续推进 `trend.total`（`~17s`）、`opportunity.total`（`~18.5s`）、轻量 `_verify()` 输入复用与 `engine.factors.compute`，最终达成百万行 / 1-3-12 月配对 -30% 长期验收。当前 `FACTOR-07=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-05 因子输入复用 12/12 实测收口（局部达标、整体未达目标），待审进入数据库优化

当前任务 [BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01](docs/tasks/BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01.md)，唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor05-input-reuse-01-current)。本轮候选代码 SHA `4fe2731a`（`backend/` 零改动，`v22`/`AST v12`/`r1 v6`，4/4 CI `attempt 1 SUCCESS`，`9222 passed` / `90.01%`，生产默认开关全 `False`）在正式单变量配对 Wave `1afa2889-7c15-475c-9334-6121df5268e1` 达成 **12/12 COMPLETE**，金融输出与 F04/F03/F02 100% 字节一致。

实测结论：**`LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`**。`factor_input_reuse_enabled` 将 `read.factors.*` 大幅降低 **-77.67%（Small）/ -83.23%（Medium）**（SQL 读取行数降 86.2%–87.3%，缓存仅占 1.49 / 4.52 MiB），但 `FactorInputWindow._verify()` 每块及发布前重复执行全历史 `to_jsonb` SHA256 哈希校验（`3.319s / 11.854s`）100% 抵消读取收益并推高 PG CPU `+26%–31%`，导致端到端仅 `+2.49% / -0.93%`（未达 `-5%`），当前不建议生产开启。同时通过 `pg_stat_database` 首次发现 Medium 单轮存在 **`6.30–6.80 GiB`（1,849–1,867 文件）PG17 临时磁盘溢写**，与 `candidate.lookup`（`16.86–17.05s`）高度正相关。

后续路线：（1）ChatGPT 独立审阅 FACTOR-05 实测结论，确认不开启当前版 `factor_input_reuse_enabled`；（2）获准后立项 **FACTOR-06 数据库查询与临时溢写专项优化**，先在隔离 PG17 中对 `candidate.lookup`/`candidate.store` 做只读 `EXPLAIN (ANALYZE, BUFFERS)` 定位 `6.30 GiB` 溢写根因，并评估轻量替代 `_verify()` 释放 `-11.8s` 读取收益；（3）推进 `trend.total`（`20.8s`）引擎剖析，随后再规划百万行 / 1-3-12 月配对 -30% 长期性能验收。当前 `FACTOR-06=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-04 因子引擎 CPU 优化 12/12 单变量配对达标，待独立审阅

当前任务 [BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01](docs/tasks/BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01.md)，唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor04-cpu-optimization-01-current)。本轮候选代码 SHA `23dcf985`（`v21`/`AST v11`/`r1 v6`，4/4 CI `attempt 1 SUCCESS`，`9216 passed` / `90.01%`，生产默认开关仍全部 `False`）补齐 FACTOR-03 三项遗留问题（B1 源码并发安全边界、B2 ExecutionPolicy `v1`/`v2` 开关持久化、B3 首次 Main CI 失败原始取证）及退出 `SIGKILL 137` 竞态修复。

严格单变量正式配对 Wave `099b90ad-d09f-444b-87d9-4728cea79f41`（固定 `source_verify_optimization_enabled=true`，仅切换 `factor_cpu_optimization_enabled`）完整取得 **12/12 COMPLETE（`FACTOR04_CPU_OPTIMIZATION_REVIEW_READY`）**：Small E2E **`47.587s → 31.971s`（-32.81%，较 F02 累计 -71.68%）**、Medium E2E **`154.401s → 106.687s`（-30.90%，较 F02 累计 -54.37%）**，`engine.factors.compute` 分别降 **-77.55% / -78.65%**，App 内存峰值零增长，12/12 金融输出与 F03/F02 100% 字节一致、安全退出全确认；同时暴露 Medium ON 突发压力下 `candidate.lookup` 回弹 `+7.28s`（`9.40s → 16.68s`）的扩展性风险。

优化后 Medium ON（`106.687s`）新 TOP5 瓶颈转为 `trend.total`（`20.421s / 19.14%`）、`opportunity.total`（`18.052s`）& 跨阶段 `candidate.lookup/store`（`23.717s`，lookup 放大 12.14×）、`engine.factors.compute`（`14.746s / 13.82%`）、`read.factors.*`（`14.021s / 13.14%`）与剩余源码校验/交易状态（`9.370s / 7.680s`）。后续路线：（1）ChatGPT 独立审阅本轮 FACTOR-04 并评估 `source_verify_optimization_enabled` 与 `factor_cpu_optimization_enabled` 后续是否转正；（2）获准后立项 **FACTOR-05**，优先单变量实测仓库既有开关 `factor_input_reuse_enabled`（针对 `read.factors.*`），并对 `candidate.lookup` 突发争用/超线性放大与 `trend.total` 开展定向剖析优化；（3）在解决超线性数据库瓶颈后，再规划百万行 / 1-3-12 月配对 -30% 长期性能验收。当前 `FACTOR-05=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-03 重复源码检查优化 12/12 配对验收达标，待独立审阅

当前任务 [BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01](docs/tasks/BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01.md)，唯一事实见 [PROJECT_STATUS](PROJECT_STATUS.md#factor03-source-verify-optimization-01-current)。FACTOR-02 9/9 基线已通过 ChatGPT 独立审阅（`FACTOR02_BASELINE_INDEPENDENT_REVIEW_PASS`）。本轮候选代码 SHA `256963ce`（仅 3 个 `backend/` 文件，默认 `source_verify_optimization_enabled=False`，`v19`/`AST v9`/`r1 v5`，4/4 CI SUCCESS，`9157 passed` / `90.06%`）完成排空截止边界修复、源码检查归因与安全优化。

正式配对 Wave `e07b67ff-7994-48cc-9ba0-affd3f60f889` 取得 **12/12 COMPLETE（`FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY`）**：Small 端到端中位 **`110.773s → 46.571s`（-57.96%）**、Medium 端到端中位 **`225.002s → 152.603s`（-32.18%）**，`verify_source` 降低 **92.63% / 93.01%**，因子读取前置降低 **95.60% / 95.65%**；12/12 金融输出与 FACTOR-02 基线 100% 字节一致，业务/控制 SQL 零变化，12/12 退出安全全部确认。

优化后新头号瓶颈转为 **因子引擎 `engine.factors.compute`（Medium ON `69.020s / 45.23%`）**，其次 `trend.total`（`20.378s / 13.35%`）、`opportunity.total` & `candidate.lookup/store`（`18.175s / 16.345s`，超线性增长）与 `read.factors.*`（`13.793s / 9.04%`）。后续路线：（1）ChatGPT 独立审阅本轮 FACTOR-03 并决定是否默认启用本优化；（2）获准后立项 **FACTOR-04**，按单变量 OFF/ON 配对实测仓库既有开关 `factor_cpu_optimization_enabled` 与 `factor_input_reuse_enabled`；（3）按需推进 `trend.total` 与 `candidate.lookup/store` 定向治理，随后验证百万行 / 1-3-12 月端到端中位耗时降低 ≥30% 长期目标。当前 `FACTOR-04=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：FACTOR-02 9/9 正式性能基线全部通过，待独立审阅后进入 FACTOR-03

当前任务[BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01](docs/tasks/BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01.md)，唯一事实见[PROJECT_STATUS](PROJECT_STATUS.md#factor02-baseline-pass-9-of-9-current)。代码执行 SHA `a77541ea` 完成数据库退出有界会话排空（10s/0.25s/连续 2 次零会话、零豁免）、数据库创建 30s 迟到截止检查及 Lease 撤销对称身份保护修复，`v18`/`AST v8`、540 项定向测试、PG17.12 实时集成 4/4 与四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`。

唯一正式 Baseline Wave `181fb70d-be64-48e5-9a25-e10b91305125` 取得 **9/9 COMPLETE（`FACTOR02_BASELINE_PASS_9_OF_9`）**：Smoke 3/3 中位 **`84.080s`**、Small 3/3 中位 **`112.902s`**、Medium 3/3 中位 **`233.793s`**，组内与跨三轮 Wave 输出 100% 字节等价，9/9 删库/排空/Lease 撤销全部 CONFIRMED，0 `.pending` 残留，0 OOM。FACTOR-02 运行控制准备工程全面收口。

后续路线：（1）ChatGPT 独立审阅 9/9 正式基线报告；（2）获准后正式启动 **FACTOR-03 业务性能优化**（严格单变量配对验证 + 100% 金融语义等价）：方向 A 先归因 `runtime_source()` 并按 4 类场景优化单 Job 内 chunk 级重复源码校验 → 方向 B 单变量实测既有 `factor_cpu_optimization_enabled` 与因子引擎剖析 → 方向 C 单变量实测 `factor_input_reuse_enabled` 并治理 Medium 趋势（21.8s）与 `candidate.lookup/store`（16.7s，lookup 单次放大 3.17×）；（3）推进长期百万行/1-3-12 月端到端中位耗时降低 ≥30% 正式验收，验收后再推进获准部署/现场验证。当前 `FACTOR-03=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：Lease 身份与建库竞态修复实测通过，Baseline 6/9 因退出会话竞争停机待审

当前任务[BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01](docs/tasks/BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01.md)，唯一事实见[PROJECT_STATUS](PROJECT_STATUS.md#factor02-lease-identity-db-create-race-fix-01-current)。执行 SHA `b3894a1d` 完成 Lease 跨 `run_id`/身份保护与 75ms 数据库创建窗口有限等待修复，`v17`/`AST v7`、524 项定向测试与四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`。

唯一正式 Baseline Wave `1d040694` 取得 **6/9 有效正式样本**（Smoke 3/3 中位 `84.437s`、Small 3/3 中位 `112.517s`，组内及跨 Wave 输出 100% 字节一致），且 7 个真实 Arm 全程验证零 `.pending` 残留、7/7 `REVOKED` 确认、零 `F02_DATABASE_CREATION_UNCONFIRMED`。Arm 7（Medium-1）真实业务 `SUCCESS/PUBLISHED/CONFIRMED`（`238.078s`），但退出清理因 PG17 `autovacuum worker` 导致 `sessions = 1` 触发 `F02_DATABASE_FACTS` 安全停机，Arm 8–9 `NOT_STARTED`，当前分级 **`FACTOR02_FIX_PASS_PARTIAL_BASELINE`**，不跨 Wave 拼凑样本。

后续顺序：（1）ChatGPT 独立审阅；（2）另立最小工程任务修复 `LiveObservation.cleanup()` 退出时 PG17 `autovacuum` 瞬态 `sessions = 1` 竞争（升至 `v18`/`AST v8` + 4/4 CI）；（3）完成完整 9/9 正式 Baseline（补齐 Medium 3/3 稳定中位）；（4）正式进入 `FACTOR-03` 单变量业务性能优化（方向 A 重复源码校验归因与分场景优化 → 方向 B `factor_cpu_optimization_enabled` 与引擎 → 方向 C `factor_input_reuse_enabled`、趋势与候选读写）。`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：Lease 修复实测通过，建库窗口竞态阻塞 9/9 基线待审

当前任务[BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01](docs/tasks/BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01.md)，唯一事实见[PROJECT_STATUS](PROJECT_STATUS.md#factor02-lease-fix-baseline-resume-01-current)。执行 SHA `71d71d25` 修复 Lease `.pending` 残留与退出撤销掩盖异常缺陷，`v16`/`AST v6`、509 项定向回归与四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`。

唯一正式 Baseline Wave `dccf18a1` 在 Arm 1 实测验证 Lease 连续续租、0 `.pending` 残留、`REVOKED` 确认、主失败保留与安全退出全部 PASS；但在 75ms 正常 `CREATE DATABASE` 窗口内暴露既有的 `F02_DATABASE_CREATION_UNCONFIRMED` 轮询竞态（已离线确定性复现）并安全中止，本轮有效性能样本 0/9（未补轮/建替代 Wave）。历史参考基线仍为 Wave `03879378` 的 7/9（Smoke 中位 87.792s、Small 中位 119.479s、Medium 单次 250.858s），整体仍 `FACTOR02_BASELINE_HOLD` / `PERFORMANCE_OPEN`。

后续明确顺序：（1）独立审阅本轮证据；（2）另立最小工程任务修复 `F02_DATABASE_CREATION_UNCONFIRMED` 建库窗口竞态（仅在 App 退出或有界建库宽限超期时报错）并完成 4/4 CI；（3）执行完整 9/9 正式 Baseline 获取 Smoke/Small/Medium 三规模稳定中位；（4）再进入 `FACTOR-03` 单变量业务性能优化（方向 A 重复源码校验归因与分场景优化 → 方向 B `factor_cpu_optimization_enabled` 与引擎 → 方向 C `factor_input_reuse_enabled`、趋势与候选读写）。v1.1 能力分级、性能验收后再部署/现场验证顺序不变；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`、`FACTOR-03=NOT_STARTED`。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：基线7/9，工程故障审阅先行

当前任务[BIZ-PERF-FACTOR-02-BASELINE-01](docs/tasks/BIZ-PERF-FACTOR-02-BASELINE-01.md)，事实见[PROJECT_STATUS](PROJECT_STATUS.md#factor02-baseline-01-current)。测量固定7cbe1c8b：Smoke3/3中位87.792秒、Small3/3中位119.479秒，Medium只有一个250.858秒有效样本。第8臂Lease待发布文件冲突后安全停止，第9臂未启动；PARTIAL_BASELINE，不能标完整九轮基线通过。

先独立审阅当前部分结果及Lease故障，另任务处理最小工程整改；后续正式测量安排须负责人明确。当前只提出因子前置区间、引擎、趋势、读取和Publication的有据候选，不实施业务优化。固定前置区间成本已测，专属源码扫描/Git等根因未确认；单次Medium不外推生产容量。正式性能目标仍PERFORMANCE_OPEN。

v1.1能力分级、性能验收后再部署/现场验证及按需产品功能顺序不变。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false。历史全量归档和Native开发不恢复，旧Wave不重开，FACTOR-03未启动。

## 上轮路线图快照（以下保留原时间语境）

# 当前阶段：Smoke已完成，正式性能基线待独立审阅

当前任务[BIZ-PERF-FACTOR-02-SMOKE-RETEST-01](docs/tasks/BIZ-PERF-FACTOR-02-SMOKE-RETEST-01.md)，唯一事实见[PROJECT_STATUS](PROJECT_STATUS.md#factor02-smoke-retest-current)。efaa2ca工程9021/0/1、90.04%、四条CI成功。真实Smoke两次，第一轮业务成功但退出采样竞争失败，最小修复后第二轮完整SUCCESS/PUBLISHED、事务/输出/OID/安全退出通过。当前提交的工程CI另按实际SHA验收，不能借用前版本绿色。

根任务83.093秒，因子总阶段68.064秒为最大包含阶段；SQL驱动累计1.787秒，进程CPU14.407秒。剩余墙钟归因未确证，正式测量重点观察因子阶段及大量SELECT、Publication和采样退出边界；不据10股票直接外推生产，不提前开发优化。当前先完成工程验收并由ChatGPT独立审阅，再单独明确正式九轮合成Baseline及瓶颈归因；后续才是有证据的优化、正式性能验收、独立获准部署/现场验证，产品功能按实际需求推进。

NOT_MEASURED、正式0/9、PERFORMANCE_OPEN；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false。统一执行入口与跨电脑文档已建，固定镜像可信分发/另一台电脑真实恢复仍未验收。历史Wave不恢复，Native和全量历史归档不重启，不自动进入FACTOR-03。

## 前轮接续快照（以下不是当前指针）

# 当前阶段：单人执行架构与可恢复交接

当前任务[BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01](docs/tasks/BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01.md)，唯一进度见[PROJECT_STATUS](PROJECT_STATUS.md#factor02-execution-auth-simplification-current)。当前完成条件：统一Smoke/Baseline技术执行入口、不依赖Owner凭证、保留所有运行安全、一次真实合成Smoke和完整工程CI、GitHub文档可接续。真实Smoke未通过，最终提交CI待实际验收，具体失败及修复见下。

下一阶段：本轮ChatGPT独立审阅后，由负责人明确安排九轮合成Baseline及瓶颈归因；不自动执行。后续才是有依据的性能优化和既有正式性能验收，验收后再单独安排部署/现场验证；产品能力按实际需求推进，已有模块不重复开发。固定镜像分发来源仍须跨电脑实际验证，不能以文档完整替代环境恢复成功。

NOT_MEASURED、0/9、PERFORMANCE_OPEN；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false。历史Wave不恢复，Native和全量历史归档不重启。

本轮真实Smoke：Wave b5be8145-fa8f-4dd8-9f1d-ec3a99c777d7，PG17_READY/APP_READY/ResourceGuard/实际源码与PG身份准入通过，10股票/6650 Raw行、真实业务根任务启动1次。监督器将PG17 JSON中的OID字符串与执行器整数比较，误判F02_DATABASE_IDENTITY并取消Job；最终Job CANCELLED、Publication未产生、事务UNCONFIRMED、SAFE_EXIT CONFIRMED、资源和证据保留。对仅本轮新PG的限定只读诊断确认物理身份相同、原OID为str、cast bigint为int且匹配；不涉及历史23个容器。两处SQL改为显式bigint，原身份相等检查不放宽，真实不同OID仍拒绝。旧函数RED 1失败/1通过、当前GREEN 2通过。

当前结论 **HANDOFF_READY_SMOKE_HOLD**（本轮最终CI尚待实际执行）。只读类型核验不冒充修复后完整Smoke；失败Wave不重开，未创建替代PG或复用封闭Wave，App-2/App-3未使用。新资源PG1/App1/卷1均停止保留，正式样本仍0/9。下一步先独立审阅本轮整改与CI，再明确安排修复后Smoke的资源接续；不自动启动Baseline或FACTOR-03。

## 历史路线图原文（以下不是当前指针）

<a id="factor02-app-full-admission-fix-02-progress"></a>

# 当前能力与接续：完整业务准入仍待真实验证

唯一主任务BIZ-PERF-FACTOR-02，当前APP-FULL-ADMISSION-FIX-02，见[当前状态](PROJECT_STATUS.md#factor02-app-full-admission-fix-02-current)。三次正式Wave均消费封闭；第三次委托部署、PG和初始ResourceGuard通过，App随后ValueError，0业务根任务/0正式样本。既有工程CI通过不能替代App接受Lease、数据库准备或完整业务验收。

本轮安全报告补齐入口至root-start边界，并修复重复Git洁净检查遗漏规范化的确定性缺陷；历史实际ValueError根因仍UNCONFIRMED。v13/v3只接续授权函数，原v1–v12/ASTv1/v2及冻结业务保护保持，源码正式授权入口关闭。

独立诊断身份及Lease不能从正式Wave机制自动获得，本轮停在DIAGNOSTIC_AUTHORIZATION_HOLD，真实Smoke NOT_RUN，PERFORMANCE_BASELINE=NOT_MEASURED、正式样本0/9、PERFORMANCE_OPEN。先审阅最小独立授权方案，再验证真实App准入、一次10股票/23交易日Smoke、Job/Publication/事务及安全退出；不得用第四次正式Wave试探。即使以后单次诊断Smoke成功，也不计入九轮正式性能基线或三次输出等价。

长期v1.1能力分级、既有模块复用及性能验收后再部署路线不改。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false保持，不自动进入FACTOR-03。

## 历史路线图原文（LIVE-BASELINE-WAVE-03原文保留）

<a id="factor02-live-baseline-wave-03-progress"></a>

# 当前能力与性能验收接续（第三次合成Wave阶段A）

当前执行[第三次Wave激活](docs/tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-03.md)，唯一任务仍BIZ-PERF-FACTOR-02，见[当前状态](PROJECT_STATUS.md#factor02-live-baseline-wave-03-current)。91acc701完整工程CI四条成功、8966 passed/1原skip、90.04%已独立审阅通过；本次新激活SHA工程CI及独立审阅尚待实际验收，不继承旧结果。

新Wave 16e42bfe-b412-4e0b-b6fc-501fefcb8606 仅接续固定身份常量及v12七项来源，187安全函数、历史合同及冻结业务保持。阶段A不生成最终期限、不部署批准、不调用正式Launcher；阶段A独立审阅和负责人对新Wave/最终SHA/固定范围批准后，才沿用既有聊天委托部署完成阶段B连续九臂。Docker清单当前不可访问，须新鲜核验，未启停或创建资源。

NOT_MEASURED、0/9、PERFORMANCE_OPEN保持；两旧Wave封闭，不恢复/补轮。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false。长期业务能力分级、现有模块复用、性能验收后才部署及产品功能按需推进的路线不变，不自动进入FACTOR-03。

## 历史路线图原文（APP-STARTUP-CI-FIX-01原文保留）

<a id="factor02-app-startup-ci-fix-01-progress"></a>

# 当前能力与性能验收接续（跨平台合同整改）

当前只执行BIZ-PERF-FACTOR-02-APP-STARTUP-CI-FIX-01，见[唯一任务状态](PROJECT_STATUS.md#factor02-app-startup-ci-fix-01-current)。原App启动匹配条件RED/GREEN通过，但5bb4505a的Main因新v2绑定Windows CRLF原字节哈希而失败；8955 passed/1 failed/1原有skip、90.04%，三条辅助CI成功，不代表完整工程通过。

本轮将当前未验收v2绑定到固定88716b0历史Git对象原字节，HEAD与工作区分别严格验证；仅CRLF转LF等价，不忽略其他字节。正式源码、历史v1–v11/ASTv1、8模块187函数保护及原证据保持。最终SHA完整工程CI和独立审阅仍是下一步门禁，不将旧CI归于新提交。

两次正式Wave已消费封闭；当前三个授权入口关闭，NOT_MEASURED、0/9、PERFORMANCE_OPEN。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false保持。本轮无新增本地Docker资源、数据库访问或正式Launcher。审阅通过后才另行规划第三次合成Wave，沿用已验证的聊天委托方式，不重建授权工具，不自动开始性能实验或FACTOR-03。长期能力分级、性能验收后再部署及产品功能单独按需推进的路线不变。

## 历史路线图原文（APP-STARTUP-FIX-01原文保留）

<a id="factor02-app-startup-fix-01-progress"></a>

# 当前能力与性能验收接续（App启动修复）

当前只执行BIZ-PERF-FACTOR-02-APP-STARTUP-FIX-01工程整改，详见[唯一任务状态](PROJECT_STATUS.md#factor02-app-startup-fix-01-current)。第二次正式Wave已消费封闭，0业务、0/9有效样本；PERFORMANCE_BASELINE=NOT_MEASURED、PERFORMANCE_OPEN，尚无因子计算性能验收结论。

负责人OWNER_CHAT明确批准固定范围并委托CODEX_DELEGATED部署，真实只读凭证及authorize已验证成功，负责人没有亲自终端输入；其他门禁保持。此次匹配条件诊断确认Git状态扫描5秒超时和跨宿主/容器换行规范差异；最小修复后检出检查及无Lease等待边界通过，只属于启动诊断GREEN，不等于正式CP-D或业务运行通过。171项标准库定向测试通过，新SHA完整工程CI仍待实际验收及独立审阅。

原18份冻结材料、历史v1–v10与原AST合同保持；v11/v2明确接续获准函数，源码授权入口关闭。现有业务模块不重复开发，历史全量归档与Native开发停止决定保持。后续先独立审阅本修复，再另行规划新鲜现场及新Wave授权、获取实际九臂基线；性能验收后才进入获准部署/现场验证，产品功能另按需求推进。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false；不自动进入FACTOR-03。

---

定向扩大验证还发现repository_facts内同型5秒Git状态扫描，已按相同有界/规范化规则接续其函数及git子函数；字段和拒绝条件保持。Linux扩大回归第二次受原64MiB临时文件系统ENOSPC阻塞，原日志保留，不把该次运行标为通过，不扩大tmpfs或跳过测试；完整工程结果以最终SHA CI为准。

## 历史路线图原文（保留时间语境）

<a id="factor02-wave02-roadmap"></a>

# 当前推进指针：FACTOR-02第二次合成基线，等待最终SHA验收及正式批准

唯一主任务BIZ-PERF-FACTOR-02，当前LIVE-BASELINE-WAVE-02处于CP-B。负责人确认ae162902的PG_READINESS_FIX_REVIEW_PASS；该SHA四条CI成功、8920 passed/1原有skip/90.04%，真实PG就绪4.140秒通过。原Wave已消费封闭、0业务/0样本，历史精确根因仍UNCONFIRMED；不得恢复或重新分配其预算。

本轮仅最小激活唯一新Wave d12a4e4f-974b-4ba8-8eb1-abb64bc1f743 的三个源码入口及v9来源合同，v1-v8历史身份保持，安全函数沿用ae162902。新SHA四条CI及独立审阅尚待完成，不继承旧SHA验收。随后进行新鲜CP-C，负责人在即将实际启动时独立确认具体scope、摘要及≤8小时期限并部署只读批准，调用前剩余≥7小时50分，才可一次连续完成CP-D至CP-H。当前正式调用0、样本0/9、NOT_MEASURED，无新正式资源。

长期v1.1能力分级不变；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN，FACTOR-03不自动启动。百万行/1、3、12月配对及中位数至少30%目标不由本轮小规模合成基线替代。见[当前状态](PROJECT_STATUS.md#factor02-live-baseline-wave-02-current)及[任务](docs/tasks/README.md#factor02-live-baseline-wave-02-current)。

---

## 历史当前指针（PG-READINESS-FIX-01原文保留）

<a id="factor02-pg-readiness-roadmap"></a>

# 当前推进指针：FACTOR-02就绪整改，正式Wave授权关闭

唯一主任务BIZ-PERF-FACTOR-02，当前PG-READINESS-FIX-01。原555bfeab四条工程CI通过，但正式Wave f129cd9d-a474-42b8-9f35-1e25a6052583在CP-D失败，已消费封闭；0业务/0样本，NOT_MEASURED。就绪竞争高度支持，原具体异常语句仍UNCONFIRMED。

限定PG正式服务识别和Launcher安全诊断已完成两项RED及135项标准库GREEN；唯一PG冷启动实际4.140秒、6.906/600秒总体PASS，独立Ruff0.16.4 PASS，资源均停止保留。新提交四条完整工程CI与独立审阅仍待实际验收。三个正式授权常量关闭，v8仅离线身份接续，v1-v7历史原件保留；不创建或恢复正式Wave。

下一步先完成本轮新SHA CI及独立审阅，再另批唯一新Wave进行CP-D至CP-H基线。冷启动不代表完整运行准入或性能目标通过；FACTOR-03不启动，百万级输入/1、3、12月配对及中位数至少30%改善目标仍PERFORMANCE_OPEN。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false保持。

长期v1.1批准范围及能力分级不变；实际入口见[当前状态](PROJECT_STATUS.md#factor02-pg-readiness-fix-01-current)及[任务](docs/tasks/README.md#factor02-pg-readiness-fix-01-current)。

---

## 历史当前指针（LIVE-BASELINE-WAVE-01原文保留）

<a id="factor02-current-roadmap"></a>

# 当前推进指针：FACTOR-02合成基线，等待激活后最终SHA验收

截至2026-12-05，唯一主任务BIZ-PERF-FACTOR-02，当前LIVE-BASELINE-WAVE-01处于CP-B。
57abe299四条attempt 2 CI成功、8903 passed/1原有skip、90.04%及ChatGPT REVIEW_PASS仅属于该SHA。
负责人已接受固定镜像来源及Windows正式运行域尚待核验的限定风险，批准三个源码入口及v7接续。
本次激活后的最终执行SHA须四条完整CI及独立审阅，之后由负责人独立部署只读scope、明确期限，
才能经真实CP-D准入进入Smoke/Small/Medium各三次合成baseline；当前0/9、NOT_MEASURED。
不自动开始FACTOR-03；整链百万行/1、3、12月配对及中位数至少30%改善目标仍PERFORMANCE_OPEN。
S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED及R1 V4无执行权保持。
长期批准能力分级与下方v1.1内容不改，历史“下一阶段/本轮”保留原日期语境；实际入口见
[当前状态](PROJECT_STATUS.md#factor02-live-baseline-wave-01-current)及[任务](docs/tasks/README.md#factor02-live-baseline-wave-01-current)。

---

# ssh_stock 项目整体路线图

<a id="roadmap-reviewed-proposal"></a>

<a id="roadmap-v1-1-approved"></a>

## v1.1 正式批准路线图（2026-11-29）

状态：**APPROVED / OWNER_APPROVED**。负责人于2026-11-29通过GP-G03-CLOSEOUT-FINAL
正式批准以下长期能力分级和推进顺序；已实现模块复用，不重复开发。
本节替代旧草案的现时导航；下方原v1记录不改写，不将代码存在视为整体验收。
PLANNED=仅规划；IMPLEMENTED=已有实现；VALIDATED=明确版本和范围验证通过；
PARTIAL=部分验证或仍有缺口；BLOCKED=前置条件不满足。每项只承认表内所述范围。

| 能力/阶段 | 真实状态与证据 | 仍未完成或未证明 |
| --- | --- | --- |
| Raw接入、历史/PIT和质量（M8/M9） | IMPLEMENTED；历史封版记录在PRD第25节，cc380a2b完整PG17工程回归通过 | 当前业务库覆盖、外部Provider权限和现场数据质量未在本轮重验 |
| 因子、市场、板块、题材、趋势与机会（M10） | IMPLEMENTED；两项候选读写优化在cc380a2b当前正确性VALIDATED | 全市场因子整链性能PARTIAL，正式收益PERFORMANCE_OPEN |
| 历史研究与收益口径（M11/M12） | IMPLEMENTED；PIT、可执行/估值/退出与净收益版本合同及当前工程回归保留 | 研究盈利能力、生产样本完整性不由CI证明 |
| 组合/回测/会计、绩效及风险（M13/M14） | IMPLEMENTED；冻结Run、Decimal账本和恢复检查有现成源码/测试 | 真实策略效果及生产容量不自动验收 |
| 实验评价与Walk-forward（M15） | IMPLEMENTED；Grid、Evaluation和Train/OOS窗口血缘有独立版本合同 | 不等于生产最优参数或策略部署批准 |
| 只读Agent、工作台与冻结报告（M16） | VALIDATED限历史M16.5/M16.6验收，见对应closeout；当前九工具工程回归通过 | LLM、Archive及新冻结捕获默认关闭；现场模型可用性UNKNOWN，缺口不回填旧证据 |
| 模拟持仓/组合风险（M17） | VALIDATED限A–F历史52项，见M17 release acceptance；ad38b7e/CI38663846267 | 默认关闭，业务库迁移/启用未由此证明；LIVE/Broker PLANNED且未授权 |
| Worker、Scheduler、发布与恢复 | IMPLEMENTED；cc380a2b完整回归8400 passed/1既有skip，覆盖率90.04% | 未知执行者/提交保持阻塞，不自动接管；现场故障与大规模资源边界仍须独立核验 |
| 本轮治理和本地清理同步 | 188/188由负责人手动清理并核验；15项已保护/接续，原电脑已快进22bd37e且同步点CLEAN；章程/路线图APPROVED | 本次五份文档登记提交的实际CI及最终同步验收，不预填成功 |
| 下一阶段BIZ-PERF-FACTOR-01 | PLANNED / NOT_STARTED（待执行） | 本轮收尾通过后按独立任务书明确输入、资源、测量及运行许可，不自动开始 |

证据入口：[PRD](docs/股票机会发现系统_PRD_V1.0.md)、[系统设计](docs/股票机会发现系统_系统设计_V1.0.md)、
[M16.5](docs/M16_5_evidence_archive_closeout.md)、[M16.6](docs/M16_6_closeout.md)、
[M17](docs/M17_release_acceptance.md)、[当前状态](PROJECT_STATUS.md#gp-g03-closeout-current)。
本表cc380a2b的工程结果只属于该基准，后续治理提交以其自身CI为准。

推进顺序：完成本轮治理登记及最终工程验收 → 负责人批准因子性能任务的输入/资源/协议 → 当前业务链路
瓶颈定位与最小等价优化 → 同输入/同资源/固定预算对照 → 合格资源正式性能验收 → 单独部署/现场验收。
历史D01–D23全量归档、121路径归档计划和Native基础设施开发均已停止，不作为上述阶段依赖。
S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED保持；R1 V4不授予执行权。

批准范围包括上述长期能力分级、复用现有模块、先因子性能后部署/现场验证，以及按实际需求单独推进后续产品功能。
正式测量资源/协议仍需独立任务确认；旧阈值不降低。批准依据见
[正式登记决策](DECISION_LOG.md#dec-20261129-gp-g03-closeout-final-001)。

## 原v1路线图（以下现时措辞仅属2026-11-02/04历史快照）

版本：治理基准 v1 草案；2026-11-02；状态 REVIEW_PENDING。
路线图不授予执行权限，不为未来阶段承诺日期。最新执行指针只维护在
[PROJECT_STATUS](PROJECT_STATUS.md)，长期范围见[章程](PROJECT_CHARTER.md)。

## 1. 如何解释阶段状态

“代码已实现”只表示有实际入口、调用及持久化/测试结构；不代表当前环境或全规模已验收。
下表的历史里程碑分组用于导航，不重编号或覆盖原任务。完整业务验收未重新核实的内容
统一保留 PENDING，生产数据库和部署状态为 UNKNOWN。

## 2. 已有平台与历史阶段

| 阶段 / 对应历史范围 | 代码审阅证据 | 当前判定 | 前置条件与阶段验收标准 |
| --- | --- | --- | --- |
| R01 数据底座：Raw、质量、PIT、数据任务（M8/M9 及后续修复） | providers/base.py、jobs、quality、models、0001–0022 等迁移 | 已有实现；历史封版记录保留，当前业务数据完整性 UNKNOWN | Provider 事实可信、质量/时点约束通过；需授权数据集上覆盖与缺失证据，不能仅看表存在 |
| R02 全市场因子、热点、板块与趋势（M10 及前序） | factors/service.py、sector、theme、trend、opportunity/service.py | 已有实现；整链性能 OPEN | R01 及足够预热；公式/排名/时点正确、结果身份完整、失败保留已发布结果；全市场规模另验 |
| R03 历史研究、收益与执行正确性（M11/M12） | research/signal_eval.py、execution、research API | 已有实现；当前完整业务重验 PENDING | R01/R02 历史来源；无未来数据泄露、交易规则/收益口径及版本金标通过 |
| R04 组合/回测/会计、绩效与风险（M13/M14） | portfolio/backtest_application.py、accounting、performance、analytics API | 已有实现；非待从零开发；当前规模验收 PENDING | R03 及冻结策略；Decimal、成交/费用/现金/仓位对账、可续跑和风险评价合同通过 |
| R05 实验评价与 Walk-forward（M15） | experiment、experiment_evaluation、walk_forward/application.py | 已有实现；研究效果结论 PENDING | R04 可复现 artifacts；Train/OOS 分离、窗口与选择身份正确，样本外报告不偷换来源 |
| R06 只读智能体、研究工作台、报告和证据（M16） | agent/registry.py 的九工具、chat、archive/contracts、前端工作台 | 已有实现；实际 LLM 启用/可用状态 UNKNOWN | 受控只读证据、鉴权、模型故障保护及引用一致性；不能赋予任意执行能力 |
| R07 模拟决策、持仓与运行可靠性（M17 及后续） | paper/job_application.py、paper/execution.py、decision、Worker/发布/Retention | 已有实现；历史验收与当前现场运行分开 | R01–R06 中实际所需来源就绪；账户 owner、EOD、会计/恢复/发布一致性，现场需独立核验 |

上述是依赖与能力地图，不要求为优化一个读取点重做全部 R01–R07，也不把已经有实现的模块
再规划为新里程碑。新增功能应先查现有入口与验收缺口，避免重复建设。

## 3. 已完成的有限范围工作

| 工作 | 已确认完成的范围 | 未随之完成的内容 |
| --- | --- | --- |
| 源码合同治理与 PR #1 集成 | master 历史有 3940d9b 合并和 8d6d322 等提交；远端仅 master；development/history 路由代码存在 | 普通 CI 不能继承历史 A4/G1 性能或生产权限 |
| BIZ-PERF-02 实验撤回 | 8f4e607 撤回业务候选，保留 18 样本/9 对记录；当前质量函数仍逐项写入 | 历史性能问题未解决；A05/A06 在 R1 仍 PARTIAL |
| BIZ-PERF-02-R1 证据整理 | fe94bdd 文档提交及 8f4e607 对应工程 CI 证据归档 | 不等于 fe94bdd/e610a92 的业务/性能验收 |

## 4. 当前阶段及后续依赖

2026-11-03 新增已批准支撑任务 CI-OPT-01：W00 已审阅；2026-11-04 接续核验 W01/W02 本地218项通过，安全分流与失败闭合已实现。
它只改善工程反馈，不替代 P0 诊断及原性能主线；并行化 W04 DEFERRED。
W03 网络已恢复，负责人已明确授权 master 提交推送及普通 CI 验收；当前完整候选工程与真实端到端验证 PENDING，R1 仍 PARTIAL，详见 docs/tasks/CI-OPT-01.md。

```text
GOV-20261102-001 治理文件草案 → 负责人审阅确认
    → 批准且限定后续性能诊断任务（候选 BIZ-PERF-03-A 续项）
    → 诊断完整性、结果等价、开销与最终源码工程回归验收
    → 负责人选定一个证据充分的瓶颈
    → 单热点等价优化与整链对照（另立任务书）
    → 合格资源上的正式容量/性能验收（单独授权）
    → 受控部署与现场验收（单独授权）
```

| 阶段 | 状态 | 必须满足的前置条件 | 退出标准 |
| --- | --- | --- | --- |
| G0 整体审阅与治理基准 | REVIEW_PENDING（本轮） | 同步 master、工作区与实际代码/CI/证据核对 | 五文档一致、负责人审阅批准；不提交推送直至新授权 |
| P0 全链路诊断候选收口 | R1 方案已批准；16ef3062 工程回归 PASS，R1/父阶段仍 PARTIAL | G0 确认，负责人明确续项范围与隔离环境；先审查已实现部分与缺口 | trace/SQL/FETCH 边界可信、结果全等、异常/取消/重试不变、至少三对有效对照且开销≤3%、最终源码完整回归；未覆盖项有经批准的处理结论 |
| P1 单热点优化 | PENDING_APPROVAL | P0 有可复核整链证据，瓶颈/输入/预算/回滚预注册 | 同资源同输入交错对照，保留原样本；全部正确性与整链保留门槛通过；失败则撤回 |
| P2 正式容量/性能验收 | DEFERRED | 合格独立资源、代表性数据、批准的正式协议及前置安全证明 | 沿用原百万行、1/3/12 月、各至少三轮及整链≥30%等对应合同；不能自动替换为新阈值 |
| P3 部署与现场验证 | PENDING_APPROVAL | 精确源码工程验证及相应容量/安全验收、独立操作授权 | 环境、迁移、运行、取消/失败/恢复证据及可执行回滚；以现场结果判定 |
| F 后续产品能力增量 | BACKLOG | 当前主线收口，负责人明确优先级；复用 R01–R07 | 每项单独 PRD/设计/验收，不按聊天临时扩展 |

R1 当前接续顺序：先审阅 Windows OFF 0xC0000005 原生异常只读定位方案（根因 UNKNOWN），
OFF 基线可重复后恢复有效 OFF/ON 配对，再进行三对额外开销中位数 ≤3% 验证。
16ef3062 的 workflow success 不代表其中 skipped 的性能 Job 已执行；
本轮 DOC-CLOSEOUT 仅同步证据，以上后续执行需独立批准，不进入 B 阶段。

P2 的 ≥30% 是既有正式性能合同，不是诊断 P0 的提速目标；P0 不承诺提速。
现有轻量单测或小合成任务不能宣布 P2 完成。R01–R07 的业务能力可使用并不推定所有
正式性能合同已通过，也不授权本轮启动这些模块。

## 5. 暂缓功能及原因

- 新因子、策略权重、选股规则、热点扩展：无本轮授权，先解决既有历史数据链路问题。
- 新版 Agent 自主写库、调参、下单或触发计算：超出只读研究边界，需独立安全与产品决策。
- 实盘券商接入、资金自动执行：不在本轮及当前批准范围，不能从模拟交易自然扩展。
- 大规模架构重写、微服务拆分或 Redis/Celery/Kafka：缺必要性和批准，不能替代实测定位。
- 新高成本 A4/G1/Publication 实验和百万行重算：资源与独立许可未完成，不能靠普通 CI 触发。

任何调序须追加[决策](DECISION_LOG.md)，更新状态与对应任务；不得由新会话重建另一条主线。
