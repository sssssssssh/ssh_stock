<a id="storage-retention-warmup-reuse-01-result"></a>

# STORAGE-RETENTION-01 与 WARMUP-REUSE-01 收口验收报告

- **日期**：2026-12-26
- **分支**：`master`
- **前序基线**：`03727fe8ccd694e167f30f6260e0e21d364e691a`（`FACTOR-10` Part 1 + Part 2 代码 4/4 CI 全绿）/ `072b1e2063a9bcc2617c11c95d1cad862a3078bf`（`FACTOR-10` 文档 4/4 CI 全绿）
- **本阶段代码与 CI 验收提交**：
  - 阶段 1（`STORAGE-RETENTION-01` 迁移 `0059`、分批清理服务与本地 PG17 内存调优）：`7bf3cc0fcb993b5410584bdd87d98cc154f4133b` → CI 合同对齐修复 `d1ded190e73f704178c73c62b5d1490a1930ece1` / `b1a617df9fc109882f3909adf8345431ffe9aae7` / **`92926e53159133833a11f6cd907c2d993b9dc226`**（4/4 CI `attempt 1 SUCCESS`）
  - 阶段 2（`WARMUP-REUSE-01` fail-closed 预热复用与 R1 `v11` 合同接续）：`f2adc9e446643cde55c5a6c7014682c450033c76` → 兼容修复 **`9a1a5fb450b8639e4baa0f6c30c19330f33716e8`**（4/4 CI `attempt 1 SUCCESS`）
- **生产默认配置边界**：`backend/app/core/config.py` 中全部 11 项优化/诊断开关默认均保持 **`False`**；零金融公式/选股口径改动；`data_publication`、`data_publication_preimage`、`data_publication_source`、`data_publication_scope` 审计表继续保持 100% append-only 不可变。

## 一、问题根因（本地 `stock_db_local` 实测体检）

2026-12-25 经负责人明确授权对本地 `ssh_stock_local-*` 与 `stock_db_local` 执行纯只读体检，定位出本地补算耗时恶化（3h → 19.6h）、5 次 `STATEMENT_TIMEOUT` 与 90 GB 磁盘膨胀的三环根因：

1. **90% 暂存行是永不发布的预热废行（10× 写放大）**：`recalculation.py` 每次补算均按 `_factor_warmup_start(..., trading_days=250)` 重算并将 250 天预热行写入 `data_publication_row`，而 `finish_publication()` 仅发布 `[start, end]`（如 18～21 天仅发布 40 万～47 万行，实际写入暂存表 453 万～459 万行，放大 `9.8×`–`11.2×`）。
2. **终态暂存载荷永久锁死**：`0058` 触发器 `protect_data_publication_evidence()` 禁止删除已终态（`PUBLISHED` / `ABORTED`）的 `data_publication_row`，导致仅 10 次发布（`6 ABORTED` + `4 PUBLISHED`）即在 `data_publication_row` 中累积 **`84 GB`（`55,690,189` 行，占全库 90 GB 的 `93.3%`）**，而全部正式行情/因子/机会业务表合计仅约 `~5.0 GB`。
3. **PG17 默认内存过低**：本地 `ssh_stock_local-postgres-1` 仍使用 `shared_buffers=128MB`、`work_mem=4MB`、`max_wal_size=1GB` 对 84 GB 巨表刷盘。

## 二、阶段 1（`STORAGE-RETENTION-01`）交付与本地实测结果

- **Alembic 迁移 `0059_publication_row_retention`**：更新 `protect_data_publication_evidence()`，仅当 `TG_TABLE_NAME='data_publication_row'`、`TG_OP='DELETE'`、`current_state IN ('PUBLISHED','ABORTED')` 且当前事务显式设置 `SET LOCAL ssh_stock.publication_row_purge_authorized = 'on'` 时允许删除暂存载荷；普通 `DELETE/UPDATE/INSERT` 及 4 张审计表仍 100% 拒绝；`downgrade()` 无损还原至 `0058`。
- **分批清理服务与 CLI**：新增 `backend/app/services/publication_retention.py` 与 CLI `publication-row-purge-check` / `publication-row-purge --confirm`（按 `ctid` 分批提交、每批 `FOR KEY SHARE` 复核终态、`--vacuum-full` 遇活动 `PREPARING` 自动降级为非阻塞 `VACUUM (ANALYZE)`）。
- **本地 Docker PG17 调优与空间回收实测**（经负责人明确确认范围后执行）：
  - `docker-compose.local.yml` PG17 升级为 `shm_size=1gb`、`shared_buffers=1GB`、`work_mem=32MB`、`maintenance_work_mem=512MB`、`effective_cache_size=4GB`、`max_wal_size=4GB`、`checkpoint_completion_target=0.9`。
  - 清理 10 次终态任务共删除 **`55,690,189` 行**（`562` 批，耗时 `36m 30s`）并完成 `VACUUM (FULL, ANALYZE)`：
    - `stock_db_local` 总大小：**`90 GB → 6,281 MB`（~6.13 GB，回收 83.9 GB / `-93.2%`）**；
    - `data_publication_row`：**`84 GB → 32 kB`（`0` 行）**；
    - `data_publication`（`10` 条）、`data_publication_preimage`（`878,403` 行 / `1,167 MB`）及全部正式业务表 **100% 完整保留**。

