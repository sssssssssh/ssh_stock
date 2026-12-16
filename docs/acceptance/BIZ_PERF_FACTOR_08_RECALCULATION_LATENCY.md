<a id="factor08-recalculation-latency-01-result"></a>

# BIZ-PERF-FACTOR-08 因子计算与完整补算提速验收报告

## 1. 一页结论（回答任务书三项核心问题）

| 结论维度 | 实测结论 |
|---|---|
| **1. 因子计算是否变快** | **是（PASS）**。Medium `engine.factors.compute` 中位数 **`14.180s → 10.872s`（`-23.33%`，目标 `>= 20%`）**，`factor.total` **`46.648s → 42.999s`（`-7.82%`，目标 `>= 5%`）**；日更 150 股单日回撤窗口减少 `99.60%`（`37,200 → 150`），Small/Medium 月块分别减少 `92.20% / 92.22%`。 |
| **2. 完整补算是否变快** | **是（PASS）**。正式 12-Arm `factor08-compare` 配对 Wave **`c4b47157-a198-428b-b663-f77112af7db5`** 达成 **12/12 `COMPLETE`**：Small 端到端 **`32.065s → 26.390s`（`-17.70%`，净省 `5.675s`，3/3 对改善，目标 `>= 5%`）**；Medium 端到端 **`105.252s → 80.513s`（`-23.50%`，净省 `24.739s`，3/3 对改善，目标 `>= 10%`）**。E2E/因子引擎延迟、金融等价、业务 SQL 次数（0 增加）及 App 峰值 RSS（`<= +10%`）全部通过；**注（2026-12-16 P1 勘误）**：共享 PG 容器的 `memory.peak` 为累计高水位，不可独立判定单轮 PG 峰值内存（详见 §6）。 |
| **3. 用户现场是否已验证** | **未验证（`UNKNOWN / PENDING_SITE_VERIFICATION`）**。本轮未访问生产库、业务 `.env` 或 TuShare，现场 F03/F04 开关状态记为 `UNKNOWN`；已交付独立可采用的 **F03/F04 启用核验卡**（外置档案 `F03_F04_ENABLEMENT_VERIFICATION_CARD.md`）。生产默认开关全部保持 **`False`**，正式百万行 1/3/12 月 `-30%` 合同仍为 **`PERFORMANCE_OPEN`**。 |

---

## 2. 验收元信息

| 项目 | 事实值 |
|---|---|
| 任务 ID | `BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01` |
| 起点基线 SHA | `c8fdb750a99780d1658ac98bbc9758fd3109bfb6`（F07-R2 文档提交，4/4 CI `attempt 1 SUCCESS`） |
| 正式 Wave 执行 SHA | `e36880a6de0c3d9e498e412fdf079018364815d5`（A4-1 `49713228880`、A4-2 `49713229096`、Publication `49713229146` `attempt 1 SUCCESS`；Main `49713229053` 暴露 `FACTOR03_ALLOWED_BUSINESS_PATHS` 隔离测试失败） |
| 隔离修复 SHA | `b69dbb00632ce5448b152a3b7650495338fbbcfe`（仅拆分 `FACTOR08_ALLOWED_BUSINESS_PATHS` 与 `FACTOR03_ALLOWED_BUSINESS_PATHS` 并刷新 `v25`/`AST v15`，`backend/` 业务代码较 `e36880a` **零字节变化**；本地 `134 passed` + 容器 `96 passed`） |
| 合同版本 | [v25 来源合同](factor02_measurement_sources_v25.json)、[AST v15](factor02_safety_ast_contract_v15.json)（9 模块 210 函数，0 删除）、[R1 业务来源 v9](r1_current_business_sources_v9.json)；全部历史合同原字节不变 |
| 正式实验 Wave | `c4b47157-a198-428b-b663-f77112af7db5`（`factor08-compare`，固定 F03=ON、F04=ON、F05=OFF、F06=OFF，仅切换 `recalculation_latency_optimization_enabled` `OFF` vs `ON`；耗时 `25m 23s`） |
| 生产默认开关 | `recalculation_latency_optimization_enabled = False`（全部优化开关默认 `False`） |
| 最终定级 | **`FACTOR08_RECALCULATION_LATENCY_REVIEW_READY / WAVE_12_OF_12_PASS / SITE_PENDING`** |

