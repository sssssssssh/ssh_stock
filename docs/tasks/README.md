<a id="storage-retention-warmup-reuse-01-current"></a>

# 当前任务入口：STORAGE-RETENTION-01 与 WARMUP-REUSE-01 完成并通过 4/4 CI 全绿

唯一任务：**STORAGE-WARMUP-01**。当前子任务 **STORAGE-RETENTION-AND-WARMUP-REUSE-CLOSEOUT**。验收报告：[阶段 1+2 验收报告](../acceptance/STORAGE_RETENTION_AND_WARMUP_REUSE_01.md#storage-retention-warmup-reuse-01-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#storage-retention-warmup-reuse-01-current)，决策记录：[DECISION_LOG](../../DECISION_LOG.md#dec-20261226-storage-retention-warmup-reuse)。

最终代码与 CI 验收基线 SHA `9a1a5fb450b8639e4baa0f6c30c19330f33716e8`（阶段 1 `0059_publication_row_retention` 迁移 + 终态暂存清理 + PG17 调优 `92926e53`；阶段 2 fail-closed 预热复用 `f2adc9e4` / `9a1a5fb4`；R1 `v11` 合同接续，历史合同原字节不变，全部 11 项生产默认开关保持 `False`）取得四条 GitHub Actions CI `attempt 1 SUCCESS`（Main `51802914493` `9,409 passed / 1 skipped / 90.21%`、A4-1 `51802914516`、A4-2 `51802914580`、Publication V1.3 `51802914693`）。本地 `stock_db_local` 已回收 `83.9 GB`（`90 GB → 6.13 GB`），增量补算预热暂存写放大已从源头消除（PG17 7 表零差异等价）。

下一步：在本地升级后的 Docker 环境中验证日常增量补算表现，并逐步将开发重心回归选股策略、因子研究、回测与前端产品能力。`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V11 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor10-part1-part2-current"></a>

# 当前任务入口：FACTOR-10（Part 1 + Part 2）常规热点优化入库并通过 4/4 CI 全绿

唯一任务：**BIZ-PERF-FACTOR-10**。当前子任务 **BIZ-PERF-FACTOR-10-PART1-PART2-CLOSEOUT**。验收报告：[FACTOR-10 验收报告](../acceptance/BIZ_PERF_FACTOR_10_PART1_PART2.md#factor10-part1-part2-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor10-part1-part2-current)，决策记录：[DECISION_LOG](../../DECISION_LOG.md#dec-20261225-factor10-part1-part2)。

代码与 CI 验收基线 SHA `03727fe8ccd694e167f30f6260e0e21d364e691a`（含 Part 1 `a31e905e` `factors/engine.py` 28 处 `groupby.transform(lambda)` 向量化、Part 2 `2341b250` `calculation_frame.py` 元组直建 DataFrame 及锚点修复 `03727fe8`；全部 11 项优化/诊断开关默认保持 `False`，历史合同原字节不变）取得四条 GitHub Actions CI `attempt 1 SUCCESS`（Main `51631959050` `9,398 passed / 1 skipped / 90.21%`、A4-1 `51631959084`、A4-2 `51631959108`、Publication V1.3 `51631959272`）。隔离 PG17 80 股常规三臂对照实测端到端 **`46.9361 s → 29.6427 s`（`-36.84%`）**、`factors_compute` **`-66.10%`**、`gc_gen2` `-1.30 s`、10/10 表业务输出 100% 等价。

下一步由负责人决定：（1）只读核查本地业务环境配置与历史发布超时，评估分步验证 F03+F04+F08（含 FACTOR-10）开关；或（2）继续 `FACTOR-10` Part 3 拆解剩余常规热点（剩余 GC gen2 / `raw_prereq` / `stock_factor_daily.store`）。`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V10 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor09-closeout-01-current"></a>

# 当前任务入口：FACTOR-09 工程与可靠性收口完成（4/4 CI 全绿），待启动下一阶段

唯一任务：**BIZ-PERF-FACTOR-09**。当前子任务 **BIZ-PERF-FACTOR-09-CLOSEOUT-01**。验收报告：[FACTOR-09 收口验收](../acceptance/BIZ_PERF_FACTOR_09_CLOSEOUT.md#factor09-closeout-01-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor09-closeout-01-current)，决策记录：[DECISION_LOG](../../DECISION_LOG.md#dec-20261224-factor09-closeout)。

最终代码基线 SHA `d163a78221c2fcb0b06f4e04b41deef1a01c34bc`（主体提交 `b1922ec6` + 诊断时钟隔离修复 `d163a782`；R1 `v10` 接续，历史合同原字节不变，全部 11 项优化/诊断开关默认 `False`）取得四条 GitHub Actions CI `attempt 1 SUCCESS`（Main `51584162177`、A4-1 `51584162525`、A4-2 `51584162189`、Publication V1.3 `51584162342`）。已完成取消防阻塞、原子发布精确归因、`data_publication` 强类型/`int4`/`int8` 范围/载荷/SQL `CASE` 短路键校验加固及本地 Docker 编排入库；停止 `FETCH-01` 实体查找分支继续深挖（常规 80 股 `-1.49%`、尖峰 `-46.38%`）。

下一步由负责人确认启动：（1）F03/F04/F08 现场配置核验与历史 4 次发布超时归因；或（2）立项 `FACTOR-10` 攻克常规场景 TOP 瓶颈（`raw_prerequisites.query` 批量化、Python GC gen2、`factors.compute.compute`）。`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V10 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor08-r1-review-fix-01-current"></a>

# 当前任务入口：FACTOR-08-R1 独立审阅整改（P0-1/P0-2/P1）完成，待复审

唯一任务：**BIZ-PERF-FACTOR-08**。当前子任务 **BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01**。任务：[FACTOR-08-R1 独立审阅整改](BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01.md)，R1 验收：[FACTOR-08-R1 验收报告](../acceptance/BIZ_PERF_FACTOR_08_R1_REVIEW_FIX.md#factor08-r1-review-fix-01-result)，F08 验收含 P1 勘误：[FACTOR-08 验收报告](../acceptance/BIZ_PERF_FACTOR_08_RECALCULATION_LATENCY.md#factor08-recalculation-latency-01-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor08-r1-review-fix-01-current)。

R1 代码修复 SHA `f9c78234a29e2d64fd2b76d318ddcc521b46cc3f`（合同 `v26`/`AST v16`，`R1 v9` 与全部历史合同原字节不变，生产默认开关全 `False`）完成三项独立审阅整改：P0-1 修复 `factor02_runner.py:build_plan()` 按模式分派 `factor08_business_sources_verified`（宿主机 `680 passed`，洁净 `f9c78234` 真实 `repository_facts()` 全通过）；P0-2 修复 `factors/engine.py:_max_drawdown60_output_only()` 非有限值 `+inf`/`-inf`/`NaN` `np.isfinite(window).all()` 边界（锁定 App 镜像 `pandas 3.0.5 / numpy 2.3.3` `42 passed`，`check_exact=True`）；P1 只读复算 Wave `c4b47157` 撤回共享 PG 累计 CPU `+21.82%` 并明确共享 PG `memory.peak` 不可独立判定。未启动新 12-Arm 实验，完整保留 FACTOR-08 既有 12/12 成果（Small `-17.70%`、Medium `-23.50%`）。

官方定级 **`FACTOR08_R1_REVIEW_FIX_READY / NO_NEW_WAVE / INDEPENDENT_REVIEW_PENDING`**，生产默认开关全部保持 `False`，用户现场状态 `UNKNOWN`。下一步交 ChatGPT 独立复审，不自动开启生产开关或启动百万行实验。`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor08-recalculation-latency-01-current"></a>

# 当前任务入口：FACTOR-08 因子计算与完整补算提速 12/12 五层全通过，待独立审阅

唯一任务：**BIZ-PERF-FACTOR-08**。当前子任务 **BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01**。任务：[因子计算与完整补算提速](BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01.md)，验收：[FACTOR-08 验收报告](../acceptance/BIZ_PERF_FACTOR_08_RECALCULATION_LATENCY.md#factor08-recalculation-latency-01-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor08-recalculation-latency-01-current)。

Wave 执行 SHA `e36880a6de0c3d9e498e412fdf079018364815d5` 与隔离修复 SHA `b69dbb00632ce5448b152a3b7650495338fbbcfe`（`backend/` 零字节差异，`v25`/`AST v15`/`r1 v9`，生产默认全 `False`）通过单开关 `recalculation_latency_optimization_enabled`（`EXECUTION_SCHEMA_V4`）交付 B1/B2/B3 最小优化集合。正式 12-Arm `factor08-compare` Wave **`c4b47157-a198-428b-b663-f77112af7db5`** 一次达成 **12/12 COMPLETE**，五层门禁全部 PASS：Small E2E **`32.065s → 26.390s`（-17.70%）**、Medium E2E **`105.252s → 80.513s`（-23.50%，净省 24.739s）**、Medium `engine.factors.compute` **`-23.33%`**、`factor.total` **`-7.82%`**，12/12 金融等价与安全退出全确认；同步交付 F03/F04 启用核验卡（用户现场状态 `UNKNOWN`）。

官方定级 **`FACTOR08_RECALCULATION_LATENCY_REVIEW_READY / WAVE_12_OF_12_PASS / SITE_PENDING`**，生产默认保持 `False`。下一步交 ChatGPT 独立审阅，不自动开启生产开关或启动百万行实验。`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor07-r2-candidate-exact-lookup-01-current"></a>

# 当前任务入口：FACTOR-07-R2 候选等值查询 `B1` 实测回退停机（生产默认 `False`），待独立审阅

唯一任务：**BIZ-PERF-FACTOR-07-R2**。当前子任务 **BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01**。任务：[候选等值查询优化与正式性能验证](BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01.md)，验收：[FACTOR-07-R2 验收报告](../acceptance/BIZ_PERF_FACTOR_07_R2_CANDIDATE_EXACT_LOOKUP.md#factor07-r2-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor07-r2-candidate-exact-lookup-01-current)。

代码执行 SHA `6c73e6ebc8f8e28fde6e3013386497d19970f9b1`（`v24`/`AST v14`/`r1 v8`，4/4 CI `attempt 1 SUCCESS`，Main `49584023950` **`9308 passed, 1 skipped, 0 failed`**，覆盖率 **`90.04%`**）完成 P0 四项遗留整改（自动门禁、`R3` 勘误、`ExitCode=137` 根因、`PROJECT_STATUS.md` 归档至 `48.02 KiB`）与 `B1_BOUND_JSONB_ARRAY_SAOP` 接入。正式单变量 Wave **`9e4259d6-be6d-43c0-b917-af1aa7062254`** 完成 7/12 Arms 后于 Arm 8 前检因 `host_ram_free = 9.56 GiB < 11.0 GiB` 安全触发 `F02_RESOURCE_DEFERRED` 关闭（0 替代 Wave，7/7 金融等价与退出安全全确认），实测证实新表缺统计下 PG17 走 `idx_publication_row_entity` + `O(N × 500)` CPU 过滤致 Small `+78.53%`（`33.929→60.571s`）、Medium Arm 7 ON `250.256s`（`trade_status 122.37s`）。

官方定级 **`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`**，生产默认开关保持 `False`。下一步交 ChatGPT 独立审阅，建议 **FACTOR-08** 转向 `trend.total`/`opportunity.total` 计算热点（不自动启动 FACTOR-08）。`FACTOR-08=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7/V8 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor07-candidate-lookup-index-bound-fix-01-current"></a>

# 当前任务入口：FACTOR-07 第一阶段 PG17 `RowCompareExpr` 实测证伪并安全停机（零代码修改），待独立审阅

唯一任务：**BIZ-PERF-FACTOR-07**。当前子任务 **BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01**。任务：[PG17 候选查询 `RowCompareExpr` 索引上下界专项验证](BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01.md)，验收：[FACTOR-07 第一阶段验收报告](../acceptance/BIZ_PERF_FACTOR_07_CANDIDATE_LOOKUP_INDEX_BOUND_FIX.md#factor07-stage1-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor07-candidate-lookup-index-bound-fix-01-current)。

起点基线 `095a30ad6c4923ef816bac0b65b8e9057d9cb4c0`（工作区 `CLEAN`）。在隔离 PG17.12 对 OFF / V11 / `RowCompareExpr` 完成 22 组场景 `EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)` 与行级等价实测：`RowCompareExpr` 虽达成 22/22 输出一致、全场景选用 `pk_data_publication_row` 与 0 临时溢写，但 PG17 B-tree 对双侧 `ROW(table_name, row_key) >= ... AND <= ...` 未以上界 `<=` 终止扫描，导致非单调 miss 仍扫尽该表叶页（R1/R2/R3 47K 耗时 `6,241–6,397 ms` / `270k–527k` hits、9K `1,135.75 ms`、分块锯齿 `2.96→183.57 ms`），未通过第一阶段门禁 #3/#4。

严格遵守停止门禁：定级 **`STAGE1_SQL_VERIFICATION_FAILED_STOP`**，**0 行业务代码修改**，无迁移、无 12 轮性能实验、生产默认开关全部保持 `False`，并同步补齐 FACTOR-06 文档诊断样本与正式实验的临时文件统计口径区分。下一步交 ChatGPT 独立审阅后决策（如按 `row_key` 序分批或 OFF 三列等值 + 单语句 `enable_hashjoin=off`）。`FACTOR-08=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor06-pg-query-optimization-01-current"></a>

# 当前任务入口：FACTOR-06 PG17 临时溢写消除 -99.64%，12/12 单变量实测收口（局部达标、E2E 未达目标），待独立审阅

唯一任务：**BIZ-PERF-FACTOR-06**。当前子任务 **BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01**。任务：[PG 查询归因、临时溢写治理与候选查询优化](BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01.md)，验收：[FACTOR-06 验收记录](../acceptance/BIZ_PERF_FACTOR_06_PG_QUERY_OPTIMIZATION.md#factor06-pg-query-optimization-01-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor06-pg-query-optimization-01-current)。

业务代码提交 SHA `7c91221680f50ba153c8c80235b934bc5041facd`（仅改 3 个 `backend/` 文件，新增默认 `False` 开关 `publication_candidate_lookup_optimization_enabled`、`EXECUTION_SCHEMA_V3` 持久化及 `_lookup_batch()` 门控 `V11` SQL）与正式执行 SHA `afcc2fcfc3ac3bdbc545c0d3744f7f4c1f478129`（修复 `checkout_snapshot` 9p 30s 启动超时，业务零改动；合同 `v24`/`AST v14`/`r1 v7`，历史合同原字节不变）均获四条 GitHub Actions CI `attempt 1 SUCCESS`（Main `48599422471` **`9300 passed, 1 skipped, 0 failed`**，覆盖率恢复至 **`90.03%`**）。

严格单变量正式配对 Wave **`540fecc3-cc8d-4f96-a65a-6f7d9c383820`**（固定 `source_verify=ON`、`factor_cpu=ON`、`factor_input_reuse=OFF`、其余开关 `OFF`，固定 `work_mem=4MB`，仅切换 `publication_candidate_lookup_optimization_enabled`）完整达成 **12/12 COMPLETE**，金融输出与 F02/F03/F04/F05 100% 字节一致，12/12 安全退出全确认：PG17 临时文件溢写大幅消除（Medium **`-99.64%` / `4,761.18 → 17.25 MiB`**、Small **`-97.49%`**），`trade_status`/`trend` lookup 降 **`-78.11%` / `-82.71%`**；但 `V11` 分列范围条件在非 `row_key` 序分块写入的 `factor.total`/`opportunity.total` 上因 B-tree 上界退化为 `Filter` 产生 `+4.09s / +1.98s` 锯齿抵消，导致汇总 `candidate.lookup` `+1.23%` 与 E2E `-0.15% / -0.09%` 未达 `-30% / -5% / -10%` 门禁。

官方定级 **`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`**，生产默认开关保持 `False`（不建议生产开启当前版）。下一步交 ChatGPT 独立审阅，建议 **FACTOR-07** 以 PostgreSQL 原生组合 `RowCompareExpr` `(c.table_name, c.row_key) >= ... AND <= ...` 补齐 B-tree 上界停止键，彻底解锁 `candidate.lookup` 与 Medium E2E 收益（不自动启动 FACTOR-07）。`FACTOR-07=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor05-input-reuse-01-current"></a>

# 当前任务入口：FACTOR-05 因子输入复用 12/12 单变量实测收口（局部达标、整体未达目标），待独立审阅

唯一任务：**BIZ-PERF-FACTOR-05**。当前子任务 **BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01**。任务：[因子输入数据复用单变量验证](BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01.md)，验收：[FACTOR-05 验收记录](../acceptance/BIZ_PERF_FACTOR_05_INPUT_REUSE.md#factor05-input-reuse-01-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor05-input-reuse-01-current)。

候选代码 SHA `4fe2731a4be67ab80a9747faa31a9777c904f398`（`backend/`/`config/`/`migrations/` 零改动，生产默认开关全部 `False`；合同 `v22`/`AST v12`/`r1 v6`，历史合同原字节不变）完成 `factor_input_reuse_enabled` 全链路审计与 `factor05-compare` 最小适配；四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`（Main `48497405424` **`9222 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**）。

严格单变量正式配对 Wave **`1afa2889-7c15-475c-9334-6121df5268e1`**（固定 `source_verify=ON`、`factor_cpu=ON`，仅切换 `factor_input_reuse_enabled`）一次达成 **12/12 COMPLETE**，金融输出与 F04/F03/F02 100% 字节一致，12/12 退出安全全确认：第一层 `read.factors.*` 降 **-77.67%（Small）/ -83.23%（Medium）**（SQL 行数降 86.2%–87.3%，缓存峰值仅 1.49 / 4.52 MiB）达标；但 `FactorInputWindow._verify()`（14/16 次扩张窗口 `to_jsonb` SHA256 校验，耗时 `3.319s / 11.854s`）100% 抵消读取收益并推高 PG CPU `+26%–31%`，导致第二层端到端仅 **+2.49%（Small）/ -0.93%（Medium）**，未达 `-5%` 目标。另通过 `pg_stat_database` 首次发现 Medium 单轮存在 **`6.30–6.80 GiB`（1,849–1,867 文件）PG17 临时磁盘溢写**，与 `candidate.lookup`（`16.86–17.05s`）强相关。

官方定级 **`LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`**，当前不建议生产启用 `factor_input_reuse_enabled`。下一步交 ChatGPT 独立审阅，建议 FACTOR-06 优先进入数据库/临时溢写与 `candidate.lookup` 专项诊断优化（不自动启动 FACTOR-06）。`FACTOR-06=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor04-cpu-optimization-01-current"></a>

# 当前任务入口：FACTOR-04 因子引擎 CPU 优化 12/12 单变量配对达标，待独立审阅

唯一任务：**BIZ-PERF-FACTOR-04**。当前子任务 **BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01**。任务：[因子引擎 CPU 优化专项与 12 轮配对验证](BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01.md)，验收：[FACTOR-04 验收记录](../acceptance/BIZ_PERF_FACTOR_04_CPU_OPTIMIZATION.md#factor04-cpu-optimization-01-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor04-cpu-optimization-01-current)。

候选代码 SHA `23dcf985b1054ed1d402710d4c6905d2df45d3d2`（相比冻结业务 `4f78d020` 仅 3 个 `backend/` 文件有改动，生产默认开关全部 `False`；合同 `v21`/`AST v11`/`r1 v6`，历史合同原字节不变）完成 FACTOR-03 三项遗留问题整改（B1 源码并发安全 7 场景加固、B2 ExecutionPolicy `v1`/`v2` 开关持久化、B3 `48333405236` #1 CI 失败原始取证）与监督器退出 `SIGKILL 137` 时序修复；四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`（Main `48473730351` **`9216 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**）。

严格单变量正式配对 Wave **`099b90ad-d09f-444b-87d9-4728cea79f41`**（固定 `source_verify_optimization_enabled=true`，仅切换 `factor_cpu_optimization_enabled` `false` vs `true`）完整达成 **12/12 COMPLETE（`FACTOR04_CPU_OPTIMIZATION_REVIEW_READY`）**：Small E2E **`47.587s → 31.971s`（-32.81%）**、`engine.factors.compute` **`20.061s → 4.503s`（-77.55%）**；Medium E2E **`154.401s → 106.687s`（-30.90%）**、`engine.factors.compute` **`69.075s → 14.746s`（-78.65%）**；零内存膨胀（Medium `-0.04%`）；12/12 金融输出与 FACTOR-03 `e07b67ff` 及 FACTOR-02 `181fb70d` 100% 字节一致，12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM。

下一步交 ChatGPT 独立审阅（不自动启动 FACTOR-05 或百万行级实验）。`FACTOR-05=NOT_STARTED`、`PERFORMANCE_OPEN`（长期百万行 -30% 目标）、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor03-source-verify-optimization-01-current"></a>

# 当前任务入口：FACTOR-03 重复源码检查优化 12/12 配对达标，待独立审阅

唯一任务：**BIZ-PERF-FACTOR-03**。当前子任务 **BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01**。任务：[重复源码检查归因、优化与 12 轮配对验证](BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01.md)，验收：[FACTOR-03 验收记录](../acceptance/BIZ_PERF_FACTOR_03_SOURCE_VERIFY.md#factor03-source-verify-optimization-01-result)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor03-source-verify-optimization-01-current)。

候选代码 SHA `256963ce3a0d0c6fca2193c1330898e2a7190a89`（仅变更 3 个允许的 `backend/` 文件，`source_verify_optimization_enabled = False` 默认关闭；合同 `v19`/`AST v9`/`r1 v5`，历史合同原字节不变）完成排空截止时间边界修复、微基准与进程内源码检查归因及方向 A+B 安全优化；四条 GitHub Actions CI 全部 SUCCESS（Main `48333405236` `9157 passed, 1 skipped, 0 failed, 0 errors`，覆盖率 `90.06%`）。

正式配对 Wave **`e07b67ff-7994-48cc-9ba0-affd3f60f889`** 达成 **12/12 COMPLETE（`FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY`）**：Small E2E **`110.773s → 46.571s`（-57.96%）**、Medium E2E **`225.002s → 152.603s`（-32.18%）**，`verify_source` `-92.63% / -93.01%`，因子前置 `-95.60% / -95.65%`；12/12 金融输出与 FACTOR-02 基线 `181fb70d` 100% 字节一致，业务/控制 SQL 零变化，12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM。

下一步交 ChatGPT 独立审阅（不自动启动 FACTOR-04 或百万行级实验）。`PERFORMANCE_OPEN`（长期百万行 -30% 目标）、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor02-baseline-pass-9-of-9-current"></a>

# 当前任务入口：FACTOR-02 9/9 正式基线验收通过，待独立审阅进入 FACTOR-03

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01**。任务：[退出会话排空修复与 9/9 基线验收](BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01.md)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor02-baseline-pass-9-of-9-current)。

代码 SHA `a77541eab728914a676ea55a1d364d9d328258c3` 完成 P0 数据库退出有界会话排空、P1-a 30s 迟到建库截止边界与 P1-b Lease 撤销对称身份校验（`v18`/`AST v8`，9 模块 208 函数），定向 540 passed、治理/历史/R6 383 passed、隔离 PG17 集成 4/4 passed，四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`。

正式 Baseline Wave **`181fb70d-be64-48e5-9a25-e10b91305125`** 完整达成 **9/9 COMPLETE（`FACTOR02_BASELINE_PASS_9_OF_9`）**：Smoke 中位 **`84.080s`**、Small 中位 **`112.902s`**、Medium 中位 **`233.793s`**，9/9 组内及跨三轮 Wave 输出 100% 字节一致，9/9 排空/删库/Lease 撤销全部 CONFIRMED、0 `.pending`、0 OOM。

下一步交 ChatGPT 独立审阅，通过后正式立项启动 **FACTOR-03 业务性能优化**（本轮未启动）。`PERFORMANCE_OPEN`（长期百万行 -30% 目标）、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false` 保持。

## 历史任务与接续原文（非当前指针）

<a id="factor02-lease-identity-db-create-race-fix-01-current"></a>

# 当前任务入口：Lease 身份与建库竞态修复通过，Baseline 完成 6/9 待审

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01**。任务：[Lease身份与建库竞态修复](BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01.md)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor02-lease-identity-db-create-race-fix-01-current)。

执行 SHA `b3894a1dee585e5d4f60493aca8aa345b1b9afca` 完成 Lease 跨 `run_id`/身份保护与 6 状态有限建库等待修复（`v17`/`AST v7`，9 模块 206 函数），定向 FACTOR-02 524 passed、治理 383 passed，四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`。

洁净执行 SHA 上唯一正式 Baseline Wave `1d040694-bce5-44f2-af27-74454bea8f66` 取得 **6/9 有效正式样本**：Smoke 3/3 中位 `84.437s`、Small 3/3 中位 `112.517s`（组内及跨 Wave 6 项输出摘要 100% 字节等价）；全程 7 Arm 252 次续租 0 `.pending` 残留、7/7 `REVOKED CONFIRMED`、0 `F02_DATABASE_CREATION_UNCONFIRMED`。Arm 7（Medium-1）业务全部完成（`238.078s`、`SUCCESS`/`PUBLISHED`/`CONFIRMED`），但退出清理因 PG17 `autovacuum` 导致 `sessions = 1` 触发 `F02_DATABASE_FACTS` 安全中止，Arm 8–9 `NOT_STARTED`。

当前分级 **`FACTOR02_FIX_PASS_PARTIAL_BASELINE`**。下一步交 ChatGPT 独立审阅，另立最小任务修复 `cleanup()` 退出瞬态 `sessions = 1` 竞争并完成完整 9/9 基线后再进入 `FACTOR-03`。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`、`PERFORMANCE_OPEN`。

## 历史任务与接续原文（非当前指针）

<a id="factor02-lease-fix-baseline-resume-01-current"></a>

# 当前任务入口：Lease 修复已实测通过，建库竞态阻塞 9/9 待审

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01**。任务：[Lease修复与基线恢复](BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01.md)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor02-lease-fix-baseline-resume-01-current)。

执行 SHA `71d71d25d44d1d852645d98bbf2f35f6aa61bb0d` 完成 Lease `.pending` 清理、Windows 瞬态共享冲突有界重试及 `monitor_arm()` 独立撤销/主失败保护，`v16`/`AST v6`、509 项定向测试与四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`；历史 Wave `03879378` 第 8 臂首次残留原因仍为 `ROOT_CAUSE_UNCONFIRMED`。

洁净执行 SHA 上唯一一次 `factor02_runner baseline`（Wave `dccf18a1-3425-4a6a-a460-fb52b8e887ba`）在 Arm 1 实测确认 Lease 连续续租、0 `.pending` 残留、`REVOKED` 确认与主失败保留均 PASS；但 Supervisor 5 秒轮询恰巧落入正常 75ms `CREATE DATABASE` 窗口，触发既有的 `F02_DATABASE_CREATION_UNCONFIRMED`（`scripts/factor02_supervisor.py:529-533`，已离线复现）并安全中止，本轮正式样本 0/9（Arm 2–9 `NOT_STARTED`，未补轮或热修）。历史有效参考基线仍为 Wave `03879378` 的 7/9，跨 Wave 等价性 `NOT_AVAILABLE`。

当前分级 **`FACTOR02_BASELINE_HOLD`**。下一步交 ChatGPT 独立审阅，再另立最小工程任务修复 `F02_DATABASE_CREATION_UNCONFIRMED` 建库窗口竞态后补齐 9/9 正式基线，完成后才进入 `FACTOR-03`。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`、`PERFORMANCE_OPEN`。历史容器/卷/证据及本轮 Wave 现场完整保留；文档提交与执行 SHA 分别验收。

## 历史任务与接续原文（非当前指针）

<a id="factor02-baseline-01-current"></a>

# 当前任务入口：正式九轮基线部分完成

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-BASELINE-01**。任务：[正式基线](BIZ-PERF-FACTOR-02-BASELINE-01.md)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor02-baseline-01-current)。

固定测试7cbe1c8bfb5dd3e7ff8128cb3e22227a06a15d59（9039/0/1、90.04%、四CI SUCCESS）；退出前代码及工作区始终不变。唯一新Wave03879378-f654-40dd-aaac-faa1ad5033ae，有效7/9：Smoke3/3中位87.792秒，Small3/3中位119.479秒，Medium1/3单次250.858秒、无正式三轮中位。7轮SUCCESS/PUBLISHED、事务/输出/退出通过，两个完整规模输出一致。

第8臂FileExistsError / F02_APP_MONITOR_FAILED、Lease pending残留/撤销UNCONFIRMED；首次残留根因UNCONFIRMED。App8/PG实际停止且Wave封闭；无第8臂业务、无第9臂，无重试/补轮/替代Wave。现为PARTIAL_BASELINE / REVIEW_PENDING；先独立审阅，再另行工程整改及明确测量安排，不启动FACTOR-03。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。前轮Smoke失败/成功及所有历史资源和证据保留；原Owner凭证不恢复，技术Lease和资源保护不能解除。后续文档提交与实际测试SHA分别验收。

## 历史任务与接续原文（非当前指针）

<a id="factor02-smoke-retest-current"></a>
<a id="factor02-execution-auth-simplification-current"></a>

# 当前任务入口：真实Smoke复验

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-SMOKE-RETEST-01**。任务：[真实Smoke复验](BIZ-PERF-FACTOR-02-SMOKE-RETEST-01.md)，当前事实：[PROJECT_STATUS](../../PROJECT_STATUS.md#factor02-smoke-retest-current)。

原efaa2ca工程9021 passed、0 failed、0 errors、1原有skip、90.04%，四条CI成功，仅归于原SHA。本轮两次独立Smoke：第一次业务成功但监督器退出采样竞争，原UNCONFIRMED封闭保留；最小修复和18项回归后，第二次完整SUCCESS/PUBLISHED、事务/输出/OID/退出核验通过。实际根任务83.093秒，非正式样本；v15/AST v5接续，旧合同保留。当前提交阶段FINAL_SHA_CI_PENDING_AT_COMMIT，最终工程CI与回执按Git HEAD核对，不以父SHA替代。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。正式基线NOT_MEASURED、0/9。下一步完成本轮工程验收并交独立审阅，再明确安排正式九轮Baseline；不自动启动，不进入FACTOR-03。重复Owner凭证已取消，技术身份、隔离、运行锁、Lease、ResourceGuard及原预算保持；历史资源/证据保留。


<a id="factor02-execution-auth-simplification-snapshot"></a>

# 当前唯一任务与接续

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01**；任务书见[BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01](BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01.md)，进度见[PROJECT_STATUS](../../PROJECT_STATUS.md#factor02-execution-auth-simplification-current)。

最近完成：fc164e1f工程整改，9001 passed/0 failed/1原有skip、90.04%、四条CI成功。最近阻塞：独立Smoke DIAGNOSTIC_AUTHORIZATION_HOLD；本任务取消重复负责人凭证，技术门禁继续有效。本轮统一执行入口、异常报告及交接文档已完成整改；真实Smoke失败及修复见下，最终提交CI待验收。下一项是本轮独立审阅；以后正式九轮Baseline仍需负责人明确下达任务，不自动执行FACTOR-03。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；NOT_MEASURED、正式0/9。新Agent先读[交接说明](../NEW_AGENT_HANDOFF.md)及[环境恢复](../DEVELOPMENT_ENVIRONMENT_SETUP.md)，不依赖旧聊天或临时目录。

本轮真实Smoke：Wave b5be8145-fa8f-4dd8-9f1d-ec3a99c777d7，PG17_READY/APP_READY/ResourceGuard/实际源码与PG身份准入通过，10股票/6650 Raw行、真实业务根任务启动1次。监督器将PG17 JSON中的OID字符串与执行器整数比较，误判F02_DATABASE_IDENTITY并取消Job；最终Job CANCELLED、Publication未产生、事务UNCONFIRMED、SAFE_EXIT CONFIRMED、资源和证据保留。对仅本轮新PG的限定只读诊断确认物理身份相同、原OID为str、cast bigint为int且匹配；不涉及历史23个容器。两处SQL改为显式bigint，原身份相等检查不放宽，真实不同OID仍拒绝。旧函数RED 1失败/1通过、当前GREEN 2通过。

当前结论 **HANDOFF_READY_SMOKE_HOLD**（本轮最终CI尚待实际执行）。只读类型核验不冒充修复后完整Smoke；失败Wave不重开，未创建替代PG或复用封闭Wave，App-2/App-3未使用。新资源PG1/App1/卷1均停止保留，正式样本仍0/9。下一步先独立审阅本轮整改与CI，再明确安排修复后Smoke的资源接续；不自动启动Baseline或FACTOR-03。



<a id="factor02-app-full-admission-fix-02-current"></a>

# 当前任务入口：App完整准入整改

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-APP-FULL-ADMISSION-FIX-02**；检查点 **CP-D / DIAGNOSTIC_AUTHORIZATION_HOLD / SOURCE_FIXED / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING**。

第三次正式执行基线24b8bdc76b9c1bc02b02ecfaa89b0c917a4bb6e0四条CI均SUCCESS、8972 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%，仅属于该基线。上一轮仓库外委托部署成功，原20+新增18项授权安全测试通过；历史部署超时未准确复现，根因仍UNCONFIRMED，原10秒限制保持。该Wave 16e42bfe-b412-4e0b-b6fc-501fefcb8606实际调用Launcher一次，PG及初始ResourceGuard通过、ADMITTED曾签发；App随后ValueError退出1，后续cgroup采样CONTAINER_NOT_RUNNING不是底层根因。业务根任务0次、有效正式样本0/9，Wave已消费封闭；App是否实际接受Lease仍无证据，不能从签发反推接受。

本轮确认独立的确定性缺陷：运行时verify_checkout已固定core.autocrlf=true，但业务测量器后续dirty/status重复检查未采用同一口径，CRLF工作树在模拟Linux配置下被误判修改。相同Git夹具RED/GREEN保留真实内容变化及untracked拒绝；修复这两处参数，不跳过洁净检查。第三次实际ValueError的具体语句仍UNCONFIRMED，不将离线反例冒充历史Docker根因。

安全报告覆盖真实main及同源码__main__代码对象、身份/凭据、Lease等待和验证、PG/数据库/迁移、种数、配置和root-start边界；固定阶段/相对模块/可信函数/行号/最后完成阶段，不导出异常原文、traceback、SQL参数或秘密。首个失败阶段不被清理覆盖，原失败状态/排他写入/Lease撤销/业务事务不变。v1–v12及ASTv1/v2原件保持；[v13来源](../acceptance/factor02_measurement_sources_v13.json)和[v3保护](../acceptance/factor02_safety_ast_contract_v3.json)绑定当前合法修改，固定历史基准24b8bdc76，8模块193函数、181历史节点不变，execution_authorized=false。

三个源码授权入口关闭为None，三次旧正式Wave均拒绝。现有工具只有正式Wave/policy身份及Lease机制，没有严格隔离的诊断运行身份/Lease入口；直接复用正式Supervisor或修改常量签发诊断Lease会越过本任务执行边界。因此本轮真实独立PG/App/Smoke为NOT_RUN / DIAGNOSTIC_AUTHORIZATION_HOLD，未创建诊断资源，7200秒资源预算未启动。最小独立准入方案随外置回执提交审阅，尚未实现或激活；没有伪造授权/Lease，没有恢复旧资源或启动第四次正式Wave。

本次工程结果由最终SHA外置回执绑定；提交时CI_PENDING_AT_COMMIT，不继承基线结果、不为追填自身SHA重复提交。原8973去重节点与原断言保留，当前AST验证先逐函数检查v3全部193节点，再验证原v2历史层，违规修改负例仍覆盖当前全部函数；历史激活测试仅使用限定离线夹具，不能激活真实入口。

PERFORMANCE_BASELINE=NOT_MEASURED；正式样本0/9。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。停止全量归档及Native开发决定保持，不进入FACTOR-03。下一步先独立审阅整改和诊断准入方案；获得合法独立授权并实际通过一次完整Smoke、Publication、事务与退出后，才考虑第四次正式Wave。

范围见[当前任务](BIZ-PERF-FACTOR-02-APP-FULL-ADMISSION-FIX-02.md)。

提交前实际验证：455项FACTOR-02定向及699项治理/历史冻结/R6合同通过，0失败/错误/跳过，保留1条原有record_property警告。另一次业务测试收集因宿主缺loguru中断，原日志保留，不安装依赖；业务回归、完整pytest与Ruff使用最终SHA正常CI验收，当前均不预填通过。

## 历史任务与接续原文（LIVE-BASELINE-WAVE-03原文保留）

<a id="factor02-live-baseline-wave-03-current"></a>

# FACTOR-02第三次合成Wave当前入口

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-03**；阶段A / CP-C / SOURCE_ACTIVATED / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_ACTIVATION_REVIEW_PENDING。

ChatGPT已确认APP_STARTUP_FIX_INDEPENDENT_REVIEW_PASS。已审阅基线91acc701273c9cb6b32bd078263ca7a2857ba8ea的Main [47863845289](https://github.com/sssssssssh/ssh_stock/actions/runs/47863845289)、A4-1 [47863845332](https://github.com/sssssssssh/ssh_stock/actions/runs/47863845332)、A4-2 [47863845320](https://github.com/sssssssssh/ssh_stock/actions/runs/47863845320)、Publication [47863845442](https://github.com/sssssssssh/ssh_stock/actions/runs/47863845442)均attempt1 SUCCESS；8966 passed、0 failed、0 errors、1原有skipped、覆盖率90.04%，181项定向/81项治理、Main test 63/63步骤及聚合通过仅属于该基线，不归于本次激活提交。

唯一新Wave **16e42bfe-b412-4e0b-b6fc-501fefcb8606**；固定策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c内容未变。仅接续APPROVED_WAVE_ID、仓库同级动态APPROVED_SCOPE_PATH及APPROVED_POLICY_SHA256；[v12来源](../acceptance/factor02_measurement_sources_v12.json)绑定本次七项源码，v11在固定91acc701历史提交验证。v1–v11、ASTv1/v2原字节及全部8模块187安全函数保持，不重算历史函数摘要；静态execution_authorized=false，APPROVED_IMAGE_ALLOWLIST=None。原30秒共享Git预算、core.autocrlf、330秒退出、PG正式就绪、collect、ResourceGuard及Lease保护保持；冻结业务源码不变。

两个旧正式Wave均已消费封闭，不恢复、补轮或重新授权。新Wave批准/运行/主备/私有目录尚不存在；Docker只读清单查询返回失败，当前容器/卷身份未能实时复核，不能据此称资源为0；阶段B须重新核验Engine和完整历史清单。本阶段无资源创建或启停，无正式Launcher调用、无批准部署、无8小时候选，业务根任务0、有效样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。

本次最终SHA完整pytest、Ruff、原8967去重节点保留、四条CI及保护结果由外置阶段A回执绑定，提交时如实PENDING_AT_COMMIT，不重跑基线CI，不为回填自身SHA重复提交。阶段A完成即停止交ChatGPT独立审阅；通过并获负责人对具体新Wave、最终SHA及固定范围明确聊天批准后，才进行阶段B新鲜现场、最终候选、委托部署和唯一一次正式Launcher。阶段B不逐臂重复申请，但任何必要失败立即停止，不补轮。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。停止全量历史归档及Native继续开发的决定保持。因子计算性能尚未验收，不进入FACTOR-03；合成9/9也不代表百万行/1、3、12月配对整链中位数改善30%或生产许可。

范围见[当前任务](BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-03.md)。

提交前验证：187项标准库定向通过（原181保留、新增6）；FACTOR-02离线pytest 239通过；治理/历史冻结81通过，保留原警告及全部负例。8模块187函数与91acc701 AST逐项相同，1723份非修改tracked文件及425份上轮证据原字节匹配，路径/语法/diff检查通过。宿主无Ruff且Docker当前不可访问，不安装依赖或创建检查容器；Ruff与完整pytest由本次新SHA既有CI完成，当前仍PENDING。初次治理误用无conftest入口及unittest收集pytest函数为0的结果保留，已按原fixture/安全插件和正确pytest入口验证，不修改测试规避。

## 历史任务与接续原文（APP-STARTUP-CI-FIX-01原文保留）

<a id="factor02-app-startup-ci-fix-01-current"></a>

# FACTOR-02跨平台安全合同当前接续

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-APP-STARTUP-CI-FIX-01**；CP-D / CI_HOLD_REMEDIATION / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING。

[当前任务](BIZ-PERF-FACTOR-02-APP-STARTUP-CI-FIX-01.md)仅修正未验收v2的历史Git对象绑定及测试。5bb4505a原Main唯一失败来自Windows CRLF原字节哈希与Linux LF Git对象不同；实际8955 passed/1 failed/0 errors/1原有skipped、90.04%，其余三条CI成功。原App启动RED/GREEN已经完成，但不是正式CP-D通过。

固定历史提交88716b013fd17f3cfd25524bbb11da1d24e67d6a的原ASTv1 Git对象SHA256为d6cb9d0a950a6ec5d87b13ac270fcbdea2480d77f44246955d0524a7e1ddc3f0；当前HEAD同对象须原字节相同，工作区只允许CRLF转LF。新增LF/CRLF正例和内容篡改/缺失/Git失败超时/错误哈希负例；旧171项及187函数保护保留。历史v1–v11、ASTv1、正式源码、工作流、依赖和原证据不改，不新增v12。最终定向/完整pytest/Ruff和同SHA四条CI由外部执行回执绑定，CI失败停止，不重跑。

旧两Wave封闭，三个授权入口None。新增本地Docker资源0、Launcher0、业务根任务0、有效样本0/9，PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。完成后仅独立审阅，下一正式Wave另行批准，不启动FACTOR-03。

提交前验证：181项标准库定向测试通过（原171项保留、新增10项）；81项治理/历史冻结测试通过，无失败/错误/跳过。语法、diff、路径与689文件保护检查通过，v11来源保持；本次最终SHA完整pytest及Ruff/四条CI仍PENDING，不引用旧结果代替。

## 历史任务与接续原文（APP-STARTUP-FIX-01原文保留）

<a id="factor02-app-startup-fix-01-current"></a>

# FACTOR-02 App启动修复当前接续

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-APP-STARTUP-FIX-01**；CP-D / STARTUP_FIX_GREEN_DIAGNOSTIC_ONLY / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING。

[当前任务](BIZ-PERF-FACTOR-02-APP-STARTUP-FIX-01.md)只修复实际App检出校验问题及安全失败证据，使用已获批的有限隔离诊断，不启动正式Launcher或性能实验。旧Wave已消费封闭、0业务/0样本，负责人委托部署成功的治理决定已追加；真实只读凭证、原安全检查及历史证据保留。

原Git status的5秒超时和容器缺失宿主core.autocrlf口径已实际复现；最小修复保留全部Git完整性要求，在原绝对截止和退出预留内使用共享30秒启动校验，不增加总体/业务预算。安全回执显式白名单加代码对象来源，不导出异常原文或秘密。实际GREEN检出12.15秒通过并到达10.09秒无Lease等待后正确拒绝；该诊断不授予ADMITTED、数据库或完整CP-D资格。171项标准库定向测试通过；最终SHA完整pytest/Ruff和四条CI待实际验收。

[v11来源](../acceptance/factor02_measurement_sources_v11.json)及[v2保护](../acceptance/factor02_safety_ast_contract_v2.json)保留全部历史合同，仅列明5个改动函数和1个新增函数，181个原函数不变、8模块/187函数均保护。策略/Wave/批准源码入口均关闭，不激活新Wave。PERFORMANCE_BASELINE=NOT_MEASURED；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。交付后交独立审阅，不恢复旧Wave、不进入FACTOR-03。

---

定向扩大验证还发现repository_facts内同型5秒Git状态扫描，已按相同有界/规范化规则接续其函数及git子函数；字段和拒绝条件保持。Linux扩大回归第二次受原64MiB临时文件系统ENOSPC阻塞，原日志保留，不把该次运行标为通过，不扩大tmpfs或跳过测试；完整工程结果以最终SHA CI为准。

## 历史任务与接续原文（PATH-AST-HARDENING原文保留）

<a id="factor02-path-ast-hardening-current"></a>

# FACTOR-02授权路径治理与安全AST覆盖整改接续

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **FACTOR-02-CP-C-PATH-AST-HARDENING-01**；CP-C / SOURCE_FIXED / TARGETED_PASS / CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING。

[当前任务](FACTOR-02-CP-C-PATH-AST-HARDENING-01.md)仅修复授权路径硬编码及安全AST覆盖4/8模块缺口。批准路径按模块所在仓库计算、固定Wave文件名，无CLI/env覆盖；8模块/186函数保护与正式清单一致，所有逐函数违规变更及遗漏模块均拒绝。v1–v9历史身份保留、v10承接当前路径源码，不修改业务算法和原安全函数。146项标准库定向测试通过；完整pytest/Ruff和四条工程CI结果待最终SHA实际执行，不将基线f5b8974f的8923 passed/90.04%归于新提交。实际SHA和CI结论由执行回执绑定。

旧候选保留但不可续期/复用；没有新正式批准、Launcher调用、性能容器/卷或用户数据库访问；Wave仍未消费，PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。交付后停止等待独立审阅，不自动恢复CP-C或启动CP-D/FACTOR-03。

---

## 历史任务与接续原文（LIVE-BASELINE-WAVE-02原文保留）

<a id="factor02-live-baseline-wave-02-current"></a>

# FACTOR-02第二次正式合成基线：源码激活，等待最终SHA工程验收及独立运行批准

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02**；检查点 **CP-B / SOURCE_ACTIVATED / CI_PENDING / FINAL_SHA_REVIEW_PENDING / OWNER_SCOPE_NOT_DEPLOYED / WAVE_NOT_CONSUMED**。

负责人于2026-12-07确认PG_READINESS_FIX_REVIEW_PASS，接受两个固定本地镜像完整构建、依赖供应链及Registry来源未完整核验的限定风险，仅用于隔离合成baseline；批准策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c继续使用。ae162902d000099a2ff34a02099462f31fd13825四条CI均attempt 1 SUCCESS：Main [47655729704](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729704)、A4-1 [47655729648](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729648)、A4-2 [47655729608](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729608)、Publication [47655729617](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729617)。8920 passed/0 failed/0 errors/1原有skip、90.04%、3163.84秒、63项Main test步骤及聚合146121904911通过仅属于ae162902；本轮新SHA CI=PENDING_AT_COMMIT，真实最终结果由执行回执绑定，不追填自身SHA重复提交。

唯一新Wave **d12a4e4f-974b-4ba8-8eb1-abb64bc1f743**，已核验未消费、无相关历史资源/批准文件及三个最终目录。仅激活APPROVED_POLICY_SHA256、APPROVED_WAVE_ID、APPROVED_SCOPE_PATH，并以v9固定来源合同接续；v1-v8原manifest及原Git对象保持，v8继续验证ae162902。静态sidecar保持OFFLINE_INTEGRITY_ONLY、execution_authorized=false、APPROVED_IMAGE_ALLOWLIST=None。原已验证PG正式PID 1/TCP/控制SQL、60秒子预算、5秒单Docker、330秒退出预留、诊断、主备持久化、Lease及ResourceGuard函数不改，安全函数AST须与ae162902一致。此前真实PG就绪4.140秒、总体6.906秒的冷启动通过不代表本轮完整collect或性能准入。

138项标准库定向unittest通过，0失败/错误/跳过；原135项全部保留，新增3项覆盖ae162902关闭历史、旧Wave在批准读取前拒绝及全部安全函数AST不变。18份历史冻结文件LF/CRLF、当前入口及链接/锚点检查通过。唯一获批Ruff容器实际0.16.4全目录无缓存PASS，6.578/180秒，两类VHDX观测增长0，退出0并停止保留；无新PG/卷/镜像/网络，不启动历史资源。这些是提交前验证，不代替新最终SHA的完整pytest及工程CI。

原Wave f129cd9d-a474-42b8-9f35-1e25a6052583已消费封闭、CP-D失败、PG1/卷1/App0、0业务/0样本，原批准、预算、资源及证据保留；PG启动竞争STRONGLY_SUPPORTED，原唯一精确根因仍UNCONFIRMED，不回填历史成功、不恢复、不补轮。停止全量历史归档与Native开发的既有决定保持。

下一步依次为本轮最终执行SHA四条完整CI、ChatGPT独立审阅、新鲜CP-C及负责人对具体scope/摘要/确切期限的独立确认部署。三个入口激活不替代正式批准；正式期限仅在即将实际启动时确定，≤8小时，调用前实际剩余窗口≥28200秒。仅一个新PG17/一个独占卷/最多九个串行App，同时≤2容器，无新镜像/网络、原九臂及28800秒预算；最多一次正式Launcher调用。三处最终Wave目录由Launcher排他创建，当前不预建、不部署批准文件、不调用Launcher。任一必需CI失败停止，不重跑。

FORMAL_LAUNCHER_INVOCATIONS=0；WAVE_AUTHORIZATION_CONSUMED=NO；OWNER_SCOPE_DEPLOYMENT=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。原始证据仍LOCAL_ONLY，不公开批准、执行身份、凭据或物理磁盘唯一标识。

范围见[正式任务书](BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02.md)，固定当前来源见[v9合同](../acceptance/factor02_measurement_sources_v9.json)。

---

## 历史任务与接续原文（PG-READINESS-FIX-01原文保留；旧CI_PENDING不再是当前执行指针）

<a id="factor02-pg-readiness-fix-01-current"></a>
<a id="factor02-live-baseline-wave-01-current"></a>

# FACTOR-02：PG正式就绪及Launcher安全诊断整改，等待新SHA工程验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-PG-READINESS-FIX-01**；检查点 **SOURCE_FIXED / COLD_START_PASS / CI_PENDING / INDEPENDENT_REVIEW_PENDING / FORMAL_AUTHORIZATION_CLOSED**。

基准555bfeab244326e70d2e33d9976be4c2e6ac6733的Main [47539349561](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349561)、A4-1 [47539349565](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349565)、A4-2 [47539349580](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349580)、Publication [47539349681](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349681)均attempt 1 SUCCESS；8905 passed/0 failed/0 errors/1原有skip、覆盖率90.04%仅属于该SHA。本轮新提交CI=PENDING_AT_COMMIT，最终SHA及四条实际结果由执行回执绑定，不追填自身SHA或自动重跑CI。

原正式Wave f129cd9d-a474-42b8-9f35-1e25a6052583实际CP-C通过、CP-D失败，Launcher调用1次，PG1/卷1/App0、业务根任务0、有效样本0/9。原批准具体scope由负责人聊天确认并授权Codex代部署，不伪称负责人亲自独立部署。Wave已消费且封闭、退出CONFIRMED，原只读批准文件、期限、主备及私有证据和资源保留，不恢复或补跑。

只读原PG日志确认临时初始化服务、控制库暂不存在、临时服务关闭及最终服务就绪；STARTUP_RACE=STRONGLY_SUPPORTED，原唯一精确异常语句仍UNCONFIRMED。固定镜像实际entrypoint确认临时服务禁用TCP、最终exec postgres。新Host.ready先验证同一运行容器/PID/启动身份、PID 1正式postgres可执行文件及容器内127.0.0.1 TCP，再沿用原安全控制SQL核验PG17、marker、system_identifier、全部原配置及精确数据库允许集。只有固定WAIT可继续；未知异常、Docker失败、身份或SQL失败立即关闭。就绪子预算min(开始+60秒, 原Wave截止-330秒)，单Docker默认最长5秒；取消、原绝对截止、330秒退出及业务预算不变。

Launcher复用已有固定阶段、safe_failure及Docker安全诊断，保留首个具体错误、操作/角色/返回码/字节数/哈希分类；退出错误独立记录。首次失败和结束使用单调时钟快照，未知时钟UNCONFIRMED。新增上下文在正常及异常出口恢复，原输出Guard/主备持久化不变。

两项旧实际函数RED均复现；135项标准库定向unittest通过，0失败/错误/跳过（不是宿主pytest）。唯一真实诊断PG冷启动PASS：实际Host.ready 4.140秒、总体6.906/600秒，至少330秒退出预留保持；实际通过时间晚于最终服务就绪，配置和数据库允许集全部核验。该次未重现历史失败，不将一次成功描述为原故障唯一根因已修复。新PG/卷及唯一独立Ruff容器均停止保留；Ruff0.16.4全目录无缓存PASS，总66.953/180秒，两类VHDX增长0。无新镜像/网络、无宿主依赖、无正式App或业务执行。

APPROVED_POLICY_SHA256、APPROVED_WAVE_ID、APPROVED_SCOPE_PATH均关闭为None；CANDIDATE_POLICY不改，不绑定新正式Wave。来源以[v8固定来源合同](../acceptance/factor02_measurement_sources_v8.json)接续，v1-v7历史manifest、固定身份及真实Git对象保持；v7继续验证555bfeab，v8仅OFFLINE_INTEGRITY_ONLY，execution_authorized=false。原37份执行回执、7份Wave索引证据及14停止容器/12卷、stash/backup ref和pytest缓存保留。原始证据仍LOCAL_ONLY，不声称已跨电脑归档。

FORMAL_WAVE_AUTHORIZATION=CLOSED；本轮FORMAL_LAUNCHER_INVOCATIONS=0；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅本轮新SHA四条完整工程CI及ChatGPT独立审阅。任何必要CI失败即停，不自动重跑或扩大整改；通过后仍需另行明确批准唯一新Wave，不能将冷启动验证当成正式CP-D完整准入或性能验收。范围见[正式任务书](BIZ-PERF-FACTOR-02-PG-READINESS-FIX-01.md)。

---

## 历史任务与接续原文（LIVE-BASELINE-WAVE-01原文保留）

# FACTOR-02正式合成基线：策略已激活，最终执行SHA待工程验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01**；检查点 **CP-B / SOURCE_ACTIVATED / CI_PENDING / FINAL_SHA_REVIEW_PENDING / NEW_WAVE_NOT_STARTED**。

57abe299342345a65585ea91ef7cd9b48f712969的Main [47485263149](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263149)、A4-1 [47485263175](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263175)、A4-2 [47485263314](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263314)、Publication [47485263150](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263150)均attempt 2 SUCCESS，ChatGPT独立审阅REVIEW_PASS。完整pytest8903 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2791.82秒；Main test全部63步骤和最终聚合145715406967通过。安全JUnit SHA256为4fafabc725dd235fc221d457567df28fa3c7c87d7e9c0821201410bee9343c03。以上结果仅属于57abe299；attempt 1失败及历史偶发故障的UNCONFIRMED根因保留，不追溯改判。本轮激活后新SHA CI=PENDING_AT_COMMIT，最终SHA和四条真实结果由执行回执绑定，不额外提交追填自身SHA。

负责人于2026-12-05明确接受固定镜像完整历史构建、依赖供应链和Registry manifest未完全核验，以及Windows正式业务挂载权限与完整collect待真实准入的限定风险；批准仅FACTOR02_SYNTHETIC_BASELINE_9的源码策略激活和v7来源接续。固定App449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696、PG40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536已重新读取本地ID与linux/amd64，不能等同于完整供应链认证；不拉取、构建或替换镜像。Artifact15935962641五处凭据样式均精确对应外部目标拒绝测试的合成夹具，未保存原始ZIP或输出真实凭据。

APPROVED_POLICY_SHA256固定14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c；APPROVED_WAVE_ID固定f129cd9d-a474-42b8-9f35-1e25a6052583，APPROVED_SCOPE_PATH绑定任务书指定的独立只读负责人批准入口。CANDIDATE_POLICY原内容不改。来源以[v7固定合同](../acceptance/factor02_measurement_sources_v7.json)接续，v1-v6原manifest、原哈希及对应Git blob保留；v6继续核验57abe299，v7仅OFFLINE_INTEGRITY_ONLY，静态sidecar不授运行权。

120项标准库unittest通过，无失败/错误/跳过（不是宿主pytest）；保留原118项并增加激活后缺失独立批准记录仍拒绝及逐源码篡改拒绝验证。旧关闭负例显式隔离None条件，不弱化可写、篡改、链接、身份及权限拒绝。负责人另批唯一最小Ruff容器，实际0.16.4全目录无缓存PASS，7.204/180秒，两类VHDX增长0，容器退出保留；无新PG/卷/镜像/网络，不启动历史容器。

正式新Wave尚未创建/消费；一次Launcher调用上限、原9臂和8小时预算保持。先完成新SHA四条完整CI及独立审阅，再核验新鲜现场，由负责人独立批准并部署只读scope及明确不超过8小时的期限。Codex不自行批准或部署信任根，不预建三个最终Wave目录，不签发ADMITTED或调用正式Launcher。资源与路径、真实collect、Windows挂载、PG17物理身份、ResourceGuard、Lease和事务/发布/输出等价性仍须运行现场实际通过。范围见[正式任务书](BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01.md)。

原12停止容器/11卷、1718 tracked基线、441项既有证据索引、原波次11份及上一阶段70份证据、stash/backup ref和pytest缓存已复核保留；本轮仅增加获批Ruff容器。冻结backend/config/migrations、RSS、原Guard阈值、Lease和CI保持。原始证据仍LOCAL_ONLY，不声称已跨电脑归档。旧Wave封闭、不重置原预算；停止全量历史归档及Native开发的既有决定保持。

OWNER_POLICY_APPROVAL=APPROVED_LIMITED_SYNTHETIC；FINAL_SHA_ENGINEERING_CI=PENDING_AT_COMMIT；OWNER_SCOPE_DEPLOYMENT=PENDING；WAVE_AUTHORIZATION=NOT_CONSUMED；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅本轮最终执行SHA完整工程验收和独立审阅，随后才进入独立scope部署及CP-C/CP-D。任何必需CI失败即停，不擅自重跑或创建正式资源；该阶段不能用57abe299旧CI代替新执行SHA。

---

## 历史任务与接续原文（FIX-05原文保留）

<a id="cpd-final-admission-fix-05-current"></a>

# CP-D FIX-05：Supervisor备用持久化接续，工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-05**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准83dd3a588bc0953f45db52de5919989be77b159b：Main47475513778 attempt1 FAILURE，A4-147475513734、A4-247475513701、Publication47475513854均attempt1 SUCCESS。Main上游dependency-audit/workflow-contracts/lookup-diagnosis/test全部SUCCESS，test工程路由full/FULL_JOB_CHECKS_PASS；最终聚合Job145553171013失败，runner_id=0、steps=[]，日志不可得，独立审阅亦返回404 BlobNotFound。精确根因UNCONFIRMED，不能归因于平台、账单、Runner或源码。原8891 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、3218.30秒及安全JUnit SHA256 3a094fe58478572f8094fc6dac5b277b1d65450bc91c199da99a387dcabfb32b仅属于83dd3a5；旧Run不重跑或改判。

本轮实际源码RED确认：Supervisor默认写入器收到F02_OUTPUT_IDENTITY后只检查主目录，未进入备用；同场景Launcher可保存UNCONFIRMED，未观察到真实历史证据丢失。采用本次Launcher上下文中的显式结果写入器，Supervisor persist_result复用现有Host.write_output；不改变Lease/pending/replace写入路径，不重新设计目录所有权。主备分别验证既有所有权、批准路径、稳定身份、无链接、新鲜物理盘独立性及原截止。已知存储保护异常以有限统一映射分类，未知业务ValueError/程序异常原样失败关闭，不盲目降级或输出敏感原文。

初始准入的wave_closure只有主证据封闭确认才CONFIRMED；备用成功仍UNCONFIRMED，返回receipt_persistence区分PRIMARY_CONFIRMED/FALLBACK_CONFIRMED，完整原单轮诊断与身份保留。两个ContextVar在正常/异常退出恢复，不跨Wave继承。12项新增回归和合计118项标准库unittest通过，原目录、最终回执、Wave/arm截止及退出合同保持；不是宿主pytest或真实业务运行。

既有11容器全部停止且旧授权已消费，无适用的未提交源码快速Ruff路由；负责人本轮条件式授权生效，只新建1CPU/2GiB、network=none、UID/GID10001、只读根/源码、CapDropALL/NNP的固定镜像检查容器。实际Ruff0.16.4全目录无缓存PASS，总6.469/180秒、两类VHDX增长0，容器退出保留；无新PG/卷/镜像/网络、无宿主依赖安装或宿主Ruff/pytest。

当前源码以[v6固定合同](../acceptance/factor02_measurement_sources_v6.json)接续，v1-v5历史manifest和原Git blob保留；prepared_against_commit不是最终执行SHA，最终SHA及四条实际CI由执行回执绑定。本轮新提交CI=PENDING_AT_COMMIT，不预填成功或为回填自身SHA重复提交。范围见[FIX-05任务书](BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-05.md)。

原FIX-04的45份、此前361份证据及原波次11份另行核验，原11停止容器/11卷、stash、backup ref和pytest缓存保留。冻结backend/config/migrations、RSS、ResourceGuard、Lease安全边界和时间阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，不重置预算。CI工作流与聚合脚本不改。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；ARM_DEADLINE_BINDING=PASS_OFFLINE；FINAL_RECEIPT_STATUS=PASS_OFFLINE；AUTHORIZED_PATH_BINDING=PASS_OFFLINE；HISTORICAL_DIRECTORY_WRITE_BOUNDARY=PASS_OFFLINE；LAUNCHER_FALLBACK_PERSISTENCE=PASS_OFFLINE；SUPERVISOR_FALLBACK_PERSISTENCE=PASS_OFFLINE。FORMAL_LAUNCHER=PASS_OFFLINE，工程CI仍待验证；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；FORMAL_PERFORMANCE_ADMISSION=HOLD；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅最终SHA四条完整工程CI及独立审阅；如仅无步骤/无日志聚合失败，保留实际证据并申请仅失败聚合Job的最小重跑，未经批准不执行。拟议LIVE-BASELINE-WAVE-01仍须镜像风险/策略、新Wave和独立批准记录。三个源码批准开关均None，不创建拟运行目录或批准文件，不签发ADMITTED或启动性能波次；完整镜像构建/依赖/Registry来源及Windows真实挂载/权限/collect限制保留。

---

## 历史任务与接续原文（FIX-04原文保留）

<a id="cpd-final-admission-fix-04-current"></a>

# CP-D FIX-04：历史证据写入边界及独立备用持久化整改

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-04**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准3b69b5e08a986d3afe93e4896fbe3c6bcbf1894c的Main47465733289、A4-1 Run47465733309、A4-2 Run47465733282、Publication47465733307均attempt1 FAILURE，原结果保留。8874 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2529.87秒仅属于该SHA；四条均有新增测试B023，Main后续Compose、原子发布、前端及浏览器未执行，不能据此解除工程HOLD。原安全JUnit SHA256为907b4360916def30552b6a7b2184656186d5d8258ad868461ba56c62ae416111。

本轮实际Launcher/Host离线RED确认：存储准入拒绝后仍尝试两份失败持久化；主目录检查失败也确实提前阻断备用持久化。测试未污染历史文件。现按每次调用及每个主/备/私有目录分别记录排他创建成功后的规范路径、device/inode；创建结果未知不登记，重入清空旧所有权，写入前后独立复核。任一历史根已存在时，在任何目录创建和写入之前拒绝。部分创建仅允许已取得且身份不变的目录保存必要失败证据，未知或替换目录保留且拒绝写入，不收养旧标记。

主目录和备用目录独立校验；有效备用还须新鲜物理磁盘独立性、当前所有权、路径及截止时间全部通过。失败分类使用固定白名单，备用只能保存UNCONFIRMED，不能替代主证据COMPLETE。监督器持久化入口复用本次Host检查，覆盖claim/sample、Lease/pending/replace及失败结果；未改变Lease身份、等待、续期或资源门槛。私有合成凭据和identity写入同样受保护。Wave/arm绝对截止、330秒退出预留、10秒共享采样及5秒单Docker采样均不变；不重复arm、停止或成功清理。

B023以定义时绑定drift修复，两个原场景均保留。负责人批准一个固定镜像的隔离Ruff容器，实际Ruff0.16.4与锁定版本一致；旧源码B023实际RED。首扫另发现导入格式I001，最小格式修正后，在同一个本轮容器和原180秒预算内再次检查，全目录无缓存Ruff通过；未增资源或重置计时。总97.978秒，正常工作小于120秒，保留至少60秒退出空间，VHDX逻辑/实际分配增长均0，容器退出并保留。宿主未运行第三方Ruff或pytest、未安装依赖。

当前固定源码以[v5合同](../acceptance/factor02_measurement_sources_v5.json)接续，v1/v2/v3/v4及历史Git blob身份保留；准备基准不是最终执行SHA，实际最终SHA与同SHA工程结果由执行回执记录。范围见[FIX-04任务书](BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-04.md)。本轮源码/离线合同、主备异常、目录生命周期及历史冻结验证结果见本轮回执；当前提交四条完整CI=PENDING_AT_COMMIT，不预填新SHA成功，不为回填自身SHA另造提交。

原361份受保护证据、10个历史停止容器/11卷、stash、backup ref及pytest缓存保留。仅本轮一个Ruff容器获准新建；无新PG、卷、镜像或网络。冻结backend/config/migrations、RSS和ResourceGuard阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，预算不重置。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；ARM_DEADLINE_BINDING=PASS_OFFLINE；FINAL_RECEIPT_STATUS=PASS_OFFLINE；AUTHORIZED_PATH_BINDING=PASS_OFFLINE；HISTORICAL_DIRECTORY_WRITE_BOUNDARY=PASS_OFFLINE；FALLBACK_PERSISTENCE=PASS_OFFLINE。FORMAL_LAUNCHER仅为离线整改结论，工程CI及独立审阅仍待完成；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LAUNCHER_RUNTIME_VERIFIED=NO；FORMAL_PERFORMANCE_ADMISSION=HOLD；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅最终SHA四条完整工程CI及ChatGPT独立审阅。全部通过后才进入拟议BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01负责人批准阶段。策略、Wave和独立批准记录开关均None；不创建拟申请目录、不签发真实ADMITTED、不消费历史授权。镜像完整构建链、依赖来源、Registry manifest仍未完全核验，Windows真实挂载/权限及首次完整collect尚未实测。

---

## 历史任务与接续原文（FIX-03原文保留）

<a id="cpd-final-admission-fix-03-current"></a>

# CP-D正式启动器FIX-03：离线整改通过，当前工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-03**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

上一基准2a19d9567b1a06e9232a2d849c586e65ad80100c的Main47383960680、A4-147383960682、A4-247383960731、Publication47383960877均attempt1 FAILURE；8858 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2796.16秒只属于该旧SHA。四条失败均为运行合同夹具218/225两行E501，后续Compose/原子发布/前端/浏览器工程步骤未执行，原结论仍HOLD。原始安全JUnit SHA256为963b8fb0c903afe3cac89d4a5f01139dccdb9f19c14c0f83e1bd4e1e1254dc6a。

本轮真实Launcher离线RED复现失败退出截止None、最终备用UNCONFIRMED却返回COMPLETE、未批准C盘主证据路径被接受。修复两行格式后整份22项运行合同模块AST等同原版；Wave截止上下文保留到全部异常保护结束，每arm开始前一次确定单调起点/截止及epoch截止，创建耗时不在monitor重计，正常工作预留原330秒退出预算，超限退出未证实则UNCONFIRMED。最终主证据必须返回完整匹配结果并读回，备用及未知结果不升级COMPLETE；保留真实完成arm且不重复停止、清库或补轮。

正式授权增加独立部署的只读批准范围记录，入口路径由受控源码指定而非普通配置。摘要绑定实际Harness SHA、策略、业务、Wave、有效期、资源预算、五个规范化路径、VHDX稳定身份及物理磁盘身份；先验范围与新鲜物理检查分开。批准记录在激活源码最终SHA产生后独立部署，避免自身SHA循环，实际HEAD精确校验仍保留。父目录必须预先明确准备，启动器不自动创建父目录或回退C盘。APPROVED_POLICY_SHA256=None、APPROVED_WAVE_ID=None、APPROVED_SCOPE_PATH=None，真实运行默认拒绝。

89项标准库unittest通过（原73项+新增16项），两个原失败函数体探针通过，均不是宿主pytest或真实Docker证明。当前新SHA四条完整工程CI=PENDING_AT_COMMIT，实际最终SHA、Run、步骤与结果记录于本轮执行回执；不提前宣称通过，不追填自身SHA重复触发CI。当前来源以[v4固定合同](../acceptance/factor02_measurement_sources_v4.json)接续，v1/v2/v3从原Git blob验证且原manifest不改。范围见[FIX-03任务书](BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-03.md)。

原FIX-02的37、FIX-01的39、B阶段174及上一CP-D54份证据哈希保持；原10停止容器/11卷、stash、backup ref和pytest缓存保留。冻结backend/config/migrations、RSS及ResourceGuard阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，不重置预算。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；FORMAL_LAUNCHER=PASS_OFFLINE（仅离线）；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LAUNCHER_RUNTIME_VERIFIED=NO；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；FORMAL_PERFORMANCE_ADMISSION=HOLD。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅同SHA完整CI及ChatGPT独立审阅，随后才提交BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01批准申请。镜像完整构建/依赖来源及Registry manifest未完全验证；真实挂载/权限、首轮完整collect仍未实测。激活若产生新执行SHA，须其身份合同和实际工程验收后才能运行；本轮不申请即执行。

---

## 历史任务与接续原文（FIX-02原文保留）

<a id="cpd-final-admission-fix-02-current"></a>

# CP-D正式启动准备：FIX-02离线整改完成，工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-02**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准6a31756d1509767272011e5bc2ae2580fdfda563：Main47362915554 attempt1 FAILURE，8837 passed/2 failed/1原有skipped、覆盖率90.04%；A4-147362915570、A4-247362915564、Publication47362915568 SUCCESS。两个旧监督器夹具缺execution_expected，提前退出而未进入目标Docker及清理失败分支；标准库原函数体RED复现KeyError/AssertionError，真实身份及有效截止夹具GREEN，原断言保持。首次历史Docker失败根因不因此改判。

本轮在实际根任务会话/create/claim/dispatch前复核同一可信Lease；创建后失效走原取消API并保留FAILED证据。新增scripts/factor02_wave_launcher.py，完整九轮离线编排复用正式监督器与ResourceGuard，每轮独立Lease，输入输出漂移在DROP前拒绝。73项标准库离线测试通过；原239项pytest及全部工程检查由最终SHA正常CI执行，提交时PENDING，不预填成功或借用旧SHA结果。

候选策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c补齐App/PG命令、合成凭据RO注入、身份、挂载、网络及就绪合同；APPROVED_POLICY_SHA256=None、APPROVED_WAVE_ID=None，真实启动默认拒绝。镜像完整构建/依赖及远端manifest仍无法可信恢复，已准备仅限合成baseline的负责人风险决策申请。Windows实际挂载/权限与首次完整collect时序未实测。

原FIX-01的39、B阶段174及上一CP-D54份证据全量哈希保持；原10个停止容器/11卷、stash及backup ref保留。源码以v3独立固定合同接续，v1/v2历史保持；backend/config/migrations、RSS及ResourceGuard未改。详情和下一波申请见[整改及启动说明](../acceptance/BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_FIX_02.md)，范围见[当前任务书](BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-02.md)。

LAUNCHER_RUNTIME_VERIFIED=NO；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；READY_FOR_OWNER_AUTH=NO（待同SHA完整CI及独立审阅）。原始证据仍LOCAL_ONLY。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅同SHA四条CI及ChatGPT独立审阅；通过后申请BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01。新Wave/策略/资源/备用卷须独立批准，原波次封闭及预算不重置，本轮不启动性能实验。

---

## 历史任务与接续原文（FIX-01原文保留）

<a id="cpd-final-admission-fix-01-current"></a>

# CP-D正式入口身份绑定整改：离线通过，正式运行继续HOLD

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-01**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

上一正式基准25e01c806f591f2e84bb5b96a39466128b6724ab的Main47314664311、A4-147314664305、A4-247314664304、Publication47314664234均attempt1 SUCCESS；8817 passed、0 failed、1原有skipped、覆盖率90.04%仅属于该旧SHA。本轮新提交CI=PENDING_AT_COMMIT，实际最终SHA、Run及步骤结果由执行回执记录，不追填自身SHA重复提交。

正式main在首次verified_test_url之前读取独立只读执行身份，核验实际HEAD、干净源码、冻结业务及控制实例预期，再精确比较Wave/Run/Business/Harness/App/PG/镜像/策略/配置和原硬截止。全部续期、看门狗、建库前及业务根前复用同一不可变身份。旧三类错配的入口级RED确实到达首次连接替身；新入口负例连接/CREATE/业务dispatch均0。54项标准库离线测试通过（22项正式合同、原32项检查器）；离线夹具不是真实ADMITTED或正式运行证明。

新增版本受控的候选镜像运行合同，启动参数生成器、监督器及App绑定同一策略；APPROVED_POLICY_SHA256=None，普通配置不能批准镜像。镜像本地ID与linux/amd64已只读核对；RepoDigests仅为本地元数据观察，未核验远端Registry manifest。镜像构建来源及全部依赖版本不能由旧R4记录充分绑定，仍NOT_VERIFIED；OWNER_POLICY_APPROVAL=PENDING_REVIEW。原正式外部创建脚本未在已知波次目录找到，已提供最小启动适配函数和接续清单，历史B诊断启动器不冒充正式启动器；完整宿主编排接续仍待确认。

S/C仍同属NVMe Disk1，D为独立SATA Disk0；只读复核D剩余2112909459456 bytes。备用方案按新Wave分别配置主证据与独立D卷；本轮不创建D目录、不重新写入探针。原174份B证据和上一阶段54份证据全量哈希一致，当前10容器/11卷只读盘点；不启动、停止或删除任何资源。

正式源码通过独立v2固定来源合同接续，原三份旧pin及25e01c8历史验证保留。backend/config/migrations与4f78d020一致；RSS函数及ResourceGuard阈值不变。七份旧CP-D报告保留原历史HOLD。本轮细节见[整改结论](../acceptance/BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_FIX_01.md)，范围见[正式任务书](BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-01.md)，当前固定来源见[v2源码合同](../acceptance/factor02_measurement_sources_v2.json)。

EARLY_LEASE_BINDING=PASS_OFFLINE；FORMAL_IMAGE_POLICY=HOLD_PENDING_REVIEW；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LIVE_EXECUTOR_VERIFIED=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；PERFORMANCE_BASELINE=NOT_MEASURED；READY_FOR_OWNER_AUTH=NO。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅独立审阅新源码、镜像证据边界及启动器接续；完整CI成功也不授予运行资格。后续须负责人正式批准策略、新Wave、1PG/最多9个串行App、独立备用卷路径及原8小时预算后，才能进行新鲜资源准入及九臂baseline；本轮不执行。

---

## 历史任务与接续原文（本轮之前记录原样保留）

<a id="cpd-final-admission-result"></a>

# CP-D最终静态准入整改：HOLD，等待独立审阅

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01**；检查点 **CP-D / HOLD / OFFLINE_REVIEW_COMPLETE / WAVE_CLOSED**。

[完整审查及七份交付报告](../acceptance/BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_01/CPD_FINAL_ADMISSION_REVIEW.md)已形成。原五份B阶段治理补记与原回执补丁一致，连同正式任务书已在d88e45048c168a70d4579cf16eab4112a0417efb提交推送；下方旧“未提交”描述保留原时点。原始证据仍LOCAL_ONLY。6c7f3e23的8785/0/1、90.04%及四条成功CI仅属于该旧SHA。

独立物理备用卷候选通过：S与C同属NVMe，D属于另一SATA物理磁盘；D空闲2112909459456 bytes，唯一65-byte文件写入/读回/精确删除通过，未配置正式测量器。迁移链静态58 revisions、唯一head=0058_data_publication；未连接数据库、未运行迁移。固定镜像ID匹配linux/amd64，但正式启动配置/白名单批准缺失，镜像默认User/Healthcheck缺失不擅自判PASS。

真实业务提交→claim→execute_claimed_job→因子→候选→原子发布→完成链路已审阅；测量驱动直接调用真实Worker dispatch，不冒充永久Worker daemon已实测。现有Lease最早读取只检查Harness/App/PG身份格式，Harness精确比较在建库前才执行，未证明全部错误身份在首次DB连接前被拒绝。本轮不修改两份固定测量源码，故该正式路径缺口仍HOLD。

新增独立标准库检查器只做只读/离线证据比较，复用原ResourceGuard；不替代正式测量器，不签发Lease、不调用业务入口。32项unittest通过、0失败/错误/跳过，包括15类要求负例及边界/安全测试。正例仅RAM模拟，输出execution_authorized=false/runtime_verified=false。原R6、backend/config/migrations、历史manifest、工作流、阈值及测试断言未改。

新代码最终SHA的CI=PENDING_AT_COMMIT，实际Run/Attempt/步骤/结果由本轮最终执行回执补充，不追填自身SHA再提交。宿主未运行pytest；Ruff本地不可用，交同SHA正常CI执行，不安装依赖。B阶段输出偏差及本轮只读导航的非敏感错误输出均如实披露。

FULL_COLLECT_VERIFIED=NO；正式镜像权威、早期Lease绑定及新的真实运行证据尚缺。PERFORMANCE_BASELINE=NOT_MEASURED；有效样本0/9；业务根0；新Docker资源0；未恢复/创建波次；FACTOR-03=NOT_STARTED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。下一步仅ChatGPT独立审阅及最小准入补强裁决，未经新授权不执行性能实验。

---

## 历史任务与接续原文（以下归档前记录原文保留）

<a id="cpd-final-admission-current"></a>

# CP-D最终业务准入：静态整改进行中

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01**；检查点 **CP-D / HOLD / STATIC_REVIEW_IN_PROGRESS / WAVE_CLOSED**。

2026-12-04接续[本轮任务书](BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01.md)。执行前HEAD、origin/master、GitHub master均为6c7f3e2312992409d8842c3f8daed852206e9f78。五份既有治理补记与B阶段原回执的未提交补丁逐项一致，现纳入本次正式归档；下方“未提交”等文字保留其B阶段结束时的历史语境。

B阶段D0—D4诊断门禁通过，完整collect及正式业务准入仍未验证。8785 passed、0 failed、1原有skipped、覆盖率90.04%及四条成功CI仅属于6c7f3e23；本轮新提交CI=PENDING，不转移旧SHA结果。B阶段输出偏差及历史失败继续保留，原始证据仍LOCAL_ONLY。

本轮仅做独立物理备用卷、正式镜像白名单、合成数据库/迁移、执行者/Lease/collect静态审查及必要离线检查器；不签发ADMITTED Lease、不调用正式collect或业务入口、不创建或启停Docker资源。冻结业务4f78d020及RSS/测量器源码身份不改。

PERFORMANCE_BASELINE=NOT_MEASURED；有效性能样本0/9；业务根0；FACTOR-03=NOT_STARTED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。最终仅可READY_FOR_OWNER_AUTH或HOLD，均不构成性能实验授权。

---

## 历史任务与接续原文（以下B阶段记录原文保留）

<a id="rss-b-phase-result"></a>

# RSS B阶段实际结果：诊断门禁通过，输出偏差待独审

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / B_DIAGNOSTIC_GATES_PASS / OUTPUT_DEVIATION_PENDING_REVIEW / WAVE_CLOSED**。

已正式发布八份治理文档，GOVERNANCE_SHA=**6c7f3e2312992409d8842c3f8daed852206e9f78**，父提交afe15cf81b446d1fc0e23ae45ab4533d79d42be2。八份文档此前8/8独审REVIEW_PASS；CI-STABILITY-04=CLOSED，工程CI_HOLD=RELEASED。RSS修复提交仍为afe15cf8，正式测量器、业务源码、测试、依赖及阈值的Git身份均未因治理提交改变，冻结业务基准仍为4f78d02035c55c33bba5f46cbf16a154c1b2ff87。

新治理SHA四条自动CI均attempt1 SUCCESS：Main47278310535、A4-1 Run47278310511、A4-2 Run47278310577、Publication47278310518。Main实际full路由，**8785 passed、0 failed、1原有skipped，3936.76秒，覆盖率90.04%**；FACTOR-02 239/239、Worker40/40、PG17模块4/4通过，旧目标8.239秒。依赖、工作流合同、Ruff、Alembic current=heads=0058_data_publication、Compose、Worker/原子发布、前端/浏览器及ci-opt-01-ci聚合均实际SUCCESS。可选实验Job按原合同SKIPPED，未作为性能验收。安全JUnit SHA256=3d803a5f812ff6f9aba29529d70054d9220b0dd620ca73f7674b79ee6baee8dd。旧afe15cf8 attempt1失败与attempt2复验分别保留；历史PG17根因仍UNCONFIRMED，没有宣称已修复。

负责人已明确将未消费B授权延续至本治理SHA；新鲜D0实际PASS（13.953秒）：宿主可用13.218GiB、Docker15.450GiB/12CPU、Client/Server29.1.3，原8容器均停止、10卷及固定镜像身份保留。Git同步且CLEAN后才开始资源预算。B独立UUID=5c4ef05e-43c0-4409-bf40-c751c1076579；实际新增1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷，无新镜像/网络/端口/额外swap；独立claim已消费并封闭，未使用任何历史波次或预算。

**D1安全边界PASS；D2逐项真实资源探针PASS；D3恰好3轮完整序列PASS；D4两个Lease拒绝PASS。** 三轮耗时4.171/3.672/3.625秒，共享10秒截止未重置；最长命令2.188秒。正式sample_app_rss/parse_app_rss及固定top命令实际调用；三轮RSS均22491136 bytes，记录的top进程数1、KiB转换保持。双容器stats/cgroup、PG及App证据挂载df、PG17参数与控制身份均已验证。D2按真实逐项命令证据验收，D3另核验完整顺序和共享截止，没有额外增加完整采样轮次。

App sampled_memory_current_max_bytes=24616960、recorded_memory_peak_max_bytes=26902528；PG分别123473920、129957888。后者仅表示读取到的memory.peak最大值，不声称完整生命周期峰值无遗漏。宿主观测App启动返回至首次完整序列结束4.406秒，本诊断链小于原10秒等待；容器与宿主monotonic时基不同，不交叉相减，也不据此证明正式业务App的Lease时序。缺失Lease实际等待10.030秒后拒绝；身份完整且新鲜的REVOKED输入0.005秒内拒绝，未签发ADMITTED，业务入口调用0。

监督8次记录、无监督故障/OOM；正常诊断及退出39.422秒，含最终资源身份及证据为**130.781/1200秒**，剩余1069.219秒；预留至少200秒，实际安全退出1.485秒。VHDX逻辑/实际分配最大增长均0，证据低于64MiB。App→PG退出并复核：两者Exit0/PID0/Restart0/无OOM，新容器和独占卷保留；原8容器、10卷、历史证据、stash/backup ref均保全。

**B_STAGE=PASS（真实诊断范围）；OVERALL_RESULT=PARTIAL，待独立审阅本地处理输出偏差。** 准备输入的中文UTF-8授权JSON被旧启动器按GBK读取，预算/claim/资源创建前发生UnicodeDecodeError，工具输出曾出现不含凭据的原始回溯；原始回溯未保存。将本轮新输入改为等义ASCII JSON后继续，前后哈希及语义相等证明保留；该纠正不涉及Docker失败重试、预算重置或资源补建。后续输出捕获于内存，仅保存安全投影。另有本地准备/证据处理错误输出非敏感技术回溯或工具错误：包括差异核对、输入解码和证据处理的Python回溯及工具执行错误，均不涉及凭据或真实Docker stderr；完整处理事实见执行回执。不能把这些输出偏差隐藏成全流程无偏差。

**DIAGNOSTIC_SEQUENCE_VERIFIED=PASS；FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式业务镜像白名单、独立备用物理卷、业务数据库身份、真实业务执行者证据与完整ADMITTED准入未覆盖，故正式CP-D性能准入仍HOLD。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED，未开始新/旧性能波次或FACTOR-03。

本节是B结束后的五份治理补记，**未提交、未推送、未为追填自身SHA触发新CI**；上述CI只属于已发布治理SHA，不代表这五份新补记已执行pytest。当前HEAD/origin/master/GitHub master已同步，工作区因五份补记DIRTY，暂存区空、untracked为0；原始现场证据仍LOCAL_ONLY。仅运行原24项标准库离线检查（全mock、零真实Docker调用），未在宿主运行pytest/Ruff或安装依赖。下一步交ChatGPT独立审阅本轮证据、输出偏差和正式准入缺口；不自动执行后续实验。

[当前项目状态](../../PROJECT_STATUS.md#rss-b-phase-result) · [B现场结论](BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md#rss-b-phase-result) · [基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#rss-b-phase-result)

---

## 历史任务与接续原文（以下发布及准备记录原文保留）

<a id="rss-b-phase-current"></a>

# RSS B阶段：治理正式发布及真实采集链路验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / GOVERNANCE_PUBLICATION_PENDING / B_NOT_STARTED / WAVE_CLOSED**。

2026-12-04负责人任务书确认：**GOVERNANCE-CLOSEOUT-01=REVIEW_PASS；CI-STABILITY-04=CLOSED；ENGINEERING_CI_HOLD=RELEASED**。八份治理文档8/8已独立审阅，历史内容保全；本次按授权准备正常提交和推送这八份文档，非治理源码、测试、依赖及安全阈值保持原身份。

发布前正式基准为 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2**。该SHA的Main47061952107 attempt2及三条辅助CI通过；8785 passed、0 failed、1原有skipped、90.04%仅属于该SHA。**新治理提交CI=PENDING，尚无新提交实际结果，不预填新SHA或将旧CI归属新SHA。** 历史attempt1失败保留，历史PG17根因UNCONFIRMED；RSS实际故障根因CONFIRMED、正式修复PASS。

下一执行步骤为本B阶段G1治理发布→G2新SHA四条工程CI→核对新SHA授权适用范围→新鲜D0→D1—D4→安全退出。原B_PLAN及历史准备副本原样保留；其“首次CI”旧门禁的接续依据为本轮负责人已审阅工程条件和新治理SHA实际CI，不改写原attempt1。新SHA如不在旧授权明确范围内，集中申请一次授权延续，资源数量及预算不增加。

**B=NOT_STARTED，D0—D4=NOT_MEASURED，B claim未创建、1200秒预算未启动。** D1前必须Git同步/CLEAN、新SHA必需CI通过、授权有效、新鲜D0通过及正式源码/固定镜像身份符合。仍限新1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷；无额外swap/新镜像/新网络/端口；总1200秒含创建及退出、至少200秒退出预留、最多3轮完整采样、单命令5秒/每轮共享10秒、原Lease等待10秒；失败停止、不替换、不补轮。原资源、证据、stash及backup ref保留。

**FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式性能准入与诊断兼容性分别验收；业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。本轮不开始正式性能波次或FACTOR-03。

[当前项目状态](../../PROJECT_STATUS.md#rss-b-phase-current) · [B阶段执行合同](BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md#rss-b-phase-publication) · [当前基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#rss-b-phase-baseline)

---

## 历史任务与接续原文（以下为发布前记录，保留原文）

<a id="factor02-governance-closeout-current"></a>

# 当前任务入口：FACTOR-02治理收口 / 下一步RSS B准入

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-GOVERNANCE-CLOSEOUT-01**，本轮仅治理收口，状态 **DOCUMENTS_UPDATED / INDEPENDENT_REVIEW_PENDING**；检查点 **CP-D / ENGINEERING_REVALIDATED / RSS_B_ADMISSION_PREPARATION / WAVE_CLOSED**。

当前正式SHA：**afe15cf81b446d1fc0e23ae45ab4533d79d42be2**。本地HEAD、origin/master与GitHub master一致；本轮八份治理文档尚未提交，不制造新SHA，不触发CI。以下CI结果只属于该正式提交，不能当作本轮未提交文档已运行pytest的证明。

Main [47061952107 attempt 2](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107/attempts/2)已完整SUCCESS：实际pytest **8785 passed、0 failed、1原有skipped，3755.58秒，覆盖率90.04%**。原PG17目标实际通过8.050秒，同模块4/4；FACTOR-02 239/239、Worker40/40、既有治理合同97/97通过。安全JUnit SHA256 **e6933e6a6dec068ae6a38eacba1ad926a8883b2b5835c31624e9d97438681e6c**；XML含重复显示身份，不把10923条XML记录当作pytest实际测试数。

Ruff PASS；Alembic current=heads=0058_data_publication；Compose配置/构建、单/双Worker队列及独立原子发布、前端测试/构建、浏览器合成验收、完整路由和ci-opt-01-ci聚合均实际SUCCESS，无强制验收步骤被跳过。三条同SHA关联工作流均为原attempt1 SUCCESS：[A4-1 47061952024](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952024)、[A4-2 47061952101](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952101)、[Publication V1.3 47061952065](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952065)。

历史[Main attempt 1](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107/attempts/1) FAILURE、8784 passed/1 failed/1原有skip及原PG17失败记录保留。当前复验PASS、历史失败未复现，**HISTORICAL_ROOT_CAUSE=UNCONFIRMED；ROOT_CAUSE_CONFIRMED_FIXED=NO**。未修改该PG17实现或测试来取得绿色，唯一一次完整重跑授权已消费，不再触发。A1_REPORTING_BLOCKER=RESOLVED，旧current/peak统计更正和原始证据继续保留。

RSS-COMPAT-01的A阶段PASS，正式RSS修复已在afe15cf8提交并完成同SHA四条工程CI验收。依负责人本轮任务书登记：B条件式授权的**前置工程条件已满足**；当前仅B阶段准入准备，**B=NOT_STARTED，D0—D4均未在本B阶段执行，D2/D3/D4未完成**。不把A诊断或工程CI成功当作完整RSS现场采集验收。FULL_COLLECT_VERIFIED=NO，FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。

下一任务登记为 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**，待本轮独立审阅后接续，不自动执行。仍须按既有B计划核对Git同步/CLEAN、源码及固定镜像身份、新鲜D0资源准入、独立UUID/claim与监督退出能力；资源数、CPU/内存、1200秒含创建/退出预算、原更严格200秒退出预留、最多3轮采样、Lease拒绝及失败停止规则保持。原计划“首次CI”等旧文字保留历史，本轮工程验收依负责人最新任务以实际attempt2结果登记，不能把旧attempt1改写成成功。当前DIRTY，本轮不提交；只有独审后获准发布治理文档并满足原执行条件，才可接续B。

Main的capacity/authorize/lookup-tail-attribution等实验Job、A4-1 isolated-baseline、A4-2 laboratory/a42-acceptance-gate、Publication candidate-performance均SKIPPED，不能写成容量或性能实验PASS。Main test中既有M16容量数据捕获已执行，属于原工程路由；不替代上述跳过的实验，更不计为FACTOR-02性能样本。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。正式性能有效样本 **0/9**、PERFORMANCE_BASELINE **NOT_MEASURED**，业务根0、B未启动、FACTOR-03未启动；原波次/预算不重置，历史容器、卷、证据及备份不动。

当前仓库文档内容可用于接续，但本轮按要求未提交/推送；新的远端clone尚不能取得这些工作区新增文字，需独审后决定正式发布。原始本地诊断证据仍LOCAL_ONLY，不声称已跨电脑完整归档。本轮仅静态链接/锚点/入口及diff检查；本轮治理pytest与Ruff均未执行。

[当前项目状态](../../PROJECT_STATUS.md#factor02-governance-closeout-current) · [下一阶段任务书入口](BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md#rss-compat-01-b-phase-next) · [性能基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-governance-closeout-baseline) · [CI-STABILITY-04结论](BIZ-PERF-FACTOR-02-CI-STABILITY-04.md#ci-stability-04-closed) · [RESUME-01关闭记录](BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md#ci-stability-04-resume-01-closed)

---

## 历史任务与接续原文（以下原文保留；只适用当时阶段）

<a id="ci-stability-04-attempt2-pending"></a>

# 当前任务入口：Main attempt2待验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / CI_IN_PROGRESS / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

Run47061952107的**attempt2 / afe15cf81b446d1fc0e23ae45ab4533d79d42be2 / in_progress**已由实际API确认。负责人手动Re-run all jobs仅一次，原完整复验授权已消费，不得再次触发；另外三条原同SHA attempt1仍SUCCESS。初始四个主工程Job均为新ID，符合整轮重跑任务集合，但最终完整路由、pytest、原PG17节点、覆盖率及聚合门禁尚未取得，不能认定PASS。

当前读取限制：Job列表及attempt2专属列表持续TIMEOUT；单Job步骤查询返回空列表或TIMEOUT，不能用陈旧queued快照当作当前执行状态。Run元数据仍可读且in_progress，不将读取失败推断为CI测试失败或Actions已发生基础设施故障。已保存Run/attempt/SHA、四个主Job ID、原失败工件及各次只读观察；后续只恢复同一Run/attempt2查询，不补跑、不自动重试工作流。下方排队及手动等待内容保留为较早历史。

A1资源统计口径问题已按原合同核查解除，原始current/peak更正及1+4项JUnit哈希事实保留；历史PG17根因仍UNCONFIRMED。治理八份文档留在工作区，未提交/推送；源码、测试、RSS、历史pin及安全门槛未改，本轮无宿主pytest/Ruff或本地PG17重测。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。最终工程门禁CI_HOLD，B未准入/未启动，业务根0、样本0/9、性能NOT_MEASURED。下一步等待并核验本attempt实际最终结果，不改变B原新SHA四CI条件，不启动性能或FACTOR-03。

[当前状态](../../PROJECT_STATUS.md#ci-stability-04-attempt2-pending) · [接续任务](BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 历史任务与接续原文（之前检查点原文保留）

<a id="ci-stability-04-attempt2-current"></a>

# 当前任务入口：Main attempt2执行中

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / MAIN_ATTEMPT2_IN_PROGRESS / WAVE_CLOSED**。

负责人手动确认的唯一一次Re-run all jobs已由GitHub生成attempt2，Run47061952107 / afe15cf81b446d1fc0e23ae45ab4533d79d42be2，最新工作流in_progress，原一次授权已消费。四个新主Job已出现：test144731860952、lookup-diagnosis144731861183、dependency-audit144731861321、workflow-contracts144731861617；初始任务集合符合整轮重跑，最终路由/完整pytest/目标节点/聚合门禁仍待实际结果，不能提前PASS。此前API仍attempt1/空Job的排队观察保留为调度过渡历史。

两次Job列表读取超时不等于CI失败；只恢复同Run只读查询，未重复触发。A1资源报告口径已更正解除，历史PG17根因仍UNCONFIRMED；原attempt1失败、三条辅助SUCCESS及历史工件不改写。无代码提交、源码/测试修改、新本地Docker资源或PG17重测。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B未准入/未启动，业务根0、样本0/9、性能NOT_MEASURED，最终工程门禁暂为CI_HOLD。以下触发前/排队中记录均保留其历史语境。

[当前状态](../../PROJECT_STATUS.md#ci-stability-04-attempt2-current) · [接续任务](BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 历史任务与接续原文（前一检查点原文保留）

<a id="ci-stability-04-resume-01-live"></a>

# 当前任务入口：同SHA Main复验排队

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / CI_IN_PROGRESS / WAVE_CLOSED**。

负责人已确认在原GitHub页面执行Re-run all jobs仅一次；原Run47061952107进入queued，SHA仍afe15cf81b446d1fc0e23ae45ab4533d79d42be2，新的run_started_at为2026-12-04T00:55:52Z。原一次完整复验授权已消费，不得重复触发。当前API暂仍报告attempt1、jobs为空；预期attempt2尚待实际API/任务列表确认，不预填整轮范围或成功结果。A1资源报告口径问题已解除，原失败、旧工件及统计更正保留；历史PG17根因UNCONFIRMED。

后续只监督同一Run，实际queued/in_progress不代表完整CI通过。没有新提交、源码/测试修改或本地Docker资源；治理未提交。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B未启动，业务根0、样本0/9、性能NOT_MEASURED。下方手动等待段落为触发前历史，当前以本节为准。

[当前状态](../../PROJECT_STATUS.md#ci-stability-04-resume-01-live) · [接续任务](BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 历史任务与接续原文（触发前记录保持）

<a id="ci-stability-04-resume-01-current"></a>

# 当前任务入口：CI-STABILITY-04-RESUME-01（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / WAITING_MANUAL_FULL_CI_RERUN / CI_HOLD / WAVE_CLOSED**。

正式SHA仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，本地HEAD、origin/master及GitHub master一致。Main47061952107仍attempt1 FAILURE，A4-147061952024/A4-247061952101/Publication47061952065仍同SHA attempt1 SUCCESS；未触发新CI或提交。历史8784 passed/1 failed/1原有skip、90.04%保持历史归属，不当作新结果。

ChatGPT已独立审阅原始资源及JUnit，本轮只读复核一致。总记录256，App/PG有效采样255/256、OOM均0。App sampled_memory_current_max_bytes=292491264、recorded_memory_peak_max_bytes=294645760（差2154496）；PG分别137314304、140374016（差3059712）。旧max_cgroup对应memory.current采样最大值，不能当作完整生命周期峰值；memory.peak本次只表示原始记录读取到的内核高水位最大值。原始数据、旧回执及JUnit未改，两份JUnit仍1 passed/4 passed且哈希匹配；未重新测试PG17。

原CI-STABILITY-03第2.1/9/14节、负责人授权、claim及监督配置已核对：App/PG各2CPU、4GiB/3GiB，无额外swap，App RSS<2.75GiB、临时监督current<各90%内存；两类内存指标分别比较均未超限。1544.765/1800秒，退出剩255.235秒，配置预留200秒高于授权最低180秒；VHDX两类增长0、监督故障0，Exit0/PID0/Restart0/无OOM，资源保留。原A4未另外设置数值化最大相邻采样间隔，监督采样后等待5秒，实际最大间隔6.406秒；不将该等待误读为5秒硬间隔，也不改变原5秒Docker/10秒共享采样及Lease合同。

REPORTING_METRIC_DEFECT_CONFIRMED=YES，REPORTING_METRIC_CORRECTED=YES，RAW_RESOURCE_EVIDENCE_VERIFIED=PASS，ORIGINAL_RESOURCE_CONTRACT_VERIFIED=PASS，RESOURCE_LIMIT_VIOLATION=NO，HISTORICAL_JUNIT_VERIFIED=PASS，**A1_REPORTING_BLOCKER=RESOLVED**。依据负责人本轮授权解除报告口径阻塞，无需再次确认；不将该报告缺陷归因为原PG17失败，HISTORICAL_ROOT_CAUSE=UNCONFIRMED。

原一次完整Main复验授权尚未消费。现有gh未找到；GitHub连接器只支持失败Job/单Job重跑，未调用；已连接Chrome在附加官方Actions页时返回客户端network policy要求，未重试绕过、升级软件或更改配置。当前仅为执行渠道待接续，已提供官方页面的Re-run all jobs手动交接；负责人执行后沿同一Run/attempt2监督，不重复触发、不重跑辅助CI。

本轮只更正报告投影及追加治理，保留此前七份工作区内容和全部历史决定；没有生产源码、测试、RSS、安全阈值或manifest变更，没有新提交/推送。原8停止容器/10卷、历史claim及预算、证据、缓存、stash及backup ref保留。GOVERNANCE_PYTEST=NOT_MEASURED，链接/锚点/任务入口及diff检查按实际结果另记。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B原新SHA四CI等条件保持，同SHA复验不能自动替代；B_CLAIM_STARTED=NO，B D0—D4均NOT_MEASURED。业务根0、样本0/9、性能NOT_MEASURED，不进入FACTOR-03。

[当前状态](../../PROJECT_STATUS.md#ci-stability-04-resume-01-current) · [接续任务](BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md) · [基线更正](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-04-resume-01-baseline)

---

## 历史任务与接续原文（以下保留原文及时间语境）

<a id="ci-stability-04-current"></a>

# FACTOR-02当前接续：CI-STABILITY-04（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04**，检查点 **CP-D / EVIDENCE_INCONSISTENT / INDEPENDENT_REVIEW_PENDING / CI_HOLD / WAVE_CLOSED**。

正式基准仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2；本地HEAD、origin/master与GitHub master一致。原Main47061952107 attempt 1 FAILURE，另三条同SHA attempt 1 SUCCESS；本轮没有重跑、提交、推送或新CI，不将原8784 passed/1 failed/1原有skip、90.04%归为新结果。

A1直接解析原始JUnit：单节点1 passed、完整模块4 passed，原目标执行两次均通过；两份指定SHA256一致。原256次监督样本、最大间隔6.406秒、1544.765/1800秒及安全退出事实匹配。但上一轮回执及治理文字将App/PG cgroup峰值写为292491264/137314304 bytes；这些数字对应memory.current采样最大值，原始memory.peak记录最大值实际为294645760/140374016 bytes。两类值均低于原资源门槛，没有发现OOM或资源超限；指标标签不能混用。按本任务A1“统计结果不符时停止”要求，标记EVIDENCE_INCONSISTENT（报告指标口径），保留原始证据和旧回执，等待独立审阅，不自行将该差异豁免为通过。

原8停止容器/10卷、64份RSS证据、11份历史波次文件、RSS源码及忽略缓存核验保留；原claim已消费并封闭，不重用预算。历史PG17精确阶段、断言和根因仍UNCONFIRMED，本轮未执行本地PG17或任何pytest/Ruff，未修改正式源码、测试、冻结身份或安全插件。GitHub插件只有失败Job/单Job重跑接口，未调用；浏览器打开原Run超时、未取得完整重跑入口，未误用部分重跑代替整轮复验。

本轮只追加治理交接，保留全部既有未提交内容，不为补记制造提交。B原条件式授权保持，尚需独立审阅处理证据口径及原新SHA四CI准入条件；同SHA复验也不能自动替代该条件。本轮B D0至D4均NOT_MEASURED，B_CLAIM_STARTED=NO。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。下一步交ChatGPT独立审阅指标口径差异，解除A1门禁并确认受支持的完整重跑入口后再接续同一任务；不自动启动B、正式性能或FACTOR-03。

[当前状态](../../PROJECT_STATUS.md#ci-stability-04-current) · [本轮任务](BIZ-PERF-FACTOR-02-CI-STABILITY-04.md) · [基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-04-baseline)

---

## 历史任务与接续原文（此前所有内容保留原日期及语境）

<a id="ci-stability-03-result-current"></a>

# 当前任务入口：CI-STABILITY-03 PG17定向结果（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-03**，检查点 **CP-D / PG17_NOT_REPRODUCED / INDEPENDENT_REVIEW_PENDING / CI_HOLD / WAVE_CLOSED**。

正式SHA仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2。原Main47061952107 attempt 1 FAILURE、8784 passed/1 failed/1原有skip、90.04%及另三条SUCCESS保持；没有新提交、推送或CI，不把本地通过改写为历史失败已修复。

本次新鲜宿主可用13850861568 bytes（约12.90GiB），Docker Linux/12CPU/15.45GiB，满足原启动门槛后才使用已批准独立资源。UUID b8f47434-b52a-4410-a20c-904030cc6a1a，新1App/1PG17/1独占卷；固定镜像、2CPU4GiB+2CPU3GiB、无新网络/端口/额外swap，App非root/只读根/CapDrop ALL/no-new-privileges，PG网络none，marker及物理身份验证后仅运行原owned合成测试。

原目标一次通过，原四项完整模块一次全部通过，共5次真实PG17调用、0失败/skip，目标实际执行2次。独立命令24.609秒，模块命令35.578秒；安全JUnit分别1/1、4/4。目标首次stabilize为[false,true]，模块内目标[true]；四表统计完整、观测活动autovacuum数0，最终统计身份及fresh/cached摘要稳定，C0 custom/C1 generic模式、结果一致性和全部原负例通过。默认窗口出现autoanalyze可见性变化并按原合同fallback，不等于确认原CI根因。**历史失败NOT_REPRODUCED，具体阶段/断言/根因仍UNCONFIRMED**，未证实正式实现或测试缺陷。

本地最初单节点/模块调用停在pytest收集，未执行测试体；有限收集诊断将FileNotFoundError定位到pytest捕获模块，标准sys捕获参数下同一原测试正常完成。仅本地执行参数变化，安全插件、原测试和CI工作流未改；不把该本地兼容现象当作原CI原因。另有一次只读导入探针达到5秒超时，保留该失败，未将其计为PG17通过。局部固定阶段投影属于临时诊断，失败阶段经CI安全工件取得仍NOT_MEASURED。

资源总时钟1544.765秒（1800秒上限，退出时剩余255.235秒），256次监督样本，实际最大间隔6.406秒；VHDX逻辑/分配增长0，App RSS峰值237490176 bytes，App/PG cgroup峰值292491264/137314304 bytes，未OOM、监督无故障。已按App→PG停止，两者Exit0/PID0/Restart0，容器和卷保留；原六容器/九卷及证据/缓存/备份继续保护。本轮资源授权及claim已使用，不能重建同一环境或重置预算；原历史波次不恢复。

按原任务书无可证实缺陷时不强行改测试或制造提交的分支停止，正式源码/测试、RSS、ResourceGuard、历史协议及pin均未改。RED/GREEN、扩大回归、Ruff及新SHA四CI NOT_MEASURED；治理接续仍在工作区，待集中处理，不为补记重复触发CI。B原条件式延续授权仍有效但前提未满足，B未开始。下一步交ChatGPT独立审阅实际5次调用及原失败，明确后续是否授权一次同SHA完整Main CI复验，或明确诊断补强范围；本轮不自行重跑。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；业务根0、有效样本0/9、性能NOT_MEASURED。FULL_COLLECT_VERIFIED=NO，FORMAL_FALLBACK_VOLUME=NOT_VERIFIED，不进入FACTOR-03或正式性能波次。

[状态](../../PROJECT_STATUS.md#ci-stability-03-result-current) · [任务书](BIZ-PERF-FACTOR-02-CI-STABILITY-03.md) · [基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-03-result-baseline)

---

## 历史开工及资源等待记录（以下原文保留）

<a id="ci-stability-03-current"></a>

# 当前任务入口：FACTOR-02 CP-D / CI-STABILITY-03（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-03**，检查点 **CP-D / RESOURCE_DEFERRED / CI_HOLD / WAVE_CLOSED**。

正式起点afe15cf81b446d1fc0e23ae45ab4533d79d42be2；原Main47061952107 attempt 1失败，8784 passed/1 failed/1原有skip、90.04%，三条辅助CI成功。RSS源码、239项FACTOR-02及Worker40项通过并获独立审阅；不重开RSS整改、不改旧A4232协议或失败事实。目标actual_pg17节点8.104秒；阶段/断言/历史根因UNCONFIRMED，未借用其他节点异常。

负责人已批准独立PG17复现资源及原未使用B授权条件式延续，但实际创建前宿主可用5.15GiB，低于10GiB启动门槛。Docker可达，原六个停止容器及九卷保留；新资源0、资源claim/预算未启动、目标调用0。未运行宿主pytest/Ruff，未安装依赖或改宿主配置。现有五文档已审阅差异完整保护，本次接续未提交，不以无修复提交触发CI。

下一步恢复足够可用内存后按[专项任务](BIZ-PERF-FACTOR-02-CI-STABILITY-03.md)接续：原节点→四项模块→依据证据最小整改。修复前最多3次、目标总最多10次、1800秒总预算；确认涉及冻结诊断语义则先审阅。B须新SHA四CI成功、RSS不变及新鲜D0通过，两个阶段独立资源/预算且不并行。原RSS回执此前写入被策略拒绝，尚未补齐，不绕过。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN；原波次封闭、预算不重置，无新性能波次/业务根/有效样本，基线NOT_MEASURED。

[当前状态](../../PROJECT_STATUS.md#ci-stability-03-current) · [基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-03-baseline)


### CI-STABILITY-03接续资源复查（2026-12-03）

负责人要求沿未使用授权接续。本地HEAD、origin/master、GitHub master仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，当前仍只有治理接续差异。新鲜只读检查：宿主实际可用内存1784983552 bytes（约1.66GiB），未达10GiB；Docker Linux可达、12CPU/16589733888 bytes，六个历史容器均未运行、九卷仍在，VHDX身份不变。上述是本次复查，上文5.15GiB为前一次观察。保持RESOURCE_DEFERRED/CI_HOLD；PG17复现及B均未启动，资源claim不存在、原1800秒预算未启动，新资源/测试/提交/推送均0。不降低门槛、不重建准备工具或重启历史容器；待宿主可用内存实际达到10GiB后，在既有授权范围内复核接续。原PG17根因仍UNCONFIRMED，性能NOT_MEASURED。

---

## 历史任务与接续原文（以下为原日期事实）

<a id="rss-compat-01-current"></a>

# 当前任务入口：FACTOR-02 CP-D / RSS-COMPAT-01（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RSS-COMPAT-01**，检查点 **CP-D / RSS_CODE_TARGETED_PASS_CI_HOLD / WAVE_CLOSED**。

RESUME-06独立审阅PARTIAL_WITH_HOLD；D0/D1通过、D2部分、D3/D4未完成。旧top失败及宿主pytest/两个忽略缓存更新偏差保留并集中补记；未安装新依赖或修改生产源码。本轮宿主仅标准库/Git/Docker，正式pytest/Ruff交获准Docker/Actions，缓存大小/mtime/hash独立保护，不删除重构。

c8593213四条首次CI成功（Main47014959956、A4-147014959663、A4-247014959788、Publication47014959732），8734 passed/0 failed/1原有skip、90.04%，只属于原SHA。A阶段已获批且PASS：独立App下旧命令失败确认缺少PID列，新top -o pid,rss覆盖3进程、RSS45973504 bytes，线程不重复。两次top、总5.703秒、VHDX两种增长0、App Exit0/PID0并保留，历史两次波次根因仍UNCONFIRMED。

正式最小修复仅监督器及原离线测试，保持RSS当前全进程求和/bytes、2.75GiB及全部资源/时间/Lease门禁。原188项完整保留；标准库诊断RED 0/6通过、GREEN6/6，不冒充pytest。新SHA四条CI尚待实际执行；通过且新鲜资源准入满足后，按已批准条件式B接续新1App/1PG/1卷、1200秒内含至少180秒退出预留，最多3轮及两种Lease拒绝。当前B未执行，不复用A或旧容器/卷/预算，不签发业务ADMITTED Lease。

FULL_COLLECT_VERIFIED=NO、FORMAL_FALLBACK_VOLUME=NOT_VERIFIED、LIVE_ADMISSION=NOT_VERIFIED；原波次封闭，业务根0、样本0/9、基线NOT_MEASURED，证据LOCAL_ONLY。**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** 完成后交ChatGPT审阅，不启动性能波次或FACTOR-03。

详见[当前状态](../../PROJECT_STATUS.md#rss-compat-01-current)、[专项任务](BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#rss-compat-01-baseline)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-rss-compat-01)。


### 本次CI实际结果（afe15cf8 / 首次attempt 1 / CI_HOLD）

修复提交 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2** 已正常推送master。
[Main47061952107](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107) FAILURE；
[A4-147061952024](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952024)、
[A4-247061952101](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952101)、
[Publication47061952065](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952065) SUCCESS。
完整pytest **8784 passed、1 failed、1原有skipped、829 warnings，3692.84秒，覆盖率90.04%**。
脱敏JUnit确认FACTOR-02 **239/239**、Worker **40/40**、治理合同 **97/97** 通过；
旧188项保留、新增51项。唯一失败为
`tests/integration/test_tail_stability_pg17_a4232.py::test_actual_pg17_catalog_digests_and_fresh_cached_plans_are_stable`，
与此前conditional-table节点不同。安全错误工件没有匹配该节点的记录，精确原因UNCONFIRMED，
不将其他节点RuntimeError归因于它。未改该测试/实现，未追加本地复现或重跑CI。

工作流合同、依赖审计及lookup诊断成功；全量pytest失败导致Ruff、后续迁移current/heads、
Compose配置/构建、Worker/原子发布独立验收及前端后续步骤NOT_RUN，聚合ci-opt-01-ci FAILURE。
本次仅RSS定向通过，整体验收保持CI_HOLD。B条件未满足，实际D0/D1—D4均NOT_MEASURED，
新B容器/卷0、B预算/claim未启动，准备副本不算现场执行；A容器已停止并保留。
性能仍NOT_MEASURED、业务根0、样本0/9，无新性能波次。

本次CI结果在工作区集中补记供独立审阅，不再提交/推送以触发额外CI；已推送源码保持afe15cf8。
原始证据仍LOCAL_ONLY。工具输出曾完整显示一次短期签名工件下载链接，未写入仓库或证据文件；
后续只保存工件ID/hash/脱敏摘要，不重复展示。Docker原始stderr/argv/秘密未落盘。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

<a id="resume-06-current"></a>

# 当前任务入口：FACTOR-02 CP-D / RESUME-06（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-06**，检查点 **CP-D / DOCKER_TOP_COMPATIBILITY_HOLD / WAVE_CLOSED**。

b5e20d5四条同SHA首次CI SUCCESS（Main46932825130、A4-146932825136、A4-246932825169、Publication46932825177），8734 passed/0 failed/1原有skip、90.04%；仅为该SHA结果，不归属本次治理提交，不重跑旧CI。CI-STABILITY-02 REVIEW_PASS、Worker CLOSED。测量源码内容f4baf2ad、业务冻结4f78d020及五份保护源码身份保持。

RESUME-05授权120秒而实际重启128.187秒、超8.187秒的P1执行治理FAIL保留；ChatGPT随后独立确认Docker恢复不改写历史。此次无重启或E0排查；唯一完整D0通过6.562秒，原24项离线测试通过，Docker29.1.3/Linux/12CPU/15.45GiB、宿主可用16.01GiB、卷空闲403.53GiB。旧三容器均已停止，两旧卷保留。

负责人另批本轮1App/1PG17/1独占卷、1200秒内含安全退出；D1隔离与实际非root通过。实际stats/quantity、两容器cgroup/parse_cgroup、PG df及PG17控制通过；监督中的正式top_rss命令返回1/156ms/OTHER（stderr65字节，安全哈希见基线），立即停止，不重试。D2 PARTIAL、D3首轮未完成（完整成功0轮）、App df及D4拒绝验证NOT_MEASURED；不把监督子命令的成功拼接成完整collect。新App/PG按顺序Exit0/PID0/无OOM并保留，执行器9.063秒，最终资源证据99.875秒内完成，配置至少200秒退出预留；VHDX两种增长均0字节。原三容器/两卷、1280份历史材料和原波次11项索引、stash/backup ref保持。

下一步仅交独立审阅top兼容失败与最小整改建议，待明确源码授权再继续；本轮不尝试替代参数，不重新启动诊断或性能波次。历史首次Docker故障根因UNCONFIRMED，FULL_COLLECT_VERIFIED=NO、正式独立备用卷及完整宿主准入NOT_VERIFIED。当前 **S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN**；业务根0、样本0/9、基线NOT_MEASURED，旧波次/预算不恢复，不进入FACTOR-03。

详见[当前状态](../../PROJECT_STATUS.md#resume-06-current)、[实际基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#resume-06-baseline)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-06)。原始证据LOCAL_ONLY；本次四文档治理提交按新SHA自动CI实际结果独立验收，不预填通过。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

<a id="resume-05-current"></a>

# 当前任务入口：FACTOR-02 CP-D / RESUME-05（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-05**，检查点 **CP-D / ENGINE_RECOVERY_HOLD / D0_BLOCKED / WAVE_CLOSED**。

CI-STABILITY-02独立审阅REVIEW_PASS，Worker整改CLOSED；498a442四条同SHA首次CI成功，8734 passed/0 failed/1原有skip、90.04%，Worker40/FACTOR-02 188/治理97/历史PG17四项通过。这些是498a442工程结果，不归属本次治理提交，不重跑旧CI，不重开Worker任务。

E0发现GUI存在但后端进程未观察到、WSL2 docker-desktop运行、Context及端点正确、无环境覆盖，Linux通信管道不存在。内部根因UNCONFIRMED，Stopped服务不能单独归因。负责人批准一次正常Desktop重启；CLI设120秒而外层设125秒，实际128.187秒退出，超过授权窗口，明确记录执行边界错误。仅一次E2仍ENGINE_PIPE_NOT_FOUND，未继续info/ps、D0或D1—D4，不再重复重启。

原D0 V3及五个保护源码身份保持，接续副本只更新HEAD/路径且原24项离线测试通过；实际D0未执行、新claim未创建，600/1200秒诊断预算均未启动。新资源0且本轮资源创建尚未授权；既有容器重启后完整状态未确认。两个旧波次、原预算、旧claim/lease及LOCAL_ONLY证据不改；正式备用物理卷和完整collect仍未验证。

下一步：负责人界面核验引擎状态/报错；新增恢复动作、连接尝试或限定宿主日志检查先取得对应明确授权。恢复后依实际E2成功再做一次有界D0；新资源需集中申请，不能以准备副本或普通CI替代现场准入。全局 **S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN**；业务根0、样本0/9、基线NOT_MEASURED，不进入FACTOR-03。

详见[当前状态](../../PROJECT_STATUS.md#resume-05-current)、[基线及资源条件](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#resume-05-baseline)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-05)。本次仅集中登记四份治理文档，新SHA自动CI以实际回执为准；任一失败停止且不重跑。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

<a id="ci-stability-02-current"></a>

# 当前任务入口：FACTOR-02 CP-D / CI-STABILITY-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-02**，检查点 **CP-D / TEST_ISOLATION_FIXED_PENDING_CI / CI_HOLD / WAVE_CLOSED**。本轮仅Worker测试隔离整改及一次Docker只读核验，不启动性能实验。

开发基准 `92ca2d25978440779d59adcf38725963c8cf26ff` 的[Main 46886799961](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799961) attempt 1失败：**8723 passed、1 failed、1原有skipped，覆盖率90.04%**。唯一失败为 `tests/unit/test_job_worker.py::test_worker_reconnects_after_database_error_without_replaying_job`，AssertionError / call / A42331_TEST_FAILURE；安全工件未保留具体断言位置，不能用其他节点错误归因。FACTOR-02 188项、治理97项及相关PG17四项通过；后续工程步骤未完整执行。该SHA的[A4-1 46886800133](https://github.com/sssssssssh/ssh_stock/actions/runs/46886800133)、[A4-2 46886799978](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799978)、[Publication 46886799797](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799797)均首次SUCCESS，不能替代失败的Main CI。

已确认 **CONFIRMED_TEST_ISOLATION_DEFECT**：旧测试修改共享标准库time.sleep；当前runtime_source中的Git子进程在Linux有界等待路径会调用同一sleep，其他模块等待也可能额外记录backoff。以原测试/原Worker函数体和Python标准库POSIX等待体进行确定性注入，两个场景均在精确调用序列断言失败；另一个配置访问故障注入揭示未隔离的scheduler_setting。该函数读取缓存app_config，不直接查询数据库；不能把配置依赖说成已确认数据库泄漏。**HISTORICAL_ROOT_CAUSE_UNCONFIRMED**，未证明上述缺陷是历史CI失败的唯一原因，未发现需修改生产Worker的证据。

最小修复仅限 `tests/unit/test_job_worker.py`：替换Worker持有的time引用，显式控制来源身份、配置和SessionLocal边界；保留真实run_worker/重连逻辑及精确 `[loop, backoff, loop, stopped]`，补充参数/次数、PendingRollbackError、最小退避、非数据库异常、上下文恢复及心跳停止/join断言。新增回归不修改业务、测量器、旧R6、manifest、资源阈值、工作流或安全插件。三个标准库诊断场景RED 3失败、GREEN 3通过，**不是正式pytest或完整应用导入验证**。本机现有Python缺少loguru/FastAPI/Ruff，不安装依赖；正式Worker、完整回归和全仓Ruff由本次新SHA的既有Actions验证，不提前记PASS。

2026-12-02 **23:13:27 +08:00**本轮有界Docker核验：Client **29.1.3**、Context **desktop-linux**、Server不可达，version返回1/157ms/5000ms上限，固定安全分类 **ENGINE_PIPE_NOT_FOUND**，Linux引擎管道不存在。stderr 224字节，SHA256 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`；不保存原文。只继续客户端context show/ls，均返回0，不执行info、ps或其他引擎采样。该观察只确认当前端点不可达，不证明WSL/安装损坏，也不解释历史Docker性能准入失败。需负责人在Docker Desktop确认Linux引擎达到Engine running后再安排有界核验；本轮不改配置或重启服务。

DIAG-01/02仍为独立审阅REVIEW_PASS；LIVE-PREFLIGHT-01复杂模板及02辅助User字段问题保持原证据，V3标准库24项离线验证通过。当前D0 **BLOCKED**、D1—D4 **NOT_MEASURED**；新诊断资源尚未授权或创建（0），不得因旧审批自动创建本轮资源。两次历史封闭波次、原预算、REVOKED lease及原始证据不改；旧Docker资源本轮不操作，因引擎不可达其当前完整存在性 **UNCONFIRMED**。原证据与本轮诊断仅LOCAL_ONLY，不声称跨电脑完整归档。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。新波次未启动、预算未重置、不进入FACTOR-03。下一步等待本轮新SHA四条既有CI并交ChatGPT独立审阅；任一失败即保留证据停止、不自动重跑。Docker恢复与D0/资源授权单独验收，不以Worker通过代替完整现场准入。

见[当前状态](../../PROJECT_STATUS.md#ci-stability-02-current)、[本轮任务书](BIZ-PERF-FACTOR-02-CI-STABILITY-02.md)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-02-baseline)及[决策](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-02)。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

<a id="gp-g03-closeout-handoff"></a>
<a id="gp-g03-closeout-final-handoff"></a>
<a id="biz-perf-factor-01-handoff"></a>

<a id="live-preflight-03-current"></a>

# 当前任务入口：FACTOR-02 CP-D / LIVE-PREFLIGHT-03（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-04-LIVE-PREFLIGHT-03**，检查点 **CP-D / D0_DOCKER_COMMAND_FAILED / LIVE_PREFLIGHT_BLOCKED / WAVE_CLOSED**。本轮仅临时预检脚本简化与只读现场核验；未进入D1—D4，不启动正式性能实验。

DIAG-01、DIAG-02已由ChatGPT独立审阅为 **REVIEW_PASS**，Docker诊断能力整改阶段 **CLOSED**；本机Ruff由同SHA Actions结果替代，已获接受。固定测量工程 `f4baf2adf0a6e1a1b134330d1d831463ea01dad8` 的四条既有CI均首次SUCCESS：[Main 46825126334](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126334)、[A4-1 46825126250](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126250)、[A4-2 46825126271](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126271)、[Publication 46825126457](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126457)。完整pytest **8724 passed、0 failed、1原有skipped**，覆盖率 **90.03%**，FACTOR-02 **188 passed**。这些只属于f4baf2ad，不归属于本次治理提交，不等于资源或性能验收；不重跑旧CI。

前两轮D0的复杂镜像Go模板失败、V2将镜像默认User作为必要字段的拒绝均为仓库外临时预检问题，不是正式Docker采样缺陷。V3复用原生JSON、固定镜像ID/Linux/架构、逐项持久化及SHA256能力，只将User/WorkingDir/Entrypoint改为有限辅助状态；声明卷风险仍须明确覆盖。实际App必须另行以显式数字非root UID/GID及既定隔离配置验证。标准库离线回归 **24 passed**：保留原16项，仅按本次明确契约调整T05/T14辅助字段断言并增加8项；无真实Docker调用或新依赖。V3实际镜像元数据及卷风险尚未验证，不能用离线通过代替现场结果。

本轮唯一完整D0在2026-12-02 **20:55:33 +08:00**的首个Docker命令 `docker version` 处真实失败：**ValueError / F02_DOCKER_UNAVAILABLE / return_code=1 / stderr_class=OTHER**，命令耗时 **172ms**、超时上限5000ms，stdout 233字节、stderr 224字节，stderr SHA256为 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`。未记录原始输出或任意异常文本。分类不支持认定Daemon故障、镜像缺失、权限或其他具体根因；当前及历史根因均 **UNCONFIRMED**。真实命令失败后立即停止，没有重试、定向补查或修改正式源码；前置Git/原证据检查已独立保存。

本轮Docker版本、Context、实际容器状态、镜像、卷、宿主内存和VHDX均未取得新的成功观测；上一轮29.1.3、12CPU/15.45GiB及容器状态仅为历史参考，不拼接成当前准入。新容器/卷/网络/镜像均 **0**，1200秒诊断资源预算未启动；新资源未申请或创建。原0de53cb4索引11项及前两轮67份D0材料大小/mtime/SHA256一致，原stash及backup ref保留；原波次封闭及REVOKED lease未改、预算未重置。既有Docker资源本轮未变更，但当前完整存在性/运行状态 **UNCONFIRMED**。原始证据仍 **LOCAL_ONLY**，正式文档提供跨电脑可读检查点，不宣称完整原始证据已跨电脑归档。

下一步先独立审阅本次真实Docker命令失败的安全证据，重新获得可达性证据后完成D0；不自行重启Docker/WSL、修改宿主配置或读取范围外主机日志。D0通过后才集中申请本轮1App/1PG/1卷的独立诊断资源授权，实际D2命令、10秒序列及Lease拒绝路径仍待验证。独立备用物理卷 **NOT_VERIFIED**、FULL_COLLECT_VERIFIED=NO、LIVE_ADMISSION=NOT_VERIFIED；正式性能测量恢复尚不具备完整依据，任何新性能波次另需明确授权。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。不进入FACTOR-03。此次仅四份治理文档集中登记，测量/业务/旧R6/manifest/阈值/测试/工作流均不改；本次治理SHA的正常自动CI以实际回执为准，提交前不预填成功，不为追填自身SHA重复提交。

见[当前状态](../../PROJECT_STATUS.md#live-preflight-03-current)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#live-preflight-03-baseline)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-live-preflight-03)。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

# 当前任务入口：FACTOR-02 CP-D / RESUME-03-DIAG-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-02**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**。本轮为独立代码审阅指出的两个小范围问题整改，不开展性能实验。

DIAG-01已完成工程验证，状态由DIAGNOSTICS_IMPLEMENTED_PENDING_CI接续为 **DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**。正式基准 `223f9c4394fd5ecd517d8b33dbb7ab9c0866395b`：完整pytest **8715 passed、0 failed、1原有skipped**，覆盖率 **90.04%**，FACTOR-02 **179 passed**；四条同SHA首次SUCCESS：[Main 46807580924](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580924)、[A4-1 46807580937](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580937)、[Publication 46807581023](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581023)、[A4-2 46807581068](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581068)。这些结果仅属于223f9c4，不归属本次DIAG-02新提交，也不代表原始性能故障已修复或最终独立验收通过。

本轮只修改监督器的Docker分类规则及现有离线测试：移除无Daemon上下文的connection refused和error during connect匹配，只保留明确提及Docker daemon的两个拒绝短语；PostgreSQL、内部服务及来源不明的连接错误归OTHER。F02_DOCKER_UNAVAILABLE语义、成功输出、共享截止、失败关闭及资源门槛不变。分类仍是安全辅助标签，不构成历史根因确认。

新增8项分类正反例和1项真实清理异常分支测试。RED为4 failed/5 passed（179项原测试未选入RED）；修复后FACTOR-02 **188 passed**，原179项定义/参数/断言完整保留。新清理测试先通过真实ResourceGuard初始门禁，再用Mock观察出口在记录第一次资源采样失败后注入EXIT_REQUIRES_VERIFICATION；真实monitor_arm撤销lease并调用observer.cleanup，第二次模拟Docker失败由真实清理异常分支处理。验证两次诊断顺序、UNCONFIRMED/RETAINED、lease.json为REVOKED、supervisor-1.json与wave.blocked.json结果一致及无敏感原文。此分支注入不代表生产观察循环可在失败后恢复成功，原失败粘滞逻辑未改。

本次实际改动为监督器、离线测试及五份治理文档；旧R6、backend、ResourceGuard、阈值、预算、manifest、工作流及安全插件不改。相关合同、Ruff、安全/范围检查及本次新SHA四条CI以实际执行回执为准；提交时不预填新SHA成功，不为追填自身SHA重复提交。最终独立审阅仍PENDING，任一必需CI失败即停止、不自动重跑。

波次0de53cb4-d078-4346-843d-221413e2d179及更早波次保持CLOSED，预算不重置，App/运行PG/独占卷及失败证据、stash/backup ref保留；本轮不exec、不创建/启动/停止/删除Docker资源，不重新执行历史失败命令。证据与测试临时材料仅在指定S盘仓库外目录，仍LOCAL_ONLY；不安装依赖或修改物理机/系统环境配置。宿主缺少Ruff执行器时明确NOT_RUN，采用既有Actions的同SHA全仓Ruff验收。

ROOT_CAUSE=UNCONFIRMED；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_SAMPLES=0/9。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。完成本轮提交及一次必要CI后停止，交ChatGPT独立审阅；任何新性能波次须重新取得负责人明确授权，不进入FACTOR-03。

见[本轮任务接续](BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md#resume-03-diag-02-current)、[当前状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-02)。

---

## 历史任务与接续原文（DIAG-01当前状态已同步实际CI，以下其余原文保留当时语境）

# 当前任务入口：FACTOR-02 CP-D / RESUME-03-DIAG-01（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-01**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**；历史故障结论 **ROOT_CAUSE_UNCONFIRMED**，不宣称原Docker故障已修复。

上一正式基准 `a12182aa2f04fffe4ba9a7a101231e9caf342afb` 的四条既有CI均首次SUCCESS：Main 46788162850、Publication 46788162843、A4-1 46788162990、A4-2 46788162825；完整pytest **8686 passed、0 failed、1原有skipped，覆盖率90.04%**。以上仅属于a12182a，不归属于本轮待提交修改；业务冻结4f78d020、原测量工程1f75b680不被重新归属。

只读诊断覆盖2026-12-02 01:28:30至01:30:00 UTC：历史事件记录App/PG的cgroup读取分别于01:29:09.995和01:29:10.198成功退出；App于01:29:10.526退出1，PG当前仍运行、未OOM。App日志仅有通用启动/执行失败码；daemon事件查询为空，历史事件完整性及原stderr不可确认。源码顺序只能提供候选，不能由未出现的事件证明top、stats或df失败；具体失败命令及首次原因均UNCONFIRMED。不重试原命令、不exec保留容器、不读取宿主日志。

最小整改仅监督器Docker封装及现有离线测试：固定阶段/操作/APP或PG角色、返回码、耗时/有效超时、输出字节数、stderr SHA256及白名单分类；不记录命令参数、stderr原文或异常消息。分类是有界字节匹配的诊断标签，不是原始故障因果结论。超时/客户端缺失无返回码时记录null，未捕获输出大小/哈希为null；成功输出保持原UTF-8内容。保留F02_DOCKER_UNAVAILABLE语义、共享截止、无重试及门槛；初始失败撤销lease、封闭波次、保留资源，后续及清理失败按发生顺序保存安全诊断。

本机确定性RED为25 failed/1 passed；新增回归完善后FACTOR-02模块 **179 passed**（原150项全部保留，新增29项）；涵盖非零退出、超时、客户端/daemon/容器/权限、固定字段/脱敏、诊断自身失败、初始撤销/封闭和后续二次失败。旧R6、治理/冻结合同及新SHA完整工程结果由实际测试与最终回执登记，不预填CI成功；本机无合适现成测试容器，不创建资源或安装依赖，完整工程/PG17/Ruff由既有GitHub Actions验证。

封闭波次 `0de53cb4-d078-4346-843d-221413e2d179` 及更早波次保持原状态/预算；该波次1次准入尝试、0业务执行、0有效样本/9，Smoke/Small/Medium各0/3。本轮新增资源0，不启动/停止/删除现有资源；App退出、PG和独占卷及原始失败证据保留，stash/backup ref不变。新证据仅存负责人指定S盘仓库外受保护目录，仍LOCAL_ONLY；不声称跨电脑归档。PERFORMANCE_BASELINE=NOT_MEASURED，无中位数或TOP5。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。下一步完成本次正常提交及同SHA既有CI后停止，交ChatGPT独立审阅；任一CI失败停止，不重跑。任何新性能波次须重新取得负责人明确批准，不进入FACTOR-03。

见[本轮任务](BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md)、[当前状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-01)。

---

## 历史任务与接续原文（以下原文保留当时状态，不是当前执行指针）

# 当前任务入口：FACTOR-02 RESUME-02 准入失败（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-02**，状态 **PARTIAL / CP-D / INITIAL_ADMISSION_FAILED / WAVE_CLOSED**；新波次授权已消费，未授权补跑或第二个波次。

ChatGPT已确认CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，CI_HOLD保持解除。测量使用独立干净只读副本，工程SHA为`1f75b68088040cdb3477d0d786725c9d4e634307`，业务SHA为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`，无真实.env。本次没有修改业务、测量器、测试、阈值、工作流或历史身份。

负责人已确认此前主动清理或停止过历史容器，要求按当前现场继续；原现场差异的负责人说明已解决，不再等待重复确认。当前原PG仍为Exit255/PID0，两个原卷及既有镜像保留；缺失的历史容器不能记为全部保留，也没有由本轮重建。原封闭波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`六份关键证据SHA256未变，stash及backup ref保留，原1次准入尝试/0业务执行/0有效样本及原预算事实不变。

重新执行普通宿主preflight通过且未创建波次；Docker Linux/WSL2为12CPU/15.45GiB，启动宿主可用内存约15.63GiB，VHDX逻辑及实际分配约36.43GiB，物理卷余量约397.82GiB，主证据卷约25.07GiB，独立备用卷约1967.8GiB。固定镜像身份及PG17.12核对通过。正式begin-wave准确返回wave_started=true，唯一新波次为`0de53cb4-d078-4346-843d-221413e2d179`，独立28800秒预算从2026-12-02T01:28:34Z附近开始，实际精确时钟保存在原wave.json中，没有重置。

本轮实际新建1个PG、1个App及1个独占卷。首臂run_id为`632355e4-c2e3-4f9d-b833-69cdd066ee04`；初始实时准入在CONTAINER_RESOURCES阶段失败：error_class=ValueError，error_code=F02_DOCKER_UNAVAILABLE，reason=F02_INITIAL_ADMISSION_FAILED。监督器确认撤销lease并封闭新波次，未签发ADMITTED lease，未进入ResourceGuard初始门禁；首次失败回执及claim保留。约35.359秒为wave持久化至blocked记录的实际间隔，不是业务耗时或可恢复预算；失败后拒绝后续臂，没有补跑或创建第二个新波次。

App已退出，Exit1/PID0/未OOM；未生成业务数据库创建意图、实际创建回执或根任务记录，独立只读查询仅有四个控制/模板数据库，确认业务根任务0、有效样本0。PG运行中保留、独占卷及失败证据保留，不执行DROP或删除资源。当前仅能确认安全失败阶段和错误码，未保留具体Docker子命令的安全诊断细节，精确根因UNCONFIRMED；不得认定为VHDX缺陷或旧首次失败的同一原因。

Smoke/Small/Medium均0/3，CP-E至CP-H未执行，PERFORMANCE_BASELINE=NOT_MEASURED；wall time、中位数、SQL、业务阶段、CPU/内存全程数据、输出等价性、发布、事务及TOP5均NOT_MEASURED，不用静态推断补齐。宿主预检及begin-wave状态一致性在本次真实路径得到核验，初始失败撤销/封闭/保留保护已落实；全程运行资源门禁及观测开销≤3%尚未验收。

上一治理基准`003d5dbd2d16f28b132215984e3e2b5e563938e3`四条CI均attempt1/SUCCESS：Main 46708201733、Publication 46708201727、A4-1 46708201548、A4-2 46708201337，完整pytest 8686 passed/0 failed/1原有skip、覆盖率90.04%。这些是003d5dbd的工程结果，不归属本次后续治理提交，也不是性能样本；没有重跑旧CI或原失败Run的attempt3。

原始失败证据及完整执行回执仍LOCAL_ONLY。当前仅集中更新四份治理文档，实际最终治理SHA、合同测试和既有CI路由结果见本轮执行回执，不提前宣称新SHA通过。下一步交ChatGPT独立审阅新失败回执及有界诊断需求；本轮停止，不自行修复、重启波次或进入FACTOR-03。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。

见[本次封闭决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02-admission-stop)。

---

## 历史任务与接续原文（下方保留用户确认前的当时状态，不是当前执行指针）

# 当前接续：FACTOR-02 CP-D / RESUME-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-02**，状态 **PARTIAL / CP-D / ORIGINAL_RESOURCE_HOLD**；工程验收通过，CI_HOLD已解除，本轮独立新波次已授权，当前尚未启动。

ChatGPT已正式确认CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，并解除CI_HOLD。工程基准为`1f75b68088040cdb3477d0d786725c9d4e634307`，冻结业务仍为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`；Main CI 46687094300、Publication 46687095114、A4-1 46687095017、A4-2 46687095220、Observer contracts 46687094821均同SHA、attempt 1 / SUCCESS。完整pytest为8686 passed、0 failed、1原有skip，覆盖率90.04%；这是工程验收，不是实际性能验收。

负责人通过RESUME-02批准一个全新独立波次、1个PG17容器、1个独占卷及最多9个串行App，独立8小时预算；不需要逐臂重复批准。本轮未改业务、测量器、阈值或历史身份，也未重跑旧CI。

本轮Docker 29.1.3 Linux/WSL2可达，12CPU、15.45GiB；宿主可用内存约16.4GiB。正式工具不带--begin-wave的只读预检返回HOST_READY_CONTAINER_ADMISSION_PENDING，wave_started=false、wave_present=false；VHDX逻辑及实际分配均约36.43GiB，所在卷余量397.9GiB，主证据卷约25.3GiB、独立备用卷约1967.8GiB，证据目录限制ACL已设置。宿主预检通过不等于实时准入通过。

历史现场出现必须确认的差异：按精确ID查询，原失败App、两个PG17诊断容器及CI-STABILITY诊断容器在当前daemon中均不存在；原PG仍存在，但已Exit 255/PID 0、未OOM，与上轮运行状态不同。原独占卷和诊断卷仍存在，两份既有App/PG镜像ID匹配。未启动、停止或删除任何旧资源；缺失/退出原因UNCONFIRMED，已请求负责人说明，不能宣称原容器全部保留。

原封闭波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`的wave、blocked、claim、lease、监督及失败回执六项SHA256全部未变，stash及backup ref保留。原1次准入尝试、0业务执行、0有效样本及原预算事实不变。新波次尚未创建，新预算未消费，新增Docker资源0、业务根任务0；Smoke/Small/Medium均0/3，CP-E至CP-H未执行，PERFORMANCE_BASELINE=NOT_MEASURED，中位数及TOP5均NOT_MEASURED。

当前停止于CP-D的历史现场保护前置核验，等待缺失资源的负责人说明和接续审阅；不因宿主资源通过而越过该不确定状态。不重建旧容器、不恢复旧波次、不自动开启新波次。本轮原始证据仍LOCAL_ONLY；正式治理提交SHA与实际工具工程SHA分开，提交CI以其真实路由和结果为准，不继承1f75b680的完整工程结果。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。原PG17、Worker、Linux监督器及首次实际准入的历史精确原因仍UNCONFIRMED；不重新启动CI专项整改或FACTOR-03。

见[当前状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[接续决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02)。

---

## 历史任务与接续原文（下方原文保留对应轮次，不是当前执行指针）

# 当前接续：FACTOR-02 CP-D / CI-STABILITY-01（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CPD-FIX-01 / CI-STABILITY-01**，状态 **PARTIAL / CP-D / CI_HOLD**；FACTOR-01为REVIEW_PASS。整改基准d75cad55、业务4f78d020；原三项测量器修复保留。本轮仅三份获准测试/安全插件文件和四份治理文档，取得确定性缺陷证据后正常提交推送master，新SHA只触发既有四条CI一次；任一失败停止，不重跑原Run attempt 3。

d75cad55三条辅助CI成功，Main 46644659354两次失败：attempt 1为8550 passed/1 failed/1原有skip（PG17）；定向PG17诊断5次调用通过、REVIEW_PASS，根因UNCONFIRMED。attempt 2为8549 passed/2 failed/1原有skip、90.04%；PG17、Worker重连和FACTOR-02 150项通过，新增离线监督器native_exit/setup_hang失败，后续构建/前端/浏览器未执行，聚合FAIL，工程验收未完成。

本轮目录/prefix/fsync慢准备注入原测试6 RED，监督器正确拒绝启动；测试准备时钟解耦后同条件6 GREEN，启动后的真实250ms预算与真实固定子进程回收保持。监督器111、离线合同/导入隔离/parity 197、安全插件/脱敏155、FACTOR-02 150项本地通过；治理/历史合同、全仓Ruff及diff检查通过；新SHA完整CI待实际验收。人工注入证明测试设计缺陷，不回填原CI因果；PG17、Worker及原准入失败精确原因仍UNCONFIRMED。

安全插件只新增固定文件/函数/14参数节点/Blob/七标签白名单，旧observer合同及脱敏/结果不变。获单独批准的1个无网络App仅供15分钟总执行预算内回归，无新数据库/卷，不启动旧容器。见[当前状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-01)。

原RESUME阶段已确认Docker Linux/WSL2恢复，宿主资源和独立证据卷预检通过；创建1个专用PG17.12、1卷及第一臂App。波次3d368d02-ee6a-40cc-92e5-e3d9d3b62e09已启动并因第一臂初始实时准入失败而封闭；消费1次准入尝试、0业务根任务、0业务库、0有效样本，三规模均0/3。App已退出，PG/控制库/卷和全部失败证据保留。不补跑、不重置预算、不启动第二臂。

活动VHDX快照曾抛出身份变化错误，后续单次只读采样未复现；首次准入的具体原因仍UNCONFIRMED。本次实施已获准三项最小整改：活动VHDX稳定身份/容量分离、初始拒绝安全阶段/错误码及完整失败保护、波次持久化状态一致性。不改业务、v14_test_database、overhead、V4 manifest、business_sql_snapshot、旧R6、原断言或工作流。本机FACTOR-02 150 passed；固定旧参考函数RED 28 failed/2 passed；扩大合同748 passed/1既有Windows精确CRLF/LF失败，未改断言，最终Linux/PG17/Ruff以新提交CI为准。见[项目状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[基线摘要](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[原中止决定](../../DECISION_LOG.md#dec-20261201-biz-perf-factor-02-resume-001)及[限定整改决定](../../DECISION_LOG.md#dec-20261201-biz-perf-factor-02-cpd-fix-01)。

原失败App/PG/独占卷及wave、blocked、claim、lease、失败回执均保留；原始证据仍LOCAL_ONLY。此次新增Docker资源0、业务执行0、有效样本0，PERFORMANCE_BASELINE=NOT_MEASURED。原8小时预算未重置；未恢复封闭波次，未授权或创建新波次。

## 正式版本与当前事实

上一正式基准master `22bd37eb41f07a7f1e3b35969fcf3d5de5db48e6`；同SHA [Main CI 46216695108](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695108)、[Publication 46216695105](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695105)、[A4-1 46216695102](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695102)、[A4-2 46216695116](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695116)均SUCCESS，**8400 passed、0 failed、1原有skipped，覆盖率90.04%**。两项业务优化、W04A历史分离及R1 V4已验证发布；这些数字仅属于22bd37e，当前e303f913工程结果和本次实际准入结果见上方，不归属于本轮未提交治理修改。

原188项由负责人手动清理并逐项核验完成，15项原件未变；12源码/测试Git内容已由正式版本完整覆盖，3治理旧稿已接续，无独有业务成果。限定路径stash保护15项后，原电脑从84d8374f正常快进22bd37e；本次文档登记前实测HEAD/origin/master/云端一致且CLEAN，暂存空、无冲突。原恢复副本、旧stash及backup ref保留，本轮新增保护stash也保留。最终提交推送后再验原电脑同步，不能用其他克隆代替。

[章程v1.1](../../PROJECT_CHARTER.md#charter-v1-1-approved)与[路线图v1.1](../../PROJECT_ROADMAP.md#roadmap-v1-1-approved)已经负责人于2026-11-29正式批准；长期范围、能力分级及推进顺序确认，保留v1历史语境。全量历史归档及Native开发停止。

**S3/S4：BLOCKED；W05：HOLD_REAL_EXECUTION；C2：NOT_ADMITTED；因子计算性能：PERFORMANCE_OPEN。** R1 V4仅OFFLINE_INTEGRITY_ONLY、execution_authorized=false，不授予真实数据库、Worker、性能或生产权限；不改旧manifest/pin、测试断言或工作流。

## 新会话接续与收尾门禁

先按[AGENTS](../../AGENTS.md)核对实际master与GitHub，依次阅读章程、状态、路线图、决策和本入口，再按业务权威顺序读[PRD](../股票机会发现系统_PRD_V1.0.md)、[系统设计](../股票机会发现系统_系统设计_V1.0.md)、[规则](../../PROJECT_RULES.md#current-rule-index)、[README](../../README.md#current-operation-entry)。无需退役的188项文件、本机临时报告或旧聊天才能接续；旧入口的清理阻塞/待批准措辞由当前状态和最新决策接续。

此前GP-G03-CLOSEOUT-FINAL的治理提交已发布为4f78d020；本轮测量工具新提交须通过现有完整工程CI并核验原电脑同步。工程CI不代表资源准入或实际性能通过；最终SHA/CI以交付回执和Actions为准。本轮随后交ChatGPT独立审阅。

下一步完成CI-STABILITY-01有效整改、治理同步及新SHA一次必要CI后停止；任一CI失败保留证据、不再重跑，由ChatGPT独立审阅CPD-FIX-01，再另行决定恢复/新波次/预算授权。原波次已封闭，不能直接继续其余八臂、补跑首臂或建立新波次重置预算。当前仍为CP-D，CP-E至CP-H未完成；不关闭监督、不启动FACTOR-03或优化比较。

最新事实见[项目状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)，批准和接续见[本轮决策](../../DECISION_LOG.md#dec-20261129-gp-g03-closeout-final-001)。任务编号仅取两份文档当前区域唯一“唯一任务”行，历史编号不参与判定。

---

## 历史任务与接续原文（以下均非当前执行指针）

### SIMPLIFY-FINAL历史接续快照（保留当时事实）

<a id="g02-handoff-20261127"></a>
<a id="g01-handoff-20261127"></a>
<a id="gp-simplify-final-handoff"></a>

# 当前接续：项目精简收尾及正式版本同步（2026-11-28）

唯一任务：**GP-G03-SIMPLIFY-FINAL**。执行范围为现有验证工作树的三份治理文档与任务入口测试最小整改、新提交完整 CI、按仓库规则正式同步云端 master，以及独立干净检出恢复核对；业务源码保持已验证内容。原 master 脏工作区不强制同步，结束后停止，下一性能任务另行安排。

## 版本与验收依据

验证版本 `358faf0d5bba7bd3c51f9356b04aa5ca28b44a25` 的[完整 CI 46132408023](https://github.com/sssssssssh/ssh_stock/actions/runs/46132408023)已成功：**8395 passed、1 skipped、0 failed，覆盖率90.03%**。单次 JSON 序列化、候选复合主键等值 JOIN 的当前正确性验证及历史身份整改通过；原38项与后续25项失败全部通过。上述数字仅对应该 SHA，本轮新提交须独立取得完整 CI，不继承旧版本成功。

**S3/S4：BLOCKED；W05：HOLD_REAL_EXECUTION；C2：NOT_ADMITTED；因子计算性能：PERFORMANCE_OPEN。** 历史冻结与全部 R1 manifest 不改，V4 execution_authorized=false；工程 CI 不授予性能/生产运行资格。

停止历史全量归档、D01–D23逐批补证、旧121路径发布计划和 Native 基础设施继续开发。保留已提取的必要技术约束、正式 tracked 文件、历史 Git/manifest 和备份。清理实际 **0/188，审批 BLOCKED**；原 CSV 范围与受保护恢复材料保留，不重试此前被拒绝的删除，不换工具绕过。清理未完成不阻塞云端发布，但原203路径脏工作区同步保持 BLOCKED。

当前任务编号只从本文件和 PROJECT_STATUS 顶部的唯一“唯一任务”行提取；两者必须一致，不以历史正文里的旧编号当现时入口。结构、链接、锚点、历史决策和安全门禁检查继续有效。

下一阶段回归**因子计算性能优化**，沿真实业务链路定位当前瓶颈、最小等价优化及有预算的分级验证；正式整体性能尚未验收。本轮不启动下一阶段性能实验，不重新建设 Native 或大型历史审计工具。最新事实见[当前状态](../../PROJECT_STATUS.md#gp-simplify-final-current)及[本轮决定](../../DECISION_LOG.md#dec-20261128-gp-simplify-final-001)。

---


## SIMPLIFY-02/R1 历史接续快照（保留当时事实，已由顶部接续）


# 当前接续：GP-G03-SIMPLIFY-02-R1（2026-11-28）

本轮只在现有验证分支整改历史身份约束；原 master 保护，不合并。保留V1/V2/V3和W04A历史pin，以独立V4固定内容身份验证当前源码；仅OFFLINE_INTEGRITY_ONLY、execution_authorized=false，不提供运行许可。前轮38失败已逐节点匹配LF副本159项定向通过；完整Linux/PG17/Ruff仍待当前SHA CI，本机业务集合缺loguru收集中止，不冒充通过。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、PERFORMANCE_OPEN不变。188清理仍受既有策略拒绝约束，无正常许可则BLOCKED，不绕过。见[本轮决定](../../DECISION_LOG.md#dec-20261128-gp-simplify-02-r1-001)及[当前状态](../../PROJECT_STATUS.md#gp-simplify-02-current)。485e009的完整CI原38项已全部通过，但新增25项旧六文件保护失败；补充恢复原W04A测试模块字节，A20只在准备fixture中接收固定历史树，当前治理另行验证，旧六文件负例/固定pin不改。补充CI仍PENDING。下列为前轮精简范围和执行记录。

空间的性能恢复主线不变。负责人有条件批准 SIMPLIFY-01 精确 CSV：原 201 个未提交路径保留13个，清理188个 untracked；正式 tracked 文件全部保留。
本轮仅测试解耦、必要结论提取、精确文件清理和当前源码验证。停止 D01–D23 全量归档、旧121路径波次及 C2 Native 继续开发。两份临时恢复/盘点报告已退役，接续依据是 [当前状态](../../PROJECT_STATUS.md#gp-simplify-02-current)与 [本轮决定](../../DECISION_LOG.md#dec-20261128-gp-simplify-02-001)。

实际删除目前 **0/188**：精确清理命令被自动审批策略拒绝，未执行删除；文件仍保留，Native 为 RETIREMENT_PENDING_LOCAL。已批准的退役决定不等于文件已清理，当前整改不能宣称整体验收 PASS。

验证门禁HOLD：首轮10488个case中43失败、1跳过；5项当前测试兼容问题已本地修正待验证，38项是三份治理文档/业务源码改变后旧W04A/R1身份拒绝。旧pin、manifest及正式安全断言不改，master不接续。必要兼容整改另涉及既有tracked的candidate preparation 04和publication lookup v13两个测试文件，共15整改候选，188删除范围不变。

- 当前起点 master/HEAD/origin/master/live GitHub master：`84d8374f2954ac4996254350e3d96c575ebfead7`。旧该 SHA 四条工程 CI success 不证明当前字节或 skipped 性能/容量通过。
- Publication 保留单次 JSON 和候选 PK 等值 JOIN；candidate 单测直接捕获真实 SQL/bind 并保留 legacy 金标，不再依赖历史 profile。JSON 对象键/嵌套值及晚序列化失败回滚、新旧五状态/JSONB/首次原像均需当前测试。
- 保留三份核心治理文件、publication/候选单测、lookup equality、offline05，以及 R6 contract/runner/host disk guard 与其三个测试，共13路径。本次不大重构 runner。
- D01/D02 HOLD 只保留历史来源/计时局限；S1 未达正式目标、S2 NOT_PAIRED、S3 OOM/满盘/SIGBUS 未通过。失败/未知/旧身份不写为当前验收。
- S3/S4 保持连接前 BLOCKED；C2 NOT_ADMITTED，Native 文件及未跟踪 workflow 按精确清单退役；已提交 metadata probe 及测试不改。W05 HOLD_REAL_EXECUTION，双 Gate 不继承其他许可。
- 不改旧 EXPECTED_HEAD/source manifest；清理使旧 admission 失效。临时文件恢复与现有 stash/backup 保全均不代表 runtime admission。
- 当前 Docker Linux daemon 不可用；使用独立验证分支的 GitHub Actions 隔离 PG17/完整回归，必要门禁通过才接续 master。只精确暂存获准保留文件，不用 git add -A，不上传清理副本或凭据。
- 结束交付仅仓库外短回执和 final diff（已发布则用 SHA/CI 链接），不建立新的大型归档体系。完成后停止，下一性能任务另行安排。

正式业务边界继续遵守 PRD → 系统设计 → PROJECT_RULES → README；长期目标、功能能力与阶段依赖仍由章程/路线图/当前状态管理。历史任务/冻结原件与正式 Git 历史不删除或改写。
下方旧入口仅适用于原日期；退役链接改为带标注的历史路径，不可据此恢复执行。


下方旧“当前/下一步/已授权”、旧 SHA、R5-R1 待办和 C2 历史通过数均按原日期及证据范围保留；
它们不覆盖顶部 G01 交接，也不重新授予运行、提交或推送许可。

## 因子计算恢复闭环最新接续（2026-11-17 R5 独立审阅后）

- R3：`R3_REVIEWED_PASS_DIAGNOSTIC_ONLY`；R4：`R4_REVIEWED_PASS_SOURCE_OPTIMIZATION_DIAGNOSTIC_ONLY`；R5：`R5_REVIEWED_PASS_BASELINE_EXECUTION_ONLY_WITH_CAVEATS`；整体恢复仍 `OPEN / PARTIAL`。
- R5 已有真实 PG17 执行证据：74 个 PG 集成 case、4 个离线 case，均通过；8 个证据文件 SHA256 匹配；当前 base DB 只读审计确认无候选残留/活动任务。详见 `docs/acceptance/FACTOR_RECOVERY_05_PG17_ISOLATED_01_INDEPENDENT_REVIEW.md`。
- R5 口径限制：74 个集成 case 中 6 个是历史 rejected-candidate 实现证明，68 个测试当前实现；4 个离线 case 来自未跟踪本地文件；R5 使用干净 HEAD `45ff428d...`，未覆盖 R4 未提交工作树；基准仅 NEW_ONLY 500/3450 行且未证明端到端提速。
- 原 GP 会话 queue id `01a1e8e4-7409-7d50-a094-60f0df24f6aa` 是重复的旧 R5 请求，仍 pending，应视为 superseded，不要重跑。Codex 当前没有活动 R5 turn。
- 下一步：R5-R1，在隔离 PG17 中以 R4 当前工作树运行最小 Worker/FactorService 交叉集成子集；通过独立审阅后再规划 R6 S1-S4 规模验证。
- R4 工作树未提交；HEAD/origin/master=`45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`。禁止覆盖/清理既有修改。生产/云端 PG、真实 Raw/Derived、Tushare、正式长期 Worker、全市场重算、正式容量和部署均不在现有授权内。R5 容器/卷保留，等待 R5-R1 交叉验证。

---

## FACTOR-RECOVERY-06 当前状态（2026-11-17 17:28）

- R3：独立审阅通过（PG17.12、82 单测、36+3、VACUUM 395 条报告全部验证）。
- R4：独立审阅通过（120 单测、32 Publication PG17 集成测试、Ruff/CLI PASS、36+3、94 工件哈希匹配、VACUUM 395 条报告全部验证）。3450 行 NEW_ONLY / EXISTING_ONLY / MIXED 的 upsert wall 中位数相对 R3 分别改善 28.29% / 30.07% / 24.00%；JSON dumps 6928→14，逐行 6900→0，bind bytes 与 SQL/输出语义保持一致。
- R4 代码仍为未提交工作树；HEAD/origin/master = `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`；无 commit/push/CI。生产库、正式 Worker、Tushare、部署均未触碰。
- 整体因子计算恢复仍 `OPEN / PARTIAL`。下一步建议 R5 有界、分级、纯合成数据的真实因子计算端到端验证；先设计规模与资源预算并取得单独批准，不从 R4 自动推导大规模或生产许可。
- 详细结果：`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_RECEIPT.md`、`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_EVIDENCE.json`、Docker review sidecar。

---

## FACTOR-RECOVERY-06 R4 当前唯一执行接续（2026-11-17）

R3 已完成并独立审阅通过：36/36 matrix、3/3 plan-only、82/82 单元测试、Ruff PASS；PG17.12、Alembic current=head=0058；五表 VACUUM VERBOSE 390 条 cell 报告全部 VERIFIED，dead-not-yet-removable=0；39 组清理和最终精确审计通过。R3 仅为隔离诊断，不代表生产恢复。

当前唯一任务：FACTOR-RECOVERY-06-R4-JSON-NORMALIZATION（退役历史路径：`docs/tasks/FACTOR-RECOVERY-06-R4-JSON-NORMALIZATION.md`）。R3 的 3450 EXISTING_ONLY 测得 697.0ms upsert 中位数、113.6ms JSON dumps；逐行 row_key/row_data 产生 6900 次 dumps，批次级又重复归一化。R4 只做等价性验证后的最小 JSON 单次序列化优化，保留 preimage、SQL、500 行批次、事务和发布语义。

- 当前目标 SHA：`45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`；R4 源码变更将是未提交工作树，必须记录源文件 SHA 与 diff SHA，不得冒称干净提交。
- R4 专用 PG17 DB：`ssh_stock_recovery_profile_r4_test`；新 evidence：`/evidence/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_R4`。
- Codex 当前只负责实现与静态检查；不得在 Windows 执行 Python/pytest/Ruff/Docker。独立审阅者之后执行等价测试、相关单测、Ruff 和真实 PG17 36+3 对照。
- R1/R2/R3 DB 与原始 evidence 保留；无生产数据库、正式 Worker、Tushare、部署、commit/push/CI。整体恢复仍 OPEN / PARTIAL。

---

## FACTOR-RECOVERY-06 最新状态（2026-11-17）

**R3_REVIEWED_PASS_DIAGNOSTIC_ONLY**：目标 SHA `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908` 的隔离 Docker PG17.12 诊断已独立验收。82/82 单元测试、Ruff、CLI help 通过；36/36 matrix、3/3 plan-only 通过；94 个工件哈希匹配；390 条五表 VACUUM VERBOSE cell 报告与 5 条矩阵 gate 报告全部 VERIFIED，dead-not-yet-removable 最大值 0；39 组数据全部清理，最终公开/候选数据及活动任务均为 0。详见 DEC-20261117-002、FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_RECEIPT.md 与独立 review sidecar。

R3 发现 3450 EXISTING_ONLY 中位 upsert 697.0ms；JSON dumps 113.6ms；每 3450 行出现 6900 次逐行 JSON dumps，且 lookup/store 批次又重复归一化。索引使用正常，当前更值得优化的是重复 Python/JSON 准备和完整 preimage payload。

**整体因子计算恢复仍 OPEN / PARTIAL。** 下一阶段 R4 为最小 JSON normalization 优化与等价性验证；不得声称 144 万行容量或生产恢复。R1/R2 保留且不覆盖；无生产库访问、无正式 Worker、无部署、无 commit/push/CI。

---

## FACTOR-RECOVERY-06 R3 当前唯一执行接续（2026-11-17）

负责人已在本会话明确批准在精确 SHA `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908` 上执行 R3：现有隔离 Docker PostgreSQL 17、纯合成数据、36 个 EXPLAIN-free matrix cells + 3 个独立 plan-only cells。授权记录见 [DEC-20261117-001](../../DECISION_LOG.md)。

- 当前任务：FACTOR-RECOVERY-06 R3（退役历史路径：`docs/tasks/FACTOR-RECOVERY-06-R3-VACUUM-VERBOSE.md`），状态 `OWNER_APPROVED / IMPLEMENTED / DOCKER_REVIEW_PENDING`；本地 HEAD 与 origin/master 均为目标 SHA，工作区只有既有未跟踪交付物，无提交推送。
- R1：36+3 执行完成但死元组污染性能基线，`INVALIDATED_FOR_PERFORMANCE_CONCLUSIONS`；原数据库与证据保留。
- R2：估算 n_dead_tup 触发 fail-closed，候选 upsert 前停止；精确审计为空，15 组清理完成，原数据库与证据保留。
- R3：已实现 VACUUM VERBOSE 物理清理 notice 解析、精确 COUNT(*)、setup/teardown 独立证据及失败关闭；单元测试、Ruff、CLI help 和 PG17 36+3 尚待独立 Docker 审阅者执行，不预填结果。
- R3 数据库：`ssh_stock_recovery_profile_r3_test`；证据目录：`/evidence/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_R3`。运行前须重新核验 PG17 版本、物理 system_identifier、`v14.test_instance`、secret、只读源码挂载、可写证据卷及目标 SHA。
- 本次许可仅覆盖上述隔离诊断与其定向验证。禁止访问生产/云端业务库、读取主机 `.env`、启动正式 API/Scheduler/Worker、拉取 Tushare、全市场补算、容量/生产性能验收、修改业务 SQL/算法/Schema/迁移、部署、GitHub Environment 操作、提交/推送/CI。R3 是 controlled warm-cache profile，不代表 cold-cache、生产提速或因子计算恢复完成。
- R3 完成后：独立审阅真实调用链、SQL 分类、计划与计时，形成瓶颈归因；整体因子计算恢复继续 `OPEN / PARTIAL`。若后续需要业务代码修改或业务库操作，须按其实际影响范围另行明确授权，不从 R3 许可推导。

---

# 开发任务管理与新会话接续规范

## G0 治理收口最新接续（2026-11-06）

04-E 已 CLOSED；G0-W00 只读事实核查及补充报告已完成独立技术审阅，事实核查通过，
不等于负责人已完成全部治理验收。本轮 G0 / GOV-20261102-001 文档收口及 master 提交推送
已获负责人明确批准，当前步骤为最终文档提交和普通 CI 核验。
CI 完成前保持 REVIEW_PENDING / CI_PENDING；最终 SHA、Run ID 及结果须以本次 GitHub
真实返回为准，不预填成功，不反复提交追填文档自身 SHA。验证满足后仅建议
G0_CLOSEOUT_VERIFIED / OWNER_FINAL_CONFIRMATION_PENDING，负责人最终确认后才能标 DONE。
完成后仅申请 P0-W01 独立授权；P0-W01/W02 仍须另批，不自动启动下一阶段。
03-A-R1 保持 PARTIAL，Windows OFF 根因 UNKNOWN，三对 ≤3% 未验证。
03-B 已有环境适配；历史 Run 41991816127 已完成一次合成诊断，其 completed/success
及 `BIZ03_COMPLETE_DIAGNOSTIC_ONLY` 不等于正式性能、容量或生产许可。
03-B 后续运行审批引用未完整登记；不推测历史违规，不复用旧身份或推导当前运行授权。
04-F 为 NOT_STARTED，正式容量 PENDING，生产读性能授权 NOT_AUTHORIZED。
基线、来源及完整状态见 [PROJECT_STATUS](../../PROJECT_STATUS.md)，本轮授权及旧重复编号
消歧见 [DEC-20261106-001](../../DECISION_LOG.md)。下方旧接续指针和原任务编号完整保留，
仅代表各自历史阶段，不重新授予执行或提交推送许可。

2026-11-06最新接续：[BIZ-PERF-04-E](BIZ-PERF-04-E.md)，负责人已明确授权离线证据包
开发及master提交推送。基线946db567的四条CI成功后实施；04-D真实安装原件另行追加归档。
04-E交付仍须精确提交普通CI和负责人审阅；完整性不等于性能/容量/生产资格，不进入04-F。
下方较早轮次的当前任务/禁止提交文字保留历史语境，以PROJECT_STATUS顶部及最新指令为准。

2026-11-05 当前接续：仅 BIZ-PERF-04-A SQL 终态计数一致性修复，交付后停止。
详见 [04-A 合同](../acceptance/BIZ_PERF_04_A.md)，不进入 04-B～F，不重跑 BIZ03。

2026-11-05当前接续：BIZ-PERF-03-B环境适配已获开发/离线验证/master交付授权，
真实性能Workflow、Environment设置和W02未批准。先读PROJECT_STATUS顶部和
[独立操作说明](../acceptance/BIZ_PERF_03_B_actions_runbook.md)，完成交付后停止等待审阅。
下方CI-OPT-02历史指针不授权恢复B0、修改observer或追加性能实验。

2026-11-04 当前任务入口：[CI-OPT-02](CI-OPT-02.md)。负责人已确认方案B；本轮B0因Linux128失败已撤回，
恢复原串行，W03 PARTIAL、B1禁用。先审阅失败与双PG前置差异，不追加无限试跑。下方CI-OPT-01文字为前轮记录，不能复用批准。

2026-11-03 接续补充：当前已获批支撑任务为 [CI-OPT-01](CI-OPT-01.md)，W00 已审阅、
2026-11-04 接续核验 W01/W02 本地218项通过；网络已恢复，W03 已获明确 master 提交推送及普通 CI 验收授权。
实际进度以 PROJECT_STATUS 最新指针为准。原下文治理收口范围保留历史语境。
该任务不关闭 BIZ-PERF-03-A-R1 的 PARTIAL，不授权生产或高成本实验；编排与业务验收分别报告。

版本：治理基准 v1 收口草案；2026-11-02；治理任务已交付，待负责人最终验收。
五份基础治理文件已在 `31bf700c77b86fcb9be59787a0bde76d6f7d85bd` 提交推送。
当前治理任务 [GOV-20261102-001](../../PROJECT_STATUS.md) 保持 REVIEW_PENDING；
本轮仅整理 AGENTS、PROJECT_STATUS 和本规范，不提交推送，不开展业务实施。

## 1. 文件职责与阅读顺序

1. 读取现有 AGENTS，执行 Git 状态核查，确认 master、HEAD、origin/master 和 GitHub master。
2. 完整读取[PROJECT_CHARTER.md](../../PROJECT_CHARTER.md)，确认目标与不可随意改变的边界。
3. 完整读取[PROJECT_STATUS.md](../../PROJECT_STATUS.md)，定位唯一任务、问题台账、下一步与阻塞。
4. 完整读取[PROJECT_ROADMAP.md](../../PROJECT_ROADMAP.md)，核对阶段依赖。
5. 完整读取[DECISION_LOG.md](../../DECISION_LOG.md)，核对既有决策与授权边界。
6. 完整读取本文件 [docs/tasks/README.md](README.md)，确认任务流程与接续规则。
7. 按 AGENTS 的业务权威顺序阅读相关 PRD、系统设计、PROJECT_RULES、README，再读当前任务书、真实代码和测试。

顺序是接续方法，不重排原业务文档的权威关系。负责人最新明确要求优先；本规范不能授予
超出当前会话的高风险操作权限。发现差异先写清证据与冲突，不能自行换主线。

## 2. 任务编号与存放

- 保留全部已有 BIZ-PERF、WORKER、Mxx、A4/G1 编号，不重命名历史任务或重新起同义任务。
- 新治理任务使用 GOV-YYYYMMDD-NNN；本轮唯一编号为 GOV-20261102-001。
- 现有主线续项优先沿用原任务编号并增加修订号，如 BIZ-PERF-03-A-R1；这只是命名示例，不代表获批。
- 全新业务任务只有负责人批准后才登记领域、编号和范围，避免新会话自行创造下一个 Milestone。
- 后续单任务可用 docs/tasks/<任务编号>.md；一个规范化文件记录范围、执行及验收，外部 DOCX/MD 是需求来源。
- 2026-11-03 已登记续项 BIZ-PERF-03-A-R1-DOC-CLOSEOUT（最终 CI 证据同步）：
  沿用 [R1 closeout 第 6 节](../acceptance/BIZ_PERF_03_A_R1_closeout.md#6-ci-执行结果与性能验收边界最终证据同步)
  与 [verification.json](../acceptance/biz_perf_03_a_r1/verification.json) 记录；仅文档授权，
  16ef3062 工程回归 PASS、R1 PARTIAL，不新建重复任务书或新的索引机制。
- 如附件存在本机绝对路径，接续记录提取仓库相对路径及必要摘要，不提交用户路径、秘密或生产数据。
- 没有获得附件时，先查仓库记录；确实缺失才向负责人索取，不猜测未读的任务内容。

## 3. 任务书必填信息

| 字段 | 要求 |
| --- | --- |
| 身份 | 任务编号、修订、日期、负责人、当前状态 |
| 基线 | 完整代码 SHA、分支、工作区状态、远端核查时间；文档 SHA 与代码 SHA 分开 |
| 目标/问题 | 与章程、当前主线、问题编号及路线图阶段的关系；已有实现和待解决缺口 |
| 范围/非目标 | 明确允许路径与禁止变更；不能通过建议扩展已封版模块 |
| 前置与依赖 | 数据/来源身份、资源、平台、环境、授权与前序验收 |
| 操作许可 | 本地修改、提交推送、测试、只读生产、写生产、部署、高成本实验分别记录；未授权保持 NOT_AUTHORIZED |
| 设计 | 真实函数/调用链、复用方案、事务/读取/发布影响及备选方案 |
| 验收 Checklist | 可复核输入、预期输出、指标、规模、失败/取消/未知提交与安全用例；正式实验先登记协议 |
| 证据 | 命令、退出码、用例统计、覆盖率、CI run/job/attempt、精确 SHA、artifact 摘要及证据局限 |
| 回滚/交接 | 回滚条件、数据影响、剩余项、阻塞、下一步及需负责人裁决事项 |

性能任务额外记录整链边界、warmup、数据范围、股票数/Raw 行数、资源、开关、原始各轮
计时及排列、中位数/P95 定义、重叠阶段、输出等价和保留门槛。未执行即 NOT_RUN；
阈值不能在看到结果后调整，异常与失败样本保留，不能只报告局部提速。

## 4. 流程与审批

需求核对 → 基线/现状审阅 → 设计及必要负责人审阅 → 获批范围内实施 →
定向验证 → 对应范围完整验证 → diff/证据审阅 → 业务验收 → 经授权提交推送/运维。

提交与审阅顺序以负责人当前指令为准。若允许先推送触发普通 CI，任务仍停留在待验收状态，
不能因提交已存在而标 DONE。测试失败、资源不足或现场未授权须明确披露，不删断言/跳测刷绿。
业务代码、迁移、前端、部署的验证矩阵继续遵守 AGENTS。文档任务只做文档与 diff 检查，
不导入应用、读 .env、连接业务库或顺带执行测试/服务/迁移。
生产读取、写入、部署、恢复及高成本实验需要各自明确许可，普通 CI 和文档批准不能代替。

## 5. 状态定义

| 状态 | 含义与退出条件 |
| --- | --- |
| BACKLOG | 仅记录可能需求，未获优先级或执行许可 |
| PENDING_APPROVAL | 目标/范围/环境或前置审批未完成，不开展依赖该批准的动作 |
| READY | 范围、基线、设计、验收及必要授权明确，可以开始指定步骤 |
| IN_PROGRESS | 在批准范围实施/验证，必须有可接续进度与下一步 |
| REVIEW_PENDING | 已有具体文件/diff/证据待负责人审阅；未收到明确批准不能进入被限制步骤 |
| PARTIAL | 已交付部分实现，仍有验收缺口；列明已做/未做，不伪装为完成 |
| BLOCKED | 当前有明确前置阻塞；保留原因、解除条件和可独立工作的部分 |
| DEFERRED | 阶段延期，保留原因与重启条件；不是通过或被删除 |
| WITHDRAWN | 实现/实验候选被否决或撤回，保留提交与证据；原问题不自动关闭 |
| DONE | 本任务批准范围全部实现、必要验证和逐项验收完成，负责人确认；提交推送要求已按当前授权满足 |

UNKNOWN 表示未核实的事实；PENDING 表示结论/核查仍待完成；NOT_RUN 表示未执行。
这些不是成功状态，也不能用 skipped 代替。代码、工程 CI、业务正确性、性能/容量、
生产资格与任务完成状态分字段记录；例如“CI_SUCCESS + PERFORMANCE_OPEN”必须允许并存。

## 6. 结束、暂停与状态更新

每次任务交接（包括部分完成）在授权范围内同步 PROJECT_STATUS：

1. 核查时间、实际代码 SHA、工作区和远端事实；未提交修改与已发布提交分清。
2. 当前唯一执行任务、已完成步骤、未完成 Checklist、测试/CI 证据与适用版本。
3. 问题台账状态及关闭证据，不把撤回实现写成原问题已解决。
4. 阻塞、下一项具体操作、必要批准与禁止自动执行的步骤。
5. 阶段完成才更新路线图；主线/范围/门槛变化先追加 DECISION_LOG 并取得负责人批准。

治理文档提交推送只证明交付，不等于负责人最终验收或业务阶段完成。当前状态与本轮允许
修改的文件范围以 PROJECT_STATUS 和负责人最新要求为准；不得把最初的“五份新增文件”
当作以后每轮的变更范围。后续业务推进的四文档维护仍按 PROJECT_RULES 执行。
重复任务须链接原任务并说明差异，不另起一份互相矛盾的计划。会话聊天摘要不能替代仓库状态。

## 7. 换电脑 / 新会话接续

- 先核对已批准且已提交的最新治理基准；未提交草稿只在原电脑存在，不能声称已跨电脑同步。
- 工作区不干净时识别所属任务，保留用户改动，不自动清理、stash、reset、切分支或覆盖拉取。
- master 落后时先查差异与当前授权；不得为了接续自动覆盖本机状态或创建开发分支。
- 重查 GitHub 精确 SHA 的 CI；旧 run、旧覆盖率、缓存、历史签名不能授权当前源码。
- 检查状态中每个事实的证据时间和范围；数据库状态过期或未知就保持 UNKNOWN，不先连库猜测。
- 向负责人简要说明“基线、唯一任务、已经完成、尚缺、下一步”，然后仅继续已批准的步骤。
- 如果发现代码已超出状态文件，先做差异报告并修订事实；如 e610a92 的诊断部分实现与
  新的候选续项治理要求应同时记录，不能假装不存在或自行继续。
- 若无明确下一项批准，提交可审阅方案；不把长期目标自动转换成开发授权。

## 8. 审阅与一致性检查清单

- 五文件路径与职责清楚、相互链接有效；所有任务、问题、决策编号一致。
- 当前治理任务 GOV-20261102-001 已交付、待负责人最终验收；业务主线仍为历史读取/计算/候选处理性能问题。
- SHA、CI 状态与证据时间核对；工程通过与性能、容量、生产权限分开。
- 保留约 144 万行历史问题、BIZ-PERF-02 撤回、BIZ-PERF-03-A 已有部分实现和待审批续项。
- UNKNOWN/PENDING/NOT_RUN 未被换为 PASS；没有推断业务库当前状态。
- 不改历史记录，不更改业务代码/测试/Schema/配置/CI；本轮仅修改 AGENTS、PROJECT_STATUS 和本规范。
- 提供完整 diff、diff --stat、git status、检查结果；本轮暂不提交推送。


## 2026-11-17 R5-R1 independent result / R6 design pointer
- R5-R1 PASS_WITH_SCOPE_LIMITATIONS: 34/34, zero failures/errors/skips; archived review and JUnit in docs\acceptance\FACTOR_RECOVERY_05_R1_COMBINED_PG17. HEAD 45ff428d plus uncommitted R4.
- Current task: docs\tasks\FACTOR-RECOVERY-R6-STAGED-SCALE-PLAN.md (offline design only); new scale execution and formal production gates remain NOT_AUTHORIZED / OPEN. No change to historical decisions or acceptance.

## FACTOR-RECOVERY-R6 S3 preflight (2026-11-19)

Current next task: FACTOR-RECOVERY-R6-S3-PREFLIGHT-01. S2 R5 full scenario matrix has independently passed diagnostic review; S3 is now at fresh-admission/read-only-preflight only. Do not start S3 Worker until the preflight evidence has been independently reviewed.
## FACTOR-RECOVERY-R6 S3 preflight review and publish task (2026-11-19)

- S3 fresh admission/preflight independently reviewed PASS_REVIEWED_PREFLIGHT_ONLY (18/18). Review: docs/acceptance/FACTOR_RECOVERY_R6_S3_PREFLIGHT_REVIEW_20261119.md.
- Current next authorized task: docs/tasks/FACTOR-RECOVERY-R6-S3-R5-PUBLISH-01.md. It permits exactly one S3 R5 publish case through the normal parent runner; stop for independent review afterwards. No S3 remaining scenarios or S4 yet.

## 2026-11-24 — R6 NEXT-21 C2 native implementation

- Owner-approved design: docs/tasks/FACTOR-RECOVERY-R6-S3-NEXT-20-GITHUB-ACTIONS-NATIVE-C2-PLAN.md and docs/design/FACTOR_RECOVERY_R6_C2_GITHUB_ACTIONS_VALIDATION_PLAN.md.
- Current implementation: six C2 native source/test files plus .github/workflows/r6-c2-native.yml. Status is PARTIAL / INDEPENDENT_REVIEW_PENDING; Python contract and workflow static checks pass, C compilation and GitHub CI are NOT_RUN.
- C2 remains NOT_ADMITTED_TO_RUN. The next step is independent diff review and completion of the remaining offline implementation gaps. Hosted CI dispatch, commit/push, Docker runtime, PG17/Worker and S3/S4 require their own explicit approvals.
