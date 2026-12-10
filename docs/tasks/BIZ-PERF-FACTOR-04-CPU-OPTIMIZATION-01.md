# BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01：遗留安全与持久化加固、因子引擎 CPU 优化单变量 12 轮配对验证

承接 FACTOR-03 重复源码检查优化（Wave `e07b67ff-7994-48cc-9ba0-affd3f60f889`，代码 SHA `256963ce`，文档 SHA `7319e518`）。负责人下达本任务即执行意图（`OWNER_COMMAND = EXECUTION_INTENT`），正式执行 **FACTOR-04** 专项任务：先补齐上一轮独立审阅指出的三项遗留问题，再严格以单变量 OFF/ON 配对实验验证仓库既有因子引擎 CPU 优化开关 `factor_cpu_optimization_enabled`。

本轮严格遵守边界：不修改因子数学公式、选股条件、权重、数据库结构（`migrations/`）、策略配置（`config/`）、依赖锁或 CI 工作流；不将 `factor_input_reuse_enabled` / `raw_preflight_batch_enabled` 等其他开关混入本轮实验；生产默认开关全部保持 `False` 未改。

## 1. 第一部分：FACTOR-03 三项遗留问题整改结果

### 1.1 源码完整性验证并发安全边界（B1 — 确定性复现并加固）

- **文件**：`backend/app/services/calculation_policy.py`
- **确定性复现（RED）**：针对全部 7 类场景编写确定性测试（`tests/unit/test_factor04_policy_persistence_and_concurrency.py`），修复前复现出 3 项边界缺口：（1）扫描后父目录被替换为符号链接；（2）扫描后目录被重命名或替换；（3）扫描与读取之间目录内新增源码文件。
- **最小安全加固**：
  1. `_scandir_collect()` 在 POSIX/Linux 上使用 `O_RDONLY | O_DIRECTORY | O_NOFOLLOW` + `dir_fd` 安全打开并 `fstat` 校验目录身份，记录每个遍历目录的 `(st_dev, st_ino)` 与 `frozenset(entries)` 快照；
  2. `_read_regular_file_checked()` 扩展 `_file_identity()` 纳入 `st_ctime_ns`，并在读取后复核路径 `lstat` 与已打开句柄 `fstat` 的 `(st_dev, st_ino)` 一致性（捕获读取期间原子替换）；
  3. `_collect_source_files_optimized()` 在并行读取完成后执行 `_verify_directories_unchanged()`，逐目录验证非符号链接、`(st_dev, st_ino)` 与目录项集合未变，任一漂移立即抛出 `PolicyChanged("SOURCE_UNAVAILABLE")`；零缓存、零 mtime/大小捷径。
- **验证（GREEN）**：8/8 确定性场景测试通过（Windows 本地连跑 5 次全绿；Linux Main CI `48473730351` 真实 OS 符号链接、`O_NOFOLLOW|O_DIRECTORY` 与原子替换全通过）。

### 1.2 ExecutionPolicy 优化开关持久化与历史兼容（B2 — 确定性复现并修复）

- **文件**：`backend/app/services/calculation_policy.py`
- **根因（RED）**：此前 `source_verify_optimization_enabled` 仅保存在内存字段 `self._source_verify_optimized`，未持久化到 `job_metadata["calculation_execution"]`，导致 Worker 重启后切换 OFF↔ON 配置可错误接续原任务。
- **向后兼容最小实现（无数据库结构变更或迁移）**：
  1. 定义 `EXECUTION_SCHEMA_V1 = "biz-perf-01.execution.v1"` 与 `EXECUTION_SCHEMA_V2 = "biz-perf-01.execution.v2"`；
  2. 新任务冻结为 `v2`，保留 `flags`（3 项业务计算开关，保持既有 R1/PG17 快照兼容）并显式持久化布尔字段 `"source_verify_optimization_enabled"`；
  3. 严格区分新旧版本：重启接续时 `v2` 必须存在且类型严格为 `bool` 且与当前配置一致（拒绝 OFF↔ON 误接续、缺失字段或非布尔值）；历史 `v1` 仅允许在 `OFF` 配置下原样接续且**保持原 `v1` 元数据逐字不变**（绝不静默升级或补造默认键），`v1` 遇 `ON` 或非法携带该键时直接以 `JOB_FROZEN_IDENTITY_MISMATCH` 拒绝。
- **验证（GREEN）**：8/8 持久化与恢复/历史兼容测试全通过，既有 PG17 连续性测试零回归。

