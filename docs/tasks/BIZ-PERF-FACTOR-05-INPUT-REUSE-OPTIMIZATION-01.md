# BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01：因子输入数据复用单变量验证与数据库性能专项观察

承接 FACTOR-04 因子引擎 CPU 优化（Wave `099b90ad-d09f-444b-87d9-4728cea79f41`，代码 SHA `23dcf985`，文档 SHA `158040d0`）。负责人下达本任务即执行意图（`OWNER_COMMAND = EXECUTION_INTENT`），严格以单变量 OFF/ON 配对实验验证仓库既有开关 `factor_input_reuse_enabled` 的实际收益，并继续观察 FACTOR-04 暴露的 `candidate.lookup` 与 PG17 查询争用问题。

本轮严格遵守修改边界：`backend/`、`config/`、`migrations/` 较 FACTOR-04 零改动，不修改因子金融公式、选股条件、趋势或候选发布规则；不开启其他未测开关；生产默认开关全部保持 `False` 未改。

## 1. 源码审计结论（`IMPLEMENTATION_COMPLETE_AND_SOUND`）

实验前完成 `factor_input_reuse_enabled` 全链路 7 项源码检查：
1. **配置与策略冻结**：`backend/app/core/config.py:44` 默认 `False`；`calculation_policy.py:23` 纳入 `FLAGS` 冻结并持久化于 `job_metadata["calculation_execution"]["flags"]`，支持重启核验。
2. **Worker 装配与根任务隔离**：`backend/app/services/recalculation.py:121-130` 仅在根任务内创建一个 `FactorInputWindow(db, job.id, settings)`，绑定 `(job_id, root.job_id, root.token, versions, strategy_hash)` 及数据库连接，因子循环结束、`finally` 及 `PublicationWorkspace` 销毁时均立即关闭，**零跨任务缓存**。
3. **块间复用与零污染**：`backend/app/services/factors/input_window.py` 与 `input_records.py` 将输入存为不可变 `InputBlock`（保留 `NULL` 掩码及 `pd.NA`/`pd.NaT`/`Decimal` 精确标量）；第 2–15 块中 `stock_basic` 100% 命中零 SQL，4 张按日期表裁剪过期行后仅增量拉取 `WHERE trade_date > hi` 尾部，再经 `blocks_to_frame()` 重建全新 `pd.DataFrame` 返回给 `engine.py`，杜绝原地修改污染。
4. **安全校验代价预判**：每次 `prepare()`（13/15 块）及发布前（`data_publication.py:820`）均执行 `LOCK TABLE ... IN SHARE MODE` + 6 条全历史扩张窗口 `[self.start, self.end]` 的 `to_jsonb(a)::text` SHA256 聚合校验，须在实测中独立计时归因。

## 2. 最小 Harness 适配、合同接续与 4/4 CI

