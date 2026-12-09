<a id="factor02-baseline-pass-9-of-9-result"></a>

# FACTOR-02 正式性能基线最终验收：FACTOR02_BASELINE_PASS_9_OF_9（Wave 181fb70d）

本节为 FACTOR-02 完整 **9/9 正式性能基线**最终验收记录；下方历史部分基线（Wave `1d040694` 6/9、Wave `dccf18a1` 0/9、Wave `03879378` 7/9）均保留原时间语境，严禁跨 Wave 混算。代码执行 SHA **`a77541eab728914a676ea55a1d364d9d328258c3`**，冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/` 零改动），合同 `v18`/`AST v8`（9 模块 208 函数，旧 `v1`–`v17`/`AST v1`–`v7` 原字节不变），固定策略 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`。代码 SHA 定向 FACTOR-02 540 passed、治理/历史/R6 383 passed、隔离 Docker PG17.12 集成 4/4 passed，四条 GitHub Actions 全部 `attempt 1 SUCCESS`：Main [48242458534](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458534)（`test` 63/63）、A4-1 [48242458475](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458475)、A4-2 [48242458524](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458524)、Publication [48242458457](https://github.com/sssssssssh/ssh_stock/actions/runs/48242458457)。

## 正式 9/9 实测结果（Wave `181fb70d-be64-48e5-9a25-e10b91305125`，总耗时 1968.250s）

| Arm | 规模 | 股票 / 交易日 / Raw 行 / 块数 | 三轮根任务 wall（秒） | **正式中位（秒）** | 业务 / 发布 / 清理 / Lease / 排空 |
|---|---|---|---:|---:|---|
| 1–3 | Smoke | 10 / 23 / 6650 / 13 | 83.849 / 84.564 / 84.080 | **84.080** | 3/3 COMPLETE / PUBLISHED / 删库+撤销+排空 CONFIRMED |
| 4–6 | Small | 50 / 23 / 33250 / 13 | 113.572 / 112.881 / 112.902 | **112.902** | 3/3 COMPLETE / PUBLISHED / 删库+撤销+排空 CONFIRMED |
| 7–9 | Medium | 150 / 64 / 105900 / 15 | 239.888 / 233.793 / 233.757 | **233.793** | 3/3 COMPLETE / PUBLISHED / 删库+撤销+排空 CONFIRMED |

| 指标 | Smoke (3/3 正式中位) | Small (3/3 正式中位) | Medium (3/3 正式中位) | Small → Medium 倍数 |
|---|---:|---:|---:|---:|
| **业务根任务 wall（秒）** | **84.080** | **112.902** | **233.793** | **2.07×** |
| 根进程 CPU（秒） | 14.997 | 40.855 | 135.904 | 3.33× |
| 因子包含总阶段（秒，含子项） | 69.053（82.13%） | 90.272（79.96%） | 166.249（71.11%） | 1.84× |
| **因子首次读取前区间（秒）** | **63.041**（4.85s/块） | **63.511**（4.89s/块） | **73.894**（4.93s/块） | **1.16×**（精确对应 15/13） |
| **因子引擎计算（秒）** | **4.474** | **20.590** | **71.370** | **3.47×** |
| **趋势阶段（秒）** | **1.095** | **5.246** | **21.814** | **4.16×** |
| **因子输入读取（秒）** | **0.987** | **4.183** | **14.827** | **3.54×** |
| DataFrame 组装（嵌套，秒） | 0.393 | 1.589 | 5.507 | 3.47× |
| **Publication 阶段（秒）** | **4.944** | **5.438** | **7.376** | **1.36×** |
| 事务提交（秒，重叠） | 0.223 | 0.372 | 0.502 | 1.35× |
| SQL 总次数 / SELECT 次数 | 6467 / 5937 | 6794 / 6191 | 10641 / 9207 | 1.57× |
| SQL 驱动 execute 累计（秒，重叠） | 1.859 | 3.805 | 19.244 | **5.06×** |
| candidate.lookup（秒 / 次，重叠） | 0.232 / 166 | 0.965 / 236 | **9.031 / 696** | **9.36×**（单次 3.17×） |
| candidate.prepare（秒，重叠） | 0.110 | 0.389 | 1.359 | 3.49× |
| candidate.store（秒，重叠） | 0.564 | 2.079 | **7.638** | **3.67×** |
| Raw 输入行/根 wall（行/秒） | 79.092 | 294.502 | 452.965 | 1.54× |
| App cgroup 峰值 / ru_maxrss（MiB） | 165.02 / 197.09 | 221.79 / 256.50 | 364.01 / 400.27 | 1.64× / 1.56× |
| 终态数据库大小（MiB） | 31.44 | 91.25 | 299.11 | 3.28× |

- **全量一致性与运行安全验收**：Wave `181fb70d` 内部 Smoke 3/3、Small 3/3、Medium 3/3 及跨三轮 Wave（`03879378`、`1d040694`、`181fb70d`）六项摘要 **100% 字节一致**；9/9 `CONFIRMED_OWNED_DATABASE_ABSENT`、9/9 `session_drain = CONFIRMED`（2 次轮询 0.531–0.594s，历史 `1d040694` Arm 7 触发 `backend_type` 仍保持 `UNCONFIRMED`）、9/9 `lease_revocation = CONFIRMED`、0 `.pending` 残留、0 OOM、1 PG + 9 App 全部 `ExitCode=0` 停止保留（VHDX +512 MiB，证据 4.67 MiB，运行中容器 0，运行锁已释放）。
- **核心性能瓶颈与 FACTOR-03 交接**：（1）因子首次读取前区间按块数线性缩放（4.85–4.93s/块，`CONFIRMED` 区间，Small 占比 56.25%，Medium 占比 31.61%，`runtime_source()` 专属耗时仍 `SUSPECTED / NOT_MEASURED`）；（2）因子引擎计算随规模放大 3.47×（Medium 达 `71.370s / 30.53%`）；（3）趋势（`21.814s`，4.16×）、因子输入读取（`14.827s`，3.54×）、Publication（`7.376s`）及跨阶段重叠高增速项 `candidate.lookup/store`（Medium 合计 `16.669s`，lookup 总耗放大 9.36×）。
- **门禁**：FACTOR-02 9/9 合成正式基线 **`FACTOR02_BASELINE_PASS_9_OF_9`**，交 ChatGPT 独立审阅批准后正式启动 `FACTOR-03`（本轮未启动）。长期百万行/1-3-12 月配对 -30% 性能目标保持 `PERFORMANCE_OPEN`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。详见[本轮任务](../tasks/BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01.md)。
- **后续独立审阅与接续注记**：ChatGPT 已独立验收通过本 9/9 基线（`FACTOR02_BASELINE_INDEPENDENT_REVIEW_PASS`），下一阶段重复源码检查优化与 12 轮配对验收见 [FACTOR-03 验收记录](BIZ_PERF_FACTOR_03_SOURCE_VERIFY.md#factor03-source-verify-optimization-01-result)（本文件 9/9 历史基线结果原样保留，未作覆盖）。

---

## 历史基线接续原文（Wave 1d040694，以下保留原时间语境）

<a id="factor02-lease-identity-db-create-race-fix-01-result"></a>

# FACTOR-02 Lease 身份与建库竞态修复及基线恢复：FACTOR02_FIX_PASS_PARTIAL_BASELINE（新 Wave 6/9；历史参考 7/9）

本节为当前结果；下方历史记录（Wave `dccf18a1` 0/9 与 Wave `03879378` 7/9）均保留原时间语境，严禁跨 Wave 混算。执行 SHA `b3894a1dee585e5d4f60493aca8aa345b1b9afca`，冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/` 零改动），合同接续至 `v17`/`AST v7`（9 模块 206 函数，历史 `v1`–`v16`/`AST v1`–`v6` 原字节不变）。执行 SHA 定向 FACTOR-02 524 passed（+15 项回归）、治理/历史/R6 383 passed，四条 GitHub Actions 全部 `attempt 1 SUCCESS`：Main [48209287719](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287719)（`test` 63/63）、A4-1 [48209287754](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287754)、A4-2 [48209287870](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287870)、Publication [48209287765](https://github.com/sssssssssh/ssh_stock/actions/runs/48209287765)。

## 新 Wave `1d040694-bce5-44f2-af27-74454bea8f66` 实测结果（6/9 有效正式样本）

| Arm | 规模 | 股票 / 交易日 / Raw 行 | 根任务秒 | 监督与清理状态 |
|---:|---|---|---:|---|
| 1–3 | Smoke | 10 / 23 / 6650 | 83.982 / **84.437** / 85.009 | 3/3 `COMPLETE` / `CONFIRMED_OWNED_DATABASE_ABSENT` |
| 4–6 | Small | 50 / 23 / 33250 | 113.827 / 111.521 / **112.517** | 3/3 `COMPLETE` / `CONFIRMED_OWNED_DATABASE_ABSENT` |
| 7 | Medium | 150 / 64 / 105900 | 238.078（观察值，非正式样本） | 业务 `SUCCESS/PUBLISHED/CONFIRMED`，清理因 `sessions=1` 判 `UNCONFIRMED / RETAINED` |
| 8–9 | Medium | 计划 150 / 64 | — | `NOT_STARTED`（Wave 安全封闭） |

| 指标 | 新 Wave Smoke (3/3 中位) | 新 Wave Small (3/3 中位) | 新 Wave Arm 7 (UNCONFIRMED 观察) | 历史 Wave 03879378 (Smoke/Small/Med单次) |
|---|---:|---:|---:|---:|
| 根任务 wall（秒） | **84.437** | **112.517** | 238.078 | 87.792 / 119.479 / 250.858 |
| 根进程 CPU（秒） | 15.220 | 40.735 | 138.511 | 16.353 / 45.383 / 148.629 |
| 因子包含总阶段（秒） | 69.406 | 89.610 | 170.300 | 71.981 / 95.359 / 179.986 |
| 因子首次读取前（秒） | 63.213（13块） | 63.014（13块） | 74.754（15块） | 65.505 / 65.996 / 76.580 |
| 因子引擎（秒） | 4.591 | 20.431 | 73.898 | 4.914 / 22.933 / 79.393 |
| 因子输入读取（秒） | 1.052 | 4.139 | 15.133 | 1.085 / 4.755 / 16.702 |
| 趋势阶段（秒） | 1.078 | 5.225 | 21.790 | 1.281 / 5.582 / 22.418 |
| Publication（秒） | 5.156 | 5.311 | 6.971 | 5.441 / 5.552 / 7.131 |
| SQL 次数 / execute（秒） | 6467 / 2.056 | 6794 / 3.660 | 10645 / 17.839 | 6467/1.997 · 6794/4.189 · 10645/18.778 |
| candidate lookup/prepare/store（秒） | 0.240 / 0.123 / 0.585 | 0.949 / 0.396 / 2.077 | 9.330 / 1.476 / 7.651 | 0.255/0.126/0.636 · 1.063/0.422/2.336 · 9.309/1.531/8.413 |
| App cgroup 峰值 / ru_maxrss（MiB） | 164.66 / 197.77 | 222.08 / 256.37 | 361.31 / 398.77 | 165.32/197.09 · 220.20/255.94 · 365.12/401.87 |
| 终态库大小（MiB） | 31.38 | 91.19 | 299.11 | 31.39 / 91.26 / 298.74 |

- **等价性与两项修复验证**：Wave `1d040694` 内部 Smoke 3/3、Small 3/3 以及跨 Wave 对比 `03879378`（含 Arm 7 业务输出）六项摘要 **100% 字节一致**；7 个 Arm 共 252 次续租与撤销 **0 `.pending` 残留**、**7/7 `lease_revocation = CONFIRMED`**、**0 `F02_DATABASE_CREATION_UNCONFIRMED`**，零可观测性能开销。
- **Arm 7 退出清理失败根因**：`arm-7.exit-proof.json` 证实业务全部成功且 `exit_code = 0`、`prepared_transactions = 0`，仅 `database.sessions = 1`（`pg_stat_activity` 计入 PG17 `autovacuum worker` 或关闭中连接且无有界等待）触发 `cleanup_permitted()` `F02_DATABASE_FACTS`。Wave 在 `1337.813s` 安全封闭，新增 1 PG + 7 App + 1 卷全部 `ExitCode=0`、`OOMKilled=false` 停止保留（VHDX +768 MiB），运行锁释放，历史 40 容器/20 卷完好。
- **后续门禁**：分级 **`FACTOR02_FIX_PASS_PARTIAL_BASELINE`**（Medium 三轮中位 `NOT_AVAILABLE`，非完整 `MEASURED`）。先独立审阅，再另立最小任务修复 `cleanup()` 退出瞬态 `sessions = 1` 竞争（区分 `client backend` 并在退出预算内有界等待 `sessions == 0`）并补齐 9/9 基线后方可进入 `FACTOR-03`。`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。详见[本轮任务](../tasks/BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01.md)。

---

## 历史基线接续原文（Wave dccf18a1，以下保留原时间语境）

<a id="factor02-lease-fix-baseline-resume-01-result"></a>

# FACTOR-02 Lease 修复与基线恢复：FACTOR02_BASELINE_HOLD（Lease 修复 PASS；本轮 Wave 0/9；历史参考 7/9）

本节为当前结果；下方历史基线（Wave `03879378` 7/9）与旧记录均保留原时间语境，不跨 Wave 拼凑。执行 SHA `71d71d25d44d1d852645d98bbf2f35f6aa61bb0d`，冻结业务 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`（`backend/`、`config/`、`migrations/` 零改动），合同接续至 `v16`/`AST v6`（9 模块 204 函数，旧 `v1`–`v15`/`AST v1`–`v5` 原字节不变）。执行 SHA 定向 FACTOR-02 509 passed（含新增 16 项 Lease 生命周期回归）、治理与历史合同 512 passed，四条 GitHub Actions 全部 `attempt 1 SUCCESS`：Main [48106559120](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559120)（`test` 63/63）、A4-1 [48106559378](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559378)、A4-2 [48106559202](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559202)、Publication [48106559025](https://github.com/sssssssssh/ssh_stock/actions/runs/48106559025)。

## 本轮唯一正式 Wave `dccf18a1-3425-4a6a-a460-fb52b8e887ba` 结果（0/9）

| 维度 | 实测结论 |
|---|---|
| 有效性能样本 | **0/9**（Arm 1 Smoke 中止，Arm 2–9 `NOT_STARTED`，未重试/补轮/新建替代 Wave） |
| Lease 修复真实运行验证 | **PASS**：11 次采样续租无冲突；`lease-1.json` 干净 `REVOKED`（`lease_revocation = CONFIRMED`）；**0 个 `.pending` 残留**；`supervisor-1.json` 与 `wave.blocked.json` 准确保留主失败无掩盖；`exit = CONFIRMED`、`wave_closure = CONFIRMED`、运行锁已释放 |
| 真实主失败 | `EXECUTOR_EVIDENCE / ValueError / F02_DATABASE_CREATION_UNCONFIRMED`（非 Lease 缺陷） |
| 根因与离线复现 | App 于 `01:34:35.187` 写 `arm-1.db-intent.json`，执行 `CREATE DATABASE` 后于 `01:34:35.262`（**75ms 后**）写 `arm-1.db-created.json` 并启动根任务 `249886bb-d898-4a5a-bbd6-2e811558e090`；但 Supervisor 5 秒轮询恰巧落在该 75ms 正常建库窗口内，`scripts/factor02_supervisor.py:529-533` 在 App 仍健康运行（`Running=True`）时无任何宽限即直接判死并取消根任务（`job_status = CANCELLED`）。离线脚本已 100% 确定性复现该竞态 |
| 资源与历史现场保护 | 总耗时 `74.094s / 28800s`，VHDX 增长 `+32.00 MiB`；新增 1 PG（退出 0）+ 1 App（退出 1）+ 1 卷全部停止保留，`OOMKilled = false`，运行中容器 0；历史 38 容器/19 卷、Wave `03879378`（含 `lease-8.pending`）及全部历史证据完好保留 |

## 历史参考基线与跨 Wave 口径

- 跨 Wave 业务输出等价性与性能对比：**`NOT_AVAILABLE`**（本轮 Wave 0/9；冻结业务源码差异为空）。
- 历史参考有效样本仍为下方 Wave `03879378`（SHA `7cbe1c8b`）的 **7/9**（Smoke 3/3 中位 `87.792s`、Small 3/3 中位 `119.479s`、Medium 1/3 单次 `250.858s`，无 Medium 三轮中位）。
- 基于 7/9 历史样本的 TOP5 瓶颈与 `FACTOR-03` 候选方向：
  1. **因子首次输入读取前区间**（Small `65.996s / 55.24%`，Medium 单次 `76.580s / 30.53%`，13/13/15 块均摊 ~5.04–5.11s/块）：区间耗时 `CONFIRMED`；`FactorService.recalc()` 调用 `ExecutionPolicy.verify_source()` / `runtime_source()` 的专属哈希与 Git 成本仍为 `SUSPECTED / NOT_MEASURED`。
  2. **因子引擎计算**（Small `22.933s / 19.19%`，Medium 单次 `79.393s / 31.65%`）：`CONFIRMED`（Medium 需 3/3 确认），既有 `factor_cpu_optimization_enabled` 收益 `NOT_MEASURED`。
  3. **趋势阶段**（Small `5.582s / 4.67%`，Medium 单次 `22.418s / 8.94%`）：`CONFIRMED`。
  4. **Publication 阶段**（Small `5.552s / 4.65%`，Medium 单次 `7.131s / 2.84%`）：`CONFIRMED`。
  5. **因子输入读取（含嵌套 DataFrame）**（Small `4.755s / 3.98%`，Medium 单次 `16.702s / 6.66%`）：`CONFIRMED`，既有 `factor_input_reuse_enabled` 收益 `NOT_MEASURED`；另 `candidate.lookup/store` 在 Medium 单次显著抬升，须在 9/9 后重点复核。

## 后续门禁

当前分级 **`FACTOR02_BASELINE_HOLD`**（非 `MEASURED`）。须先完成独立审阅，再另立最小任务修复 `F02_DATABASE_CREATION_UNCONFIRMED` 建库窗口竞态（仅在 App 退出或有界建库宽限超期仍缺 `db-created.json` 时报错，绝不放松 `cleanup()` 校验）、过 4/4 CI 后重跑完整 9/9 正式 Baseline，取得完整三规模中位后才进入 `FACTOR-03`。`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。详见[本轮任务](../tasks/BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01.md)。

---

## 历史基线接续原文（Wave 03879378，以下保留原时间语境）

<a id="factor02-baseline-01-result"></a>

# FACTOR-02 正式基线：PARTIAL_BASELINE（7/9）

本节为当前结果；下方旧授权/未测量记录保留原时间语境，不作为运行指针。实际测试SHA 7cbe1c8bfb5dd3e7ff8128cb3e22227a06a15d59（原完整pytest9039/0/1、90.04%、四条CI成功），固定业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87。当前技术执行方式已由统一Runner取代Owner凭证；本Wave 03879378-f654-40dd-aaac-faa1ad5033ae仅执行一次、已封闭，不恢复或补轮。测量结束前全工作树原哈希未变；本次之后的治理提交不是实际测量版本。

| Arm | 规模 | 股票 / 请求交易日 / 实际Raw日线行 | 根任务秒 | 业务 / 发布 / 事务 |
| --- | --- | --- | ---: | --- |
| 1 | Smoke | 10 / 23 / 6650 | 87.675 | SUCCESS / PUBLISHED / CONFIRMED |
| 2 | Smoke | 10 / 23 / 6650 | 87.792 | SUCCESS / PUBLISHED / CONFIRMED |
| 3 | Smoke | 10 / 23 / 6650 | 87.978 | SUCCESS / PUBLISHED / CONFIRMED |
| 4 | Small | 50 / 23 / 33250 | 121.221 | SUCCESS / PUBLISHED / CONFIRMED |
| 5 | Small | 50 / 23 / 33250 | 119.479 | SUCCESS / PUBLISHED / CONFIRMED |
| 6 | Small | 50 / 23 / 33250 | 119.318 | SUCCESS / PUBLISHED / CONFIRMED |
| 7 | Medium | 150 / 64 / 105900 | 250.858 | SUCCESS / PUBLISHED / CONFIRMED |
| 8 | Medium | 计划150 / 64；未执行输入 | — | FAILED_BEFORE_BUSINESS |
| 9 | Medium | 计划150 / 64；未执行输入 | — | NOT_STARTED |

Smoke、Small各3/3真实有效且六项输入/输出摘要一致；Medium仅1/3。第8臂准入失败，第9臂NOT_STARTED，整体不是BASELINE_REVIEW_READY。所有7有效轮均SUCCESS/PUBLISHED、事务CONFIRMED、完整输出及独立退出证明、原自有数据库生命周期确认。

| 指标 | Smoke（三轮中位） | Small（三轮中位） | Medium（唯一有效单次） |
| --- | ---: | ---: | ---: |
| 根任务秒 | 87.792 | 119.479 | 250.858 |
| 根进程CPU秒 | 16.353 | 45.383 | 148.629 |
| 因子包含阶段秒 | 71.981 | 95.359 | 179.986 |
| 因子首次输入读取前秒 | 65.505 | 65.996 | 76.580 |
| 因子引擎秒 | 4.914 | 22.933 | 79.393 |
| 因子输入读取秒 | 1.085 | 4.755 | 16.702 |
| DataFrame秒（嵌套） | 0.535 | 1.676 | 5.890 |
| Publication秒 | 5.441 | 5.552 | 7.131 |
| 趋势阶段秒 | 1.281 | 5.582 | 22.418 |
| SQL次数 | 6467.000 | 6794.000 | 10645.000 |
| 驱动execute累计秒 | 1.997 | 4.189 | 18.778 |
| candidate.lookup秒 | 0.255 | 1.063 | 9.309 |
| candidate.prepare秒 | 0.126 | 0.422 | 1.531 |
| candidate.store秒 | 0.636 | 2.336 | 8.413 |
| Raw输入行/根wall秒 | 75.748 | 278.292 | 422.152 |


前两列均三轮独立中位数，Medium明确为单次；无Medium正式中位。Smoke/Small最小–最大根wall分别87.675–87.978、119.318–121.221秒；不得挑最快值。Smoke→Small股票/Raw5倍，根中位1.361倍、SQL1.051倍；Small→Medium只有单次，不能判定稳定增长规律。

## 因子阶段分解与热点（部分结论）

按原区间边界拆分，首次读取前累计中位65.505/65.996秒，Medium单次76.580秒；因子输入读取1.085/4.755/16.702秒，引擎4.914/22.933/79.393秒。Small因子95.359秒的主要剩余成本已定位到首次读取前区间；源码表明包含ExecutionPolicy.verify_source/runtime_source，但独立耗时未测，具体根因SUSPECTED/UNCONFIRMED，不能写成已确认扫描、Python或数据库成本。

按Small有效三轮中位排序的5个实测热点：前置65.996秒（55.24%根wall）、引擎22.933（19.19%）、趋势5.582（4.67%）、Publication5.552（4.65%）、因子读取4.755（3.98%）。这些是计时区间，低层根因另判；不把父factor.total与子项重复排名。Medium单次引擎79.393与前置76.580最大，但不能宣称九轮稳定TOP5完成。

候选lookup166/236/696次；lookup中位0.255/1.063秒、Medium9.309秒，prepare0.126/0.422/1.531，store0.636/2.336/8.413。500行批次检查不是当前Small主导耗时，Medium有增长线索；无参数/重复指纹证据，不能宣称重复查询是根因。SELECT5937/6191/9211次。七轮driver execute、fetchone/fetchmany/fetchall及domain/stage/kind统计、交付行与patch批次已保存安全机器可读结果，未公开原SQL/bind。

App完整生命周期cgroup峰值三轮中位165.32/220.20MiB，Medium单次365.12MiB；进程ru_maxrss三轮中位197.09/255.94MiB，Medium401.87MiB，两个内存口径不能互换。各成功库终态大小中位31.39/91.26MiB，Medium298.74MiB，精确净增长未测。PG复用累计计数，不写成各臂独占峰值。

所有非顶层业务阶段为包含计时，驱动execute、fetch、DataFrame和候选计时与其重叠，不相加。首次读取前区间按每个factor.total.start到其首个read.factors.*.start求差累加；每臂按不重叠区间核对因子阶段全量分解（7/7通过），不是新增函数计时。源码显示该区间包含ExecutionPolicy.verify_source/runtime_source以及少量入口工作；专属扫描/Git/OS等待成本NOT_MEASURED，只列SUSPECTED。数据转换/排序/合并专属耗时、重复SQL指纹、数据库等待、独立PG服务CPU、wire bytes、监督器独立开销及PG/App独立启动耗时NOT_MEASURED。Raw吞吐只是固定输入行/根wall，不等于唯一扫描行或网络吞吐。

App cgroup memory.peak与进程ru_maxrss均为完整进程生命周期计数（含种数/输出核验）；memory.current和top RSS最大值只代表采样最大值。PG复用同一容器，其memory.peak和CPU为整Wave累计，不冒充每臂独占峰值。数据库最终大小有证据，初始库大小缺失，精确净增长NOT_MEASURED。

## 失败及后续门禁

第8臂（Medium-2）在APP_MONITOR记录FileExistsError / F02_APP_MONITOR_FAILED，未进入业务。五份资源样本后留下lease-8.pending（ADMITTED），正式lease-8.json停留在上一份观测；最终撤销仍UNCONFIRMED，supervisor-8.json未形成。renew_lease使用排他pending创建，遗留pending使随后撤销碰撞；monitor_arm最终撤销位于初始准入异常保护之外、结果持久化之前。这解释了FileExistsError逃逸及缺失单臂回执。首次使pending残留的具体replace/guard异常没有保存，ROOT_CAUSE仍UNCONFIRMED；不推断为Windows共享冲突、权限或Docker故障。App日志为空。未做复现、源码修改、续租、pending删除、重试或新Wave。

App-8退出137、OOMKilled=false、PID0，PG退出0/PID0，Launcher退出CONFIRMED、Wave封闭CONFIRMED、运行锁正常释放；Lease撤销失败与容器停止确认分别记录。ADMITTED旧文件仍保留，不声称已撤销，不授予任何恢复权。无arm-8.start/db-intent/db-created/root-start/root/业务结果记录，7个业务根任务有证据，第9臂未创建。

资源总退出1466.938/28800秒，两类VHDX累计各512MiB，1PG/8App/1卷均停保留，同时峰值2容器，无OOM或重启。历史29容器/18卷、1748个tracked原文件、stash/backup ref及132份前轮证据未变。正式数据已部分记录（7/9），完整基线未完成，不标整体MEASURED或性能目标PASS。

下一步独立审阅当前部分证据与Lease故障；获单独任务后才最小修复工程问题并明确后续测量安排，不恢复本Wave。FACTOR-03建议仅候选：先有限归因身份检查，再评估现有CPU/输入复用开关及趋势、发布热点；当前无业务优化，金融/PIT/事务/预热/发布和原安全负例均保持。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN。详见[任务](../tasks/BIZ-PERF-FACTOR-02-BASELINE-01.md)。

---

## 历史基线接续原文（以下不是当前执行入口）

<a id="factor02-live-baseline-wave-02-current"></a>

# FACTOR-02第二次正式合成基线：源码激活，等待最终SHA工程验收及独立运行批准

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02**；检查点 **CP-B / SOURCE_ACTIVATED / CI_PENDING / FINAL_SHA_REVIEW_PENDING / OWNER_SCOPE_NOT_DEPLOYED / WAVE_NOT_CONSUMED**。

负责人于2026-12-07确认PG_READINESS_FIX_REVIEW_PASS，接受两个固定本地镜像完整构建、依赖供应链及Registry来源未完整核验的限定风险，仅用于隔离合成baseline；批准策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c继续使用。ae162902d000099a2ff34a02099462f31fd13825四条CI均attempt 1 SUCCESS：Main [47655729704](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729704)、A4-1 [47655729648](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729648)、A4-2 [47655729608](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729608)、Publication [47655729617](https://github.com/sssssssssh/ssh_stock/actions/runs/47655729617)。8920 passed/0 failed/0 errors/1原有skip、90.04%、3163.84秒、63项Main test步骤及聚合146121904911通过仅属于ae162902；本轮新SHA CI=PENDING_AT_COMMIT，真实最终结果由执行回执绑定，不追填自身SHA重复提交。

唯一新Wave **d12a4e4f-974b-4ba8-8eb1-abb64bc1f743**，已核验未消费、无相关历史资源/批准文件及三个最终目录。仅激活APPROVED_POLICY_SHA256、APPROVED_WAVE_ID、APPROVED_SCOPE_PATH，并以v9固定来源合同接续；v1-v8原manifest及原Git对象保持，v8继续验证ae162902。静态sidecar保持OFFLINE_INTEGRITY_ONLY、execution_authorized=false、APPROVED_IMAGE_ALLOWLIST=None。原已验证PG正式PID 1/TCP/控制SQL、60秒子预算、5秒单Docker、330秒退出预留、诊断、主备持久化、Lease及ResourceGuard函数不改，安全函数AST须与ae162902一致。此前真实PG就绪4.140秒、总体6.906秒的冷启动通过不代表本轮完整collect或性能准入。

138项标准库定向unittest通过，0失败/错误/跳过；原135项全部保留，新增3项覆盖ae162902关闭历史、旧Wave在批准读取前拒绝及全部安全函数AST不变。18份历史冻结文件LF/CRLF、当前入口及链接/锚点检查通过。唯一获批Ruff容器实际0.16.4全目录无缓存PASS，6.578/180秒，两类VHDX观测增长0，退出0并停止保留；无新PG/卷/镜像/网络，不启动历史资源。这些是提交前验证，不代替新最终SHA的完整pytest及工程CI。

原Wave f129cd9d-a474-42b8-9f35-1e25a6052583已消费封闭、CP-D失败、PG1/卷1/App0、0业务/0样本，原批准、预算、资源及证据保留；PG启动竞争STRONGLY_SUPPORTED，原唯一精确根因仍UNCONFIRMED，不回填历史成功、不恢复、不补轮。停止全量历史归档与Native开发的既有决定保持。

下一步依次为本轮最终执行SHA四条完整CI、ChatGPT独立审阅、新鲜CP-C及负责人对具体scope/摘要/确切期限的独立确认部署。三个入口激活不替代正式批准；正式期限仅在即将实际启动时确定，≤8小时，调用前实际剩余窗口≥28200秒。仅一个新PG17/一个独占卷/最多九个串行App，同时≤2容器，无新镜像/网络、原九臂及28800秒预算；最多一次正式Launcher调用。三处最终Wave目录由Launcher排他创建，当前不预建、不部署批准文件、不调用Launcher。任一必需CI失败停止，不重跑。

FORMAL_LAUNCHER_INVOCATIONS=0；WAVE_AUTHORIZATION_CONSUMED=NO；OWNER_SCOPE_DEPLOYMENT=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。原始证据仍LOCAL_ONLY，不公开批准、执行身份、凭据或物理磁盘唯一标识。

范围见[正式任务书](../tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02.md)，固定当前来源见[v9合同](factor02_measurement_sources_v9.json)。

---

## 历史接续原文（PG-READINESS-FIX-01原文保留；旧CI_PENDING不再是当前执行指针）

<a id="factor02-pg-readiness-fix-01-current"></a>
<a id="factor02-live-baseline-wave-01-current"></a>

# FACTOR-02：PG正式就绪及Launcher安全诊断整改，等待新SHA工程验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-PG-READINESS-FIX-01**；检查点 **SOURCE_FIXED / COLD_START_PASS / CI_PENDING / INDEPENDENT_REVIEW_PENDING / FORMAL_AUTHORIZATION_CLOSED**。

基准555bfeab244326e70d2e33d9976be4c2e6ac6733的Main [47539349561](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349561)、A4-1 [47539349565](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349565)、A4-2 [47539349580](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349580)、Publication [47539349681](https://github.com/sssssssssh/ssh_stock/actions/runs/47539349681)均attempt 1 SUCCESS；8905 passed/0 failed/0 errors/1原有skip、覆盖率90.04%仅属于该SHA。本轮新提交CI=PENDING_AT_COMMIT，最终SHA及四条实际结果由执行回执绑定，不追填自身SHA或自动重跑CI。

原正式Wave f129cd9d-a474-42b8-9f35-1e25a6052583实际CP-C通过、CP-D失败，Launcher调用1次，PG1/卷1/App0、业务根任务0、有效样本0/9。原批准具体scope由负责人聊天确认并授权Codex代部署，不伪称负责人亲自独立部署。Wave已消费且封闭、退出CONFIRMED，原只读批准文件、期限、主备及私有证据和资源保留，不恢复或补跑。

只读原PG日志确认临时初始化服务、控制库暂不存在、临时服务关闭及最终服务就绪；STARTUP_RACE=STRONGLY_SUPPORTED，原唯一精确异常语句仍UNCONFIRMED。固定镜像实际entrypoint确认临时服务禁用TCP、最终exec postgres。新Host.ready先验证同一运行容器/PID/启动身份、PID 1正式postgres可执行文件及容器内127.0.0.1 TCP，再沿用原安全控制SQL核验PG17、marker、system_identifier、全部原配置及精确数据库允许集。只有固定WAIT可继续；未知异常、Docker失败、身份或SQL失败立即关闭。就绪子预算min(开始+60秒, 原Wave截止-330秒)，单Docker默认最长5秒；取消、原绝对截止、330秒退出及业务预算不变。

Launcher复用已有固定阶段、safe_failure及Docker安全诊断，保留首个具体错误、操作/角色/返回码/字节数/哈希分类；退出错误独立记录。首次失败和结束使用单调时钟快照，未知时钟UNCONFIRMED。新增上下文在正常及异常出口恢复，原输出Guard/主备持久化不变。

两项旧实际函数RED均复现；135项标准库定向unittest通过，0失败/错误/跳过（不是宿主pytest）。唯一真实诊断PG冷启动PASS：实际Host.ready 4.140秒、总体6.906/600秒，至少330秒退出预留保持；实际通过时间晚于最终服务就绪，配置和数据库允许集全部核验。该次未重现历史失败，不将一次成功描述为原故障唯一根因已修复。新PG/卷及唯一独立Ruff容器均停止保留；Ruff0.16.4全目录无缓存PASS，总66.953/180秒，两类VHDX增长0。无新镜像/网络、无宿主依赖、无正式App或业务执行。

APPROVED_POLICY_SHA256、APPROVED_WAVE_ID、APPROVED_SCOPE_PATH均关闭为None；CANDIDATE_POLICY不改，不绑定新正式Wave。来源以[v8固定来源合同](factor02_measurement_sources_v8.json)接续，v1-v7历史manifest、固定身份及真实Git对象保持；v7继续验证555bfeab，v8仅OFFLINE_INTEGRITY_ONLY，execution_authorized=false。原37份执行回执、7份Wave索引证据及14停止容器/12卷、stash/backup ref和pytest缓存保留。原始证据仍LOCAL_ONLY，不声称已跨电脑归档。

FORMAL_WAVE_AUTHORIZATION=CLOSED；本轮FORMAL_LAUNCHER_INVOCATIONS=0；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅本轮新SHA四条完整工程CI及ChatGPT独立审阅。任何必要CI失败即停，不自动重跑或扩大整改；通过后仍需另行明确批准唯一新Wave，不能将冷启动验证当成正式CP-D完整准入或性能验收。范围见[正式任务书](../tasks/BIZ-PERF-FACTOR-02-PG-READINESS-FIX-01.md)。

---

## 历史性能基线及接续记录（LIVE-BASELINE-WAVE-01原文保留）

# FACTOR-02正式合成基线：策略已激活，最终执行SHA待工程验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01**；检查点 **CP-B / SOURCE_ACTIVATED / CI_PENDING / FINAL_SHA_REVIEW_PENDING / NEW_WAVE_NOT_STARTED**。

57abe299342345a65585ea91ef7cd9b48f712969的Main [47485263149](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263149)、A4-1 [47485263175](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263175)、A4-2 [47485263314](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263314)、Publication [47485263150](https://github.com/sssssssssh/ssh_stock/actions/runs/47485263150)均attempt 2 SUCCESS，ChatGPT独立审阅REVIEW_PASS。完整pytest8903 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2791.82秒；Main test全部63步骤和最终聚合145715406967通过。安全JUnit SHA256为4fafabc725dd235fc221d457567df28fa3c7c87d7e9c0821201410bee9343c03。以上结果仅属于57abe299；attempt 1失败及历史偶发故障的UNCONFIRMED根因保留，不追溯改判。本轮激活后新SHA CI=PENDING_AT_COMMIT，最终SHA和四条真实结果由执行回执绑定，不额外提交追填自身SHA。

负责人于2026-12-05明确接受固定镜像完整历史构建、依赖供应链和Registry manifest未完全核验，以及Windows正式业务挂载权限与完整collect待真实准入的限定风险；批准仅FACTOR02_SYNTHETIC_BASELINE_9的源码策略激活和v7来源接续。固定App449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696、PG40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536已重新读取本地ID与linux/amd64，不能等同于完整供应链认证；不拉取、构建或替换镜像。Artifact15935962641五处凭据样式均精确对应外部目标拒绝测试的合成夹具，未保存原始ZIP或输出真实凭据。

APPROVED_POLICY_SHA256固定14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c；APPROVED_WAVE_ID固定f129cd9d-a474-42b8-9f35-1e25a6052583，APPROVED_SCOPE_PATH绑定任务书指定的独立只读负责人批准入口。CANDIDATE_POLICY原内容不改。来源以[v7固定合同](factor02_measurement_sources_v7.json)接续，v1-v6原manifest、原哈希及对应Git blob保留；v6继续核验57abe299，v7仅OFFLINE_INTEGRITY_ONLY，静态sidecar不授运行权。

120项标准库unittest通过，无失败/错误/跳过（不是宿主pytest）；保留原118项并增加激活后缺失独立批准记录仍拒绝及逐源码篡改拒绝验证。旧关闭负例显式隔离None条件，不弱化可写、篡改、链接、身份及权限拒绝。负责人另批唯一最小Ruff容器，实际0.16.4全目录无缓存PASS，7.204/180秒，两类VHDX增长0，容器退出保留；无新PG/卷/镜像/网络，不启动历史容器。

正式新Wave尚未创建/消费；一次Launcher调用上限、原9臂和8小时预算保持。先完成新SHA四条完整CI及独立审阅，再核验新鲜现场，由负责人独立批准并部署只读scope及明确不超过8小时的期限。Codex不自行批准或部署信任根，不预建三个最终Wave目录，不签发ADMITTED或调用正式Launcher。资源与路径、真实collect、Windows挂载、PG17物理身份、ResourceGuard、Lease和事务/发布/输出等价性仍须运行现场实际通过。范围见[正式任务书](../tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01.md)。

原12停止容器/11卷、1718 tracked基线、441项既有证据索引、原波次11份及上一阶段70份证据、stash/backup ref和pytest缓存已复核保留；本轮仅增加获批Ruff容器。冻结backend/config/migrations、RSS、原Guard阈值、Lease和CI保持。原始证据仍LOCAL_ONLY，不声称已跨电脑归档。旧Wave封闭、不重置原预算；停止全量历史归档及Native开发的既有决定保持。

OWNER_POLICY_APPROVAL=APPROVED_LIMITED_SYNTHETIC；FINAL_SHA_ENGINEERING_CI=PENDING_AT_COMMIT；OWNER_SCOPE_DEPLOYMENT=PENDING；WAVE_AUTHORIZATION=NOT_CONSUMED；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅本轮最终执行SHA完整工程验收和独立审阅，随后才进入独立scope部署及CP-C/CP-D。任何必需CI失败即停，不擅自重跑或创建正式资源；该阶段不能用57abe299旧CI代替新执行SHA。

---

## 历史性能基线及接续记录（FIX-05原文保留）

<a id="cpd-final-admission-fix-05-current"></a>

# CP-D FIX-05：Supervisor备用持久化接续，工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-05**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准83dd3a588bc0953f45db52de5919989be77b159b：Main47475513778 attempt1 FAILURE，A4-147475513734、A4-247475513701、Publication47475513854均attempt1 SUCCESS。Main上游dependency-audit/workflow-contracts/lookup-diagnosis/test全部SUCCESS，test工程路由full/FULL_JOB_CHECKS_PASS；最终聚合Job145553171013失败，runner_id=0、steps=[]，日志不可得，独立审阅亦返回404 BlobNotFound。精确根因UNCONFIRMED，不能归因于平台、账单、Runner或源码。原8891 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、3218.30秒及安全JUnit SHA256 3a094fe58478572f8094fc6dac5b277b1d65450bc91c199da99a387dcabfb32b仅属于83dd3a5；旧Run不重跑或改判。

本轮实际源码RED确认：Supervisor默认写入器收到F02_OUTPUT_IDENTITY后只检查主目录，未进入备用；同场景Launcher可保存UNCONFIRMED，未观察到真实历史证据丢失。采用本次Launcher上下文中的显式结果写入器，Supervisor persist_result复用现有Host.write_output；不改变Lease/pending/replace写入路径，不重新设计目录所有权。主备分别验证既有所有权、批准路径、稳定身份、无链接、新鲜物理盘独立性及原截止。已知存储保护异常以有限统一映射分类，未知业务ValueError/程序异常原样失败关闭，不盲目降级或输出敏感原文。

初始准入的wave_closure只有主证据封闭确认才CONFIRMED；备用成功仍UNCONFIRMED，返回receipt_persistence区分PRIMARY_CONFIRMED/FALLBACK_CONFIRMED，完整原单轮诊断与身份保留。两个ContextVar在正常/异常退出恢复，不跨Wave继承。12项新增回归和合计118项标准库unittest通过，原目录、最终回执、Wave/arm截止及退出合同保持；不是宿主pytest或真实业务运行。

既有11容器全部停止且旧授权已消费，无适用的未提交源码快速Ruff路由；负责人本轮条件式授权生效，只新建1CPU/2GiB、network=none、UID/GID10001、只读根/源码、CapDropALL/NNP的固定镜像检查容器。实际Ruff0.16.4全目录无缓存PASS，总6.469/180秒、两类VHDX增长0，容器退出保留；无新PG/卷/镜像/网络、无宿主依赖安装或宿主Ruff/pytest。

当前源码以[v6固定合同](factor02_measurement_sources_v6.json)接续，v1-v5历史manifest和原Git blob保留；prepared_against_commit不是最终执行SHA，最终SHA及四条实际CI由执行回执绑定。本轮新提交CI=PENDING_AT_COMMIT，不预填成功或为回填自身SHA重复提交。范围见[FIX-05任务书](../tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-05.md)。

原FIX-04的45份、此前361份证据及原波次11份另行核验，原11停止容器/11卷、stash、backup ref和pytest缓存保留。冻结backend/config/migrations、RSS、ResourceGuard、Lease安全边界和时间阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，不重置预算。CI工作流与聚合脚本不改。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；ARM_DEADLINE_BINDING=PASS_OFFLINE；FINAL_RECEIPT_STATUS=PASS_OFFLINE；AUTHORIZED_PATH_BINDING=PASS_OFFLINE；HISTORICAL_DIRECTORY_WRITE_BOUNDARY=PASS_OFFLINE；LAUNCHER_FALLBACK_PERSISTENCE=PASS_OFFLINE；SUPERVISOR_FALLBACK_PERSISTENCE=PASS_OFFLINE。FORMAL_LAUNCHER=PASS_OFFLINE，工程CI仍待验证；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；FORMAL_PERFORMANCE_ADMISSION=HOLD；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅最终SHA四条完整工程CI及独立审阅；如仅无步骤/无日志聚合失败，保留实际证据并申请仅失败聚合Job的最小重跑，未经批准不执行。拟议LIVE-BASELINE-WAVE-01仍须镜像风险/策略、新Wave和独立批准记录。三个源码批准开关均None，不创建拟运行目录或批准文件，不签发ADMITTED或启动性能波次；完整镜像构建/依赖/Registry来源及Windows真实挂载/权限/collect限制保留。

---

## 历史性能基线及接续记录（FIX-04原文保留）

<a id="cpd-final-admission-fix-04-current"></a>

# CP-D FIX-04：历史证据写入边界及独立备用持久化整改

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-04**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准3b69b5e08a986d3afe93e4896fbe3c6bcbf1894c的Main47465733289、A4-1 Run47465733309、A4-2 Run47465733282、Publication47465733307均attempt1 FAILURE，原结果保留。8874 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2529.87秒仅属于该SHA；四条均有新增测试B023，Main后续Compose、原子发布、前端及浏览器未执行，不能据此解除工程HOLD。原安全JUnit SHA256为907b4360916def30552b6a7b2184656186d5d8258ad868461ba56c62ae416111。

本轮实际Launcher/Host离线RED确认：存储准入拒绝后仍尝试两份失败持久化；主目录检查失败也确实提前阻断备用持久化。测试未污染历史文件。现按每次调用及每个主/备/私有目录分别记录排他创建成功后的规范路径、device/inode；创建结果未知不登记，重入清空旧所有权，写入前后独立复核。任一历史根已存在时，在任何目录创建和写入之前拒绝。部分创建仅允许已取得且身份不变的目录保存必要失败证据，未知或替换目录保留且拒绝写入，不收养旧标记。

主目录和备用目录独立校验；有效备用还须新鲜物理磁盘独立性、当前所有权、路径及截止时间全部通过。失败分类使用固定白名单，备用只能保存UNCONFIRMED，不能替代主证据COMPLETE。监督器持久化入口复用本次Host检查，覆盖claim/sample、Lease/pending/replace及失败结果；未改变Lease身份、等待、续期或资源门槛。私有合成凭据和identity写入同样受保护。Wave/arm绝对截止、330秒退出预留、10秒共享采样及5秒单Docker采样均不变；不重复arm、停止或成功清理。

B023以定义时绑定drift修复，两个原场景均保留。负责人批准一个固定镜像的隔离Ruff容器，实际Ruff0.16.4与锁定版本一致；旧源码B023实际RED。首扫另发现导入格式I001，最小格式修正后，在同一个本轮容器和原180秒预算内再次检查，全目录无缓存Ruff通过；未增资源或重置计时。总97.978秒，正常工作小于120秒，保留至少60秒退出空间，VHDX逻辑/实际分配增长均0，容器退出并保留。宿主未运行第三方Ruff或pytest、未安装依赖。

当前固定源码以[v5合同](factor02_measurement_sources_v5.json)接续，v1/v2/v3/v4及历史Git blob身份保留；准备基准不是最终执行SHA，实际最终SHA与同SHA工程结果由执行回执记录。范围见[FIX-04任务书](../tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-04.md)。本轮源码/离线合同、主备异常、目录生命周期及历史冻结验证结果见本轮回执；当前提交四条完整CI=PENDING_AT_COMMIT，不预填新SHA成功，不为回填自身SHA另造提交。

原361份受保护证据、10个历史停止容器/11卷、stash、backup ref及pytest缓存保留。仅本轮一个Ruff容器获准新建；无新PG、卷、镜像或网络。冻结backend/config/migrations、RSS和ResourceGuard阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，预算不重置。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；ARM_DEADLINE_BINDING=PASS_OFFLINE；FINAL_RECEIPT_STATUS=PASS_OFFLINE；AUTHORIZED_PATH_BINDING=PASS_OFFLINE；HISTORICAL_DIRECTORY_WRITE_BOUNDARY=PASS_OFFLINE；FALLBACK_PERSISTENCE=PASS_OFFLINE。FORMAL_LAUNCHER仅为离线整改结论，工程CI及独立审阅仍待完成；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LAUNCHER_RUNTIME_VERIFIED=NO；FORMAL_PERFORMANCE_ADMISSION=HOLD；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅最终SHA四条完整工程CI及ChatGPT独立审阅。全部通过后才进入拟议BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01负责人批准阶段。策略、Wave和独立批准记录开关均None；不创建拟申请目录、不签发真实ADMITTED、不消费历史授权。镜像完整构建链、依赖来源、Registry manifest仍未完全核验，Windows真实挂载/权限及首次完整collect尚未实测。

---

## 历史性能基线及接续记录（FIX-03原文保留）

<a id="cpd-final-admission-fix-03-current"></a>

# CP-D正式启动器FIX-03：离线整改通过，当前工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-03**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

上一基准2a19d9567b1a06e9232a2d849c586e65ad80100c的Main47383960680、A4-147383960682、A4-247383960731、Publication47383960877均attempt1 FAILURE；8858 passed/0 failed/0 errors/1原有skipped、覆盖率90.04%、2796.16秒只属于该旧SHA。四条失败均为运行合同夹具218/225两行E501，后续Compose/原子发布/前端/浏览器工程步骤未执行，原结论仍HOLD。原始安全JUnit SHA256为963b8fb0c903afe3cac89d4a5f01139dccdb9f19c14c0f83e1bd4e1e1254dc6a。

本轮真实Launcher离线RED复现失败退出截止None、最终备用UNCONFIRMED却返回COMPLETE、未批准C盘主证据路径被接受。修复两行格式后整份22项运行合同模块AST等同原版；Wave截止上下文保留到全部异常保护结束，每arm开始前一次确定单调起点/截止及epoch截止，创建耗时不在monitor重计，正常工作预留原330秒退出预算，超限退出未证实则UNCONFIRMED。最终主证据必须返回完整匹配结果并读回，备用及未知结果不升级COMPLETE；保留真实完成arm且不重复停止、清库或补轮。

正式授权增加独立部署的只读批准范围记录，入口路径由受控源码指定而非普通配置。摘要绑定实际Harness SHA、策略、业务、Wave、有效期、资源预算、五个规范化路径、VHDX稳定身份及物理磁盘身份；先验范围与新鲜物理检查分开。批准记录在激活源码最终SHA产生后独立部署，避免自身SHA循环，实际HEAD精确校验仍保留。父目录必须预先明确准备，启动器不自动创建父目录或回退C盘。APPROVED_POLICY_SHA256=None、APPROVED_WAVE_ID=None、APPROVED_SCOPE_PATH=None，真实运行默认拒绝。

89项标准库unittest通过（原73项+新增16项），两个原失败函数体探针通过，均不是宿主pytest或真实Docker证明。当前新SHA四条完整工程CI=PENDING_AT_COMMIT，实际最终SHA、Run、步骤与结果记录于本轮执行回执；不提前宣称通过，不追填自身SHA重复触发CI。当前来源以[v4固定合同](factor02_measurement_sources_v4.json)接续，v1/v2/v3从原Git blob验证且原manifest不改。范围见[FIX-03任务书](../tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-03.md)。

原FIX-02的37、FIX-01的39、B阶段174及上一CP-D54份证据哈希保持；原10停止容器/11卷、stash、backup ref和pytest缓存保留。冻结backend/config/migrations、RSS及ResourceGuard阈值不变。原始证据仍LOCAL_ONLY；旧波次封闭，不重置预算。

EARLY_LEASE_BINDING=PASS_OFFLINE；ROOT_LEASE_PROTECTION=PASS_OFFLINE；FORMAL_LAUNCHER=PASS_OFFLINE（仅离线）；OWNER_POLICY_APPROVAL=PENDING；WAVE_AUTHORIZATION=PENDING；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LAUNCHER_RUNTIME_VERIFIED=NO；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；FORMAL_PERFORMANCE_ADMISSION=HOLD。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅同SHA完整CI及ChatGPT独立审阅，随后才提交BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01批准申请。镜像完整构建/依赖来源及Registry manifest未完全验证；真实挂载/权限、首轮完整collect仍未实测。激活若产生新执行SHA，须其身份合同和实际工程验收后才能运行；本轮不申请即执行。

---

## 历史性能基线及接续记录（FIX-02原文保留）

<a id="cpd-final-admission-fix-02-current"></a>

# CP-D正式启动准备：FIX-02离线整改完成，工程CI待验证

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-02**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

基准6a31756d1509767272011e5bc2ae2580fdfda563：Main47362915554 attempt1 FAILURE，8837 passed/2 failed/1原有skipped、覆盖率90.04%；A4-147362915570、A4-247362915564、Publication47362915568 SUCCESS。两个旧监督器夹具缺execution_expected，提前退出而未进入目标Docker及清理失败分支；标准库原函数体RED复现KeyError/AssertionError，真实身份及有效截止夹具GREEN，原断言保持。首次历史Docker失败根因不因此改判。

本轮在实际根任务会话/create/claim/dispatch前复核同一可信Lease；创建后失效走原取消API并保留FAILED证据。新增scripts/factor02_wave_launcher.py，完整九轮离线编排复用正式监督器与ResourceGuard，每轮独立Lease，输入输出漂移在DROP前拒绝。73项标准库离线测试通过；原239项pytest及全部工程检查由最终SHA正常CI执行，提交时PENDING，不预填成功或借用旧SHA结果。

候选策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c补齐App/PG命令、合成凭据RO注入、身份、挂载、网络及就绪合同；APPROVED_POLICY_SHA256=None、APPROVED_WAVE_ID=None，真实启动默认拒绝。镜像完整构建/依赖及远端manifest仍无法可信恢复，已准备仅限合成baseline的负责人风险决策申请。Windows实际挂载/权限与首次完整collect时序未实测。

原FIX-01的39、B阶段174及上一CP-D54份证据全量哈希保持；原10个停止容器/11卷、stash及backup ref保留。源码以v3独立固定合同接续，v1/v2历史保持；backend/config/migrations、RSS及ResourceGuard未改。详情和下一波申请见[整改及启动说明](BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_FIX_02.md)，范围见[当前任务书](../tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-02.md)。

LAUNCHER_RUNTIME_VERIFIED=NO；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；READY_FOR_OWNER_AUTH=NO（待同SHA完整CI及独立审阅）。原始证据仍LOCAL_ONLY。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅同SHA四条CI及ChatGPT独立审阅；通过后申请BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01。新Wave/策略/资源/备用卷须独立批准，原波次封闭及预算不重置，本轮不启动性能实验。

---

## 历史基线与接续记录（FIX-01原文保留）

<a id="cpd-final-admission-fix-01-current"></a>

# CP-D正式入口身份绑定整改：离线通过，正式运行继续HOLD

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-01**；检查点 **CP-D / SOURCE_FIXED / CI_PENDING / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

上一正式基准25e01c806f591f2e84bb5b96a39466128b6724ab的Main47314664311、A4-147314664305、A4-247314664304、Publication47314664234均attempt1 SUCCESS；8817 passed、0 failed、1原有skipped、覆盖率90.04%仅属于该旧SHA。本轮新提交CI=PENDING_AT_COMMIT，实际最终SHA、Run及步骤结果由执行回执记录，不追填自身SHA重复提交。

正式main在首次verified_test_url之前读取独立只读执行身份，核验实际HEAD、干净源码、冻结业务及控制实例预期，再精确比较Wave/Run/Business/Harness/App/PG/镜像/策略/配置和原硬截止。全部续期、看门狗、建库前及业务根前复用同一不可变身份。旧三类错配的入口级RED确实到达首次连接替身；新入口负例连接/CREATE/业务dispatch均0。54项标准库离线测试通过（22项正式合同、原32项检查器）；离线夹具不是真实ADMITTED或正式运行证明。

新增版本受控的候选镜像运行合同，启动参数生成器、监督器及App绑定同一策略；APPROVED_POLICY_SHA256=None，普通配置不能批准镜像。镜像本地ID与linux/amd64已只读核对；RepoDigests仅为本地元数据观察，未核验远端Registry manifest。镜像构建来源及全部依赖版本不能由旧R4记录充分绑定，仍NOT_VERIFIED；OWNER_POLICY_APPROVAL=PENDING_REVIEW。原正式外部创建脚本未在已知波次目录找到，已提供最小启动适配函数和接续清单，历史B诊断启动器不冒充正式启动器；完整宿主编排接续仍待确认。

S/C仍同属NVMe Disk1，D为独立SATA Disk0；只读复核D剩余2112909459456 bytes。备用方案按新Wave分别配置主证据与独立D卷；本轮不创建D目录、不重新写入探针。原174份B证据和上一阶段54份证据全量哈希一致，当前10容器/11卷只读盘点；不启动、停止或删除任何资源。

正式源码通过独立v2固定来源合同接续，原三份旧pin及25e01c8历史验证保留。backend/config/migrations与4f78d020一致；RSS函数及ResourceGuard阈值不变。七份旧CP-D报告保留原历史HOLD。本轮细节见[整改结论](BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_FIX_01.md)，范围见[正式任务书](../tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-01.md)，当前固定来源见[v2源码合同](factor02_measurement_sources_v2.json)。

EARLY_LEASE_BINDING=PASS_OFFLINE；FORMAL_IMAGE_POLICY=HOLD_PENDING_REVIEW；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LIVE_EXECUTOR_VERIFIED=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；PERFORMANCE_BASELINE=NOT_MEASURED；READY_FOR_OWNER_AUTH=NO。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；FACTOR-03=NOT_STARTED。

下一步仅独立审阅新源码、镜像证据边界及启动器接续；完整CI成功也不授予运行资格。后续须负责人正式批准策略、新Wave、1PG/最多9个串行App、独立备用卷路径及原8小时预算后，才能进行新鲜资源准入及九臂baseline；本轮不执行。

---

## 此前基线原文（保留历史事实）（本轮之前记录原样保留）

<a id="cpd-final-admission-result"></a>

# CP-D最终静态准入整改：HOLD，等待独立审阅

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01**；检查点 **CP-D / HOLD / OFFLINE_REVIEW_COMPLETE / WAVE_CLOSED**。

[完整审查及七份交付报告](BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_01/CPD_FINAL_ADMISSION_REVIEW.md)已形成。原五份B阶段治理补记与原回执补丁一致，连同正式任务书已在d88e45048c168a70d4579cf16eab4112a0417efb提交推送；下方旧“未提交”描述保留原时点。原始证据仍LOCAL_ONLY。6c7f3e23的8785/0/1、90.04%及四条成功CI仅属于该旧SHA。

独立物理备用卷候选通过：S与C同属NVMe，D属于另一SATA物理磁盘；D空闲2112909459456 bytes，唯一65-byte文件写入/读回/精确删除通过，未配置正式测量器。迁移链静态58 revisions、唯一head=0058_data_publication；未连接数据库、未运行迁移。固定镜像ID匹配linux/amd64，但正式启动配置/白名单批准缺失，镜像默认User/Healthcheck缺失不擅自判PASS。

真实业务提交→claim→execute_claimed_job→因子→候选→原子发布→完成链路已审阅；测量驱动直接调用真实Worker dispatch，不冒充永久Worker daemon已实测。现有Lease最早读取只检查Harness/App/PG身份格式，Harness精确比较在建库前才执行，未证明全部错误身份在首次DB连接前被拒绝。本轮不修改两份固定测量源码，故该正式路径缺口仍HOLD。

新增独立标准库检查器只做只读/离线证据比较，复用原ResourceGuard；不替代正式测量器，不签发Lease、不调用业务入口。32项unittest通过、0失败/错误/跳过，包括15类要求负例及边界/安全测试。正例仅RAM模拟，输出execution_authorized=false/runtime_verified=false。原R6、backend/config/migrations、历史manifest、工作流、阈值及测试断言未改。

新代码最终SHA的CI=PENDING_AT_COMMIT，实际Run/Attempt/步骤/结果由本轮最终执行回执补充，不追填自身SHA再提交。宿主未运行pytest；Ruff本地不可用，交同SHA正常CI执行，不安装依赖。B阶段输出偏差及本轮只读导航的非敏感错误输出均如实披露。

FULL_COLLECT_VERIFIED=NO；正式镜像权威、早期Lease绑定及新的真实运行证据尚缺。PERFORMANCE_BASELINE=NOT_MEASURED；有效样本0/9；业务根0；新Docker资源0；未恢复/创建波次；FACTOR-03=NOT_STARTED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。下一步仅ChatGPT独立审阅及最小准入补强裁决，未经新授权不执行性能实验。

---

## 历史性能基线及接续记录（以下归档前记录原文保留）

<a id="cpd-final-admission-current"></a>

# CP-D最终业务准入：静态整改进行中

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01**；检查点 **CP-D / HOLD / STATIC_REVIEW_IN_PROGRESS / WAVE_CLOSED**。

2026-12-04接续[本轮任务书](../tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01.md)。执行前HEAD、origin/master、GitHub master均为6c7f3e2312992409d8842c3f8daed852206e9f78。五份既有治理补记与B阶段原回执的未提交补丁逐项一致，现纳入本次正式归档；下方“未提交”等文字保留其B阶段结束时的历史语境。

B阶段D0—D4诊断门禁通过，完整collect及正式业务准入仍未验证。8785 passed、0 failed、1原有skipped、覆盖率90.04%及四条成功CI仅属于6c7f3e23；本轮新提交CI=PENDING，不转移旧SHA结果。B阶段输出偏差及历史失败继续保留，原始证据仍LOCAL_ONLY。

本轮仅做独立物理备用卷、正式镜像白名单、合成数据库/迁移、执行者/Lease/collect静态审查及必要离线检查器；不签发ADMITTED Lease、不调用正式collect或业务入口、不创建或启停Docker资源。冻结业务4f78d020及RSS/测量器源码身份不改。

PERFORMANCE_BASELINE=NOT_MEASURED；有效性能样本0/9；业务根0；FACTOR-03=NOT_STARTED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。最终仅可READY_FOR_OWNER_AUTH或HOLD，均不构成性能实验授权。

---

## 历史性能基线及接续记录（以下B阶段记录原文保留）

<a id="rss-b-phase-result"></a>

# RSS B阶段实际结果：诊断门禁通过，输出偏差待独审

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / B_DIAGNOSTIC_GATES_PASS / OUTPUT_DEVIATION_PENDING_REVIEW / WAVE_CLOSED**。

已正式发布八份治理文档，GOVERNANCE_SHA=**6c7f3e2312992409d8842c3f8daed852206e9f78**，父提交afe15cf81b446d1fc0e23ae45ab4533d79d42be2。八份文档此前8/8独审REVIEW_PASS；CI-STABILITY-04=CLOSED，工程CI_HOLD=RELEASED。RSS修复提交仍为afe15cf8，正式测量器、业务源码、测试、依赖及阈值的Git身份均未因治理提交改变，冻结业务基准仍为4f78d02035c55c33bba5f46cbf16a154c1b2ff87。

新治理SHA四条自动CI均attempt1 SUCCESS：Main47278310535、A4-1 Run47278310511、A4-2 Run47278310577、Publication47278310518。Main实际full路由，**8785 passed、0 failed、1原有skipped，3936.76秒，覆盖率90.04%**；FACTOR-02 239/239、Worker40/40、PG17模块4/4通过，旧目标8.239秒。依赖、工作流合同、Ruff、Alembic current=heads=0058_data_publication、Compose、Worker/原子发布、前端/浏览器及ci-opt-01-ci聚合均实际SUCCESS。可选实验Job按原合同SKIPPED，未作为性能验收。安全JUnit SHA256=3d803a5f812ff6f9aba29529d70054d9220b0dd620ca73f7674b79ee6baee8dd。旧afe15cf8 attempt1失败与attempt2复验分别保留；历史PG17根因仍UNCONFIRMED，没有宣称已修复。

负责人已明确将未消费B授权延续至本治理SHA；新鲜D0实际PASS（13.953秒）：宿主可用13.218GiB、Docker15.450GiB/12CPU、Client/Server29.1.3，原8容器均停止、10卷及固定镜像身份保留。Git同步且CLEAN后才开始资源预算。B独立UUID=5c4ef05e-43c0-4409-bf40-c751c1076579；实际新增1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷，无新镜像/网络/端口/额外swap；独立claim已消费并封闭，未使用任何历史波次或预算。

**D1安全边界PASS；D2逐项真实资源探针PASS；D3恰好3轮完整序列PASS；D4两个Lease拒绝PASS。** 三轮耗时4.171/3.672/3.625秒，共享10秒截止未重置；最长命令2.188秒。正式sample_app_rss/parse_app_rss及固定top命令实际调用；三轮RSS均22491136 bytes，记录的top进程数1、KiB转换保持。双容器stats/cgroup、PG及App证据挂载df、PG17参数与控制身份均已验证。D2按真实逐项命令证据验收，D3另核验完整顺序和共享截止，没有额外增加完整采样轮次。

App sampled_memory_current_max_bytes=24616960、recorded_memory_peak_max_bytes=26902528；PG分别123473920、129957888。后者仅表示读取到的memory.peak最大值，不声称完整生命周期峰值无遗漏。宿主观测App启动返回至首次完整序列结束4.406秒，本诊断链小于原10秒等待；容器与宿主monotonic时基不同，不交叉相减，也不据此证明正式业务App的Lease时序。缺失Lease实际等待10.030秒后拒绝；身份完整且新鲜的REVOKED输入0.005秒内拒绝，未签发ADMITTED，业务入口调用0。

监督8次记录、无监督故障/OOM；正常诊断及退出39.422秒，含最终资源身份及证据为**130.781/1200秒**，剩余1069.219秒；预留至少200秒，实际安全退出1.485秒。VHDX逻辑/实际分配最大增长均0，证据低于64MiB。App→PG退出并复核：两者Exit0/PID0/Restart0/无OOM，新容器和独占卷保留；原8容器、10卷、历史证据、stash/backup ref均保全。

**B_STAGE=PASS（真实诊断范围）；OVERALL_RESULT=PARTIAL，待独立审阅本地处理输出偏差。** 准备输入的中文UTF-8授权JSON被旧启动器按GBK读取，预算/claim/资源创建前发生UnicodeDecodeError，工具输出曾出现不含凭据的原始回溯；原始回溯未保存。将本轮新输入改为等义ASCII JSON后继续，前后哈希及语义相等证明保留；该纠正不涉及Docker失败重试、预算重置或资源补建。后续输出捕获于内存，仅保存安全投影。另有本地准备/证据处理错误输出非敏感技术回溯或工具错误：包括差异核对、输入解码和证据处理的Python回溯及工具执行错误，均不涉及凭据或真实Docker stderr；完整处理事实见执行回执。不能把这些输出偏差隐藏成全流程无偏差。

**DIAGNOSTIC_SEQUENCE_VERIFIED=PASS；FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式业务镜像白名单、独立备用物理卷、业务数据库身份、真实业务执行者证据与完整ADMITTED准入未覆盖，故正式CP-D性能准入仍HOLD。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED，未开始新/旧性能波次或FACTOR-03。

本节是B结束后的五份治理补记，**未提交、未推送、未为追填自身SHA触发新CI**；上述CI只属于已发布治理SHA，不代表这五份新补记已执行pytest。当前HEAD/origin/master/GitHub master已同步，工作区因五份补记DIRTY，暂存区空、untracked为0；原始现场证据仍LOCAL_ONLY。仅运行原24项标准库离线检查（全mock、零真实Docker调用），未在宿主运行pytest/Ruff或安装依赖。下一步交ChatGPT独立审阅本轮证据、输出偏差和正式准入缺口；不自动执行后续实验。



---

## B结束前历史记录（以下原文保留）

<a id="rss-b-phase-baseline"></a>

# RSS B阶段：治理正式发布及真实采集链路验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / GOVERNANCE_PUBLICATION_PENDING / B_NOT_STARTED / WAVE_CLOSED**。

2026-12-04负责人任务书确认：**GOVERNANCE-CLOSEOUT-01=REVIEW_PASS；CI-STABILITY-04=CLOSED；ENGINEERING_CI_HOLD=RELEASED**。八份治理文档8/8已独立审阅，历史内容保全；本次按授权准备正常提交和推送这八份文档，非治理源码、测试、依赖及安全阈值保持原身份。

发布前正式基准为 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2**。该SHA的Main47061952107 attempt2及三条辅助CI通过；8785 passed、0 failed、1原有skipped、90.04%仅属于该SHA。**新治理提交CI=PENDING，尚无新提交实际结果，不预填新SHA或将旧CI归属新SHA。** 历史attempt1失败保留，历史PG17根因UNCONFIRMED；RSS实际故障根因CONFIRMED、正式修复PASS。

下一执行步骤为本B阶段G1治理发布→G2新SHA四条工程CI→核对新SHA授权适用范围→新鲜D0→D1—D4→安全退出。原B_PLAN及历史准备副本原样保留；其“首次CI”旧门禁的接续依据为本轮负责人已审阅工程条件和新治理SHA实际CI，不改写原attempt1。新SHA如不在旧授权明确范围内，集中申请一次授权延续，资源数量及预算不增加。

**B=NOT_STARTED，D0—D4=NOT_MEASURED，B claim未创建、1200秒预算未启动。** D1前必须Git同步/CLEAN、新SHA必需CI通过、授权有效、新鲜D0通过及正式源码/固定镜像身份符合。仍限新1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷；无额外swap/新镜像/新网络/端口；总1200秒含创建及退出、至少200秒退出预留、最多3轮完整采样、单命令5秒/每轮共享10秒、原Lease等待10秒；失败停止、不替换、不补轮。原资源、证据、stash及backup ref保留。

**FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式性能准入与诊断兼容性分别验收；业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。本轮不开始正式性能波次或FACTOR-03。



---

## 发布前历史记录（原文完整保留，当前执行以上方入口为准）

<a id="factor02-governance-closeout-baseline"></a>

# FACTOR-02最新验收维度：工程复验通过，性能未测

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-GOVERNANCE-CLOSEOUT-01**，本轮仅治理收口，状态 **DOCUMENTS_UPDATED / INDEPENDENT_REVIEW_PENDING**；检查点 **CP-D / ENGINEERING_REVALIDATED / RSS_B_ADMISSION_PREPARATION / WAVE_CLOSED**。

当前正式SHA：**afe15cf81b446d1fc0e23ae45ab4533d79d42be2**。本地HEAD、origin/master与GitHub master一致；本轮八份治理文档尚未提交，不制造新SHA，不触发CI。以下CI结果只属于该正式提交，不能当作本轮未提交文档已运行pytest的证明。

Main [47061952107 attempt 2](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107/attempts/2)已完整SUCCESS：实际pytest **8785 passed、0 failed、1原有skipped，3755.58秒，覆盖率90.04%**。原PG17目标实际通过8.050秒，同模块4/4；FACTOR-02 239/239、Worker40/40、既有治理合同97/97通过。安全JUnit SHA256 **e6933e6a6dec068ae6a38eacba1ad926a8883b2b5835c31624e9d97438681e6c**；XML含重复显示身份，不把10923条XML记录当作pytest实际测试数。

Ruff PASS；Alembic current=heads=0058_data_publication；Compose配置/构建、单/双Worker队列及独立原子发布、前端测试/构建、浏览器合成验收、完整路由和ci-opt-01-ci聚合均实际SUCCESS，无强制验收步骤被跳过。三条同SHA关联工作流均为原attempt1 SUCCESS：[A4-1 47061952024](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952024)、[A4-2 47061952101](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952101)、[Publication V1.3 47061952065](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952065)。

历史[Main attempt 1](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107/attempts/1) FAILURE、8784 passed/1 failed/1原有skip及原PG17失败记录保留。当前复验PASS、历史失败未复现，**HISTORICAL_ROOT_CAUSE=UNCONFIRMED；ROOT_CAUSE_CONFIRMED_FIXED=NO**。未修改该PG17实现或测试来取得绿色，唯一一次完整重跑授权已消费，不再触发。A1_REPORTING_BLOCKER=RESOLVED，旧current/peak统计更正和原始证据继续保留。

RSS-COMPAT-01的A阶段PASS，正式RSS修复已在afe15cf8提交并完成同SHA四条工程CI验收。依负责人本轮任务书登记：B条件式授权的**前置工程条件已满足**；当前仅B阶段准入准备，**B=NOT_STARTED，D0—D4均未在本B阶段执行，D2/D3/D4未完成**。不把A诊断或工程CI成功当作完整RSS现场采集验收。FULL_COLLECT_VERIFIED=NO，FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。

下一任务登记为 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**，待本轮独立审阅后接续，不自动执行。仍须按既有B计划核对Git同步/CLEAN、源码及固定镜像身份、新鲜D0资源准入、独立UUID/claim与监督退出能力；资源数、CPU/内存、1200秒含创建/退出预算、原更严格200秒退出预留、最多3轮采样、Lease拒绝及失败停止规则保持。原计划“首次CI”等旧文字保留历史，本轮工程验收依负责人最新任务以实际attempt2结果登记，不能把旧attempt1改写成成功。当前DIRTY，本轮不提交；只有独审后获准发布治理文档并满足原执行条件，才可接续B。

Main的capacity/authorize/lookup-tail-attribution等实验Job、A4-1 isolated-baseline、A4-2 laboratory/a42-acceptance-gate、Publication candidate-performance均SKIPPED，不能写成容量或性能实验PASS。Main test中既有M16容量数据捕获已执行，属于原工程路由；不替代上述跳过的实验，更不计为FACTOR-02性能样本。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。正式性能有效样本 **0/9**、PERFORMANCE_BASELINE **NOT_MEASURED**，业务根0、B未启动、FACTOR-03未启动；原波次/预算不重置，历史容器、卷、证据及备份不动。

当前仓库文档内容可用于接续，但本轮按要求未提交/推送；新的远端clone尚不能取得这些工作区新增文字，需独审后决定正式发布。原始本地诊断证据仍LOCAL_ONLY，不声称已跨电脑完整归档。本轮仅静态链接/锚点/入口及diff检查；本轮治理pytest与Ruff均未执行。


| 验收维度 | 当前状态 |
|---|---|
| RSS代码修复 | PASS，afe15cf8当前工程范围 |
| Main CI | PASS，47061952107 attempt2 |
| 同SHA四条关联CI | PASS；仅Main重跑，另三条原attempt1 |
| 历史PG17根因 | UNCONFIRMED，未宣称修复 |
| RSS A阶段 | PASS |
| A1报告口径 | RESOLVED |
| RSS B阶段 | NOT_STARTED；新鲜D0及D2—D4未完成 |
| 正式性能测量 | NOT_MEASURED |
| 有效正式性能样本 | 0/9 |

原统计更正：总256记录、App/PG有效255/256。App sampled_memory_current_max_bytes=292491264，recorded_memory_peak_max_bytes=294645760；PG分别137314304/140374016。旧max_cgroup为memory.current采样最大值；两类指标不能混用，不声称完整生命周期峰值。两项均按原合同分别核对未超限，OOM0/监督故障0；原始数据及旧回执不改。

[当前任务](../tasks/README.md#factor02-governance-closeout-current) · [下一阶段任务书](../tasks/BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md#rss-compat-01-b-phase-next)

---

## 历史性能基线及接续记录（旧结论保留原时点）

<a id="ci-stability-04-attempt2-pending"></a>

# Main attempt2执行检查点及证据读取限制

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / CI_IN_PROGRESS / INDEPENDENT_REVIEW_PENDING / WAVE_CLOSED**。

Run47061952107的**attempt2 / afe15cf81b446d1fc0e23ae45ab4533d79d42be2 / in_progress**已由实际API确认。负责人手动Re-run all jobs仅一次，原完整复验授权已消费，不得再次触发；另外三条原同SHA attempt1仍SUCCESS。初始四个主工程Job均为新ID，符合整轮重跑任务集合，但最终完整路由、pytest、原PG17节点、覆盖率及聚合门禁尚未取得，不能认定PASS。

当前读取限制：Job列表及attempt2专属列表持续TIMEOUT；单Job步骤查询返回空列表或TIMEOUT，不能用陈旧queued快照当作当前执行状态。Run元数据仍可读且in_progress，不将读取失败推断为CI测试失败或Actions已发生基础设施故障。已保存Run/attempt/SHA、四个主Job ID、原失败工件及各次只读观察；后续只恢复同一Run/attempt2查询，不补跑、不自动重试工作流。下方排队及手动等待内容保留为较早历史。

A1资源统计口径问题已按原合同核查解除，原始current/peak更正及1+4项JUnit哈希事实保留；历史PG17根因仍UNCONFIRMED。治理八份文档留在工作区，未提交/推送；源码、测试、RSS、历史pin及安全门槛未改，本轮无宿主pytest/Ruff或本地PG17重测。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。最终工程门禁CI_HOLD，B未准入/未启动，业务根0、样本0/9、性能NOT_MEASURED。下一步等待并核验本attempt实际最终结果，不改变B原新SHA四CI条件，不启动性能或FACTOR-03。

[接续任务](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 此前基线原文（之前检查点原文保留）

<a id="ci-stability-04-attempt2-current"></a>

# Main attempt2真实调度检查点

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / MAIN_ATTEMPT2_IN_PROGRESS / WAVE_CLOSED**。

负责人手动确认的唯一一次Re-run all jobs已由GitHub生成attempt2，Run47061952107 / afe15cf81b446d1fc0e23ae45ab4533d79d42be2，最新工作流in_progress，原一次授权已消费。四个新主Job已出现：test144731860952、lookup-diagnosis144731861183、dependency-audit144731861321、workflow-contracts144731861617；初始任务集合符合整轮重跑，最终路由/完整pytest/目标节点/聚合门禁仍待实际结果，不能提前PASS。此前API仍attempt1/空Job的排队观察保留为调度过渡历史。

两次Job列表读取超时不等于CI失败；只恢复同Run只读查询，未重复触发。A1资源报告口径已更正解除，历史PG17根因仍UNCONFIRMED；原attempt1失败、三条辅助SUCCESS及历史工件不改写。无代码提交、源码/测试修改、新本地Docker资源或PG17重测。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B未准入/未启动，业务根0、样本0/9、性能NOT_MEASURED，最终工程门禁暂为CI_HOLD。以下触发前/排队中记录均保留其历史语境。

[接续任务](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 此前基线原文（前一检查点原文保留）

<a id="ci-stability-04-resume-01-live"></a>

# Main复验实际触发检查点

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / CI_IN_PROGRESS / WAVE_CLOSED**。

负责人已确认在原GitHub页面执行Re-run all jobs仅一次；原Run47061952107进入queued，SHA仍afe15cf81b446d1fc0e23ae45ab4533d79d42be2，新的run_started_at为2026-12-04T00:55:52Z。原一次完整复验授权已消费，不得重复触发。当前API暂仍报告attempt1、jobs为空；预期attempt2尚待实际API/任务列表确认，不预填整轮范围或成功结果。A1资源报告口径问题已解除，原失败、旧工件及统计更正保留；历史PG17根因UNCONFIRMED。

后续只监督同一Run，实际queued/in_progress不代表完整CI通过。没有新提交、源码/测试修改或本地Docker资源；治理未提交。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B未启动，业务根0、样本0/9、性能NOT_MEASURED。下方手动等待段落为触发前历史，当前以本节为准。

[接续任务](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)

---

## 此前基线原文（触发前记录保持）

<a id="ci-stability-04-resume-01-baseline"></a>

# CI-STABILITY-04接续：资源统计更正及A1解除（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / WAITING_MANUAL_FULL_CI_RERUN / CI_HOLD / WAVE_CLOSED**。

正式SHA仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，本地HEAD、origin/master及GitHub master一致。Main47061952107仍attempt1 FAILURE，A4-147061952024/A4-247061952101/Publication47061952065仍同SHA attempt1 SUCCESS；未触发新CI或提交。历史8784 passed/1 failed/1原有skip、90.04%保持历史归属，不当作新结果。

ChatGPT已独立审阅原始资源及JUnit，本轮只读复核一致。总记录256，App/PG有效采样255/256、OOM均0。App sampled_memory_current_max_bytes=292491264、recorded_memory_peak_max_bytes=294645760（差2154496）；PG分别137314304、140374016（差3059712）。旧max_cgroup对应memory.current采样最大值，不能当作完整生命周期峰值；memory.peak本次只表示原始记录读取到的内核高水位最大值。原始数据、旧回执及JUnit未改，两份JUnit仍1 passed/4 passed且哈希匹配；未重新测试PG17。

原CI-STABILITY-03第2.1/9/14节、负责人授权、claim及监督配置已核对：App/PG各2CPU、4GiB/3GiB，无额外swap，App RSS<2.75GiB、临时监督current<各90%内存；两类内存指标分别比较均未超限。1544.765/1800秒，退出剩255.235秒，配置预留200秒高于授权最低180秒；VHDX两类增长0、监督故障0，Exit0/PID0/Restart0/无OOM，资源保留。原A4未另外设置数值化最大相邻采样间隔，监督采样后等待5秒，实际最大间隔6.406秒；不将该等待误读为5秒硬间隔，也不改变原5秒Docker/10秒共享采样及Lease合同。

REPORTING_METRIC_DEFECT_CONFIRMED=YES，REPORTING_METRIC_CORRECTED=YES，RAW_RESOURCE_EVIDENCE_VERIFIED=PASS，ORIGINAL_RESOURCE_CONTRACT_VERIFIED=PASS，RESOURCE_LIMIT_VIOLATION=NO，HISTORICAL_JUNIT_VERIFIED=PASS，**A1_REPORTING_BLOCKER=RESOLVED**。依据负责人本轮授权解除报告口径阻塞，无需再次确认；不将该报告缺陷归因为原PG17失败，HISTORICAL_ROOT_CAUSE=UNCONFIRMED。

原一次完整Main复验授权尚未消费。现有gh未找到；GitHub连接器只支持失败Job/单Job重跑，未调用；已连接Chrome在附加官方Actions页时返回客户端network policy要求，未重试绕过、升级软件或更改配置。当前仅为执行渠道待接续，已提供官方页面的Re-run all jobs手动交接；负责人执行后沿同一Run/attempt2监督，不重复触发、不重跑辅助CI。

本轮只更正报告投影及追加治理，保留此前七份工作区内容和全部历史决定；没有生产源码、测试、RSS、安全阈值或manifest变更，没有新提交/推送。原8停止容器/10卷、历史claim及预算、证据、缓存、stash及backup ref保留。GOVERNANCE_PYTEST=NOT_MEASURED，链接/锚点/任务入口及diff检查按实际结果另记。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B原新SHA四CI等条件保持，同SHA复验不能自动替代；B_CLAIM_STARTED=NO，B D0—D4均NOT_MEASURED。业务根0、样本0/9、性能NOT_MEASURED，不进入FACTOR-03。

[接续任务](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md) · [当前状态](../../PROJECT_STATUS.md#ci-stability-04-resume-01-current)

---

## 以前基线记录（完整保留）

<a id="ci-stability-04-baseline"></a>

# CI-STABILITY-04原始证据复核（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04**，检查点 **CP-D / EVIDENCE_INCONSISTENT / INDEPENDENT_REVIEW_PENDING / CI_HOLD / WAVE_CLOSED**。

正式基准仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2；本地HEAD、origin/master与GitHub master一致。原Main47061952107 attempt 1 FAILURE，另三条同SHA attempt 1 SUCCESS；本轮没有重跑、提交、推送或新CI，不将原8784 passed/1 failed/1原有skip、90.04%归为新结果。

A1直接解析原始JUnit：单节点1 passed、完整模块4 passed，原目标执行两次均通过；两份指定SHA256一致。原256次监督样本、最大间隔6.406秒、1544.765/1800秒及安全退出事实匹配。但上一轮回执及治理文字将App/PG cgroup峰值写为292491264/137314304 bytes；这些数字对应memory.current采样最大值，原始memory.peak记录最大值实际为294645760/140374016 bytes。两类值均低于原资源门槛，没有发现OOM或资源超限；指标标签不能混用。按本任务A1“统计结果不符时停止”要求，标记EVIDENCE_INCONSISTENT（报告指标口径），保留原始证据和旧回执，等待独立审阅，不自行将该差异豁免为通过。

原8停止容器/10卷、64份RSS证据、11份历史波次文件、RSS源码及忽略缓存核验保留；原claim已消费并封闭，不重用预算。历史PG17精确阶段、断言和根因仍UNCONFIRMED，本轮未执行本地PG17或任何pytest/Ruff，未修改正式源码、测试、冻结身份或安全插件。GitHub插件只有失败Job/单Job重跑接口，未调用；浏览器打开原Run超时、未取得完整重跑入口，未误用部分重跑代替整轮复验。

本轮只追加治理交接，保留全部既有未提交内容，不为补记制造提交。B原条件式授权保持，尚需独立审阅处理证据口径及原新SHA四CI准入条件；同SHA复验也不能自动替代该条件。本轮B D0至D4均NOT_MEASURED，B_CLAIM_STARTED=NO。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。下一步交ChatGPT独立审阅指标口径差异，解除A1门禁并确认受支持的完整重跑入口后再接续同一任务；不自动启动B、正式性能或FACTOR-03。

[当前状态](../../PROJECT_STATUS.md#ci-stability-04-current) · [本轮任务](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04.md)

---

## 此前基线原文（保留历史事实）

<a id="ci-stability-03-result-baseline"></a>

# FACTOR-02 / CI-STABILITY-03 实际定向结果（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-03**，检查点 **CP-D / PG17_NOT_REPRODUCED / INDEPENDENT_REVIEW_PENDING / CI_HOLD / WAVE_CLOSED**。

正式SHA仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2。原Main47061952107 attempt 1 FAILURE、8784 passed/1 failed/1原有skip、90.04%及另三条SUCCESS保持；没有新提交、推送或CI，不把本地通过改写为历史失败已修复。

本次新鲜宿主可用13850861568 bytes（约12.90GiB），Docker Linux/12CPU/15.45GiB，满足原启动门槛后才使用已批准独立资源。UUID b8f47434-b52a-4410-a20c-904030cc6a1a，新1App/1PG17/1独占卷；固定镜像、2CPU4GiB+2CPU3GiB、无新网络/端口/额外swap，App非root/只读根/CapDrop ALL/no-new-privileges，PG网络none，marker及物理身份验证后仅运行原owned合成测试。

原目标一次通过，原四项完整模块一次全部通过，共5次真实PG17调用、0失败/skip，目标实际执行2次。独立命令24.609秒，模块命令35.578秒；安全JUnit分别1/1、4/4。目标首次stabilize为[false,true]，模块内目标[true]；四表统计完整、观测活动autovacuum数0，最终统计身份及fresh/cached摘要稳定，C0 custom/C1 generic模式、结果一致性和全部原负例通过。默认窗口出现autoanalyze可见性变化并按原合同fallback，不等于确认原CI根因。**历史失败NOT_REPRODUCED，具体阶段/断言/根因仍UNCONFIRMED**，未证实正式实现或测试缺陷。

本地最初单节点/模块调用停在pytest收集，未执行测试体；有限收集诊断将FileNotFoundError定位到pytest捕获模块，标准sys捕获参数下同一原测试正常完成。仅本地执行参数变化，安全插件、原测试和CI工作流未改；不把该本地兼容现象当作原CI原因。另有一次只读导入探针达到5秒超时，保留该失败，未将其计为PG17通过。局部固定阶段投影属于临时诊断，失败阶段经CI安全工件取得仍NOT_MEASURED。

资源总时钟1544.765秒（1800秒上限，退出时剩余255.235秒），256次监督样本，实际最大间隔6.406秒；VHDX逻辑/分配增长0，App RSS峰值237490176 bytes，App/PG cgroup峰值292491264/137314304 bytes，未OOM、监督无故障。已按App→PG停止，两者Exit0/PID0/Restart0，容器和卷保留；原六容器/九卷及证据/缓存/备份继续保护。本轮资源授权及claim已使用，不能重建同一环境或重置预算；原历史波次不恢复。

按原任务书无可证实缺陷时不强行改测试或制造提交的分支停止，正式源码/测试、RSS、ResourceGuard、历史协议及pin均未改。RED/GREEN、扩大回归、Ruff及新SHA四CI NOT_MEASURED；治理接续仍在工作区，待集中处理，不为补记重复触发CI。B原条件式延续授权仍有效但前提未满足，B未开始。下一步交ChatGPT独立审阅实际5次调用及原失败，明确后续是否授权一次同SHA完整Main CI复验，或明确诊断补强范围；本轮不自行重跑。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；业务根0、有效样本0/9、性能NOT_MEASURED。FULL_COLLECT_VERIFIED=NO，FORMAL_FALLBACK_VOLUME=NOT_VERIFIED，不进入FACTOR-03或正式性能波次。

[专项任务](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-03.md)

---

## 历史开工及资源等待记录（以下原文保留）

<a id="ci-stability-03-baseline"></a>

# FACTOR-02 CP-D / CI-STABILITY-03（2026-12-03）

唯一主任务BIZ-PERF-FACTOR-02；当前RESOURCE_DEFERRED / CI_HOLD / WAVE_CLOSED。
基线afe15cf81b446d1fc0e23ae45ab4533d79d42be2，业务冻结4f78d02035c55c33bba5f46cbf16a154c1b2ff87。
原Main47061952107 attempt 1失败：8784 passed、1 failed、1原有skip、90.04%，目标actual_pg17节点8.104秒，精确阶段/断言/根因UNCONFIRMED；安全JUnit SHA256匹配3a807b5cc9b949a0b51dd56769c190e9b53296aa0369524c52f016a6f302a66b，安全错误汇总无匹配节点。另三条辅助CI成功，后续未执行工程步骤不能记PASS。原失败不重跑或覆盖。

RSS正式源码及历史业务/统计/计划合同未改；原239项FACTOR-02、Worker40及治理97项仅为afe15cf8已验证范围，不归为本轮尚未执行结果。本轮仅完成调用链审阅及安全阶段投影准备，实际PG17/RED/GREEN/新CI均NOT_MEASURED，无证据确认生产诊断缺陷。

负责人批准本轮1App/1PG17/1卷、2CPU4GiB+2CPU3GiB、1800秒含至少180秒退出；目标最多10次、修复前最多3次；原B授权条件式延续至新SHA。创建前当前宿主可用5525151744 bytes，低于10GiB；Docker Linux29.1.3/12CPU/16589733888 bytes，固定镜像一致，六旧容器停止及九卷保持。临时启动器创建前退出，资源claim不存在，新容器/卷0，资源预算未启动，不将当前阻塞归为原CI原因。

五份原补记及缓存/源码、原波次11项证据完整保护；本轮材料及必要LF测试副本只在指定S盘LOCAL_ONLY。RSS缺失Markdown回执仍受此前策略拒绝限制，未重试绕过。治理接续留在工作区，未制造无修复提交或新CI。B尚未执行，仍需实际整改、新SHA四CI成功、RSS不变和新鲜D0；FULL_COLLECT_VERIFIED=NO、FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN；原波次封闭，预算不重置，业务根0、有效样本0/9、PERFORMANCE_BASELINE NOT_MEASURED。恢复足够可用内存后接续[专项任务](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-03.md)，不进入FACTOR-03。


### CI-STABILITY-03接续资源复查（2026-12-03）

负责人要求沿未使用授权接续。本地HEAD、origin/master、GitHub master仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，当前仍只有治理接续差异。新鲜只读检查：宿主实际可用内存1784983552 bytes（约1.66GiB），未达10GiB；Docker Linux可达、12CPU/16589733888 bytes，六个历史容器均未运行、九卷仍在，VHDX身份不变。上述是本次复查，上文5.15GiB为前一次观察。保持RESOURCE_DEFERRED/CI_HOLD；PG17复现及B均未启动，资源claim不存在、原1800秒预算未启动，新资源/测试/提交/推送均0。不降低门槛、不重建准备工具或重启历史容器；待宿主可用内存实际达到10GiB后，在既有授权范围内复核接续。原PG17根因仍UNCONFIRMED，性能NOT_MEASURED。

---

## 历史基线（以下原文保留当时事实）

<a id="rss-compat-01-baseline"></a>

# FACTOR-02 CP-D / RSS-COMPAT-01（2026-12-03）

当前状态 **RSS_CODE_TARGETED_PASS_CI_HOLD / WAVE_CLOSED**，唯一主任务BIZ-PERF-FACTOR-02。起点c859321399830c628c37f118dfa41427009aee55，四条首次CI SUCCESS、8734 passed/0 failed/1原有skip、90.04%。这些不是本次新SHA结果；测量监督器本轮已改变，不再宣称与f4baf2ad完全一致，业务冻结4f78d020不变。

RESUME-06独立审阅PARTIAL_WITH_HOLD：D0/D1通过，D2部分，D3/D4未完成。宿主预装pytest执行和nodeids/stepwise忽略缓存写入偏差正式补记，未安装依赖/修改生产源码。旧证据不改；本轮宿主仅标准库/Git/Docker，正式测试交隔离环境或Actions，缓存前后大小/mtime/hash独立验证。

A已批准且实际PASS。新诊断UUID c399f861-5fad-4cc7-a8d9-4f67f35a9f10：旧top -eo rss返回1/172ms，stderr65字节及SHA256 e6c2b6078fe8c0e47be00f553dd4f0ab861a8dd6571d7e1e58c5e8b08a7dcfff与RESUME-06一致。内存白名单匹配确认Docker缺少PID列拒绝；不保存原文/argv。top -o pid,rss返回0/156ms，3进程RSS45973504 bytes；/proc父子/线程辅助核验通过，RSS单位KiB乘1024，不用cgroup/stats/历史峰值替代。历史两个波次首次故障仍UNCONFIRMED。

A仅1App无卷/网络/端口，2CPU/4GiB/无额外swap；只2次top，外层5.703秒内含安全退出，至少90秒预留、VHDX两种增长0，Exit0/PID0/无OOM并保留。正式最小修复仅监督器/原离线测试；严格PID/RSS/唯一PID/正总量，新命令故障仍top_rss/APP/CONTAINER_RESOURCES，确认固定错误为TOP_INVALID_FORMAT，未知仍OTHER。原188项保留，标准库RED 0/6通过、GREEN6/6；正式pytest/Ruff/工程CI待本次SHA，未预填成功。

B条件式授权已批准，但当前尚未执行；必须新SHA四条CI成功和新鲜准入后创建新1App/1PG/1卷、1200秒含至少180秒退出，最多3轮共享10秒，补齐App df及两种Lease拒绝。原5秒/10秒/2.75GiB/90%规则不变。D2—D4本轮B结果NOT_MEASURED，FULL_COLLECT_VERIFIED=NO、FORMAL_FALLBACK_VOLUME=NOT_VERIFIED、LIVE_ADMISSION=NOT_VERIFIED。

原两波次封闭，原8小时预算不重置，无新性能波次/业务根任务/有效样本。PERFORMANCE_BASELINE=NOT_MEASURED、0/9；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN。证据仅指定S盘仓库外RSS_COMPAT_01目录LOCAL_ONLY。见[专项任务](../tasks/BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md)。


### 本次CI实际结果（afe15cf8 / 首次attempt 1 / CI_HOLD）

修复提交 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2** 已正常推送master。
[Main47061952107](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107) FAILURE；
[A4-147061952024](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952024)、
[A4-247061952101](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952101)、
[Publication47061952065](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952065) SUCCESS。
完整pytest **8784 passed、1 failed、1原有skipped、829 warnings，3692.84秒，覆盖率90.04%**。
脱敏JUnit确认FACTOR-02 **239/239**、Worker **40/40**、治理合同 **97/97** 通过；
旧188项保留、新增51项。唯一失败为
`tests/integration/test_tail_stability_pg17_a4232.py::test_actual_pg17_catalog_digests_and_fresh_cached_plans_are_stable`，
与此前conditional-table节点不同。安全错误工件没有匹配该节点的记录，精确原因UNCONFIRMED，
不将其他节点RuntimeError归因于它。未改该测试/实现，未追加本地复现或重跑CI。

工作流合同、依赖审计及lookup诊断成功；全量pytest失败导致Ruff、后续迁移current/heads、
Compose配置/构建、Worker/原子发布独立验收及前端后续步骤NOT_RUN，聚合ci-opt-01-ci FAILURE。
本次仅RSS定向通过，整体验收保持CI_HOLD。B条件未满足，实际D0/D1—D4均NOT_MEASURED，
新B容器/卷0、B预算/claim未启动，准备副本不算现场执行；A容器已停止并保留。
性能仍NOT_MEASURED、业务根0、样本0/9，无新性能波次。

本次CI结果在工作区集中补记供独立审阅，不再提交/推送以触发额外CI；已推送源码保持afe15cf8。
原始证据仍LOCAL_ONLY。工具输出曾完整显示一次短期签名工件下载链接，未写入仓库或证据文件；
后续只保存工件ID/hash/脱敏摘要，不重复展示。Docker原始stderr/argv/秘密未落盘。

---

## 历史基线（以下为原日期事实，不是当前执行指针）

<a id="resume-06-baseline"></a>

# FACTOR-02 RESUME-06 实际Docker兼容性检查点（2026-12-03）

唯一主任务BIZ-PERF-FACTOR-02，当前CP-D / RESUME-06 / DOCKER_TOP_COMPATIBILITY_HOLD / WAVE_CLOSED。b5e20d524a4f96662c94c29a17e5bcf6ad51afda四条首次CI SUCCESS：Main46932825130、A4-146932825136、A4-246932825169、Publication46932825177；完整8734 passed/0 failed/1原有skip、90.04%，治理97；Worker40/FACTOR-02 188为上一已验收SHA。仅归属原SHA，不冒充本次提交结果，不重跑旧CI。

RESUME-05独立审阅保留P1执行治理FAIL：120秒授权、128.187秒实际、超8.187秒；旧E2失败事实不变。ChatGPT于12月3日独立确认Docker恢复，本轮仅新鲜D0及获准诊断，不重启或进行E0排查。

| 项目 | 实际结果 |
| --- | --- |
| 工程/源码身份 | 当前起点b5e20d5；测量内容f4baf2ad、冻结业务4f78d020；五个保护源码raw SHA256及Git Blob匹配、未改 |
| V3接续 | 原脚本及RESUME-05副本不变；本次仅HEAD赋值变化，函数体原样；副本SHA256 4f8c70ca3827fcd8a8dc47b22e6125efc4c2cbb2725523dbc1b628dd6071e309；原24项标准库测试通过 |
| D0 | 唯一完整执行PASS，含外层收口6.562秒；600秒独立时钟未重置，claim保留 |
| Docker | Client/Server29.1.3、desktop-linux、Linux/amd64、cgroup v2、overlayfs；12CPU、16589733888字节内存（15.45GiB） |
| 宿主/VHDX | 可用RAM17191010304字节；VHDX稳定物理卷/device/inode匹配，逻辑及实际分配各39113981952字节；卷空闲433285459968字节，S证据卷空闲433285455872字节 |
| 镜像/卷风险 | 固定App 449a25e2及PG40865bc8完整SHA256匹配；App无声明卷，PG唯一data声明卷被新独占卷覆盖，无匿名附加卷 |
| 负责人授权 | 明确批准本轮1App（2CPU/4GiB）/1PG（2CPU/3GiB）/1卷，无额外swap、新镜像或新网络，1200秒含退出；不是新性能波次授权 |
| 诊断资源 | UUID cee69bd6-d973-4cf3-bc77-a535e9790cfc；App c24c97f633676f3190a2a37eb7df0faa1b5a9cc2ab11aa78aee6fd459b0c20a4；PG 0ddcd096ea97495adc07c642f48e769ea3b8f11564670b3f4a8c61bb22e795f0；独占卷space-f02-diag06-data-cee69bd6 |
| D1 | PASS；App实际10001:10001/PID1/capability0/no-new-privileges1，rootfs只读、最小只读源码与独立证据挂载；PG network none、App共享PG网络、无hostport、private cgroup/独立PID；无正式业务入口 |
| PG控制 | 17、独立system_identifier/诊断marker，shared_buffers536870912/work_mem4194304/max_connections20/autovacuum on；仅四个预期控制/模板数据库，无业务schema |
| stats | 正式双容器命令成功，1156ms；完整ID、CPUPerc、MemUsage及quantity解析通过。失败发生时已在途，返回后未发起后续正常命令 |
| App/PG cgroup | 监督子命令各203ms，原parse_cgroup成功；App current33206272/peak35053568，PG current144916480/peak156991488字节，usage_usec有效、均无OOM；不冒充完整有序序列 |
| PG df | 监督子命令203ms、原两行整数解析成功，可用989007048704字节；App df NOT_MEASURED |
| 首次正常失败 | 01:45 UTC，监督线程top_rss / APP；正式docker top参数-eo rss返回1，ValueError/F02_DOCKER_UNAVAILABLE，156ms、5000ms上限；stderr_class OTHER，stdout0/stderr65字节，SHA256 e6c2b6078fe8c0e47be00f553dd4f0ab861a8dd6571d7e1e58c5e8b08a7dcfff；无原文/凭据 |
| D2/D3/D4 | D2 PARTIAL（top FAIL）；D3首轮因并行监督失败而中止、完整成功0/最多3轮；共享10秒deadline实际设定但未完成完整时序验收；首次/稳态总时长和RSS NOT_MEASURED；Lease两负例NOT_MEASURED |
| 启动片段 | 以资源预算起点为零：PG start返回1.734s、只读查询4.203s、App start返回4.875s、App ready5.016s、首次宿主采样5.813s、stats完成7.000s；主机单调时间及UTC对应保留，不与容器单调时钟混算 |
| 失败保护/退出 | 首次正常失败后不重试、不替换命令、不继续采样；App→PG均Exit0/PID0/无OOM/RestartCount0；停止及证据步骤1.297s，执行器含再次退出确认9.063s；最终资源存在性证据于总时钟99.875s完成，全部小于1200s |
| 资源预算 | 正常工作绝对截止1000s、至少200s退出预留（不低于180s）；逻辑/实际分配增长各0字节，诊断阶段证据小于1MiB/64MiB；无阈值降低。RSS未知即停止，完整资源门禁不记PASS |
| 历史现场 | 三个指定旧容器完整ID/镜像/波次匹配，仍为原Exited1/255/255，两旧卷仍在；新两容器和卷全部保留。三组1280份历史文件及原波次11项索引大小/mtime/hash不变；stash/backup ref保持 |
| 正式准入 | FULL_COLLECT_VERIFIED=NO；FORMAL_HOST_PREFLIGHT=NOT_VERIFIED；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED；LIVE_ADMISSION=NOT_VERIFIED。两个S盘目录不冒充独立物理卷，诊断App不冒充正式命令身份 |
| 性能 | BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED；两旧波次和8小时预算不改，新性能波次未启动/未授权 |

已确认范围是当前环境对正式top_rss调用真实返回非零，源码位置为scripts/factor02_supervisor.py的RSS采样语句；具体Docker/参数/环境原因没有安全原文或分类证据，仍UNCONFIRMED。更不能把本次现象认定为历史首臂CONTAINER_RESOURCES失败的唯一根因，或宣称原问题已修复。建议独立审阅后仅针对top命令兼容和有限安全错误细分类提出最小整改；本轮不改正式源码，不尝试替代参数或再次执行失败命令。

下一步先审阅本次实际失败证据与有限整改范围；解除top阻塞后，仍需获准接续完整10秒序列/Lease拒绝验证、正式独立备用卷和业务数据库/执行证据身份检查及新性能波次授权。原证据LOCAL_ONLY，跨电脑仅能取得本正式检查点，不能声称完整原始证据已归档。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** 本次只集中修改四份治理文档，本次新SHA的自动CI按实际回执登记，不预填成功或为追填自身SHA重复提交。见[当前状态](../../PROJECT_STATUS.md#resume-06-current)、[任务入口](../tasks/README.md#resume-06-current)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-06)。

---

## 历史基线与接续记录（以下保留原执行事实）

<a id="resume-05-baseline"></a>

# FACTOR-02 RESUME-05 环境恢复检查点（2026-12-03）

唯一主任务BIZ-PERF-FACTOR-02，当前CP-D / RESUME-05 / ENGINE_RECOVERY_HOLD / D0_BLOCKED。CI-STABILITY-02 REVIEW_PASS、Worker整改CLOSED；498a442四条首次CI成功，8734 passed/0 failed/1原有skip、90.04%，只为该SHA工程验收，不回溯修复历史唯一根因。

| 项目 | 实际结果 |
| --- | --- |
| E0 | 29.1.3客户端；desktop-linux/预期Linux端点、无环境覆盖；GUI稳定存在，backend两次未观察到；docker-desktop RUNNING/WSL2；精确管道不存在；服务Stopped不单独归因 |
| 已授权恢复 | 一次正常docker desktop restart，CLI timeout120秒；外层错误设置125秒，实际128.187秒退出，超授权窗口8.187秒，返回码null/TIMEOUT；无第二次重启 |
| E2 | 一次version返回1/140ms，ENGINE_PIPE_NOT_FOUND；context返回0。info/ps未执行；当前容器及后台启动状态UNCONFIRMED |
| 原V3 | SHA256 20b3d31e0a64d3ac75fe88435299af03b22024445d6c081da8b67d201f10493e，不改原脚本/claim |
| 临时接续副本 | SHA256 8484ae456fbbfa57cf47f72bb2a3f58eac19d8152aa7fc0dbc13e719c53850b1；仅HEAD及BASE证据路径赋值变化，函数体原样，24项原离线测试通过；副本绑定498a442，未来HEAD变化须明确适配及验证 |
| 测量/业务身份 | 测量源码内容与f4baf2ad一致、五个原保护源码SHA256一致；冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87，不回填旧历史证据 |
| D0 | NOT_MEASURED/BLOCKED；未创建本轮one-use claim，未启动600秒实际预算 |
| D1—D4 | NOT_MEASURED；新容器/卷/镜像/网络0；1200秒资源预算未启动，本轮创建尚未获授权 |
| 正式准入 | FULL_COLLECT_VERIFIED=NO；FORMAL_HOST_PREFLIGHT=NOT_VERIFIED；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED；LIVE_ADMISSION=NOT_VERIFIED |
| 性能 | BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED；旧波次及8小时预算不重置、不恢复 |

本轮首次临时管道查询因路径转义未得结论，保留初始UNCONFIRMED记录，一次原生精确路径查询纠正；没有借此重复Docker version。新证据目录首次ACL账号格式无效，后以正常SID格式成功设置本目录保护，非平台拒绝或扩大权限。E0固定字段及哈希保留，无raw stderr、完整inspect、argv、环境或任意异常文本。原材料只读保护、stash/backup ref保留；原Docker资源重启实际影响及当前完整存在性UNCONFIRMED，不将未操作误写为已逐项核验。

恢复建议：负责人先在Desktop界面检查暂停/引擎状态及启动报错；必要时另行批准限定时窗和文件范围的宿主日志只读检查，不自动重启/重试或配置升级。内部根因及历史CONTAINER_RESOURCES原因均UNCONFIRMED。恢复后以实际E2为依据，一次D0须检查当前历史资源限制、固定App镜像449a25e2及PG镜像40865bc8、宿主可用内存≥10GiB、Docker≥9GiB/4CPU、VHDX余量≥20GiB、S证据余量≥8GiB，并扣除历史运行资源及安全预留；本轮未取得这些实际容量，不用旧观测拼接准入。

D0通过后新资源仍须单独明确授权：最多1 App(2CPU/4GiB)、1 PG17(2CPU/3GiB)、1独占卷；0新镜像/网络、swap0，1200秒含创建/就绪/退出，VHDX逻辑及实际分配增长各≤1GiB、证据≤64MiB。复用固定镜像，PG network=none、无宿主端口；App非root/只读根/CapDrop ALL/no-new-privileges及独立PID/私有cgroup，正式单命令5秒、collect共享10秒及Lease等待10秒不改。D3最多3轮首次失败停，Lease只测缺失/REVOKED拒绝，不签ADMITTED，不启动正式业务入口；诊断App时序不能替代正式入口和完整collect。只允许停止本轮授权且身份匹配的新容器，保留容器/卷/证据，不碰旧PG/失败App。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。证据仅指定S盘仓库外LOCAL_ONLY；本次四份治理登记新SHA以自动CI实际结果独立验收，不冒用498a442成功，不为追填自身SHA反复提交。见[当前状态](../../PROJECT_STATUS.md#resume-05-current)、[任务入口](../tasks/README.md#resume-05-current)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-05)。

---

## 历史基线与接续记录（以下保留原执行事实）

<a id="ci-stability-02-baseline"></a>

# FACTOR-02 CP-D / CI-STABILITY-02 工程接续（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-02**，检查点 **CP-D / TEST_ISOLATION_FIXED_PENDING_CI / CI_HOLD / WAVE_CLOSED**。本轮仅Worker测试隔离整改及一次Docker只读核验，不启动性能实验。

开发基准 `92ca2d25978440779d59adcf38725963c8cf26ff` 的[Main 46886799961](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799961) attempt 1失败：**8723 passed、1 failed、1原有skipped，覆盖率90.04%**。唯一失败为 `tests/unit/test_job_worker.py::test_worker_reconnects_after_database_error_without_replaying_job`，AssertionError / call / A42331_TEST_FAILURE；安全工件未保留具体断言位置，不能用其他节点错误归因。FACTOR-02 188项、治理97项及相关PG17四项通过；后续工程步骤未完整执行。该SHA的[A4-1 46886800133](https://github.com/sssssssssh/ssh_stock/actions/runs/46886800133)、[A4-2 46886799978](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799978)、[Publication 46886799797](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799797)均首次SUCCESS，不能替代失败的Main CI。

已确认 **CONFIRMED_TEST_ISOLATION_DEFECT**：旧测试修改共享标准库time.sleep；当前runtime_source中的Git子进程在Linux有界等待路径会调用同一sleep，其他模块等待也可能额外记录backoff。以原测试/原Worker函数体和Python标准库POSIX等待体进行确定性注入，两个场景均在精确调用序列断言失败；另一个配置访问故障注入揭示未隔离的scheduler_setting。该函数读取缓存app_config，不直接查询数据库；不能把配置依赖说成已确认数据库泄漏。**HISTORICAL_ROOT_CAUSE_UNCONFIRMED**，未证明上述缺陷是历史CI失败的唯一原因，未发现需修改生产Worker的证据。

最小修复仅限 `tests/unit/test_job_worker.py`：替换Worker持有的time引用，显式控制来源身份、配置和SessionLocal边界；保留真实run_worker/重连逻辑及精确 `[loop, backoff, loop, stopped]`，补充参数/次数、PendingRollbackError、最小退避、非数据库异常、上下文恢复及心跳停止/join断言。新增回归不修改业务、测量器、旧R6、manifest、资源阈值、工作流或安全插件。三个标准库诊断场景RED 3失败、GREEN 3通过，**不是正式pytest或完整应用导入验证**。本机现有Python缺少loguru/FastAPI/Ruff，不安装依赖；正式Worker、完整回归和全仓Ruff由本次新SHA的既有Actions验证，不提前记PASS。

2026-12-02 **23:13:27 +08:00**本轮有界Docker核验：Client **29.1.3**、Context **desktop-linux**、Server不可达，version返回1/157ms/5000ms上限，固定安全分类 **ENGINE_PIPE_NOT_FOUND**，Linux引擎管道不存在。stderr 224字节，SHA256 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`；不保存原文。只继续客户端context show/ls，均返回0，不执行info、ps或其他引擎采样。该观察只确认当前端点不可达，不证明WSL/安装损坏，也不解释历史Docker性能准入失败。需负责人在Docker Desktop确认Linux引擎达到Engine running后再安排有界核验；本轮不改配置或重启服务。

DIAG-01/02仍为独立审阅REVIEW_PASS；LIVE-PREFLIGHT-01复杂模板及02辅助User字段问题保持原证据，V3标准库24项离线验证通过。当前D0 **BLOCKED**、D1—D4 **NOT_MEASURED**；新诊断资源尚未授权或创建（0），不得因旧审批自动创建本轮资源。两次历史封闭波次、原预算、REVOKED lease及原始证据不改；旧Docker资源本轮不操作，因引擎不可达其当前完整存在性 **UNCONFIRMED**。原证据与本轮诊断仅LOCAL_ONLY，不声称跨电脑完整归档。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。新波次未启动、预算未重置、不进入FACTOR-03。下一步等待本轮新SHA四条既有CI并交ChatGPT独立审阅；任一失败即保留证据停止、不自动重跑。Docker恢复与D0/资源授权单独验收，不以Worker通过代替完整现场准入。

见[当前状态](../../PROJECT_STATUS.md#ci-stability-02-current)、[当前任务](../tasks/README.md#ci-stability-02-current)、[任务书](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-02.md)及[决策](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-02)。

---

## 历史基线与接续记录（以下为原日期事实，不是当前执行指针）

<a id="live-preflight-03-baseline"></a>

# FACTOR-02 LIVE-PREFLIGHT-03 当前检查点（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-04-LIVE-PREFLIGHT-03**，检查点 **CP-D / D0_DOCKER_COMMAND_FAILED / LIVE_PREFLIGHT_BLOCKED / WAVE_CLOSED**。本轮仅临时预检脚本简化与只读现场核验；未进入D1—D4，不启动正式性能实验。

DIAG-01、DIAG-02已由ChatGPT独立审阅为 **REVIEW_PASS**，Docker诊断能力整改阶段 **CLOSED**；本机Ruff由同SHA Actions结果替代，已获接受。固定测量工程 `f4baf2adf0a6e1a1b134330d1d831463ea01dad8` 的四条既有CI均首次SUCCESS：[Main 46825126334](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126334)、[A4-1 46825126250](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126250)、[A4-2 46825126271](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126271)、[Publication 46825126457](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126457)。完整pytest **8724 passed、0 failed、1原有skipped**，覆盖率 **90.03%**，FACTOR-02 **188 passed**。这些只属于f4baf2ad，不归属于本次治理提交，不等于资源或性能验收；不重跑旧CI。

前两轮D0的复杂镜像Go模板失败、V2将镜像默认User作为必要字段的拒绝均为仓库外临时预检问题，不是正式Docker采样缺陷。V3复用原生JSON、固定镜像ID/Linux/架构、逐项持久化及SHA256能力，只将User/WorkingDir/Entrypoint改为有限辅助状态；声明卷风险仍须明确覆盖。实际App必须另行以显式数字非root UID/GID及既定隔离配置验证。标准库离线回归 **24 passed**：保留原16项，仅按本次明确契约调整T05/T14辅助字段断言并增加8项；无真实Docker调用或新依赖。V3实际镜像元数据及卷风险尚未验证，不能用离线通过代替现场结果。

本轮唯一完整D0在2026-12-02 **20:55:33 +08:00**的首个Docker命令 `docker version` 处真实失败：**ValueError / F02_DOCKER_UNAVAILABLE / return_code=1 / stderr_class=OTHER**，命令耗时 **172ms**、超时上限5000ms，stdout 233字节、stderr 224字节，stderr SHA256为 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`。未记录原始输出或任意异常文本。分类不支持认定Daemon故障、镜像缺失、权限或其他具体根因；当前及历史根因均 **UNCONFIRMED**。真实命令失败后立即停止，没有重试、定向补查或修改正式源码；前置Git/原证据检查已独立保存。

本轮Docker版本、Context、实际容器状态、镜像、卷、宿主内存和VHDX均未取得新的成功观测；上一轮29.1.3、12CPU/15.45GiB及容器状态仅为历史参考，不拼接成当前准入。新容器/卷/网络/镜像均 **0**，1200秒诊断资源预算未启动；新资源未申请或创建。原0de53cb4索引11项及前两轮67份D0材料大小/mtime/SHA256一致，原stash及backup ref保留；原波次封闭及REVOKED lease未改、预算未重置。既有Docker资源本轮未变更，但当前完整存在性/运行状态 **UNCONFIRMED**。原始证据仍 **LOCAL_ONLY**，正式文档提供跨电脑可读检查点，不宣称完整原始证据已跨电脑归档。

下一步先独立审阅本次真实Docker命令失败的安全证据，重新获得可达性证据后完成D0；不自行重启Docker/WSL、修改宿主配置或读取范围外主机日志。D0通过后才集中申请本轮1App/1PG/1卷的独立诊断资源授权，实际D2命令、10秒序列及Lease拒绝路径仍待验证。独立备用物理卷 **NOT_VERIFIED**、FULL_COLLECT_VERIFIED=NO、LIVE_ADMISSION=NOT_VERIFIED；正式性能测量恢复尚不具备完整依据，任何新性能波次另需明确授权。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。不进入FACTOR-03。此次仅四份治理文档集中登记，测量/业务/旧R6/manifest/阈值/测试/工作流均不改；本次治理SHA的正常自动CI以实际回执为准，提交前不预填成功，不为追填自身SHA重复提交。

见[当前状态](../../PROJECT_STATUS.md#live-preflight-03-current)、[任务接续](../tasks/README.md#live-preflight-03-current)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-live-preflight-03)。

---

## 历史基线与接续记录（以下保留原执行事实）

# FACTOR-02 RESUME-03-DIAG-02 工程整改与接续（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-02**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**。本轮为独立代码审阅指出的两个小范围问题整改，不开展性能实验。

DIAG-01已完成工程验证，状态由DIAGNOSTICS_IMPLEMENTED_PENDING_CI接续为 **DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**。正式基准 `223f9c4394fd5ecd517d8b33dbb7ab9c0866395b`：完整pytest **8715 passed、0 failed、1原有skipped**，覆盖率 **90.04%**，FACTOR-02 **179 passed**；四条同SHA首次SUCCESS：[Main 46807580924](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580924)、[A4-1 46807580937](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580937)、[Publication 46807581023](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581023)、[A4-2 46807581068](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581068)。这些结果仅属于223f9c4，不归属本次DIAG-02新提交，也不代表原始性能故障已修复或最终独立验收通过。

本轮只修改监督器的Docker分类规则及现有离线测试：移除无Daemon上下文的connection refused和error during connect匹配，只保留明确提及Docker daemon的两个拒绝短语；PostgreSQL、内部服务及来源不明的连接错误归OTHER。F02_DOCKER_UNAVAILABLE语义、成功输出、共享截止、失败关闭及资源门槛不变。分类仍是安全辅助标签，不构成历史根因确认。

新增8项分类正反例和1项真实清理异常分支测试。RED为4 failed/5 passed（179项原测试未选入RED）；修复后FACTOR-02 **188 passed**，原179项定义/参数/断言完整保留。新清理测试先通过真实ResourceGuard初始门禁，再用Mock观察出口在记录第一次资源采样失败后注入EXIT_REQUIRES_VERIFICATION；真实monitor_arm撤销lease并调用observer.cleanup，第二次模拟Docker失败由真实清理异常分支处理。验证两次诊断顺序、UNCONFIRMED/RETAINED、lease.json为REVOKED、supervisor-1.json与wave.blocked.json结果一致及无敏感原文。此分支注入不代表生产观察循环可在失败后恢复成功，原失败粘滞逻辑未改。

本次实际改动为监督器、离线测试及五份治理文档；旧R6、backend、ResourceGuard、阈值、预算、manifest、工作流及安全插件不改。相关合同、Ruff、安全/范围检查及本次新SHA四条CI以实际执行回执为准；提交时不预填新SHA成功，不为追填自身SHA重复提交。最终独立审阅仍PENDING，任一必需CI失败即停止、不自动重跑。

波次0de53cb4-d078-4346-843d-221413e2d179及更早波次保持CLOSED，预算不重置，App/运行PG/独占卷及失败证据、stash/backup ref保留；本轮不exec、不创建/启动/停止/删除Docker资源，不重新执行历史失败命令。证据与测试临时材料仅在指定S盘仓库外目录，仍LOCAL_ONLY；不安装依赖或修改物理机/系统环境配置。宿主缺少Ruff执行器时明确NOT_RUN，采用既有Actions的同SHA全仓Ruff验收。

ROOT_CAUSE=UNCONFIRMED；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_SAMPLES=0/9。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。完成本轮提交及一次必要CI后停止，交ChatGPT独立审阅；任何新性能波次须重新取得负责人明确授权，不进入FACTOR-03。

见[正式任务接续](../tasks/BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md#resume-03-diag-02-current)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-02)。

---

## DIAG-01历史执行与状态同步（当前CI结果见上方，以下原始事实保留）

# FACTOR-02 RESUME-03-DIAG-01 诊断与工程接续（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-01**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**；历史故障结论 **ROOT_CAUSE_UNCONFIRMED**，不宣称原Docker故障已修复。

上一正式基准 `a12182aa2f04fffe4ba9a7a101231e9caf342afb` 的四条既有CI均首次SUCCESS：Main 46788162850、Publication 46788162843、A4-1 46788162990、A4-2 46788162825；完整pytest **8686 passed、0 failed、1原有skipped，覆盖率90.04%**。以上仅属于a12182a，不归属于本轮待提交修改；业务冻结4f78d020、原测量工程1f75b680不被重新归属。

只读诊断覆盖2026-12-02 01:28:30至01:30:00 UTC：历史事件记录App/PG的cgroup读取分别于01:29:09.995和01:29:10.198成功退出；App于01:29:10.526退出1，PG当前仍运行、未OOM。App日志仅有通用启动/执行失败码；daemon事件查询为空，历史事件完整性及原stderr不可确认。源码顺序只能提供候选，不能由未出现的事件证明top、stats或df失败；具体失败命令及首次原因均UNCONFIRMED。不重试原命令、不exec保留容器、不读取宿主日志。

最小整改仅监督器Docker封装及现有离线测试：固定阶段/操作/APP或PG角色、返回码、耗时/有效超时、输出字节数、stderr SHA256及白名单分类；不记录命令参数、stderr原文或异常消息。分类是有界字节匹配的诊断标签，不是原始故障因果结论。超时/客户端缺失无返回码时记录null，未捕获输出大小/哈希为null；成功输出保持原UTF-8内容。保留F02_DOCKER_UNAVAILABLE语义、共享截止、无重试及门槛；初始失败撤销lease、封闭波次、保留资源，后续及清理失败按发生顺序保存安全诊断。

本机确定性RED为25 failed/1 passed；新增回归完善后FACTOR-02模块 **179 passed**（原150项全部保留，新增29项）；涵盖非零退出、超时、客户端/daemon/容器/权限、固定字段/脱敏、诊断自身失败、初始撤销/封闭和后续二次失败。旧R6、治理/冻结合同及新SHA完整工程结果由实际测试与最终回执登记，不预填CI成功；本机无合适现成测试容器，不创建资源或安装依赖，完整工程/PG17/Ruff由既有GitHub Actions验证。

封闭波次 `0de53cb4-d078-4346-843d-221413e2d179` 及更早波次保持原状态/预算；该波次1次准入尝试、0业务执行、0有效样本/9，Smoke/Small/Medium各0/3。本轮新增资源0，不启动/停止/删除现有资源；App退出、PG和独占卷及原始失败证据保留，stash/backup ref不变。新证据仅存负责人指定S盘仓库外受保护目录，仍LOCAL_ONLY；不声称跨电脑归档。PERFORMANCE_BASELINE=NOT_MEASURED，无中位数或TOP5。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。下一步完成本次正常提交及同SHA既有CI后停止，交ChatGPT独立审阅；任一CI失败停止，不重跑。任何新性能波次须重新取得负责人明确批准，不进入FACTOR-03。

见[正式任务](../tasks/BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-01)。

---

## RESUME-03-DIAG-01 之前的历史记录（以下保留当时状态）

# FACTOR-02 RESUME-02 实际准入结果（2026-12-02）

**PARTIAL / CP-D / INITIAL_ADMISSION_FAILED / WAVE_CLOSED；基线NOT_MEASURED。**

ChatGPT已确认CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，CI_HOLD保持解除。测量使用独立干净只读副本，工程SHA为`1f75b68088040cdb3477d0d786725c9d4e634307`，业务SHA为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`，无真实.env。本次没有修改业务、测量器、测试、阈值、工作流或历史身份。

负责人已确认此前主动清理或停止过历史容器，要求按当前现场继续；原现场差异的负责人说明已解决，不再等待重复确认。当前原PG仍为Exit255/PID0，两个原卷及既有镜像保留；缺失的历史容器不能记为全部保留，也没有由本轮重建。原封闭波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`六份关键证据SHA256未变，stash及backup ref保留，原1次准入尝试/0业务执行/0有效样本及原预算事实不变。

重新执行普通宿主preflight通过且未创建波次；Docker Linux/WSL2为12CPU/15.45GiB，启动宿主可用内存约15.63GiB，VHDX逻辑及实际分配约36.43GiB，物理卷余量约397.82GiB，主证据卷约25.07GiB，独立备用卷约1967.8GiB。固定镜像身份及PG17.12核对通过。正式begin-wave准确返回wave_started=true，唯一新波次为`0de53cb4-d078-4346-843d-221413e2d179`，独立28800秒预算从2026-12-02T01:28:34Z附近开始，实际精确时钟保存在原wave.json中，没有重置。

本轮实际新建1个PG、1个App及1个独占卷。首臂run_id为`632355e4-c2e3-4f9d-b833-69cdd066ee04`；初始实时准入在CONTAINER_RESOURCES阶段失败：error_class=ValueError，error_code=F02_DOCKER_UNAVAILABLE，reason=F02_INITIAL_ADMISSION_FAILED。监督器确认撤销lease并封闭新波次，未签发ADMITTED lease，未进入ResourceGuard初始门禁；首次失败回执及claim保留。约35.359秒为wave持久化至blocked记录的实际间隔，不是业务耗时或可恢复预算；失败后拒绝后续臂，没有补跑或创建第二个新波次。

App已退出，Exit1/PID0/未OOM；未生成业务数据库创建意图、实际创建回执或根任务记录，独立只读查询仅有四个控制/模板数据库，确认业务根任务0、有效样本0。PG运行中保留、独占卷及失败证据保留，不执行DROP或删除资源。当前仅能确认安全失败阶段和错误码，未保留具体Docker子命令的安全诊断细节，精确根因UNCONFIRMED；不得认定为VHDX缺陷或旧首次失败的同一原因。

Smoke/Small/Medium均0/3，CP-E至CP-H未执行，PERFORMANCE_BASELINE=NOT_MEASURED；wall time、中位数、SQL、业务阶段、CPU/内存全程数据、输出等价性、发布、事务及TOP5均NOT_MEASURED，不用静态推断补齐。宿主预检及begin-wave状态一致性在本次真实路径得到核验，初始失败撤销/封闭/保留保护已落实；全程运行资源门禁及观测开销≤3%尚未验收。

上一治理基准`003d5dbd2d16f28b132215984e3e2b5e563938e3`四条CI均attempt1/SUCCESS：Main 46708201733、Publication 46708201727、A4-1 46708201548、A4-2 46708201337，完整pytest 8686 passed/0 failed/1原有skip、覆盖率90.04%。这些是003d5dbd的工程结果，不归属本次后续治理提交，也不是性能样本；没有重跑旧CI或原失败Run的attempt3。

原始失败证据及完整执行回执仍LOCAL_ONLY。当前仅集中更新四份治理文档，实际最终治理SHA、合同测试和既有CI路由结果见本轮执行回执，不提前宣称新SHA通过。下一步交ChatGPT独立审阅新失败回执及有界诊断需求；本轮停止，不自行修复、重启波次或进入FACTOR-03。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。

见[本次封闭决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02-admission-stop)。

## RESUME-02 用户确认前的历史快照（以下保留当时状态）

# FACTOR-02 RESUME-02 基线与接续（2026-12-02）

**PARTIAL / CP-D / ORIGINAL_RESOURCE_HOLD；ENGINEERING_PASS；CI_HOLD解除；PERFORMANCE_BASELINE=NOT_MEASURED。**

ChatGPT已正式确认CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，并解除CI_HOLD。工程基准为`1f75b68088040cdb3477d0d786725c9d4e634307`，冻结业务仍为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`；Main CI 46687094300、Publication 46687095114、A4-1 46687095017、A4-2 46687095220、Observer contracts 46687094821均同SHA、attempt 1 / SUCCESS。完整pytest为8686 passed、0 failed、1原有skip，覆盖率90.04%；这是工程验收，不是实际性能验收。

负责人通过RESUME-02批准一个全新独立波次、1个PG17容器、1个独占卷及最多9个串行App，独立8小时预算；不需要逐臂重复批准。本轮未改业务、测量器、阈值或历史身份，也未重跑旧CI。

本轮Docker 29.1.3 Linux/WSL2可达，12CPU、15.45GiB；宿主可用内存约16.4GiB。正式工具不带--begin-wave的只读预检返回HOST_READY_CONTAINER_ADMISSION_PENDING，wave_started=false、wave_present=false；VHDX逻辑及实际分配均约36.43GiB，所在卷余量397.9GiB，主证据卷约25.3GiB、独立备用卷约1967.8GiB，证据目录限制ACL已设置。宿主预检通过不等于实时准入通过。

历史现场出现必须确认的差异：按精确ID查询，原失败App、两个PG17诊断容器及CI-STABILITY诊断容器在当前daemon中均不存在；原PG仍存在，但已Exit 255/PID 0、未OOM，与上轮运行状态不同。原独占卷和诊断卷仍存在，两份既有App/PG镜像ID匹配。未启动、停止或删除任何旧资源；缺失/退出原因UNCONFIRMED，已请求负责人说明，不能宣称原容器全部保留。

原封闭波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`的wave、blocked、claim、lease、监督及失败回执六项SHA256全部未变，stash及backup ref保留。原1次准入尝试、0业务执行、0有效样本及原预算事实不变。新波次尚未创建，新预算未消费，新增Docker资源0、业务根任务0；Smoke/Small/Medium均0/3，CP-E至CP-H未执行，PERFORMANCE_BASELINE=NOT_MEASURED，中位数及TOP5均NOT_MEASURED。

当前停止于CP-D的历史现场保护前置核验，等待缺失资源的负责人说明和接续审阅；不因宿主资源通过而越过该不确定状态。不重建旧容器、不恢复旧波次、不自动开启新波次。本轮原始证据仍LOCAL_ONLY；正式治理提交SHA与实际工具工程SHA分开，提交CI以其真实路由和结果为准，不继承1f75b680的完整工程结果。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。原PG17、Worker、Linux监督器及首次实际准入的历史精确原因仍UNCONFIRMED；不重新启动CI专项整改或FACTOR-03。

见[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02)。

## CI-STABILITY-01及此前历史快照（以下保留当时状态）

# FACTOR-02 当前测量基线与接续（2026-12-02）

**PARTIAL / CP-D / CPD-FIX-01 / CI-STABILITY-01 / CI_HOLD；PERFORMANCE_BASELINE=NOT_MEASURED。**
FACTOR-01 REVIEW_PASS。业务固定 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`，
本轮没有修改 backend、config、migrations、冻结源码、manifest 或工作流。
测量器身份取本文件与工具所在的实际提交；同SHA工程结果查该提交的Actions，不能借用业务基准的CI。

## 当前工程接续：CI-STABILITY-01

整改基准d75cad55de5cb20d345a1e682edd75b267ac40a6的三条辅助CI成功；Main 46644659354 attempt 1为8550 passed/1 failed/1原有skip（PG17），attempt 2为8549 passed/2 failed/1原有skip、90.04%。第二次PG17、Worker重连及FACTOR-02 150项均通过，但离线监督器native_exit/setup_hang失败，后续构建/前端/浏览器未执行、聚合FAIL，工程仍CI_HOLD。两轮真实PG17定向诊断5次调用、74.67秒通过，已独立审阅REVIEW_PASS；不执行第三轮诊断或原Run attempt 3，PG17及Worker历史精确原因仍UNCONFIRMED。

本轮仅修测试与安全诊断：目录、prefix、fsync三类准备耗时注入原测试6/6在child_reaped断言失败，实际MOCK_START_TIMEOUT且未启动；测试准备时钟暂停、before_start恢复真实单调时间后同条件6/6通过。另验证慢准备必须拒绝启动、真实固定子进程故障/超时和回收、首因与prefix保护；不改历史监督器实现和250ms预算。该注入确认测试设计缺陷，不证明原CI实际走了该分支。

本机监督器111 passed（含14失败场景及两个指定场景各固定10次）、离线合同/导入隔离/parity 197、安全插件/脱敏155、FACTOR-02 150项通过。安全插件仅扩展固定文件/函数/合法参数/Blob和七标签；未知保持UNKNOWN，原observer身份、JUnit脱敏及结果/覆盖率口径保留。治理/历史合同、全仓Ruff及diff检查通过；新SHA完整CI待实际验收，不将旧结果归属新版本。

负责人另行批准1个独立无网络Linux App回归容器，复用既有镜像，无PG/新卷/宿主端口，定向验证总执行预算15分钟；旧失败资源及两个PG17诊断容器不启动或清理。新SHA只允许正常四条CI一次，失败即停止。原波次封闭、已消费1次准入尝试/0业务执行/0有效样本、原预算与LOCAL_ONLY证据不变；新波次仍未授权，性能NOT_MEASURED。

下方为原RESUME与CPD-FIX-01轮事实，当前工程状态以本节及实际CI为准。见[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-01)。

## 当前实测事实

前轮引擎不可达的预检和0/9记录保留为当时事实；RESUME本轮重新核验后，Docker 29.1.3 Linux/WSL2已恢复，Docker分配15.45GiB/12CPU，宿主启动预检可用12.18GiB。VHDX逻辑/实际分配初值36.36GiB，所在卷余量397.9GiB；主证据卷27.61GiB、独立备用卷1967.8GiB。宿主只读预检为HOST_READY_CONTAINER_ADMISSION_PENDING，不构成实时运行许可。

本轮建立1个PG17.12（2CPU/3GiB）、1个本轮数据卷和第一臂App（2CPU/4GiB），无额外swap；PG network=none，App共享该私有网络命名空间，物理marker/system_identifier及4个初始数据库均核实。既有11个退出容器、旧PG和原有卷均未启动或清理。

- wave_id：`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`。
- Smoke第一臂run_id：`0791f91c-59e5-47c3-8ab5-1d24b9dcd324`。
- 第一臂初始实时准入失败：UNCONFIRMED / F02_INITIAL_ADMISSION_FAILED；wave.blocked.json已封闭整波，lease已撤销。
- 消费1/9准入尝试；业务根任务0、业务库0、有效性能样本0。Smoke/Small/Medium均0/3；中位数、输出等价、发布和TOP5均NOT_MEASURED。
- App退出确认：Exit 1、PID 0、未OOM；监督进程退出2。PG和控制库/卷保留，未尝试DROP。没有第二次测量或新增第二臂。
- 8小时wave.json实际已启动并原样保留；至封闭约221秒。该时钟不重置，剩余预算不构成补跑授权。已观察VHDX逻辑/实际分配增长32MiB，未见预算突破；完整运行资源约束未验证。

初始异常仅保留ValueError及通用原因，原始精确拒绝点UNKNOWN。后续只读host_preflight曾抛出“VHDX identity changed during observation”；旧sample将size/mtime与device/inode整体比较，活动VHDX可能被误拒。另一单次带stat记录的只读采样未复现，稳定物理ID已记录；不能将此直接归因为最初拒绝。没有强制写盘、重跑臂或修改代码来制造复现。

另外，RESUME时--begin-wave写入wave.json后预检输出仍wave_started=false；实际旧波次状态由未改写的wave.json和blocked文件确定。当时只记录问题，未改源码；本次CPD-FIX-01接续实施限定整改。

负责人已通过CPD-FIX-01明确批准以下工程整改；不因此授权恢复旧波次或建立新波次。

## CPD-FIX-01限定整改

1. measure_host保持只读文件句柄，以device/inode、物理卷及Docker配置路径独立复核稳定身份；正常mtime/逻辑大小增长不等于替换。三次身份边界夹持两次实际分配读取，Windows句柄不共享删除；容量取已观测最大值、余量取最小值，缩减/矛盾/未知指标失败关闭。两个时钟保留原五秒窗口，有限采样不重试；原单臂/整波增长和剩余磁盘/内存阈值不变。旧R6及测试原样保留。
2. 初始准入以固定阶段及白名单错误码记录error_class、failure_stage、error_code、run_id、arm_index及UNCONFIRMED/RETAINED；包含资源清单、容器边界、PG身份、宿主/VHDX、容器采样、ResourceGuard、claim/观察器构造/首份证据/lease。未知异常不发布消息、凭据或任意类名。失败保护分别尝试撤销lease、封闭波次及保存回执，某项存储异常不跳过其余措施，写入不确定明确标记；主/备用封闭标记均阻止后续臂。
3. 普通预检不创建波次；--begin-wave确认持久化后报告true，写入不确定报告UNCONFIRMED且保留路径。后续回执失败不会否认已创建波次或重建时钟；已有/封闭波次拒绝覆盖。

确定性回归覆盖T01–T19要求：固定e303f91参考函数RED **28 failed/2 passed**，包含mtime/size整体比较误拒、分配读取身份缺口及初始保护遗漏；当前FACTOR-02模块 **150 passed**。旧R6/历史/治理扩大闭包 **748 passed/1 failed**，唯一失败为既有Windows CRLF与Git LF精确表示比较；20项LF合同独立核对通过、原文件与HEAD规范化内容相同，不改原断言，Linux CI仍独立验收。新提交完整工程CI/PG17/Ruff以同SHA Actions和执行回执为准，未提前填PASS；不安装宿主依赖或新建验证容器。

首次实际准入失败的精确原因仍 **UNCONFIRMED**，不能用离线复现的设计缺陷回填原始因果。此次新增Docker资源0、业务根任务0、有效样本0；原1次准入尝试、0业务执行、原8小时预算及原始证据不变，旧波次仍封闭，**新波次尚未授权**。当前没有实际性能基线、中位数或TOP5。

唯一原证据目录保留，原始资料LOCAL_ONLY；主回执提供本机位置。关键原始文件：resume-host-preflight-20261201.json、wave.json、claim-1.json、supervisor-1.json、wave.blocked.json、arm-1.failure.json、resume-live-failure-readonly-proof.json、resume-stopped-checkpoint.json。前轮preflight.json SHA256仍为`ff627767fe6c4b2fcd96b497125c191b31661bf5da1f8d51ec910f8a1c1ce4e0`，仅代表前轮引擎不可达，不代表本次失败。

## 已实现的专用工具边界

- `scripts/business_recalc_measure.py --factor-02`：显式模式；六旗全部false，
  evaluate_signals=false，拒绝附加EXPLAIN、profile、candidate diagnostics及混合模式。
  根计时从create开始到execute完整finally之后冻结；独立核验、摘要与清理在根之外。
- `scripts/factor02_measurement.py`：按线程/上下文区分业务、任务控制、心跳、初始化和核验SQL，
  失败尝试照计；可信CTE/编译DML分类。顶层互斥区间和inclusive细项分开，
  execute/fetch/行交付/DataFrame时间不得相加，服务器纯执行和线缆字节标NOT_MEASURED。
- 同helper复用原verified_test_url；CREATE前持久化独占UUID意图，创建后记录OID/owner/物理身份。
  执行进程从不DROP；失败、未知提交、未知退出保留。监督失联请求现有取消，
  330秒及硬截止以内有限退出；强退只标UNCONFIRMED，不能声称回滚或CANCELLED。
- `scripts/factor02_supervisor.py`：只观察精确本轮容器/镜像ID，拒绝外部网络、越界挂载、
  特权/共享PID、错误限制或运行命令；宿主物理卷/VHDX身份及实际分配不可缺失。
  初始准入失败也撤销lease并封闭波次；失败后不DROP/重试。成功清理还需私有执行域退出、
  不可变安全配置、独立PG物理/数据库/连接/事务/发布证明共同成立，且在硬预算内。
- M5有baseline/input-reuse/raw-preflight/cpu明确映射，本轮拒绝执行非baseline。
  原--optimized、biz03-once、business_sql_snapshot及R6准入保持原协议。

## 验证与覆盖限制

e303f91开发阶段本机定向闭包217 passed，覆盖测量故障、旧终态SQL合同、PG目标守卫、W04A历史/当前治理和终态预算；本次CPD-FIX-01结果见上节。
曾发生lint及新增unit/integration同名收集失败，均正常补正；unit改名为test_factor02_measurement_offline.py，
原用例/断言全部保留，不改pytest导入模式或安全插件。最终CI只取同SHA实际结果，不继承部分成功。
实际Docker配置VHDX、整波起始文件/卷身份与后续采样绑定；备用目录在物理卷身份准入前不宣称独立。
PG卷须本地默认驱动、无外部挂载选项；早期连接失败也保存异常类别，不输出连接文本、不重试拒绝写入。
SQL表归属按已编译语句弱引用缓存，100次SQL事件只作1次元数据重算，事件/失败仍逐次统计。
数据库准备/迁移、独立终态/摘要和清理耗时分开；admin/迁移SQL未观测而非0。
根超时即使恰在退出采样间隙完成也拒绝；保存写完主报告后的App内存/CPU峰值，退出后独立读取PG峰值、
DB大小及宿主/VHDX/文件系统，再核对新鲜度和硬预算，失败保留不DROP；仅接受私有cgroup。
取消期间仍持续采样并更新lease，任何新资源异常立即有限停止；普通取消最多330秒，含10秒采样及45秒身份/停止预留。
监督失联后10秒内执行者自行退出为UNCONFIRMED，不等待无可信观测的330秒；退出观测失败也进入有限停止。
容器准备由外部操作，执行者未测其耗时，显式标记NOT_MEASURED。
内存阈值使用私有cgroup的memory.current，峰值和非杀进程OOM也检查；Docker CLI缓存扣减后的展示值单列，
不充当cgroup总占用。[Docker官方口径](https://docs.docker.com/reference/cli/docker/container/stats/)
此前旧biz03扩展集合243 passed/9 failed，9项因Windows没有Linux进程/信号接口；未改断言。
扩大治理/工作流合同集合为333 passed/1 failed；该旧精确字节用例将Windows CRLF与Git LF直接比较，
并非本轮修改其源文件。保留原文件/断言，Linux CI须独立确认，不能把本机失败记为PASS。
本机缺既有业务运行依赖与Ruff，完整Linux/隔离PG17/Ruff交正式既有CI；未安装宿主依赖。
新增小型PG17集成回归使用既有CI的独立fixture，不属于实际九臂，不提供性能样本。
本轮最终CI结果在主要回执和实际Actions核验；尚未产生结果时不预填PASS。

数据协议仍constant-price-frozen-audit-v2，CORE_WITH_THEME_UNAVAILABLE；weekday合成日历，
250交易日预热/430自然日支持。无非空题材、覆盖既有A重算、真实交易所日历、信号后验或WAN验收。
观测开销≤3%未验证，正式整链至少30%改善合同保持PERFORMANCE_OPEN。

## 恢复与剩余准入

先核对保留的本轮PG、已退出App、控制库、独占回执及既有wave/blocked时钟。现有波次已经封闭，不应重启App、补跑或清除blocked记录。
Docker、镜像、隔离loopback网络、PG17物理身份及容器边界已在本轮核验；后续先独立审阅上述最小整改建议，
本次限定整改取得必要工程CI并交独立审阅后，再明确恢复与预算许可。App只读工作树不得含.env，运行命令仍须由专用监督精确校验。
只读host preflight通过仍只是HOST_READY_CONTAINER_ADMISSION_PENDING；不自动授予负载准入。

每波9臂/9App/1PG/最多2同时容器，串行1UUID数据库与1根任务，失败即停止且不补跑。
Smoke→Small→Medium各3臂；10/50/150股，23/23/64请求日，6650/33250/105900 Raw行，13/13/15月块。
App2CPU/4GiB、PG2CPU/3GiB、无额外swap；PG512MiB buffers/4MiB work_mem/20连接。
DB上限512MiB/1GiB/2GiB；VHDX逻辑和实际分配单臂1/2/4GiB、整波8GiB。
宿主启动20/30/40GiB，运行停止10/15/20GiB；根900/1800/3600秒，臂1800/2700/4500秒，
整波8小时（含验证/退出，不能重置）；证据≤256MiB。其他RAM、文件系统、OOM、
5秒采样/10秒新鲜度、30秒DB/90秒心跳门禁均保持任务书原值。
缓存标seed-warmed / OS cache uncontrolled；不清缓存、不提前改业务算法或开优化比较。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false。
下一步仍FACTOR-02 CP-D，完成CPD-FIX-01工程验证后停止并独立审阅；后续CP-E至CP-H须重新明确恢复/新波次/预算许可，不自动启动FACTOR-03。