### 1.3 FACTOR-03 首次 Main CI（`48333405236` attempt 1）失败原因调查（B3 — 原始产物实证）

- **查证证据**：直接调取并比对 GitHub Actions 原始产物 `a42331-safe-ci-...-48333405236-1.zip`（Artifact `16303359777`）、`a42331-safe-errors-...-48333405236-1.zip`（Artifact `16305600838`）与 `attempt 2` JUnit 报告（Artifact `16313536782`）。
- **准确结论（CONFIRMED）**：
  - 失败用例：`tests.unit.test_perf03_lnx_offline_supervisor::test_repair03_pending_phase_link_window_preserves_original_assertions_95bbb6a1dfbaa15d`（`phase="call"`，`error_type="TimeoutExpired"`，耗时 `0.720s` vs `attempt 2` `0.469s`）。
  - 原因：该历史离线监督器测试对 6 个真实 Python 子进程循环执行 `child.wait(timeout=.5)`（`tests/unit/test_perf03_lnx_offline_supervisor.py:693`）；`attempt 1` 时 GitHub 托管 Runner 出现瞬态 CPU 竞争，全部 4 组 6 子进程参数化用例均变慢 `+14%`–`+62%`，单个子进程冷启动跨过 `0.5s` 阈值触发 `subprocess.TimeoutExpired`，与业务代码、FACTOR-03/04 优化无关。
  - **处理**：遵守任务书禁止放宽断言或随意加长超时的要求，不修改测试代码，结论归档于外置 `CI_FAILURE_ANALYSIS.md`。

## 2. 第二部分：`factor_cpu_optimization_enabled` 源码审计与 `factor04-compare` 适配

1. **源码路径核实（确认为有效开关，非空壳）**：`backend/app/core/config.py:46` 定义默认 `False` → `calculation_policy.py` 冻结并校验 → `backend/app/services/factors/service.py:45,71` 读取后传入 `backend/app/services/factors/engine.py::calculate_stock_factors(optimize_cpu=...)`，控制两处核心热循环：
   - **优化点 1（`engine.py:276–279` `max_drawdown60`）**：OFF 逐窗口构造 `pd.Series`（`raw=False`），ON 改为零拷贝 `np.ndarray`（`raw=True`）+ `np.maximum.accumulate` 向量化计算；
   - **优化点 2（`engine.py:108–117` `_assign_eligibility`）**：OFF 逐行 `df.apply(..., axis=1)` 调用 `is_stock_active_on()`，ON 改为 pandas 向量化布尔掩码。
   - 股票隔离 100% 保持（`groupby("ts_code")` + 逐行上市/退市日比较），原有 `tests/unit/test_business_factor_cpu.py` 已覆盖 `check_exact=True` 等价验证。
2. **最小 `factor04-compare` 实验模式与一次运行期竞态修复**：
   - 在既有统一执行链路新增 `factor04-compare` 模式（`Small` 3 OFF + 3 ON，`Medium` 3 OFF + 3 ON，交替顺序；仅切换 `factor_cpu_optimization_enabled`，固定 `source_verify_optimization_enabled=true`，其余 5 项业务/诊断开关固定 `false`）。
   - 修复实验首个试运行 Wave `e7a7dd09` Arm 1 暴露的真实退出时序竞态（`scripts/factor02_supervisor.py::observe_loop()`：App 已正常退出 `ExitCode=0 / OOMKilled=false` 瞬间，容器停止向并发中的 `docker exec df` 发送 `SIGKILL` 返回 `137` 且 `stderr_bytes=0`）：新增严格限定的退出验证分支（仅限 APP 容器固定探针、`return_code==137`、`stderr_bytes==0` 且 `executor_finished()==True` 时进入既有完整 `EXIT_REQUIRES_VERIFICATION` 终态/PG/清理检查，不豁免 OOM 或其他故障；+8 项单元测试）。
   - 合同接续至 [v21 来源合同](../acceptance/factor02_measurement_sources_v21.json)、[AST v11 合同](../acceptance/factor02_safety_ast_contract_v11.json)（9 模块 208 受保护函数，0 删除）与 [R1 业务来源 v6](../acceptance/r1_current_business_sources_v6.json)，全部历史合同（`v1`–`v20`、`AST v1`–`v10`、`r1 v2`–`v5`）原字节不变。

## 3. 候选代码提交与 4/4 GitHub Actions CI

