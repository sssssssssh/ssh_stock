# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor10-part1-part2-current) 和 [任务索引](tasks/README.md#factor10-part1-part2-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段演进一览（生产默认开关当前全部仍为 `False`）**：
   - **FACTOR-02**（9/9 基线 Wave `181fb70d`）：Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03**（源码校验优化 Wave `e07b67ff`）：Small `110.773 → 46.571s`（`-57.96%`）、Medium `225.002 → 152.603s`（`-32.18%`）。
   - **FACTOR-04**（因子 CPU 优化 Wave `099b90ad`）：Small `47.587 → 31.971s`（`-32.81%`）、Medium `154.401 → 106.687s`（`-30.90%`）。
   - **FACTOR-05/06/07/07-R2**：输入复用与三套纯 SQL 候选查询方案（`V11`/`RowCompareExpr`/`B1`）均保持关闭。
   - **FACTOR-08 & R1**（Wave `c4b47157` + R1 修复 `f9c78234`）：Small E2E **`32.065 → 26.390s`（-17.70%）**，Medium E2E **`105.252 → 80.513s`（-23.50%，累计较 F02 降 -65.6%）**。
   - **FACTOR-09 工程与可靠性收口（SHA `d163a78221c2fcb0b06f4e04b41deef1a01c34bc`）**：4/4 CI `attempt 1 SUCCESS`，已落库取消防阻塞（`CANCEL-LOCK-01`）、原子发布精确归因、`data_publication.py` 键校验加固及本地 Docker 编排；实体查找护盾保留默认 `False`，详见 [FACTOR-09 收口验收](acceptance/BIZ_PERF_FACTOR_09_CLOSEOUT.md#factor09-closeout-01-result)。
   - **FACTOR-10 Part 1 + Part 2（当前最新，代码+CI 验收 SHA `03727fe8ccd694e167f30f6260e0e21d364e691a`）**：在 `recalculation_latency_optimization_enabled`（默认 `False`）下交付 `factors/engine.py` 28 处 `groupby.transform(lambda)` 向量化（`a31e905e`）与 `calculation_frame.py` 元组直建 DataFrame（`2341b250`）；4/4 GitHub Actions CI `attempt 1 SUCCESS`（Main `51631959050` `9,398 passed / 1 skipped / 90.21%`、A4-1 `51631959084`、A4-2 `51631959108`、Publication V1.3 `51631959272`）。隔离 PG17 80 股常规三臂对照实测端到端 **`46.9361 → 29.6427 s`（`-36.84%`）**、`factors_compute` **`-66.10%`**、`gc_gen2` `-1.30 s`，10/10 表业务输出 100% 等价。详见 [FACTOR-10 验收报告](acceptance/BIZ_PERF_FACTOR_10_PART1_PART2.md#factor10-part1-part2-result)。
3. **技术环境与资源现场**：
   - Python 3.12 + PostgreSQL 17（Docker 隔离实验，严禁 Windows 宿主机安装业务依赖）；前端 Vue 3 + TypeScript + Vite；测试优先使用 Docker 与 GitHub Actions。
   - 当前最新代码与 CI 验收基线：`03727fe8ccd694e167f30f6260e0e21d364e691a`（业务代码提交 `2341b250701278f71f87a5db89de550173adfdff`；合同 `v26`/`AST v16`/`r1 v10`）。
   - 剩余未确认/未闭环项：历史 4 次发布超时与 1 次范围核对超时继续 OPEN；用户现场开关状态仍 `UNKNOWN`；生产库、TuShare、百万行级实测与对外部署均未获权。
   - 推荐下一阶段：核查本地业务环境与 F03+F04+F08（含 FACTOR-10）落地可行性，或继续 `FACTOR-10` Part 3 拆解剩余常规热点（GC gen2 / `raw_prereq` / `stock_factor_daily.store`）。

`FACTOR10_PART1_PART2_COMPLETE`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V10 execution_authorized=false`。
