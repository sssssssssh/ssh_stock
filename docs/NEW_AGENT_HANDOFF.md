# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor02-lease-fix-baseline-resume-01-current) 和 [任务索引](tasks/README.md#factor02-lease-fix-baseline-resume-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。

1. 只在 `master`；先核对 `HEAD`、`origin/master`、GitHub `master` 和工作区，保护已有改动、`stash`/backup ref 及历史资源，不 `reset`/`clean`/`force push`。
2. 当前主线 **BIZ-PERF-FACTOR-02**，子任务 [BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01](tasks/BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01.md) 已完成收口并停在 **`FACTOR02_BASELINE_HOLD`** 等待 ChatGPT 独立审阅。
3. **Lease 缺陷修复已通过完整 CI 并在真实运行中验证 PASS**：执行 SHA `71d71d25d44d1d852645d98bbf2f35f6aa61bb0d`（合同 `v16`/`AST v6`，冻结业务 `4f78d020` 未改）完成 `.pending` 己方生命周期清理、Windows 瞬态共享冲突有界重试及 `monitor_arm()` 独立撤销/主失败保护；定向 FACTOR-02 509 passed、治理 512 passed，四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`（Main `48106559120`、A4-1 `48106559378`、A4-2 `48106559202`、Publication `48106559025`）。历史 Wave `03879378` 第 8 臂首次残留根因仍为 `ROOT_CAUSE_UNCONFIRMED`。
4. **本轮唯一 Baseline Wave `dccf18a1-3425-4a6a-a460-fb52b8e887ba` 结果 0/9（新暴露既有建库竞态）**：Arm 1（Smoke）在 11 次采样续租后安全中止，`lease-1.json` 干净 `REVOKED`、0 `.pending` 残留、`supervisor-1.json` 与 `wave.blocked.json` 准确保留主失败、`exit`/`wave_closure` 均 `CONFIRMED`、运行锁已释放；真实主失败为 `EXECUTOR_EVIDENCE / ValueError / F02_DATABASE_CREATION_UNCONFIRMED`。根因已离线 100% 复现：`scripts/factor02_supervisor.py:529-533` 在 App 健康运行且处于正常 75ms `CREATE DATABASE` 窗口（`db-intent` → `db-created`）内无任何宽限即直接判死并取消根任务。Arm 2–9 `NOT_STARTED`，严禁擅自补轮、重试或热修。
5. **历史有效性能基线参考仍为 Wave `03879378`（SHA `7cbe1c8b`，不与本轮混算）的 7/9**：Smoke 3/3 中位 `87.792s`、Small 3/3 中位 `119.479s`、Medium 1/3 单次 `250.858s`（无三轮中位）；详见 [验收记录](acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-lease-fix-baseline-resume-01-result)。跨 Wave 等价性 `NOT_AVAILABLE`。
6. **下一步明确顺序**：独立审阅通过后，先另立最小工程任务修复 `F02_DATABASE_CREATION_UNCONFIRMED` 建库窗口竞态（仅在 App 退出或有界建库宽限超期仍缺 `db-created.json` 时报错，绝不放松 `cleanup()` 校验，升至 `v17`/`AST v7` + 4/4 CI），再执行完整 9/9 正式 Baseline，通过后方可立项进入 `FACTOR-03`（候选方向 A/B/C 当前均未实施）。
7. **资源与入口边界**：本轮新增 1 PG（退出 0）/1 App（退出 1）/1 卷已停止保留，VHDX +32 MiB，运行中容器 0；历史 38 容器/19 卷、Wave `03879378`（含 `lease-8.pending`）及全部历史证据完好保留，不得删除。技术入口见 [环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)，无 Owner Approval/APPROVE；技术 Lease、锁、资源与身份保护不能解除。
8. 固定镜像构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`，生产库、TuShare、百万行和部署均未获权。

`FACTOR02_BASELINE_HOLD`、`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。本轮完整结果与下一步均已保存在正式文档，新会话无需旧聊天即可接续。
