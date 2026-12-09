# BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01：重复源码检查性能归因、安全优化与 12 轮配对验证

承接已通过 ChatGPT 独立审阅（`FACTOR02_BASELINE_INDEPENDENT_REVIEW_PASS`）的 FACTOR-02 9/9 正式性能基线（Wave `181fb70d-be64-48e5-9a25-e10b91305125`，代码 SHA `a77541ea`，文档 SHA `92a45c99`）。负责人下达本任务即执行意图（`OWNER_COMMAND = EXECUTION_INTENT`），正式进入 **FACTOR-03** 业务性能优化阶段。本轮严格不修改因子数学公式、选股规则、候选算法、数据库结构（`migrations/`）、策略配置（`config/`）、依赖锁或 CI 工作流，不开启既有 6 项性能优化开关，默认保持 `source_verify_optimization_enabled = False`（opt-in 待独立审阅）。

## 1. 上轮遗留排空截止时间边界修复（P0）

- **文件**：`scripts/factor02_supervisor.py::LiveObservation._drain_database_sessions()`
- **修复**：查询前检查剩余预算；将 `DOCKER_DEADLINE` ContextVar 严格绑定为 `min(started + 10s, deadline - 40s, outer_deadline)` 并在 `finally` 中恢复原值；每次查询返回后与第二次零会话确认前均重新校验截止时间，超时绝不返回 `CONFIRMED`；保留 `factor02_docker_diagnostic` 原始诊断失败原因；继续严禁忽略 `autovacuum worker`、严禁 `DROP DATABASE FORCE`、不延长 10s 上限。
- **验证**：`tests/unit/test_factor02_cleanup_session_drain.py` 新增 5 项边界回归，修复前 RED **5 failed** → 修复后 GREEN **20/20 passed**。

## 2. 源码检查性能归因结论（CONFIRMED）

通过 Windows 宿主机对照与 1 个独立隔离 App 容器（`f03-source-verify-attribution-01`，固定 App 镜像 `sha256:449a25e2...`，2 CPU / 4 GiB，`--network none`，`--read-only`，UID/GID 10001，无 PG，退出 0 停止保留）微基准，随后在 12 轮真实 PG17 + App 配对实验中以进程内低开销指标 100% 实测证实：

1. **前置 63–74s 归因（CONFIRMED）**：99.9%+ 来自 `FactorService.recalc()` 每块 1 次的 `policy.verify_source()` → `runtime_source()` 调用。单个根任务共调用 `runtime_source()` **15 次**（Small：`1` 次 `ExecutionPolicy.freeze` + `13` 次 `FactorService.recalc` + `1` 次 `data_publication.py`）或 **17 次**（Medium：`1 + 15 + 1`），每次全量遍历 445 个目录项、读取 **379 个** `.py`/`.yaml` 文件（`2,824,108` 字节）。
2. **三项根因拆解（Live Small OFF `runtime_source` 中位 `72.293s`）**：
   - **`git status --porcelain --untracked-files=all` 2s 硬超时（CONFIRMED，#1A）**：`30.061s`（41.6%）。在 WSL2 9P 绑定挂载下无上限需 `9.540s`（70,617B 输出），100% 触发 2s 超时并丢弃结果（`worktree = UNAVAILABLE`），每任务空耗 30–34s。
   - **目录扫描 `Path.rglob("*") + is_symlink() + is_file()`（CONFIRMED，#1B）**：`26.035s`（36.0%），因大量串行 9P `stat`/`lstat` 往返导致。
   - **串行小文件读取 `read_bytes()`（CONFIRMED，#2）**：`15.306s`（21.2%）。
   - **排除项（REJECTED）**：`SHA256 + 摘要` 仅 `0.380s`（0.5%），`git rev-parse` + `git.detect` 仅 `0.455s`（0.6%）。
3. **跨环境放大（CONFIRMED）**：同一 379 文件在 Windows 宿主机单次仅 `0.141s`，在 Docker WSL2 9P 挂载下放大至 `~4.82s`（约 34×）。

## 3. 最小安全优化与合同接续（仅变更 3 个 `backend/` 文件）

1. **`backend/app/core/config.py`**：新增默认关闭的 `source_verify_optimization_enabled: bool = False`。
2. **`backend/app/services/calculation_policy.py`**：
   - 新增固定标签、零敏感信息、故障隔离的 `SourceVerifyMetrics`（经 `active_source_metrics` ContextVar 采集，不修改 `job_run.job_metadata["calculation_execution"]` 或 `source_diagnostics` 结构，保持 R1 快照合同 100% 兼容）。
   - **方向 A（文件系统安全加速）**：在 `ON` 模式下以单遍递归 `os.scandir()`（逐目录/逐文件严格拒绝符号链接）+ 有界 `ThreadPoolExecutor(max_workers=8)` 并行只读打开（`O_NOFOLLOW` + `fstat` 并发修改检测）+ 串行 SHA256 计算替代 `rglob` 串行读；**零缓存、零 mtime/文件大小捷径**，`source_sha256` 100% 字节等价。
   - **方向 B（Git 审计与内容校验边界分层）**：在 Worker 启动、`ExecutionPolicy.freeze()` 与 `Publication`（`data_publication.py` 保持 0 改动，完整维持 R6 合同）继续保留实时 Git 审计（`refresh_git=True`）；在 `FactorService.recalc()` 单块内部（`refresh_git=False`）执行全字节 SHA256 内容校验并跳过冗余 Git 子进程，诚实记录 `commit_sha=None, worktree="UNAVAILABLE"`，绝不复填过期 `HEAD`。
   - 保留 `PolicyChanged` 粘性失败、运行中开关漂移检测（`OPTIMIZATION_FLAGS_CHANGED`）及全部原有安全不变量。
