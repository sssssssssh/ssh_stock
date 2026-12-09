# BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01：Lease 身份保护与建库竞态修复及正式基线恢复（6/9）

承接上一轮 `BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01`（代码 SHA `71d71d25d44d1d852645d98bbf2f35f6aa61bb0d`、文档 SHA `7ff0f58f94c39bac711b594140b4059a5d7b7f17`，完整 pytest 9055 passed / 0 failed / 1 skipped、覆盖率 90.04%、各 4/4 CI SUCCESS）。负责人下达本任务即执行意图（`OWNER_COMMAND = EXECUTION_INTENT`），继续沿用统一 `factor02_runner baseline` 入口，无 Owner Approval/APPROVE 凭证，冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/`）、CI 工作流、依赖及历史合同（`v1`–`v16`、`AST v1`–`v6`）零改动。

## 1. 两项工程缺陷修复与合同/CI 验收（全部 PASS）

1. **Lease 跨 `run_id` 与完整身份保护修复**（`scripts/factor02_supervisor.py`）：
   - 离线 RED 复现确认旧 `_check_existing_lease()` 对 `REVOKED` 提前返回，允许 `run-B` 覆盖 `run-A` 的 `ADMITTED`/`REVOKED` Lease 以及覆写未知 Lease 文件。
   - 最小修复：新增不可变身份字段集 `LEASE_IDENTITY_FIELDS`，无论 `ADMITTED` 还是 `REVOKED` 均强制校验 `value` 与既有文件的 `state`、`run_id` 及所有绑定身份字段；禁止跨 `run_id` 撤销/覆盖（`F02_EXECUTION_IDENTITY_CHANGED`）、禁止 `REVOKED → ADMITTED` 复活（`F02_LEASE_REVOKED`）、保留同 `run_id` 幂等撤销与未知文件原样保留；`renew_lease()` 在写 `.pending` 前及每次 `os.replace` 前（含 `attempt == 0`）均复核既有 Lease，同时完整保留上一轮己方 `.pending` 清理与 Windows 瞬态共享冲突有界重试。
2. **数据库 75ms 创建窗口竞态修复**（`scripts/factor02_supervisor.py`、`scripts/factor02_measurement.py`）：
   - 离线 RED 复现确认旧 `LiveObservation._collect()` 在 `db-intent.json` 已落盘而 `db-created.json` 尚在正常 75ms `CREATE DATABASE` 窗口内直接抛 `F02_DATABASE_CREATION_UNCONFIRMED`，且未拒绝无 `db-intent.json` 的孤立 `db-created.json`。
   - 最小修复：新增 `_validate_db_record()` 与 `_observe_database()` 实现 6 状态机（`NO_INTENT` / `CREATION_PENDING` / `CREATION_CONFIRMED` / `CREATION_FAILED` / `CREATION_TIMEOUT` / `CREATION_IDENTITY_INVALID`）；`CREATION_PENDING` 持续执行全量容器/宿主资源采样，强制将 `db_bytes` 记为 `NOT_YET_AVAILABLE`（严禁记 0），使用不可重置的 `DB_CREATION_MAX_SECONDS = 30`（且受 `arm_deadline - 330` 硬约束，超期抛 `F02_DATABASE_CREATION_TIMEOUT`），App 异常退出/存在 `.failure.json`/用户取消立即失败；`CREATION_CONFIRMED` 强制双文件同时存在、身份/库名/OID/owner 匹配并立即通过 PG17 实时查询核验。`ResourceGuard.check()` 仅在非 preflight 且 `CREATION_PENDING` 时接受 `NOT_YET_AVAILABLE` 并拒绝数值 0；`check_terminal()`、`cleanup()` 与 `cleanup_permitted()` 保持原字节零放宽。
3. **测试、源码合同与执行 SHA CI（4/4 `attempt 1 SUCCESS`）**：
   - 新增 `tests/unit/test_factor02_supervisor_db_creation.py`（9 项确定性时钟测试覆盖全部 15 项场景）并扩展 `tests/unit/test_factor02_lease_lifecycle.py`（新增 6 项跨 `run_id`/并发竞争测试覆盖全部 11 项场景）；全部 9 个 FACTOR-02 测试文件 **524 passed / 0 failed**（+15），治理/历史/R6 **383 passed / 0 failed**。
   - 接续 [v17 来源合同](../acceptance/factor02_measurement_sources_v17.json) 与 [AST v7 合同](../acceptance/factor02_safety_ast_contract_v7.json)（9 模块 206 函数，0 函数删除，历史 `v1`–`v16`/`AST v1`–`v6` 原字节不变）。
   - 执行 SHA **`b3894a1dee585e5d4f60493aca8aa345b1b9afca`** 四条 GitHub Actions 全部 `attempt 1 SUCCESS`：Main [48209287719](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287719)（`test` 63/63、`dependency-audit` 10/10、`workflow-contracts` 10/10、`lookup-diagnosis` 18/18、`ci-opt-01-ci` 5/5）、A4-1 [48209287754](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287754)、A4-2 [48209287870](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287870)、Publication [48209287765](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287765)。

## 2. 唯一正式 Baseline Wave `1d040694` 实际结果（6/9）

在洁净执行 SHA `b3894a1dee585e5d4f60493aca8aa345b1b9afca` 上仅调用一次统一 `factor02_runner baseline`，分配 Wave **`1d040694-bce5-44f2-af27-74454bea8f66`**（注：仓库实际策略 SHA 为 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`，保持原值未改）：

