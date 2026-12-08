# BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01：Lease 运行缺陷修复与正式基线恢复（HOLD）

负责人下达本任务即执行意图（`OWNER_COMMAND = EXECUTION_INTENT`），沿用统一 `factor02_runner baseline` 入口，无 Owner Approval/APPROVE 凭证，不放松源码/策略/数据库/容器身份、运行锁、Lease、ResourceGuard 与 330 秒退出保护。冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/`）、CI 工作流、依赖及历史 manifest（`v1`–`v15`、`AST v1`–`v5`）零改动。

## 1. Lease 缺陷根因、最小修复与回归验证（PASS）

- **离线 RED 复现**：旧 `scripts/factor02_supervisor.py` 中 `renew_lease()` 使用固定 `.pending` 排他创建，写入/fsync/post-write `OUTPUT_GUARD`/`os.replace`（含 Windows NTFS 并发只读打开触发的 `PermissionError`/`winerror=5`）失败后未清理己方 `.pending`，后续续租或最终撤销碰撞 `FileExistsError` 掩盖原始主异常；且 `monitor_arm()` 退出阶段直接撤销 Lease 无独立异常保护，撤销失败直接逃逸并跳过 `supervisor-N.json` 与 `wave.blocked.json` 持久化；同时旧实现允许将已 `REVOKED` 的 Lease 重新续为 `ADMITTED`。历史 Wave `03879378` 第 8 臂首次导致 `.pending` 残留的原始异常未被持久化，历史根因仍严格记为 `ROOT_CAUSE_UNCONFIRMED`，不事后推断为 Windows 文件锁或 Docker 故障。
- **最小工程修复（执行 SHA `71d71d25d44d1d852645d98bbf2f35f6aa61bb0d`）**：
  - `scripts/factor02_supervisor.py` 新增按 `monitor()` 作用域隔离的 `OWNED_LEASE_PENDING` `ContextVar`，仅跟踪己方创建的 `.pending` `(st_dev, st_ino)` 并在失败时安全清理己方残留；拒绝未知 `.pending`（`F02_LEASE_PENDING_UNKNOWN`，不删除不覆写）、符号链接（`F02_LEASE_LINK`）及已撤销 Lease 复活（`F02_LEASE_REVOKED`）；仅对 Windows 瞬态共享冲突（`PermissionError` 且 `winerror in {5, 32}`）在 `os.replace` 上执行有界退避重试（6 次 `10/20/40/80/160/250ms`，总上限 ≤ 1.0s，每次复核 `OUTPUT_GUARD`/身份/未取消/截止/5s 新鲜窗口），替换后校验 `(st_dev, st_ino)` 与 JSON 读回（`F02_LEASE_CONFIRM_FAILED`）。
  - `monitor_arm()` 将最终 `REVOKED` 撤销放入独立异常保护，保留 `observe_loop()` 附带的脱敏 `primary_failure` 不被掩盖，始终持久化 `supervisor-N.json` 与 `wave.blocked.json`，且仅在 `lease_revocation == "CONFIRMED"` 时才允许成功清库 `observer.cleanup()`。
  - 源码与 AST 合同独立接续至 `factor02.measurement-sources.v16`（[v16 合同](../acceptance/factor02_measurement_sources_v16.json)）与 `AST v6`（[AST v6 合同](../acceptance/factor02_safety_ast_contract_v6.json)，9 模块 204 函数），`v1`–`v15` 与 `AST v1`–`v5` 原字节不变。
- **回归测试与执行 SHA 工程 CI（4/4 `attempt 1 SUCCESS`）**：
  - 新增 `tests/unit/test_factor02_lease_lifecycle.py`（16 用例覆盖全部 19 项 Lease 场景及 Windows 并发读 10/10 压力复验），定向 FACTOR-02 套件 509 passed / 0 failed，治理与历史合同套件 512 passed / 0 failed。
  - 执行 SHA `71d71d25d44d1d852645d98bbf2f35f6aa61bb0d` 四条 GitHub Actions 全部 `attempt 1 SUCCESS`：Main [48106559120](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559120)（`test` 63/63、`lookup-diagnosis` 18/18、`workflow-contracts` 10/10、`dependency-audit` 10/10、`ci-opt-01-ci` 5/5）、A4-1 [48106559378](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559378)、A4-2 [48106559202](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559202)、Publication [48106559025](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559025)。

## 2. 唯一正式 Baseline Wave `dccf18a1` 实际结果（0/9，新暴露既有竞态）

在工作区 `CLEAN`、执行 SHA `71d71d25d44d1d852645d98bbf2f35f6aa61bb0d` 上仅调用一次统一 `factor02_runner baseline`，分配 Wave **`dccf18a1-3425-4a6a-a460-fb52b8e887ba`**：

| 维度 | 实测结果 |
|---|---|
| 有效性能样本 | **0/9**（Arm 1 Smoke 中止，Arm 2–9 `NOT_STARTED`，未重试/补轮/建替代 Wave） |
| Lease 修复真实运行验证 | **PASS**：11 次连续采样续租无冲突；`lease-1.json` 干净更新为 `REVOKED`（`lease_revocation = CONFIRMED`）；**0 个 `.pending` 残留**；`supervisor-1.json` 与 `wave.blocked.json` 准确保留主失败无掩盖；`exit = CONFIRMED`、`wave_closure = CONFIRMED`、运行锁已释放 |
| 新暴露真实主失败 | `failure_stage = EXECUTOR_EVIDENCE`、`error_class = ValueError`、`error_code = F02_DATABASE_CREATION_UNCONFIRMED` |
| 根因证据与离线复现 | App 于 `01:34:35.187` 写 `arm-1.db-intent.json`，执行 `CREATE DATABASE` 后于 `01:34:35.262`（仅 **75ms** 后）写 `arm-1.db-created.json` 并正常启动根任务 `249886bb-d898-4a5a-bbd6-2e811558e090`；但 Supervisor 5 秒轮询恰巧落在该 75ms 正常建库窗口内，`scripts/factor02_supervisor.py:529-533` 在 App 仍健康运行（`Running=True`）时无任何宽限即直接抛出 `F02_DATABASE_CREATION_UNCONFIRMED` 并取消根任务（`job_status = CANCELLED`）。该竞态已在离线复现中 100% 确定性重现 |
| 资源与历史现场保护 | 总耗时 `74.094s / 28800s`，VHDX 增长 `+32.00 MiB`；新增 1 PG（退出 0）+ 1 App（退出 1）+ 1 卷全部停止保留，`OOMKilled = false`，运行中容器 0；历史 38 容器/19 卷、Wave `03879378`（含 `lease-8.pending`）及全部历史证据完好未改 |

## 3. 历史有效基线参考与 TOP5 瓶颈（不与本轮混算）

本轮跨 Wave 业务输出等价性为 `NOT_AVAILABLE`（0/9）。历史封闭 Wave `03879378`（SHA `7cbe1c8b`）的 **7/9 有效样本**（Smoke 3/3 中位 `87.792s`、Small 3/3 中位 `119.479s`、Medium 1/3 单次 `250.858s` 无 3 轮中位）详见[基线验收记录](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-lease-fix-baseline-resume-01-result)：

1. **因子首次输入读取前区间**：Small 中位 `65.996s (55.24%)`，Medium 单次 `76.580s (30.53%)` — 区间耗时 `CONFIRMED`（13/13/15 块均摊 ~5.04–5.11s/块）；`FactorService.recalc()` 调用 `ExecutionPolicy.verify_source()` / `runtime_source()` 的专属文件哈希与 Git 子进程耗时为 `SUSPECTED / NOT_MEASURED`。
2. **因子引擎计算**：Small `22.933s (19.19%)`，Medium 单次 `79.393s (31.65%)` — `CONFIRMED`（随规模放大，Medium 需 3/3 确认）。
3. **趋势计算阶段**：Small `5.582s (4.67%)`，Medium 单次 `22.418s (8.94%)` — `CONFIRMED`。
4. **Publication 阶段**：Small `5.552s (4.65%)`，Medium 单次 `7.131s (2.84%)` — `CONFIRMED`。
5. **因子输入读取（含嵌套 DataFrame 组装）**：Small `4.755s (3.98%)`，Medium 单次 `16.702s (6.66%)` — `CONFIRMED`；此外 `candidate.lookup/store` 在 Medium 单次显著抬升，须在 9/9 后重点复核。

## 4. 下一阶段建议与当前门禁

- **最终分级**：**`FACTOR02_BASELINE_HOLD`**（Lease 修复 + 4/4 CI + 真实运行验证均为 **PASS**；完整 9/9 基线仍受新暴露 `F02_DATABASE_CREATION_UNCONFIRMED` 建库窗口竞态阻塞，不标 `MEASURED`）。
- **阶段 0（必做前置最小任务）**：仅修复 `scripts/factor02_supervisor.py:529-533` 建库窗口竞态（仅当 App 已退出或有界建库宽限超期仍缺 `db-created.json` 时报错，绝不放松 `cleanup()` 校验），补回归测试、`v17`/`AST v7` 与 4/4 CI，再执行一次完整 9/9 Baseline。
- **阶段 1（9/9 完成后进入 FACTOR-03，仅候选，当前 `NOT_STARTED`）**：
  - 方向 A：`runtime_source()` 归因 + 按 4 类场景（不可变镜像 / 只读挂载 / 可变开发目录 / 长驻 Worker 跨 Job 必检）优化单 Job 内 chunk 级重复校验；
  - 方向 B：单变量 OFF/ON 实测既有 `factor_cpu_optimization_enabled`；
  - 方向 C：单变量 OFF/ON 实测既有 `factor_input_reuse_enabled` 并结合新基线治理趋势与候选读写。
- **保持不变的安全与治理门禁**：`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。本地完整外置回执、复现脚本、CSV/JSON 与方案文件保留于仓库同级外置证据目录的 `BIZ_PERF_FACTOR_02_LEASE_FIX_BASELINE_RESUME_01` 与本 Wave 目录，不提交仓库。