- **最终候选代码执行 SHA**：`23dcf985b1054ed1d402710d4c6905d2df45d3d2`（同任务前置提交 `b1e7a18d` → `15768574` → `23dcf985`；相比冻结业务 `4f78d020` 仅 3 个 `backend/` 文件有变更，`engine.py`、`data_publication.py`、`config/`、`migrations/` 零改动）。
- **四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`**：
  - Main CI：[48473730351](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730351)（`attempt 1 SUCCESS`，`test` 作业直接核验 **`9216 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**，Ruff 全绿，`test 63/63`、`lookup-diagnosis 18/18`、`workflow-contracts 10/10`、`dependency-audit 10/10`、`ci-opt-01-ci 5/5`）。
  - A4-1：[48473730394](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730394)（`attempt 1 SUCCESS`）。
  - A4-2：[48473730410](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730410)（`attempt 1 SUCCESS`）。
  - Publication V1.3：[48473730423](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730423)（`attempt 1 SUCCESS`）。

## 4. 12 轮正式单变量 OFF/ON 配对实验与验收结论

在洁净候选 SHA `23dcf985b1054ed1d402710d4c6905d2df45d3d2` 上执行正式 `factor02_runner factor04-compare`，分配唯一正式 Wave **`099b90ad-d09f-444b-87d9-4728cea79f41`**（总耗时 `1941.546s / 28800s`，VHDX `+0.500 GiB / 8 GiB`，证据 `6.91 MiB / 256 MiB`），**完整达成 12/12 `COMPLETE`**（此前两轮中止/延期 Wave `e7a7dd09`、`39af9e10` 已封闭保留，严禁混入本轮正式统计）：

| 验收指标（3 轮中位数） | Small (OFF → ON) | Medium (OFF → ON) | 结论 |
|---|---:|---:|---|
| **因子引擎 `engine.factors.compute`** | **`20.061s → 4.503s` (-77.55%, 4.46×)** | **`69.075s → 14.746s` (-78.65%, 4.68×)** | **PASS** |
| **因子总阶段 `factor.total`** | `30.093s → 14.611s` (**-51.45%**) | `94.482s → 47.193s` (**-50.05%**) | **PASS** |
| **业务端到端耗时 `wall_seconds`** | **`47.587s → 31.971s` (-32.81%)** | **`154.401s → 106.687s` (-30.90%)** | **PASS** |
| App 进程 CPU / 内存峰值 | `-42.80%` / `+0.73%` (`227.3→229.0 MiB`) | `-42.79%` / `-0.04%` (`371.1→370.9 MiB`) | **PASS（零内存膨胀）** |
| 金融输出等价性（组内 + vs F03 + vs F02） | 6/6 全部 10 张业务表 100% 字节一致 | 6/6 全部 10 张业务表 100% 字节一致 | **PASS** |
| 业务 SQL / 读写行数 / 候选零错零泄漏 | `5,998` SQL / `636,232` 读 / `4,784` 写 | `8,900` SQL / `2,299,707` 读 / `38,912` 写 | **PASS（100% 一致）** |
| 退出安全（排空/删库/Lease/OOM/pending） | 6/6 全确认（0 OOM / 0 pending） | 6/6 全确认（0 OOM / 0 pending） | **PASS** |

- **重要次生观测（数据库突发争用）**：Medium ON 中因 15 个因子块 CPU 计算大幅加快，块间 PG17 查询更密集，跨阶段嵌套 `candidate.lookup` 上升 `+7.28s`（`9.403s → 16.678s`，调用次数同为 `696` 次），`sql_execute_wall_seconds` 上升 `+7.00s`，PG CPU 增量上升 `+5.93s`；即使吸收该回弹，Medium 净端到端耗时仍显著降低 `-47.71s`（`-30.90%`）。
- **最终状态**：**`FACTOR04_CPU_OPTIMIZATION_REVIEW_READY`**（生产默认开关全部保持 `False`，停止等待 ChatGPT 独立审阅）。详细对照、6 组配对明细、TOP5 新瓶颈与 FACTOR-05 建议见 [FACTOR-04 验收记录](../acceptance/BIZ_PERF_FACTOR_04_CPU_OPTIMIZATION.md#factor04-cpu-optimization-01-result)。
- **门禁与边界**：本轮不启动 FACTOR-05 或百万行级实验；长期百万行 / 1-3-12 月配对 -30% 目标保持 `PERFORMANCE_OPEN`；`FACTOR-05=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false` 保持。全套 11 份外置交付物归档于仓库同级独立外置证据目录 `BIZ_PERF_FACTOR_04_CPU_OPTIMIZATION_01/`。