## 三、阶段 2（`WARMUP-REUSE-01`）交付与等价验证

- **严格 fail-closed 预热复用校验器**（`backend/app/services/warmup_reuse.py` + `backend/app/services/recalculation.py`）：
  - 仅在 `recalculation_latency_optimization_enabled=True`（生产默认 `False`）下生效，OFF 路径零改动；`validate_recalculation_raw_prerequisites(db, analysis_start, end)` 仍校验全范围原始数据。
  - 同时满足四道硬门禁才将 `stage_start` 推进至 `start`：（1）非 `dirty_repair` 且无 `OPEN/PROCESSING/FAILED` 脏区间覆盖 `< start`；（2）5 张上游派生公开表（`stock_trade_status_daily`、`stock_factor_daily`、`market_daily`、`sector_factor_daily`、`stock_state_daily`）在 `[analysis_start, warmup_end]` 全交易日覆盖且 `calc_version`/`config_hash`/`algo_version` 完全匹配；（3）预热边界日 `stock_factor_daily` 与 `stock_state_daily` 行数严格相等且非空；（4）4 张带时间戳原始表在预热区间的最新更新时间 `<=` 5 张派生表最早 `calculated_at`。任意一项不满足即 fail-closed 回退完整 250 天 `analysis_start`。
- **真实隔离 PG17 端到端零差异验证**（`tests/integration/test_warmup_reuse_equivalence.py`）：
  - `ON` 臂增量补算 `warmup_reused=True`，写入 `data_publication_row` 的预热行数降至 **`0` 行**，全部 7 张发布表输出与 `OFF` 臂 **100% 零差异一致**；
  - 3 项 PG17 故障注入（原始表更新、`OPEN` 脏区间、删除预热日状态行）均 100% 拒绝复用。
- **R1 合同接续**：新增 `docs/acceptance/r1_current_business_sources_v11.json`（`execution_authorized=false`，历史 `v2..v10` 原字节不变）。

## 四、GitHub Actions 4/4 CI 验收结果

### 阶段 1 验收基线 SHA `92926e53159133833a11f6cd907c2d993b9dc226`（4/4 `attempt 1 SUCCESS`）
- **CI** (`#377`, `51744062565`, `58m 23s`): `9,404 passed, 1 skipped, 0 failed`, 覆盖率 `90.20%`, 前端 `23/23` (`179/179`), Alembic `0059_publication_row_retention` — https://github.com/sssssssssh/ssh_stock/actions/runs/51744062565
- **A4-1** (`#225`, `51744062585`) / **A4-2** (`#224`, `51744062511`) / **Publication V1.3** (`#228`, `51744062544`) — 全部 `attempt 1 SUCCESS`。

### 阶段 2 最终代码基线 SHA `9a1a5fb450b8639e4baa0f6c30c19330f33716e8`（4/4 `attempt 1 SUCCESS`）
| 工作流 | Run ID | 结论 / 尝试 | 耗时 | 链接 |
|---|---|---|---:|---|
| **CI** (`ci.yml` #379) | `51802914493` | `SUCCESS` (attempt 1) | `47m 43s` | https://github.com/sssssssssh/ssh_stock/actions/runs/51802914493 |
| **A4-1 read baseline diagnosis** (#227) | `51802914516` | `SUCCESS` (attempt 1) | `2m 40s` | https://github.com/sssssssssh/ssh_stock/actions/runs/51802914516 |
| **A4-2 isolated read experiments** (#226) | `51802914580` | `SUCCESS` (attempt 1) | `9m 18s` | https://github.com/sssssssssh/ssh_stock/actions/runs/51802914580 |
| **Publication V1.3** (#230) | `51802914693` | `SUCCESS` (attempt 1) | `2m 29s` | https://github.com/sssssssssh/ssh_stock/actions/runs/51802914693 |

- Main CI 详细统计：后端 **`9,409 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.21%`**；前端 **`23/23` 文件、`179/179` 用例全绿**；Alembic `current == heads == 0059_publication_row_retention`；`ruff` 0 错误。

## 五、四项独立结论与后续方向
- 代码保留=`YES`、隔离 PG17 功能与等价验证通过=`YES`、长期百万行 1/3/12 月 `-30%` 正式达标=`NO`（`PERFORMANCE_OPEN`）、生产默认启用=`NO`（全部 11 项默认 `False`）。
- 下一步：在本地 `6.1 GB` 健康库 + `PG17 1GB` + `F03/F04/F08/F10` + `WARMUP-REUSE-01` 组合下实测日常增量补算表现；工程性能稳定后，将重心回归选股策略、因子有效性与研究回测核心业务目标。
