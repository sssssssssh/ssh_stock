<a id="factor08-r1-review-fix-01-result"></a>

# BIZ-PERF-FACTOR-08-R1 独立审阅整改验收报告

## 1. 一页结论（三类状态严格区分）

| 状态维度 | 实测结论 |
|---|---|
| **1. 历史性能结论保留** | FACTOR-08 既有 12-Arm 正式 Wave **`c4b47157-a198-428b-b663-f77112af7db5`**（`12/12 COMPLETE`）全部原始证据原字节未改：Small E2E **`32.065s → 26.390s`（`-17.70%`）**、Medium E2E **`105.252s → 80.513s`（`-23.50%`）**、Medium `engine.factors.compute` **`-23.33%`**、`factor.total` **`-7.82%`**。本轮未启动新 12-Arm 正式实验。 |
| **2. 本轮 R1 工程整改** | **全部通过（PASS）**。已完成 P0-1（`factor02_runner.py:build_plan()` 业务来源校验按模式精确分派）、P0-2（`factors/engine.py:_max_drawdown60_output_only()` 非有限值 `+inf`/`-inf`/`NaN` `np.isfinite(window).all()` 边界修复，在锁定 App 镜像 `pandas 3.0.5 / numpy 2.3.3` 下 `check_exact=True`）、P1（Wave `c4b47157` 共享 PG 累计 CPU 撤回与共享 `memory.peak` 不可独立判定勘误）及合同接续（`v26` / `AST v16`，`R1 v9` 与全部历史合同原字节不变）。 |
| **3. 用户现场状态** | **仍未验证（`UNKNOWN / PERFORMANCE_OPEN`）**。未访问生产数据库、业务 `.env` 或 TuShare，生产默认开关全部保持 **`False`**，正式百万行 1/3/12 月 `-30%` 性能合同仍为 **`PERFORMANCE_OPEN`**。 |

---

## 2. 整改元信息与合同变更

| 项目 | 事实值 |
|---|---|
| 任务 ID | `BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01` |
| 起点基线 SHA | `b57244b80e81ac6decbdfce474568ef008e2adce`（FACTOR-08 文档收口提交） |
| R1 代码修复 SHA | `f9c78234a29e2d64fd2b76d318ddcc521b46cc3f` |
| 真实 `repository_facts()`（洁净 `f9c78234`） | `head == origin_master == f9c78234...`、`pinned_sources_verified = true`、`business_sources_verified = false`、`factor03_business_sources_verified = false`、`factor08_business_sources_verified = true` |
| 合同接续 | 新增 [v26 来源合同](factor02_measurement_sources_v26.json)（更新 `scripts/factor02_runner.py` SHA256）、[AST v16](factor02_safety_ast_contract_v16.json)（9 模块 210 函数，0 删除）；`v25`、`AST v15`、`R1 v9`（未列 `factors/engine.py`）及全部历史合同原字节不变 |
| 生产默认开关 | `recalculation_latency_optimization_enabled = False`（全部优化开关默认 `False`） |

---

## 3. P0-1 / P0-2 RED → GREEN 实测记录

### 3.1 P0-1：`scripts/factor02_runner.py:build_plan()` 业务来源分派修复

- **RED 复现**（修复前 `b57244b` 洁净工作区）：真实 `repository_facts(Path('.'))` 返回 `pinned_sources_verified=true`、`factor03_business_sources_verified=false`、`factor08_business_sources_verified=true`；调用 `build_plan("factor08-compare", ...)` 在 `host_preflight` 之前直接抛出 `ValueError("F02_CHECKOUT_IDENTITY")`。
- **最小修复**：`scripts/factor02_runner.py:build_plan()` 按模式精确分派：
  - `factor08-compare` → `facts.get("factor08_business_sources_verified") is True`
  - `factor03/04/05/06-compare` → `facts.get("factor03_business_sources_verified") is True`
  - `baseline` → `facts.get("business_sources_verified") is True`
  - `smoke` 保持开发工作区语义不变。
- **GREEN 验证**：新增 `Factor08R1BuildPlanDispatchTests`（覆盖全矩阵正反路径、缺键、`pinned=False`、`HEAD != origin/master`、脏工作区、未授权文件及 `smoke`），宿主机定向套件 **`680 passed`**（含合同/AST/R1/W04A/CI-OPT-01）。

### 3.2 P0-2：`backend/app/services/factors/engine.py:_max_drawdown60_output_only()` 非有限值修复

- **RED 复现**（锁定 App 镜像 `ssh-stock-factor-recovery-app:20261117-01`，`pandas 3.0.5 / numpy 2.3.3`，`cpu=False/True`）：60 行全 1 序列将第 31 行置为 `+inf` / `-inf` / `NaN`：
  - `+inf`：`OFF = None`，`ON = -1.0`（偏差复现）
  - `-inf`：`OFF = None`，`ON = -inf`（偏差复现）
  - `NaN`：`OFF = None`，`ON = None`
- **最小修复**：`_max_drawdown60_output_only()` 窗口有效性判断由 `not np.isnan(window).any()` 改为 `np.isfinite(window).all()`。
- **GREEN 验证**：新增 `test_f08_r1_p0_2_nonfinite_zero_negative_and_sliding_positions_exact`（覆盖 `+inf`/`-inf`/`NaN` 在窗口首/中/尾/刚滑出、全 1、零值 `0/0`、负值、59/60/61 行边界、`cpu=False/True`、`check_exact=True`、无效窗口跳过内核 `calls == 0`）与 `test_f08_r1_p0_2_cancellation_not_swallowed_and_downstream_s5_boundary_parity`。在锁定 App 镜像中运行因子/趋势/机会套件：**`42 passed in 10.86s`**。

---

## 4. P1：Wave `c4b47157` 只读 PG CPU 与内存峰值勘误

已完成只读复算脚本与离线单测（归档于外置证据目录 `BIZ_PERF_FACTOR_08_R1_REVIEW_FIX_01/P1_PG_CPU_MEM_ERRATA.json`），正式勘误已同步写入 [BIZ_PERF_FACTOR_08_RECALCULATION_LATENCY.md](BIZ_PERF_FACTOR_08_RECALCULATION_LATENCY.md#L70-L108)：
- **撤回** 原“Medium ON PG CPU `+21.82%`”累计口径结论；
- **给出相邻 Arm 近似差值（附跨轮活动限制声明）**：Medium OFF `38.210s` vs ON `37.777s`（近似 `-1.13%`）；Small OFF `8.282s`（Arm 1 无前驱为 `null`）vs ON `8.349s`（近似 `+0.81%`）；
- **明确共享 PG `memory.peak`（`490.58 → 1,229.50 MiB`）为累计高水位，不可独立判定单轮 PG 峰值内存**，并据此限定原“五层门禁全部通过”的适用范围。
