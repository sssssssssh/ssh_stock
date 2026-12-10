<a id="factor04-cpu-optimization-01-result"></a>

# FACTOR-04 因子引擎 CPU 优化正式单变量配对验收：FACTOR04_CPU_OPTIMIZATION_REVIEW_READY（Wave 099b90ad）

本验收记录对应任务 [BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01](../tasks/BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01.md)，承接 [FACTOR-03 重复源码检查优化验收记录](BIZ_PERF_FACTOR_03_SOURCE_VERIFY.md#factor03-source-verify-optimization-01-result) 与 [FACTOR-02 9/9 正式性能基线](BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-pass-9-of-9-result)（不覆盖或修改任何历史基线结果）。

- **候选代码执行 SHA**：`23dcf985b1054ed1d402710d4c6905d2df45d3d2`（相比冻结业务 `4f78d020` 仅 3 个 `backend/` 文件有改动：`config.py`、`calculation_policy.py`、`factors/service.py`；`engine.py`、`data_publication.py`、`config/`、`migrations/` 零改动）
- **单变量实验配置**：唯一自变量为 `factor_cpu_optimization_enabled`（`OFF=false` vs `ON=true`）；固定控制变量 `source_verify_optimization_enabled = true`（两组一致，承接 FACTOR-03 成果），`factor_input_reuse_enabled = false`、`raw_preflight_batch_enabled = false`、`ab_merge_read_enabled = false` 等其余开关全部固定 `false`
- **生产默认开关状态**：全部优化开关（含 `factor_cpu_optimization_enabled` 与 `source_verify_optimization_enabled`）继续保持 `False` 未改
- **合同版本**：[factor02.measurement-sources.v21](factor02_measurement_sources_v21.json)、[factor02.safety-ast.v11](factor02_safety_ast_contract_v11.json)（9 模块 208 函数，0 删除）、[r1.current-business-sources.v6](r1_current_business_sources_v6.json)；全部历史合同（`v1`–`v20`、`AST v1`–`v10`、`r1 v2`–`v5`）原字节不变
- **候选代码 4/4 GitHub Actions CI（全部 `attempt 1 SUCCESS`）**：Main [48473730351](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730351)（**`9216 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**，Ruff 全绿，`test 63/63`、`lookup-diagnosis 18/18`、`workflow-contracts 10/10`、`dependency-audit 10/10`、`ci-opt-01-ci 5/5`）、A4-1 [48473730394](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730394)、A4-2 [48473730410](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730410)、Publication V1.3 [48473730423](https://github.com/sssssssssh/ssh_stock/actions/runs/48473730423)
- **正式配对实验 Wave**：`099b90ad-d09f-444b-87d9-4728cea79f41`（`factor04-compare`，1 PG17 + 1 独占卷 + 12 串行 App，固定策略 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`，总耗时 `1941.546s / 28800s`，VHDX 增长 `+0.500 GiB / 8 GiB`，证据 `6.91 MiB / 256 MiB`）
- **同轮前置非正式 Wave 透明记录（均已封闭保留，严禁混入 12/12 正式统计）**：
  - `e7a7dd09-c030-4563-b716-028a09fbd415`（SHA `15768574`，有效 0 样本）：Arm 1 业务 `SUCCESS/PUBLISHED`（`47.419s`、`ExitCode=0`），但容器退出向并发 `docker exec df` 发送 `SIGKILL 137`；最小修复后于 `23dcf985` 通过 4/4 CI。
  - `39af9e10-9c3f-4153-b729-fe3bf8403616`（SHA `23dcf985`，7/12 后安全延期）：Arm 8 因宿主机桌面应用占用内存导致可用内存短时低于 `10 GiB` 门禁（`9.495 GiB`）触发 `F02_RESOURCE_DEFERRED` 安全停止；释放宿主机桌面内存后启动全新正式 Wave `099b90ad` 达成完整 `12/12`。

## 1. FACTOR-03 三项遗留问题验收摘要

| 遗留项 | 是否复现 | 是否修改 | 验证结果 | 剩余风险 |
|---|---|---|---|---|
| **B1 源码验证并发安全边界（7 场景）** | 是（复现 3 项：父目录换软链、目录替换、扫描后新增文件） | 是（`O_DIRECTORY\|O_NOFOLLOW` `dir_fd` + 读后目录项/inode 复核 + `st_ctime_ns`/读后 `lstat`） | RED 3 fail → GREEN **8/8 PASS**（含 Linux CI 真实符号链接与原子替换）；9P 单次仅增 ~0.09s | 低：非特权 Windows 宿主机无内核 `dir_fd`，但生产/Docker 容器均为 Linux |
| **B2 ExecutionPolicy 开关持久化（6 场景）** | 是（复现 4 项：重启后 OFF↔ON 互串及未落盘） | 是（向后兼容 `v1`/`v2` 元数据区分，无 DB 迁移；`v2` 显式落盘 `source_verify_optimization_enabled`，`v1` 遇 OFF 原样保留、遇 ON 拒绝） | RED 4 fail → GREEN **8/8 PASS**；既有 PG17 连续性测试零回归 | 无（作用域内） |
| **B3 首次 Main CI (`48333405236` #1) 调查** | 原始 JUnit + 安全错误产物已取证确认 | 否（严禁放宽断言/超时） | 确认系无关历史测试 `test_perf03_lnx_offline_supervisor.py:693` 在 Runner CPU 抖动下命中 `child.wait(timeout=.5)` 报 `TimeoutExpired` | 低：托管 Runner 突发抖动下该历史测试仍可能触发 `TimeoutExpired` |

## 2. 单变量 OFF vs ON 12 轮完整性能对比（每规模 3 OFF + 3 ON，中位数口径）

> 嵌套说明：`factor.total` 包含 `read.factors.*`、`engine.factors.compute` 与块内源码校验/物化/候选读写；`candidate.lookup/store` 跨阶段重叠统计，不与 `opportunity.total` 或顶层阶段直接叠加。

| 指标（3 轮中位数） | Small OFF | Small ON | Small 变化率 | Medium OFF | Medium ON | Medium 变化率 |
|---|---:|---:|---:|---:|---:|---:|
| **业务端到端耗时 (`wall_seconds`)** | **47.587s** | **31.971s** | **-32.81%** | **154.401s** | **106.687s** | **-30.90%** |
| **因子引擎 (`engine.factors.compute`)** | **20.061s** | **4.503s** | **-77.55% (4.46×)** | **69.075s** | **14.746s** | **-78.65% (4.68×)** |
| **因子总阶段 (`factor.total`)** | **30.093s** | **14.611s** | **-51.45%** | **94.482s** | **47.193s** | **-50.05%** |
| 因子输入读取 (`read.factors.*`) | 4.269s | 4.037s | -5.43% | 14.310s | 14.021s | -2.02% |
| 趋势总阶段 (`trend.total`) | 5.075s | 5.051s | -0.48% | 20.478s | 20.421s | -0.28% |
| 机会总阶段 (`opportunity.total`) | 2.214s | 2.074s | -6.34% | 18.309s | 18.052s | -1.40% |
| 交易状态 (`trade_status.total`) | 1.475s | 1.483s | +0.55% | 7.548s | 7.680s | +1.75% |
| Publication 总阶段 (`publication.total`) | 2.761s | 2.872s | +3.99% | 4.230s | 4.185s | -1.05% |
| **跨阶段 `candidate.lookup`（嵌套，236 / 696 次）** | 0.846s | 1.374s | +62.30% (+0.53s) | **9.403s** | **16.678s** | **+77.37% (+7.28s)** |
| 跨阶段 `candidate.store`（嵌套） | 1.901s | 1.968s | +3.52% | 7.085s | 7.039s | -0.64% |
| `source.verify.total` / `source.runtime.total` | 6.198s / 8.529s | 6.218s / 8.529s | +0.3% / 0.0% | 6.732s / 9.049s | 7.045s / 9.370s | +4.6% / +3.6% |
| Git 审计次数 / 源码文件读取总次数 | 2 / 5,685 | 2 / 5,685 | 0.00% | 2 / 6,443 | 2 / 6,443 | 0.00% |
| **业务 SQL 次数** / 总 SQL（含心跳） | **5,998** / 6,778 | **5,998** / 6,770 | **0.00%** / -0.12% | **8,900** / 10,621 | **8,900** / 10,609 | **0.00%** / -0.11% |
| **SQL 总执行耗时 (`sql_execute_wall_seconds`)** | 3.589s | 4.165s | +16.04% (+0.58s) | **17.650s** | **24.649s** | **+39.66% (+7.00s)** |
| 数据读取总行数 / 数据写入总行数 | 636,232 / 4,784 | 636,232 / 4,784 | 0.00% | 2,299,707 / 38,912 | 2,299,707 / 38,912 | 0.00% |
| **App 进程 CPU / 容器 CPU** | **37.670s / 53.354s** | **21.547s / 37.076s** | **-42.80% / -30.51%** | **127.867s / 149.438s** | **73.158s / 94.362s** | **-42.79% / -36.86%** |
| **App 内存峰值 / RSS 峰值** | 227.31 / 262.87 MiB | 228.96 / 265.75 MiB | +0.73% / +1.10% | **371.06 / 408.07 MiB** | **370.93 / 407.77 MiB** | **-0.04% / -0.07%** |
| **PG 单轮 CPU 增量 / 内存峰值** | 8.29s / 471.59 MiB | 8.53s / 467.91 MiB | +2.91% / -0.78% | **32.57s / 1218.54 MiB** | **38.50s / 1218.54 MiB** | **+18.22% / 0.00%** |

## 3. 全部 6 组独立配对明细（交替顺序，无顺序偏差）

| 规模 | Pair | 固定交替顺序 | OFF Wall | ON Wall | E2E 降低 | OFF 引擎 | ON 引擎 | 引擎降低 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Small | 1 | Arm 1 (OFF) → Arm 2 (ON) | 47.883s | 32.578s | **-31.96%** | 20.061s | 4.503s | **-77.55%** |
| Small | 2 | Arm 3 (ON) → Arm 4 (OFF) | 47.587s | 31.971s | **-32.81%** | 20.308s | 4.571s | **-77.49%** |
| Small | 3 | Arm 5 (OFF) → Arm 6 (ON) | 46.906s | 31.661s | **-32.50%** | 19.598s | 4.380s | **-77.65%** |
| Medium | 1 | Arm 7 (ON) → Arm 8 (OFF) | 154.269s | 107.145s | **-30.55%** | 69.075s | 14.429s | **-79.11%** |
| Medium | 2 | Arm 9 (OFF) → Arm 10 (ON) | 154.401s | 106.687s | **-30.90%** | 68.199s | 15.029s | **-77.96%** |
| Medium | 3 | Arm 11 (ON) → Arm 12 (OFF) | 154.808s | 106.619s | **-31.13%** | 69.489s | 14.746s | **-78.78%** |

**累计演进对比 FACTOR-02 9/9 正式基线（Wave `181fb70d`）**：Small `112.902s → 46.571s → 31.971s`（累计 **-71.68%**）；Medium `233.793s → 152.603s → 106.687s`（累计 **-54.37%**）。

## 4. 金融业务正确性、运行安全与数据库突发争用观测

- **金融输出 100% 等价（PASS）**：Small（Arms 1–6）与 Medium（Arms 7–12）各自的 `dataset_sha256`、`raw_snapshot`、`raw_daily_rows`、`windows`、全部 10 张业务表摘要（`tables`）、`root_row_counts`、`financial_identity` 在 **Wave 内部 OFF vs ON**、**对比 FACTOR-03 `e07b67ff`** 及 **对比 FACTOR-02 `181fb70d`** 均 **100% 字节一致**；12/12 `candidate_source_mismatches == 0`、`independent_rr_readers_no_candidate_leak == True`；业务 SQL 次数、数据读写行数 100% 相同。
- **12/12 安全退出与资源合规（PASS）**：12/12 `JOB=SUCCESS`、`PUBLICATION=PUBLISHED`、`COMMIT=CONFIRMED`、`LEASE_REVOCATION=CONFIRMED`、`DATABASE_CLEANUP=CONFIRMED_OWNED_DATABASE_ABSENT`、`session_drain=CONFIRMED`（全部 2 次轮询）、`ExitCode=0`、0 `.pending`、0 OOM；退出后运行中容器 0、运行锁释放、总保留 96 容器 / 26 卷（历史 73 容器 / 23 卷零删除）。
- **次生观测（PG17 突发查询争用）**：Medium ON 因 15 个因子块 CPU 耗时从 ~4.6s/块压缩至 ~0.98s/块，块间连续数据库查询/写入压力加大，使 `factor.total - engine - read`（`+7.33s`）、跨阶段 `candidate.lookup`（`9.403s → 16.678s`, `+7.28s`，调用次数同为 `696` 次）与 `sql_execute_wall_seconds`（`+7.00s`）同步抬升，PG CPU 增量升 `+5.93s`；但净端到端耗时仍大幅缩短 `-47.71s`（`-30.90%`），且无内存膨胀。

## 5. 优化后新 TOP5 瓶颈与 FACTOR-05 建议

Medium ON（`106.687s`）优化后新 TOP5 瓶颈为：

1. **趋势总阶段 `trend.total`**：**`20.421s`（19.14%）**（其中 `engine.trend.compute` `12.088s / 11.33%`），放大 4.04× — 新头号独立顶层阶段。
2. **机会阶段 `opportunity.total` & 跨阶段 `candidate.lookup/store`**：**`18.052s`（16.92%）** / 跨阶段 lookup+store **`23.717s`（22.23% 嵌套，其中 lookup `16.678s` 放大 12.14×）** — 最大超线性增长与数据库突发争用风险项。
3. **因子引擎 `engine.factors.compute`**：**`14.746s`（13.82%）** — 已由 #1（`45.23%`）显著降至 #3。
4. **因子输入读取 `read.factors.*`**：**`14.021s`（13.14%）** — 15 块重复读取重叠 430 天窗口原始行，对应仓库既有未实测开关 `factor_input_reuse_enabled`。
5. **剩余源码检查 & 交易状态**：`source.runtime.total` **`9.370s`（8.78% 嵌套）** / `trade_status.total` **`7.680s`（7.20%）**。

- **下一阶段建议（FACTOR-05，待独立审阅批复后立项，当前 `FACTOR-05=NOT_STARTED`）**：优先严格单变量实测既有开关 `factor_input_reuse_enabled`（直击 #4 `read.factors.*` `14.02s`），并对 #2 `candidate.lookup`（`16.68s` 超线性与突发争用）及 #1 `trend.total`（`20.42s`）开展隔离剖析与专项优化；同步评估 `source_verify_optimization_enabled` 与 `factor_cpu_optimization_enabled` 后续是否转正。
- **验收状态**：**`FACTOR04_CPU_OPTIMIZATION_REVIEW_READY`**。长期百万行 / 1-3-12 月配对 -30% 目标仍为 **`PERFORMANCE_OPEN`**（不得由 Small/Medium 直接宣称生产/百万行达标）；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false`。
