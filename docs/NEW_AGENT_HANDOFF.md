# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor08-r1-review-fix-01-current) 和 [任务索引](tasks/README.md#factor08-r1-review-fix-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段演进一览（生产默认开关当前全部仍为 `False`）**：
   - **FACTOR-02**（9/9 基线 Wave `181fb70d`）：Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03**（源码校验优化 Wave `e07b67ff`）：Small `110.773 → 46.571s`（`-57.96%`）、Medium `225.002 → 152.603s`（`-32.18%`）。
   - **FACTOR-04**（因子 CPU 优化 Wave `099b90ad`）：Small `47.587 → 31.971s`（`-32.81%`）、Medium `154.401 → 106.687s`（`-30.90%`）。
   - **FACTOR-05/06/07/07-R2**：输入复用与三套纯 SQL 候选查询方案（`V11`/`RowCompareExpr`/`B1`）均保持关闭。
   - **FACTOR-08 & R1 独立审阅整改（本轮最新）**：FACTOR-08 正式 12-Arm `factor08-compare` Wave **`c4b47157`** 成果完整保留（Small E2E **`32.065 → 26.390s`（-17.70%）**，Medium E2E **`105.252 → 80.513s`（-23.50%，净省 24.739s）**，Medium `engine.factors.compute` **`-23.33%`**、`factor.total` **`-7.82%`**，12/12 金融输出与 F06 100% 一致，12/12 安全退出全确认）。子任务 [BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01](tasks/BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01.md) 在代码 SHA `f9c78234`（`v26`/`AST v16`，`R1 v9` 不变）完成三项整改：P0-1 修复 `factor02_runner.py:build_plan()` 按模式分派 `factor08_business_sources_verified`（宿主机 `680 passed`）、P0-2 修复 `factors/engine.py:_max_drawdown60_output_only()` 非有限值 `+inf`/`-inf`/`NaN`（锁定镜像 `pandas 3.0.5 / numpy 2.3.3` `42 passed`，`check_exact=True`）、P1 只读复算 Wave `c4b47157` 撤回共享 PG 累计 CPU `+21.82%` 并明确共享 PG `memory.peak` 不可独立判定。未启动新 Wave，用户现场状态仍 `UNKNOWN`，生产默认开关全 `False`，停止等待 ChatGPT 独立复审。
3. **技术环境与资源现场**：
   - Python 3.12 + PostgreSQL 17（Docker 隔离实验，严禁 Windows 宿主机安装业务依赖）；前端 Vue 3 + TypeScript + Vite；测试优先使用 Docker 与 GitHub Actions。
   - 当前最新代码执行基线：`f9c78234a29e2d64fd2b76d318ddcc521b46cc3f`（合同 `v26`/`AST v16`/`r1 v9`）。
   - 当前 Docker 现场：运行中容器 `0`（总保留 `153` 容器 / `35` 卷 / 历史零删除，`factor02-active.lock` 已释放）。
   - 剩余未确认项：固定性能镜像跨电脑构建/恢复与用户现场开关状态仍未验证；生产库、TuShare、百万行级实测与对外部署均未获权。

`FACTOR08_R1_REVIEW_FIX_READY`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false`。
