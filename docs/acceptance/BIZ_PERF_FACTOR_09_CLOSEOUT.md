<a id="factor09-closeout-01-result"></a>

# BIZ-PERF-FACTOR-09 阶段工程收口与验收报告

- **任务编号**：`BIZ-PERF-FACTOR-09-CLOSEOUT-01`
- **日期**：`2026-12-24`
- **主分支**：`master`
- **代码提交**：
  - 主体工程落库：`b1922ec63b1db7bfcfc9cdd94ef3a34faeb791df`（31 files）
  - 诊断时钟与预算 `monotonic()` 隔离修复（最终代码基线）：**`d163a78221c2fcb0b06f4e04b41deef1a01c34bc`**
- **合同接续**：新增 [r1_current_business_sources_v10.json](r1_current_business_sources_v10.json)（`execution_authorized: false`，`OFFLINE_INTEGRITY_ONLY`）；全部历史冻结合同（`r1 v2..v9`、`factor02 v1..v26`、`AST v1..v16`）原字节不变。

## 一、四条 GitHub Actions CI 验收结果（SHA `d163a78221c2fcb0b06f4e04b41deef1a01c34bc`）

| 工作流 | Run ID | 结果 | 备注 |
|---|---|---|---|
| **Main CI (`ci.yml`)** | [51584162177](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162177) | **attempt 1 SUCCESS** | 总耗时 `47m 35s`（`test 47m 18s`、`lookup-diagnosis 1m 11s`、`workflow-contracts 41s`、`dependency-audit 17s`） |
| **A4-1 (`ab-read-a4-1.yml`)** | [51584162525](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162525) | **attempt 1 SUCCESS** | 完整通过 |
| **A4-2 (`ab-read-a4-2.yml`)** | [51584162189](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162189) | **attempt 1 SUCCESS** | 总耗时 `7m 50s`（`contract-and-safety 7m 20s`） |
| **Publication V1.3 (`publication-v13.yml`)** | [51584162342](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162342) | **attempt 1 SUCCESS** | 完整通过 |

## 二、本阶段落库能力清单

1. **取消请求防阻塞（`CANCEL-LOCK-01`）**：`backend/app/api/v1/jobs.py`、`backend/app/repositories/job_run.py` 与前端 `frontend/src/App.vue` / `App.test.ts` 完成有界锁等待与 HTTP 409 忙态响应合同，消除作业运行期间取消接口长阻塞。
2. **原子发布精确归因与执行诊断（`B0` / `B0-R1`）**：`backend/app/services/execution_diagnostics.py`、`backend/app/services/data_publication.py`、`backend/app/services/recalculation.py` 补齐发布语句级上下文归因、未确认提交不误报 `PUBLISHED`、诊断计时与预算截止 `monotonic()` 隔离。
3. **候选主键强类型、PostgreSQL 整数范围与载荷校验加固（`FETCH-01-R4/R5`）**：`data_publication.py` 中 `_validate_staged_candidate_rows` 与 `_verify_candidate_key_invariants` 强制校验 `sector_id`（`int4`）、`signal_id`（`int8`）真实范围，通过 SQL `CASE` 短路求值拒绝 `1.0`/`1.5`/`bool`/越界整数/非数组 `row_key`/非对象 `row_data`（`[]`）/空字符串，保留合法旧空键墓碑；隔离 PG17 实测 12/12 反例与 19/19 完整生产发布/取消回滚/异常拒绝生命周期全通过。
4. **实验优化开关默认关闭留档**：`publication_entity_lookup_optimization_enabled` 与 `publication_candidate_analyze_enabled` 均默认 `False`（`backend/app/core/config.py` 全量 11 项优化/诊断开关默认全为 `False`），零迁移、零索引/触发器改动、零策略公式改动。
5. **本地 Docker 运行编排**：新增 `docker-compose.local.yml` 与 `docs/runbooks/local_docker.md`。

## 三、性能实测定位与停止边界（FETCH-01-R5 结论）

- 在隔离 PG17 80 股 / 22 交易日受限双向配对诊断中：
  - **尖峰对照（Pair 1 `OFF → ON`）**：`60.2397 s → 32.2990 s`（**-27.9407 s / -46.38%**，消除 10.007 s `fetchmany` 尖峰与 3,300 万次无效缓冲命中），8/8 门禁全过。
  - **常规对照（Pair 2 `ON → OFF`，首次测得双臂常规样本）**：`33.3930 s → 32.8952 s`（**-0.4978 s / -1.49%**），`ts_lookup` 下降 52.4%，但整库 `blks_hit` 微增 +0.68% 触发原严格门禁 `target_paths_improved=false`。
- **决策结论**：停止继续在 `publication_entity_lookup_optimization_enabled` 单分支投入，保留其作为默认关闭的尾延迟护盾代码；常规场景 32.9 s 的真正大头已归因至 `factors.compute.compute`（4.81 s）、全作业 Python GC gen2（3.48 s）、`raw_prerequisites.query`（1.80 s / 272 次 SQL）与 `stock_factor_daily.store`（1.52 s）。

## 四、四项独立结论与保留未闭环项

- **代码保留**：`YES`（已通过 4/4 GitHub Actions CI）
- **实验通过**：`NO`（`entity_lookup` 常规对 `blks_hit` 门禁未过）
- **正式达标**：`NO`（百万行 / 1-3-12 月 `-30%` 合同继续 `PERFORMANCE_OPEN`）
- **生产启用**：`NO`（全部生产开关继续默认 `False`）
- **继续保持 OPEN 的历史事项**：历史 4 次发布超时与 1 次范围核对超时、用户现场配置核验（`UNKNOWN`）、160 股/全市场容量验收。