- **最小适配**：在既有统一执行链路新增 `factor05-compare` 模式（固定 `source_verify_optimization_enabled=true`、`factor_cpu_optimization_enabled=true`，仅切换 `factor_input_reuse_enabled` `false` vs `true`，其余 4 项开关固定 `false`；交替顺序与 FACTOR-04 完全一致），并在 `business_recalc_measure.py` 与 `factor02_measurement.py` 新增零侵入、零路径改变的被动分块复用观测、`validate.factors.input_verify` 计时与终态 `pg_stat_database` 只读快照。
- **合同接续**：[v22 来源合同](../acceptance/factor02_measurement_sources_v22.json)、[AST v12 合同](../acceptance/factor02_safety_ast_contract_v12.json)（9 模块 209 函数，0 删除，仅新增 `main.observed_read_input`），[R1 业务来源 v6](../acceptance/r1_current_business_sources_v6.json) 保持不变；全部历史合同（`v1`–`v21`、`AST v1`–`v11`、`r1 v2`–`v6`）原字节不变。
- **候选代码 SHA**：**`4fe2731a4be67ab80a9747faa31a9777c904f398`**（本地定向 646 passed，0 failed）。
- **四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`**：
  - Main CI：[48497405424](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405424)（直接核验 **`9222 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**，Ruff 通过）。
  - A4-1：[48497405606](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405606)。
  - A4-2：[48497405617](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405617)。
  - Publication V1.3：[48497405465](https://github.com/sssssssssh/ssh_stock/actions/runs/48497405465)。

## 3. 12 轮正式单变量实验与三层标准验收结论

在洁净候选 SHA `4fe2731a` 上单次运行 `factor02_runner factor05-compare`，分配唯一正式 Wave **`1afa2889-7c15-475c-9334-6121df5268e1`**（总耗时 `1786.734s / 28800s`，VHDX `+0.469 GiB / 8 GiB`，证据 `7.16 MiB / 256 MiB`，宿主机可用内存 `11.74–12.90 GiB`），**一次达成 12/12 `COMPLETE`**：

| 验收层 / 指标（3 轮中位数） | 冻结目标 | Small (OFF → ON) | Medium (OFF → ON) | 判定 |
|---|---|---|---|---|
| **第一层：因子输入读取 `read.factors.*`** | ≥ -20% 且 ≥2/3 配对改善 | **`4.033s → 0.901s` (-77.67%, 3/3)** | **`14.218s → 2.384s` (-83.23%, 3/3)** | **PASS** |
| ↳ 因子块 SQL 读取行数 / 复用行数 | — | `531,698 → 73,440` (**-86.19%**) / 复用 `458,258` | `1,859,919 → 235,413` (**-87.34%**) / 复用 `1,624,506` | **PASS** |
| **关键抵消项：`validate.factors.input_verify`** | — | `0s → 3.319s`（14 次，抵消 106%） | `0s → 11.854s`（16 次，抵消 100.2%） | **根因确认** |
| **第二层：端到端耗时 `wall_seconds`** | ≥ -5%，无 >+3% 回退 | **`32.592s → 33.405s` (+2.49%)** | **`109.513s → 108.491s` (-0.93%)** | **未达 -5% 目标** |
| ↳ App 缓存峰值 / RSS 峰值 | 无明显内存异常增长 | `1.49 MiB` / `+0.09 MiB (+0.04%)` | `4.52 MiB` / `+9.38 MiB (+2.30%)` | **PASS（开销极小）** |
| **第三层：数据库负载与候选查询** | 独立评估 | SQL 耗时 `+82.86%`、PG CPU `+31.40%`、`lookup` `-0.87%` | SQL 耗时 `+45.81%`、PG CPU `+26.04%`、`lookup` `+1.10%` (`16.86s→17.05s`) | **PG 负载显著加重** |
| **金融输出等价性与退出安全** | 100% 一致 / 12/12 确认 | 6/6 与 F04/F03/F02 字节一致，全安全退出 | 6/6 与 F04/F03/F02 字节一致，全安全退出 | **PASS** |

- **官方分级结论**：**`LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`（局部优化成功、整体收益未达目标）**。
- **核心发现**：
  1. `factor_input_reuse_enabled` 成功将因子块 SQL 读取量降低 **86.2%–87.3%**、`read.factors.*` 降低 **77.7%–83.2%**、App 进程 CPU 降低 **10.7%–14.0%**，但 `FactorInputWindow._verify()` 每块及发布前重复执行全历史 `to_jsonb` SHA256 哈希校验（Small `3.319s` / Medium `11.854s`），100% 抵消读取收益并推高 PG CPU 26%–31%。**当前实现不建议在生产开启**。
  2. 通过终态 `pg_stat_database` 快照首次证实：全部 12 轮 `deadlocks = 0`、`conflicts = 0`、共享缓存命中率 `>99.998%`，但 Medium 单轮在 `work_mem=4MB` 下产生 **`1,849` 个临时文件 / `6.30 GiB` 临时磁盘溢写**（ON 组 `1,867` 个 / `6.80 GiB`），且与 `candidate.lookup` 耗时（`16.86s` / `696` 次）呈现严格 1:1 相关性。
- **下一步与边界**：本轮停止等待独立审阅，不自动启动 FACTOR-06，不修改生产默认开关；强烈建议 **FACTOR-06** 优先开展数据库临时溢写与 `candidate.lookup` 只读执行计划剖析优化。长期百万行目标保持 `PERFORMANCE_OPEN`；`FACTOR-06=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false` 保持。详见 [FACTOR-05 验收记录](../acceptance/BIZ_PERF_FACTOR_05_INPUT_REUSE.md#factor05-input-reuse-01-result) 与仓库同级外置证据目录 `BIZ_PERF_FACTOR_05_INPUT_REUSE_OPTIMIZATION_01/`。
