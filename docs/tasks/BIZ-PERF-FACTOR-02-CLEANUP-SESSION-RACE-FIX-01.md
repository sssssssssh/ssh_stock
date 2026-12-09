# BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01：退出会话排空修复与 9/9 正式基线验收通过

承接上一轮 `BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01`（代码 SHA `b3894a1d`、文档 SHA `282ccba1`，Wave `1d040694` 6/9 有效样本）。负责人下达本任务即执行意图（`OWNER_COMMAND = EXECUTION_INTENT`），继续沿用统一 `factor02_runner baseline` 入口与固定策略 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`，冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/`）、数据库结构、CI 工作流、依赖及历史合同（`v1`–`v17`、`AST v1`–`v7`）零改动。

## 1. P0 / P1 工程整改与验证（全部 PASS）

1. **P0 — 数据库退出有界会话排空（`scripts/factor02_supervisor.py`）**：
   - 新增 `DB_SESSION_DRAIN_MAX_SECONDS = 10`、`DB_SESSION_DRAIN_POLL_SECONDS = 0.25`、`DB_SESSION_DRAIN_ZERO_CONFIRMATIONS = 2`、`KNOWN_OTHER_BACKEND_TYPES` 及安全码 `F02_DATABASE_SESSION_DRAIN_TIMEOUT` / `F02_DATABASE_SESSION_OBSERVATION_FAILED` / `F02_DATABASE_SESSION_TYPE_UNKNOWN`。
   - 新增 `LiveObservation._drain_database_sessions()`，在 `LiveObservation.cleanup()` 确认 App 两次退出（`ExitCode=0`）后、最终 `facts` 查询前，按 `backend_type` 聚合 `pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid()`（不采集 SQL 文本/凭据），**绝不忽略 `autovacuum worker` 或任何后台会话**，空/未知 `backend_type` 立即 fail-closed，须连续 2 次确认 `total_sessions == 0` 才放行 `cleanup_permitted()`；超期保留库与证据且绝不 `DROP`；`DROP DATABASE` 保持无 `FORCE`、不重试、删后核验不存在；独立 `session_drain` 写入 `arm-X.exit-proof.json`（不混入 `database` 事实字典），`monitor_arm()` 清理失败路径持久化 `cleanup_failure` 与 `session_drain`。
   - 历史 Wave `1d040694` Arm 7 未采集 `backend_type`，历史触发类型严格保持 `UNCONFIRMED`，不事后断言为 `autovacuum worker`。
2. **P1-a — 数据库 30 秒创建截止时间边界（`scripts/factor02_supervisor.py`）**：
   - `LiveObservation._observe_database()` 在首次观测 `CREATION_PENDING` 后，即便 `db-created.json` 迟到出现，仍严格校验 `min(first_seen + 30s, arm_deadline - 330s)`，超期抛 `F02_DATABASE_CREATION_TIMEOUT`；首次同时发现 `intent` 与 `created` 正常确认不误判超时。
3. **P1-b — Lease 撤销对称身份校验（`scripts/factor02_supervisor.py`、`scripts/factor02_wave_launcher.py`）**：
   - `_check_existing_lease()` 对 `ADMITTED` 与 `REVOKED` 统一执行对称 `LEASE_IDENTITY_FIELDS` 校验（任一方存在字段另一方必须存在且相等，双方均缺可选字段兼容）；`monitor_arm()` 与 `Launcher._run()` 异常撤销优先传递完整封印身份。
4. **RED/GREEN、PG17 集成、合同升级与代码 CI（4/4 `attempt 1 SUCCESS`）**：
   - 先写失败测试（新建 `tests/unit/test_factor02_cleanup_session_drain.py`、扩展 `test_factor02_supervisor_db_creation.py` 与 `test_factor02_lease_lifecycle.py`），修复前 RED **15 failed / 32 passed**，修复后聚焦 GREEN **47 passed / 0 failed**；全部 10 个 FACTOR-02 测试文件 **540 passed / 0 failed**（+16），治理/历史/R6 **383 passed / 0 failed**，`FROZEN_DIFF_COUNT = 0`。
   - 真实隔离 Docker PG17.12 集成验证 **4/4 PASS**（短暂 `client backend` 1.781s 检出并排空、持续连接 10.125s 超时并保留库、`prepared_transactions = 1` 被 `cleanup_permitted()` 拒绝、真实无 `FORCE` 删库与不存在确认）。
   - 合同接续 [v18 来源合同](../acceptance/factor02_measurement_sources_v18.json) 与 [AST v8 合同](../acceptance/factor02_safety_ast_contract_v8.json)（9 模块 208 受保护函数，0 函数删除，历史 `v1`–`v17`/`AST v1`–`v7` 原字节不变）。
   - 代码执行 SHA **`a77541eab728914a676ea55a1d364d9d328258c3`** 四条 GitHub Actions 全部 `attempt 1 SUCCESS`：Main [48242458534](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458534)（`test` 63/63、`dependency-audit` 10/10、`workflow-contracts` 10/10、`lookup-diagnosis` 18/18、`ci-opt-01-ci` 5/5）、A4-1 [48242458475](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458475)、A4-2 [48242458524](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458524)、Publication [48242458457](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458457)。

