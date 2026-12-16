# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor08-recalculation-latency-01-current) 和 [任务索引](tasks/README.md#factor08-recalculation-latency-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段演进一览（生产默认开关当前全部仍为 `False`）**：
   - **FACTOR-02**（9/9 基线 Wave `181fb70d`）：Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03**（源码校验优化 Wave `e07b67ff`）：Small `110.773 → 46.571s`（`-57.96%`）、Medium `225.002 → 152.603s`（`-32.18%`）。
   - **FACTOR-04**（因子 CPU 优化 Wave `099b90ad`）：Small `47.587 → 31.971s`（`-32.81%`）、Medium `154.401 → 106.687s`（`-30.90%`）。
   - **FACTOR-05/06/07/07-R2**：输入复用与三套纯 SQL 候选查询方案（`V11`/`RowCompareExpr`/`B1`）均保持关闭。
   - **FACTOR-08（本轮最新）**：子任务 [BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01](tasks/BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01.md) 在 `e36880a` / `b69dbb0`（`v25`/`AST v15`/`r1 v9`）上通过单开关 `recalculation_latency_optimization_enabled`（`EXECUTION_SCHEMA_V4`）交付 B1/B2/B3 最小优化；正式 12-Arm `factor08-compare` Wave **`c4b47157`** 达成 **12/12 COMPLETE**，五层门禁全部 PASS：Small E2E **`32.065 → 26.390s`（-17.70%）**，Medium E2E **`105.252 → 80.513s`（-23.50%，净省 24.739s）**，Medium `engine.factors.compute` **`-23.33%`**、`factor.total` **`-7.82%`**，`trend.total` `-53.53%`，`opportunity.total` `-57.75%`，12/12 金融输出与 F06 100% 一致，12/12 安全退出全确认。同步交付独立 F03/F04 启用核验卡，用户现场状态为 `UNKNOWN`。现停止等待 ChatGPT 独立审阅。
3. **技术环境与资源现场**：
   - Python 3.12 + PostgreSQL 17（Docker 隔离实验，严禁 Windows 宿主机安装业务依赖）；前端 Vue 3 + TypeScript + Vite；测试优先使用 Docker 与 GitHub Actions。
   - 当前最新代码执行基线：`b69dbb00632ce5448b152a3b7650495338fbbcfe`（与 Wave 执行 SHA `e36880a` `backend/` 零字节差异，合同 `v25`/`AST v15`/`r1 v9`）。
   - 当前 Docker 现场：运行中容器 `0`（总保留 `153` 容器 / `35` 卷 / 历史零删除，`factor02-active.lock` 已释放）。
   - 剩余未确认项：固定性能镜像跨电脑构建/恢复与用户现场开关状态仍未验证；生产库、TuShare、百万行级实测与对外部署均未获权。

`FACTOR08_RECALCULATION_LATENCY_REVIEW_READY`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false`。
