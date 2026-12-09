# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor02-lease-identity-db-create-race-fix-01-current) 和 [任务索引](tasks/README.md#factor02-lease-identity-db-create-race-fix-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。

1. 只在 `master`；先核对 `HEAD`、`origin/master`、GitHub `master` 和工作区，保护已有改动、`stash`/backup ref 及历史资源，不 `reset`/`clean`/`force push`。
2. 当前主线 **BIZ-PERF-FACTOR-02**，子任务 [BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01](tasks/BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01.md) 已收口并停在 **`FACTOR02_FIX_PASS_PARTIAL_BASELINE`** 等待 ChatGPT 独立审阅。
3. **两项工程修复（Lease 跨 `run_id`/身份保护 + 75ms 建库窗口有限等待）全部 PASS 并经真实运行验证**：执行 SHA `b3894a1dee585e5d4f60493aca8aa345b1b9afca`（合同 `v17`/`AST v7`，9 模块 206 函数，冻结业务 `4f78d020` 未改）定向 FACTOR-02 524 passed、治理/历史/R6 383 passed，四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`（Main `48209287719` 63/63、A4-1 `48209287754`、A4-2 `48209287870`、Publication `48209287765`）。
4. **本轮正式 Baseline Wave `1d040694-bce5-44f2-af27-74454bea8f66` 取得 6/9 有效正式样本**：
   - Smoke 3/3 `COMPLETE` 中位 **`84.437s`**（83.982–85.009s）、Small 3/3 `COMPLETE` 中位 **`112.517s`**（111.521–113.827s），组内及跨 Wave（对比历史 `03879378`）6 项摘要 100% 字节等价、SQL 次数 6467 / 6794 精确匹配；
   - 全程 7 个真实 Arm 共 252 次续租与撤销 **0 `.pending` 残留**、**7/7 `lease_revocation = CONFIRMED`**、**0 `F02_DATABASE_CREATION_UNCONFIRMED`**；
   - **唯一剩余退出竞态（Arm 7 Medium-1）**：业务已全部 `SUCCESS / PUBLISHED / CONFIRMED`（`238.078s`、App 退出码 0、输出与历史字节等价），但 `LiveObservation.cleanup()` 退出单次查询 `pg_stat_activity` 录得 `database.sessions = 1`（PG17 `autovacuum worker` 或关闭中连接），触发 `cleanup_permitted()` `F02_DATABASE_FACTS` → `UNCONFIRMED / RETAINED`（不计入正式样本，Arm 8–9 `NOT_STARTED`，严禁跨 Wave 拼凑或擅自补轮）。
5. **下一步明确顺序**：独立审阅通过后，先另立最小工程任务修复 `LiveObservation.cleanup()` 退出时 PG17 `autovacuum` 导致的瞬态 `sessions = 1` 竞争（区分 `client backend` 并在退出预算内短时有界等待 `sessions == 0`，同时在 `monitor_arm()` 持久化 `cleanup_failure` 安全码，升至 `v18`/`AST v8` + 4/4 CI），再执行完整 9/9 正式 Baseline 补齐 Medium 3/3 中位，随后立即进入 `FACTOR-03`（方向 A 重复源码校验归因与分场景优化 → 方向 B `factor_cpu_optimization_enabled` 与引擎 → 方向 C `factor_input_reuse_enabled`、趋势与候选读写）。
6. **资源与入口边界**：本轮新增 1 PG + 7 App + 1 卷全部 `ExitCode=0`、`OOMKilled=false` 停止保留（总 48 容器 / 21 卷，运行中容器 0，VHDX +768 MiB，`factor02-active.lock` 已释放），历史 40 容器/20 卷及所有历史 Wave 证据完好未改，严禁删除。详见 [验收记录](acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-lease-identity-db-create-race-fix-01-result) 与 [环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)。
7. 固定镜像构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`，生产库、TuShare、百万行和部署均未获权。

`FACTOR02_FIX_PASS_PARTIAL_BASELINE`、`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。完整结果与外置汇报已归档，新会话无需旧聊天即可接续。