---

## 3. 工作包 A2 隔离诊断与工作包 B 最小优化集合

在既有固定 App 镜像 `ssh-stock-factor-recovery-app:20261117-01`（`--network=none`，pandas `3.0.5` / numpy `2.3.3`）完成无库微基准与非恒价 `check_exact=True`（0 ULP）等价验证，最终纳入单开关 `recalculation_latency_optimization_enabled`（`EXECUTION_SCHEMA_V4`，向后兼容 `v1`–`v3`）的最小组合：
- **B1（`backend/app/services/factors/engine.py`、`service.py`）**：仅对 `[start, end]` 输出行计算 `max_drawdown60`（`_max_drawdown60_output_only`，日更 `-99.60%`、Small `-92.20%`、Medium `-92.22%` 窗口调用）并复用 `df["low20"]`。微基准单块 `1.275s → 0.809s`（`-36.5%`）。
- **B2（`backend/app/services/opportunity/engine.py`、`service.py`）**：`atr_percentile60` 改用 pandas 原生 Cython `rolling(60, min_periods=10).rank(pct=True, method="average")`（62.4×，覆盖 ties/NaN/±inf/索引对齐 `exact_eq=True`），向量化 `_left_scores` 五项 `apply(axis=1)`，并在 `_left_scores` 完成后立即按 `[start, end]` 裁剪。微基准 `4.568s → 1.027s`（`-77.5%`）。
- **B3（`backend/app/services/trend/engine.py`、`service.py`）**：`_prepare_factors` 后按 `[start, end]` 裁剪，向量化 `_calculate_scores` 五项 `apply(axis=1)` 与逐段精确线性插值（0 ULP），状态推进改为 `sort_values(["trade_date", "ts_code"], kind="mergesort").to_dict("records")` 消除逐日全表过滤与 `Series.copy()`。微基准 `3.647s → 0.219s`（`-94.0%`）。

---

## 4. 工作包 D 正式 12-Arm 单变量配对实测（Wave `c4b47157`）

### 4.1 逐轮明细（`root_measurement.wall_seconds` 与核心阶段）

| Arm | 规模 | 模式 | Root `wall_seconds` | `factor.total` (`engine`) | `trend.total` (`engine`) | `opportunity.total` (`engine`) | `candidate.lookup` | PG Temp (MiB) |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | Small | OFF | `32.241s` | `14.763s` (`4.574s`) | `5.089s` (`3.650s`) | `2.022s` (`1.435s`) | `1.405s` | `255.80` |
| 2 | Small | ON | `27.564s` | `14.302s` (`3.418s`) | `1.863s` (`0.282s`) | `0.843s` (`0.231s`) | `1.347s` | `255.80` |
| 3 | Small | ON | `26.390s` | `13.291s` (`3.469s`) | `1.773s` (`0.293s`) | `0.896s` (`0.227s`) | `0.827s` | `32.69` |
| 4 | Small | OFF | `32.065s` | `14.539s` (`4.519s`) | `5.019s` (`3.604s`) | `2.219s` (`1.519s`) | `1.337s` | `255.80` |
| 5 | Small | OFF | `31.563s` | `14.454s` (`4.666s`) | `4.918s` (`3.676s`) | `2.244s` (`1.605s`) | `0.791s` | `32.69` |
| 6 | Small | ON | `26.281s` | `13.630s` (`3.416s`) | `1.673s` (`0.270s`) | `0.833s` (`0.218s`) | `1.381s` | `249.37` |
| 7 | Medium | ON | `81.780s` | `43.420s` (`10.318s`) | `9.431s` (`1.033s`) | `7.387s` (`1.973s`) | `17.148s` | `6,451.11` |
| 8 | Medium | OFF | `105.599s` | `46.920s` (`14.390s`) | `20.107s` (`12.071s`) | `17.867s` (`12.098s`) | `16.697s` | `6,451.11` |
| 9 | Medium | OFF | `105.252s` | `46.648s` (`14.180s`) | `20.201s` (`12.129s`) | `17.731s` (`12.118s`) | `16.431s` | `6,451.11` |
| 10 | Medium | ON | `78.730s` | `41.424s` (`11.000s`) | `9.387s` (`1.120s`) | `7.501s` (`1.952s`) | `15.140s` | `5,759.27` |
| 11 | Medium | ON | `80.513s` | `42.999s` (`10.872s`) | `9.057s` (`1.005s`) | `7.716s` (`1.838s`) | `16.364s` | `6,451.11` |
| 12 | Medium | OFF | `104.769s` | `45.906s` (`13.961s`) | `20.367s` (`12.063s`) | `17.753s` (`12.109s`) | `16.568s` | `6,451.11` |

