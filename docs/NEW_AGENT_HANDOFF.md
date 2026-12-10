# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor05-input-reuse-01-current) 和 [任务索引](tasks/README.md#factor05-input-reuse-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段演进一览（生产默认开关当前全部仍为 `False`）**：
   - **FACTOR-02**（9/9 正式基线 Wave `181fb70d`）：独立验收通过；Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03**（重复源码检查优化 Wave `e07b67ff`）：12/12 配对达标；Small `110.773s → 46.571s`（`-57.96%`）、Medium `225.002s → 152.603s`（`-32.18%`）。
   - **FACTOR-04**（因子引擎 CPU 优化 Wave `099b90ad` + 3 项遗留安全/持久化/CI 整改）：12/12 配对达标；Small `47.587s → 31.971s`（`-32.81%`，较 F02 累计 `-71.68%`）、Medium `154.401s → 106.687s`（`-30.90%`，较 F02 累计 `-54.37%`），`engine.factors.compute` 降 `-77.55% / -78.65%`，零内存增长。
   - **FACTOR-05（本轮最新）**：子任务 [BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01](tasks/BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01.md) 已完成 `factor_input_reuse_enabled` 单变量 12/12 正式实验与数据库观测，定级 **`LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`**，现停止等待 ChatGPT 独立审阅，切勿擅自开启生产开关或启动 FACTOR-06。
3. **FACTOR-05 代码与工程质量基线**：
   - 候选代码执行 SHA：**`4fe2731a4be67ab80a9747faa31a9777c904f398`**（`backend/`、`config/`、`migrations/` 较 FACTOR-04 `23dcf985` 零改动，仅在 `scripts/` 最小适配 `factor05-compare` 与零侵入被动观测；合同 `v22` / `AST v12`（9 模块 209 函数，0 删除）/ `r1 v6`，历史合同原字节不变）。
   - 四条 GitHub Actions CI 全部 **`attempt 1 SUCCESS`**：Main `48497405424`（**`9222 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**，Ruff 全绿）、A4-1 `48497405606`、A4-2 `48497405617`、Publication `48497405465`。
4. **FACTOR-05 12/12 正式单变量实测结果（Wave `1afa2889-7c15-475c-9334-6121df5268e1`，固定 `source_verify=ON` + `factor_cpu=ON`，仅切换 `factor_input_reuse_enabled`）**：
   - **第一层（输入读取 — PASS）**：Small `read.factors.*` **`4.033s → 0.901s`（-77.67%, 3/3）**，因子块 SQL 行数 `-86.19%`；Medium `read.factors.*` **`14.218s → 2.384s`（-83.23%, 3/3）**，因子块 SQL 行数 `-87.34%`（复用 `1,624,506` 行），缓存峰值仅 `4.52 MiB`，App 进程 CPU 降 `-14.00%`。
   - **第二层（端到端 — 未达 -5% 目标）**：Small `32.592s → 33.405s`（`+2.49%`）；Medium `109.513s → 108.491s`（`-0.93%`）。根因已精确确认：`FactorInputWindow._verify()` 每块及发布前重复执行 `LOCK TABLE` + 6 条全历史 `to_jsonb` SHA256 哈希校验（Small 14 次 `3.319s` / Medium 16 次 `11.854s`），100% 抵消读取收益并推高 SQL 执行耗时 `+45.8%–82.9%` 与 PG CPU `+26.0%–31.4%`。**当前实现不建议生产启用**。
   - **第三层（PG17 临时磁盘溢写核心发现）**：12/12 `deadlocks=0`、`conflicts=0`、缓冲命中 `>99.998%`，但 Medium 单轮在 `work_mem=4MB` 下产生 **`1,849` 个临时文件 / `6.30 GiB` 临时磁盘溢写**（ON `1,867` 个 / `6.80 GiB`），且与 `candidate.lookup` 耗时（`16.86–17.05s`，占全任务 SQL 耗时 64.5%）呈 1:1 强正相关。
   - **等价与安全**：12/12 金融输出与 F04/F03/F02 **100% 字节一致**，12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM。详见 [FACTOR-05 验收记录](acceptance/BIZ_PERF_FACTOR_05_INPUT_REUSE.md#factor05-input-reuse-01-result)。
5. **当前 TOP5 瓶颈与下一阶段 FACTOR-06 建议（当前未启动）**：
   - 基于当前最优稳定基线（Medium ~`106.7–109.5s`）：#1 `trend.total`（`20.8s`）、#2 跨阶段 `candidate.lookup` + `store`（`16.9s + 7.3s = 24.1s` 嵌套，伴随 **6.30 GiB PG17 临时溢写**）、#3 `opportunity.total`（`18.4s`）、#4 `engine.factors.compute`（`15.2s`）、#5 `read.factors.*`（`14.2s`，复用可降 `-83%` 但被 `_verify()` 抵消）。
   - 强烈建议独立审阅后在 **FACTOR-06** 优先进入 **数据库查询、`candidate.lookup` 与 `6.30 GiB` 临时溢写专项诊断优化**（先在隔离 PG17 采集只读 `EXPLAIN (ANALYZE, BUFFERS)`），并同步评估轻量替代 `_verify()` 及 `trend.total` 剖析。
6. **技术环境与资源现场**：
   - Python 3.12 + PostgreSQL 17（Docker 隔离实验，严禁 Windows 宿主机安装业务依赖）；前端 Vue 3 + TypeScript + Vite；测试优先使用 Docker 与 GitHub Actions。
   - 当前 Docker 现场：运行中容器 `0`，总保留 `109` 容器 / `27` 卷（历史资源零删除，`factor02-active.lock` 已释放）。统一入口：`python -B -m scripts.factor02_runner smoke|baseline|factor03-compare|factor04-compare|factor05-compare`（见 [环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)）。
   - 剩余未确认项：固定性能镜像跨电脑完整构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`；生产库、TuShare、百万行级实测与对外部署均未获权。

`FACTOR05_LOCAL_READ_PASS_E2E_NOT_MET`、`PERFORMANCE_OPEN`、`FACTOR-06=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false`。
