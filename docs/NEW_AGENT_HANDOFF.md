# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor07-r2-candidate-exact-lookup-01-current) 和 [任务索引](tasks/README.md#factor07-r2-candidate-exact-lookup-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段演进一览（生产默认开关当前全部仍为 `False`）**：
   - **FACTOR-02**（9/9 正式基线 Wave `181fb70d`）：独立验收通过；Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03**（重复源码检查优化 Wave `e07b67ff`）：12/12 配对达标；Small `110.773s → 46.571s`（`-57.96%`）、Medium `225.002s → 152.603s`（`-32.18%`）。
   - **FACTOR-04**（因子引擎 CPU 优化 Wave `099b90ad`）：12/12 配对达标；Small `47.587s → 31.971s`（`-32.81%`，较 F02 累计 `-71.68%`）、Medium `154.401s → 106.687s`（`-30.90%`，较 F02 累计 `-54.37%`），`engine.factors.compute` 降 `-77.55% / -78.65%`。
   - **FACTOR-05**（因子输入复用 Wave `1afa2889`）：12/12 `LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`（保持关闭）。
   - **FACTOR-06**（PG17 临时溢写治理 `V11` Wave `540fecc3`）：12/12 `FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`（Medium 溢写 `-99.64%`，E2E `-0.09%`，保持关闭）。
   - **FACTOR-07 第一阶段**：`RowCompareExpr` 证伪停机 `STAGE1_SQL_VERIFICATION_FAILED_STOP`（0 代码修改）。
   - **FACTOR-07-R2（本轮最新）**：子任务 [BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01](tasks/BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01.md) 完成全部 4 项 P0 遗留项整改（自动性能门禁、`R3` 勘误、`ExitCode=137` 根因、`PROJECT_STATUS.md` 归档瘦身至 `48.02 KiB`）并接入 `B1_BOUND_JSONB_ARRAY_SAOP`（代码 SHA `6c73e6e`，`v24`/`AST v14`/`r1 v8`，4/4 CI `attempt 1 SUCCESS`，`9308 passed / 1 skipped / 90.04%`）；正式单变量 Wave `9e4259d6` 完成 7/12 Arms 后于 Arm 8 前检触发 `F02_RESOURCE_DEFERRED` 安全关闭（0 替代 Wave），实测证实新表缺统计下 PG17 走 `idx_publication_row_entity` + `O(N × 500)` CPU 过滤致 Small `+78.53%`（`33.929→60.571s`）、Medium Arm 7 ON `250.256s`（`trade_status 122.37s`）。定级 **`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`**，生产默认开关保持 `False`，停止等待 ChatGPT 独立审阅。
3. **下一阶段建议（待独立审阅后立项，当前 `FACTOR-08=NOT_STARTED`）**：
   - 三套纯 SQL 候选查询方案（`V11`、`RowCompareExpr`、`B1`）均已证实在现有 `data_publication_row` 索引与缺统计机制下无法稳定改善 E2E；建议 **FACTOR-08** 转向更高收益的 Python 计算热点（`trend.total 20.4s` + `opportunity.total 18.1s` = `38.5s`）；如未来重访 `candidate.lookup`，需以独立 Schema/索引 ADR 评估。
4. **技术环境与资源现场**：
   - Python 3.12 + PostgreSQL 17（Docker 隔离实验，严禁 Windows 宿主机安装业务依赖）；前端 Vue 3 + TypeScript + Vite；测试优先使用 Docker 与 GitHub Actions。
   - 当前最新代码执行基线：`6c73e6ebc8f8e28fde6e3013386497d19970f9b1`（`9308 passed / 1 skipped / 90.04%`，合同 `v24`/`AST v14`/`r1 v8`）。
   - 当前 Docker 现场：运行中容器 `0`（本轮诊断双容器优雅退出 `ExitCode=0`，总保留 `140` 容器 / `34` 卷 / 历史零删除，`factor02-active.lock` 已释放）。
   - 剩余未确认项：固定性能镜像跨电脑完整构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`；生产库、TuShare、百万行级实测与对外部署均未获权。

`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`、`PERFORMANCE_OPEN`、`FACTOR-08=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7/V8 execution_authorized=false`。