### 4.2 配对中位数与五层门禁核验（降幅 = `1 - ON/OFF`）

| 指标 | Small OFF → ON（降幅） | Medium OFF → ON（降幅） | 门禁要求与判定 |
|---|---:|---:|---|
| Root `wall_seconds` 中位数 | `32.065s → 26.390s`（**`-17.70%`**） | `105.252s → 80.513s`（**`-23.50%`**） | Small `>=5%`、Medium `>=10%`、3/3 对改善、0 回退 → **PASS** |
| Root `wall_seconds` P95（仅展示） | `32.241s → 27.564s` | `105.599s → 81.780s` | — |
| `engine.factors.compute` | `4.574s → 3.418s`（**`-25.27%`**） | `14.180s → 10.872s`（**`-23.33%`**） | Medium `>=20%` → **PASS** |
| `factor.total` | `14.539s → 13.630s`（**`-6.25%`**） | `46.648s → 42.999s`（**`-7.82%`**） | Medium `>=5%` → **PASS** |
| `trend.total`（`engine.trend.compute`） | `5.019s → 1.773s`（`-64.67%` / `-92.27%`） | `20.201s → 9.387s`（`-53.53%` / `-91.44%`） | 下游同步显著受益 |
| `opportunity.total`（`engine.opportunity.compute`） | `2.219s → 0.843s`（`-62.01%` / `-85.06%`） | `17.753s → 7.501s`（`-57.75%` / `-83.88%`） | 下游同步显著受益 |
| `candidate.lookup` | `1.337s → 1.347s`（`+0.75%`） | `16.568s → 16.364s`（`-1.23%`） | 无反弹 |
| 业务 SQL 次数 | 6/6 完全一致 | 6/6 完全一致 | 0 增加 → **PASS** |
| App 峰值 RSS / PG 峰值内存 | `266.54 → 264.80 MiB`（`-0.65%`）/ 共享 PG 高水位 `490.58 MiB`（单轮不可独立判定，见 §6） | `410.46 → 440.45 MiB`（`+7.31%`）/ 共享 PG 高水位 `1,188.26–1,229.50 MiB`（单轮不可独立判定，见 §6） | App RSS `<= +10%` → **PASS**；PG 峰值内存不可独立判定（见 §6） |
| 金融等价与安全退出 | 6/6 组内及跨 F06 一致，6/6 安全退出 | 6/6 组内及跨 F06 一致，6/6 安全退出 | 12/12 0 错配/0 泄漏/0 OOM/0 死锁 → **PASS** |

> 资源核对说明：执行前 `HOST_FREE_GIB = 16.26 GiB`（同时满足 `supervisor`/`launcher` 的 `10 GiB` 代码硬门槛与任务书建议的 `11 GiB` 预留线）；App CPU 降低 `-26.49%`（`92.330s → 67.873s`）。**[2026-12-16 P1 勘误已撤回]**：原报告中“Medium ON PG CPU 由 `167.764s` 增至 `204.375s`（`+21.82%`）”及“PG 峰值内存完全持平”结论系误用共享 PG 容器累计计数器与累计 cgroup 高水位，现正式撤回并修正为 §6 口径。

---

## 5. 后续建议与边界声明

