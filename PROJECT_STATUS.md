<a id="storage-retention-warmup-reuse-01-current"></a>

# 空间：STORAGE-RETENTION-01 与 WARMUP-REUSE-01 完成并通过 4/4 CI 全绿（本地库 90 GB → 6.1 GB，消除 10× 预热暂存写放大，生产默认开关全 `False`）

唯一任务：**STORAGE-WARMUP-01**。当前子任务 **STORAGE-RETENTION-AND-WARMUP-REUSE-CLOSEOUT**；当前状态 **`STORAGE_RETENTION_AND_WARMUP_REUSE_COMPLETE / CI_4_OF_4_SUCCESS / PRODUCTION_SWITCHES_FALSE`**。只在 `master` 工作。

承接 `FACTOR-10`（`03727fe8` / `072b1e20`）。本阶段最终代码与 CI 验收基线 SHA：**`9a1a5fb450b8639e4baa0f6c30c19330f33716e8`**（含阶段 1 迁移 `0059_publication_row_retention` 与清理基线 `92926e53159133833a11f6cd907c2d993b9dc226`、阶段 2 预热复用 `f2adc9e4` 及兼容修复 `9a1a5fb4`；全部 11 项优化/诊断开关默认仍保持 **`False`**，R1 合同接续至 [v11](docs/acceptance/r1_current_business_sources_v11.json)，历史 `r1 v2..v10`、`factor02 v1..v26`、`AST v1..v16` 原字节不变）。`9a1a5fb4` 四条 GitHub Actions CI 全部 **`attempt 1 SUCCESS`**：Main [51802914493](https://github.com/sssssssssh/ssh_stock/actions/runs/51802914493)（**`9,409 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.21%`**，前端 `23/23` 文件 `179/179` 通过，Alembic `current == heads == 0059_publication_row_retention`）、A4-1 [51802914516](https://github.com/sssssssssh/ssh_stock/actions/runs/51802914516)、A4-2 [51802914580](https://github.com/sssssssssh/ssh_stock/actions/runs/51802914580)、Publication V1.3 [51802914693](https://github.com/sssssssssh/ssh_stock/actions/runs/51802914693)。文档提交与代码 SHA 分开验收，不追填自身 SHA。

- **阶段 1（`STORAGE-RETENTION-01`）**：只读体检定位本地 `stock_db_local` 90 GB 中 **`84 GB`（93.3%）** 为终态 `data_publication_row` 永久锁死载荷（10 次发布累积 `5,569` 万行，其中 6 次 `ABORTED` 占 ~57 GB），且 PG17 仍用 `128MB/4MB` 默认内存。通过 Alembic 迁移 `0059_publication_row_retention`（仅允许事务局部 GUC 授权删除终态 `data_publication_row`，4 张审计表保持 100% 不可变）、分批清理服务与 CLI、以及 `docker-compose.local.yml` PG17 内存调优（`1GB/32MB/512MB/4GB`），经负责人确认后实测清理 `55,690,189` 行并 `VACUUM FULL`，本地库由 **`90 GB` 降至 `6,281 MB`（-93.2%）**，全部审计与正式业务表 100% 完整保留。
- **阶段 2（`WARMUP-REUSE-01`）**：新增 `backend/app/services/warmup_reuse.py` 并接入 `recalculation.py`（门控于 `recalculation_latency_optimization_enabled`，默认 `False`），在确认 0 脏区间、5 张上游派生公开表全交易日身份一致、边界行数一致且 4 张原始表无更新时跳过 250 天预热行重复暂存，任意异常严格 fail-closed 回退全量 250 天。隔离 PG17 端到端实测预热暂存行降至 **`0` 行**、7 张发布表 **100% 零差异等价**、3 项故障注入全拒绝复用。
- **四项独立结论与未闭环项**：代码保留=`YES`、隔离验证通过=`YES`、长期百万行 `-30%` 正式达标=`NO`（`PERFORMANCE_OPEN`）、生产默认启用=`NO`。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V11 execution_authorized=false`。入口：[阶段 1+2 验收报告](docs/acceptance/STORAGE_RETENTION_AND_WARMUP_REUSE_01.md#storage-retention-warmup-reuse-01-result)、[决策日志](DECISION_LOG.md#dec-20261226-storage-retention-warmup-reuse)、[路线图](PROJECT_ROADMAP.md)、[交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor10-part1-part2-current"></a>

# 空间：FACTOR-10（Part 1 + Part 2）常规热点优化入库并通过 4/4 CI 全绿（80 股端到端 -36.84%，生产默认开关全 `False`）

唯一任务：**BIZ-PERF-FACTOR-10**。当前子任务 **BIZ-PERF-FACTOR-10-PART1-PART2-CLOSEOUT**；当前状态 **`FACTOR10_PART1_PART2_COMPLETE / CI_4_OF_4_SUCCESS / PRODUCTION_SWITCHES_FALSE`**。只在 `master` 工作。

承接 `FACTOR-09` 收口（`d163a782` / `96ec24ad`）。本阶段代码与 CI 验收基线 SHA：**`03727fe8ccd694e167f30f6260e0e21d364e691a`**（包含 Part 1 `a31e905e5616083de766f11ffe511d85f15fc458`、Part 2 `2341b250701278f71f87a5db89de550173adfdff` 与治理锚点修复 `03727fe8`；全部 11 项优化/诊断开关默认均保持 **`False`**，零迁移/索引/金融公式改动，历史 `r1 v2..v10`、`factor02 v1..v26`、`AST v1..v16` 原字节不变）。`03727fe8` 四条 GitHub Actions CI 全部 **`attempt 1 SUCCESS`**：Main [51631959050](https://github.com/sssssssssh/ssh_stock/actions/runs/51631959050)（**`9,398 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.21%`**，前端 `23/23` 文件 `179/179` 通过）、A4-1 [51631959084](https://github.com/sssssssssh/ssh_stock/actions/runs/51631959084)、A4-2 [51631959108](https://github.com/sssssssssh/ssh_stock/actions/runs/51631959108)、Publication V1.3 [51631959272](https://github.com/sssssssssh/ssh_stock/actions/runs/51631959272)。文档提交与代码 SHA 分开验收，不追填自身 SHA。

- **已完成优化与 80 股隔离 PG17 实测**：在 `recalculation_latency_optimization_enabled`（默认 `False`）下完成 Part 1（`backend/app/services/factors/engine.py` 28 处 `groupby.transform(lambda)` 向量化为 Cython `groupby(..., sort=False).rolling/.shift`）与 Part 2（`backend/app/repositories/calculation_frame.py` `result.partitions()` 元组直建 DataFrame 替代 `result.mappings()` 逐行字典构造），OFF 路径原样保留。80 股常规场景隔离 PG17 三臂对照（`arm_a_base` vs `arm_b_f10_vec`）：端到端等待 **`46.9361 s → 29.6427 s`（`-17.2934 s / -36.84%`）**，`factors_compute` **`6.3051 s → 2.1374 s`（`-66.10%`）**，Python `gc_gen2` **`41x/4285.9 ms → 29x/2982.1 ms`（`-1.30 s`）**，App RSS `298.23 → 298.16 MiB`，PG `temp=0`，**10/10 表业务输出 100% 等价**。
- **四项独立结论与未闭环项**：代码保留=`YES`、80 股隔离常规对照通过=`YES`、长期正式达标=`NO`、生产默认启用=`NO`；不替代百万行 1/3/12 月 `-30%` 长期性能合同（仍 `PERFORMANCE_OPEN`）；历史 4 次发布超时与 1 次范围核对超时继续 OPEN，用户现场开关状态仍 `UNKNOWN`。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V10 execution_authorized=false`。入口：[FACTOR-10 验收报告](docs/acceptance/BIZ_PERF_FACTOR_10_PART1_PART2.md#factor10-part1-part2-result)、[决策日志](DECISION_LOG.md#dec-20261225-factor10-part1-part2)、[路线图](PROJECT_ROADMAP.md)、[交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor09-closeout-01-current"></a>

# 空间：FACTOR-09 工程与可靠性成果收口入库（4/4 CI 全绿，生产默认开关全 `False`），转向 F03/F04/F08 现场评估与 FACTOR-10 常规热点

唯一任务：**BIZ-PERF-FACTOR-09**。当前子任务 **BIZ-PERF-FACTOR-09-CLOSEOUT-01**；当前状态 **`FACTOR09_ENGINEERING_CLOSEOUT_COMPLETE / CI_4_OF_4_SUCCESS / PRODUCTION_SWITCHES_FALSE`**。只在 `master` 工作。

承接 `FACTOR-08-R1`（`9d23e1f7`）。本阶段最终代码基线 SHA：**`d163a78221c2fcb0b06f4e04b41deef1a01c34bc`**（前序主体提交 `b1922ec63b1db7bfcfc9cdd94ef3a34faeb791df`，补齐诊断时钟与发布预算 `monotonic()` 隔离；全部 11 项优化/诊断开关默认均保持 **`False`**，零迁移/索引/策略公式改动）。合同接续至 [R1 v10](docs/acceptance/r1_current_business_sources_v10.json)（`execution_authorized=false`），历史 `r1 v2..v9`、`factor02 v1..v26`、`AST v1..v16` 原字节不变。`d163a782` 四条 GitHub Actions CI 全部 **`attempt 1 SUCCESS`**：Main [51584162177](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162177)（`47m 35s`）、A4-1 [51584162525](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162525)、A4-2 [51584162189](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162189)（`7m 50s`）、Publication V1.3 [51584162342](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162342)。文档提交与代码 SHA 分开验收，不追填自身 SHA。

- **已落库并验证通过的工程能力**：（1）`CANCEL-LOCK-01` 取消请求防阻塞（有界锁等待 + HTTP 409 忙态合同 + 前端适配）；（2）原子发布精确语句级归因与未确认提交防误报 `PUBLISHED`；（3）`data_publication.py` 强类型/`int4`/`int8` 范围/载荷/SQL `CASE` 短路键校验加固（隔离 PG17 12/12 反例与 19/19 完整生产发布/取消回滚/异常拒绝生命周期通过，保留合法旧空键墓碑）；（4）本地 Docker 开发编排（`docker-compose.local.yml`、`docs/runbooks/local_docker.md`）。
- **FETCH-01-R5 性能定论（停止该分支继续投入）**：隔离 PG17 80 股双向配对首次测得常规场景差值——`publication_entity_lookup_optimization_enabled` 在尖峰对照省 **`-27.9407 s (-46.38%)`**，但双臂常规对照仅省 **`-0.4978 s (-1.49%)`**（整库 `blks_hit +0.68%` 触发原严门禁止步）。保留其作为默认 `False` 的尾延迟护盾代码，不再推进 R6/160 股。
- **四项独立结论与未闭环项**：代码保留=`YES`、实验通过=`NO`、正式达标=`NO`、生产启用=`NO`；历史 4 次发布超时与 1 次范围核对超时继续 OPEN，用户现场状态仍 `UNKNOWN`，百万行 1/3/12 月 `-30%` 长期合同仍 `PERFORMANCE_OPEN`。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V10 execution_authorized=false`。入口：[收口验收报告](docs/acceptance/BIZ_PERF_FACTOR_09_CLOSEOUT.md#factor09-closeout-01-result)、[决策日志](DECISION_LOG.md#dec-20261224-factor09-closeout)、[路线图](PROJECT_ROADMAP.md)、[交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor08-r1-review-fix-01-current"></a>

# 空间：FACTOR-08-R1 独立审阅整改（P0-1/P0-2/P1）完成，历史 12/12 成果保留，待复审

唯一任务：**BIZ-PERF-FACTOR-08**。当前子任务 **BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01**；当前状态 **`FACTOR08_R1_REVIEW_FIX_READY / NO_NEW_WAVE / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

起点基线 `b57244b80e81ac6decbdfce474568ef008e2adce`（FACTOR-08 文档收口，4/4 CI `attempt 1 SUCCESS`）。本轮 R1 代码修复 SHA：**`f9c78234a29e2d64fd2b76d318ddcc521b46cc3f`**（仅改 `scripts/factor02_runner.py`、`backend/app/services/factors/engine.py`、合同与回归测试；OFF 路径与生产默认开关全部保持 **`False`**，未启动新 12-Arm 正式实验）：
- **P0-1（`factor02_runner.py:build_plan()` 业务来源分派）**：RED 复现洁净 `b57244b` 上 `build_plan("factor08-compare", ...)` 错查 `factor03_business_sources_verified` 报 `F02_CHECKOUT_IDENTITY`；修复为按模式精确分派（`factor08-compare → factor08_business_sources_verified`，`factor03/04/05/06-compare → factor03_business_sources_verified`，`baseline → business_sources_verified`，`smoke` 保持不变）。洁净 `f9c78234` 真实 `repository_facts()` 返回 `pinned_sources_verified=true`、`business_sources_verified=false`、`factor03_business_sources_verified=false`、`factor08_business_sources_verified=true`。宿主机定向/合同/治理套件 **`680 passed`**。
- **P0-2（`factors/engine.py:_max_drawdown60_output_only()` 非有限值边界）**：在锁定 App 镜像 `ssh-stock-factor-recovery-app:20261117-01`（`pandas 3.0.5 / numpy 2.3.3`，`cpu=False/True`）RED 复现 `+inf → -1.0`、`-inf → -inf`（vs OFF `None`）；修复为 `np.isfinite(window).all()`，新增首/中/尾/滑出/零值/负值/59-60-61 行/跳过内核/取消/S5 边界回归，锁定容器套件 **`42 passed`**（`check_exact=True`）。
- **P1（Wave `c4b47157` 只读 PG CPU & 内存峰值勘误）**：全部原始 Wave 文件原字节未改；正式撤回原“Medium ON PG CPU `+21.82%`”累计口径结论，给出相邻 Arm 近似差值（Medium OFF `38.210s` vs ON `37.777s`，`-1.13%`，附跨轮活动限制声明；Small OFF `8.282s` vs ON `8.349s`，`+0.81%`），并明确共享 PG cgroup `memory.peak`（`490.58 → 1,229.50 MiB`）不可独立判定单轮峰值，据此限定原“五层门禁全部通过”适用范围。
- **合同接续**：新增 [v26](docs/acceptance/factor02_measurement_sources_v26.json) 与 [AST v16](docs/acceptance/factor02_safety_ast_contract_v16.json)（9 模块 210 函数，0 删除）；`v25`、`AST v15`、`R1 v9`（未列 `factors/engine.py`）及全部历史合同原字节不变。文档提交与代码 SHA 分开验收，不追填自身 SHA。

**三类状态严格区分**：（1）历史 FACTOR-08 12/12 性能成果保留（Small `-17.70%`、Medium `-23.50%`、因子引擎 `-23.33%`）；（2）本轮 R1 P0-1/P0-2/P1 工程整改全部通过；（3）用户现场状态仍为 **`UNKNOWN`**，生产默认开关全 `False`，百万行 1/3/12 月 `-30%` 合同仍为 **`PERFORMANCE_OPEN`**。Docker 现场：`0` 运行中容器（总保留 `153` 容器/`35` 卷，`factor02-active.lock` 不存在）。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false`。入口：[R1 任务](docs/tasks/BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01.md)、[R1 验收](docs/acceptance/BIZ_PERF_FACTOR_08_R1_REVIEW_FIX.md#factor08-r1-review-fix-01-result)、[F08 验收含 P1 勘误](docs/acceptance/BIZ_PERF_FACTOR_08_RECALCULATION_LATENCY.md#factor08-recalculation-latency-01-result)、[交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor08-recalculation-latency-01-current"></a>

# 空间：FACTOR-08 因子计算与完整补算提速 12/12 单变量五层全通过，待独立审阅

唯一任务：**BIZ-PERF-FACTOR-08**。当前子任务 **BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01**；当前状态 **`FACTOR08_RECALCULATION_LATENCY_REVIEW_READY / WAVE_12_OF_12_PASS / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

起点基线 `c8fdb750a99780d1658ac98bbc9758fd3109bfb6`（F07-R2 文档 4/4 CI 全绿）。正式 Wave 执行 SHA：**`e36880a6de0c3d9e498e412fdf079018364815d5`**（仅改允许的 8 个 `backend/` 文件：新增默认 `False` 开关 `recalculation_latency_optimization_enabled`、`EXECUTION_SCHEMA_V4` 向后兼容 `v1`–`v3`、以及 B1/B2/B3 最小优化集合，OFF 路径与生产默认行为零改动，零迁移/索引/配置改动）；隔离修复 SHA：**`b69dbb00632ce5448b152a3b7650495338fbbcfe`**（仅拆分 `FACTOR08_ALLOWED_BUSINESS_PATHS` 与 `FACTOR03_ALLOWED_BUSINESS_PATHS` 修复 `e36880a` Main CI `49713229053` 暴露的 F03 负例测试，`backend/` 业务代码零字节变化；`e36880a` A4-1 `49713228880`、A4-2 `49713229096`、Publication `49713229146` 已全 `attempt 1 SUCCESS`）。合同接续至 [v25](docs/acceptance/factor02_measurement_sources_v25.json)、[AST v15](docs/acceptance/factor02_safety_ast_contract_v15.json)（210 函数）与 [R1 v9](docs/acceptance/r1_current_business_sources_v9.json)，历史合同原字节不变。文档与代码分开提交验收，不追填自身 SHA。

正式单变量配对 Wave **`c4b47157-a198-428b-b663-f77112af7db5`**（`factor08-compare`，固定 F03=ON、F04=ON、F05=OFF、F06=OFF，仅切换 F08 `OFF` vs `ON`；启动前 `HOST_FREE_GIB=16.26 GiB`，耗时 `25m 23s`）**一次达成 12/12 `COMPLETE`，五层门禁全部 PASS**：
- **因子专项（PASS）**：Medium `engine.factors.compute` **`14.180s → 10.872s`（-23.33%，目标 >=20%）**，`factor.total` **`46.648s → 42.999s`（-7.82%，目标 >=5%）**；日更单日回撤窗口 `-99.60%`（`37,200→150`）、Small/Medium 月块 `-92.20% / -92.22%`。
- **用户等待（PASS）**：Small E2E **`32.065s → 26.390s`（-17.70%，3/3 对改善，目标 >=5%）**；Medium E2E **`105.252s → 80.513s`（-23.50%，净省 24.739s，3/3 对改善，目标 >=10%）**；Medium `trend.total` `-53.53%`（引擎 `-91.44%`），`opportunity.total` `-57.75%`（引擎 `-83.88%`）。
- **等价、资源与安全（PASS）**：12/12 组内及跨 F06 金融输出 **100% 字节一致**，业务 SQL 次数 0 增加，`candidate.lookup` `-1.23%` 无反弹，App RSS `+7.31% <= +10%`，PG 峰值内存与临时溢写 `0.00%` 持平，App CPU `-26.49%`；12/12 安全退出全确认（总保留 `153` 容器/`35` 卷，运行中 `0`，锁已释放）。

**结论**：因子计算变快（PASS）、完整补算变快（PASS）、用户现场未验证（`UNKNOWN`，已交付独立 F03/F04 启用核验卡，生产默认全 `False`）。停止交 ChatGPT 独立审阅，不替代百万行 `-30%` 正式验收（`PERFORMANCE_OPEN`）。`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false`。入口：[任务](docs/tasks/BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01.md)、[验收](docs/acceptance/BIZ_PERF_FACTOR_08_RECALCULATION_LATENCY.md#factor08-recalculation-latency-01-result)、[交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor07-r2-candidate-exact-lookup-01-current"></a>

# 空间：FACTOR-07-R2 候选等值查询优化实测回退停机（生产默认保持 `False`），待独立审阅

唯一任务：**BIZ-PERF-FACTOR-07-R2**。当前子任务 **BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01**；当前状态 **`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

起点基线 `b36fd8d8a806f97d3d028ec5ea77958fd996ca4d`。代码执行 SHA：**`6c73e6ebc8f8e28fde6e3013386497d19970f9b1`**（仅改 `backend/app/services/data_publication.py` ON 门控分支，OFF 路径与生产默认 `publication_candidate_lookup_optimization_enabled=False` 保持不变，零迁移/索引/配置改动；同步完成 P0 自动性能门禁修复 `scripts/factor07_r2_perf_gate.py`、`R3` 勘误 `483,650`、历史 `ExitCode=137` 只读根因分析与 `PROJECT_STATUS.md` 归档瘦身至 `48.02 KiB <= 160 KiB`）。合同接续至 [R1 业务来源 v8](docs/acceptance/r1_current_business_sources_v8.json)，[v24](docs/acceptance/factor02_measurement_sources_v24.json)、[AST v14](docs/acceptance/factor02_safety_ast_contract_v14.json) 与全部历史合同原字节不变。代码提交 4/4 GitHub Actions CI 全 `attempt 1 SUCCESS`：Main [49584023950](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023950)（**`9308 passed, 1 skipped, 0 failed`**，覆盖率 **`90.04%`**）、A4-1 [49584023875](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023875)、A4-2 [49584023758](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023758)、Publication V1.3 [49584023968](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023968)。文档与代码分开提交验收，不追填自身 SHA。

在洁净 `6c73e6e` 上启动唯一一组 `factor06-compare` 正式单变量配对 Wave **`9e4259d6-be6d-43c0-b917-af1aa7062254`**（完成 7/12 Arms：Small 6/6 + Medium Arm 7 ON；Arm 8 前检因 `host_ram_free = 9.56 GiB < 11.0 GiB` 安全触发 `F02_RESOURCE_DEFERRED` 关闭，未启动替代 Wave）：
- **实测结果与根因**：`B1_BOUND_JSONB_ARRAY_SAOP` 虽将临时溢写降至 `6.43 / 17.25 MiB`（`-82.48% / -99.64%`），但真实业务新表缺统计信息（`reltuples=-1`）下 PG17 误选二级索引 `idx_publication_row_entity` 并执行 `O(N × 500)` CPU 线性 JSONB 过滤，导致 Small E2E **`33.929s → 60.571s`（+78.53%）**、`candidate.lookup` `0.927s → 27.147s`；Medium Arm 7 ON 达 **`250.256s`**（`trade_status` 独占 `122.37s`，PG CPU `313.68s`）。
- **等价与安全**：7/7 已完成 Arms 金融输出组内及对比 FACTOR-06 **100% 字节一致**，0 错配/0 泄漏，7/7 `SUCCESS / PUBLISHED / LEASE_REVOCATION=CONFIRMED / SESSION_DRAIN=CONFIRMED`；诊断双容器均优雅退出 `ExitCode=0`；退出后运行中容器 `0`、总保留 `140` 容器/`34` 卷（`+10 ≤ +15`、`+2 ≤ +2`，历史零删除）、运行锁已释放。

**结论**：定级 **`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`**，**生产默认保持 `False`**；纯 SQL 候选查询方案（`V11`/`RowCompareExpr`/`B1`）已充分验证止步于无索引/统计改动的 PG17 边界。停止交 ChatGPT 独立审阅，建议 **FACTOR-08** 转向更高收益的 Python 计算热点（`trend.total 20.4s` + `opportunity.total 18.1s`）。`FACTOR-08=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7/V8 execution_authorized=false`。入口：[任务](docs/tasks/BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01.md)、[验收](docs/acceptance/BIZ_PERF_FACTOR_07_R2_CANDIDATE_EXACT_LOOKUP.md#factor07-r2-result)、[交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor07-candidate-lookup-index-bound-fix-01-current"></a>

# 空间：FACTOR-07 第一阶段 PG17 `RowCompareExpr` 证伪停机（零代码修改），待审

唯一任务：**BIZ-PERF-FACTOR-07**。子任务 **BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01**；状态 **`STAGE1_SQL_VERIFICATION_FAILED_STOP / NO_CODE_CHANGE / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

起点 `095a30ad6c4923ef816bac0b65b8e9057d9cb4c0`。在隔离 PG17.12（1 PG + 1 App + 1 卷 + 1 内部网，已停止）完成 22 组场景（R1/R2/R3 47K、9K 未提交、非单调分块锯齿 Batch 1–6、多自然键/Tombstone）对 OFF/V11/`RowCompareExpr` 的 `EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)` 实测：22/22 结果等价且全命中 `pk_data_publication_row`、0 临时块、0 Sort；**但门禁 #3/#4 失败**——PG17 B-tree 对双侧 `ROW(table_name, row_key) >= ... AND <= ...` 未以上界 `<=` 终止扫描，非单调 miss 仍扫尽该表叶页（R1/R2/R3 47K `6,241–6,397 ms` / `270k–527k` hits，OFF `3.26–3.50 ms`；9K `1,135.75 ms`；锯齿 `2.96→183.57 ms`）。

执行停止门禁：**0 行业务代码修改**、无迁移/12 轮实验、生产开关全 `False`；同步修正 FACTOR-06 临时文件诊断与正式口径。交 ChatGPT 独立审阅后定下一步。`FACTOR-08=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false`。入口：[任务](docs/tasks/BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01.md)、[验收](docs/acceptance/BIZ_PERF_FACTOR_07_CANDIDATE_LOOKUP_INDEX_BOUND_FIX.md#factor07-stage1-result)、[交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor06-pg-query-optimization-01-current"></a>

# 空间：FACTOR-06 PG17 临时溢写消除 -99.64%，12/12 单变量实测收口（局部达标、E2E 未达目标），待独立审阅

唯一任务：**BIZ-PERF-FACTOR-06**。当前子任务 **BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01**；当前状态 **`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET / WAVE_COMPLETE / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

承接 FACTOR-05（Wave `1afa2889`，代码 `4fe2731a`/文档 `d93d2250`）。业务提交 SHA `7c91221680f50ba153c8c80235b934bc5041facd`（仅改 3 个 `backend/` 文件：`config.py` 默认 `False` 开关 `publication_candidate_lookup_optimization_enabled`、`calculation_policy.py` 向后兼容 `v3` 持久化、`data_publication.py` 门控 `V11` SQL；`config/`、`migrations/` 零改动）；执行 SHA `afcc2fcfc3ac3bdbc545c0d3744f7f4c1f478129`（仅修复 `checkout_snapshot` 1,787 文件 9p 启动 30s 超时，业务零改动）。合同接续至 [v24](docs/acceptance/factor02_measurement_sources_v24.json)、[AST v14](docs/acceptance/factor02_safety_ast_contract_v14.json)（210 函数）与 [R1 v7](docs/acceptance/r1_current_business_sources_v7.json)，历史合同原字节不变。两次代码提交 4/4 CI 全 `attempt 1 SUCCESS`：`7c912216` Main [48578093257](https://github.com/sssssssssh/ssh_stock/actions/runs/48578093257)（`9296 passed/1 skipped/90.03%`）、A4-1/A4-2/Pub `48578093355/48578093311/48578093186`；`afcc2fcf` Main [48599422471](https://github.com/sssssssssh/ssh_stock/actions/runs/48599422471)（`9300 passed/1 skipped/90.03%`）、A4-1/A4-2/Pub `48599422465/48599423285/48599423869`。文档与代码分开提交验收，不追填自身 SHA。

P0 隔离 PG17 归因与 `work_mem`（`4/8/16/32MB`）矩阵证实：98%–99.6% 临时溢写来自 `_lookup_batch()` 在空表/陈旧统计下将 `data_publication_row` 置入 `Hash Left Join` 内表（亦解释 FACTOR-04 ON 反弹悖论），`work_mem=4MB` 为放大器而非根因。在洁净 `afcc2fcf` 上严格单变量运行 `factor02_runner factor06-compare`（固定 `source_verify=ON`、`factor_cpu=ON`、`factor_input_reuse=OFF`、`work_mem=4MB`），正式 Wave **`540fecc3-cc8d-4f96-a65a-6f7d9c383820`**（`1698.797s/28800s`，VHDX `+0.2188 GiB`，证据 `7.11 MiB`，空闲内存 `10.71–12.21 GiB`）**12/12 `COMPLETE`**（前置未完成 Wave `2644352e`、`7c357aba` 已封闭保留不混入）：
- **PG17 临时溢写（PASS，目标 ≥-50%）**：Small `90/255.80 MiB → 2/6.43 MiB`（`-97.78%/-97.49%`）；Medium **`1,377/4,761.18 MiB → 3/17.25 MiB`（`-99.78%/-99.64%`）**，`tup_fetched -61.29%`、`tup_returned -48.15%`。
- **分阶段 lookup 与 E2E 未达门禁根因**：`trade_status` 降 `-78.11%`（`2.970→0.650s`）、`trend` lookup 降 `-82.71%`（`4.128→0.714s`）；但 `V11` 分列范围使 PG17 B-tree 上界 `row_key <= K` 退化为 `Filter`，致非 `row_key` 序分块写入的 `factor.total`（`6.006→10.099s`）与 `opportunity.total`（`0.269→2.251s`）每块锯齿抵消收益。Medium 汇总 lookup `+1.23%`（未达 `-30%`），Small/Medium E2E `34.223→34.172s`（`-0.15%`）/ `107.772→107.677s`（`-0.09%`）（未达 `-5%/-10%`，无 >3% 回退，零内存膨胀）。
- **等价与安全**：12/12 金融输出组内及跨 F02/F03/F04/F05 **100% 一致**，0 错配/0 泄漏/0 死锁，12/12 排空/删库/Lease 撤销确认、0 `.pending`、0 OOM；退出后运行中容器 0、总保留 `128` 容器/`31` 卷（历史零删除）、锁已释放。

**结论**：定级 **`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`**，**生产默认保持 `False`（暂不建议开启）**。停止交 ChatGPT 独立审阅，建议 **FACTOR-07** 以组合 `RowCompareExpr` `(c.table_name, c.row_key) >= ... AND <= ...` 补齐 B-tree 上界停止键，彻底释放 lookup 与 Medium E2E 收益。`FACTOR-07=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false`。入口：[任务](docs/tasks/BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01.md)、[验收](docs/acceptance/BIZ_PERF_FACTOR_06_PG_QUERY_OPTIMIZATION.md#factor06-pg-query-optimization-01-result)、[交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor05-input-reuse-01-current"></a>

# 空间：FACTOR-05 因子输入复用 12/12 单变量实测收口（局部读取达标、整体未达目标），待独立审阅

唯一任务：**BIZ-PERF-FACTOR-05**。当前子任务 **BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01**；当前状态 **`FACTOR05_LOCAL_READ_PASS_E2E_NOT_MET / WAVE_COMPLETE / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

承接 FACTOR-04 因子引擎 CPU 优化（Wave `099b90ad`，代码 `23dcf985` / 文档 `158040d0`）。本轮候选代码执行 SHA：**`4fe2731a4be67ab80a9747faa31a9777c904f398`**（`backend/`、`config/`、`migrations/` 较 FACTOR-04 零改动，生产默认优化开关全部保持 `False` 未改；仅最小适配 `factor05-compare` 单变量模式与零侵入被动分块复用/`input_verify`/`pg_stat_database` 观测）。合同接续至 [v22 来源合同](docs/acceptance/factor02_measurement_sources_v22.json)、[AST v12](docs/acceptance/factor02_safety_ast_contract_v12.json)（9 模块 209 函数，0 删除），[R1 业务来源 v6](docs/acceptance/r1_current_business_sources_v6.json) 保持不变，全部历史合同（`v1`–`v21`、`AST v1`–`v11`、`r1 v2`–`v6`）原字节不变。候选代码四条 GitHub Actions CI 全部 **`attempt 1 SUCCESS`**：Main [48497405424](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405424)（直接核验 **`9222 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**，Ruff 全绿）、A4-1 [48497405606](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405606)、A4-2 [48497405617](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405617)、Publication V1.3 [48497405465](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405465)。最终文档提交与代码 SHA 严格分开并单独核验 4/4 CI，不追填自身 SHA。

源码审计证实 `factor_input_reuse_enabled`（`FactorInputWindow`）实现完整且根任务隔离、零跨任务缓存、零 DataFrame 原地污染。在洁净 SHA `4fe2731a` 上以严格单变量协议（固定 `source_verify_optimization_enabled=true`、`factor_cpu_optimization_enabled=true`，其余 4 项开关固定 `false`，仅切换 `factor_input_reuse_enabled` `false` vs `true`）运行 `factor02_runner factor05-compare`，正式 Wave **`1afa2889-7c15-475c-9334-6121df5268e1`**（耗时 `1786.734s / 28800s`，VHDX `+0.469 GiB`，证据 `7.16 MiB`，宿主机可用内存 `11.74–12.90 GiB`）**一次完整达成 12/12 `COMPLETE`**：
- **第一层（因子输入读取 — PASS）**：Small `read.factors.*` **`4.033s → 0.901s`（-77.67%, 3/3 配对）**、因子块 SQL 读取行数 `-86.19%`（复用 `458,258` 行）；Medium `read.factors.*` **`14.218s → 2.384s`（-83.23%, 3/3 配对）**、因子块 SQL 读取行数 `-87.34%`（复用 `1,624,506` 行）；App 进程 CPU 降 `-10.67% / -14.00%`；缓存峰值仅 `1.49 / 4.52 MiB`，App RSS 增幅仅 `+0.04% / +2.30%`。
- **第二层（端到端耗时 — 未达 -5% 目标）**：Small `wall_seconds` **`32.592s → 33.405s`（+2.49%）**；Medium `wall_seconds` **`109.513s → 108.491s`（-0.93%）**。精确归因证实 `FactorInputWindow._verify()` 每块及发布前重复执行 `LOCK TABLE` + 6 条扩张窗口 `to_jsonb` SHA256 哈希校验（Small 14 次 `3.319s` 抵消读取节省 `-3.132s` 的 106%；Medium 16 次 `11.854s` 抵消读取节省 `-11.834s` 的 100.2%），同步推高 SQL 执行总耗时 `+82.86% / +45.81%` 与 PG CPU `+31.40% / +26.04%`。
- **第三层（候选查询与 PG17 临时溢写突破发现）**：`candidate.lookup` 次数与耗时未受复用开关改善（Medium `16.860s → 17.045s`，`696` 次，`24.22→24.49 ms/次`）；终态 `pg_stat_database` 快照证实 12/12 `deadlocks=0`、`conflicts=0`、缓冲命中 `>99.998%`，但 Medium 单轮在 `work_mem=4MB` 下产生 **`1,849` 个临时文件 / `6.30 GiB` 临时磁盘溢写**（ON `1,867` 个 / `6.80 GiB`），且与 `candidate.lookup` 耗时呈 1:1 强相关。
- **全量等价与安全退出**：12/12 `SUCCESS / PUBLISHED / CONFIRMED`，与 FACTOR-04 `099b90ad`、FACTOR-03 `e07b67ff`、FACTOR-02 `181fb70d` 全部 10 张业务表摘要 **100% 字节一致**，12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM；退出后运行中容器 0、总保留 109 容器 / 27 卷（历史资源零删除）、运行锁已释放。

**结论**：按冻结三层标准正式定级为 **`LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`（局部优化成功、整体收益未达目标）**，**当前不建议在生产启用 `factor_input_reuse_enabled`**。本轮停止等待 ChatGPT 独立审阅，强烈建议 **FACTOR-06** 优先开展数据库查询、`candidate.lookup` 与 `6.30 GiB` 临时溢写专项诊断优化（及轻量替代 `_verify()` 评估）；不自动启动 FACTOR-06 或百万行级实验。长期百万行 / 1-3-12 月配对 -30% 目标保持 **`PERFORMANCE_OPEN`**；`FACTOR-06=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false`。入口：[本轮任务](docs/tasks/BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01.md)、[FACTOR-05 验收记录](docs/acceptance/BIZ_PERF_FACTOR_05_INPUT_REUSE.md#factor05-input-reuse-01-result)、[FACTOR-04 验收记录](docs/acceptance/BIZ_PERF_FACTOR_04_CPU_OPTIMIZATION.md#factor04-cpu-optimization-01-result)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor04-cpu-optimization-01-current"></a>

# 空间：FACTOR-04 因子引擎 CPU 优化 12/12 单变量配对达标，待独立审阅

唯一任务：**BIZ-PERF-FACTOR-04**。当前子任务 **BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01**；当前状态 **`FACTOR04_CPU_OPTIMIZATION_REVIEW_READY / WAVE_COMPLETE / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

承接 FACTOR-03 重复源码检查优化（Wave `e07b67ff`，代码 `256963ce` / 文档 `7319e518`）。本轮候选代码执行 SHA：**`23dcf985b1054ed1d402710d4c6905d2df45d3d2`**（相比冻结业务 `4f78d020` 仅 3 个允许的 `backend/` 文件有改动：`config.py`、`calculation_policy.py`、`factors/service.py`；`engine.py`、`data_publication.py`、`config/`、`migrations/` 零改动；生产默认优化开关全部保持 `False` 未改）。合同接续至 [v21 来源合同](docs/acceptance/factor02_measurement_sources_v21.json)、[AST v11](docs/acceptance/factor02_safety_ast_contract_v11.json)（9 模块 208 函数，0 删除）与 [R1 业务来源 v6](docs/acceptance/r1_current_business_sources_v6.json)，全部历史合同（`v1`–`v20`、`AST v1`–`v10`、`r1 v2`–`v5`）原字节不变。候选代码四条 GitHub Actions CI 全部 **`attempt 1 SUCCESS`**：Main [48473730351](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730351)（**`9216 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**，Ruff 全绿，`test 63/63`）、A4-1 [48473730394](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730394)、A4-2 [48473730410](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730410)、Publication V1.3 [48473730423](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730423)。最终文档提交与代码 SHA 严格分开并单独核验 4/4 CI，不追填自身 SHA。

本轮先完成 FACTOR-03 三项遗留问题整改：（1）**B1 源码并发安全边界**：在 `calculation_policy.py` 补齐 POSIX `O_DIRECTORY|O_NOFOLLOW` `dir_fd` 安全遍历、读后目录项/inode 复核与 `st_ctime_ns`/读后 `lstat` 校验，确定性复现并关闭全部 7 类场景（RED 3 fail → GREEN 8/8 PASS，Linux CI 真实符号链接与原子替换全绿）；（2）**B2 ExecutionPolicy 开关持久化**：引入向后兼容的 `v1`/`v2` 元数据区分（无 DB 迁移），新任务以 `v2` 显式持久化 `source_verify_optimization_enabled`，重启严格拒绝 OFF↔ON 互串与 `v2` 缺键，历史 `v1` 遇 OFF 原样保留、遇 ON 拒绝（RED 4 fail → GREEN 8/8 PASS）；（3）**B3 首次 Main CI (`48333405236` #1) 调查**：直接取证原始 JUnit 与安全错误产物，确认系无关历史测试 `test_perf03_lnx_offline_supervisor.py:693` 在托管 Runner CPU 抖动下命中 `child.wait(timeout=.5)` 报 `TimeoutExpired`，严禁放宽断言/超时，未改测试代码。此外同步修复试运行暴露的 App 正常退出瞬间并发 `docker exec` 收到 `SIGKILL 137` 的监督器时序竞态（+8 回归测试）。

经源码审计确认 `factor_cpu_optimization_enabled` 为有效开关（控制 `engine.py` 中 `max_drawdown60` NumPy 零拷贝窗口与 `_assign_eligibility` 向量化布尔掩码两处热循环，股票隔离 100% 保持）。在洁净 SHA `23dcf985` 上以严格单变量协议（固定 `source_verify_optimization_enabled=true`，其余 5 项开关固定 `false`，仅切换 `factor_cpu_optimization_enabled` `false` vs `true`）运行 `factor02_runner factor04-compare`，正式 Wave **`099b90ad-d09f-444b-87d9-4728cea79f41`**（耗时 `1941.546s / 28800s`，VHDX `+0.500 GiB`，证据 `6.91 MiB`）**完整达成 12/12 `COMPLETE`**（前置中止/延期 Wave `e7a7dd09`、`39af9e10` 已封闭保留，严禁混入正式统计）：
- **Small（3 OFF + 3 ON）**：业务端到端中位 **`47.587s → 31.971s`（-32.81%）**（对比 F02 基线累计 **-71.68%**）；`engine.factors.compute` **`20.061s → 4.503s`（-77.55%, 4.46×）**；`factor.total` `-51.45%`；App 进程 CPU `-42.80%`；App 内存峰值 `227.31 → 228.96 MiB`（`+0.73%`，持平）。
- **Medium（3 OFF + 3 ON）**：业务端到端中位 **`154.401s → 106.687s`（-30.90%）**（对比 F02 基线累计 **-54.37%**）；`engine.factors.compute` **`69.075s → 14.746s`（-78.65%, 4.68×）**；`factor.total` `-50.05%`；App 进程 CPU `-42.79%`；App 内存峰值 `371.06 → 370.93 MiB`（`-0.04%`，零增长）；PG 内存峰值 `1218.54 == 1218.54 MiB`。
- **全量正确性、安全退出与次生发现**：12/12 `SUCCESS / PUBLISHED / CONFIRMED`，OFF vs ON 及跨 Wave 对比 FACTOR-03 `e07b67ff` 与 FACTOR-02 `181fb70d` 全部 10 张业务表摘要、业务 SQL 次数（`5,998 / 8,900`）与读写行数 **100% 字节一致**；12/12 排空/删库/Lease 撤销确认、0 `.pending`、0 OOM；退出后运行中容器 0、运行锁释放、总保留 96 容器 / 26 卷（历史资源零删除）。Medium ON 观测到因因子块提速导致 PG17 块间突发争用，使跨阶段 `candidate.lookup` 上升 `+7.28s`（`9.403s → 16.678s`，696 次不变），净收益仍达 `-47.71s`（`-30.90%`）。

优化后 `engine.factors.compute` 已从 #1（`45.23%`）降至 #3（`13.82%`），Medium ON（`106.687s`）新 TOP5 瓶颈转为 **趋势 `trend.total`（`20.421s / 19.14%`）**、**`opportunity.total`（`18.052s`）与跨阶段 `candidate.lookup/store`（`16.678s + 7.039s`，lookup 放大 12.14×）**、`engine.factors.compute`（`14.746s`）、`read.factors.*`（`14.021s`，对应未实测开关 `factor_input_reuse_enabled`）与剩余源码校验/交易状态（`9.370s / 7.680s`）。本轮停止等待 ChatGPT 独立审阅，决定是否立项 `FACTOR-05`（推荐先单变量实测 `factor_input_reuse_enabled` 并剖析 `candidate.lookup` 与 `trend.total`）及评估开关转正；不自动启动 FACTOR-05 或百万行级实验。长期百万行 / 1-3-12 月配对 -30% 目标保持 **`PERFORMANCE_OPEN`**；`FACTOR-05=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false`。入口：[本轮任务](docs/tasks/BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01.md)、[FACTOR-04 验收记录](docs/acceptance/BIZ_PERF_FACTOR_04_CPU_OPTIMIZATION.md#factor04-cpu-optimization-01-result)、[FACTOR-03 验收记录](docs/acceptance/BIZ_PERF_FACTOR_03_SOURCE_VERIFY.md#factor03-source-verify-optimization-01-result)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor03-source-verify-optimization-01-current"></a>

# 空间：FACTOR-03 重复源码检查优化 12/12 配对验收达标，待独立审阅

唯一任务：**BIZ-PERF-FACTOR-03**。当前子任务 **BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01**；当前状态 **`FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY / WAVE_COMPLETE / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

承接已通过 ChatGPT 独立审阅（`FACTOR02_BASELINE_INDEPENDENT_REVIEW_PASS`）的 FACTOR-02 9/9 正式性能基线（Wave `181fb70d`，代码 `a77541ea` / 文档 `92a45c99`）。本轮候选代码执行 SHA：**`256963ce3a0d0c6fca2193c1330898e2a7190a89`**（仅修改允许的 3 个 `backend/` 文件：`backend/app/core/config.py`、`backend/app/services/calculation_policy.py`、`backend/app/services/factors/service.py`；`data_publication.py`、`config/`、`migrations/` 零改动；`source_verify_optimization_enabled` 默认保持 `False`，既有 6 项性能优化开关全部 `false`）。合同接续至 [v19 来源合同](docs/acceptance/factor02_measurement_sources_v19.json)、[AST v9](docs/acceptance/factor02_safety_ast_contract_v9.json)（9 模块 208 函数，0 删除）与 [R1 业务来源 v5](docs/acceptance/r1_current_business_sources_v5.json)，全部历史合同（`v1`–`v18`、`AST v1`–`v8`、`r1 v2`–`v4`）原字节不变。候选代码四条 GitHub Actions CI 全部 SUCCESS：Main [48333405236](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405236)（`attempt 2 SUCCESS`，**`9157 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.06%`**，Ruff 与前端测试全绿）、A4-1 [48333405403](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405403)（`attempt 1`）、A4-2 [48333405447](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405447)（`attempt 1`）、Publication V1.3 [48333405519](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405519)（`attempt 1`）。最终文档提交与代码 SHA 严格分开并单独核验 4/4 CI，不追填自身 SHA。

本轮完成三项核心交付：（1）**上轮排空截止时间边界修复**：`scripts/factor02_supervisor.py::LiveObservation._drain_database_sessions()` 严格绑定 `DOCKER_DEADLINE` ContextVar 至 `min(started+10s, deadline-40s, outer_deadline)` 并在查询前后及二次零会话确认前复核截止时间（RED 5 failed → GREEN 20/20 passed）；（2）**源码检查真实归因（CONFIRMED）**：隔离 App 容器微基准（`f03-source-verify-attribution-01`）与 12 轮进程内实测共同证实，原 63–74s 因子前置耗时 99.9%+ 来自 15/17 次 `runtime_source()` 在 WSL2 9P 挂载下的放大（`git status` 100% 触发 2s 硬超时占 `30.06s / 34.07s`，`rglob` 扫描占 `26.04s / 29.53s`，串行读 379 文件占 `15.31s / 17.29s`，SHA256 仅 `0.38s / 0.42s` REJECTED）；（3）**安全 opt-in 优化（25 项完整安全与身份回归 PASS）**：方向 A 以 `os.scandir()`（严格拒绝符号链接）+ 有界 8 线程 `O_NOFOLLOW`/`fstat` 并行读 + 串行 SHA256 保持零缓存与 `source_sha256` 100% 等价；方向 B 保留 Worker 启动/`freeze`/`Publication` 实时 Git 审计，仅在 `FactorService.recalc()` 块级执行全字节内容校验并诚实记录 `commit_sha=None, worktree="UNAVAILABLE"`。

在洁净候选 SHA `256963ce` 上单次运行统一 `factor02_runner factor03-compare`，分配唯一 Wave **`e07b67ff-7994-48cc-9ba0-affd3f60f889`**（耗时 `2514.125s / 28800s`，VHDX `+0.500 GiB`，证据 `7.06 MiB`），**完整取得 12/12 有效配对样本（6 组配对全部大幅达标）**：
- **Small（3 OFF + 3 ON）**：端到端中位 **`110.773s → 46.571s`（-57.96%，目标 ≥-20%）**；`verify_source` `67.407s → 4.971s`（**-92.63%**）；`runtime_source` `72.293s → 7.202s`（**-90.04%**）；因子前置 `62.716s → 2.762s`（**-95.60%**）；Publication `5.206s → 2.758s`（**-47.02%**）。
- **Medium（3 OFF + 3 ON）**：端到端中位 **`225.002s → 152.603s`（-32.18%，目标 ≥-10%）**；`verify_source` `76.946s → 5.376s`（**-93.01%**）；`runtime_source` `81.850s → 7.617s`（**-90.69%**）；因子前置 `72.091s → 3.135s`（**-95.65%**）；Publication `6.829s → 4.101s`（**-39.94%**）。
- **全量正确性与运行安全**：12/12 `SUCCESS / PUBLISHED / CONFIRMED`，OFF vs ON 及跨 Wave 对比 FACTOR-02 `181fb70d` 全部 10 张业务表摘要与业务/控制 SQL 次数（Small `6,770`、Medium `10,585`）**100% 字节一致**；12/12 `session_drain = CONFIRMED`（2 次轮询 ~0.55s）、`DATABASE_CLEANUP = CONFIRMED`、`LEASE_REVOCATION = CONFIRMED`、0 `.pending`、0 OOM；退出后运行中容器 0、运行锁已释放、总保留 73 容器 / 23 卷（历史资源零删除）。

优化后 `runtime_source()` 已降至 Medium ON 仅 `4.99%`（`7.617s`），新头号业务瓶颈为 **因子引擎 `engine.factors.compute`（Medium ON `69.020s / 45.23%`）**，其次 `trend.total`（`20.378s / 13.35%`）、`opportunity.total` & `candidate.lookup/store`（`18.175s / 16.345s`，超线性增长）、`read.factors.*`（`13.793s / 9.04%`）。本轮停止等待 ChatGPT 独立审阅，决定是否默认启用本优化并正式立项 `FACTOR-04`（优先单变量实测 `factor_cpu_optimization_enabled` 与 `factor_input_reuse_enabled`）；不自动启动 FACTOR-04 或百万行级实验。长期百万行 / 1-3-12 月配对 -30% 目标保持 **`PERFORMANCE_OPEN`**；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5 execution_authorized=false`。入口：[本轮任务](docs/tasks/BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01.md)、[FACTOR-03 验收记录](docs/acceptance/BIZ_PERF_FACTOR_03_SOURCE_VERIFY.md#factor03-source-verify-optimization-01-result)、[FACTOR-02 9/9 基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-pass-9-of-9-result)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor02-baseline-pass-9-of-9-current"></a>

# 空间：FACTOR-02 退出排空修复完成，9/9 正式性能基线全部验收通过

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01**；当前状态 **`FACTOR02_BASELINE_PASS_9_OF_9 / WAVE_COMPLETE / INDEPENDENT_REVIEW_PENDING`**。只在 master 工作。

代码执行 SHA：`a77541eab728914a676ea55a1d364d9d328258c3`；冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/` 零改动），合同接续至 `factor02.measurement-sources.v18` 与 `AST v8`（9 模块 208 函数，0 删除，历史 `v1`–`v17`/`AST v1`–`v7` 原字节不变）。该代码 SHA 定向 FACTOR-02 10 文件 **540 passed**（+16 项 RED/GREEN 回归）、治理/历史/R6 **383 passed**、真实隔离 Docker PG17.12 集成 **4/4 passed**，四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`：Main [48242458534](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458534)（`test` 63/63、`dependency-audit` 10/10、`workflow-contracts` 10/10、`lookup-diagnosis` 18/18、`ci-opt-01-ci` 5/5）、A4-1 [48242458475](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458475)、A4-2 [48242458524](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458524)、Publication [48242458457](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458457)。后续最终文档提交与代码 SHA 严格分开并单独验证 4/4 CI，不追填自身 SHA。

本轮三项最小工程整改全部通过 RED（15 failed）→ GREEN（47 passed）与真实 PG17 验证：（1）P0：`LiveObservation._drain_database_sessions()` 在 10s 绝对上限（服从 `deadline - 40`）内按 `backend_type` 聚合检查 `pg_stat_activity`，绝不忽略 `autovacuum worker` 或任何后台进程，空/未知类型 fail-closed，须连续 2 次 `total_sessions == 0` 才进入 `cleanup_permitted()`，超期保留库且绝不 `DROP`，`DROP DATABASE` 无 `FORCE` 不重试，独立 `session_drain` 写入 `arm-X.exit-proof.json`；（2）P1-a：`_observe_database()` 对迟到的 `db-created.json` 同样执行 `min(first_seen + 30s, arm_deadline - 330s)` 截止约束；（3）P1-b：`_check_existing_lease()` 对 `ADMITTED`/`REVOKED` 统一执行对称 `LEASE_IDENTITY_FIELDS` 校验，`Launcher._run()` 与 `monitor_arm()` 异常撤销传递完整封印身份。历史 Wave `1d040694` Arm 7 未采集 `backend_type`，历史触发类型保持 `UNCONFIRMED`。

在洁净 `a77541ea` 上仅调用一次统一 `factor02_runner baseline`，分配 Wave **`181fb70d-be64-48e5-9a25-e10b91305125`**（总耗时 `1968.250s / 28800s`，VHDX +512 MiB，证据 4.67 MiB），**完整取得 9/9 正式有效样本**：
- **Smoke（3/3 COMPLETE）**：`83.849 / 84.564 / 84.080s` → 正式中位 **`84.080s`**
- **Small（3/3 COMPLETE）**：`113.572 / 112.881 / 112.902s` → 正式中位 **`112.902s`**
- **Medium（3/3 COMPLETE）**：`239.888 / 233.793 / 233.757s` → 正式中位 **`233.793s`**

全量验收全部 PASS：9/9 `CONFIRMED_OWNED_DATABASE_ABSENT`、9/9 `session_drain = CONFIRMED`（2 次轮询 0.531–0.594s）、9/9 `lease_revocation = CONFIRMED`、0 `.pending` 残留、0 OOM、1 PG + 9 App 全部 `ExitCode = 0` 停止保留（运行中容器 0，总保留 59 容器/22 卷，`factor02-active.lock` 已释放，历史资源零删除）；组内 3/3 及跨三轮 Wave（`03879378`、`1d040694`、`181fb70d`）六项输出摘要 **100% 字节一致**。

核心实测性能瓶颈（Medium 3/3 正式中位）：（1）因子首次输入读取前区间 `73.894s (31.61%)`（Small `63.511s / 56.25%`，按 13/13/15 块精确均摊 4.85–4.93s/块，`runtime_source()` 专属耗时仍 `SUSPECTED / NOT_MEASURED`）；（2）因子引擎 `71.370s (30.53%)`（Small→Medium 3.47×）；（3）趋势阶段 `21.814s (9.33%)`（4.16×）；（4）因子输入读取 `14.827s (6.34%)`（3.54×）；（5）Publication `7.376s (3.15%)`；另有跨阶段重叠显著抬升项 `candidate.lookup/store`（Medium 分别 `9.031s / 7.638s`，lookup 总耗放大 9.36×、单次放大 3.17×）。

当前具备进入 **FACTOR-03** 业务性能优化的全部工程与基线前提；本轮停止等待 ChatGPT 独立审阅批准后正式立项启动 `FACTOR-03`。长期百万行/1-3-12 月配对 -30% 目标保持 `PERFORMANCE_OPEN`；`FACTOR-03 = NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。入口：[本轮任务](docs/tasks/BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01.md)、[9/9 基线验收记录](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-pass-9-of-9-result)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)、[环境恢复](docs/DEVELOPMENT_ENVIRONMENT_SETUP.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor02-lease-identity-db-create-race-fix-01-current"></a>

# 空间：Lease 身份与建库竞态修复实测通过，Baseline 完成 6/9 因退出会话竞争停机待审

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01**；检查点 **FACTOR02_FIX_PASS_PARTIAL_BASELINE / WAVE_CLOSED / INDEPENDENT_REVIEW_PENDING**。只在 master 工作。

执行 SHA：`b3894a1dee585e5d4f60493aca8aa345b1b9afca`；冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/` 零改动），合同接续至 `factor02.measurement-sources.v17` 与 `AST v7`（9 模块 206 函数，0 函数删除，历史 `v1`–`v16`/`AST v1`–`v6` 原字节不变）。该执行 SHA 定向 FACTOR-02 9 文件 **524 passed**（+15 项确定性回归）、治理与历史合同 **383 passed**，四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`：Main [48209287719](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287719)（`test` 63/63、`dependency-audit` 10/10、`workflow-contracts` 10/10、`lookup-diagnosis` 18/18、`ci-opt-01-ci` 5/5）、A4-1 [48209287754](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287754)、A4-2 [48209287870](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287870)、Publication [48209287765](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287765)。后续文档提交与执行 SHA 严格分离，不追填自身 SHA 循环提交。

两项最小工程修复均完成 RED/GREEN 验证：（1）`scripts/factor02_supervisor.py` `_check_existing_lease()`/`renew_lease()` 全路径强制校验 `run_id` 与 `LEASE_IDENTITY_FIELDS`，杜绝 `REVOKED` 跳过身份检查导致跨 `run_id` 覆写及未知文件覆写，保留同 `run_id` 幂等撤销、己方 `.pending` 清理与 Windows 瞬态共享冲突有界重试；（2）`LiveObservation._observe_database()` 与 `ResourceGuard.check()` 实现 6 状态有限建库等待（30s 不可重置上限、`CREATION_PENDING` 强制 `db_bytes = "NOT_YET_AVAILABLE"` 严禁记 0、持续 5s 资源采样、双文件与 PG 实时 OID/owner 强核验，`check_terminal`/`cleanup`/`cleanup_permitted` 原字节零放宽）。

在洁净 `b3894a1d` 上仅调用一次统一 `factor02_runner baseline`，分配 Wave **`1d040694-bce5-44f2-af27-74454bea8f66`**。**有效正式性能样本 6/9**：Smoke 3/3 全部 `COMPLETE`（`83.982 / 84.437 / 85.009s`，中位 **`84.437s`**）、Small 3/3 全部 `COMPLETE`（`113.827 / 111.521 / 112.517s`，中位 **`112.517s`**），组内及跨 Wave（对比历史 `03879378`）6 项输出摘要 100% 字节一致、SQL 次数精确匹配（6467 / 6794）。两项修复在 7 个真实 Arm（合计 252 次续租与撤销）中零 `.pending` 残留、7/7 `lease_revocation = CONFIRMED`、零 `F02_DATABASE_CREATION_UNCONFIRMED`、零可观测性能开销。

Arm 7（Medium-1）真实业务 `SUCCESS / PUBLISHED / CONFIRMED`（`238.078s`、6 项输出摘要与历史一致、App 退出码 0、`db_bytes = 313,636,531`），但退出清理阶段 `arm-7.exit-proof.json` 查得 `database.sessions = 1`（`pg_stat_activity` 计入 PG17 `autovacuum worker` 或短暂关闭中连接，且清理仅采样一次无有限等待），被 `cleanup_permitted()` 判为 `F02_DATABASE_FACTS` → `UNCONFIRMED / RETAINED`（不计入正式样本，Arm 8–9 `NOT_STARTED`，Medium 三轮中位仍 `NOT_AVAILABLE`）。Wave 于 `1337.813s` 安全封闭，`exit = CONFIRMED`、`wave_closure = CONFIRMED`、运行锁释放；新增 1 PG + 7 App + 1 卷全部 `ExitCode=0`、`OOMKilled=false` 停止保留（VHDX +768 MiB），历史 40 容器/20 卷及全部历史 Wave 证据完好未改。

TOP5 实测热点两轮 Wave 一致：因子首次读取前区间（Small `63.014s / 56.00%`，13/13/15 块均摊 ~4.85–4.98s/块，区间 `CONFIRMED`，`runtime_source()` 专属耗时仍 `SUSPECTED / NOT_MEASURED`）、因子引擎（Small `20.431s`、Arm 7 观察 `73.898s`）、Publication（`5.311s`）、趋势（`5.225s`→`21.790s`）、因子读取（`4.139s`→`15.133s`）。正式基线仍未完整 9/9，`PERFORMANCE_OPEN`、`FACTOR-03 = NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。

下一步交 ChatGPT 独立审阅，另立最小任务修复 `cleanup()` 退出时 PG17 `autovacuum worker` 导致 `sessions = 1` 的瞬态竞争（升至 `v18`/`AST v8` + 4/4 CI）并完成完整 9/9 正式 Baseline，随后立即进入 `FACTOR-03`。入口：[本轮任务](docs/tasks/BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01.md)、[基线验收记录](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-lease-identity-db-create-race-fix-01-result)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)、[环境恢复](docs/DEVELOPMENT_ENVIRONMENT_SETUP.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor02-lease-fix-baseline-resume-01-current"></a>

# 空间：Lease 缺陷修复实测通过，Baseline 因新暴露建库竞态安全停止待审

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01**；检查点 **FACTOR02_BASELINE_HOLD / LEASE_FIX_PASS_AND_LIVE_VERIFIED / WAVE_CLOSED / INDEPENDENT_REVIEW_PENDING**。只在 master 工作。

执行 SHA：`71d71d25d44d1d852645d98bbf2f35f6aa61bb0d`；冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/` 零改动），合同接续至 `factor02.measurement-sources.v16` 与 `AST v6`（9 模块 204 函数，历史 `v1`–`v15`/`AST v1`–`v5` 原字节不变）。该执行 SHA 定向 FACTOR-02 509 passed（含新增 16 项 Lease 生命周期与 Windows 并发读回归）、治理与历史合同 512 passed，四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`：Main [48106559120](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559120)（`test` 63/63 全绿）、A4-1 [48106559378](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559378)、A4-2 [48106559202](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559202)、Publication [48106559025](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559025)。后续文档提交与执行 SHA 严格分离，不追填自身 SHA 循环提交。

Lease 最小修复（`scripts/factor02_supervisor.py`）：按 `monitor()` 作用域跟踪己方创建的 `.pending` 身份并在失败时安全清理己方残留；拒绝未知 `.pending`（`F02_LEASE_PENDING_UNKNOWN`）、符号链接（`F02_LEASE_LINK`）与已撤销 Lease 复活（`F02_LEASE_REVOKED`）；仅对 Windows 瞬态共享冲突（`PermissionError` 且 `winerror in {5, 32}`）做 ≤1.0s 有界重试并做替换后身份/JSON 读回校验；`monitor_arm()` 独立保护最终 `REVOKED` 撤销，保留主失败不被掩盖、始终持久化 `supervisor-N.json`/`wave.blocked.json` 且撤销未确认绝不清库。历史 Wave `03879378` 第 8 臂首次残留原始异常未持久化，历史根因仍严格记为 `ROOT_CAUSE_UNCONFIRMED`。

在洁净 `71d71d25` 上仅调用一次统一 `factor02_runner baseline`，分配 Wave `dccf18a1-3425-4a6a-a460-fb52b8e887ba`。Arm 1（Smoke）在 11 次连续成功采样后于 `EXECUTOR_EVIDENCE` 暴露新的既有轮询竞态 `ValueError / F02_DATABASE_CREATION_UNCONFIRMED` 并安全中止，Arm 2–9 `NOT_STARTED`，**本轮正式有效性能样本 0/9**（严格遵守规则，未重启/补轮/建替代 Wave/热修）。**Lease 修复在真实运行中止路径中 100% 生效**：0 个 `.pending` 残留、`lease-1.json` 干净 `REVOKED`（`lease_revocation = CONFIRMED`）、`supervisor-1.json` 与 `wave.blocked.json` 准确保留真实主失败、`exit = CONFIRMED`、`wave_closure = CONFIRMED`、运行锁已释放。

新竞态根因（已离线 100% 确定性复现）：App 于 `01:34:35.187` 写 `arm-1.db-intent.json`，执行 `CREATE DATABASE` 后仅 75ms 于 `01:34:35.262` 写 `arm-1.db-created.json` 并启动根任务 `249886bb-d898-4a5a-bbd6-2e811558e090`；但 Supervisor 5 秒轮询恰巧落在该 75ms 正常建库窗口内，`scripts/factor02_supervisor.py:529-533` 在 App 仍健康运行时无宽限即直接判死并取消根任务（`job_status = CANCELLED`）。本轮新增 1 PG（退出 0）/1 App（退出 1）/1 卷均停止保留、无 OOM、运行中容器 0、总耗时 `74.094s / 28800s`、VHDX 增长 `+32.00 MiB`；历史 38 容器/19 卷、Wave `03879378`（含 `lease-8.pending`）及历史证据完好保留。

历史参考性能基线仍为 Wave `03879378`（SHA `7cbe1c8b`，不与本轮混算）的 **PARTIAL_BASELINE（7/9）**：Smoke 3/3 中位 `87.792s`、Small 3/3 中位 `119.479s`、Medium 1/3 单次 `250.858s`（无 3 轮中位），跨 Wave 输出等价 `NOT_AVAILABLE`；TOP5 热点分析与 `FACTOR-03` 候选方案（方向 A 重复源码校验 / 方向 B 因子引擎与既有 CPU 开关 / 方向 C 读取复用与趋势候选读写）已整理归档但当前均未实施。正式基线仍未完整 `MEASURED`，`PERFORMANCE_OPEN`、`FACTOR-03 = NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。

下一步交 ChatGPT 独立审阅，再另立最小工程任务修复 `F02_DATABASE_CREATION_UNCONFIRMED` 建库窗口竞态（`v17`/`AST v7` + 4/4 CI）并执行完整 9/9 正式 Baseline，通过后方可进入 `FACTOR-03`。入口：[本轮任务](docs/tasks/BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01.md)、[基线验收记录](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-lease-fix-baseline-resume-01-result)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)、[环境恢复](docs/DEVELOPMENT_ENVIRONMENT_SETUP.md)。

## 历史状态与接续记录（以下不是当前执行指针）

<a id="factor02-baseline-01-current"></a>

# 空间：正式因子基线部分完成，停止等待独立审阅

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-BASELINE-01**；检查点 **PARTIAL_BASELINE / WAVE_CLOSED / INDEPENDENT_REVIEW_PENDING**。只在master工作。

实际测试SHA：7cbe1c8bfb5dd3e7ff8128cb3e22227a06a15d59；冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87，v15/AST v5。测量全程HEAD不变且工作区CLEAN，退出后1748个tracked文件哈希全部一致，未修改源码/配置/迁移/阈值。该测试SHA完整工程9039 passed、0 failed、0 errors、1原有skipped、覆盖率90.04%，四条attempt 1 CI SUCCESS：Main [48014702040](https://github.com/sssssssssh/ssh_stock/actions/runs/48014702040)、A4-1 [48014702199](https://github.com/sssssssssh/ssh_stock/actions/runs/48014702199)、A4-2 [48014702144](https://github.com/sssssssssh/ssh_stock/actions/runs/48014702144)、Publication [48014702232](https://github.com/sssssssssh/ssh_stock/actions/runs/48014702232)。结果不归属于后续文档提交；文档提交SHA/CI另由实际Git与回执绑定，不追填自身SHA循环提交。

唯一Runner baseline调用，Wave 03879378-f654-40dd-aaac-faa1ad5033ae。正式有效样本7/9：Smoke3/3，根87.675/87.792/87.978秒，中位87.792；Small3/3，根121.221/119.479/119.318秒，中位119.479；Medium1/3，唯一有效250.858秒，三轮中位NOT_AVAILABLE。7轮均真实SUCCESS/PUBLISHED、事务CONFIRMED、输出核验和独立退出PASS、主回执确认；Smoke和Small六项输入/输出摘要各三轮一致。Medium只有一个有效样本，不能宣称三轮等价或稳定基线。六优化开关false、250交易日预热/430自然日历史、13/13/15块及原规模不变。

第8臂Medium-2在APP_MONITOR发生FileExistsError / F02_APP_MONITOR_FAILED，未启动业务；第9臂未启动。lease-8.pending残留导致后续排他续写/撤销冲突，正式Lease仍ADMITTED，撤销UNCONFIRMED。首次残留异常未保存，精确根因UNCONFIRMED。App退出137但OOM=false，PG停止、退出CONFIRMED、Wave封闭CONFIRMED；不清理pending、不补轮、不重试、不新建替代Wave。7个业务根有证据，本轮代码未修复。

Small因子中位95.359秒，首次读取前65.996秒、引擎22.933秒；Medium单次179.986/76.580/79.393秒。前置区间由原区间边界推导，包含源码身份验证但专属函数成本未测；不将剩余墙钟归为Python或数据库根因。SQL中位6467/6794，Medium单次10645；驱动1.997/4.189/18.778秒。完整部分结果与优化候选见[基线验收记录](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-01-result)。

新1PG/8App/1卷全部停止保留，同时最多2容器；1466.938/28800秒，原预算未重置，VHDX逻辑/实际增长各512MiB。历史29容器/18卷、全部1748 tracked及stash/backup ref、132份前轮证据保持。正式基线 **PARTIAL_BASELINE（7/9）**，不标完整MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。

下一步交ChatGPT独立审阅部分基线与Lease故障，由负责人另发最小工程整改/后续测量任务；不自动进入FACTOR-03或补齐Medium。Owner凭证取消决定保持，技术Lease/锁/ResourceGuard不降级。固定镜像仅获准隔离合成使用，完整构建链/Registry分发仍NOT_VERIFIED。

入口：[本轮任务](docs/tasks/BIZ-PERF-FACTOR-02-BASELINE-01.md)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)、[环境恢复](docs/DEVELOPMENT_ENVIRONMENT_SETUP.md)。

## 早期历史进度归档索引（完整原文已归档，以下锚点保持跨文档引用兼容）

FACTOR-02 Baseline 之前的完整历史状态原文（含 G0–G03、CI 稳定性、Smoke、Lease 修复前等全部历史段落）已原字节归档至 [PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md)，主状态文档据此保持在 W04A 256KiB 治理上限以内。

<a id="biz-perf-factor-01-current"></a>- 历史快照 `biz-perf-factor-01-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#biz-perf-factor-01-current)
<a id="ci-stability-02-current"></a>- 历史快照 `ci-stability-02-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#ci-stability-02-current)
<a id="ci-stability-03-current"></a>- 历史快照 `ci-stability-03-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#ci-stability-03-current)
<a id="ci-stability-03-result-current"></a>- 历史快照 `ci-stability-03-result-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#ci-stability-03-result-current)
<a id="ci-stability-04-attempt2-current"></a>- 历史快照 `ci-stability-04-attempt2-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#ci-stability-04-attempt2-current)
<a id="ci-stability-04-attempt2-pending"></a>- 历史快照 `ci-stability-04-attempt2-pending`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#ci-stability-04-attempt2-pending)
<a id="ci-stability-04-current"></a>- 历史快照 `ci-stability-04-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#ci-stability-04-current)
<a id="ci-stability-04-resume-01-current"></a>- 历史快照 `ci-stability-04-resume-01-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#ci-stability-04-resume-01-current)
<a id="ci-stability-04-resume-01-live"></a>- 历史快照 `ci-stability-04-resume-01-live`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#ci-stability-04-resume-01-live)
<a id="factor02-app-full-admission-fix-02-current"></a>- 历史快照 `factor02-app-full-admission-fix-02-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-app-full-admission-fix-02-current)
<a id="factor02-app-startup-ci-fix-01-current"></a>- 历史快照 `factor02-app-startup-ci-fix-01-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-app-startup-ci-fix-01-current)
<a id="factor02-app-startup-fix-01-current"></a>- 历史快照 `factor02-app-startup-fix-01-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-app-startup-fix-01-current)
<a id="factor02-execution-auth-simplification-current"></a>- 历史快照 `factor02-execution-auth-simplification-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-execution-auth-simplification-current)
<a id="factor02-governance-closeout-current"></a>- 历史快照 `factor02-governance-closeout-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-governance-closeout-current)
<a id="factor02-live-baseline-wave-01-current"></a>- 历史快照 `factor02-live-baseline-wave-01-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-live-baseline-wave-01-current)
<a id="factor02-live-baseline-wave-02-current"></a>- 历史快照 `factor02-live-baseline-wave-02-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-live-baseline-wave-02-current)
<a id="factor02-live-baseline-wave-03-current"></a>- 历史快照 `factor02-live-baseline-wave-03-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-live-baseline-wave-03-current)
<a id="factor02-pg-readiness-fix-01-current"></a>- 历史快照 `factor02-pg-readiness-fix-01-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-pg-readiness-fix-01-current)
<a id="factor02-smoke-retest-current"></a>- 历史快照 `factor02-smoke-retest-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#factor02-smoke-retest-current)
<a id="g01-current-20261127"></a>- 历史快照 `g01-current-20261127`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#g01-current-20261127)
<a id="g02-current-20261127"></a>- 历史快照 `g02-current-20261127`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#g02-current-20261127)
<a id="gp-g03-closeout-current"></a>- 历史快照 `gp-g03-closeout-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#gp-g03-closeout-current)
<a id="gp-simplify-02-current"></a>- 历史快照 `gp-simplify-02-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#gp-simplify-02-current)
<a id="gp-simplify-final-current"></a>- 历史快照 `gp-simplify-final-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#gp-simplify-final-current)
<a id="live-preflight-03-current"></a>- 历史快照 `live-preflight-03-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#live-preflight-03-current)
<a id="resume-05-current"></a>- 历史快照 `resume-05-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#resume-05-current)
<a id="resume-06-current"></a>- 历史快照 `resume-06-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#resume-06-current)
<a id="rss-b-phase-current"></a>- 历史快照 `rss-b-phase-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#rss-b-phase-current)
<a id="rss-b-phase-result"></a>- 历史快照 `rss-b-phase-result`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#rss-b-phase-result)
<a id="rss-compat-01-current"></a>- 历史快照 `rss-compat-01-current`：见 [完整历史归档](docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md#rss-compat-01-current)
