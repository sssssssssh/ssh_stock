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

## 历史状态与接续记录（原文保留，以下不是当前执行指针）

<a id="factor02-smoke-retest-current"></a>
<a id="factor02-execution-auth-simplification-current"></a>

# 空间：真实Smoke复验完成，工程验收待最终SHA

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-SMOKE-RETEST-01**；当前检查点 **SMOKE_SUCCESS / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING**。只在master工作。

最新已独立验收工程基准 `efaa2ca91495838c7e36bf2f98176bdcb700140a`：9021 passed、0 failed、0 errors、1原有skipped，覆盖率90.04%，四条CI attempt 1 SUCCESS。Main [47998538104](https://github.com/sssssssssh/ssh_stock/actions/runs/47998538104)、A4-1 [47998538067](https://github.com/sssssssssh/ssh_stock/actions/runs/47998538067)、A4-2 [47998538156](https://github.com/sssssssssh/ssh_stock/actions/runs/47998538156)、Publication [47998538020](https://github.com/sssssssssh/ssh_stock/actions/runs/47998538020)。取消重复Owner凭证、统一执行入口和新Agent交接已完成。新提交完整CI须按实际Git HEAD及同SHA Actions核对，不能继承父版本结果；提交时不追填自身SHA。

本轮实际2次真实Smoke：第一次Wave `530bd1de-c9e3-48a2-9123-02534264c9af`，Job SUCCESS、Publication PUBLISHED、事务确认、输出身份检查通过，但App正常退出与资源exec竞争使监督器F02_DOCKER_UNAVAILABLE，整轮UNCONFIRMED/RETAINED，退出CONFIRMED，封闭保留。不能把业务成功改写为整轮成功。OID修复已越过原故障位置，未复现数据库身份误报。

根因与最小整改：`observe_loop`仅在已有成功采样、有限新鲜窗口内，固定App资源命令报告CONTAINER_NOT_RUNNING并且重新检查精确容器身份/实际退出时，转入原EXIT_REQUIRES_VERIFICATION。之后仍必须通过零退出码、重复退出观测、独立PG物理/OID/会话/Job/Publication证明、终态资源门禁及原清理合同；不吞PG/daemon/身份/ResourceGuard/证据输出失败，不补造零值，不重试。没有修改冻结业务算法或安全阈值。v15来源和AST v5固定接续9模块201函数，仅observe_loop发生函数变化；v1–v14与AST v1–v4保留。

第二次Wave `17ae7113-da17-4987-9e2d-9c8e136e1c59` / run `0c82fd4f-ca47-44f8-a74d-a7e04209dd66`：PG17_READY、APP_READY、ResourceGuard、数据库物理身份及OID PASS；真实Job SUCCESS、Publication PUBLISHED、TRANSACTION_COMMIT CONFIRMED、OUTPUT_CORRECTNESS PASS、SAFE_EXIT CONFIRMED，监督器COMPLETE，独立证明后本轮自有合成数据库清理确认。10股票、23请求交易日、6650 Raw行、250预热交易日、430自然日支撑、13计算块、六开关false、evaluate_signals=false保持。主题无覆盖按原合成数据合同记录CORE_WITH_THEME_UNAVAILABLE，不伪造主题结果。

成功Smoke根任务83.093秒，进程CPU14.407秒，SQL 6467次/驱动执行累计1.787秒，因子阶段68.064秒（其中引擎计算4.265秒），Publication5.085秒，候选lookup/prepare/store分别0.235/0.114/0.570秒。阶段为包含计时，不能累加或把未归因墙钟直接认定为Python/数据库根因。Wave持久化至退出157.281秒；PG/App独立启动耗时及精确程序总耗时NOT_MEASURED。App/PG观测峰值265.37/259.12MiB；最终数据库31.48MiB。单次Smoke仅为后续观察线索，不能外推生产性能。

2PG+2App+2独占卷均停止保留，第三次额度未用；原25容器/16卷保留，无旧Wave重启、无历史资源删除，累计现场预算及磁盘增长合规。失败现场、成功报告和原恢复备份本地保留，GitHub保存本节及任务文档必要结果，无原始凭据/数据库转储。

提交前定向493项PASS（包含18新增退出竞争/安全回归），RED 3失败/8通过、GREEN18通过。699项治理/历史冻结/R6合同通过，语法、差异及新增路径/敏感信息扫描通过；最终Ruff与完整工程CI结果以同SHA Actions及外置回执为准，不提前认定全部验收。工程未完成时结果为FACTOR02_SMOKE_SUCCESS_ENGINEERING_HOLD。

正式性能基线 **NOT_MEASURED**，正式样本 **0/9**，PERFORMANCE_OPEN。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false。下一步完成本轮最终SHA工程CI并交ChatGPT独立审阅，通过后另行明确正式九轮Baseline任务；不自动运行Baseline或进入FACTOR-03。固定镜像完整构建链/Registry分发仍NOT_VERIFIED，不以本机Smoke宣称跨电脑Docker恢复完成。

入口：[当前任务](docs/tasks/BIZ-PERF-FACTOR-02-SMOKE-RETEST-01.md)、[环境恢复](docs/DEVELOPMENT_ENVIRONMENT_SETUP.md)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)。


<a id="factor02-execution-auth-simplification-snapshot"></a>

# 空间：执行架构简化与跨电脑交接

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01**。分支 master；阶段为工程整改与一次独立合成Smoke，尚未进入正式九轮性能测量。

最新已验收工程基准 `fc164e1f08028498d76fade256b2f128888b3af5`：四条CI attempt 1 SUCCESS，9001 passed、0 failed、0 errors、1原有skipped，覆盖率90.04%；Main test 63/63步骤成功。新会话以 `git rev-parse HEAD`、GitHub master和该SHA Actions确定当前版本及工作区，不将基准结果归属于后续提交。本节为本轮提交时快照，最终提交及四条CI须按本节引入提交在GitHub Actions核对；不以父SHA代替当前源码，不依赖原电脑回执。

已实现：单次JSON序列化及候选复合主键等值查询；PG17正式就绪、资源采集与监督、原事务/原像/Publication保护；历史冻结与当前版本解耦。股票因子及13计算块、PIT、250交易日预热和430自然日支撑不改。

本轮采用 OWNER_COMMAND = EXECUTION_INTENT。负责人明确任务即执行意图，程序仅验证技术条件，不读取聊天、不要求Owner Approval、APPROVE文件或委托部署。当前入口 `python -m scripts.factor02_runner smoke|baseline`；两个计划复用原Launcher、Supervisor、Lease、ResourceGuard、PG与业务引擎。旧批准读取接口只服务历史合同，三个已消费Wave永久封闭。Lease是实际身份绑定的锁/心跳/期限，不是负责人凭证。

Smoke允许有记录的开发工作区：固定HEAD、两类diff摘要、未跟踪清单和实际规范化源码指纹绑定只读App身份并由App复核；Baseline要求固定已提交SHA、洁净工作区及v14固定来源。历史v13与ASTv1–v3不改；当前v14/ASTv4独立接续，静态合同不授生产权限。

本轮已知问题：历史App ValueError准确语句仍UNCONFIRMED；安全报告遗留按异常文本接受任意F02码已改用可信来源/固定白名单。当前定向与历史合同通过；真实Smoke失败及修复证据见下，最终提交CI待实际验收，不能宣称Publication或事务提交通过。最近失败/阻塞任务是APP-FULL-ADMISSION-FIX-02，其独立授权阻塞由本次负责人决策替代；历史实际失败和0样本结论不改写。

正式性能基线 **NOT_MEASURED**；正式样本 **0/9**；PERFORMANCE_OPEN。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false。下一步完成本轮工程CI和干净检出文档核验，携带Smoke失败与修复证据交ChatGPT独立审阅；正式Baseline需要后续明确执行任务，不自动开始，不进入FACTOR-03。

接续入口：[当前任务](docs/tasks/BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01.md)、[环境恢复](docs/DEVELOPMENT_ENVIRONMENT_SETUP.md)、[新Agent交接](docs/NEW_AGENT_HANDOFF.md)。原电脑历史Docker资源与临时证据不是继续开发的必需输入；固定镜像Registry分发来源未验证，新电脑真实恢复仍须如实单独验收。

本轮真实Smoke：Wave b5be8145-fa8f-4dd8-9f1d-ec3a99c777d7，PG17_READY/APP_READY/ResourceGuard/实际源码与PG身份准入通过，10股票/6650 Raw行、真实业务根任务启动1次。监督器将PG17 JSON中的OID字符串与执行器整数比较，误判F02_DATABASE_IDENTITY并取消Job；最终Job CANCELLED、Publication未产生、事务UNCONFIRMED、SAFE_EXIT CONFIRMED、资源和证据保留。对仅本轮新PG的限定只读诊断确认物理身份相同、原OID为str、cast bigint为int且匹配；不涉及历史23个容器。两处SQL改为显式bigint，原身份相等检查不放宽，真实不同OID仍拒绝。旧函数RED 1失败/1通过、当前GREEN 2通过。

当前结论 **HANDOFF_READY_SMOKE_HOLD**（本轮最终CI尚待实际执行）。只读类型核验不冒充修复后完整Smoke；失败Wave不重开，未创建替代PG或复用封闭Wave，App-2/App-3未使用。新资源PG1/App1/卷1均停止保留，正式样本仍0/9。下一步先独立审阅本轮整改与CI，再明确安排修复后Smoke的资源接续；不自动启动Baseline或FACTOR-03。



<a id="factor02-app-full-admission-fix-02-current"></a>

# FACTOR-02：完整App准入诊断整改，独立执行授权待审

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-APP-FULL-ADMISSION-FIX-02**；检查点 **CP-D / DIAGNOSTIC_AUTHORIZATION_HOLD / SOURCE_FIXED / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING**。

第三次正式执行基线24b8bdc76b9c1bc02b02ecfaa89b0c917a4bb6e0四条CI均SUCCESS、8972 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%，仅属于该基线。上一轮仓库外委托部署成功，原20+新增18项授权安全测试通过；历史部署超时未准确复现，根因仍UNCONFIRMED，原10秒限制保持。该Wave 16e42bfe-b412-4e0b-b6fc-501fefcb8606实际调用Launcher一次，PG及初始ResourceGuard通过、ADMITTED曾签发；App随后ValueError退出1，后续cgroup采样CONTAINER_NOT_RUNNING不是底层根因。业务根任务0次、有效正式样本0/9，Wave已消费封闭；App是否实际接受Lease仍无证据，不能从签发反推接受。

本轮确认独立的确定性缺陷：运行时verify_checkout已固定core.autocrlf=true，但业务测量器后续dirty/status重复检查未采用同一口径，CRLF工作树在模拟Linux配置下被误判修改。相同Git夹具RED/GREEN保留真实内容变化及untracked拒绝；修复这两处参数，不跳过洁净检查。第三次实际ValueError的具体语句仍UNCONFIRMED，不将离线反例冒充历史Docker根因。

安全报告覆盖真实main及同源码__main__代码对象、身份/凭据、Lease等待和验证、PG/数据库/迁移、种数、配置和root-start边界；固定阶段/相对模块/可信函数/行号/最后完成阶段，不导出异常原文、traceback、SQL参数或秘密。首个失败阶段不被清理覆盖，原失败状态/排他写入/Lease撤销/业务事务不变。v1–v12及ASTv1/v2原件保持；[v13来源](docs/acceptance/factor02_measurement_sources_v13.json)和[v3保护](docs/acceptance/factor02_safety_ast_contract_v3.json)绑定当前合法修改，固定历史基准24b8bdc76，8模块193函数、181历史节点不变，execution_authorized=false。

三个源码授权入口关闭为None，三次旧正式Wave均拒绝。现有工具只有正式Wave/policy身份及Lease机制，没有严格隔离的诊断运行身份/Lease入口；直接复用正式Supervisor或修改常量签发诊断Lease会越过本任务执行边界。因此本轮真实独立PG/App/Smoke为NOT_RUN / DIAGNOSTIC_AUTHORIZATION_HOLD，未创建诊断资源，7200秒资源预算未启动。最小独立准入方案随外置回执提交审阅，尚未实现或激活；没有伪造授权/Lease，没有恢复旧资源或启动第四次正式Wave。

本次工程结果由最终SHA外置回执绑定；提交时CI_PENDING_AT_COMMIT，不继承基线结果、不为追填自身SHA重复提交。原8973去重节点与原断言保留，当前AST验证先逐函数检查v3全部193节点，再验证原v2历史层，违规修改负例仍覆盖当前全部函数；历史激活测试仅使用限定离线夹具，不能激活真实入口。

PERFORMANCE_BASELINE=NOT_MEASURED；正式样本0/9。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。停止全量归档及Native开发决定保持，不进入FACTOR-03。下一步先独立审阅整改和诊断准入方案；获得合法独立授权并实际通过一次完整Smoke、Publication、事务与退出后，才考虑第四次正式Wave。

范围见[当前任务](docs/tasks/BIZ-PERF-FACTOR-02-APP-FULL-ADMISSION-FIX-02.md)。

提交前实际验证：455项FACTOR-02定向及699项治理/历史冻结/R6合同通过，0失败/错误/跳过，保留1条原有record_property警告。另一次业务测试收集因宿主缺loguru中断，原日志保留，不安装依赖；业务回归、完整pytest与Ruff使用最终SHA正常CI验收，当前均不预填通过。

## 历史状态与接续记录（LIVE-BASELINE-WAVE-03原文保留）

<a id="factor02-live-baseline-wave-03-current"></a>

# FACTOR-02第三次正式合成基线：阶段A激活及工程验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-03**；阶段A / CP-C / SOURCE_ACTIVATED / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_ACTIVATION_REVIEW_PENDING。