## 2. 完整 9/9 正式性能基线验收结果（`FACTOR02_BASELINE_PASS_9_OF_9`）

在洁净代码 SHA `a77541eab728914a676ea55a1d364d9d328258c3` 上仅调用一次统一 `factor02_runner baseline`，分配 Wave **`181fb70d-be64-48e5-9a25-e10b91305125`**，耗时 `1968.250s / 28800s`（32.8 分钟），**9/9 全部 COMPLETE**：

| 规模 | 有效样本 | 三轮根任务 wall（秒） | **正式中位数（秒）** | 清理 / Lease / 排空 / 等价 |
|---|---:|---|---:|---|
| **Smoke**（10股/23日/6650行/13块） | **3/3** | 83.849 / 84.564 / 84.080 | **84.080** | 全部 CONFIRMED / 100% 等价 |
| **Small**（50股/23日/33250行/13块） | **3/3** | 113.572 / 112.881 / 112.902 | **112.902** | 全部 CONFIRMED / 100% 等价 |
| **Medium**（150股/64日/105900行/15块） | **3/3** | 239.888 / 233.793 / 233.757 | **233.793** | 全部 CONFIRMED / 100% 等价 |

- **全量安全与资源核验**：9/9 `CONFIRMED_OWNED_DATABASE_ABSENT`、9/9 `session_drain = CONFIRMED`（2 次轮询 0.531–0.594s，未再次偶发非零会话）、9/9 `lease_revocation = CONFIRMED`、0 `.pending` 残留、0 OOM、1 PG + 9 App 全部 `ExitCode = 0` 停止保留（VHDX +512 MiB，证据 4.67 MiB，运行中容器 0，运行锁已释放）；组内 3/3 与跨三轮 Wave（对比 `03879378`、`1d040694`）六项摘要 **100% 字节一致**。
- **核心性能瓶颈（详见[基线验收记录](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-pass-9-of-9-result)）**：
  1. 因子首次输入读取前区间（Smoke `63.041s / 74.98%`、Small `63.511s / 56.25%`、Medium `73.894s / 31.61%`，按 13/13/15 块均摊 4.85–4.93s/块，`CONFIRMED` 区间耗时，`runtime_source()` 专属耗时仍 `SUSPECTED / NOT_MEASURED`）；
  2. 因子引擎计算（Small `20.590s` → Medium `71.370s / 30.53%`，3.47×，`CONFIRMED`）；
  3. 趋势阶段（`5.246s → 21.814s`，4.16×）、因子输入读取（`4.183s → 14.827s`，3.54×）、Publication（`5.438s → 7.376s`），以及跨阶段重叠显著超线性抬升的 `candidate.lookup/store`（Medium 分别 `9.031s / 7.638s`，lookup 总耗放大 9.36×、单次放大 3.17×）。

## 3. 阶段结论与下一步

- **最终状态**：**`FACTOR02_BASELINE_PASS_9_OF_9`**（FACTOR-02 9/9 合成正式基线验收闭环完成）。
- **下一步**：提交 ChatGPT 独立审阅；获准后正式启动 **FACTOR-03 业务性能优化**（优先级：方向 A `runtime_source()` 归因与 4 类场景单 Job 源码校验优化 → 方向 B 单变量实测既有 `factor_cpu_optimization_enabled` 与因子引擎剖析 → 方向 C 单变量实测 `factor_input_reuse_enabled` 与 Medium 趋势/`candidate.lookup/store` 专项治理）。本轮严格未启动 `FACTOR-03`；`PERFORMANCE_OPEN`（面向长期百万行/1-3-12 月配对 -30% 目标）、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false` 保持。全套 13 项外置证据归档于仓库同级独立外置证据目录 `BIZ_PERF_FACTOR_02_CLEANUP_SESSION_RACE_FIX_01/`。
