# BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01：PostgreSQL 查询性能归因、临时文件溢写治理及候选查询优化

## 1. 任务范围与约束

- **承接基线**：FACTOR-05（代码 `4fe2731a4be67ab80a9747faa31a9777c904f398` / 文档 `d93d2250c04c954d337e4f5c15f94b3a07f7d720`，Wave `1afa2889-7c15-475c-9334-6121df5268e1`，结论 `LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`）。
- **核心目标**：
  1. 在隔离合成数据 Docker PG17 环境中精确归因 Medium 单轮约 `6.30 GiB / 1,849` 个 PG17 临时文件溢写与 `candidate.lookup`（`16.860s / 696` 次）的真实 SQL、执行算子与索引匹配行为，完成 `work_mem`（`4MB/8MB/16MB/32MB`）会话级对照与 `candidate.store` 非 `ANALYZE` 计划检查。
  2. 对最有证据支持的查询瓶颈实施单一方向、默认关闭（`publication_candidate_lookup_optimization_enabled=False`）、零表结构/迁移变更的最小 SQL 优化，并在 `ExecutionPolicy` 中完成向后兼容的 `v3` 开关持久化与恢复隔离。
  3. 补齐定向 RED/GREEN 单元与真实 PG17 集成回归、恢复覆盖率至 `>= 90.02%`，完成 4/4 GitHub Actions CI。
  4. 执行严格单变量 12-Arm 正式配对实验（`factor06-compare`：固定 `source_verify=ON`、`factor_cpu=ON`、`factor_input_reuse=OFF`、其余开关 `OFF`，固定 `work_mem=4MB`、`shared_buffers=512MB`、`autovacuum=on`，仅切换 `publication_candidate_lookup_optimization_enabled` `OFF` vs `ON`）。
  5. 验证 100% 金融输出等价性（组内 OFF/ON 及跨 Wave 对比 FACTOR-02/03/04/05）、按冻结三层门禁如实定级、更新治理文档并完成文档 4/4 CI，交 ChatGPT 独立审阅。
- **硬性禁令**：不修改金融公式/权重/选股规则/表结构/索引/Alembic 迁移/全局 `work_mem`/autovacuum/CI 工作流/生产默认开关（全部 `False`）；不删除历史 Docker 容器、数据卷或失败现场；不跳过实测或改写冻结阈值；不启动 `FACTOR-07` 或百万行级实验。

## 2. 本轮交付与代码基线

- **业务优化代码提交 SHA**：`7c91221680f50ba153c8c80235b934bc5041facd`（仅改动 3 个允许的 `backend/` 文件：`backend/app/core/config.py`、`backend/app/services/calculation_policy.py`、`backend/app/services/data_publication.py`；`config/`、`migrations/` 零改动；4/4 CI `attempt 1 SUCCESS`，Main [48578093257](https://github.com/sssssssssh/ssh_stock/actions/runs/48578093257) `9296 passed, 1 skipped, 0 failed`，覆盖率 `90.03%`）。
- **正式执行代码 SHA（含 Harness 9p 启动扫描修复）**：`afcc2fcfc3ac3bdbc545c0d3744f7f4c1f478129`（仅在 `scripts/factor02_runtime_contract.py` 修复 `checkout_snapshot()` 在 1,787 文件 WSL2 9p 挂载下重复父目录 `lstat()` 触发 30s 超时问题，保持 30s 截止时间、符号链接校验与 `fingerprint` 完全不变；业务代码零改动；合同接续至 `factor02.measurement-sources.v24`、`factor02.safety-ast.v14`（9 模块 210 函数，0 删除）、`r1_current_business_sources_v7.json`；4/4 CI `attempt 1 SUCCESS`，Main [48599422471](https://github.com/sssssssssh/ssh_stock/actions/runs/48599422471) `9300 passed, 1 skipped, 0 failed`，覆盖率 `90.03%`）。
- **正式 12-Arm 配对 Wave**：`540fecc3-cc8d-4f96-a65a-6f7d9c383820`（`12/12 COMPLETE`，详见 [FACTOR-06 验收记录](../acceptance/BIZ_PERF_FACTOR_06_PG_QUERY_OPTIMIZATION.md#factor06-pg-query-optimization-01-result)）。

## 3. 结论与状态

- **正式定级**：**`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`**（PG17 临时文件溢写消除 **`-99.64%` Medium / `-97.49%` Small** 大幅达标，`trade_status`/`trend` 候选查询降 **`-78.11%` / `-82.71%`**，100% 金融输出等价且零端到端回退；但 `V11` 分列范围条件在非 `row_key` 序分块写入的 `factor.total` / `opportunity.total` 上因 B-tree 上界退化为 `Filter` 产生 `+4.09s / +1.98s` 锯齿抵消，导致汇总 `candidate.lookup` `+1.23%` 与端到端 `-0.15% / -0.09%` 未达 `-30% / -5% / -10%` 门禁）。
- **生产开关建议**：**保持默认 `False`（不建议在生产开启当前版本）**。
- **下一步**：停止等待 ChatGPT 独立审阅，建议在 `FACTOR-07` 中优先以 PostgreSQL 原生组合 `RowCompareExpr` `(c.table_name, c.row_key) >= ... AND <= ...` 补齐 B-tree 上界停止键，彻底释放 `candidate.lookup` 预计 `-85%+` 与 Medium E2E `-11%`–`-12%` 收益。当前 `FACTOR-07=NOT_STARTED`。