3. **`backend/app/services/factors/service.py`**：仅 1 行调用点标注 `policy.verify_source(caller="factor_recalc", refresh_git=False)`。
4. **最小配对实验适配与合同接续**：
   - 在现有 `factor02_runner` / `wave_launcher` / `supervisor` / `runtime_contract` / `measurement` 链路新增 `factor03-compare` 模式（复用全部 PG17、Lease、ResourceGuard、排空清理与输出等价机制；保留 `smoke`、`baseline` 与冻结业务 SHA `4f78d020` 原样不变）。
   - 合同接续 [v19 来源合同](../acceptance/factor02_measurement_sources_v19.json)、[AST v9 合同](../acceptance/factor02_safety_ast_contract_v9.json)（9 模块 208 受保护函数，0 删除）与 [R1 业务来源 v5](../acceptance/r1_current_business_sources_v5.json)，全部历史合同（`v1`–`v18`、`AST v1`–`v8`、`r1 v2`–`v4`）原字节不变。

## 4. 候选代码提交与 4/4 GitHub Actions CI

- **候选代码 SHA**：`256963ce3a0d0c6fca2193c1330898e2a7190a89`（初始提交 `598ca87b` 后在 `256963ce` 撤回 `data_publication.py` 非必要 1 行标注以严格满足 R6 零差异合同）。
- **新增测试**：`tests/unit/test_factor03_source_verify_optimization.py`（25 passed，覆盖第 8 节摘要等价、内容/YAML/增删改名/等长/恢复 mtime/符号链接/并发修改/任务身份/粘性失败全矩阵）与 `tests/unit/test_factor03_compare_mode.py`（7 passed）。
- **四条 CI 全部 SUCCESS**：
  - Main CI：[48333405236](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405236)（`attempt 2 SUCCESS`，直接核验日志 **`9157 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.06%`**，Ruff 与前端测试全绿；`attempt 1` 仅 1 项无关的 0.5s `subprocess.Popen.wait` 抖动）。
  - A4-1：[48333405403](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405403)（`attempt 1 SUCCESS`）。
  - A4-2：[48333405447](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405447)（`attempt 1 SUCCESS`）。
  - Publication V1.3：[48333405519](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405519)（`attempt 1 SUCCESS`）。

## 5. 12 轮正式 OFF/ON 配对实验与验收结论

在洁净候选 SHA `256963ce3a0d0c6fca2193c1330898e2a7190a89` 上单次执行 `factor02_runner factor03-compare`，分配唯一 Wave **`e07b67ff-7994-48cc-9ba0-affd3f60f889`**（总耗时 `2514.125s / 28800s`，VHDX 增长 `+0.500 GiB / 8 GiB`，证据 `7.06 MiB / 256 MiB`），**12/12 全部 COMPLETE**：

| 验收指标 | 本轮目标 | Small (OFF → ON) | Medium (OFF → ON) | 结论 |
|---|---:|---:|---:|---|
| 源码检查 `verify_source` 中位 | ≥ -50% | `67.407s → 4.971s` (**-92.63%**) | `76.946s → 5.376s` (**-93.01%**) | **PASS** |
| 源码检查 `runtime_source` 中位 | ≥ -50% | `72.293s → 7.202s` (**-90.04%**) | `81.850s → 7.617s` (**-90.69%**) | **PASS** |
| 因子读取前置区间中位 | — | `62.716s → 2.762s` (**-95.60%**) | `72.091s → 3.135s` (**-95.65%**) | **PASS** |
| **业务端到端耗时中位** | Small ≥ -20% / Medium ≥ -10% | **`110.773s → 46.571s` (-57.96%)** | **`225.002s → 152.603s` (-32.18%)** | **PASS** |
| 金融输出等价性（OFF vs ON & vs F02 `181fb70d`） | 100% PASS | 6/6 完全字节一致 | 6/6 完全字节一致 | **PASS** |
| 业务与任务控制 SQL 次数 | 0 无关变化 | `6,770 == 6,770` | `10,585 == 10,585` | **PASS** |
| 退出安全（清理/排空/Lease/OOM/pending） | 12/12 CONFIRMED | 6/6 全确认 | 6/6 全确认 | **PASS** |

- **最终状态**：**`FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY`**（`source_verify_optimization_enabled` 默认仍为 `False`，待 ChatGPT 独立审阅决策后续是否转正）。
- **优化后新头号瓶颈**：因子引擎计算 `engine.factors.compute`（Medium ON **`69.020s / 45.23%`**），其次 `trend.total`（`20.378s / 13.35%`）、`opportunity.total` & `candidate.lookup/store`（`18.175s / 16.345s`，超线性增长）、`read.factors.*`（`13.793s / 9.04%`）。详细对照表与 TOP5 分析见[FACTOR-03 验收记录](../acceptance/BIZ_PERF_FACTOR_03_SOURCE_VERIFY.md)。
- **门禁与边界**：本轮停止等待 ChatGPT 独立审阅，不自动启动 FACTOR-04 或百万行级实验；长期百万行 / 1-3-12 月配对 -30% 目标保持 `PERFORMANCE_OPEN`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5 execution_authorized=false` 保持。全套外置证据与 `FINAL_RECEIPT.md` 保存在仓库同级独立外置证据目录 `BIZ_PERF_FACTOR_03_SOURCE_VERIFY_OPTIMIZATION_01/`。