- 现停止交付 ChatGPT 独立审阅，决定是否批准在获准环境逐步核验 F03/F04/F08 开关。
- **不替代百万行 1/3/12 月 `-30%` 正式验收合同**（仍为 `PERFORMANCE_OPEN`）；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false` 保持不变。

---

## 6. 独立审阅勘误（2026-12-16，`BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01` P1）

对既有只读 Wave `c4b47157-a198-428b-b663-f77112af7db5` 原始 `arm-1..12` 证据复核确认（全部原始文件原字节未改）：

1. **PG CPU 累计口径撤回**：12 轮共享同一 PG 容器（`pg_id = 7719744337160450086`），`terminal_pg.cpu_usec` 为容器生命周期单调累计值。原报告将累计值按 ON/OFF 直接求中位数得出的“Medium ON PG CPU `+21.82%`”系统计口径错误，**正式撤回**。
2. **相邻 Arm 近似差值（仅作参考，不可宣称为正式单轮 PG CPU 收益）**：按实际执行顺序做相邻终态快照差值（`cpu[i] - cpu[i-1]`，包含跨轮建库/迁移/造数/清理活动）：
   - **Small**（Arm 1 无前驱记 `null`）：OFF（Arm 4/5）`8.544s / 8.020s`（中位 `8.282s`）vs ON（Arm 2/3/6）`8.786s / 7.972s / 8.349s`（中位 `8.349s`，近似 `+0.81%`）。
   - **Medium**：OFF（Arm 8/9/12）`38.787s / 37.975s / 38.210s`（中位 `38.210s`）vs ON（Arm 7/10/11）`39.177s / 36.611s / 37.777s`（中位 `37.777s`，近似 `-1.13%`）。
3. **PG `memory.peak` 不可独立判定**：`terminal_pg.peak` 为共享 PG cgroup 单调累计高水位（`490.58 → 1,188.26 → 1,206.50 → 1,218.79 → 1,229.50 MiB`），**不可独立判定每轮 ON/OFF 的独立 PG 内存峰值**；原“PG 峰值内存完全持平 / 全部五层门禁均通过”措辞据此限定为：延迟/引擎/金融等价/SQL 次数/App 峰值 RSS 五项可独立观测指标通过，共享 PG 峰值内存记为 `INDETERMINATE_SHARED_CGROUP_WATERMARK`。

| Arm | 规模 | 模式 | PG 容器 ID | 累计 PG CPU (s) | 相邻近似 PG CPU 差值 (s) | 共享 PG `memory.peak` (MiB) |
|---:|---|---|---|---:|---:|---:|
| 1 | Small | OFF | `7719744337160450086` | `10.154` | `null`（首轮无前驱） | `490.58` |
| 2 | Small | ON | `7719744337160450086` | `18.940` | `8.786` | `490.58` |
| 3 | Small | ON | `7719744337160450086` | `26.912` | `7.972` | `490.58` |
| 4 | Small | OFF | `7719744337160450086` | `35.456` | `8.544` | `490.58` |
| 5 | Small | OFF | `7719744337160450086` | `43.476` | `8.020` | `490.58` |
| 6 | Small | ON | `7719744337160450086` | `51.825` | `8.349` | `490.58` |
| 7 | Medium | ON | `7719744337160450086` | `91.002` | `39.177` | `1,188.26` |
| 8 | Medium | OFF | `7719744337160450086` | `129.789` | `38.787` | `1,206.50` |
| 9 | Medium | OFF | `7719744337160450086` | `167.764` | `37.975` | `1,218.79` |
| 10 | Medium | ON | `7719744337160450086` | `204.375` | `36.611` | `1,218.79` |
| 11 | Medium | ON | `7719744337160450086` | `242.152` | `37.777` | `1,218.79` |
| 12 | Medium | OFF | `7719744337160450086` | `280.362` | `38.210` | `1,229.50` |

详见 R1 独立审阅整改验收报告：[BIZ_PERF_FACTOR_08_R1_REVIEW_FIX.md](BIZ_PERF_FACTOR_08_R1_REVIEW_FIX.md)。
