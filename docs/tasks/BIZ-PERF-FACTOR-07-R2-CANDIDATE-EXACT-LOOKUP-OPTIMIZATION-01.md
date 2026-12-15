# BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01

- **状态**：`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE / INDEPENDENT_REVIEW_PENDING`
- **唯一任务**：`BIZ-PERF-FACTOR-07-R2`
- **起点基线 SHA**：`b36fd8d8a806f97d3d028ec5ea77958fd996ca4d`
- **代码执行 SHA**：`6c73e6ebc8f8e28fde6e3013386497d19970f9b1`（4/4 CI `attempt 1 SUCCESS`，Main [49584023950](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023950) `9308 passed, 1 skipped, 0 failed`，覆盖率 `90.04%`）
- **验收报告**：[BIZ_PERF_FACTOR_07_R2_CANDIDATE_EXACT_LOOKUP.md](../acceptance/BIZ_PERF_FACTOR_07_R2_CANDIDATE_EXACT_LOOKUP.md#factor07-r2-result)

## 完成清单

1. **P0 遗留项整改（4/4 完成）**：
   - 修复 FACTOR-07 第一阶段自动性能验收门禁（`scripts/factor07_r2_perf_gate.py` + 7 项回归测试 + 外部 `FACTOR07_STAGE1_VERDICT_CORRECTION.json`，历史原始 JSON 原字节保留）。
   - 修正 FACTOR-07 文档 `R3_analyzed_multitable_factor_0pct_nonmonotonic` 统计勘误（`270,500 → 483,650`）。
   - 只读查明历史容器 `ExitCode=137` 根因（`PREVIOUS_EXIT_CAUSE_ANALYSIS.md`）；本轮诊断容器均优雅退出（`ExitCode=0`、`OOMKilled=false`）。
   - 归档 `PROJECT_STATUS.md`（`262,077 → 49,174` 字节，`48.02 KiB <= 160 KiB`，原字节归档至 `docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md`）。
2. **第一阶段隔离 PG17 诊断**：完成方向 A/B/C/D 实测；筛选 `B1_BOUND_JSONB_ARRAY_SAOP`（`cand AS MATERIALIZED` + `= ANY(CAST(:row_keys AS jsonb[]))`）进入候选实现，合同接续 `r1_current_business_sources_v8.json`（`v24`/`AST v14` 与历史合同原字节不变）。
3. **唯一一次正式配对实验（Wave `9e4259d6-be6d-43c0-b917-af1aa7062254`）**：
   - 完成 7/12 Arms（Small 6/6 + Medium Arm 7 ON），Arm 8 前检因 `host_ram_free = 9.56 GiB < 11.0 GiB` 安全触发 `F02_RESOURCE_DEFERRED` 关闭，未启动替代 Wave。
   - 7/7 金融输出 100% 一致、安全退出全确认；但真实业务暴露缺统计信息下 PG17 误选 `idx_publication_row_entity` 并执行 `O(N × 500)` CPU 线性过滤，导致 Small E2E `+78.53%`（`33.929s → 60.571s`）、Medium Arm 7 ON `250.256s`（`trade_status` 独占 `122.37s`）。
4. **最终决策**：保持生产默认 `publication_candidate_lookup_optimization_enabled = False`，定级 `FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`，停止交 ChatGPT 独立审阅，`FACTOR-08 = NOT_STARTED`。
