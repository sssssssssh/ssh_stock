<a id="factor07-r2-result"></a>

# BIZ-PERF-FACTOR-07-R2 候选等值查询优化与正式性能验证验收报告

## 1. 验收元信息

| 项目 | 事实值 |
|---|---|
| 任务 ID | `BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01` |
| 起点基线 SHA | `b36fd8d8a806f97d3d028ec5ea77958fd996ca4d` |
| 代码执行 SHA | `6c73e6ebc8f8e28fde6e3013386497d19970f9b1` |
| 代码 CI（4/4） | Main [49584023950](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023950)（`9308 passed, 1 skipped, 0 failed`，覆盖率 **`90.04%`**）、A4-1 [49584023875](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023875)、A4-2 [49584023758](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023758)、Publication V1.3 [49584023968](https://github.com/sssssssssh/ssh_stock/actions/runs/49584023968)（全部 `attempt 1 SUCCESS`） |
| 合同版本 | `factor02.measurement-sources.v24`（不变）、`factor02.safety-ast.v14`（9 模块 210 函数，不变）、[R1 业务来源 v8](r1_current_business_sources_v8.json)（`v2`–`v7` 原字节不变） |
| 正式实验 Wave | `9e4259d6-be6d-43c0-b917-af1aa7062254`（7/12 Arms `COMPLETE`，Arm 8 前检因 `host_ram_free = 9.56 GiB < 11.0 GiB` 安全触发 `F02_RESOURCE_DEFERRED` 关闭；0 替代 Wave） |
| 生产默认开关 | `publication_candidate_lookup_optimization_enabled = False`（保持关闭，OFF 路径零改动） |
| 最终定级 | **`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`** |

---

## 2. P0 历史遗留项整改验收

1. **自动性能门禁修复**：新增 `scripts/factor07_r2_perf_gate.py`（强制校验全部 9 项门禁）与 `tests/unit/test_factor07_r2_perf_gate.py`（7 项测试覆盖 5 类历史反例）；对原字节保留的历史 `STAGE1_PG17_SQL_VERIFICATION.json` 重评并生成外部勘误文件 `FACTOR07_STAGE1_VERDICT_CORRECTION.json`（`stage1_pass: True -> False`）。
2. **FACTOR-07 统计勘误**：修正 [BIZ_PERF_FACTOR_07_CANDIDATE_LOOKUP_INDEX_BOUND_FIX.md](BIZ_PERF_FACTOR_07_CANDIDATE_LOOKUP_INDEX_BOUND_FIX.md) 中 `R3_analyzed_multitable_factor_0pct_nonmonotonic` 的 `270,500 → 483,650` Shared Hit Blocks。
3. **历史容器 `ExitCode=137` 调查与新容器优雅退出**：只读核查 `factor07-app-01` / `factor07-pg17-01` 确认由 `StopTimeout=1s` + PID 1 `sleep`/活动 checkpoint 触发 `SIGKILL`（记录于 `PREVIOUS_EXIT_CAUSE_ANALYSIS.md`，未重启历史容器）；本轮新诊断容器 `factor07-r2-diag-app-01` 与 `factor07-r2-diag-pg17-01` 均通过 `CHECKPOINT;` + 优雅停机达成 `ExitCode=0`、`OOMKilled=false` 与 PG `"database system is shut down"`。
4. **`PROJECT_STATUS.md` 归档瘦身**：原字节归档至 [PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md](../archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md)（`archive_exact_match=true`），主文件由 `262,077` 字节缩减至 `49,174` 字节（`48.02 KiB <= 160 KiB`，释放 `212.9 KiB`），全部 39 个兼容锚点与 W04A 治理测试（`843 passed`）通过。

---

## 3. 第一阶段：隔离 PG17 四方向诊断摘要

在隔离 PG17.12（`work_mem=4MB`、`shared_buffers=512MB`、`autovacuum=on`，耗时 `152.75s`）验证方向 A/B/C/D：
- **方向 A（`SET LOCAL enable_hashjoin=off`）**：在 `UNCOMMITTED_9K` 退化至 `1,918.18 ms`、分块锯齿 `626–837 ms`，淘汰。
- **方向 B（`B1_BOUND_JSONB_ARRAY_SAOP`：`cand AS MATERIALIZED` + `c.row_key = ANY(CAST(:row_keys AS jsonb[]))`）**：在有统计信息场景命中 `pk_data_publication_row`（`1.56–4.01 ms`、`3–69` hits、`47K→100K` `1.00×` 零增长），在宽行 47K 场景消除 `OFF` 的 `44 MiB` 溢写（`114–136 ms → 11.7–13.9 ms`，`tw=0`）；但严格 `5,000` 块门禁标记了 `UNCOMMITTED_9K`（`9,124` 块，走 `idx_publication_row_entity`）与 `WIDE_R1/R2`（`5,275` 块，走 `idx_publication_row_date`）。
- **方向 C（`ANALYZE`）**：47K/204K 耗时 `143/192 ms`，且不可见未提交行并持锁，未采用。
- **方向 D（批次排序微基准）**：无法解决跨历史候选未命中，未采用。

---

## 4. 第二阶段：正式单变量配对 Wave `9e4259d6-be6d-43c0-b917-af1aa7062254` 实测结果

在洁净 SHA `6c73e6e` 上启动唯一一组 `factor06-compare`（固定 `source_verify=ON`、`factor_cpu=ON`、`factor_input_reuse=OFF`、其余 `OFF`，仅切换 `publication_candidate_lookup_optimization_enabled` `OFF` vs `ON`），完成 **7/12 Arms**（Small 6/6 + Medium Arm 7 ON）后，于 Arm 8 前检因 `host_ram_free = 9.56 GiB < 11.0 GiB` 安全触发 `F02_RESOURCE_DEFERRED` 关闭（`exit=CONFIRMED`、`wave_closure=CONFIRMED`，未启动替代 Wave）：

| 规模与指标 | OFF 中位数 / 参考 | ON（`B1`）中位数 / 单样本 | 变化 |
|---|---:|---:|---:|
| Small `wall_seconds`（3 OFF vs 3 ON） | `33.929s` | `60.571s` | **`+78.53%`** |
| Small `candidate.lookup`（3 OFF vs 3 ON） | `0.927s` | `27.147s` | **`+2,828.32%`** |
| Small `trade_status.total` | `1.713s` | `10.148s` | `+492.55%` |
| Small `factor.total` | `15.488s` | `24.611s` | `+58.90%` |
| Small `trend.total` | `5.549s` | `14.052s` | `+153.24%` |
| Small `opportunity.total`（autovacuum 后） | `2.338s` | `2.473s` | `+5.75%` |
| Small `pg_temp_bytes` | `36.69 MiB` | `6.43 MiB` | `-82.48%` |
| Medium Arm 7 ON `wall_seconds`（对比 F06 OFF） | `107.772s`（F06 参考） | `250.256s` | **`+132.2%`** |
| Medium Arm 7 ON `candidate.lookup`（`trade_status` 占 `122.37s`） | `13.750s`（F06 参考） | `153.152s` | **`+1,013.8%`** |
| Medium Arm 7 ON `pg_temp_bytes` | `4,761.18 MiB`（F06 参考） | `17.25 MiB` | `-99.64%` |

### 实测根因归因
- 在真实业务全链路中，`data_publication_row` 随新发布从空表（`reltuples=-1`）逐批增长至 `105,900` 行；在 `autovacuum` 尚未完成 `ANALYZE` 之前，PG17 优化器选择二级索引 `idx_publication_row_entity`（`(publication_id, table_name, entity_key)`），并对每条候选行在 CPU 中执行 `Filter: (row_key = ANY ($3::jsonb[]))`——即 **`O(N × 500)` 线性 JSONB 比较**。
- 在 Medium `trade_status`（212 批）阶段，该线性 CPU 过滤独占 `122.37s`（Arm 7 PG CPU 总计 `313.68s`）；直至 `autovacuum` 介入完成统计信息采样后（Small `opportunity.total`），耗时才回落至正常区间（`2.34s → 2.47s`），直接印证了第一阶段 `5,000` 块门禁的预警。

### 金融等价性与退出安全
- **金融输出**：7/7 已完成 Arms `100%` 字节等价（Small 6/6 组内及对比 FACTOR-06 一致；Medium Arm 7 ON 对比 FACTOR-06 一致；`candidate_source_mismatches = 0`；`independent_rr_readers_no_candidate_leak = True`）。
- **安全退出与资源账本**：7/7 `SUCCESS / PUBLISHED / LEASE_REVOCATION=CONFIRMED / SESSION_DRAIN=CONFIRMED`；Wave 关闭后运行中容器 `0`、`factor02-active.lock` 不存在；累计容器 `130 → 140`（`+10 ≤ +15`）、卷 `32 → 34`（`+2 ≤ +2`）、0 新镜像、0 新网络、历史资源零删除。

---

## 5. 结论与下一阶段建议

- **结论**：定级 **`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`**。连续三套纯 SQL 方案（`V11`、`RowCompareExpr`、`B1_BOUND_JSONB_ARRAY_SAOP`）均证明：在不调整 `data_publication_row` 索引结构或统计信息机制的前提下，纯 SQL 改写虽可消除 `97%–99.6%` 临时溢写，但无法同时绕过 PG17 缺统计信息时的执行计划退化。生产默认 `publication_candidate_lookup_optimization_enabled` 必须保持 **`False`**。
- **下一步建议（待 ChatGPT 独立审阅，当前 `FACTOR-08 = NOT_STARTED`）**：建议暂停在现有索引上的纯 SQL 候选查询折腾，将 **FACTOR-08** 转向更高确定性收益的 Python 计算热点（`trend.total 20.4s` + `opportunity.total 18.1s` = `38.5s`，占 Medium `107.8s` 的 ~36%）；如未来需重访 `candidate.lookup`，应以独立 Schema/索引 ADR 评估移除/延迟竞争二级索引或临时表 `ANALYZE` 方案。
