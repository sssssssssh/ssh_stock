<a id="factor10-part1-part2-result"></a>

# BIZ-PERF-FACTOR-10（Part 1 + Part 2）常规热点优化收口验收报告

- **日期**：2026-12-25
- **分支**：`master`
- **前序基线**：`d163a78221c2fcb0b06f4e04b41deef1a01c34bc`（FACTOR-09 工程收口，4/4 CI `attempt 1 SUCCESS`） / `96ec24ad670ace5877af4746e7c4b87c4f2f6d14`（FACTOR-09 文档收口）
- **本阶段代码与 CI 验收提交**：
  - Part 1（因子引擎向量化）：`a31e905e5616083de766f11ffe511d85f15fc458`
  - Part 2（`read_calculation_frame` 元组直建 DataFrame）：`2341b250701278f71f87a5db89de550173adfdff`
  - 治理锚点修复与 4/4 CI 全绿验收 SHA：**`03727fe8ccd694e167f30f6260e0e21d364e691a`**
- **生产默认配置边界**：`backend/app/core/config.py` 中全部 11 项优化/诊断开关均保持默认 **`False`**；零数据库迁移、零索引改动、零金融公式/业务口径改动、零触碰本地业务容器 `ssh_stock_local-*` 与 `stock_db_local`。

## 一、改动内容与等价边界

本阶段围绕 FACTOR-09 R5 归因暴露的常规场景计算与 Python GC gen2 热点，在既有门控开关 `recalculation_latency_optimization_enabled`（默认 `False`）下完成两项最小优化，OFF 路径保持原样不变：

1. **Part 1 — 因子引擎 `groupby.transform(lambda)` 向量化（`a31e905e`）**：
   - 文件：`backend/app/services/factors/engine.py`、`tests/unit/test_factor10_vectorized_engine.py`
   - 在 `optimize_latency=True` 分支下，将 28 处 `groupby.transform(lambda ...)` 替换为原生 Cython 路径 `groupby("ts_code", sort=False).rolling(...)/.shift(...)`，消除跨股票 Python lambda 循环开销与大量临时 Series 对象分配。
2. **Part 2 — 计算帧读取元组直建 DataFrame（`2341b250`）**：
   - 文件：`backend/app/repositories/calculation_frame.py`、`tests/unit/test_factor10_vectorized_engine.py`
   - 在 `recalc_latency_opt_enabled(get_settings())` 分支下，使用 `result.partitions(FETCH_ROWS)` 原始行元组与 `pd.DataFrame(rows, columns=tuple_keys)` 替代 `result.mappings()` 逐行字典构造，降低常规全量读取阶段的 Python 字典对象分配与 GC gen2 压力。
3. **锚点修复（`03727fe8`）**：
   - 文件：`DECISION_LOG.md`
   - 补齐前序 `96ec24ad` 遗漏的 `<a id="dec-20261224-factor09-closeout"></a>` 锚点标签，修复 `tests/unit/test_w04a_line_ending_integrity.py` 8 项 `W04A_CURRENT_ANCHOR_MISSING` 失败。

## 二、隔离 PG17 80 股常规场景三臂对照实测

外部原始日志：`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_10\logs\f10_part2_3arm_80stock.log`（隔离合成 PG17，独立容器与数据库，不影响用户本地业务栈）。

| 对照臂 | 开关配置 | 端到端等待 (`wait`) | `factors_compute` | `raw_prereq` | Python `gc_gen2` | App RSS | PG `temp` | 10/10 表业务等价 |
|---|---|---:|---:|---:|---|---:|---:|---|
| `arm_a_base` | `F08=OFF` | `46.9361 s` | `6.3051 s` | `2.0478 s` | `41x / 4285.908 ms` | `298.23 MiB` | `0` | 基准 |
| `arm_b_f10_vec` | `F08=ON`（Part 1 + Part 2） | **`29.6427 s`** | **`2.1374 s`** | `2.0029 s` | **`29x / 2982.139 ms`** | `298.16 MiB` | `0` | **PASS (`true`)** |
| 相对基准变化（B vs A） | — | **`-17.2934 s (-36.84%)`** | **`-4.1677 s (-66.10%)`** | `-0.0449 s` | **`-12x / -1303.769 ms`** | `-0.07 MiB` | `0` | **100% 等价** |

- 补充观测：`arm_c_f10_both`（额外叠加 `raw_preflight_batch_enabled=True`）虽使 `raw_prereq` 降至 `1.0576 s`（`-0.9453 s`），但端到端为 `31.9354 s`（较 `arm_b_f10_vec` `+2.2927 s`），说明 `raw_preflight_batch_enabled` 在 80 股常规场景下暂不构成净端到端正收益，本次仅保留 Part 1 + Part 2 成果。
- 边界声明：以上为 80 股常规隔离合成对照验证结果，**不替代**正式 12-Arm `factor08-compare` 复验或百万行 1/3/12 月 `-30%` 长期性能合同验收（`PERFORMANCE_OPEN`）。

## 三、GitHub Actions 4/4 CI 验收结果（SHA `03727fe8ccd694e167f30f6260e0e21d364e691a`）

| 工作流 | Run ID | 结论 / 尝试 | 耗时 | 链接 |
|---|---|---|---:|---|
| **CI** (`ci.yml` #372) | `51631959050` | `SUCCESS` (attempt 1) | `1h 14m 33s` | https://github.com/sssssssssh/ssh_stock/actions/runs/51631959050 |
| **A4-1 read baseline diagnosis** (#220) | `51631959084` | `SUCCESS` (attempt 1) | `2m 9s` | https://github.com/sssssssssh/ssh_stock/actions/runs/51631959084 |
| **A4-2 isolated read experiments** (#219) | `51631959108` | `SUCCESS` (attempt 1) | `8m 6s` | https://github.com/sssssssssh/ssh_stock/actions/runs/51631959108 |
| **Publication V1.3** (#223) | `51631959272` | `SUCCESS` (attempt 1) | `2m 41s` | https://github.com/sssssssssh/ssh_stock/actions/runs/51631959272 |

- Main CI 详细统计：后端全量 pytest **`9,398 passed, 1 skipped, 0 failed, 0 errors`**（JUnit 汇总 `12,166` 条用例，批准跳过 `1`），覆盖率 **`90.21%`**（阈值 `70%`）；前端 `npm run test:coverage` **`23/23` 文件、`179/179` 用例全绿**。
- 历史冻结合同（`r1 v2..v10`、`factor02 v1..v26`、`AST v1..v16`）保持原字节不变。

## 四、四项独立结论与后续方向

| 维度 | 结论 |
|---|---|
| 代码保留 | **YES**（`a31e905e` + `2341b250` + `03727fe8`，4/4 CI 全绿） |
| 80 股隔离常规对照通过 | **YES**（`-36.84%` 端到端，`-66.10%` 因子引擎，10/10 表等价） |
| 长期正式达标（百万行 1/3/12 月 `-30%`） | **NO**（`PERFORMANCE_OPEN`） |
| 生产默认启用 | **NO**（全部 11 项优化/诊断开关默认保持 `False`） |

**建议后续方向**：
1. 核查本地 Docker 业务环境配置与历史发布超时日志，评估分步验证 F03 + F04 + F08（含 FACTOR-10 Part 1 + Part 2）开关的启用与回退方案；
2. 如继续推进 `FACTOR-10` Part 3，优先拆解 80 股剩余 `29.64 s` 中的其余 Python GC gen2（`2.98 s`）、`raw_prereq` 与 `stock_factor_daily.store` 写入成本；
3. 保持 `S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V10 execution_authorized=false`。
