# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor03-source-verify-optimization-01-current) 和 [任务索引](tasks/README.md#factor03-source-verify-optimization-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。

1. 只在 `master`；先核对 `HEAD`、`origin/master`、GitHub `master` 和工作区，保护已有改动、`stash`/backup ref 及历史资源，不 `reset`/`clean`/`force push`。
2. **FACTOR-02 已独立验收通过，FACTOR-03 重复源码检查优化已 12/12 配对达标（`FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY`）**：子任务 [BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01](tasks/BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01.md) 已完成全部开发、CI 与 12 轮配对实测，现停止等待 ChatGPT 独立审阅，切勿擅自启动 FACTOR-04 或默认开启新开关。
3. **代码与工程质量基线**：候选代码执行 SHA `256963ce3a0d0c6fca2193c1330898e2a7190a89`（仅变更 3 个允许的 `backend/` 文件：`config.py`、`calculation_policy.py`、`factors/service.py`；`data_publication.py`、`config/`、`migrations/` 零改动；`source_verify_optimization_enabled = False` 默认关闭；合同 `v19`/`AST v9`/`r1 v5`，全部历史合同原字节不变），同步修复了上轮 `LiveObservation._drain_database_sessions()` 截止时间边界。四条 GitHub Actions CI 全部 SUCCESS：Main `48333405236`（`attempt 2`，**`9157 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.06%`**，Ruff 与前端测试全绿）、A4-1 `48333405403`、A4-2 `48333405447`、Publication `48333405519`（均 `attempt 1`）。
4. **12/12 正式 OFF/ON 配对结果（Wave `e07b67ff-7994-48cc-9ba0-affd3f60f889`，耗时 2514.125s，VHDX +0.500 GiB，证据 7.06 MiB）**：
   - **Small（3 OFF + 3 ON）**：业务中位 **`110.773s → 46.571s`（-57.96%）**，`verify_source` `-92.63%`，`runtime_source` `-90.04%`，因子前置 `62.716s → 2.762s`（**-95.60%**），Publication `-47.02%`。
   - **Medium（3 OFF + 3 ON）**：业务中位 **`225.002s → 152.603s`（-32.18%）**，`verify_source` `-93.01%`，`runtime_source` `-90.69%`，因子前置 `72.091s → 3.135s`（**-95.65%**），Publication `-39.94%`。
   - **等价与安全**：12/12 `SUCCESS / PUBLISHED / CONFIRMED`，OFF vs ON 及跨 Wave 对比 FACTOR-02 9/9 基线 `181fb70d` 全部 10 张业务表摘要与业务/控制 SQL 次数（Small `6,770`、Medium `10,585`）**100% 字节一致**；12/12 排空/删库/Lease 撤销全部确认、0 `.pending`、0 OOM。详见 [FACTOR-03 验收记录](acceptance/BIZ_PERF_FACTOR_03_SOURCE_VERIFY.md#factor03-source-verify-optimization-01-result) 与 [FACTOR-02 9/9 基线](acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-pass-9-of-9-result)。
5. **优化后新 TOP5 瓶颈与下一阶段 FACTOR-04 建议（待独立审阅批准后立项，当前未启动）**：
   - `runtime_source()` 已降至 Medium ON 仅 `4.99%`（`7.617s`）；新头号瓶颈为 **因子引擎 `engine.factors.compute`（Medium ON `69.020s / 45.23%`）**，其次 `trend.total`（`20.378s / 13.35%`）、`opportunity.total` & `candidate.lookup/store`（`18.175s / 16.345s`，超线性增长）、`read.factors.*`（`13.793s / 9.04%`）。
   - 建议 FACTOR-04 先按单变量 OFF/ON 实测仓库既有开关 `factor_cpu_optimization_enabled` 与 `factor_input_reuse_enabled`，再评估 `trend.total` 与 `candidate.lookup/store` 定向优化。
6. **资源与入口边界**：运行中 Docker 容器 0，总保留 73 容器 / 23 卷（全部 `ExitCode=0` / `OOMKilled=false` 停止保留，`factor02-active.lock` 已释放），历史资源与证据零删除零修改。技术入口为 `python -B -m scripts.factor02_runner smoke|baseline|factor03-compare`（详见 [环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)），无 Owner Approval/APPROVE，固定策略 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c` 与全部运行安全边界不变。
7. 固定镜像构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`，生产库、TuShare、百万行和部署均未获权。

`FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY`、`PERFORMANCE_OPEN`、`FACTOR-04=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5 execution_authorized=false`。完整结果已保存在仓库正式文档与独立外置归档目录，新电脑 Agent 无需历史聊天即可直接接手。
