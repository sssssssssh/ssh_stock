# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor06-pg-query-optimization-01-current) 和 [任务索引](tasks/README.md#factor06-pg-query-optimization-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段演进一览（生产默认开关当前全部仍为 `False`）**：
   - **FACTOR-02**（9/9 正式基线 Wave `181fb70d`）：独立验收通过；Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03**（重复源码检查优化 Wave `e07b67ff`）：12/12 配对达标；Small `110.773s → 46.571s`（`-57.96%`）、Medium `225.002s → 152.603s`（`-32.18%`）。
   - **FACTOR-04**（因子引擎 CPU 优化 Wave `099b90ad`）：12/12 配对达标；Small `47.587s → 31.971s`（`-32.81%`，较 F02 累计 `-71.68%`）、Medium `154.401s → 106.687s`（`-30.90%`，较 F02 累计 `-54.37%`），`engine.factors.compute` 降 `-77.55% / -78.65%`。
   - **FACTOR-05**（因子输入复用 Wave `1afa2889`）：12/12 `LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`（`read.factors.*` 降 `-77.7% / -83.2%`，被 `_verify()` 全历史 SHA256 校验抵消；首次暴露 PG17 `6.30 GiB` 临时溢写，保持关闭）。
   - **FACTOR-06（本轮最新）**：子任务 [BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01](tasks/BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01.md) 完成 P0 归因、`work_mem` 矩阵、`V11` SQL 优化及 12/12 单变量配对验证，定级 **`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`**，现停止等待 ChatGPT 独立审阅，切勿擅自开启生产开关或启动 FACTOR-07。
3. **FACTOR-06 代码与工程质量基线**：
   - 业务代码提交 SHA：**`7c91221680f50ba153c8c80235b934bc5041facd`**（仅改 3 个 `backend/` 文件：`config.py` 新增默认 `False` 开关 `publication_candidate_lookup_optimization_enabled`、`calculation_policy.py` 新增向后兼容 `EXECUTION_SCHEMA_V3` 持久化、`data_publication.py` 门控接入 `V11` SQL；`config/`、`migrations/` 零改动）。
   - 正式执行代码 SHA：**`afcc2fcfc3ac3bdbc545c0d3744f7f4c1f478129`**（仅在 `scripts/factor02_runtime_contract.py` 修复 1,787 文件 WSL2 9p 启动校验 30s 超时，业务零改动；合同接续 `v24` / `AST v14`（9 模块 210 函数，0 删除）/ `r1 v7`，历史合同原字节不变）。
   - 两次代码提交四条 GitHub Actions CI 全部 **`attempt 1 SUCCESS`**：`afcc2fcf` Main `48599422471`（**`9300 passed, 1 skipped, 0 failed`**，覆盖率恢复至 **`90.03%`**，Ruff / Docker / 前端全绿）、A4-1 `48599422465`、A4-2 `48599423285`、Publication `48599423869`。
4. **FACTOR-06 12/12 正式单变量实测结果（Wave `540fecc3-cc8d-4f96-a65a-6f7d9c383820`，固定 `source_verify=ON` + `factor_cpu=ON` + `factor_input_reuse=OFF` + `work_mem=4MB`，仅切换 `publication_candidate_lookup_optimization_enabled`）**：
   - **PG17 临时溢写消除（大幅 PASS）**：Small `90 / 255.80 MiB → 2 / 6.43 MiB`（**`-97.78% / -97.49%`**）；Medium `1,377 / 4,761.18 MiB → 3 / 17.25 MiB`（**`-99.78% / -99.64%`**，6/6 配对彻底消除），Medium `tup_fetched` 降 **`-61.29%`**、`tup_returned` 降 **`-48.15%`**。
   - **分阶段 `candidate.lookup` 与未达 E2E 门禁精确机理**：按 `row_key` 序写入的 `trade_status.total` 与 `trend.total` lookup 分别降 **`-78.11%`**（`2.970s → 0.650s`）与 **`-82.71%`**（`4.128s → 0.714s`）；但 `V11` 分列范围条件导致 PG17 B-tree 上界 `row_key <= K` 退化为 `Filter`，使块内按 `(ts_code, trade_date)` 写入的 `factor.total`（`6.006s → 10.099s`）与 `opportunity.total`（`0.269s → 2.251s`）出现每块锯齿抵消 `-5.73s` 收益。汇总 Medium `candidate.lookup` `+1.23%`、Small/Medium E2E `-0.15% / -0.09%`（零 >3% 回退、零内存增长），**当前不建议生产启用**。
   - **等价与安全**：12/12 金融输出与 F02/F03/F04/F05 **100% 字节一致**，12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM。详见 [FACTOR-06 验收记录](acceptance/BIZ_PERF_FACTOR_06_PG_QUERY_OPTIMIZATION.md#factor06-pg-query-optimization-01-result)。
5. **当前 TOP5 瓶颈与下一阶段 FACTOR-07 建议（当前未启动）**：
   - Medium 最优稳定基线（`~107.7s`）：#1 `trend.total`（`21.2s`，ON 降至 `17.7s`）、#2 `opportunity.total`（`18.8s`）、#3 `read.factors.*`（`15.1s`）、#4 `engine.factors.compute`（`15.0s`）、#5 跨阶段 `candidate.lookup`（`13.8s`）+ `candidate.store`（`7.5s`）。
   - 强烈建议独立审阅后在 **FACTOR-07** 第一步将 `_lookup_batch()` `V11` 分列不等式改为 PostgreSQL 原生组合 `RowCompareExpr` `(c.table_name, c.row_key) >= (:table_name, K) AND (c.table_name, c.row_key) <= (:table_name, K)`，补齐 B-tree 上界停止键，预计将 Medium `candidate.lookup` 压至 `~1.8s`（`-87%`）并解锁 Medium E2E `-11%`–`-12%` 收益；随后再推进 `trend.total`/`opportunity.total` 与轻量 `_verify()`。
6. **技术环境与资源现场**：
   - Python 3.12 + PostgreSQL 17（Docker 隔离实验，严禁 Windows 宿主机安装业务依赖）；前端 Vue 3 + TypeScript + Vite；测试优先使用 Docker 与 GitHub Actions。
   - 当前 Docker 现场：运行中容器 `0`，总保留 `128` 容器 / `31` 卷 / `5` 原镜像（历史资源零删除，`factor02-active.lock` 已释放）。统一入口：`python -B -m scripts.factor02_runner smoke|baseline|factor03-compare|factor04-compare|factor05-compare|factor06-compare`（见 [环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)）。
   - 剩余未确认项：固定性能镜像跨电脑完整构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`；生产库、TuShare、百万行级实测与对外部署均未获权。

`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`、`PERFORMANCE_OPEN`、`FACTOR-07=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false`。