| 规模 | 有效样本 | 根任务 wall（秒） | 中位数（秒） | 跨 Wave 输出等价（对比 `03879378`） |
|---|---:|---|---:|---|
| Smoke（10股/23日/6650行/13块） | **3/3** | 83.982 / 84.437 / 85.009 | **84.437** | **PASS（6 项摘要字节一致）** |
| Small（50股/23日/33250行/13块） | **3/3** | 113.827 / 111.521 / 112.517 | **112.517** | **PASS（6 项摘要字节一致）** |
| Medium（150股/64日/105900行/15块） | **0/3** | Arm 7 业务 `238.078`（清理 `UNCONFIRMED`，非正式样本）；Arm 8–9 `NOT_STARTED` | `NOT_AVAILABLE` | Arm 7 业务输出字节一致（不计正式样本） |

- **两项修复真实运行验证 PASS**：全程 7 个 Arm 合计 **252 次**连续 Lease 续租与撤销，**0 `.pending` 残留**、**7/7 `lease_revocation = CONFIRMED`**、**0 `F02_DATABASE_CREATION_UNCONFIRMED`**，且未引入可观测性能开销（Smoke/Small 略快于历史 87.792s / 119.479s，属主机即时负载波动）。
- **Arm 7 清理失败精确根因**：`arm-7.exit-proof.json` 显示业务已全部成功（`job_status = SUCCESS`、`publication = PUBLISHED`、`commit = CONFIRMED`、`exit_code = 0`、`prepared_transactions = 0`、`db_bytes = 313,636,531`），唯一不满足 `cleanup_permitted()` 的字段为 `database.sessions = 1`（`scripts/factor02_supervisor.py` 退出查询 `pg_stat_activity` 未区分 PG17 `autovacuum worker` 且仅采样一次无有限等待，触发 `F02_DATABASE_FACTS` → `UNCONFIRMED / RETAINED`）。Wave 在 `1337.813s` 安全封闭，`exit = CONFIRMED`、`wave_closure = CONFIRMED`、运行锁释放；新增 1 PG + 7 App + 1 卷均 `ExitCode=0`、`OOMKilled=false` 停止保留（VHDX +768 MiB，证据 3.13 MiB），历史 40 容器 / 20 卷及所有历史 Wave 证据完好未改。

## 3. 瓶颈确认、最终分级与下一步

- **TOP5 实测热点（详见[基线验收记录](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-lease-identity-db-create-race-fix-01-result)）**：（1）因子首次读取前区间（Small `63.014s / 56.00%`，13/13/15 块均摊 ~4.85–4.98s/块，区间 `CONFIRMED`，`runtime_source()` 专属耗时 `SUSPECTED / NOT_MEASURED`）；（2）因子引擎（Small `20.431s / 18.16%`，Arm 7 观察 `73.898s / 31.04%`，`CONFIRMED`）；（3）Publication（`5.311s`）；（4）趋势阶段（`5.225s`→`21.790s`）；（5）因子输入读取（`4.139s`→`15.133s`），并列高增长观察项 `candidate.lookup/store`。
- **最终分级**：**`FACTOR02_FIX_PASS_PARTIAL_BASELINE`**（两项代码修复及 CI 全部 PASS；本轮有效样本 6/9，与历史 Wave `03879378` 7/9 分开保存不混算）。
- **下一步**：交 ChatGPT 独立审阅后，另立最小工程任务修复 `LiveObservation.cleanup()` 退出时 PG17 `autovacuum worker` 导致 `sessions = 1` 的瞬态竞争（区分 `client backend` 与后台会话并在退出预算内短时有界等待 `sessions == 0`，同时通过 `safe_failure()` 持久化 `cleanup_failure` 安全码），升至 `v18`/`AST v8` + 4/4 CI 后完成完整 9/9 正式 Baseline，随后立即进入 `FACTOR-03`（方向 A 重复源码校验归因与分场景优化 → 方向 B `factor_cpu_optimization_enabled` 与引擎 → 方向 C `factor_input_reuse_enabled`、趋势与候选读写）。`PERFORMANCE_OPEN`、`FACTOR-03 = NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。完整外置汇报与原始证据已归档于仓库同级外置证据目录 `BIZ_PERF_FACTOR_02_LEASE_IDENTITY_DB_CREATE_RACE_FIX_01/FINAL_RECEIPT.md`。
