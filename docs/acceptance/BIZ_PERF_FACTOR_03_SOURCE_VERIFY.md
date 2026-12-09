<a id="factor03-source-verify-optimization-01-result"></a>

# FACTOR-03 重复源码检查优化正式配对验收：FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY（Wave e07b67ff）

本验收记录对应任务 [BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01](../tasks/BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01.md)，承接已获独立审阅通过（`FACTOR02_BASELINE_INDEPENDENT_REVIEW_PASS`）的 [FACTOR-02 9/9 正式性能基线](BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-pass-9-of-9-result)（不覆盖或修改任何 FACTOR-02 历史基线结果）。

- **候选代码执行 SHA**：`256963ce3a0d0c6fca2193c1330898e2a7190a89`（仅变更允许的 3 个 `backend/` 文件：`backend/app/core/config.py`、`backend/app/services/calculation_policy.py`、`backend/app/services/factors/service.py`；`data_publication.py`、`config/`、`migrations/` 零改动）
- **默认开关状态**：`source_verify_optimization_enabled = False`（opt-in，未默认开启；既有 6 项性能优化开关全部 `false`）
- **合同版本**：[factor02.measurement-sources.v19](factor02_measurement_sources_v19.json)、[factor02.safety-ast.v9](factor02_safety_ast_contract_v9.json)（9 模块 208 函数，0 删除）、[r1.current-business-sources.v5](r1_current_business_sources_v5.json)；全部历史合同（`v1`–`v18`、`AST v1`–`v8`、`r1 v2`–`v4`）原字节不变
- **候选代码 4/4 GitHub Actions CI**：Main [48333405236](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405236)（`attempt 2 SUCCESS`，**`9157 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.06%`**，Ruff 与前端测试全绿）、A4-1 [48333405403](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405403)（`attempt 1 SUCCESS`）、A4-2 [48333405447](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405447)（`attempt 1 SUCCESS`）、Publication V1.3 [48333405519](https://github.com/sssssssssh/ssh_stock/actions/runs/48333405519)（`attempt 1 SUCCESS`）
- **正式配对实验 Wave**：`e07b67ff-7994-48cc-9ba0-affd3f60f889`（`factor03-compare`，1 PG17 + 1 独占卷 + 12 串行 App，固定策略 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`，总耗时 `2514.125s / 28800s`，VHDX 增长 `+0.500 GiB / 8 GiB`，证据 `7.06 MiB / 256 MiB`）

## 1. 性能归因结论（Micro-Benchmark + Live 12-Arm 双重确认）

1. **隔离容器归因（`f03-source-verify-attribution-01`）**：同 379 个业务源码文件（`2.81 MiB`）在 Windows 宿主机单次 `runtime_source()` 仅 `0.141s`，而在 Docker WSL2 9P 绑定挂载下放大至 `~4.82s`（~34×），其中 `git status --porcelain --untracked-files=all` 无上限需 `9.540s`，100% 触发 `2.000s` 硬超时并丢弃输出；`Path.rglob("*") + is_symlink + is_file` 占 `1.742s`；串行 `read_bytes()` 占 `0.992s`；`SHA256 + 摘要` 仅 `0.0046s`（**REJECTED**），`git rev-parse` 仅 `0.035s`（**REJECTED**）。
2. **进程内实测确认（Wave `e07b67ff` OFF 组）**：每个根任务执行 **15 次**（Small）或 **17 次**（Medium）`runtime_source()`；`FactorService.recalc()` 块级 `verify_source()` 占据了因子首次读取前区间 `62.716s`（Small）与 `72.091s`（Medium）的 **99.9%+**；`git.status` 在 OFF 组 100% 触发 2s 超时（`15/15` = `30.061s`；`17/17` = `34.071s`）。

## 2. 优化前后 12 轮配对对照表（每规模 3 OFF + 3 ON，中位数口径）

> 嵌套说明：`source.verify.total` 包含 `source.policy.guard` 与 `source.runtime.total`（校验路径）；`source.runtime.total` 包含扫描、读取、哈希与 Git 子项；`candidate.lookup/store` 跨阶段重叠统计，不与 `opportunity.total` 直接叠加。

| 指标（3 轮中位数） | Small OFF | Small ON | Small 改善率 | Medium OFF | Medium ON | Medium 改善率 |
|---|---:|---:|---:|---:|---:|---:|
| **业务总耗时 (`wall_seconds`)** | **110.773s** | **46.571s** | **-57.96%** | **225.002s** | **152.603s** | **-32.18%** |
| **`verify_source` 总耗时 (14 / 16 次)** | **67.407s** | **4.971s** | **-92.63%** | **76.946s** | **5.376s** | **-93.01%** |
| **`runtime_source` 总耗时 (15 / 17 次)** | **72.293s** | **7.202s** | **-90.04%** | **81.850s** | **7.617s** | **-90.69%** |
| **Git 检查总耗时** | **30.541s** | **4.065s** | **-86.69%** | **34.593s** | **4.070s** | **-88.23%** |
| ↳ `git status`（2s 超时次数 15→2 / 17→2） | 30.061s | 4.008s | -86.67% | 34.071s | 4.009s | -88.23% |
| ↳ `git rev-parse` | 0.447s | 0.056s | -87.44% | 0.514s | 0.059s | -88.43% |
| **文件扫描耗时 (`scan.backend + config`)** | **26.035s** | **0.937s** | **-96.40%** | **29.532s** | **1.064s** | **-96.40%** |
| **文件读取耗时 (`source.read`)** | **15.306s** | **2.172s** | **-85.81%** | **17.287s** | **2.448s** | **-85.84%** |
| **SHA256 + 摘要耗时** | **0.380s** | **0.025s** | **-93.41%** | **0.421s** | **0.029s** | **-93.15%** |
| **因子读取前置 (`factor_pre_read`)** | **62.716s** | **2.762s** | **-95.60%** | **72.091s** | **3.135s** | **-95.65%** |
| 因子总阶段 (`factor.total`) | 88.769s | 28.928s | -67.41% | 160.351s | 92.702s | -42.19% |
| 因子输入读取 (`read.factors.*`) | 4.039s | 3.989s | -1.24% | 14.196s | 13.793s | -2.84% |
| **因子引擎 (`engine.factors.compute`)** | 20.202s | **19.948s** | -1.25% | 68.371s | **69.020s** | +0.95% |
| 趋势总阶段 (`trend.total`) | 5.106s | 5.002s | -2.04% | 20.614s | 20.378s | -1.14% |
| 机会总阶段 (`opportunity.total`) | 1.981s | 2.035s | +2.71% | 17.962s | 18.175s | +1.19% |
| ↳ 跨阶段 `candidate.lookup` / `store`（嵌套） | 0.893s / 1.918s | 1.366s / 1.890s | +0.47s / -0.03s | 8.395s / 6.917s | 9.303s / 7.042s | +0.91s / +0.13s |
| **Publication 总阶段 (`publication.total`)** | **5.206s** | **2.758s** | **-47.02%** | **6.829s** | **4.101s** | **-39.94%** |
| **业务+控制+观测 SQL 次数** | **6,770** | **6,770** | **0.00%（完全一致）** | **10,585** | **10,585** | **0.00%（完全一致）** |
| ↳ 含独立心跳线程总 SQL | 6,794 | 6,770 | 心跳随耗时减少 | 10,633 | 10,621 | 心跳随耗时减少 |
| App 容器 CPU / 进程 CPU | 61.508s / 39.945s | 52.181s / 36.678s | -15.16% / -8.18% | 158.568s / 129.794s | 148.360s / 126.910s | -6.44% / -2.22% |
| App 内存峰值 / RSS 峰值 | 223.54 / 256.59 MiB | 227.42 / 264.16 MiB | +1.74% / +2.95% | 363.78 / 399.36 MiB | 372.95 / 408.71 MiB | +2.52% / +2.34% |
| PG 单轮 CPU 增量 / 内存峰值 | 9.11s / 470.95 MiB | 8.64s / 470.95 MiB | -5.16% / 0.00% | 32.26s / 1208.99 MiB | 32.83s / 1217.93 MiB | +1.77% / +0.74% |

## 3. 全部 6 组独立配对明细（无顺序偏差）

| 规模 | Pair | 固定执行顺序 | OFF Wall | ON Wall | E2E 改善 | `verify_source` 改善 | 因子前置改善 |
|---|---|---|---:|---:|---:|---:|---:|
| Small | 1 | Arm 1 (OFF) → Arm 2 (ON) | 111.979s | 47.827s | **-57.29%** | -92.63% | -95.59% |
| Small | 2 | Arm 3 (ON) → Arm 4 (OFF) | 110.773s | 46.571s | **-57.96%** | -92.60% | -95.58% |
| Small | 3 | Arm 5 (OFF) → Arm 6 (ON) | 110.548s | 45.898s | **-58.48%** | -92.72% | -95.69% |
| Medium | 1 | Arm 7 (ON) → Arm 8 (OFF) | 225.002s | 152.603s | **-32.18%** | -92.89% | -95.49% |
| Medium | 2 | Arm 9 (OFF) → Arm 10 (ON) | 225.528s | 150.820s | **-33.13%** | -93.07% | -95.71% |
| Medium | 3 | Arm 11 (ON) → Arm 12 (OFF) | 224.901s | 153.981s | **-31.53%** | -93.01% | -95.65% |

## 4. 正确性、运行安全与等价性核验

- **金融输出 100% 等价（PASS）**：Small（Arms 1–6）与 Medium（Arms 7–12）各自的 `dataset_sha256`、`raw_snapshot`、`raw_daily_rows`、`windows`、全部 10 张业务表摘要（`tables`）、`root_row_counts`、`financial_identity` 在 **Wave 内部 OFF vs ON** 及 **跨 Wave 对比 FACTOR-02 正式基线 `181fb70d`** 均 **100% 字节一致**；12/12 `candidate_source_mismatches == 0`、`independent_rr_readers_no_candidate_leak == True`。唯一变化字段仅为合法的源码/运行审计身份（`head_sha`、`implementation_sha256`、`factor03_source_verify_mode`）。
- **12/12 安全退出与资源合规（PASS）**：12/12 `JOB=SUCCESS`、`PUBLICATION=PUBLISHED`、`COMMIT=CONFIRMED`、`LEASE_REVOCATION=CONFIRMED`、`DATABASE_CLEANUP=CONFIRMED_OWNED_DATABASE_ABSENT`、`session_drain=CONFIRMED`（2 次轮询 ~0.55s，0 非零会话）、`ExitCode=0`、0 `.pending` 残留、0 OOM；退出后运行中容器 0、运行锁释放、总保留 73 容器 / 23 卷（历史 59 容器 / 22 卷 + 1 归因容器 + 1 PG17 / 1 卷 + 12 App，历史资源零删除）。

## 5. 优化后新 TOP5 瓶颈与 FACTOR-04 建议

优化后 `runtime_source()` 已退出主要瓶颈（Medium ON 仅占 `4.99%` / `7.617s`，其中 `4.009s` 为 2 次 live boundary `git status` 2s 超时），Medium ON（`152.603s`）新 TOP5 瓶颈为：

1. **因子引擎计算 `engine.factors.compute`**：**`69.020s`（45.23%）**，Small→Medium 放大 3.46× — 新头号瓶颈。
2. **趋势总阶段 `trend.total`**：**`20.378s`（13.35%）**，放大 4.07×。
3. **机会总阶段 `opportunity.total` & 跨阶段 `candidate.lookup/store`**：**`18.175s`（11.91%）** / 跨阶段 lookup+store **`16.345s`（10.71%）**，放大 4.9×–8.9×（超线性增长）。
4. **因子输入读取 `read.factors.*`**：**`13.793s`（9.04%）**，放大 3.46×。
5. **交易状态与剩余源码检查**：`trade_status.total` **`7.513s`（4.92%）** / `source.runtime.total` **`7.617s`（4.99%）**。

- **下一阶段建议（FACTOR-04，待本轮独立审阅后立项）**：先按单变量 OFF/ON 实测仓库既有开关 `factor_cpu_optimization_enabled`（直击 #1 因子引擎 `69.02s`，预计收益未实测）与 `factor_input_reuse_enabled`（直击 #4 因子读取 `13.79s`，预计收益未实测），再针对 `trend.total` 与超线性增长的 `candidate.lookup/store` 评估定向优化。
- **验收状态**：**`FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY`**。长期百万行 / 1-3-12 月配对 -30% 目标仍为 **`PERFORMANCE_OPEN`**（不得由 Small/Medium 外推生产吞吐量）；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5 execution_authorized=false`。