ChatGPT已确认APP_STARTUP_FIX_INDEPENDENT_REVIEW_PASS。已审阅基线91acc701273c9cb6b32bd078263ca7a2857ba8ea的Main [47863845289](https://github.com/sssssssssh/ssh_stock/actions/runs/47863845289)、A4-1 [47863845332](https://github.com/sssssssssh/ssh_stock/actions/runs/47863845332)、A4-2 [47863845320](https://github.com/sssssssssh/ssh_stock/actions/runs/47863845320)、Publication [47863845442](https://github.com/sssssssssh/ssh_stock/actions/runs/47863845442)均attempt1 SUCCESS；8966 passed、0 failed、0 errors、1原有skipped、覆盖率90.04%，181项定向/81项治理、Main test 63/63步骤及聚合通过仅属于该基线，不归于本次激活提交。

唯一新Wave **16e42bfe-b412-4e0b-b6fc-501fefcb8606**；固定策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c内容未变。仅接续APPROVED_WAVE_ID、仓库同级动态APPROVED_SCOPE_PATH及APPROVED_POLICY_SHA256；[v12来源](docs/acceptance/factor02_measurement_sources_v12.json)绑定本次七项源码，v11在固定91acc701历史提交验证。v1–v11、ASTv1/v2原字节及全部8模块187安全函数保持，不重算历史函数摘要；静态execution_authorized=false，APPROVED_IMAGE_ALLOWLIST=None。原30秒共享Git预算、core.autocrlf、330秒退出、PG正式就绪、collect、ResourceGuard及Lease保护保持；冻结业务源码不变。

两个旧正式Wave均已消费封闭，不恢复、补轮或重新授权。新Wave批准/运行/主备/私有目录尚不存在；Docker只读清单查询返回失败，当前容器/卷身份未能实时复核，不能据此称资源为0；阶段B须重新核验Engine和完整历史清单。本阶段无资源创建或启停，无正式Launcher调用、无批准部署、无8小时候选，业务根任务0、有效样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。

本次最终SHA完整pytest、Ruff、原8967去重节点保留、四条CI及保护结果由外置阶段A回执绑定，提交时如实PENDING_AT_COMMIT，不重跑基线CI，不为回填自身SHA重复提交。阶段A完成即停止交ChatGPT独立审阅；通过并获负责人对具体新Wave、最终SHA及固定范围明确聊天批准后，才进行阶段B新鲜现场、最终候选、委托部署和唯一一次正式Launcher。阶段B不逐臂重复申请，但任何必要失败立即停止，不补轮。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。停止全量历史归档及Native继续开发的决定保持。因子计算性能尚未验收，不进入FACTOR-03；合成9/9也不代表百万行/1、3、12月配对整链中位数改善30%或生产许可。

范围见[当前任务](docs/tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-03.md)。

提交前验证：187项标准库定向通过（原181保留、新增6）；FACTOR-02离线pytest 239通过；治理/历史冻结81通过，保留原警告及全部负例。8模块187函数与91acc701 AST逐项相同，1723份非修改tracked文件及425份上轮证据原字节匹配，路径/语法/diff检查通过。宿主无Ruff且Docker当前不可访问，不安装依赖或创建检查容器；Ruff与完整pytest由本次新SHA既有CI完成，当前仍PENDING。初次治理误用无conftest入口及unittest收集pytest函数为0的结果保留，已按原fixture/安全插件和正确pytest入口验证，不修改测试规避。

## 历史状态与接续记录（APP-STARTUP-CI-FIX-01原文保留）

<a id="factor02-app-startup-ci-fix-01-current"></a>

# FACTOR-02：跨平台安全合同校验整改

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-APP-STARTUP-CI-FIX-01**；检查点 **CP-D / CI_HOLD_REMEDIATION / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING**。

基线5bb4505a4e85ac4e80c7dec82c7f79558570ad95上一轮Main [47797290011](https://github.com/sssssssssh/ssh_stock/actions/runs/47797290011)失败，其余A4-1、A4-2、Publication成功，均attempt1；完整pytest实际8955 passed、1 failed、0 errors、1原有skipped，覆盖率90.04%。唯一失败是新增v2历史合同原字节绑定错误，Main后续构建/前端等强制步骤没有完整执行，不能认定工程验收通过。

App启动修复已完成真实匹配条件RED/GREEN：Git共享30秒预算、固定core.autocrlf及330秒退出预留、安全异常报告保持；GREEN仅通过checkout和准入前无Lease等待边界，不代表完整正式CP-D、PG身份或ADMITTED通过。原正式traceback未记录的局限保持。

本轮仅修正[v2合同](docs/acceptance/factor02_safety_ast_contract_v2.json)的historical_contract_sha256：旧Windows CRLF原字节b5fcfd76…改为固定历史提交88716b013fd17f3cfd25524bbb11da1d24e67d6a中原ASTv1合同Git blob的SHA256 d6cb9d0a950a6ec5d87b13ac270fcbdea2480d77f44246955d0524a7e1ddc3f0。测试独立校验固定历史对象、当前HEAD对象及工作区字节；工作区只允许CRLF转LF，字符/空白/BOM/NUL/缺失对象/Git失败或超时均拒绝。不用当前文件生成历史信任，不修改旧合同或函数摘要。

保护范围仍8模块187函数、5合法修改+1新增、181历史未修改节点；v1–v11及ASTv1原字节、全部正式执行源码不变。定向/静态结果及本次最终SHA完整pytest、四条CI由外部执行回执绑定；提交时CI_PENDING_AT_COMMIT，不继承旧SHA结果、不追填自身SHA提交。详见[当前任务](docs/tasks/BIZ-PERF-FACTOR-02-APP-STARTUP-CI-FIX-01.md)。

两个原正式Wave均已消费封闭；三个源码入口APPROVED_WAVE_ID、APPROVED_SCOPE_PATH、APPROVED_POLICY_SHA256保持None。本轮不调用Launcher、不部署批准、不创建/启动/停止本地Docker资源、不访问用户数据库。Docker不可访问只记DOCKER_LIVE_VERIFICATION_UNAVAILABLE，不推断资源为0。PERFORMANCE_BASELINE=NOT_MEASURED、有效样本0/9；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。

完成新SHA完整工程验收后停止交ChatGPT独立审阅；通过后才另行规划第三次正式合成Wave及新鲜现场/具体授权，不恢复旧Wave、不自动进入FACTOR-03。

提交前验证：181项标准库定向测试通过（原171项保留、新增10项）；81项治理/历史冻结测试通过，无失败/错误/跳过。语法、diff、路径与689文件保护检查通过，v11来源保持；本次最终SHA完整pytest及Ruff/四条CI仍PENDING，不引用旧结果代替。

## 历史状态与接续记录（APP-STARTUP-FIX-01原文保留）

<a id="factor02-app-startup-fix-01-current"></a>

# FACTOR-02：App启动检出校验修复与安全失败证据接续

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-APP-STARTUP-FIX-01**；检查点 **CP-D / STARTUP_FIX_GREEN_DIAGNOSTIC_ONLY / FINAL_SHA_CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING**。

基线88716b013fd17f3cfd25524bbb11da1d24e67d6a的四条工程CI均SUCCESS、8931 passed、0 failed、1原有skipped、覆盖率90.03%已经独立审阅；这些结果不归于本次新源码。当前源码定向标准库unittest为171 passed、0失败/错误/跳过；完整pytest、Ruff及最终SHA四条CI结果由外置执行回执绑定，不为追填自身SHA重复提交。

第二次正式Wave d12a4e4f-974b-4ba8-8eb1-abb64bc1f743已消费封闭。负责人聊天明确批准具体范围并委托Codex通过已审阅程序提交APPROVE、部署真实只读凭证，实际authorize通过；authorization_source=OWNER_CHAT、deployment_executor=CODEX_DELEGATED、manual_owner_terminal_input=false。不把此前未发生的负责人终端操作写为已发生，不取消正式凭证或其他门禁。随后App退出1、PG退出0，初始资源采样top_rss收到CONTAINER_NOT_RUNNING，监督器F02_DOCKER_UNAVAILABLE、Launcher F02_APP_MONITOR_FAILED；Lease已撤销、安全退出确认。1次准入、0业务执行、0/9有效样本，原容器/卷、批准及证据保持。

实际诊断在相同固定镜像、UID10001、只读工作区下复现：原verify_checkout的git status在5.04秒超时；延长有限校验后暴露容器未继承宿主系统级core.autocrlf=true，1540个CRLF路径被误判修改。原通用失败回执未保留错误码/位置，历史原始traceback不可恢复；根因依据是实际匹配条件复现及Git规范化字节/配置差异，不伪称从旧回执读出具体异常。

最小修复固定Git的core.autocrlf=true，保留HEAD、全量tracked/untracked洁净检查、冻结业务diff及.env拒绝；三条Git命令共享30秒启动上限，并服从实际臂截止及330秒退出预留，不重试、不延长Wave或业务预算，Docker命令上限不变。失败回执保留v1既有字段，以显式安全码白名单加实际代码对象来源校验追加阶段/相对模块/函数/行号；未知异常不导出字符串、traceback、locals、SQL或凭据。相同条件GREEN完整检出检查12.15秒通过，随后真实等待10.09秒并因无Lease正确拒绝继续，DB/业务调用0；不等于完整正式CP-D通过。

历史v1–v10及原AST合同保持，[v11来源](docs/acceptance/factor02_measurement_sources_v11.json)和[v2函数保护](docs/acceptance/factor02_safety_ast_contract_v2.json)仅接续5个改动函数节点及1个新增函数，原181个其余函数不变；全部8模块/187函数逐项保护。当前策略、Wave和批准入口均关闭为None，不激活新Wave；静态execution_authorized=false。诊断累计2个App、0PG、0卷，共享原3600秒预算；首个仅修复超时的候选失败结果保留，最终GREEN在本任务同一第二个App内复验，未启动任何历史容器。

PERFORMANCE_BASELINE=NOT_MEASURED；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03未启动。下一步仅完成本次工程CI和独立审阅；后续新正式Wave须另行规划和批准，不能恢复旧Wave或用诊断代替性能样本。

范围见[当前任务](docs/tasks/BIZ-PERF-FACTOR-02-APP-STARTUP-FIX-01.md)，授权治理决定见[本次追加决策](DECISION_LOG.md#dec-20261207-factor02-app-startup-001)。

---

定向扩大验证还发现repository_facts内同型5秒Git状态扫描，已按相同有界/规范化规则接续其函数及git子函数；字段和拒绝条件保持。Linux扩大回归第二次受原64MiB临时文件系统ENOSPC阻塞，原日志保留，不把该次运行标为通过，不扩大tmpfs或跳过测试；完整工程结果以最终SHA CI为准。

## 历史状态与接续记录（PATH-AST-HARDENING原文保留）

<a id="factor02-path-ast-hardening-current"></a>

# FACTOR-02：授权路径治理与安全AST覆盖整改

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **FACTOR-02-CP-C-PATH-AST-HARDENING-01**；检查点 **CP-C / SOURCE_FIXED / TARGETED_PASS / CI_PENDING_AT_COMMIT / INDEPENDENT_REVIEW_PENDING**。

基线f5b8974fba0f3f2b1e6a2dbe1a8c6cd099434a78四条工程CI均SUCCESS：Main [47731520608](https://github.com/sssssssssh/ssh_stock/actions/runs/47731520608)、A4-1 [47731520539](https://github.com/sssssssssh/ssh_stock/actions/runs/47731520539)、A4-2 [47731520655](https://github.com/sssssssssh/ssh_stock/actions/runs/47731520655)、Publication [47731520606](https://github.com/sssssssssh/ssh_stock/actions/runs/47731520606)。8923 passed、0 failed、1原有skipped、覆盖率90.04%仅属于该基线，不代表本次新提交验证结果。

根因：授权路径把单台电脑工作区写入源码；原安全AST测试只覆盖4模块，而原保护证据声明8模块/186函数节点，遗漏准入、业务测量、SQL快照及数据库测试适配模块。路径现在从模块文件定位仓库根目录，批准文件仍在仓库同级独立临时证据目录、同名固定Wave文件；无环境或CLI覆盖，原授权校验、文件身份、链接拒绝、原子发布和禁止覆盖保持。跨工作区路径计算通过不授予其他现场正式运行资格，既有运行布局及资源门禁未放宽。

新增固定[AST保护合同](docs/acceptance/factor02_safety_ast_contract.json)与8模块测试清单一致性断言，全部186函数及非白名单模块语句与ae162902历史Git对象比较；逐函数违规修改、模块遗漏/新增及非授权常量负例必须拒绝。只允许明确列出的源码身份/授权路径模块级绑定变化，不豁免函数。v1–v9原manifest不改，v9继续绑定f5b8974f；[v10合同](docs/acceptance/factor02_measurement_sources_v10.json)承接本次实际路径源码，OFFLINE_INTEGRITY_ONLY、execution_authorized=false。

定向标准库unittest：146 passed、0失败/错误/跳过；原138项保留，新增8项；路径RED为3项失败，旧AST测试对模拟准入函数变更漏检已复现。完整pytest及Ruff通过新提交的既有工程CI执行，不安装宿主依赖、不新增测试容器。新提交完整CI=PENDING_AT_COMMIT；最终SHA、四条工作流及原始测试结果由本轮外置执行回执绑定，不追填自身SHA重复触发CI。

旧CP-C所有候选和历史证据完整保留，旧期限不可续用。Wave d12a4e4f-974b-4ba8-8eb1-abb64bc1f743和策略身份不变，但本轮未生成/部署正式批准、未输入APPROVE、未调用Launcher、未创建性能容器/卷、未访问用户数据库、未启动CP-D至CP-H。性能基线NOT_MEASURED；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03未启动。

下一步仅本次最终SHA完整CI及ChatGPT独立审阅；通过后另行规划CP-C新鲜现场与新授权，不自动启动。范围见[当前整改任务](docs/tasks/FACTOR-02-CP-C-PATH-AST-HARDENING-01.md)。

---

## 历史状态与接续记录（LIVE-BASELINE-WAVE-02原文保留）

<a id="factor02-live-baseline-wave-02-current"></a>

# FACTOR-02第二次正式合成基线：源码激活，等待最终SHA工程验收及独立运行批准

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02**；检查点 **CP-B / SOURCE_ACTIVATED / CI_PENDING / FINAL_SHA_REVIEW_PENDING / OWNER_SCOPE_NOT_DEPLOYED / WAVE_NOT_CONSUMED**。

负责人于2026-12-07确认PG_READINESS_FIX_REVIEW_PASS，接受两个固定本地镜像完整构建、依赖供应链及Registry来源未完整核验的限定风险，仅用于隔离合成baseline；批准策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c继续使用。ae162902d000099a2ff34a02099462f31fd13825四条CI均attempt 1 SUCCESS：Main [47655729704](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729704)、A4-1 [47655729648](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729648)、A4-2 [47655729608](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729608)、Publication [47655729617](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729617)。8920 passed/0 failed/0 errors/1原有skip、90.04%、3163.84秒、63项Main test步骤及聚合146121904911通过仅属于ae162902；本轮新SHA CI=PENDING_AT_COMMIT，真实最终结果由执行回执绑定，不追填自身SHA重复提交。

唯一新Wave **d12a4e4f-974b-4ba8-8eb1-abb64bc1f743**，已核验未消费、无相关历史资源/批准文件及三个最终目录。仅激活APPROVED_POLICY_SHA256、APPROVED_WAVE_ID、APPROVED_SCOPE_PATH，并以v9固定来源合同接续；v1-v8原manifest及原Git对象保持，v8继续验证ae162902。静态sidecar保持OFFLINE_INTEGRITY_ONLY、execution_authorized=false、APPROVED_IMAGE_ALLOWLIST=None。原已验证PG正式PID 1/TCP/控制SQL、60秒子预算、5秒单Docker、330秒退出预留、诊断、主备持久化、Lease及ResourceGuard函数不改，安全函数AST须与ae162902一致。此前真实PG就绪4.140秒、总体6.906秒的冷启动通过不代表本轮完整collect或性能准入。

138项标准库定向unittest通过，0失败/错误/跳过；原135项全部保留，新增3项覆盖ae162902关闭历史、旧Wave在批准读取前拒绝及全部安全函数AST不变。18份历史冻结文件LF/CRLF、当前入口及链接/锚点检查通过。唯一获批Ruff容器实际0.16.4全目录无缓存PASS，6.578/180秒，两类VHDX观测增长0，退出0并停止保留；无新PG/卷/镜像/网络，不启动历史资源。这些是提交前验证，不代替新最终SHA的完整pytest及工程CI。

原Wave f129cd9d-a474-42b8-9f35-1e25a6052583已消费封闭、CP-D失败、PG1/卷1/App0、0业务/0样本，原批准、预算、资源及证据保留；PG启动竞争STRONGLY_SUPPORTED，原唯一精确根因仍UNCONFIRMED，不回填历史成功、不恢复、不补轮。停止全量历史归档与Native开发的既有决定保持。

下一步依次为本轮最终执行SHA四条完整CI、ChatGPT独立审阅、新鲜CP-C及负责人对具体scope/摘要/确切期限的独立确认部署。三个入口激活不替代正式批准；正式期限仅在即将实际启动时确定，≤8小时，调用前实际剩余窗口≥28200秒。仅一个新PG17/一个独占卷/最多九个串行App，同时≤2容器，无新镜像/网络、原九臂及28800秒预算；最多一次正式Launcher调用。三处最终Wave目录由Launcher排他创建，当前不预建、不部署批准文件、不调用Launcher。任一必需CI失败停止，不重跑。

FORMAL_LAUNCHER_INVOCATIONS=0；WAVE_AUTHORIZATION_CONSUMED=NO；OWNER_SCOPE_DEPLOYMENT=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。原始证据仍LOCAL_ONLY，不公开批准、执行身份、凭据或物理磁盘唯一标识。

范围见[正式任务书](docs/tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02.md)，固定当前来源见[v9合同](docs/acceptance/factor02_measurement_sources_v9.json)。

---

## 历史状态与接续记录（PG-READINESS-FIX-01原文保留；旧CI_PENDING不再是当前执行指针）

<a id="factor02-pg-readiness-fix-01-current"></a>
<a id="factor02-live-baseline-wave-01-current"></a>

# FACTOR-02：PG正式就绪及Launcher安全诊断整改，等待新SHA工程验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-PG-READINESS-FIX-01**；检查点 **SOURCE_FIXED / COLD_START_PASS / CI_PENDING / INDEPENDENT_REVIEW_PENDING / FORMAL_AUTHORIZATION_CLOSED**。

基准555bfeab244326e70d2e33d9976be4c2e6ac6733的Main [47539349561](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349561)、A4-1 [47539349565](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349565)、A4-2 [47539349580](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349580)、Publication [47539349681](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349681)均attempt 1 SUCCESS；8905 passed/0 failed/0 errors/1原有skip、覆盖率90.04%仅属于该SHA。本轮新提交CI=PENDING_AT_COMMIT，最终SHA及四条实际结果由执行回执绑定，不追填自身SHA或自动重跑CI。

原正式Wave f129cd9d-a474-42b8-9f35-1e25a6052583实际CP-C通过、CP-D失败，Launcher调用1次，PG1/卷1/App0、业务根任务0、有效样本0/9。原批准具体scope由负责人聊天确认并授权Codex代部署，不伪称负责人亲自独立部署。Wave已消费且封闭、退出CONFIRMED，原只读批准文件、期限、主备及私有证据和资源保留，不恢复或补跑。

只读原PG日志确认临时初始化服务、控制库暂不存在、临时服务关闭及最终服务就绪；STARTUP_RACE=STRONGLY_SUPPORTED，原唯一精确异常语句仍UNCONFIRMED。固定镜像实际entrypoint确认临时服务禁用TCP、最终exec postgres。新Host.ready先验证同一运行容器/PID/启动身份、PID 1正式postgres可执行文件及容器内127.0.0.1 TCP，再沿用原安全控制SQL核验PG17、marker、system_identifier、全部原配置及精确数据库允许集。只有固定WAIT可继续；未知异常、Docker失败、身份或SQL失败立即关闭。就绪子预算min(开始+60秒, 原Wave截止-330秒)，单Docker默认最长5秒；取消、原绝对截止、330秒退出及业务预算不变。

Launcher复用已有固定阶段、safe_failure及Docker安全诊断，保留首个具体错误、操作/角色/返回码/字节数/哈希分类；退出错误独立记录。首次失败和结束使用单调时钟快照，未知时钟UNCONFIRMED。新增上下文在正常及异常出口恢复，原输出Guard/主备持久化不变。

两项旧实际函数RED均复现；135项标准库定向unittest通过，0失败/错误/跳过（不是宿主pytest）。唯一真实诊断PG冷启动PASS：实际Host.ready 4.140秒、总体6.906/600秒，至少330秒退出预留保持；实际通过时间晚于最终服务就绪，配置和数据库允许集全部核验。该次未重现历史失败，不将一次成功描述为原故障唯一根因已修复。新PG/卷及唯一独立Ruff容器均停止保留；Ruff0.16.4全目录无缓存PASS，总66.953/180秒，两类VHDX增长0。无新镜像/网络、无宿主依赖、无正式App或业务执行。

APPROVED_POLICY_SHA256、APPROVED_WAVE_ID、APPROVED_SCOPE_PATH均关闭为None；CANDIDATE_POLICY不改，不绑定新正式Wave。来源以[v8固定来源合同](docs/acceptance/factor02_measurement_sources_v8.json)接续，v1-v7历史manifest、固定身份及真实Git对象保持；v7继续验证555bfeab，v8仅OFFLINE_INTEGRITY_ONLY，execution_authorized=false。原37份执行回执、7份Wave索引证据及14停止容器/12卷、stash/backup ref和pytest缓存保留。原始证据仍LOCAL_ONLY，不声称已跨电脑归档。

FORMAL_WAVE_AUTHORIZATION=CLOSED；本轮FORMAL_LAUNCHER_INVOCATIONS=0；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅本轮新SHA四条完整工程CI及ChatGPT独立审阅。任何必要CI失败即停，不自动重跑或扩大整改；通过后仍需另行明确批准唯一新Wave，不能将冷启动验证当成正式CP-D完整准入或性能验收。范围见[正式任务书](docs/tasks/BIZ-PERF-FACTOR-02-PG-READINESS-FIX-01.md)。

---

## 历史状态与接续记录（LIVE-BASELINE-WAVE-01原文保留）

# FACTOR-02正式合成基线：策略已激活，最终执行SHA待工程验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01**；检查点 **CP-B / SOURCE_ACTIVATED / CI_PENDING / FINAL_SHA_REVIEW_PENDING / NEW_WAVE_NOT_STARTED**。

57abe299342345a65585ea91ef7cd9b48f712969的Main [47485263149](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263149)、A4-1 [47485263175](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263175)、A4-2 [47485263314](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263314)、Publication [47485263150](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263150)均attempt 2 SUCCESS，ChatGPT独立审阅REVIEW_PASS。完整pytest8903 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2791.82秒；Main test全部63步骤和最终聚合145715406967通过。安全JUnit SHA256为4fafabc725dd235fc221d457567df28fa3c7c87d7e9c0821201410bee9343c03。以上结果仅属于57abe299；attempt 1失败及历史偶发故障的UNCONFIRMED根因保留，不追溯改判。本轮激活后新SHA CI=PENDING_AT_COMMIT，最终SHA和四条真实结果由执行回执绑定，不额外提交追填自身SHA。

负责人于2026-12-05明确接受固定镜像完整历史构建、依赖供应链和Registry manifest未完全核验，以及Windows正式业务挂载权限与完整collect待真实准入的限定风险；批准仅FACTOR02_SYNTHETIC_BASELINE_9的源码策略激活和v7来源接续。固定App449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696、PG40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536已重新读取本地ID与linux/amd64，不能等同于完整供应链认证；不拉取、构建或替换镜像。Artifact15935962641五处凭据样式均精确对应外部目标拒绝测试的合成夹具，未保存原始ZIP或输出真实凭据。

APPROVED_POLICY_SHA256固定14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c；APPROVED_WAVE_ID固定f129cd9d-a474-42b8-9f35-1e25a6052583，APPROVED_SCOPE_PATH绑定任务书指定的独立只读负责人批准入口。CANDIDATE_POLICY原内容不改。来源以[v7固定合同](docs/acceptance/factor02_measurement_sources_v7.json)接续，v1-v6原manifest、原哈希及对应Git blob保留；v6继续核验57abe299，v7仅OFFLINE_INTEGRITY_ONLY，静态sidecar不授运行权。

120项标准库unittest通过，无失败/错误/跳过（不是宿主pytest）；保留原118项并增加激活后缺失独立批准记录仍拒绝及逐源码篡改拒绝验证。旧关闭负例显式隔离None条件，不弱化可写、篡改、链接、身份及权限拒绝。负责人另批唯一最小Ruff容器，实际0.16.4全目录无缓存PASS，7.204/180秒，两类VHDX增长0，容器退出保留；无新PG/卷/镜像/网络，不启动历史容器。

正式新Wave尚未创建/消费；一次Launcher调用上限、原9臂和8小时预算保持。先完成新SHA四条完整CI及独立审阅，再核验新鲜现场，由负责人独立批准并部署只读scope及明确不超过8小时的期限。Codex不自行批准或部署信任根，不预建三个最终Wave目录，不签发ADMITTED或调用正式Launcher。资源与路径、真实collect、Windows挂载、PG17物理身份、ResourceGuard、Lease和事务/发布/输出等价性仍须运行现场实际通过。范围见[正式任务书](docs/tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01.md)。

原12停止容器/11卷、1718 tracked基线、441项既有证据索引、原波次11份及上一阶段70份证据、stash/backup ref和pytest缓存已复核保留；本轮仅增加获批Ruff容器。冻结backend/config/migrations、RSS、原Guard阈值、Lease和CI保持。原始证据仍LOCAL_ONLY，不声称已跨电脑归档。旧Wave封闭、不重置原预算；停止全量历史归档及Native开发的既有决定保持。

OWNER_POLICY_APPROVAL=APPROVED_LIMITED_SYNTHETIC；FINAL_SHA_ENGINEERING_CI=PENDING_AT_COMMIT；OWNER_SCOPE_DEPLOYMENT=PENDING；WAVE_AUTHORIZATION=NOT_CONSUMED；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅本轮最终执行SHA完整工程验收和独立审阅，随后才进入独立scope部署及CP-C/CP-D。任何必需CI失败即停，不擅自重跑或创建正式资源；该阶段不能用57abe299旧CI代替新执行SHA。

---

## 历史状态与接续记录（FIX-05原文保留）

<a id="cpd-final-admission-fix-05-current"></a>

# CP-D FIX-05：Supervisor备用持久化接续，工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-05**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准83dd3a588bc0953f45db52de5919989be77b159b：Main47475513778 attempt1 FAILURE，A4-147475513734、A4-247475513701、Publication47475513854均attempt1 SUCCESS。Main上游dependency-audit/workflow-contracts/lookup-diagnosis/test全部SUCCESS，test工程路由full/FULL_JOB_CHECKS_PASS；最终聚合Job145553171013失败，runner_id=0、steps=[]，日志不可得，独立审阅亦返回404 BlobNotFound。精确根因UNCONFIRMED，不能归因于平台、账单、Runner或源码。原8891 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、3218.30秒及安全JUnit SHA256 3a094fe58478572f8094fc6dac5b277b1d65450bc91c199da99a387dcabfb32b仅属于83dd3a5；旧Run不重跑或改判。

本轮实际源码RED确认：Supervisor默认写入器收到F02_OUTPUT_IDENTITY后只检查主目录，未进入备用；同场景Launcher可保存UNCONFIRMED，未观察到真实历史证据丢失。采用本次Launcher上下文中的显式结果写入器，Supervisor persist_result复用现有Host.write_output；不改变Lease/pending/replace写入路径，不重新设计目录所有权。主备分别验证既有所有权、批准路径、稳定身份、无链接、新鲜物理盘独立性及原截止。已知存储保护异常以有限统一映射分类，未知业务ValueError/程序异常原样失败关闭，不盲目降级或输出敏感原文。

初始准入的wave_closure只有主证据封闭确认才CONFIRMED；备用成功仍UNCONFIRMED，返回receipt_persistence区分PRIMARY_CONFIRMED/FALLBACK_CONFIRMED，完整原单轮诊断与身份保留。两个ContextVar在正常/异常退出恢复，不跨Wave继承。12项新增回归和合计118项标准库unittest通过，原目录、最终回执、Wave/arm截止及退出合同保持；不是宿主pytest或真实业务运行。

既有11容器全部停止且旧授权已消费，无适用的未提交源码快速Ruff路由；负责人本轮条件式授权生效，只新建1CPU/2GiB、network=none、UID/GID10001、只读根/源码、CapDropALL/NNP的固定镜像检查容器。实际Ruff0.16.4全目录无缓存PASS，总6.469/180秒、两类VHDX增长0，容器退出保留；无新PG/卷/镜像/网络、无宿主依赖安装或宿主Ruff/pytest。

当前源码以[v6固定合同](docs/acceptance/factor02_measurement_sources_v6.json)接续，v1-v5历史manifest和原Git blob保留；prepared_against_commit不是最终执行SHA，最终SHA及四条实际CI由执行回执绑定。本轮新提交CI=PENDING_AT_COMMIT，不预填成功或为回填自身SHA重复提交。范围见[FIX-05任务书](docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-05.md)。

原FIX-04的45份、此前361份证据及原波次11份另行核验，原11停止容器/11卷、stash、backup ref和pytest缓存保留。冻结backend/config/migrations、RSS、ResourceGuard、Lease安全边界和时间阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，不重置预算。CI工作流与聚合脚本不改。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；ARM_DEADLINE_BINDING=PASS_OFFLINE；FINAL_RECEIPT_STATUS=PASS_OFFLINE；AUTHORIZED_PATH_BINDING=PASS_OFFLINE；HISTORICAL_DIRECTORY_WRITE_BOUNDARY=PASS_OFFLINE；LAUNCHER_FALLBACK_PERSISTENCE=PASS_OFFLINE；SUPERVISOR_FALLBACK_PERSISTENCE=PASS_OFFLINE。FORMAL_LAUNCHER=PASS_OFFLINE，工程CI仍待验证；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；FORMAL_PERFORMANCE_ADMISSION=HOLD；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅最终SHA四条完整工程CI及独立审阅；如仅无步骤/无日志聚合失败，保留实际证据并申请仅失败聚合Job的最小重跑，未经批准不执行。拟议LIVE-BASELINE-WAVE-01仍须镜像风险/策略、新Wave和独立批准记录。三个源码批准开关均None，不创建拟运行目录或批准文件，不签发ADMITTED或启动性能波次；完整镜像构建/依赖/Registry来源及Windows真实挂载/权限/collect限制保留。

---

## 历史状态与接续记录（FIX-04原文保留）

<a id="cpd-final-admission-fix-04-current"></a>

# CP-D FIX-04：历史证据写入边界及独立备用持久化整改

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-04**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准3b69b5e08a986d3afe93e4896fbe3c6bcbf1894c的Main47465733289、A4-1 Run47465733309、A4-2 Run47465733282、Publication47465733307均attempt1 FAILURE，原结果保留。8874 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2529.87秒仅属于该SHA；四条均有新增测试B023，Main后续Compose、原子发布、前端及浏览器未执行，不能据此解除工程HOLD。原安全JUnit SHA256为907b4360916def30552b6a7b2184656186d5d8258ad868461ba56c62ae416111。

本轮实际Launcher/Host离线RED确认：存储准入拒绝后仍尝试两份失败持久化；主目录检查失败也确实提前阻断备用持久化。测试未污染历史文件。现按每次调用及每个主/备/私有目录分别记录排他创建成功后的规范路径、device/inode；创建结果未知不登记，重入清空旧所有权，写入前后独立复核。任一历史根已存在时，在任何目录创建和写入之前拒绝。部分创建仅允许已取得且身份不变的目录保存必要失败证据，未知或替换目录保留且拒绝写入，不收养旧标记。

主目录和备用目录独立校验；有效备用还须新鲜物理磁盘独立性、当前所有权、路径及截止时间全部通过。失败分类使用固定白名单，备用只能保存UNCONFIRMED，不能替代主证据COMPLETE。监督器持久化入口复用本次Host检查，覆盖claim/sample、Lease/pending/replace及失败结果；未改变Lease身份、等待、续期或资源门槛。私有合成凭据和identity写入同样受保护。Wave/arm绝对截止、330秒退出预留、10秒共享采样及5秒单Docker采样均不变；不重复arm、停止或成功清理。

B023以定义时绑定drift修复，两个原场景均保留。负责人批准一个固定镜像的隔离Ruff容器，实际Ruff0.16.4与锁定版本一致；旧源码B023实际RED。首扫另发现导入格式I001，最小格式修正后，在同一个本轮容器和原180秒预算内再次检查，全目录无缓存Ruff通过；未增资源或重置计时。总97.978秒，正常工作小于120秒，保留至少60秒退出空间，VHDX逻辑/实际分配增长均0，容器退出并保留。宿主未运行第三方Ruff或pytest、未安装依赖。

当前固定源码以[v5合同](docs/acceptance/factor02_measurement_sources_v5.json)接续，v1/v2/v3/v4及历史Git blob身份保留；准备基准不是最终执行SHA，实际最终SHA与同SHA工程结果由执行回执记录。范围见[FIX-04任务书](docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-04.md)。本轮源码/离线合同、主备异常、目录生命周期及历史冻结验证结果见本轮回执；当前提交四条完整CI=PENDING_AT_COMMIT，不预填新SHA成功，不为回填自身SHA另造提交。

原361份受保护证据、10个历史停止容器/11卷、stash、backup ref及pytest缓存保留。仅本轮一个Ruff容器获准新建；无新PG、卷、镜像或网络。冻结backend/config/migrations、RSS和ResourceGuard阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，预算不重置。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；ARM_DEADLINE_BINDING=PASS_OFFLINE；FINAL_RECEIPT_STATUS=PASS_OFFLINE；AUTHORIZED_PATH_BINDING=PASS_OFFLINE；HISTORICAL_DIRECTORY_WRITE_BOUNDARY=PASS_OFFLINE；FALLBACK_PERSISTENCE=PASS_OFFLINE。FORMAL_LAUNCHER仅为离线整改结论，工程CI及独立审阅仍待完成；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LAUNCHER_RUNTIME_VERIFIED=NO；FORMAL_PERFORMANCE_ADMISSION=HOLD；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅最终SHA四条完整工程CI及ChatGPT独立审阅。全部通过后才进入拟议BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01负责人批准阶段。策略、Wave和独立批准记录开关均None；不创建拟申请目录、不签发真实ADMITTED、不消费历史授权。镜像完整构建链、依赖来源、Registry manifest仍未完全核验，Windows真实挂载/权限及首次完整collect尚未实测。

---

## 历史状态与接续记录（FIX-03原文保留）

<a id="cpd-final-admission-fix-03-current"></a>

# CP-D正式启动器FIX-03：离线整改通过，当前工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-03**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

上一基准2a19d9567b1a06e9232a2d849c586e65ad80100c的Main47383960680、A4-147383960682、A4-247383960731、Publication47383960877均attempt1 FAILURE；8858 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2796.16秒只属于该旧SHA。四条失败均为运行合同夹具218/225两行E501，后续Compose/原子发布/前端/浏览器工程步骤未执行，原结论仍HOLD。原始安全JUnit SHA256为963b8fb0c903afe3cac89d4a5f01139dccdb9f19c14c0f83e1bd4e1e1254dc6a。

本轮真实Launcher离线RED复现失败退出截止None、最终备用UNCONFIRMED却返回COMPLETE、未批准C盘主证据路径被接受。修复两行格式后整份22项运行合同模块AST等同原版；Wave截止上下文保留到全部异常保护结束，每arm开始前一次确定单调起点/截止及epoch截止，创建耗时不在monitor重计，正常工作预留原330秒退出预算，超限退出未证实则UNCONFIRMED。最终主证据必须返回完整匹配结果并读回，备用及未知结果不升级COMPLETE；保留真实完成arm且不重复停止、清库或补轮。

正式授权增加独立部署的只读批准范围记录，入口路径由受控源码指定而非普通配置。摘要绑定实际Harness SHA、策略、业务、Wave、有效期、资源预算、五个规范化路径、VHDX稳定身份及物理磁盘身份；先验范围与新鲜物理检查分开。批准记录在激活源码最终SHA产生后独立部署，避免自身SHA循环，实际HEAD精确校验仍保留。父目录必须预先明确准备，启动器不自动创建父目录或回退C盘。APPROVED_POLICY_SHA256=None、APPROVED_WAVE_ID=None、APPROVED_SCOPE_PATH=None，真实运行默认拒绝。

89项标准库unittest通过（原73项+新增16项），两个原失败函数体探针通过，均不是宿主pytest或真实Docker证明。当前新SHA四条完整工程CI=PENDING_AT_COMMIT，实际最终SHA、Run、步骤与结果记录于本轮执行回执；不提前宣称通过，不追填自身SHA重复触发CI。当前来源以[v4固定合同](docs/acceptance/factor02_measurement_sources_v4.json)接续，v1/v2/v3从原Git blob验证且原manifest不改。范围见[FIX-03任务书](docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-03.md)。

原FIX-02的37、FIX-01的39、B阶段174及上一CP-D54份证据哈希保持；原10停止容器/11卷、stash、backup ref和pytest缓存保留。冻结backend/config/migrations、RSS及ResourceGuard阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，不重置预算。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；FORMAL_LAUNCHER=PASS_OFFLINE（仅离线）；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LAUNCHER_RUNTIME_VERIFIED=NO；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；FORMAL_PERFORMANCE_ADMISSION=HOLD。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅同SHA完整CI及ChatGPT独立审阅，随后才提交BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01批准申请。镜像完整构建/依赖来源及Registry manifest未完全验证；真实挂载/权限、首轮完整collect仍未实测。激活若产生新执行SHA，须其身份合同和实际工程验收后才能运行；本轮不申请即执行。

---

## 历史状态与接续记录（FIX-02原文保留）

<a id="cpd-final-admission-fix-02-current"></a>

# CP-D正式启动准备：FIX-02离线整改完成，工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-02**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准6a31756d1509767272011e5bc2ae2580fdfda563：Main47362915554 attempt1 FAILURE，8837 passed/2 failed/1原有skipped、覆盖率90.04%；A4-147362915570、A4-247362915564、Publication47362915568 SUCCESS。两个旧监督器夹具缺execution_expected，提前退出而未进入目标Docker及清理失败分支；标准库原函数体RED复现KeyError/AssertionError，真实身份及有效截止夹具GREEN，原断言保持。首次历史Docker失败根因不因此改判。

本轮在实际根任务会话/create/claim/dispatch前复核同一可信Lease；创建后失效走原取消API并保留FAILED证据。新增scripts/factor02_wave_launcher.py，完整九轮离线编排复用正式监督器与ResourceGuard，每轮独立Lease，输入输出漂移在DROP前拒绝。73项标准库离线测试通过；原239项pytest及全部工程检查由最终SHA正常CI执行，提交时PENDING，不预填成功或借用旧SHA结果。

候选策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c补齐App/PG命令、合成凭据RO注入、身份、挂载、网络及就绪合同；APPROVED_POLICY_SHA256=None、APPROVED_WAVE_ID=None，真实启动默认拒绝。镜像完整构建/依赖及远端manifest仍无法可信恢复，已准备仅限合成baseline的负责人风险决策申请。Windows实际挂载/权限与首次完整collect时序未实测。

原FIX-01的39、B阶段174及上一CP-D54份证据全量哈希保持；原10个停止容器/11卷、stash及backup ref保留。源码以v3独立固定合同接续，v1/v2历史保持；backend/config/migrations、RSS及ResourceGuard未改。详情和下一波申请见[整改及启动说明](docs/acceptance/BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_FIX_02.md)，范围见[当前任务书](docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-02.md)。

LAUNCHER_RUNTIME_VERIFIED=NO；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；READY_FOR_OWNER_AUTH=NO（待同SHA完整CI及独立审阅）。原始证据仍LOCAL_ONLY。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅同SHA四条CI及ChatGPT独立审阅；通过后申请BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01。新Wave/策略/资源/备用卷须独立批准，原波次封闭及预算不重置，本轮不启动性能实验。

---

## 历史状态与接续记录（FIX-01原文保留）

<a id="cpd-final-admission-fix-01-current"></a>

# CP-D正式入口身份绑定整改：离线通过，正式运行继续HOLD

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-01**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

上一正式基准25e01c806f591f2e84bb5b96a39466128b6724ab的Main47314664311、A4-147314664305、A4-247314664304、Publication47314664234均attempt1 SUCCESS；8817 passed、0 failed、1原有skipped、覆盖率90.04%仅属于该旧SHA。本轮新提交CI=PENDING_AT_COMMIT，实际最终SHA、Run及步骤结果由执行回执记录，不追填自身SHA重复提交。

正式main在首次verified_test_url之前读取独立只读执行身份，核验实际HEAD、干净源码、冻结业务及控制实例预期，再精确比较Wave/Run/Business/Harness/App/PG/镜像/策略/配置和原硬截止。全部续期、看门狗、建库前及业务根前复用同一不可变身份。旧三类错配的入口级RED确实到达首次连接替身；新入口负例连接/CREATE/业务dispatch均0。54项标准库离线测试通过（22项正式合同、原32项检查器）；离线夹具不是真实ADMITTED或正式运行证明。

新增版本受控的候选镜像运行合同，启动参数生成器、监督器及App绑定同一策略；APPROVED_POLICY_SHA256=None，普通配置不能批准镜像。镜像本地ID与linux/amd64已只读核对；RepoDigests仅为本地元数据观察，未核验远端Registry manifest。镜像构建来源及全部依赖版本不能由旧R4记录充分绑定，仍NOT_VERIFIED；OWNER_POLICY_APPROVAL=PENDING_REVIEW。原正式外部创建脚本未在已知波次目录找到，已提供最小启动适配函数和接续清单，历史B诊断启动器不冒充正式启动器；完整宿主编排接续仍待确认。

S/C仍同属NVMe Disk1，D为独立SATA Disk0；只读复核D剩余2112909459456 bytes。备用方案按新Wave分别配置主证据与独立D卷；本轮不创建D目录、不重新写入探针。原174份B证据和上一阶段54份证据全量哈希一致，当前10容器/11卷只读盘点；不启动、停止或删除任何资源。

正式源码通过独立v2固定来源合同接续，原三份旧pin及25e01c8历史验证保留。backend/config/migrations与4f78d020一致；RSS函数及ResourceGuard阈值不变。七份旧CP-D报告保留原历史HOLD。本轮细节见[整改结论](docs/acceptance/BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_FIX_01.md)，范围见[正式任务书](docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-01.md)，当前固定来源见[v2源码合同](docs/acceptance/factor02_measurement_sources_v2.json)。

EARLY_LEASE_BINDING=PASS_OFFLINE；FORMAL_IMAGE_POLICY=HOLD_PENDING_REVIEW；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LIVE_EXECUTOR_VERIFIED=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；PERFORMANCE_BASELINE=NOT_MEASURED；READY_FOR_OWNER_AUTH=NO。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅独立审阅新源码、镜像证据边界及启动器接续；完整CI成功也不授予运行资格。后续须负责人正式批准策略、新Wave、1PG/最多9个串行App、独立备用卷路径及原8小时预算后，才能进行新鲜资源准入及九臂baseline；本轮不执行。

---

## 历史状态与接续记录（本轮之前记录原样保留）

<a id="cpd-final-admission-result"></a>

# CP-D最终静态准入整改：HOLD，等待独立审阅

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01**；检查点 **CP-D / HOLD / OFFLINE_REVIEW_COMPLETE / WAVE_CLOSED**。

[完整审查及七份交付报告](docs/acceptance/BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_01/CPD_FINAL_ADMISSION_REVIEW.md)已形成。原五份B阶段治理补记与原回执补丁一致，连同正式任务书已在d88e45048c168a70d4579cf16eab4112a0417efb提交推送；下方旧“未提交”描述保留原时点。原始证据仍LOCAL_ONLY。6c7f3e23的8785/0/1、90.04%及四条成功CI仅属于该旧SHA。

独立物理备用卷候选通过：S与C同属NVMe，D属于另一SATA物理磁盘；D空闲2112909459456 bytes，唯一65-byte文件写入/读回/精确删除通过，未配置正式测量器。迁移链静态58 revisions、唯一head=0058_data_publication；未连接数据库、未运行迁移。固定镜像ID匹配linux/amd64，但正式启动配置/白名单批准缺失，镜像默认User/Healthcheck缺失不擅自判PASS。

真实业务提交→claim→execute_claimed_job→因子→候选→原子发布→完成链路已审阅；测量驱动直接调用真实Worker dispatch，不冒充永久Worker daemon已实测。现有Lease最早读取只检查Harness/App/PG身份格式，Harness精确比较在建库前才执行，未证明全部错误身份在首次DB连接前被拒绝。本轮不修改两份固定测量源码，故该正式路径缺口仍HOLD。

新增独立标准库检查器只做只读/离线证据比较，复用原ResourceGuard；不替代正式测量器，不签发Lease、不调用业务入口。32项unittest通过、0失败/错误/跳过，包括15类要求负例及边界/安全测试。正例仅RAM模拟，输出execution_authorized=false/runtime_verified=false。原R6、backend/config/migrations、历史manifest、工作流、阈值及测试断言未改。

新代码最终SHA的CI=PENDING_AT_COMMIT，实际Run/Attempt/步骤/结果由本轮最终执行回执补充，不追填自身SHA再提交。宿主未运行pytest；Ruff本地不可用，交同SHA正常CI执行，不安装依赖。B阶段输出偏差及本轮只读导航的非敏感错误输出均如实披露。

FULL_COLLECT_VERIFIED=NO；正式镜像权威、早期Lease绑定及新的真实运行证据尚缺。PERFORMANCE_BASELINE=NOT_MEASURED；有效样本0/9；业务根0；新Docker资源0；未恢复/创建波次；FACTOR-03=NOT_STARTED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。下一步仅ChatGPT独立审阅及最小准入补强裁决，未经新授权不执行性能实验。

---

## 历史状态与接续记录（以下归档前记录原文保留）

<a id="cpd-final-admission-current"></a>

# CP-D最终业务准入：静态整改进行中

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01**；检查点 **CP-D / HOLD / STATIC_REVIEW_IN_PROGRESS / WAVE_CLOSED**。

2026-12-04接续[本轮任务书](docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01.md)。执行前HEAD、origin/master、GitHub master均为6c7f3e2312992409d8842c3f8daed852206e9f78。五份既有治理补记与B阶段原回执的未提交补丁逐项一致，现纳入本次正式归档；下方“未提交”等文字保留其B阶段结束时的历史语境。

B阶段D0—D4诊断门禁通过，完整collect及正式业务准入仍未验证。8785 passed、0 failed、1原有skipped、覆盖率90.04%及四条成功CI仅属于6c7f3e23；本轮新提交CI=PENDING，不转移旧SHA结果。B阶段输出偏差及历史失败继续保留，原始证据仍LOCAL_ONLY。

本轮仅做独立物理备用卷、正式镜像白名单、合成数据库/迁移、执行者/Lease/collect静态审查及必要离线检查器；不签发ADMITTED Lease、不调用正式collect或业务入口、不创建或启停Docker资源。冻结业务4f78d020及RSS/测量器源码身份不改。

PERFORMANCE_BASELINE=NOT_MEASURED；有效性能样本0/9；业务根0；FACTOR-03=NOT_STARTED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。最终仅可READY_FOR_OWNER_AUTH或HOLD，均不构成性能实验授权。

---

## 历史状态与接续记录（以下B阶段记录原文保留）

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

[当前任务](docs/tasks/README.md#rss-b-phase-result) · [B现场结论](docs/tasks/BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md#rss-b-phase-result) · [基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#rss-b-phase-result)

---

## 历史状态与接续记录（以下发布及准备记录原文保留）

<a id="rss-b-phase-current"></a>

# RSS B阶段：治理正式发布及真实采集链路验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / GOVERNANCE_PUBLICATION_PENDING / B_NOT_STARTED / WAVE_CLOSED**。

2026-12-04负责人任务书确认：**GOVERNANCE-CLOSEOUT-01=REVIEW_PASS；CI-STABILITY-04=CLOSED；ENGINEERING_CI_HOLD=RELEASED**。八份治理文档8/8已独立审阅，历史内容保全；本次按授权准备正常提交和推送这八份文档，非治理源码、测试、依赖及安全阈值保持原身份。

发布前正式基准为 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2**。该SHA的Main47061952107 attempt2及三条辅助CI通过；8785 passed、0 failed、1原有skipped、90.04%仅属于该SHA。**新治理提交CI=PENDING，尚无新提交实际结果，不预填新SHA或将旧CI归属新SHA。** 历史attempt1失败保留，历史PG17根因UNCONFIRMED；RSS实际故障根因CONFIRMED、正式修复PASS。

下一执行步骤为本B阶段G1治理发布→G2新SHA四条工程CI→核对新SHA授权适用范围→新鲜D0→D1—D4→安全退出。原B_PLAN及历史准备副本原样保留；其“首次CI”旧门禁的接续依据为本轮负责人已审阅工程条件和新治理SHA实际CI，不改写原attempt1。新SHA如不在旧授权明确范围内，集中申请一次授权延续，资源数量及预算不增加。

**B=NOT_STARTED，D0—D4=NOT_MEASURED，B claim未创建、1200秒预算未启动。** D1前必须Git同步/CLEAN、新SHA必需CI通过、授权有效、新鲜D0通过及正式源码/固定镜像身份符合。仍限新1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷；无额外swap/新镜像/新网络/端口；总1200秒含创建及退出、至少200秒退出预留、最多3轮完整采样、单命令5秒/每轮共享10秒、原Lease等待10秒；失败停止、不替换、不补轮。原资源、证据、stash及backup ref保留。

**FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式性能准入与诊断兼容性分别验收；业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。本轮不开始正式性能波次或FACTOR-03。

[当前任务入口](docs/tasks/README.md#rss-b-phase-current) · [B阶段执行合同](docs/tasks/BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md#rss-b-phase-publication) · [当前基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#rss-b-phase-baseline)

---

## 历史状态与接续记录（以下为发布前记录，保留原文）

<a id="factor02-governance-closeout-current"></a>

# 空间当前状态：CI-STABILITY-04工程复验完成 / RSS B准入准备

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

[当前任务入口](docs/tasks/README.md#factor02-governance-closeout-current) · [下一步B阶段任务入口](docs/tasks/BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md#rss-compat-01-b-phase-next) · [最新性能基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-governance-closeout-baseline)

---

## 历史状态与接续记录（以下原文保留；旧当前/CI_IN_PROGRESS不再是执行指针）

<a id="ci-stability-04-attempt2-pending"></a>

# 空间当前状态：Main attempt2待验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / CI_IN_PROGRESS / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

Run47061952107的**attempt2 / afe15cf81b446d1fc0e23ae45ab4533d79d42be2 / in_progress**已由实际API确认。负责人手动Re-run all jobs仅一次，原完整复验授权已消费，不得再次触发；另外三条原同SHA attempt1仍SUCCESS。初始四个主工程Job均为新ID，符合整轮重跑任务集合，但最终完整路由、pytest、原PG17节点、覆盖率及聚合门禁尚未取得，不能认定PASS。

当前读取限制：Job列表及attempt2专属列表持续TIMEOUT；单Job步骤查询返回空列表或TIMEOUT，不能用陈旧queued快照当作当前执行状态。Run元数据仍可读且in_progress，不将读取失败推断为CI测试失败或Actions已发生基础设施故障。已保存Run/attempt/SHA、四个主Job ID、原失败工件及各次只读观察；后续只恢复同一Run/attempt2查询，不补跑、不自动重试工作流。下方排队及手动等待内容保留为较早历史。

A1资源统计口径问题已按原合同核查解除，原始current/peak更正及1+4项JUnit哈希事实保留；历史PG17根因仍UNCONFIRMED。治理八份文档留在工作区，未提交/推送；源码、测试、RSS、历史pin及安全门槛未改，本轮无宿主pytest/Ruff或本地PG17重测。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。最终工程门禁CI_HOLD，B未准入/未启动，业务根0、样本0/9、性能NOT_MEASURED。下一步等待并核验本attempt实际最终结果，不改变B原新SHA四CI条件，不启动性能或FACTOR-03。

[当前入口](docs/tasks/README.md#ci-stability-04-attempt2-pending) · [接续任务](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 历史状态与接续记录（之前检查点原文保留）

<a id="ci-stability-04-attempt2-current"></a>

# 空间当前状态：Main attempt2执行中

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / MAIN_ATTEMPT2_IN_PROGRESS / WAVE_CLOSED**。

负责人手动确认的唯一一次Re-run all jobs已由GitHub生成attempt2，Run47061952107 / afe15cf81b446d1fc0e23ae45ab4533d79d42be2，最新工作流in_progress，原一次授权已消费。四个新主Job已出现：test144731860952、lookup-diagnosis144731861183、dependency-audit144731861321、workflow-contracts144731861617；初始任务集合符合整轮重跑，最终路由/完整pytest/目标节点/聚合门禁仍待实际结果，不能提前PASS。此前API仍attempt1/空Job的排队观察保留为调度过渡历史。

两次Job列表读取超时不等于CI失败；只恢复同Run只读查询，未重复触发。A1资源报告口径已更正解除，历史PG17根因仍UNCONFIRMED；原attempt1失败、三条辅助SUCCESS及历史工件不改写。无代码提交、源码/测试修改、新本地Docker资源或PG17重测。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B未准入/未启动，业务根0、样本0/9、性能NOT_MEASURED，最终工程门禁暂为CI_HOLD。以下触发前/排队中记录均保留其历史语境。

[当前入口](docs/tasks/README.md#ci-stability-04-attempt2-current) · [接续任务](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 历史状态与接续记录（前一检查点原文保留）

<a id="ci-stability-04-resume-01-live"></a>

# 空间当前状态：同SHA Main复验排队

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / CI_IN_PROGRESS / WAVE_CLOSED**。

负责人已确认在原GitHub页面执行Re-run all jobs仅一次；原Run47061952107进入queued，SHA仍afe15cf81b446d1fc0e23ae45ab4533d79d42be2，新的run_started_at为2026-12-04T00:55:52Z。原一次完整复验授权已消费，不得重复触发。当前API暂仍报告attempt1、jobs为空；预期attempt2尚待实际API/任务列表确认，不预填整轮范围或成功结果。A1资源报告口径问题已解除，原失败、旧工件及统计更正保留；历史PG17根因UNCONFIRMED。

后续只监督同一Run，实际queued/in_progress不代表完整CI通过。没有新提交、源码/测试修改或本地Docker资源；治理未提交。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B未启动，业务根0、样本0/9、性能NOT_MEASURED。下方手动等待段落为触发前历史，当前以本节为准。

[当前入口](docs/tasks/README.md#ci-stability-04-resume-01-live) · [接续任务](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 历史状态与接续记录（触发前记录保持）

<a id="ci-stability-04-resume-01-current"></a>

# 空间当前状态：CI-STABILITY-04接续（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / WAITING_MANUAL_FULL_CI_RERUN / CI_HOLD / WAVE_CLOSED**。

正式SHA仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，本地HEAD、origin/master及GitHub master一致。Main47061952107仍attempt1 FAILURE，A4-147061952024/A4-247061952101/Publication47061952065仍同SHA attempt1 SUCCESS；未触发新CI或提交。历史8784 passed/1 failed/1原有skip、90.04%保持历史归属，不当作新结果。

ChatGPT已独立审阅原始资源及JUnit，本轮只读复核一致。总记录256，App/PG有效采样255/256、OOM均0。App sampled_memory_current_max_bytes=292491264、recorded_memory_peak_max_bytes=294645760（差2154496）；PG分别137314304、140374016（差3059712）。旧max_cgroup对应memory.current采样最大值，不能当作完整生命周期峰值；memory.peak本次只表示原始记录读取到的内核高水位最大值。原始数据、旧回执及JUnit未改，两份JUnit仍1 passed/4 passed且哈希匹配；未重新测试PG17。

原CI-STABILITY-03第2.1/9/14节、负责人授权、claim及监督配置已核对：App/PG各2CPU、4GiB/3GiB，无额外swap，App RSS<2.75GiB、临时监督current<各90%内存；两类内存指标分别比较均未超限。1544.765/1800秒，退出剩255.235秒，配置预留200秒高于授权最低180秒；VHDX两类增长0、监督故障0，Exit0/PID0/Restart0/无OOM，资源保留。原A4未另外设置数值化最大相邻采样间隔，监督采样后等待5秒，实际最大间隔6.406秒；不将该等待误读为5秒硬间隔，也不改变原5秒Docker/10秒共享采样及Lease合同。

REPORTING_METRIC_DEFECT_CONFIRMED=YES，REPORTING_METRIC_CORRECTED=YES，RAW_RESOURCE_EVIDENCE_VERIFIED=PASS，ORIGINAL_RESOURCE_CONTRACT_VERIFIED=PASS，RESOURCE_LIMIT_VIOLATION=NO，HISTORICAL_JUNIT_VERIFIED=PASS，**A1_REPORTING_BLOCKER=RESOLVED**。依据负责人本轮授权解除报告口径阻塞，无需再次确认；不将该报告缺陷归因为原PG17失败，HISTORICAL_ROOT_CAUSE=UNCONFIRMED。

原一次完整Main复验授权尚未消费。现有gh未找到；GitHub连接器只支持失败Job/单Job重跑，未调用；已连接Chrome在附加官方Actions页时返回客户端network policy要求，未重试绕过、升级软件或更改配置。当前仅为执行渠道待接续，已提供官方页面的Re-run all jobs手动交接；负责人执行后沿同一Run/attempt2监督，不重复触发、不重跑辅助CI。

本轮只更正报告投影及追加治理，保留此前七份工作区内容和全部历史决定；没有生产源码、测试、RSS、安全阈值或manifest变更，没有新提交/推送。原8停止容器/10卷、历史claim及预算、证据、缓存、stash及backup ref保留。GOVERNANCE_PYTEST=NOT_MEASURED，链接/锚点/任务入口及diff检查按实际结果另记。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B原新SHA四CI等条件保持，同SHA复验不能自动替代；B_CLAIM_STARTED=NO，B D0—D4均NOT_MEASURED。业务根0、样本0/9、性能NOT_MEASURED，不进入FACTOR-03。

[当前任务](docs/tasks/README.md#ci-stability-04-resume-01-current) · [接续任务](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md) · [基线更正](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-04-resume-01-baseline)

---

## 历史状态与接续记录（以下保留原文及时间语境）

<a id="ci-stability-04-current"></a>

# 空间当前状态：FACTOR-02 / CI-STABILITY-04证据复核阻塞（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04**，检查点 **CP-D / EVIDENCE_INCONSISTENT / INDEPENDENT_REVIEW_PENDING / CI_HOLD / WAVE_CLOSED**。

正式基准仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2；本地HEAD、origin/master与GitHub master一致。原Main47061952107 attempt 1 FAILURE，另三条同SHA attempt 1 SUCCESS；本轮没有重跑、提交、推送或新CI，不将原8784 passed/1 failed/1原有skip、90.04%归为新结果。

A1直接解析原始JUnit：单节点1 passed、完整模块4 passed，原目标执行两次均通过；两份指定SHA256一致。原256次监督样本、最大间隔6.406秒、1544.765/1800秒及安全退出事实匹配。但上一轮回执及治理文字将App/PG cgroup峰值写为292491264/137314304 bytes；这些数字对应memory.current采样最大值，原始memory.peak记录最大值实际为294645760/140374016 bytes。两类值均低于原资源门槛，没有发现OOM或资源超限；指标标签不能混用。按本任务A1“统计结果不符时停止”要求，标记EVIDENCE_INCONSISTENT（报告指标口径），保留原始证据和旧回执，等待独立审阅，不自行将该差异豁免为通过。

原8停止容器/10卷、64份RSS证据、11份历史波次文件、RSS源码及忽略缓存核验保留；原claim已消费并封闭，不重用预算。历史PG17精确阶段、断言和根因仍UNCONFIRMED，本轮未执行本地PG17或任何pytest/Ruff，未修改正式源码、测试、冻结身份或安全插件。GitHub插件只有失败Job/单Job重跑接口，未调用；浏览器打开原Run超时、未取得完整重跑入口，未误用部分重跑代替整轮复验。

本轮只追加治理交接，保留全部既有未提交内容，不为补记制造提交。B原条件式授权保持，尚需独立审阅处理证据口径及原新SHA四CI准入条件；同SHA复验也不能自动替代该条件。本轮B D0至D4均NOT_MEASURED，B_CLAIM_STARTED=NO。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。下一步交ChatGPT独立审阅指标口径差异，解除A1门禁并确认受支持的完整重跑入口后再接续同一任务；不自动启动B、正式性能或FACTOR-03。

[当前任务](docs/tasks/README.md#ci-stability-04-current) · [专项任务](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04.md) · [基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-04-baseline)

---

## 历史状态与接续记录（此前所有内容保留原日期及语境）

<a id="ci-stability-03-result-current"></a>

# 空间当前状态：FACTOR-02 / CI-STABILITY-03 PG17定向结果（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-03**，检查点 **CP-D / PG17_NOT_REPRODUCED / INDEPENDENT_REVIEW_PENDING / CI_HOLD / WAVE_CLOSED**。

正式SHA仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2。原Main47061952107 attempt 1 FAILURE、8784 passed/1 failed/1原有skip、90.04%及另三条SUCCESS保持；没有新提交、推送或CI，不把本地通过改写为历史失败已修复。

本次新鲜宿主可用13850861568 bytes（约12.90GiB），Docker Linux/12CPU/15.45GiB，满足原启动门槛后才使用已批准独立资源。UUID b8f47434-b52a-4410-a20c-904030cc6a1a，新1App/1PG17/1独占卷；固定镜像、2CPU4GiB+2CPU3GiB、无新网络/端口/额外swap，App非root/只读根/CapDrop ALL/no-new-privileges，PG网络none，marker及物理身份验证后仅运行原owned合成测试。

原目标一次通过，原四项完整模块一次全部通过，共5次真实PG17调用、0失败/skip，目标实际执行2次。独立命令24.609秒，模块命令35.578秒；安全JUnit分别1/1、4/4。目标首次stabilize为[false,true]，模块内目标[true]；四表统计完整、观测活动autovacuum数0，最终统计身份及fresh/cached摘要稳定，C0 custom/C1 generic模式、结果一致性和全部原负例通过。默认窗口出现autoanalyze可见性变化并按原合同fallback，不等于确认原CI根因。**历史失败NOT_REPRODUCED，具体阶段/断言/根因仍UNCONFIRMED**，未证实正式实现或测试缺陷。

本地最初单节点/模块调用停在pytest收集，未执行测试体；有限收集诊断将FileNotFoundError定位到pytest捕获模块，标准sys捕获参数下同一原测试正常完成。仅本地执行参数变化，安全插件、原测试和CI工作流未改；不把该本地兼容现象当作原CI原因。另有一次只读导入探针达到5秒超时，保留该失败，未将其计为PG17通过。局部固定阶段投影属于临时诊断，失败阶段经CI安全工件取得仍NOT_MEASURED。

资源总时钟1544.765秒（1800秒上限，退出时剩余255.235秒），256次监督样本，实际最大间隔6.406秒；VHDX逻辑/分配增长0，App RSS峰值237490176 bytes，App/PG cgroup峰值292491264/137314304 bytes，未OOM、监督无故障。已按App→PG停止，两者Exit0/PID0/Restart0，容器和卷保留；原六容器/九卷及证据/缓存/备份继续保护。本轮资源授权及claim已使用，不能重建同一环境或重置预算；原历史波次不恢复。

按原任务书无可证实缺陷时不强行改测试或制造提交的分支停止，正式源码/测试、RSS、ResourceGuard、历史协议及pin均未改。RED/GREEN、扩大回归、Ruff及新SHA四CI NOT_MEASURED；治理接续仍在工作区，待集中处理，不为补记重复触发CI。B原条件式延续授权仍有效但前提未满足，B未开始。下一步交ChatGPT独立审阅实际5次调用及原失败，明确后续是否授权一次同SHA完整Main CI复验，或明确诊断补强范围；本轮不自行重跑。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；业务根0、有效样本0/9、性能NOT_MEASURED。FULL_COLLECT_VERIFIED=NO，FORMAL_FALLBACK_VOLUME=NOT_VERIFIED，不进入FACTOR-03或正式性能波次。

[当前任务](docs/tasks/README.md#ci-stability-03-result-current) · [专项任务](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-03.md) · [基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-03-result-baseline)

---

## 历史开工及资源等待记录（以下原文保留当时事实）

<a id="ci-stability-03-current"></a>

# 空间当前状态：FACTOR-02 CP-D / CI-STABILITY-03（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-03**，检查点 **CP-D / RESOURCE_DEFERRED / CI_HOLD / WAVE_CLOSED**。本轮已完成原始CI证据及限定调用链审阅，尚未运行PG17复现或修改正式源码/测试，不进入FACTOR-03。

正式基线 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2**，本地HEAD、origin/master与GitHub master一致。Main47061952107 / attempt 1 FAILURE保持；8784 passed、1 failed、1原有skipped、90.04%，另三条辅助CI成功。原安全JUnit SHA256逐字节匹配，唯一失败为actual_pg17_catalog_digests_and_fresh_cached_plans_are_stable，耗时8.104秒；不是此前conditional-table节点。原失败断言/阶段及精确历史根因仍UNCONFIRMED，不将其他节点异常或单一耗时归因为本节点原因，不重跑旧CI。

RSS-COMPAT-01源码独立审阅通过：正式top -o pid,rss、多进程RSS语义、FACTOR-02原188+新增51共239项和Worker40项通过；ResourceGuard及阈值不变。四次统计观测/2秒间隔、一次条件式四表fallback、fresh/cached/模式/参数身份及历史冻结协议保持。

负责人明确批准本轮独立1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷，1800秒含至少180秒退出预留；并批准原未使用B授权条件式延续至本轮新SHA，资源数与1200秒预算不增加。两个阶段不得并行；B仍需实际最小整改、新SHA四CI成功、RSS身份保持和新鲜D0通过。

实际创建前检查发现宿主可用内存 **5525151744 bytes（约5.15GiB）**，低于原启动门槛10GiB；Docker29.1.3/Linux可达、12CPU/15.45GiB，固定镜像匹配，六个旧容器均停止、九卷保留。临时启动器在创建前退出；未创建容器/卷、未建立资源claim、未启动1800秒资源预算，PG17目标调用0/10、修复前0/3。该当前资源阻塞不解释原CI失败；不安装依赖、改配置、清理资源或用宿主pytest替代。证据及必要LF测试副本仅指定S盘仓库外LOCAL_ONLY。

五份原未提交补记与已审阅补丁逐字节一致并已保护；本轮只追加接续事实和正式任务书，未提交/推送以制造新CI。上一轮RSS Markdown回执写入曾被自动审批拒绝，当前无支持的单次审批入口，仍未换工具重试；原A/CI失败材料及本轮检查点保留，不把缺失回执记为完成。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** 两波次仍封闭、预算未重置，业务根0、有效样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED，FULL_COLLECT_VERIFIED=NO、FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。下一步由负责人恢复足够可用内存后，沿已批准范围新鲜核验并接续PG17定向复现；无证实缺陷不强行改测试或提交，原CI_HOLD保留。

见[当前入口](docs/tasks/README.md#ci-stability-03-current)、[任务书](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-03.md)、[基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-03-baseline)。


### CI-STABILITY-03接续资源复查（2026-12-03）

负责人要求沿未使用授权接续。本地HEAD、origin/master、GitHub master仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，当前仍只有治理接续差异。新鲜只读检查：宿主实际可用内存1784983552 bytes（约1.66GiB），未达10GiB；Docker Linux可达、12CPU/16589733888 bytes，六个历史容器均未运行、九卷仍在，VHDX身份不变。上述是本次复查，上文5.15GiB为前一次观察。保持RESOURCE_DEFERRED/CI_HOLD；PG17复现及B均未启动，资源claim不存在、原1800秒预算未启动，新资源/测试/提交/推送均0。不降低门槛、不重建准备工具或重启历史容器；待宿主可用内存实际达到10GiB后，在既有授权范围内复核接续。原PG17根因仍UNCONFIRMED，性能NOT_MEASURED。

---

## 历史状态与接续记录（以下原文保留当时事实）

<a id="rss-compat-01-current"></a>

# 空间当前状态：FACTOR-02 CP-D / RSS-COMPAT-01（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RSS-COMPAT-01**，检查点 **CP-D / RSS_CODE_TARGETED_PASS_CI_HOLD / WAVE_CLOSED**。负责人已批准A及条件式B资源，A已完成；B必须等本次正式修复SHA四条CI成功及新鲜准入后执行，当前尚未开始。

正式起点c859321399830c628c37f118dfa41427009aee55四条同SHA首次SUCCESS：[Main47014959956](https://github.com/sssssssssh/ssh_stock/actions/runs/47014959956)、[A4-147014959663](https://github.com/sssssssssh/ssh_stock/actions/runs/47014959663)、[A4-247014959788](https://github.com/sssssssssh/ssh_stock/actions/runs/47014959788)、[Publication47014959732](https://github.com/sssssssssh/ssh_stock/actions/runs/47014959732)。8734 passed、0 failed、1原有skip、90.04%；只归属c8593213，不归属本轮新提交，不重跑旧CI。FACTOR-01 REVIEW_PASS、CI-STABILITY-01/02 CLOSED、DIAG-01/02 REVIEW_PASS保持。

RESUME-06独立审阅 **PARTIAL_WITH_HOLD**：D0/D1通过，D2 PARTIAL，D3未完成、D4未执行；正式top -eo rss返回1/156ms，stderr65字节，安全SHA256 e6c2b6078fe8c0e47be00f553dd4f0ab861a8dd6571d7e1e58c5e8b08a7dcfff。另有宿主执行预装pytest及更新仓库忽略缓存nodeids/stepwise的执行偏差，未安装新依赖、未修改生产源码；本轮集中补记，不回写旧失败。本轮宿主仅标准库/Git/Docker及必要只读资源检查；正式pytest/Ruff交获准容器或Actions，缓存大小/mtime/hash独立保护，不删除或重构。

A阶段UUID c399f861-5fad-4cc7-a8d9-4f67f35a9f10；新1App、2CPU/4GiB、无网络/卷/端口/额外swap，非root及隔离通过。只执行2次top：旧命令返回1/172ms/相同stderr摘要，内存精确匹配Docker缺少PID列拒绝；候选 **top -o pid,rss** 返回0/156ms，1父2子共3进程、RSS **45973504 bytes**，父4线程未重复统计。/proc是容器PID、top是宿主PID，核验主PID、进程覆盖和单位；非原子时点不要求RSS字节全等。当前命令缺陷已确认，历史两波次首因仍UNCONFIRMED。

A外层耗时5.703秒（上限300、至少90秒退出预留），VHDX逻辑/分配增长0，App Exit0/PID0/无OOM并保留。最小修改仅监督器和原离线测试：唯一兼容命令、严格PID/RSS解析、固定TOP_INVALID_FORMAT及top_rss识别；无运行时回退。原2.75GiB、90%规则、5秒单命令/10秒共享采样及Lease等待、ResourceGuard/退出rss_peak、业务/旧R6/manifest/工作流均不改。原188项测试完整保留；标准库确定性诊断RED 0/6通过、GREEN6/6，正式pytest/Ruff/完整工程以本次新SHA CI实际结果为准，不预填PASS。

当前D2—D4 **B阶段待CI**，FULL_COLLECT_VERIFIED=NO、FORMAL_FALLBACK_VOLUME=NOT_VERIFIED、LIVE_ADMISSION=NOT_VERIFIED；原波次封闭/预算不变，新性能波次未授权，业务根0、样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。证据只在本轮指定S盘仓库外目录，LOCAL_ONLY。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** 见[当前任务](docs/tasks/README.md#rss-compat-01-current)、[专项任务](docs/tasks/BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md)、[基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#rss-compat-01-baseline)。完成本次CI及获准B验证后停止，交独立审阅，不进入FACTOR-03。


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

## 历史状态与接续记录（以下为原日期事实，不是当前执行指针）

<a id="resume-06-current"></a>

# 空间当前状态：FACTOR-02 CP-D / RESUME-06（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-06**，检查点 **CP-D / DOCKER_TOP_COMPATIBILITY_HOLD / WAVE_CLOSED**。本轮D0通过，已获负责人明确授权并执行一次独立Docker诊断；正式top命令真实失败后停止，未修改正式源码或继续测量。

正式起点 `b5e20d524a4f96662c94c29a17e5bcf6ad51afda` 四条同SHA首次CI均SUCCESS：[Main 46932825130](https://github.com/sssssssssh/ssh_stock/actions/runs/46932825130)、[A4-1 46932825136](https://github.com/sssssssssh/ssh_stock/actions/runs/46932825136)、[A4-2 46932825169](https://github.com/sssssssssh/ssh_stock/actions/runs/46932825169)、[Publication 46932825177](https://github.com/sssssssssh/ssh_stock/actions/runs/46932825177)。完整pytest **8734 passed、0 failed、1原有skipped，覆盖率90.04%**；Worker40/FACTOR-02 188为上一已验收SHA，治理97通过。CI-STABILITY-02 REVIEW_PASS、Worker CLOSED，不重跑旧CI，不将旧结果归属本次治理提交。测量源码内容仍与f4baf2ad一致，业务冻结4f78d020，五份保护源码身份不变。

RESUME-05独立审阅：一次正常重启授权120秒、实际128.187秒，超8.187秒的 **P1执行治理FAIL** 保留；不因ChatGPT于12月3日独立确认Docker恢复而反向改写。此次不重启Docker/WSL、不做E0宿主排查。新鲜D0实际确认Client/Server29.1.3、desktop-linux/Linux/amd64，Docker12CPU/15.45GiB、宿主可用16.01GiB、VHDX及S卷空闲403.53GiB；固定镜像匹配、声明卷覆盖安全，三个历史容器均已停止、两历史卷仍在。V3接续仅HEAD赋值适配、函数体不变，原24项离线测试通过；唯一完整D0 **PASS/6.562秒**，未重置claim或600秒预算。

负责人随后明确批准本轮1App/1PG17/1独占卷及1200秒总预算。诊断UUID `cee69bd6-d973-4cf3-bc77-a535e9790cfc`；D1边界通过：App实际UID/GID10001:10001、PID1、有效capability为0、no-new-privileges=1、只读根及最小挂载；PG网络none、App共享其网络、无宿主端口，各2CPU、App4GiB/PG3GiB、无额外swap。仅新合成控制库，无业务schema/数据或正式业务入口。正式docker()/quantity()/parse_cgroup()实际覆盖stats、两容器cgroup、PG df及PG17控制身份；未调用完整正式collect来绕过诊断App身份或备用卷门禁。

**2026-12-03 01:45 UTC**首次正常失败为监督线程的 `docker top <APP_ID> -eo rss`：**CONTAINER_RESOURCES / top_rss / APP / ValueError / F02_DOCKER_UNAVAILABLE / return_code=1 / 156ms / timeout5000ms / stderr_class=OTHER**；stdout0字节、stderr65字节，SHA256 `e6c2b6078fe8c0e47be00f553dd4f0ab861a8dd6571d7e1e58c5e8b08a7dcfff`。无原文、凭据或任意异常文本留存；未重试或替换命令。失败发生时stats已在途，随后返回成功1156ms，并未再次启动采样。D2 **PARTIAL（top FAIL）**；D3首次序列未完成、完整成功0/最多3轮；App df、RSS及D4 Lease两种拒绝场景 **NOT_MEASURED**。PG df和两份cgroup来自实际资源监督，不能冒充已完成三轮有序采样。失败具体解释及历史首次故障因果关系仍 **UNCONFIRMED**，不宣称原Docker故障已修复。

正常诊断立即停止，按App→PG退出均ExitCode0/PID0/无OOM/RestartCount0，资源执行器含退出核验 **9.063秒**；安全退出步骤1.297秒，配置正常工作截止1000秒、至少200秒退出预留，最终资源存在性证据于总时钟 **99.875秒** 内完成。VHDX逻辑/实际分配增长均实测0字节；容器/卷及证据保留，无新镜像/网络。原三容器/两卷最终核验仍在且状态不变；三组1280份历史文件及原波次11项索引内容/大小/mtime/hash不变，stash及backup ref保留。RSS不可取得时即失败关闭，不能宣称完整资源门禁已通过。

当前 **DOCKER_CONNECTIVITY=PASS；D0=PASS；D1=PASS；DOCKER_COMPATIBILITY=PARTIAL；FULL_COLLECT_VERIFIED=NO；FORMAL_HOST_PREFLIGHT=NOT_VERIFIED；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED；LIVE_ADMISSION=NOT_VERIFIED**。原两次波次仍封闭、预算未重置，新性能波次未授权/未启动；业务根0、有效样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。证据只在本轮指定S盘仓库外目录，LOCAL_ONLY，不声称已跨电脑完整归档。

下一步交ChatGPT独立审阅本次top实际失败及必要的最小命令兼容/安全诊断补强方案，另行明确正式源码修改范围后再整改；本轮不测试替代top参数或扩大分类，不自动重启资源。正式性能恢复还需解除top阻塞、完整时序/Lease拒绝验证、独立备用物理卷及正式业务身份/证据准入和新波次明确授权。不进入FACTOR-03。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** 本次仅四份治理文档集中同步，正式业务/测量器/Worker/测试/旧R6/manifest/阈值/工作流不变。本次新治理SHA自动CI由实际回执核验，不提前登记成功、不追填自身SHA重复提交。

见[当前任务](docs/tasks/README.md#resume-06-current)、[实际基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#resume-06-baseline)及[决策](DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-06)。

---

## 历史状态与接续记录（以下为原日期事实，不是当前执行指针）

<a id="resume-05-current"></a>

# 空间当前状态：FACTOR-02 CP-D / RESUME-05（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-05**，检查点 **CP-D / ENGINE_RECOVERY_HOLD / D0_BLOCKED / WAVE_CLOSED**。本轮为环境恢复和真实兼容性接续；一次获准正常重启后E2仍失败，已停止后续Docker操作，不继续开发测量器。

CI-STABILITY-02已由ChatGPT独立审阅为 **REVIEW_PASS**，Worker整改 **CLOSED**。正式工程 `498a442266b274eda8eaff47fdeb9def416ebdb5` 四条同SHA首次SUCCESS：[Main 46912649673](https://github.com/sssssssssh/ssh_stock/actions/runs/46912649673)、[A4-1 46912649766](https://github.com/sssssssssh/ssh_stock/actions/runs/46912649766)、[A4-2 46912649524](https://github.com/sssssssssh/ssh_stock/actions/runs/46912649524)、[Publication 46912649871](https://github.com/sssssssssh/ssh_stock/actions/runs/46912649871)。完整pytest **8734 passed、0 failed、1原有skipped**，覆盖率 **90.04%**；Worker 40、FACTOR-02 188、治理97、历史PG17四项通过。新10项测试且原节点/skip均保留，生产Worker未改；历史失败唯一根因仍UNCONFIRMED。不重开Worker整改，不重跑这些CI；上述结果只属于498a442。

2026-12-03本轮E0确认Client 29.1.3、desktop-linux及预期Linux端点，无相关环境覆盖；前端四个进程两次观测一致，未发现匹配的com.docker.backend进程；docker-desktop WSL2为RUNNING，WSL查询返回0。Linux引擎管道原生精确路径核验不存在。com.docker.service为Stopped，但不能由此单独判定故障，内部原因 **UNCONFIRMED**，不认定WSL/安装损坏。临时管道查询首次路径转义未得结论，保留原记录并一次定向核验纠正，没有重复Docker version来制造成功。

负责人明确批准Codex正常重启Docker Desktop一次，并知晓可能中断历史PG/其他Docker任务。实际调用正常desktop restart，CLI timeout=120秒，外层执行器却设125秒，连同退出等待共 **128.187秒**，超过获准120秒窗口；记录 **RECOVERY_WINDOW_EXCEEDED**，这是执行边界设置错误，不能记为预算通过。返回码未取得（null），没有重启第二次、WSL重置、服务或配置修改。随后仅一次E2：version返回1/140ms，仍 **ENGINE_PIPE_NOT_FOUND**，stderr 224字节，SHA256 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`；context返回0。Server不可达后未执行info/ps及资源采样。后台是否仍异步启动、原容器当前状态均 **UNCONFIRMED**。

原V3 SHA256 `20b3d31e0a64d3ac75fe88435299af03b22024445d6c081da8b67d201f10493e` 核对通过，五个原保护源码身份不变，测量器内容与f4baf2ad一致。执行副本只适配工程HEAD/执行和历史证据路径，全部函数体不变，原24项离线测试通过；原脚本及旧claim未改。本轮实际D0 **NOT_MEASURED/BLOCKED**，未创建新D0 claim或启动600秒预算；D1—D4 **NOT_MEASURED**，新App/PG/卷/镜像/网络均0，1200秒资源预算未启动。本轮新资源创建没有授权，D0通过后仍需集中申请。

当前 **DOCKER_CONNECTIVITY=FAIL，DOCKER_COMPATIBILITY=NOT_MEASURED，FULL_COLLECT_VERIFIED=NO，LIVE_ADMISSION=NOT_VERIFIED，FORMAL_FALLBACK_VOLUME=NOT_VERIFIED**。原两次性能波次及8小时预算不改，业务根0、有效样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED；旧Docker资源完整存在性和重启实际影响未确认，不能宣称逐项保留验收通过。证据只在本轮指定S盘仓库外目录，LOCAL_ONLY；未读宿主日志、安装依赖或更改系统配置。

下一步由负责人在Docker Desktop界面确认是否暂停、引擎状态或启动报错；如需代操作、宿主日志只读检查或新的连接尝试，明确限定范围后再执行。不自动重复重启、不自行加大超时或修改WSL。恢复后以实际E2成功为依据，重新核对当前HEAD、原V3与测量器身份再接续一次D0；准备副本不等于已获准正式性能运行。任何新诊断资源/新性能波次分别满足容量、监督及明确授权，不进入FACTOR-03。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** 本次仅四份治理文档集中登记，正式源码、测试、旧R6、manifest、阈值及工作流不变。本次新治理SHA自动CI由实际回执核验，不将498a442的成功归属新提交，不追填自身SHA重复提交。

见[当前任务](docs/tasks/README.md#resume-05-current)、[基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#resume-05-baseline)及[决策](DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-05)。

---

## 历史状态与接续记录（以下为原日期事实，不是当前执行指针）

<a id="ci-stability-02-current"></a>

# 空间当前状态：FACTOR-02 CP-D / CI-STABILITY-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-02**，检查点 **CP-D / TEST_ISOLATION_FIXED_PENDING_CI / CI_HOLD / WAVE_CLOSED**。本轮仅Worker测试隔离整改及一次Docker只读核验，不启动性能实验。

开发基准 `92ca2d25978440779d59adcf38725963c8cf26ff` 的[Main 46886799961](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799961) attempt 1失败：**8723 passed、1 failed、1原有skipped，覆盖率90.04%**。唯一失败为 `tests/unit/test_job_worker.py::test_worker_reconnects_after_database_error_without_replaying_job`，AssertionError / call / A42331_TEST_FAILURE；安全工件未保留具体断言位置，不能用其他节点错误归因。FACTOR-02 188项、治理97项及相关PG17四项通过；后续工程步骤未完整执行。该SHA的[A4-1 46886800133](https://github.com/sssssssssh/ssh_stock/actions/runs/46886800133)、[A4-2 46886799978](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799978)、[Publication 46886799797](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799797)均首次SUCCESS，不能替代失败的Main CI。

已确认 **CONFIRMED_TEST_ISOLATION_DEFECT**：旧测试修改共享标准库time.sleep；当前runtime_source中的Git子进程在Linux有界等待路径会调用同一sleep，其他模块等待也可能额外记录backoff。以原测试/原Worker函数体和Python标准库POSIX等待体进行确定性注入，两个场景均在精确调用序列断言失败；另一个配置访问故障注入揭示未隔离的scheduler_setting。该函数读取缓存app_config，不直接查询数据库；不能把配置依赖说成已确认数据库泄漏。**HISTORICAL_ROOT_CAUSE_UNCONFIRMED**，未证明上述缺陷是历史CI失败的唯一原因，未发现需修改生产Worker的证据。

最小修复仅限 `tests/unit/test_job_worker.py`：替换Worker持有的time引用，显式控制来源身份、配置和SessionLocal边界；保留真实run_worker/重连逻辑及精确 `[loop, backoff, loop, stopped]`，补充参数/次数、PendingRollbackError、最小退避、非数据库异常、上下文恢复及心跳停止/join断言。新增回归不修改业务、测量器、旧R6、manifest、资源阈值、工作流或安全插件。三个标准库诊断场景RED 3失败、GREEN 3通过，**不是正式pytest或完整应用导入验证**。本机现有Python缺少loguru/FastAPI/Ruff，不安装依赖；正式Worker、完整回归和全仓Ruff由本次新SHA的既有Actions验证，不提前记PASS。

2026-12-02 **23:13:27 +08:00**本轮有界Docker核验：Client **29.1.3**、Context **desktop-linux**、Server不可达，version返回1/157ms/5000ms上限，固定安全分类 **ENGINE_PIPE_NOT_FOUND**，Linux引擎管道不存在。stderr 224字节，SHA256 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`；不保存原文。只继续客户端context show/ls，均返回0，不执行info、ps或其他引擎采样。该观察只确认当前端点不可达，不证明WSL/安装损坏，也不解释历史Docker性能准入失败。需负责人在Docker Desktop确认Linux引擎达到Engine running后再安排有界核验；本轮不改配置或重启服务。

DIAG-01/02仍为独立审阅REVIEW_PASS；LIVE-PREFLIGHT-01复杂模板及02辅助User字段问题保持原证据，V3标准库24项离线验证通过。当前D0 **BLOCKED**、D1—D4 **NOT_MEASURED**；新诊断资源尚未授权或创建（0），不得因旧审批自动创建本轮资源。两次历史封闭波次、原预算、REVOKED lease及原始证据不改；旧Docker资源本轮不操作，因引擎不可达其当前完整存在性 **UNCONFIRMED**。原证据与本轮诊断仅LOCAL_ONLY，不声称跨电脑完整归档。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。新波次未启动、预算未重置、不进入FACTOR-03。下一步等待本轮新SHA四条既有CI并交ChatGPT独立审阅；任一失败即保留证据停止、不自动重跑。Docker恢复与D0/资源授权单独验收，不以Worker通过代替完整现场准入。

见[当前任务](docs/tasks/README.md#ci-stability-02-current)、[本轮任务书](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-02.md)、[基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-02-baseline)及[决策](DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-02)。

---

## 历史状态与接续记录（以下为原日期事实，不是当前执行指针）

<a id="gp-g03-closeout-current"></a>
<a id="gp-g03-closeout-final-current"></a>
<a id="biz-perf-factor-01-current"></a>

<a id="live-preflight-03-current"></a>

# 空间当前状态：FACTOR-02 CP-D / LIVE-PREFLIGHT-03（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-04-LIVE-PREFLIGHT-03**，检查点 **CP-D / D0_DOCKER_COMMAND_FAILED / LIVE_PREFLIGHT_BLOCKED / WAVE_CLOSED**。本轮仅临时预检脚本简化与只读现场核验；未进入D1—D4，不启动正式性能实验。

DIAG-01、DIAG-02已由ChatGPT独立审阅为 **REVIEW_PASS**，Docker诊断能力整改阶段 **CLOSED**；本机Ruff由同SHA Actions结果替代，已获接受。固定测量工程 `f4baf2adf0a6e1a1b134330d1d831463ea01dad8` 的四条既有CI均首次SUCCESS：[Main 46825126334](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126334)、[A4-1 46825126250](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126250)、[A4-2 46825126271](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126271)、[Publication 46825126457](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126457)。完整pytest **8724 passed、0 failed、1原有skipped**，覆盖率 **90.03%**，FACTOR-02 **188 passed**。这些只属于f4baf2ad，不归属于本次治理提交，不等于资源或性能验收；不重跑旧CI。

前两轮D0的复杂镜像Go模板失败、V2将镜像默认User作为必要字段的拒绝均为仓库外临时预检问题，不是正式Docker采样缺陷。V3复用原生JSON、固定镜像ID/Linux/架构、逐项持久化及SHA256能力，只将User/WorkingDir/Entrypoint改为有限辅助状态；声明卷风险仍须明确覆盖。实际App必须另行以显式数字非root UID/GID及既定隔离配置验证。标准库离线回归 **24 passed**：保留原16项，仅按本次明确契约调整T05/T14辅助字段断言并增加8项；无真实Docker调用或新依赖。V3实际镜像元数据及卷风险尚未验证，不能用离线通过代替现场结果。

本轮唯一完整D0在2026-12-02 **20:55:33 +08:00**的首个Docker命令 `docker version` 处真实失败：**ValueError / F02_DOCKER_UNAVAILABLE / return_code=1 / stderr_class=OTHER**，命令耗时 **172ms**、超时上限5000ms，stdout 233字节、stderr 224字节，stderr SHA256为 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`。未记录原始输出或任意异常文本。分类不支持认定Daemon故障、镜像缺失、权限或其他具体根因；当前及历史根因均 **UNCONFIRMED**。真实命令失败后立即停止，没有重试、定向补查或修改正式源码；前置Git/原证据检查已独立保存。

本轮Docker版本、Context、实际容器状态、镜像、卷、宿主内存和VHDX均未取得新的成功观测；上一轮29.1.3、12CPU/15.45GiB及容器状态仅为历史参考，不拼接成当前准入。新容器/卷/网络/镜像均 **0**，1200秒诊断资源预算未启动；新资源未申请或创建。原0de53cb4索引11项及前两轮67份D0材料大小/mtime/SHA256一致，原stash及backup ref保留；原波次封闭及REVOKED lease未改、预算未重置。既有Docker资源本轮未变更，但当前完整存在性/运行状态 **UNCONFIRMED**。原始证据仍 **LOCAL_ONLY**，正式文档提供跨电脑可读检查点，不宣称完整原始证据已跨电脑归档。

下一步先独立审阅本次真实Docker命令失败的安全证据，重新获得可达性证据后完成D0；不自行重启Docker/WSL、修改宿主配置或读取范围外主机日志。D0通过后才集中申请本轮1App/1PG/1卷的独立诊断资源授权，实际D2命令、10秒序列及Lease拒绝路径仍待验证。独立备用物理卷 **NOT_VERIFIED**、FULL_COLLECT_VERIFIED=NO、LIVE_ADMISSION=NOT_VERIFIED；正式性能测量恢复尚不具备完整依据，任何新性能波次另需明确授权。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。不进入FACTOR-03。此次仅四份治理文档集中登记，测量/业务/旧R6/manifest/阈值/测试/工作流均不改；本次治理SHA的正常自动CI以实际回执为准，提交前不预填成功，不为追填自身SHA重复提交。

见[任务接续](docs/tasks/README.md#live-preflight-03-current)、[基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#live-preflight-03-baseline)及[本轮决定](DECISION_LOG.md#dec-20261202-biz-perf-factor-02-live-preflight-03)。

---

## 历史状态与接续记录（以下为原日期事实，不是当前执行指针）

# 空间当前状态：FACTOR-02 CP-D / RESUME-03-DIAG-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-02**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**。本轮为独立代码审阅指出的两个小范围问题整改，不开展性能实验。

DIAG-01已完成工程验证，状态由DIAGNOSTICS_IMPLEMENTED_PENDING_CI接续为 **DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**。正式基准 `223f9c4394fd5ecd517d8b33dbb7ab9c0866395b`：完整pytest **8715 passed、0 failed、1原有skipped**，覆盖率 **90.04%**，FACTOR-02 **179 passed**；四条同SHA首次SUCCESS：[Main 46807580924](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580924)、[A4-1 46807580937](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580937)、[Publication 46807581023](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581023)、[A4-2 46807581068](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581068)。这些结果仅属于223f9c4，不归属本次DIAG-02新提交，也不代表原始性能故障已修复或最终独立验收通过。

本轮只修改监督器的Docker分类规则及现有离线测试：移除无Daemon上下文的connection refused和error during connect匹配，只保留明确提及Docker daemon的两个拒绝短语；PostgreSQL、内部服务及来源不明的连接错误归OTHER。F02_DOCKER_UNAVAILABLE语义、成功输出、共享截止、失败关闭及资源门槛不变。分类仍是安全辅助标签，不构成历史根因确认。

新增8项分类正反例和1项真实清理异常分支测试。RED为4 failed/5 passed（179项原测试未选入RED）；修复后FACTOR-02 **188 passed**，原179项定义/参数/断言完整保留。新清理测试先通过真实ResourceGuard初始门禁，再用Mock观察出口在记录第一次资源采样失败后注入EXIT_REQUIRES_VERIFICATION；真实monitor_arm撤销lease并调用observer.cleanup，第二次模拟Docker失败由真实清理异常分支处理。验证两次诊断顺序、UNCONFIRMED/RETAINED、lease.json为REVOKED、supervisor-1.json与wave.blocked.json结果一致及无敏感原文。此分支注入不代表生产观察循环可在失败后恢复成功，原失败粘滞逻辑未改。

本次实际改动为监督器、离线测试及五份治理文档；旧R6、backend、ResourceGuard、阈值、预算、manifest、工作流及安全插件不改。相关合同、Ruff、安全/范围检查及本次新SHA四条CI以实际执行回执为准；提交时不预填新SHA成功，不为追填自身SHA重复提交。最终独立审阅仍PENDING，任一必需CI失败即停止、不自动重跑。

波次0de53cb4-d078-4346-843d-221413e2d179及更早波次保持CLOSED，预算不重置，App/运行PG/独占卷及失败证据、stash/backup ref保留；本轮不exec、不创建/启动/停止/删除Docker资源，不重新执行历史失败命令。证据与测试临时材料仅在指定S盘仓库外目录，仍LOCAL_ONLY；不安装依赖或修改物理机/系统环境配置。宿主缺少Ruff执行器时明确NOT_RUN，采用既有Actions的同SHA全仓Ruff验收。

ROOT_CAUSE=UNCONFIRMED；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_SAMPLES=0/9。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。完成本轮提交及一次必要CI后停止，交ChatGPT独立审阅；任何新性能波次须重新取得负责人明确授权，不进入FACTOR-03。

见[本轮任务接续](docs/tasks/BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md#resume-03-diag-02-current)、[基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[决定](DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-02)。

---

## 历史状态与接续记录（DIAG-01当前状态已同步实际CI，以下其余原文保留当时语境）

# 空间当前状态：FACTOR-02 CP-D / RESUME-03-DIAG-01（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-01**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**；历史故障结论 **ROOT_CAUSE_UNCONFIRMED**，不宣称原Docker故障已修复。

上一正式基准 `a12182aa2f04fffe4ba9a7a101231e9caf342afb` 的四条既有CI均首次SUCCESS：Main 46788162850、Publication 46788162843、A4-1 46788162990、A4-2 46788162825；完整pytest **8686 passed、0 failed、1原有skipped，覆盖率90.04%**。以上仅属于a12182a，不归属于本轮待提交修改；业务冻结4f78d020、原测量工程1f75b680不被重新归属。

只读诊断覆盖2026-12-02 01:28:30至01:30:00 UTC：历史事件记录App/PG的cgroup读取分别于01:29:09.995和01:29:10.198成功退出；App于01:29:10.526退出1，PG当前仍运行、未OOM。App日志仅有通用启动/执行失败码；daemon事件查询为空，历史事件完整性及原stderr不可确认。源码顺序只能提供候选，不能由未出现的事件证明top、stats或df失败；具体失败命令及首次原因均UNCONFIRMED。不重试原命令、不exec保留容器、不读取宿主日志。

最小整改仅监督器Docker封装及现有离线测试：固定阶段/操作/APP或PG角色、返回码、耗时/有效超时、输出字节数、stderr SHA256及白名单分类；不记录命令参数、stderr原文或异常消息。分类是有界字节匹配的诊断标签，不是原始故障因果结论。超时/客户端缺失无返回码时记录null，未捕获输出大小/哈希为null；成功输出保持原UTF-8内容。保留F02_DOCKER_UNAVAILABLE语义、共享截止、无重试及门槛；初始失败撤销lease、封闭波次、保留资源，后续及清理失败按发生顺序保存安全诊断。

本机确定性RED为25 failed/1 passed；新增回归完善后FACTOR-02模块 **179 passed**（原150项全部保留，新增29项）；涵盖非零退出、超时、客户端/daemon/容器/权限、固定字段/脱敏、诊断自身失败、初始撤销/封闭和后续二次失败。旧R6、治理/冻结合同及新SHA完整工程结果由实际测试与最终回执登记，不预填CI成功；本机无合适现成测试容器，不创建资源或安装依赖，完整工程/PG17/Ruff由既有GitHub Actions验证。

封闭波次 `0de53cb4-d078-4346-843d-221413e2d179` 及更早波次保持原状态/预算；该波次1次准入尝试、0业务执行、0有效样本/9，Smoke/Small/Medium各0/3。本轮新增资源0，不启动/停止/删除现有资源；App退出、PG和独占卷及原始失败证据保留，stash/backup ref不变。新证据仅存负责人指定S盘仓库外受保护目录，仍LOCAL_ONLY；不声称跨电脑归档。PERFORMANCE_BASELINE=NOT_MEASURED，无中位数或TOP5。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。下一步完成本次正常提交及同SHA既有CI后停止，交ChatGPT独立审阅；任一CI失败停止，不重跑。任何新性能波次须重新取得负责人明确批准，不进入FACTOR-03。

见[本轮任务](docs/tasks/BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md)、[基线](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[决定](DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-01)。

---

## 历史状态与接续记录（以下原文保留当时状态，不是当前执行指针）

# 空间当前状态：FACTOR-02 CP-D / RESUME-02 准入失败（2026-12-02）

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

见[本次封闭决定](DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02-admission-stop)。

---

## 历史状态与接续记录（下方保留用户确认前的当时状态，不是当前执行指针）

# 空间当前状态：FACTOR-02 CP-D / RESUME-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-02**，状态 **PARTIAL / CP-D / ORIGINAL_RESOURCE_HOLD**；工程验收ENGINEERING_PASS，CI_HOLD已解除，新波次执行授权APPROVED。

ChatGPT已正式确认CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，并解除CI_HOLD。工程基准为`1f75b68088040cdb3477d0d786725c9d4e634307`，冻结业务仍为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`；Main CI 46687094300、Publication 46687095114、A4-1 46687095017、A4-2 46687095220、Observer contracts 46687094821均同SHA、attempt 1 / SUCCESS。完整pytest为8686 passed、0 failed、1原有skip，覆盖率90.04%；这是工程验收，不是实际性能验收。

负责人通过RESUME-02批准一个全新独立波次、1个PG17容器、1个独占卷及最多9个串行App，独立8小时预算；不需要逐臂重复批准。本轮未改业务、测量器、阈值或历史身份，也未重跑旧CI。

本轮Docker 29.1.3 Linux/WSL2可达，12CPU、15.45GiB；宿主可用内存约16.4GiB。正式工具不带--begin-wave的只读预检返回HOST_READY_CONTAINER_ADMISSION_PENDING，wave_started=false、wave_present=false；VHDX逻辑及实际分配均约36.43GiB，所在卷余量397.9GiB，主证据卷约25.3GiB、独立备用卷约1967.8GiB，证据目录限制ACL已设置。宿主预检通过不等于实时准入通过。

历史现场出现必须确认的差异：按精确ID查询，原失败App、两个PG17诊断容器及CI-STABILITY诊断容器在当前daemon中均不存在；原PG仍存在，但已Exit 255/PID 0、未OOM，与上轮运行状态不同。原独占卷和诊断卷仍存在，两份既有App/PG镜像ID匹配。未启动、停止或删除任何旧资源；缺失/退出原因UNCONFIRMED，已请求负责人说明，不能宣称原容器全部保留。

原封闭波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`的wave、blocked、claim、lease、监督及失败回执六项SHA256全部未变，stash及backup ref保留。原1次准入尝试、0业务执行、0有效样本及原预算事实不变。新波次尚未创建，新预算未消费，新增Docker资源0、业务根任务0；Smoke/Small/Medium均0/3，CP-E至CP-H未执行，PERFORMANCE_BASELINE=NOT_MEASURED，中位数及TOP5均NOT_MEASURED。

当前停止于CP-D的历史现场保护前置核验，等待缺失资源的负责人说明和接续审阅；不因宿主资源通过而越过该不确定状态。不重建旧容器、不恢复旧波次、不自动开启新波次。本轮原始证据仍LOCAL_ONLY；正式治理提交SHA与实际工具工程SHA分开，提交CI以其真实路由和结果为准，不继承1f75b680的完整工程结果。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。原PG17、Worker、Linux监督器及首次实际准入的历史精确原因仍UNCONFIRMED；不重新启动CI专项整改或FACTOR-03。

见[当前状态](PROJECT_STATUS.md#biz-perf-factor-01-current)、[接续决定](DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02)。

---

## 历史状态与接续记录（下方原文保留对应轮次，不是当前执行指针）

# 空间当前状态：FACTOR-02 CP-D / CI-STABILITY-01（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CPD-FIX-01 / CI-STABILITY-01**，状态 **PARTIAL / CP-D / CI_HOLD**。本轮仅整改离线监督器测试的准备阶段时钟与指定安全断言诊断，并同步四份治理文档；原测量器三项整改保留，FACTOR-01保持REVIEW_PASS。新提交完整工程CI及独立审阅未完成，不授权新波次。

整改起点及上一已验证测量器为`e303f91397e9f852ef7c8a2e1460348862b3ad1b`，业务固定`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`；整改开始HEAD/origin/master/实际GitHub master一致，保留RESUME既有四份治理差异。e303f913四条CI成功，Main第2次8499 passed、0 failed、1原有skip、90.04%；首次Worker调用序列断言失败仍UNCONFIRMED，不认定已修复。本次仅七份获准文件，新提交四条同SHA CI及最终工作区结果查实际Actions和执行回执，不能继承e303f913成功。

## CI-STABILITY-01当前工程结论

- 固定整改基准`d75cad55de5cb20d345a1e682edd75b267ac40a6`，业务仍为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`。d75cad55的三条辅助CI成功；[Main CI 46644659354](https://github.com/sssssssssh/ssh_stock/actions/runs/46644659354) attempt 1为8550 passed/1 failed/1原有skip，原PG17统计稳定性节点失败。两轮真实PG17定向诊断共5次调用通过、74.67秒，已独立审阅REVIEW_PASS；历史精确原因仍UNCONFIRMED。
- 负责人批准的完整Main attempt 2为8549 passed/2 failed/1原有skip、覆盖率90.04%；PG17、Worker重连及FACTOR-02全部150项通过，但离线监督器`native_exit`、`setup_hang`两个参数节点失败，后续构建/前端/浏览器验证未执行，聚合FAIL。原Run不执行attempt 3；PG17及Worker历史偶发原因均不认定已修复。
- 本轮确定性注入目录准备、prefix持久化及fsync耗时，原测试6/6在MOCK_CHILD_REAPED断言失败：监督器正确返回MOCK_START_TIMEOUT且未启动子进程。相同注入整改后6/6通过；这确认测试设计矛盾，不证明两次原CI失败的精确原因。仅测试准备阶段时钟暂停，before_start后恢复真实单调时间，原250ms阶段预算及历史监督器实现不变；新增启动前慢准备保护，保留真实固定子进程与全部回收/发布断言。
- 本地隔离Linux验证：监督器文件111 passed（含14失败场景、native_exit/setup_hang各固定10次）、离线合同/导入隔离与parity 197 passed、安全插件/脱敏155 passed、FACTOR-02 150 passed。安全诊断仅增加14个合法参数节点、当前审阅Blob及七个固定断言标签；未知身份/位置/异常继续UNKNOWN，原observer白名单保留。治理/历史合同、全仓Ruff及diff检查通过；新SHA完整CI待实际验收，不将d75cad55结果归属新提交。
- 负责人另行批准1个无网络/无端口Linux App测试容器，复用既有镜像，无PG、无新卷，不启动旧容器；定向验证累计执行预算15分钟，不安装宿主依赖。原失败资源、两个已停止PG17诊断容器、证据/stash/backup ref保留。原始证据仍LOCAL_ONLY；本轮不恢复原波次、不重置原预算、不启动真实性能测量。

以下CP-D资源及CPD-FIX-01实施记录描述2026-12-01原轮事实；当前工程状态以上节和本次实际CI为准。见[本轮决定](DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-01)。

CP-D重新核验：Docker Desktop Linux/WSL2已可达，Docker约15.45GiB/12CPU，宿主启动预检可用内存12.18GiB；VHDX及主证据/独立备用卷准入通过。新建本轮PG17.12、独占数据卷及第一臂App，原11个退出容器未启动、未清理。PG为2CPU/3GiB、App为2CPU/4GiB，无额外swap，loopback共享隔离网络；marker及物理system_identifier已核对。

波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`的8小时原始时钟已启动并封闭；第一臂run_id为`0791f91c-59e5-47c3-8ab5-1d24b9dcd324`，实时初始准入返回UNCONFIRMED/F02_INITIAL_ADMISSION_FAILED。已消费1次准入尝试，实际业务根任务0、业务库0、有效样本0；Smoke/Small/Medium各0/3，CP-E/F/G未执行，CP-H无实测基线或TOP5。App已Exit 1/PID 0；PG、控制库、卷、回执与原预算文件保留，不补跑或启动下一臂。

只读诊断曾在旧磁盘采样器观察到“VHDX identity changed during observation”；该实现将可变mtime/size纳入整体身份比较。随后带stat记录的单次采样未复现，物理ID稳定。首次初始准入异常被通用处理压缩，精确原始拒绝点仍UNCONFIRMED，不能将上述诊断直接认定为首因。另有--begin-wave创建wave.json后输出wave_started仍false的记录缺陷；实际预算以未改写的wave.json为准。RESUME阶段已按要求先提交最小整改建议，随后由本次CPD-FIX-01明确授权实施。原始证据仍LOCAL_ONLY，不声称已跨电脑完整归档。

## CPD-FIX-01整改与验证

- FACTOR-02专用活动VHDX采样：保持只读句柄，三次独立核对配置路径、文件device/inode及物理卷；正常mtime/逻辑增长与身份分开。两次真实分配读取由身份检查夹持，容量取最大、剩余空间取最小；缩减、矛盾、未知指标及五秒新鲜度异常失败关闭，不重试、不放宽原单臂/整波增长和资源阈值。旧R6采样器及测试原样保留。
- 初始准入：区分波次验证/资源清单、容器隔离、PG物理配置、宿主/VHDX、容器资源、ResourceGuard及证据/lease阶段；只输出固定阶段/白名单错误码和安全异常类别。claim、观察器构造、首份采样与lease写入失败也分别尝试撤销lease、封闭波次和保存失败回执；存储失败明确UNCONFIRMED，保留资源、拒绝后续臂。
- 波次状态：普通预检不启动波次；创建成功报告wave_started=true；写入不确定保留原文件并标UNCONFIRMED，后续回执失败仍报告已创建事实，已存在/封闭波次拒绝覆盖，不重置时钟。
- 本机FACTOR-02完整定向 **150 passed**；固定e303f91参考函数的RED为28 failed/2 passed，原mtime/size误拒和失败保护缺口已复现。旧R6/历史/治理扩大闭包 **748 passed/1 failed**；唯一失败为既有Windows CRLF与Git LF精确字节比较，20项LF表示合同独立复核通过，未改原件或断言，Linux CI仍须独立通过。本机无既有Ruff/完整业务依赖，交既有同SHA CI验证，不安装宿主依赖、不创建验证容器。

原CPD-FIX-01工程整改不等于实际准入通过：该轮新增Docker资源0、业务根任务0、旧波次未恢复、新波次未启动，原1次准入尝试/0业务执行/0有效样本及原预算不变；PERFORMANCE_BASELINE=NOT_MEASURED。见[基线摘要](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[原中止决定](DECISION_LOG.md#dec-20261201-biz-perf-factor-02-resume-001)和[限定整改决定](DECISION_LOG.md#dec-20261201-biz-perf-factor-02-cpd-fix-01)。

## 上一正式基准与已验证能力

- 上一正式master：`22bd37eb41f07a7f1e3b35969fcf3d5de5db48e6`。同SHA四条工作流均completed/success：[Main CI 46216695108](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695108)、[Publication V1.3 46216695105](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695105)、[A4-1 46216695102](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695102)、[A4-2 46216695116](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695116)。完整pytest **8400 passed、0 failed、1原有skipped，覆盖率90.04%**；原有skip为独立Linux lab未获运行批准。
- 单次JSON序列化、候选复合主键等值JOIN已正式发布并通过当前正确性/隔离PG17验证；W04A历史身份分离及R1 V4接续已通过。历史pin和V1/V2/V3/V4 manifest保持，V4仅OFFLINE_INTEGRITY_ONLY、execution_authorized=false。
- 以上测试数和覆盖率只归属于22bd37e；该治理收尾随后已发布至本轮开始基准4f78d020。本轮测量器的新提交单独取得CI，不追填自身SHA反复提交。整体因子性能尚未验收。

## 原电脑实际清理与同步

- 负责人已手动完成原CSV限定的 **188/188** 文件清理；逐路径核验全部不存在。清理前保留的15项恰为7 tracked修改、8 untracked；原始哈希未变，无清单外误删，原1671个tracked文件全部保留。
- 15项复核：12项源码/测试与22bd37e的Git内容相同，其中2项原始字节相同、10项仅CRLF/LF不同；3项治理旧稿由正式版本接续，无独有未提交业务成果。用限定15项路径的Git stash保存原现场，再正常快进master，未重提旧修改或覆盖云端成果。
- 原电脑先从`84d8374f2954ac4996254350e3d96c575ebfead7`快进至22bd37e，治理登记后已同步4f78d020；本轮开始实测 **HEAD = origin/master = GitHub master，工作区CLEAN，tracked/untracked/staged均0、无冲突**。本轮提交推送后仍须再次验收原工作区，不能以另一干净克隆替代。
- 原201份受保护恢复副本、当前15项原件副本、原stash及backup ref完整保留，另保留本次15项接续stash；不上传备份、不删除Git引用或Docker/数据库资源。清理由负责人手动完成，Codex未重试此前被拒删除。

## 正式治理批准与关闭边界

负责人于2026-11-29正式批准[PROJECT_CHARTER v1.1](PROJECT_CHARTER.md#charter-v1-1-approved)和[PROJECT_ROADMAP v1.1](PROJECT_ROADMAP.md#roadmap-v1-1-approved)：长期业务范围、能力分级、已有模块复用和阶段顺序已确认；旧v1草案及历史决定保持原日期语境。十份核心治理/业务文档完整；本轮仅整改获准测量工具、对应测试及必要治理。

原清理与同步阻塞已解除；本轮新提交工程CI与测量准入分别判断。README现时入口已修正；历史“本地清理阻塞/待确认”保留当时语境，不改写历史为当时已通过。

**S3/S4：BLOCKED；W05：HOLD_REAL_EXECUTION；C2：NOT_ADMITTED；因子计算性能：PERFORMANCE_OPEN。**

停止历史全量归档、D01–D23逐批补证、121路径归档工程及Native基础设施继续开发。正式冻结身份、历史失败记录、PIT/收益/Decimal、发布事务和安全断言不变；工程CI不授予性能或生产执行权。

## 下一步与停止点

本轮完成CI-STABILITY-01有效整改、治理同步、提交推送及新SHA一次必要CI后停止；任一CI失败即保留证据，不重跑，交ChatGPT独立审阅；当前文档未提前宣称新CI通过。下一步仍为 **BIZ-PERF-FACTOR-02的CP-D至CP-H**，任何后续恢复、新波次及预算安排另须明确授权。原波次已封闭且第一臂已消费，不自动补跑、不重置原预算、不关闭监督、不启动FACTOR-03。正式性能验收后才另行批准部署和现场验证。

[任务入口](docs/tasks/README.md#biz-perf-factor-01-handoff)、[本轮决定](DECISION_LOG.md#dec-20261129-gp-g03-closeout-final-001)、[运行与开发](README.md#current-operation-entry)。下方旧状态仅为对应历史轮次事实。

---

## 历史状态与接续记录（以下原文完整保留）

### SIMPLIFY-FINAL历史接续快照（保留当时事实）

<a id="g02-current-20261127"></a>
<a id="g01-current-20261127"></a>
<a id="gp-simplify-02-current"></a>
<a id="gp-simplify-final-current"></a>

# 空间当前状态：项目精简收尾与正式版本同步（2026-11-28）

唯一任务：**GP-G03-SIMPLIFY-FINAL**。负责人已独立审阅验证版本，批准在现有验证工作树完成治理与任务入口最小整改；新提交取得必要完整 CI 后，按仓库规则正常合并或快进云端 master。原 master 脏工作区继续保护，不强制 pull/reset/覆盖。完成后停止，不自动开始性能实验。

## 已验证版本与本轮边界

- 已验证源码：`358faf0d5bba7bd3c51f9356b04aa5ca28b44a25`，分支 `codex/gp-simplify-02-validation`；[CI 46132408023](https://github.com/sssssssssh/ssh_stock/actions/runs/46132408023) completed/success，完整 pytest **8395 passed、1 skipped、0 failed**，覆盖率 **90.03%**。唯一 skip 为既有独立 Linux lab 授权未满足，不新增 skip/xfail、不降低70%门槛。
- 单次 JSON 序列化与候选复合主键等值 JOIN 已通过该版本当前正确性、隔离 PG17 及完整回归；W04A 历史/当前分离和 R1 V4 接续通过，原38项及后续25项失败均已消除。历史冻结身份及 V1/V2/V3/V4 manifest 保留；V4 仅 OFFLINE_INTEGRITY_ONLY、execution_authorized=false。
- 上述数字只属于 `358faf0d...`，不是本轮尚未产生/验证的新提交结果。本轮只改三份治理文档和任务入口测试；业务源码保持已验证内容。新提交与最终 master 的实际 SHA、CI 结果在交付回执核对，不为追填文档自身 SHA 反复提交。
- 修改前云端 master 为 `84d8374f2954ac4996254350e3d96c575ebfead7`；合并前须再次核验。正式云端发布不等待本地清理；独立干净检出验证最终 master 的文档、源码、测试及恢复依赖。

## 精简结论与安全门禁

停止 D01–D23 历史全量归档、121路径归档工程和 Native 实验基础设施继续开发。历史决策及失败证据保留其原日期/版本，不伪造历史验收；两项局部优化的正确性通过不代表整体因子计算性能通过。

**S3/S4：BLOCKED；W05：HOLD_REAL_EXECUTION；C2：NOT_ADMITTED；因子计算性能：PERFORMANCE_OPEN。** 旧 admission 不复用，不修改旧 pin/manifest，不启动未经授权的 Worker、生产访问或 S1–S4 负载。

实际清理 **0/188，CLEANUP BLOCKED**：原 SIMPLIFY-01 CSV 是唯一范围；此前删除被自动审批拒绝（blocked by policy），无正常许可不重试、不换工具/环境绕过。全部文件、原 stash、backup ref 与受保护临时恢复副本保留；未完成清理和保留修改核对前，原 master 的203条未提交路径不强制同步，不能宣称 CLEAN。

## 下一步与停止点

本轮完成新提交验证、云端正式发布及独立干净检出核对后停止。后续任务回归**因子计算性能优化**：围绕真实 FactorService/Worker 的读取、计算、候选读写和 PG SQL 瓶颈，先明确当前身份、隔离数据、预算与资源保护，再按独立任务书做最小等价优化和性能验证；整体正式性能目标未验收，不重启 Native 或全量历史归档。

任务编号由顶部唯一“唯一任务”入口声明，与[任务交接](docs/tasks/README.md#gp-simplify-final-handoff)一致；决策见[本轮决定](DECISION_LOG.md#dec-20261128-gp-simplify-final-001)。下方旧“当前/待验证/禁止合并”等措辞仅代表各轮记录，已由本轮明确授权接续。

---


## SIMPLIFY-02/R1 历史接续快照（保留当时事实，已由顶部接续）


# 空间当前状态：历史身份整改与清理收尾（2026-11-28）

唯一任务：**GP-G03-SIMPLIFY-02-R1**。仅在现有 `codex/gp-simplify-02-validation` 工作树整改并推送验证；原 master 工作区保护，不合并 master。前轮 SIMPLIFY-02 保持 PARTIAL。完成后停止供 ChatGPT 独立审阅。
整体因子计算恢复仍 **OPEN / PARTIAL / PERFORMANCE_OPEN**，正式端到端性能与容量未验收。

## R1 当前接续与身份边界

整改起点为验证提交 `e9d011b675f882db38118cccebc84369c3495b7a`；master 仍为 `84d8374f2954ac4996254350e3d96c575ebfead7`。前轮 [CI 46113793334](https://github.com/sssssssssh/ssh_stock/actions/runs/46113793334) 完整 pytest 8320 passed / 38 failed / 1 skipped，覆盖率90.04%；5项业务测试兼容失败已消除，剩余22项W04A及16项R1身份失败为本轮范围。

W04A保留18组历史LF/CRLF pin和原负例，逐blob核实后在准备阶段提取历史材料，实际校验阶段无Git；当前治理结构、状态、引用及原历史决策另行检查。R1保留V1/V2/V3原manifest和身份；V4固定绑定当前业务及必要适配源码，仅OFFLINE_INTEGRITY_ONLY、execution_authorized=false。V4 baseline只标识整改起点，最终绑定由固定逐文件SHA256定义，不把父提交树当最终源码，不重新归属旧证据。见[本轮决定](DECISION_LOG.md#dec-20261128-gp-simplify-02-r1-001)。

本轮5个历史契约模块在一次性LF测试副本中159 passed（Python 3.12.7 / pytest 7.4.4 / 安全插件启用），与前轮CI的38失败逐节点对应全部通过；当前工作树W04A另74 passed。业务集合本机因缺loguru收集失败，未安装依赖；完整Linux/PG17与Ruff仍待当前SHA的Actions验证，不预填PASS。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、PERFORMANCE_OPEN保持。188清单及恢复材料保留，既有删除策略拒绝继续有效；无正常删除许可时CLEANUP BLOCKED，不换工具绕过。下列SIMPLIFY-02执行数字保留其前轮时间，不覆盖本节。

### R1 验证补充

提交 `485e009980c2688849a070e46d87b08318cf96fa` 的 [CI 46128163325](https://github.com/sssssssssh/ssh_stock/actions/runs/46128163325) 已完成：8368 passed / 25 failed / 1原有skip，覆盖率90.04%。原38失败逐节点全部通过，当前业务定向606项及Publication/PG17相关57项均通过；25项新失败均是W04A测试模块本身被旧六文件精确字节合同保护的入向依赖，不能通过改旧pin解决。

补充整改恢复该冻结测试模块原字节；新增历史准备/当前治理检查移至非冻结测试区，单节点A20的fixture只在准备阶段提取固定历史材料，原测试体仍执行且无运行时Git。旧60dacb8六文件校验器、固定哈希和全部负例，以及R1原历史隔离源文件保持原样。当前治理检查单独运行，不把历史材料当当前验证；补充后的8模块定向回归在LF副本中197 passed，安全插件启用，包含原38及六文件保护依赖；旧六文件当前字节检查6/6通过。补充提交的完整CI仍待验证，不合并master。

## 整体目标与已实现能力

空间是 TuShare / PostgreSQL 17 的股票趋势研究系统。Raw/PIT 与质量、因子及市场/板块/趋势机会、历史研究、组合/回测/Decimal 会计与风控、实验/Walk-forward、九个只读 Agent 工具及工作台、模拟持仓和独立 API/Worker/Scheduler 已有实现。
已有功能不等于所有业务数据、LLM、容量或生产状态均已验收；完整边界继续以章程、PRD、系统设计和 PROJECT_RULES 为准。

## Git 基线与工程证据

- 本轮起点 master、origin/master 与实时 GitHub master 均为 `84d8374f2954ac4996254350e3d96c575ebfead7`。
- 该 SHA 已核查的历史工程工作流：Main CI [45936377210](https://github.com/sssssssssh/ssh_stock/actions/runs/45936377210)、Publication V1.3 [45936377177](https://github.com/sssssssssh/ssh_stock/actions/runs/45936377177)、A4-1 [45936377239](https://github.com/sssssssssh/ssh_stock/actions/runs/45936377239)、A4-2 [45936377054](https://github.com/sssssssssh/ssh_stock/actions/runs/45936377054)，均 completed/success、push/attempt 1。
- skipped 的性能/容量作业未执行；旧 CI 和旧诊断不验证本轮源码。最终交付须按当前提交 SHA 的测试/CI 及本轮仓库外回执判断，不在文档中预填自身提交 SHA 或未来成功。
- 本地 Docker Linux daemon 当前不可用，不启动保留容器。任务书允许在独立验证分支上通过 GitHub Actions 的隔离 PG17/完整回归验证，master 仅在必要门禁通过后接续。
- 当前验证门禁 **HOLD**：首轮完整回归10488个case，43失败、1跳过。5项为测试与当前序列化/查询结构的兼容问题；已作本地最小修正，尚未运行验证。另外22项W04A检查绑定三份治理文件旧字节，16项R1检查绑定publication旧源码；旧身份如实失效，不更新旧pin/manifest、不跳过安全断言来制造通过。最终结果以本轮回执为准，master不接续。

## 当前优化、瓶颈与输入边界

保留 `backend/app/services/data_publication.py` 的单次 JSON 序列化和候选复合 PK 等值 JOIN。旧 range/LATERAL 候选 lookup 曾是历史 S2 主要瓶颈；旧 500-key 诊断从约 3.9–5.4s/297k–421k buffers 降至约 3.8–5.8ms/2.5k–3k，但不是当前整链测量。
JSON R4 旧局部收益来自应用层重复 dumps/loads 减少，不证明 PG server-side 加速。cursor、EXPLAIN server、wall 及 Python 残余时长不能混为一谈；n_dead_tup 估算不证明物理清理，基线须有明确统计/清理口径。

候选单测通过 RecordingSession 直接验证真实方法的 SQL/bind，保留独立 legacy serializer 金标，不依赖已退役 profile 镜像。新旧 SQL 用隔离 PG17 比较五种候选状态及 JSONB/DATE/UUID/原像结果，允许正确的主键 probe 或等值 Hash Join，不强行固定计划。
JSON 的 int/bool/None 对象键遵守标准 JSON 转字符串和 JSONB 最后键胜出的原语义；重复字符串化键不宣称普遍 wire 字节相等。非法 tuple/date/Decimal 对象键及 NaN/Infinity 仍失败，值的 Decimal fallback 不转 float。序列化失败后移到批次 bind，新增第二批失败/第一批回滚验证；不改现有生产事务或业务参数。

## 必须保留的历史限制和安全约束

- R5 基线是旧干净 `45ff428d...`，74 case 中 68 current-subject + 6 历史 subject，包含 2 pure case；不能替代 dirty R4 或当前源码验证。R1 的 34=32 PG+2 pure；372s 与 suite 363.118s 的边界未绑定。D01/D02 历史 HOLD 仅作局限记录，不再追索缺失采集链、不重跑历史负载，不阻塞无关业务提交。
- S1 paired publish 只约改善 1.02%，未达正式 >=30%；S2 五场景仅历史 optimized-only 诊断，**NOT_PAIRED**；S3 曾 OOM/超时、宿主磁盘耗尽/SIGBUS，仅 2/3 jobs 完成，未通过。保留数据库、容器、卷和生产数据均不属文件清理范围。
- B 优先遮蔽 A，B NULL 不回退 A，tombstone 隐藏 A；首次 preimage、500 行边界、owner/source、锁序、原子发布/回滚保持。取消注入不能另开持锁冲突的写连接；异常、取消、未知提交不得写成空成功。
- 唯一 owned DB 的 token/marker/OID、原 claim 和精确退出/完整 case/group 证据不齐则保留，不广域 drop/kill、不对未知删除重试。恢复探针和子进程启动/退出均受总预算约束，缺 backend/阶段证据先失败关闭，不泄露异常中的凭据。
- 宿主物理盘/VHDX 与容器内 free space 分离；监视器身份、新鲜度、单调时钟、最大时限、失联/满盘和精确 App graceful stop 都须验证。OS flush/readback、CONFIG_ONLY、假签名/模拟 callback 不证明物理 durability 或独立运行准入。

## 精简范围和仍关闭的门禁

负责人批准原 CSV 的 **188 个 untracked 文件**清理（157 冗余 + 31 提取必要结论后删除）；原 201 路径保留 **13 个**，5 个 tracked 修改全部保留。必要结论已按上述主题及 [本轮决策](DECISION_LOG.md#dec-20261128-gp-simplify-02-001)归并，不拼接历史原件。
全量回归另发现两份既有tracked测试需最小兼容整改：`tests/unit/test_factor_recovery04_candidate_preparation.py`保持旧AST金标并补齐序列化边界，`tests/integration/test_publication_lookup_v13.py`增加逐行值校验并接受受限等值Hash Join。连同原13路径共15个整改候选；删除清单仍只188项，不新增删除范围。后续本地测试修正尚未获当前CI验证。
停止 D01–D23 全量归档和 121-path 发布计划。两份恢复/盘点过程报告退役；不建立新的永久归档/审计工具。旧正式冻结 artifact、manifest、历史 Git 对象和既有备份不改。

当前实际清理 **0/188**：精确路径/hash 校验后的删除命令被自动审批策略拒绝（仅返回 blocked by policy），未执行删除；受限临时恢复副本保留。退役是已批准的路线决定，文件清理尚未完成，不宣称已达到13路径的最终工作树。

**Native = RETIREMENT_PENDING_LOCAL；C2 仍 NOT_ADMITTED。** 停止 C2 原生实验基础设施继续开发；未跟踪 native workflow 不进入提交。原已提交 metadata probe 工作流和测试不改，不 dispatch。
保留 R6 contract/runner/host_disk_guard 及三个配套测试的有价值实现，本次不大重构。runner 仍属实验工具，**S3/S4 = BLOCKED**，在数据库连接前以 `R6_HOST_DISK_GUARD_UNAVAILABLE` 硬拒绝。旧 pin `45ff428d...` 不改，目录变化使旧 source manifest/admission 失效；不能静默 repin 或复用旧授权。
**W05 = HOLD_REAL_EXECUTION**；双 Gate 未批准，不继承 R6 许可。

## 后续简化路线与停止点

1. 先完成当前序列化/候选写入/离线因子/磁盘保护/硬拒绝回归，再在新建或明确 owned 的隔离 PG17 验证新旧查询、JSONB、首次原像、Worker 取消/失败/恢复与事务回滚；完整 pytest、Ruff、依赖/收集及 CI 契约按当前 SHA 验收。
2. 测试和精确范围通过后，一次稳定波次交付必要代码及治理文档；若只能由 Actions 验证，使用独立验证分支，不将未验证代码直接推 master。失败则保留有效整改/临时恢复材料，不强推。
3. 本轮结束后，最小负载 runner 的新准入/源码身份与独立宿主资源保护另行设计审阅；围绕真实 FactorService/Worker、候选读写及 PG SQL 瓶颈逐级验证，保留正式端到端目标，不建设新 Native 大框架。

原 stash 与 backup ref 保留；现有引用只覆盖 188 清理项中 5 个 raw 文件，另 183 个不完整覆盖，清理期间已在受限临时目录建立逐 hash 可恢复副本，不上传/入库，待本轮审阅后再决定其保留期限。
下方历史文字仅为原日期事实。指向本轮退役材料的路径只作历史标识，Markdown 链接已标注退役；不构成现行任务入口、授权或当前 PASS。


下方含 2026-11-17、2026-11-19、2026-11-24 及更早的“当前/下一步/已授权”措辞、旧基线与历史验收。
它们仅适用于各自日期、源码及当轮范围，不替代本文件顶部 2026-11-28 现时指针，不重新授予执行或提交推送许可。

## FACTOR-RECOVERY-05-PG17-ISOLATED-01 独立审阅状态（2026-11-17）

**R5_REVIEWED_PASS_BASELINE_EXECUTION_ONLY_WITH_CAVEATS**。R5 的 PG17 基线执行证据已独立核验；R3/R4 已独立审阅通过。R5-R1 组合覆盖仍待完成，整体恢复仍 `OPEN / PARTIAL`。R4 源码改动未提交，HEAD/origin/master=`45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`。

R5 沿用 `docs/tasks/FACTOR-RECOVERY-05-PG17-ISOLATED-01.md`，仅在本机 Docker internal PG17 中使用合成数据，验证真实 FactorService/Worker execute_claimed_job、候选原子发布、取消/失败/幂等/锁及 500/3450 行有界候选写入。专项授权不覆盖生产/云端数据库、真实 Raw/Derived、Tushare、正式长期 Worker、全市场重算、正式容量或部署。

R5 回执与证据已存在：PG17 JUnit 74/74、离线 JUnit 4/4，均无失败/错误/跳过；JSON 声明的 8 个证据文件 SHA256 全部匹配。原 GP 会话 `01a1e853-1ea3-72b1-bc89-0bc8225c2083` 的 queue message `01a1e8e4-7409-7d50-a094-60f0df24f6aa` 是后续重复排入的旧 R5 请求，仍 pending，应标记为 superseded，不要重跑。

R5 Docker 配置与证据一致：internal=true、无 host port、app 2 CPU/3 GiB、read-only rootfs、workspace/secret 只读、evidence volume 可写。原 app 容器已退出 137 但 OOM=false；当前 app-02 仅运行 sleep infinity，PG17 容器 healthy。当前 base DB 只读审计为 13 ABORTED publications、13 CANCELLED jobs、0 staged candidate rows、0 public factor rows、0 active jobs。旧 `ssh-stock-factor-recovery-test` 默认 bridge/无资源限制，不用于本次 PG 执行。

R5 执行使用干净 HEAD `45ff428d...`，不是 R4 未提交工作树。74 个 PG 集成 case 中 6 个是 `REJECTED_CANDIDATE_NOT_CURRENT` 历史实现证明，68 个测试当前实现；4 个离线 case 来自未跟踪本地源文件。基准仅覆盖 NEW_ONLY 的 500/3450 行，3450 行 wall 慢 0.46%、SQL execute 慢 2.52%，不能据此关闭性能问题。R5 独立审阅报告：`docs/acceptance/FACTOR_RECOVERY_05_PG17_ISOLATED_01_INDEPENDENT_REVIEW.md`。下一步是 R5-R1：在隔离 PG17 中用 R4 当前工作树运行最小 Worker/FactorService 交叉集成子集；完成前不进入 R6。容器、PGDATA 和证据卷保留，不删除。

---

## FACTOR-RECOVERY-06 最新状态（2026-11-17 17:28）

**R4_REVIEWED_PASS_SOURCE_OPTIMIZATION_DIAGNOSTIC_ONLY**：R3/R4 均已完成独立审阅。R4 在隔离 Docker PG17.12 上完成 120/120 单测、32/32 Publication 集成测试、Ruff/CLI PASS、36/36 matrix、3/3 plan-only、94/94 工件 SHA256；395 条 VACUUM VERBOSE 表级报告全部 VERIFIED，dead_not_removable 最大值 0。R4 最终审计无公开因子/候选/PUBLISHED/活动任务/preimage/scope/临时 DB/其它会话残留。

R3→R4 的 3450 行 NEW_ONLY / EXISTING_ONLY / MIXED upsert wall 中位数分别改善 28.29% / 30.07% / 24.00%；12 个矩阵组全部改善 18.47%–35.37%。EXISTING_ONLY 3450 的 JSON dumps 6928→14，逐行 dumps 6900→0；全部 36 cells 的 bind bytes、SQL 分类/计数/fingerprint、输出 digest 与合成 key digest 对照一致。R4 是应用层 JSON 准备优化，不能宣称 PG server-side 加速；单个 EXISTING_ONLY store plan-only 样本为 36.139ms（R3 20.766ms）。

基线 HEAD/origin/master 仍为 `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`；R4 源码修改尚未提交，工作树 dirty；无 commit/push/CI。Live GitHub master 未独立查询。R1/R2/R3 原始库与证据均保留。

**整体因子计算恢复仍 OPEN / PARTIAL。** 下一步建议 R5 有界、分级、纯合成数据的真实因子计算端到端验证；最大规模、资源预算、超时、checkpoint/cancel 和恢复协议需先形成任务书并单独批准。不得将 3450 行 SQL profile 结果外推为 144 万行容量或生产恢复。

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

负责人已在本会话明确批准在精确 SHA `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908` 上执行 R3：现有隔离 Docker PostgreSQL 17、纯合成数据、36 个 EXPLAIN-free matrix cells + 3 个独立 plan-only cells。授权记录见 [DEC-20261117-001](DECISION_LOG.md)。

- 当前任务：FACTOR-RECOVERY-06 R3（退役历史路径：`docs/tasks/FACTOR-RECOVERY-06-R3-VACUUM-VERBOSE.md`），状态 `OWNER_APPROVED / IMPLEMENTED / DOCKER_REVIEW_PENDING`；本地 HEAD 与 origin/master 均为目标 SHA，工作区只有既有未跟踪交付物，无提交推送。
- R1：36+3 执行完成但死元组污染性能基线，`INVALIDATED_FOR_PERFORMANCE_CONCLUSIONS`；原数据库与证据保留。
- R2：估算 n_dead_tup 触发 fail-closed，候选 upsert 前停止；精确审计为空，15 组清理完成，原数据库与证据保留。
- R3：已实现 VACUUM VERBOSE 物理清理 notice 解析、精确 COUNT(*)、setup/teardown 独立证据及失败关闭；单元测试、Ruff、CLI help 和 PG17 36+3 尚待独立 Docker 审阅者执行，不预填结果。
- R3 数据库：`ssh_stock_recovery_profile_r3_test`；证据目录：`/evidence/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_R3`。运行前须重新核验 PG17 版本、物理 system_identifier、`v14.test_instance`、secret、只读源码挂载、可写证据卷及目标 SHA。
- 本次许可仅覆盖上述隔离诊断与其定向验证。禁止访问生产/云端业务库、读取主机 `.env`、启动正式 API/Scheduler/Worker、拉取 Tushare、全市场补算、容量/生产性能验收、修改业务 SQL/算法/Schema/迁移、部署、GitHub Environment 操作、提交/推送/CI。R3 是 controlled warm-cache profile，不代表 cold-cache、生产提速或因子计算恢复完成。
- R3 完成后：独立审阅真实调用链、SQL 分类、计划与计时，形成瓶颈归因；整体因子计算恢复继续 `OPEN / PARTIAL`。若后续需要业务代码修改或业务库操作，须按其实际影响范围另行明确授权，不从 R3 许可推导。

---

# ssh_stock 当前状态与唯一执行指针

## G0 治理文件收口当前接续（2026-11-06）

G0-W00 只读事实核查及补充报告已完成独立技术审阅，事实核查通过；这不等于负责人
已完成全部治理验收。本轮 G0 / GOV-20261102-001 文档收口及 master 提交推送已获负责人
明确批准，当前唯一执行步骤为最终文档提交和本次精确 SHA 的普通 CI 核验。
普通 CI 完成前保持 REVIEW_PENDING / CI_PENDING，不预填尚未发生的成功结果。
全部交付验证满足后仅提出 G0_CLOSEOUT_VERIFIED / OWNER_FINAL_CONFIRMATION_PENDING，
由负责人最终确认后才可将 G0 正式标记 DONE，不凭技术审阅或 Codex 自检自动关闭。
原始核查基准 master、HEAD、origin/master、实时远端均为
`cac3a1c38b23167d0f30fac99994def12d84a8b2`；本轮开始时仅有三份已批准的治理文档修改。
最终 SHA、Run ID、Job/Step 和验收结果以本次 GitHub 实际返回及最终交付报告为准；
不为追填文档自身 SHA 再次提交，不以旧 SHA 成功或 skipped 代替本次工程验证。
交付后下一项仍为申请 P0-W01 独立授权，不自动执行 P0-W01/W02。

- 业务主线不变：历史读取 → 转换与因子计算 → 候选查询/写入 → 质量核验 → 原子发布。
- 04-E：CLOSED；04-F：NOT_STARTED。关闭边界见[04-E 最终验收结论](docs/tasks/BIZ-PERF-04-E.md#最终验收结论)。
- 03-A-R1：PARTIAL；Windows OFF `0xC0000005` 根因 UNKNOWN，有效 OFF/ON 配对 UNAVAILABLE，
  三对额外开销 ≤3% 仍 NOT_VERIFIED；[原失败与验收记录](docs/acceptance/BIZ_PERF_03_A_R1_closeout.md)保留。
- 03-B：已有环境适配、单次控制器及测量/安全合同实现；历史
  [Run 41991816127](https://github.com/sssssssssh/ssh_stock/actions/runs/41991816127)
  为 completed/success、attempt 1，目标 SHA `057dfe861f940a5284b594db9ef45c2257cec688`，
  日志记录 `BIZ03_COMPLETE_DIAGNOSTIC_ONLY`。这只证明一次小规模合成诊断完成，
  不代表正式性能、容量或生产资格通过，也不替代 R1 配对及开销验收。
- 03-B 后续运行审批引用尚未完整登记；既不推测历史运行违规，也不推导当前运行授权。
  初始适配批准、历史运行事实及未来运行许可分开；旧 NOT_RUN 等记录保留其当时语境。
- 正式容量验收：PENDING；生产读性能授权：NOT_AUTHORIZED。

本轮授权及重复决策编号消歧见 [DEC-20261106-001](DECISION_LOG.md)。不修改历史证据，
不启动 04-F、P0、P1/P2/P3、PG17、OFF/ON 或三对测量，不操作 GitHub Environment、
业务数据库或部署。下方旧“当前”指针均为历史快照，不构成本轮执行或提交推送许可。

## BIZ-PERF-04-E 当前唯一接续（2026-11-06）

负责人明确要求“根据任务书进行修改，推代码”，仅授权04-E离线统一证据合同及master交付。
修改前master/HEAD/origin/master/GitHub master一致为
`946db5679a9cb2b7c12d9bd8ca035fe0f26f4bd8`，CLEAN。
同SHA前置CI42156606243、A4-2 42156606260、Publication42156606217、A4-1 42156606225
均completed/success后才实施，不借用旧SHA通过结果。

04-D代码交付核验COMPLETE；真实Linux安装Run42156106471/attempt1、target
ab5e29df5aa230076069dd587557720c2db382dc已核实VERIFIED，67包、pip check、148项合同通过。
四份原始JSON及工件索引追加归档；旧离线validation的false/NOT_VERIFIED保留其历史语境。
04-D负责人最终验收REVIEW_PENDING，不自动DONE。

04-E新增标准库只读校验器、12项固定A～D证据包和确定性完整性报告；
本机LF原字节副本新增108项通过，可执行A/C/D/E合计319项通过；
全A～E因Windows缺resource在旧04-B收集时中止，未改旧断言或跳过。
04-E工程交付、已执行CI验收及文档收尾CLOSED，关闭范围由负责人04-E-CLOSEOUT任务书确认。
本轮文档核查基线master/HEAD/origin/master/GitHub master均为交付提交
`63cbc04bc257e62080df34561f7865a5f18941f4`，工作区CLEAN。
[GitHub CI Run #241 / 42172026323](https://github.com/sssssssssh/ssh_stock/actions/runs/42172026323)
已复核为同SHA、push、attempt 1、completed/success；test Job127741836728：
5936 passed、0 failed/errors、816 warnings，3338.22秒；覆盖率90.02%。
最大窗口专项1 passed、1 deselected（另有2 warnings）；迁移及Compose构建等工程检查成功。
关联检查23项：11 success、12 skipped，不能写成23项全部通过。
A4-1隔离基线、A4-2 Laboratory/Acceptance Gate、Publication Candidate Performance、
Capacity及Publication Release Gate均skipped/未执行，不是正式实验或发布验收通过。

BIZ-PERF-04总体仍未完成；正式容量验收PENDING，生产读性能授权NOT_AUTHORIZED：
capacity_ready=false、formal_capacity_complete=false、production_read_authorized=false、
read_performance_pass=NOT_CLAIMED。合成测试不证明业务数据库、Worker或生产并发容量。
04-A UNKNOWN、04-C NOT_ASSESSED及上述04-D VERIFIED/最终验收待确认分别保留，
不改写A～D原始证据、Manifest或历史validation。
本次仅回填两份文档，没有本地重跑测试、数据库/Worker/安装/性能操作；
精确证据和关闭边界见[04-E最终验收结论](docs/tasks/BIZ-PERF-04-E.md#最终验收结论)。
交付后停止等待负责人审阅，04-F为NOT_STARTED，不创建或启动下一阶段任务。

业务主线仍为历史读取→转换计算→候选查询写入→质量核验→原子发布的性能问题，
03-A/R1继续PARTIAL、BIZ-PERF-02及B0撤回结论不变。
本轮没有业务库、PG/Worker/容器、原始大数据生成、容量、性能、生产、部署或新安装授权。
下方04-D及更早指针均保留当时历史语境，不重新授予执行权限。

## BIZ-PERF-04-D 当前接续（2026-11-06）

04-C已由负责人验收关闭（c397821d），不追加其非阻断修改。本轮仅独立Linux完整锁及验证器。
67包=22直接+45传递，历史版本不变，目标wheel哈希校验通过；本机Linux安装NOT_VERIFIED，
transitive_lock_complete仍false，不把普通CI当新锁验收。旧入口/协议/授权不变。
交付后REVIEW_PENDING，04-E/F未授权，详见[04-D](docs/acceptance/BIZ_PERF_04_D.md)。

## BIZ-PERF-04-C 当前接续（2026-11-06）

04-B精确SHA decaaba86535575e307edd676221ec066517caf6的主CI42073561595及三条配套均success，
按负责人条件正式关闭。其主test 5651 passed /90.02%；随后仅实施04-C独立版本化状态合同。
五类状态/证据分别验证，未检查NOT_ASSESSED；不授予容量、性能或生产许可。
交付后REVIEW_PENDING，04-D～F未授权，详见[04-C](docs/acceptance/BIZ_PERF_04_C.md)。

## BIZ-PERF-04-B 当前接续（2026-11-06）

负责人已验收关闭04-A（9df4cfed），不追加其修复。当前仅04-B确定性离线生成器，
S1兼容、S1～S4显式生成/校验，交付后REVIEW_PENDING。无Worker/数据库/实验或04-C～F授权。
基线9df4cfed，本轮交付见[04-B](docs/acceptance/BIZ_PERF_04_B.md)。下方保留历史语境。

## BIZ-PERF-04-A SQL 终态计数一致性（2026-11-05）

本轮仅修复合成测量的终态快照与跨文件证据合同；基线为
`057dfe861f940a5284b594db9ef45c2257cec688`。旧进度快照已离线 RED 复现。
根计数在 create/claim/execute（含 Worker finally）返回后冻结，独立终态查询、
摘要核验和实验库销毁不计入根计数。历史文件仍可解析，但新完整证据必须绑定同一版本化快照。
真实 BIZ03 Run 41991816127 保留原件，不重跑；SQL SELECT/UPDATE 逐条差异仍 UNKNOWN。
仅授权 04-A 开发、定向验证、master 交付及自动普通 CI；04-B～F、实验和业务库均未授权。
交付后停止等待审阅；本轮不提供容量、性能或生产资格。详见
[04-A 交付与合同](docs/acceptance/BIZ_PERF_04_A.md)。


## BIZ-PERF-03-B 最小修正接续（2026-11-05，当前唯一任务）

负责人本次仅授权修复第七Workflow外部Action完整SHA固定与420秒内的清理/归档阶段切换，
允许master提交推送并等待普通CI；未授权真实性能dispatch或任何GitHub设置/数据库操作。
修改前HEAD/origin/master/实时远端均为de7081a77567081a8c31a41a8960455cbd2d874e，clean，已快进拉取。
官方Action SHA已从官方Git refs和commit页双核；新增27项离线边界/失败路径测试通过，
原治理合同与当时20项新用例合计117通过，Ruff通过。旧BIZ测试在Windows合跑105通过/9项POSIX
接口缺失，未改原断言或跳过，交由普通Linux CI核验；不可将本地结果冒充最终完整回归。
清理完成立即替换watchdog；归档截止=min(cleanup_finished+30,T0+420)，419可归档、420停止，
重复进入不续期；超时export失败不能触发最终上传。原提前INCOMPLETE前缀保留。
范围及官方来源见[修正记录](docs/acceptance/BIZ_PERF_03_B_actions_runbook.md)。
状态为PATCH_IMPLEMENTED / REVIEW_PENDING / LIVE_NOT_RUN；最终提交普通CI在推送后核验，
此处不追填自身SHA。交付后停止等待负责人审阅，不自动dispatch。
B0仍WITHDRAWN，原六份Workflow及原串行完整回归、70%覆盖率、实验协议/数据/开关不变；
业务性能继续PARTIAL/PERFORMANCE_OPEN。下方各段均为其原轮次历史事实，不授权扩大范围。

## BIZ-PERF-03-B 当前接续（2026-11-05，环境适配）

负责人已审阅通过W00/W01，批准Actions环境适配代码、离线合同及master提交推送；
未批准真实性能dispatch、Environment/reviewer/Secrets/Variables操作或W02业务优化。
修改前HEAD/origin/master/实时远端一致为b27fa109530002f2cddbb1a4c28b356bad11b398，clean。
新增第七个独立手动Workflow与最小controller，保留原六份Workflow和业务源码。
当前唯一执行任务为本适配交付，ADAPTATION_IMPLEMENTED / REVIEW_PENDING / LIVE_NOT_RUN。
离线255项通过；Ruff与diff检查通过。扩展历史合同213通过，另3项严格clean-tree门禁在未提交
工作区报A4235_DIRTY_TREE；提交后只复核这三项，不修改其断言，结果以交付回执及同SHA CI为准。
两项有界进程/失败前缀缺陷均先RED再修复；原始回执摘要见
[离线验证](docs/acceptance/biz_perf_03_b_actions_offline_verification.json)。普通CI不等于本实验通过。
真实根任务尝试0，PG/容器创建0，新实验NOT_RUN。下一步交付后仅等待负责人审阅，禁止自动dispatch。
CI-OPT-02 B0继续WITHDRAWN、原test串行；b27fa109 observer失败根因UNKNOWN，未修改该模块。
R1/业务性能仍PARTIAL/PERFORMANCE_OPEN；本阶段不关闭它们。
范围/协议/后续人工设置见 [Actions操作说明](docs/acceptance/BIZ_PERF_03_B_actions_runbook.md)。
下方CI-OPT-02等段落保留历史接续事实，不能解释为本轮恢复CI并行或修observer的授权。

## CI-OPT-02 当前接续指针（2026-11-04）

当前唯一执行任务为CI-OPT-02失败收尾，状态W03 PARTIAL / B0 WITHDRAWN。
负责人已确认方案B、上限2；实际Linux为pilot 8 passed、serial 5289 passed/128 failed。
本轮按停止条件撤回B0并恢复原串行，保留原5407测试；B1未启用，下一步审阅失败及前置差异。
详情与原始工件摘要见docs/tasks/CI-OPT-02.md及docs/acceptance/ci_opt_02/withdrawal.json。
修改前 master/远端/GitHub 均为252f7559f8ab86de3420c0aaad825e819fb38a40。
最新CI-OPT-01代码运行57edac41已有5407 passed、90.02%的完整工程证据；其前轮失败仍保留。
本轮先收集5407节点，实施阶段新增18项候选合同；候选执行后因128失败撤回。历史W00分片建议与当前停止结论见
[CI-OPT-02](docs/tasks/CI-OPT-02.md)。既有批准不自动允许继续迭代失败候选或进入B1；本轮不再追加修复刷绿。
以下原CI-OPT-01状态段保留历史时间，不作为当前唯一执行授权。R1仍PARTIAL，生产与性能资格不变。

状态版本：2026-11-04，CI-OPT-01 的 W01/W02 实现与定向验证通过；W03完整CI发现一处旧测试版本衔接失败，正在最小修复和重验，整体 PARTIAL。
BIZ-PERF-03-A/R1 仍 PARTIAL；GOV-20261102-001 仍 REVIEW_PENDING。
R1 实施前基线：32cf8f438061e95b1492fd2a5db15dd05c13e28d；当轮核查时本地/远端一致。
第 2 节保留 2026-11-02 治理修改前快照，不将其当作 R1 的实时 HEAD。
核查日期使用 Asia/Shanghai；历史治理基线核查时间为 **2026-11-02 16:29 +08:00**；本轮时间见第 2 节。
R1 基线 32cf8f43 的四条工程工作流已核查终结成功，完整测试 5322 passed、覆盖率 90.00%；
修复提交 16ef3062 的最终 CI 已核验 PASS（5347 passed、816 warnings、90.02%）；详见第 5 节。第 5 节中旧取样保留其时间和 SHA，不作为实时结论。
本文件记录带时间的修改前基线，不要求填写文档自身最终提交 SHA；新会话必须重新核验 Git，
不能把该快照当实时监控，也不因后续提交而持续刷新同一轮记录。

## 1. 当前主线与下一步

- 当前唯一业务主线：股票历史数据读取 → Python 转换与计算 → 候选查询与写入 → 质量核验 → 原子发布的性能问题；尚未收口。
- 当前唯一执行任务：**CI-OPT-02失败收尾，W03 PARTIAL / B0 WITHDRAWN**，以上方当前接续指针及新任务书为准。原CI-OPT-01的负责人“开始修改”批准只属于前轮，不延伸为本轮W01–W03许可。业务主线不变，R1仍PARTIAL；GOV仍REVIEW_PENDING。
- 治理交付状态：**已交付、等待负责人最终验收（REVIEW_PENDING）**，不得自行标记为 DONE。五份治理文件已在 31bf700 首次提交推送；AGENTS 新会话强制读取规则与 PROJECT_STATUS、docs/tasks/README 的入口收口修改已在 276cc262 提交推送；后续状态文件修正已在 306971b3 提交推送。
- 当前 R1 状态：PARTIAL。生命周期/归属/FETCH 最小修复已验证；有界定位 OFF 原生崩溃、ON 成功，未形成有效对照，停止完整性能矩阵。工程 CI 已通过；下一步仅审阅 Windows OFF 原生故障只读定位与环境处置方案，恢复有效配对后再做三对开销验证，不授权执行这些后续步骤。
- **BIZ-PERF-03-A = PARTIAL**；R1 已获本次明确批准，限方案内诊断修复及隔离小型验证。原治理记录中的未授权 R1 约束为历史边界，本次授权不覆盖生产、高成本专项或业务算法改动。详见 [R1 回执](docs/acceptance/BIZ_PERF_03_A_R1_closeout.md)。
- 未获批准不得自行进入热点优化、扩大功能或重新规划另一条开发主线。

## 2. 仓库基线

### CI-OPT-01 修改前核查

2026-11-03 重新核对：本地 master、HEAD、origin/master、GitHub master 均为
**e697fc80a098726f4e73f04ac71f5eb6cfb62b03**，工作区干净。
六份 Workflow/23 个 Job 已审计；最近三次主 CI 约63–65分钟，完整 pytest 步骤约50–52分钟。
Required Checks 与 Environment 实际 reviewers 为 UNKNOWN（读取权限不足），不新增全局路径忽略。
当前候选只修改 CI、只读脚本、编排合同及必要文档，无业务代码/Schema/策略/生产配置变化。
实施与验证进度见 [CI-OPT-01](docs/tasks/CI-OPT-01.md)；不追填本文件自身提交 SHA。

### 最终 CI 证据同步修改前核查

核查时间：2026-11-03T11:17:30+08:00。本地 master、HEAD、origin/master、GitHub master
均为 **16ef3062dc538b0f4def0f30edb297a831c32510**；工作区干净，亦为本轮工程证据唯一适用 SHA。
其为最近诊断实现提交；下列 32cf8f43/e610a928 等记录保留原时间及历史角色，
不表示本次 HEAD。文档交付后不追填自身实时 SHA，下一会话重新核验。

### 2026-11-03 R1 修改前核查

本地 master、HEAD、origin/master 与 GitHub master 均为
**32cf8f438061e95b1492fd2a5db15dd05c13e28d**。该提交仅更新治理状态；
修改前最近一次业务代码变更为 e610a928。本轮改动为获批诊断修复，
不要求在本文件追记自身最终提交 SHA。

### 2026-11-02 治理轮次历史快照

| 项目 | 核查事实 | 来源 |
| --- | --- | --- |
| 本地分支 | master | git status --short --branch |
| 修改前基线：核查时 HEAD / origin/master / GitHub master | 306971b3cf7a08c50bc32e24de55a41c52258052（2026-11-02 16:29 +08:00） | git rev-parse、git ls-remote --heads origin master |
| 核查时最新治理提交 / 状态文件修正提交 | 306971b3cf7a08c50bc32e24de55a41c52258052（306971b3） | git show --stat；单文件状态修正已提交推送 |
| 上一轮治理入口收口提交 | 276cc262d4b8be2008415683c9d5af42a913fbc2（276cc262） | git show --stat；入口规则与接续状态收口已推送，不是本次核查的 HEAD |
| 治理文件首次交付 | 31bf700c77b86fcb9be59787a0bde76d6f7d85bd（31bf700） | git show --stat；仅作历史交付 SHA，不是当前 HEAD |
| 最近一次业务代码变更 | e610a92890d89f0b58f1de6335ae918da07d67d9（e610a928） | git log -1 -- backend frontend config scripts migrations |
| 修改前基线提交标题 | docs(governance): correct delivered governance and business source baselines | git show 306971b3 |
| 16:29 核查时工作区 | 干净，含未跟踪文件检查 | git status |
| 16:29 核查时远端 master | refs/heads/master 指向 306971b3；远端仅 master 的完整分支清单为此前核查事实，本次仅复核 master | git ls-remote --heads origin master |
| 历史集成 | PR #1 合并提交 3940d9b；其后 BIZ-PERF-02 候选、撤回和 R1 均在 master 历史 | git log |
| 治理文件交付 | PROJECT_CHARTER、PROJECT_ROADMAP、PROJECT_STATUS、DECISION_LOG、docs/tasks/README 五份文件已在 31bf700 提交推送，441 行新增 | git show --stat 31bf700、此前推送成功及本轮提交链核对 |
| 入口与接续收口交付 | AGENTS.md、PROJECT_STATUS.md、docs/tasks/README.md 已在 276cc262 提交推送 | git show --stat 276cc262、此前推送成功及本轮远端 master 复核 |

2026-11-02 治理轮次修改前核查的 master 基线为 **306971b3**（状态文件修正）；**276cc262** 为上一轮治理
入口收口；**31bf700** 为五份治理文件首次交付；最近一次业务代码变更仍为 **e610a928**。
三次治理提交均未改动业务代码，BIZ-PERF-03-A 仍为 PARTIAL。各 SHA 仅对应其提交角色和
核查时间，不表示本文件后续提交的实时 HEAD，不要求为文档自身最终提交 SHA 追加修订。

## 3. 实际代码能力与证据层级

以下能力来自此前静态审阅的入口和调用。R1 仅进行获批诊断修复和隔离合成测试，
不把这些验证解释为生产库数据状态或完整业务功能验收。

| 能力 | 已核查代码路径 | 本轮能确认 / 不能确认 |
| --- | --- | --- |
| 数据接入与管理 | backend/app/providers/base.py、jobs、services/quality、api/v1/system.py | 有 Provider 协议、采集/质量与管理入口；当前数据完整性 UNKNOWN |
| 因子与重算 | services/recalculation.py、factors/service.py、factors/engine.py | 有预热、月分块、因子计算与持久化；全市场运行耗时/覆盖 UNKNOWN |
| 市场、板块、趋势与股票池 | services/market、sector、theme、trend、opportunity；api/v1/router.py | 路由接入且有 Service 调用；实际最新行情/选股结果 UNKNOWN |
| 历史研究/回测/策略候选 | research/signal_eval.py、portfolio/backtest_application.py、portfolio/policy.py | 有历史评价、组合执行/会计及回测编排；策略收益/有效性 PENDING |
| 绩效/风险、实验与 OOS | performance/application.py、experiment、experiment_evaluation、walk_forward/application.py | 有独立模型/服务/路由；不因模块存在断言研究结论有效 |
| 模拟持仓 | paper/job_application.py、paper/execution.py、api/v1/paper.py | 有启用门禁、owner 与执行/会计调用；账户/持仓实况 UNKNOWN |
| 智能体 | agent/registry.py、chat、llm/factory.py、archive/contracts | 九个只读工具及可选 LLM 适配存在；是否配置/启用、外部模型连通 UNKNOWN |
| 交互与部署 | frontend/src、main.py、docker-compose.yml | Vue/FastAPI、migration/backend/worker/scheduler/frontend 服务定义存在；实际部署/运行 UNKNOWN |
| 任务与发布 | services/job_worker.py、data_publication.py、repositories/job_run.py | 有 owner/token、候选及根提交路径；当前任务队列/Worker 状态 UNKNOWN |
| 可选诊断 | performance_diagnostics.py、performance_sql_diagnostics.py、scripts/performance_diagnostics_report.py | 默认关闭的部分实现已入 e610a92；诊断验收未完成 |

## 4. 数据库与数据状态

| 项目 | 当前结论 |
| --- | --- |
| 项目数据库基线 | PostgreSQL 17，来自项目规则和代码约定，不代表实际业务服务器版本已探测 |
| 仓库迁移末端 | 文件 20261018_0058_data_publication.py 定义 revision=0058_data_publication、down_revision=0057_data_queue；本轮未运行 Alembic |
| 业务库实际 Alembic current / 版本 / 大小 / 位置 | UNKNOWN |
| Raw 覆盖区间、行数、重复/缺失、源质量 | UNKNOWN |
| Derived、候选、已发布身份与完成日期 | UNKNOWN |
| Research、回测、模拟持仓的实际数据 | UNKNOWN |
| 当前 RUNNING/卡住任务、服务、Scheduler | UNKNOWN |
| 实际 .env/开关/令牌/LLM 连通 | UNKNOWN；本轮不读取凭据或启动应用验证 |

上一轮报告记录本机隔离 PG17 测试曾运行并停止，仅为历史测试环境事实；不能据此推断
当前云端业务库状态。本轮无业务库连接、DDL/DML、迁移、清理、重算或生产部署操作。

## 5. CI 证据与历史快照（仅工程证据）

### 修复提交 16ef3062 最终工程结果

2026-11-03 独立核验：精确 SHA **16ef3062dc538b0f4def0f30edb297a831c32510**，
四条 push/attempt 1 工作流均 completed/success。主 CI 41558957304 的 test Job
125664629647，Step 23：5347 passed、816 warnings、coverage 90.02%；Step 27 Ruff 成功。
前端测试/构建、Docker 构建、PG17 隔离与迁移步骤均成功。
A4-1 41558957308 contracts 成功；A4-2 41558957295 contract-and-safety 为 342 passed；
Publication 41558957367 contracts 成功。合计 7 个 success Job、12 个 skipped。

A4-1 authorize/isolated-baseline、A4-2 authorize/laboratory/a42-acceptance-gate、
Publication authorize/candidate-performance 均 skipped，不是实验或授权通过。
主 CI authorize/capacity/publication-release-gate 等未执行阶段也不记 PASS。
完整 URL、Job/Step 与日志索引见 [R1 closeout 第 6 节](docs/acceptance/BIZ_PERF_03_A_R1_closeout.md#6-ci-执行结果与性能验收边界最终证据同步)
及 [verification.json](docs/acceptance/biz_perf_03_a_r1/verification.json)。

**工程 CI PASS + R1 PARTIAL + PERFORMANCE_OPEN** 同时成立；Windows OFF 原生异常
0xC0000005 根因 UNKNOWN、三对有效配对未完成、≤3% NOT_VERIFIED。
下文为历史取样，不能把旧 SHA 的等待状态当作 16ef3062 仍在等待。

2026-11-03 R1 执行更新：32cf8f43 的主 CI 41414072689、A4-1 41414072644、
A4-2 41414072701、Publication 41414072660 均 success；共 7 个成功 Job、12 个 skipped。
完整 pytest 5322 passed、coverage 90.00%，Ruff 通过。该证据只对应修改前基线，
不能关闭 R1 的 ≤3% 或修复后工程验收；细目见 R1_plan / R1_closeout。
以下 306971b3 及更早表格保留原治理快照语境。

修改前基线 **306971b3cf7a08c50bc32e24de55a41c52258052** 的 CI 本次未重新查询，
状态为 UNKNOWN，最终工程结论 PENDING；不得继承下列旧 SHA 的结果。

### 31bf700 历史 CI 快照（原样保留）

下列为 **2026-11-02 16:04 +08:00** 的历史取样，均为 push、attempt 1、精确 SHA
**31bf700c77b86fcb9be59787a0bde76d6f7d85bd**，不表示当前 HEAD 或实时 CI 状态：

| 工作流 | 16:04 核查状态 |
| --- | --- |
| [主 CI 41409940664](https://github.com/sssssssssh/ssh_stock/actions/runs/41409940664) | IN_PROGRESS，最终结论 PENDING |
| [A4-2 41409940696](https://github.com/sssssssssh/ssh_stock/actions/runs/41409940696) | IN_PROGRESS，最终结论 PENDING |
| [A4-1 41409940667](https://github.com/sssssssssh/ssh_stock/actions/runs/41409940667) | SUCCESS；工作流结果不等于性能实验验收 |
| [Publication V1.3 41409940658](https://github.com/sssssssssh/ssh_stock/actions/runs/41409940658) | SUCCESS；工作流结果不等于性能实验验收 |

### e610a928 历史 CI 快照（原样保留）

下列为 **2026-11-02 15:56 +08:00** 的历史取样，均为 push、attempt 1、精确 SHA
e610a92890d89f0b58f1de6335ae918da07d67d9，不能当作当前 master 的实时状态。

| 工作流 | 核查状态 | Job 级事实 |
| --- | --- | --- |
| [主 CI 41408003394](https://github.com/sssssssssh/ssh_stock/actions/runs/41408003394) | IN_PROGRESS，最终结论 PENDING | test 在运行；workflow-contracts、dependency-audit、lookup-diagnosis 成功；authorize、capacity、lookup-tail-attribution、ui-visual-acceptance skipped |
| [A4-2 41408003417](https://github.com/sssssssssh/ssh_stock/actions/runs/41408003417) | SUCCESS | contract-and-safety 成功；authorize、laboratory、a42-acceptance-gate skipped |
| [Publication V1.3 41408003398](https://github.com/sssssssssh/ssh_stock/actions/runs/41408003398) | SUCCESS | contracts 成功；authorize、candidate-performance skipped |
| [A4-1 41408003426](https://github.com/sssssssssh/ssh_stock/actions/runs/41408003426) | SUCCESS | contracts 成功；authorize、isolated-baseline skipped |

skipped 不表示性能通过；成功的合同工作流未执行其高成本实验。本轮只读取 GitHub，
不 rerun/dispatch/取消工作流。旧 8f4e607 的 5297 测试与 89.99% 覆盖率是 R1 归档的历史
工程证据，不能贴为 e610a928、31bf700、276cc262 或 306971b3 的测试数或覆盖率。修改前基线最终覆盖率 PENDING。
即使工程 CI 后续通过，也不代表 BIZ-PERF-03-A 的开销、整链性能或百万行容量验收通过。

## 6. 不得丢失的问题台账

下表 e610a92 的验收数字及 CI 表述保留原证据时间与版本；修改前基线的 CI 核查范围见第 5 节，
不以治理文档提交或工程 CI 结果关闭历史性能问题。

| 编号 | 事实与来源 | 状态 / 关闭条件 |
| --- | --- | --- |
| PERF-H01 | 20261019 记录缓冲读取 300.703 秒触发 57014；同快照服务端游标读取 1,439,327 行耗时 541.828 秒；不是当前数据量 | HISTORICAL / PERFORMANCE_OPEN；需要当前身份的读取/传输/转换证据和整链验收 |
| PERF-H02 | 候选 lookup/store、逐批核对、质量写入及约 144 万行工作负载，见 BIZ-PERF-01、Worker 与批次观测记录 | OPEN；阶段占比、来源、资源、事务与整链成本仍须可靠分解；1,443,097 行正式工作负载不等于 H01 实测行数 |
| PERF-H03 | BIZ-PERF-02 九对小样本输出相等，局部质量阶段改善约 42%–46%，但 1 月整链退化 5.34% 超过 5% 保留上限，8f4e607 撤回 | WITHDRAWN；实验撤回完成，原性能问题未解决；不得默认恢复候选 |
| PERF-H04 | BIZ-PERF-02-R1 A05/A06 的当前质量失败路径和最终逐根血缘证据不足 | PARTIAL；需另行批准的对应源码/逐根证据，不用历史候选测试填补 |
| PERF-H05 | e610a92 诊断前版 5 项 PG 测试通过，但三对成功根任务额外开销 5.6501%；离线计时器 22.532%；缓存版复测 INCOMPLETE | OPEN；3% 开销门槛尚未过，不能择优删样；当前源码有效三对、结果一致性及根身份需复核 |
| PERF-H06 | 诊断缺独立 queue/claim、纯筛选、可靠线程/网络归因；部分环境来源未知；后续停滞最后涉及因子收尾/机会计算，原因未定 | OPEN；先审代码和证据，不凭 ClientRead/心跳/部分栈归因或自动改 SQL |
| ENG-H01 | e610a92 本机针对性 28 项通过、Ruff 通过；Windows 全量 10 个 fcntl/resource 收集错误；最终 Linux CI 在运行 | PENDING；当前精确提交完整回归，不能把前版 5 项 PG 与当前单测拼为同版全绿 |
| CAP-H01 | 正式百万行、1/3/12 月、各至少三轮、整链≥30% 等对应验收未关闭，历史 RESOURCE_DEFERRED | DEFERRED / PERFORMANCE_OPEN；合格资源、代表性夹具、独立批准及原严格合同证据 |

证据：[读取超时](docs/acceptance/20261019_recalculation_read_timeout.md)、
[批次观测](docs/acceptance/20261019_calculation_batch_progress.md)、
[PERF-01](docs/acceptance/BIZ_PERF_01_closeout.md)、
[PERF-02/R1](docs/acceptance/BIZ_PERF_02_closeout.md)、
[PERF-03-A](docs/acceptance/BIZ_PERF_03_A_closeout.md)。
这些是历史记录，原主体不改写，仅向 PERF-03-A 收尾文档追加 R1 记录；其“已完成/待合并/服务运行”须结合当时 SHA 和日期解释。

## 7. 阻塞、边界与接续

1. 五份治理文件、新会话读取/接续规则及 306971b3 状态文件修正均已提交推送；GOV-20261102-001 继续 REVIEW_PENDING，等待负责人最终验收，不自行标记为 DONE。
2. 修复提交 16ef3062 的工程 CI 已核查 PASS；诊断开销、最终根任务配对和完整插桩覆盖仍未验收，不能用工程通过关闭 R1。
3. 正式规模代表性夹具、合格执行资源及授权尚未核实满足；不能临时缩规模或放宽门槛。
4. 生产状态未知，现场读取/部署/数据库操作没有本轮授权。
5. AGENTS 的强制读取规则已在 276cc262 交付；2026-11-02 治理快照仅说明当轮范围。
   2026-11-03 R1 的新增授权仅限批准方案；未修改业务算法、Schema、生产配置、CI 或旧验收事实。
6. 本次负责人已批准 R1 方案内最小诊断整改；BIZ-PERF-03-A 与 R1 仍为 PARTIAL，未授权生产、百万行实验或下一阶段。原生失败使三对性能矩阵停止。

本轮 DOC-CLOSEOUT 的交付仅同步既有工程事实；不改变业务库 UNKNOWN、GOV 的 REVIEW_PENDING
或 R1 的 PARTIAL，不授权异常定位执行、性能实验或 B 阶段。

后续更新遵守[任务规范](docs/tasks/README.md)：记录核查时间、源码 SHA、证据范围、
唯一任务与下一步；主线变更先追加[决策](DECISION_LOG.md)，不能只改本文件的状态字段。

## 8. 五份治理文件的一致性核对

已按 AGENTS 顺序读取五文件：长期目标、历史性能主线、诊断未验收、治理待负责人最终验收
及后续实施需独立批准的规则一致。PROJECT_CHARTER、PROJECT_ROADMAP、DECISION_LOG 中
的草案/待审及旧 SHA 描述保留原任务语境，不表示新的业务授权；docs/tasks/README 所记
31bf700 是首次交付，其“本轮三文档收口”是 276cc262 的历史范围，不是本次修改许可。
上述存在跨轮次措辞时效差异，本轮保留历史语境；ROADMAP 同步异常定位→有效配对→三对验证顺序，
DECISION_LOG 追加工程/性能分层判定，任务规范登记 DOC-CLOSEOUT，CHARTER 保持不变。
交付状态与唯一下一步以本文件的带时间记录及负责人最新要求为准；实时 Git 基线需由
后续会话独立核验，不把本文件中的修改前快照视为随文档提交自动更新的 SHA。

## 9. CI-OPT-01 接续（本轮最新指针）

- W00 已审阅并获准实施；W01/W02 已完成本地实现与验证。2026-11-04 接续核验最终 JUnit：218 passed、0 failure/error/skip，335.14秒；默认插件及同盘临时目录，未改旧用例的30秒限制。Ruff 与 diff 检查通过。
- 精确说明块修改可走 docs；块外文档、验收 JSON、代码、迁移、工作流及未知比较继续 full。
- 原实验授权、Environment、正式 Gate、覆盖率和完整步骤不减少；旧编排合同仅做必要版本适配。
- W03 网络接续：先前连接器、旧代理及直连失败；2026-11-04 已确认系统代理改为本机7900，Git与GitHub API均成功；首次恢复取样master为e697fc80，后续已正常提交推送。仅按命令使用代理，不改全局Git设置。
- 负责人明确回复“提交并推送 master，继续 CI 验收”。已执行普通提交及说明实测；下一项为本节末记录的精确补丁回归，不强推或覆盖其他提交。当前补丁完整 Linux/PG17 回归仍 PENDING。
- doc-only已取得下列精确版本的真实端到端证据；代表性backend、PR远端事件仍DEFERRED，不创建无意义业务改动或新分支。
- 并行化 W04 暂缓；BIZ-PERF-03-A-R1 仍 PARTIAL，不执行新的性能实验或生产操作。
- 上文第7节的 R1/DOC-CLOSEOUT 为其历史轮次边界；本轮唯一执行任务以本节及第1节为准。
- [任务回执](docs/tasks/CI-OPT-01.md)与[验证摘要](docs/acceptance/ci_opt_01/verification.json)登记范围和剩余项；本地通过不代表正式工程或性能验收完成。
- 首轮f31aeef已推送；真实README说明提交1a4bda0的四条文档工作流通过，主CI46秒，完整pytest/迁移/Docker未执行。
- 首轮Observer合同41788897841发现漏接的第四个旧冻结用例，318通过/1失败，本机已精确复现。当前补齐同一严格投影并纳入轻量回归；当前修复的本地及新SHA完整CI仍PENDING，不用旧218项或README成功冒充。
- 530b214在Linux已通过上述初段；后续A42341 AT20又暴露直接比较旧Workflow原字节的第五处边界，当前补齐并加入轻量入口，原摘要/字节断言保留。
- 同版Windows扩大验证316通过/1失败，失败为CRLF及原POSIX目录FD能力限制，未放宽；413d452说明提交主CI37秒、四条说明工作流成功。最新修复完整Linux验收仍PENDING。
- f39f4a8主CI41795028412全量5402通过/1失败、覆盖率90.02%，其余四条工作流成功；唯一失败为business测试冻结清单尚未识别AT20。
  当前仅补精确全文投影后执行原business验证器，不改其生产脚本/适配清单或负例，并把该文件加入轻量入口。
- ab9be0f README说明实测四条通过，主CI41795754600为51秒，完整pytest/迁移/构建均NOT_RUN；这不是新补丁的完整回归证明。
- 2026-11-04本补丁修改前master已核实为ab9be0f8620d8fc50f56498ca057d90047cf5c1f，早前e697fc80等均为对应取样快照。
  最新只读API确认master无强制Required Checks；审批环境已有1名审批人/正确ACK/禁止管理员绕过，仍需管理员开启Prevent self-review。

<!-- ci-opt-01:noncontract-prose:start -->
此处可补充阅读提示，具体状态请查看各节记录。
<!-- ci-opt-01:noncontract-prose:end -->


## 2026-11-17 R5-R1 independent result / R6 design pointer
- R5-R1 PASS_WITH_SCOPE_LIMITATIONS: 34/34, zero failures/errors/skips; archived review and JUnit in docs\acceptance\FACTOR_RECOVERY_05_R1_COMBINED_PG17. HEAD 45ff428d plus uncommitted R4.
- Current task: docs\tasks\FACTOR-RECOVERY-R6-STAGED-SCALE-PLAN.md (offline design only); new scale execution and formal production gates remain NOT_AUTHORIZED / OPEN. No change to historical decisions or acceptance.

## 2026-11-19 — R6 S2 lookup root cause / R5 fix in progress

- R6-R1 independent review PASS; 197 focused tests passed on host and isolated Docker PG17.
- S2 baseline/publish timed out at the fixed 1,800-second cap. The second synthetic worker remained RUNNING / publication PREPARING; database retained, no cleanup or reconciliation.
- Read-only PG17 audit pinpointed stock_state_daily candidate lookup. Old range lookup: 3.9–5.4 s per 500 keys and 297k–421k shared buffer hits. Direct equality on the unique candidate PK: 3.8–5.8 ms and 2.5k–3k hits. 500-row result equivalence checked for new, existing and candidate-present keys.
- R5 task created: docs/tasks/FACTOR-RECOVERY-R6-01-R6-R2-PUBLICATION-LOOKUP-EQUALITY.md. No S2 retry until implementation and independent review. Next post-review gate: one unique R5 S2 publish diagnostic with the original 2 CPU / 3 GiB / 1,800-second limits. S3 blocked; formal >=30% end-to-end gate OPEN.
## 2026-11-19 — R6-R2 independent review / R2-R1 follow-up

- GPT-6.1-sol Codex completed the R6-R2 follow-up. R5 equality source/AST guard/r5 labels were pre-existing and unchanged; added 500-key five-state PG17 integration test plus negative AST-guard cases. Host focused offline: 203 passed.
- Independent app-container run (read-only workspace, process-local Git safe.directory only) of R6 offline + candidate-write tests: 241 passed in 10.28s.
- Ruff review found F811 in the new integration fixture import and E501 in the existing runner docstring. The integration test covers DATE/UUID and Float conversion but not a native JSONB model column. Publication registry has JSONB fields and no native Numeric column.
- Current task: docs/tasks/FACTOR-RECOVERY-R6-01-R6-R2-R1-LINT-JSONB-COVERAGE.md. PG17 execution remains NOT_RUN; no new database or S2/S3/S4 workload. R6-R2 remains PARTIAL / independent review pending.
## 2026-11-19 — R6-R2-R1 independent container review

- R6 offline + candidate-write tests: 241 passed in the isolated App container. PG17 integration test collection: 2 tests collected, no DB execution.
- Ruff identified one remaining I001 import-order issue in the new integration test; F811 and runner E501 are fixed.
- Current narrow follow-up: docs/tasks/FACTOR-RECOVERY-R6-01-R6-R2-R1A-RUFF-IMPORT-ORDER.md. R6-R2 remains PARTIAL / INDEPENDENT_REVIEW_PENDING until Ruff and PG17 integration are independently handled.
## 2026-11-19 — R6-R2-R1A verification update

- GPT-6.1-sol R1A import-order fix complete. Independent App-container scoped Ruff: PASS; real pytest integration collection: 2 collected; R6 offline + candidate-write: 241 passed in 10.15s. Host R6 offline: 203 passed in 54.88s. git diff --check and AST pass.
- New PG17 test cases cover 500 mixed keys and StockStateDaily JSONB/DATE/UUID candidate/public-preimage equivalence. Actual PG17 test execution remains NOT_RUN; collection is not integration PASS.
- R6-R2 remains PARTIAL / INDEPENDENT_REVIEW_PENDING. No database connection, secret access, S2/S3/S4, commit, push or CI. S2 blocked pending a safe isolated PG17 test connection and independent review. Formal >=30% gate OPEN.
## 2026-11-19 — R6-R2 PG17 integration result / plan assertion correction

- Authorized isolated PG17.12 test run executed both tests in unique m166_test_<uuid> databases. Fixture cleanup removed only those two exact temporary databases; database inventory before/after identical.
- JSONB/DATE/UUID/public-preimage test PASS. Mixed 500-key test passed all old/new semantic comparisons and five state cases, then failed only because its plan assertion required pk_data_publication_row.
- Actual planner chose Hash Join on row_key plus one idx_publication_row_date index scan constrained by publication_id/table_name (300 rows, loops=1). This is a valid set-based candidate-subset scan; no PK point-index selection is claimed.
- R6-R2-R2 task created for a narrow test-only correction. No production SQL changes and no S2/S3/S4 workload. S2 remains blocked pending final PG17 pass and independent review.
## 2026-11-19 — R5 S2 publish diagnostic PASS; S2 matrix remains open

- R5 focused tests: PG17 2/2, offline 203/203, candidate-write 38/38, Ruff PASS; baseline AST guard and source manifest PASS.
- Optimized-only S2 publish diagnostic: 3/3 worker jobs SUCCESS, 3/3 publications PUBLISHED, phase chain COMPLETE, 621.374s total, 1.806GB peak RSS, within 1,800s / 3GiB.
- Unique R5 DB DROPPED_VERIFIED. Database inventory/counts restored exactly; no active sessions; historical R6 timeout DBs preserved.
- Not a paired baseline comparison. Formal >=30% performance gate OPEN. S2 tier-wide matrix incomplete; cancel/failure/gap/interrupt remain. S3 blocked.
- Independent review: docs/acceptance/FACTOR_RECOVERY_R6_S2_R5_OPTIMIZED_ONLY_REVIEW_20261119.md.
- Next: fresh admission and R5-only S2 run for remaining four scenarios; keep baseline un-repeated.
## 2026-11-19 — R5 S2 remaining scenarios queued

- R5 publish-only S2 diagnostic independently PASS, not paired.
- Remaining S2 R5 scenarios: cancel, failure, gap, interrupt/recovery. Fresh admission/preflight and normal parent runner; 2 CPU / 3 GiB, 1,800s per scenario. No baseline/publish rerun.
- S3 remains blocked until all four scenarios and group cleanup are independently reviewed.

## 2026-11-19 — R6 S2 R5 full scenario matrix independently reviewed

- S2 R5 publish-only diagnostic: PASS_REVIEWED_DIAGNOSTIC_ONLY; 3/3 Worker jobs SUCCESS, 3/3 publications PUBLISHED, 621.374 s parent wall, 1.806 GB peak RSS, cleanup verified. Prior independent review records PG17 integration 2/2, offline 203/203, candidate-write 38/38 and Ruff PASS.
- Remaining R5 S2 scenarios cancel/failure/gap/interrupt-recovery: all four completed under the normal parent runner and independently reviewed. Wall times: 609.76 / 608.02 / 24.13 / 622.32 s including recovery; max peak RSS 1.877 GB. All stayed within 1,800 s and 3 GiB.
- Independent evidence audit: 28/28 checks PASS. Four exact scenario DBs plus the publish DB were DROPPED_VERIFIED; final live PG17.12 inventory equals initial inventory, 13 databases, zero active sessions, zero prepared transactions. Historical R6 timeout/profile DBs preserved.
- S2 R5 status: PASS_REVIEWED_DIAGNOSTIC_ONLY. It is optimized-only, NOT_PAIRED; formal >=30% end-to-end performance/capacity gate remains OPEN. This does not certify production or full-market capacity.
- Review: docs/acceptance/FACTOR_RECOVERY_R6_S2_R5_REMAINING_SCENARIOS_REVIEW_20261119.md; machine evidence /evidence/r6-s2-r5-remaining-independent-review-20261119-01.json (SHA-256 09cce26039b4ce44077c7552cf07392e3e92ee5832275f881db085f57cffda28).
- Next: S3 fresh admission and read-only preflight, then one R5-only S3 publish diagnostic through the normal parent runner. S3 contract: 752 stocks, 250 warmup + 120 target sessions, 307 support sessions, 509,104 loaded symbol-days, 430-day lookback, 3,600 s cap, 2 CPU / 3 GiB. Review publish before remaining S3 scenarios. S4 stays blocked until the full S3 matrix is independently reviewed.
## 2026-11-19 — S3 admission and read-only preflight independently reviewed

- S2 R5 five-scenario matrix: PASS_REVIEWED_DIAGNOSTIC_ONLY.
- S3 fresh admission and runner preflight: PASS_REVIEWED_PREFLIGHT_ONLY, 18/18 checks. HEAD/origin 45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908; 444 source files; fixture 83b016efb113ca30d240f44c3f0d3a16469b096bc414401815c6a523de8a9252.
- S3 contract: 752 synthetic stocks; 250 warmup + 120 target sessions; 307 support sessions; 430-day lookback; 509,104 loaded symbol-days; 3,600 s cap; 2 CPU / 3 GiB.
- Live PG17.12 inventory unchanged at 13 DBs, zero active sessions and prepared transactions; system identifier 7708940558694703150; evidence free space >1 TB. No S3 Worker/database/migration/calculation started during preflight.
- Review doc: docs/acceptance/FACTOR_RECOVERY_R6_S3_PREFLIGHT_REVIEW_20261119.md; machine review /evidence/r6-s3-preflight-independent-review-20261119-01.json, SHA-256 d2f58bfb2b169ac0adf14f95736d2e6ef11eaf67a000a4989792ee79bbb48d78.
- Next task: docs/tasks/FACTOR-RECOVERY-R6-S3-R5-PUBLISH-01.md — one R5 publish diagnostic via normal parent runner, then stop for independent review. S3 remaining scenarios and S4 remain blocked.
- Performance comparison is NOT_PAIRED; formal >=30% gate OPEN.

## 2026-11-24 — NEXT-21 C2 native implementation (partial; offline only)

- Owner approved NEXT-21 against the reviewed NEXT-20 design. Implementation used only the exact six native source/test paths plus .github/workflows/r6-c2-native.yml; no physical-host compiler/toolchain installation.
- Added portable C2 protocol validation: canonical JSON, exact per-message payload schemas, strict envelope/frame validation, low-S P-256 signature encoding, domain-separated transcript, approval binding, fail-closed state machine, dual-journal callback contract and one-shot lease.
- Added injected child launch/reap gate with one-use execution allowance, closed-gate/release-recheck/dual-journal/no-unexpected-child checks, exact PID+birth binding and fail-closed revoke/STOP_UNKNOWN behavior. The process callbacks remain injected; no native child was spawned.
- Linux source now contains OpenSSL 3 EVP P-256 known-answer/sign/verify/negative tests, fixed /proc/cgroup readers, separate local /run/r6-gate mount validation, O_EXCL|O_NOFOLLOW spent-receipt creation, file+directory fsync/readback and identity rechecks. These native filesystem functions were not called.
- Windows source now contains CNG P-256 known-answer/sign/verify/negative tests, retained controller pipe/process/SID session binding, finite overlapped pipe I/O with cancellation state retained in the session object, no-reparse CREATE_NEW journal creation, service-only ACL checks, volume-GUID separation and dual-journal flush/readback. These Windows APIs were not called; no service or pipe was created.
- Dedicated .github/workflows/r6-c2-native.yml added for isolated ubuntu-24.04 and windows-2022 jobs, exact SHA binding, read-only permissions, full-SHA action pins, fail-closed toolchain preflight and bounded sanitized evidence. Workflow YAML parsed locally; it has NOT been dispatched.
- Validation: 7 Python contract tests PASS; YAML/job/runner/permission/action-pin checks PASS; HELLO payload fixture and low-S signature vector checks PASS; git diff --check PASS. No local C compiler was installed or run. C compilation/linking, real EVP/CNG runtime tests, hosted runner toolchain preflight and GitHub CI remain NOT_RUN.
- Remaining implementation/review gaps: native PID1 orchestration and concrete cgroup/mount measurement callback are not wired; child process operations are injected only; approval-signature verification is not yet wired end-to-end to the platform crypto adapters; Windows service lifecycle is intentionally not started; Windows directory-entry/power-loss durability is not proven. Do not call C2 complete.
- Git baseline remains HEAD/origin/master 45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908; branch master. Five pre-existing tracked modified files were preserved; the three governance files were appended within the approved scope. Seven NEXT-21 source/test/workflow files are new and uncommitted. No commit, push or CI dispatch.
- No Docker, PostgreSQL, Worker, Runner, S3 or S4 operation. R6_HOST_DISK_GUARD_UNAVAILABLE remains unchanged. C2 = PARTIAL / INDEPENDENT_REVIEW_PENDING / NOT_ADMITTED; S3/S4 remain BLOCKED.
- Next: independently review exact diffs and the remaining gaps; then continue the offline C2 implementation or split any expanded scope into a separately reviewed task. Hosted CI requires separate explicit authorization after source review.
