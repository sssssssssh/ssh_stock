<a id="dec-20261226-storage-retention-warmup-reuse"></a>

## DEC-20261226-STORAGE-RETENTION-WARMUP-REUSE：根治 84 GB 暂存膨胀与 10 倍预热写放大，双阶段 4/4 CI 全绿

- 日期/来源：2026-12-26；经负责人明确授权对本地 `ssh_stock_local-*` 与 `stock_db_local` 执行只读体检，并批准依次实施阶段 1（`STORAGE-RETENTION-01`）与阶段 2（`WARMUP-REUSE-01`）。
- 现场根因确认：本地 `stock_db_local` 总计 `90 GB`，全部正式业务表仅约 `5.0 GB`，而 `data_publication_row` 独占 **`84 GB`（`55,690,189` 行 / 93.3%）**——源头为（1）`recalculation.py` 每次补算均将 250 天永不发布的预热行写入 `data_publication_row` 造成 `9.8×`–`11.2×` 写放大；（2）`0058` 触发器将 `PUBLISHED`/`ABORTED` 暂存载荷永久锁死（6 次 `ABORTED` 占 ~57 GB）；（3）本地 PG17 仍采用 `shared_buffers=128MB` / `work_mem=4MB`。
- 阶段 1 决策与结果（SHA `92926e53159133833a11f6cd907c2d993b9dc226`，4/4 CI `attempt 1 SUCCESS`）：保持 `data_publication` / `preimage` / `source` / `scope` 100% 不可变，通过 Alembic 迁移 `0059_publication_row_retention` 仅开放事务局部 GUC 授权的终态 `data_publication_row` `DELETE` 通道；交付分批清理服务与 CLI，调优 `docker-compose.local.yml` PG17 内存（`1GB/32MB/512MB/4GB`）。经负责人确认后清理 `55,690,189` 行并 `VACUUM FULL`，本地库由 **`90 GB` 瘦身至 `6,281 MB`（-93.2%）**。
- 阶段 2 决策与结果（SHA `9a1a5fb450b8639e4baa0f6c30c19330f33716e8`，4/4 CI `attempt 1 SUCCESS`）：新增 `backend/app/services/warmup_reuse.py`（门控于 `recalculation_latency_optimization_enabled`，生产默认保持 `False`），严格校验 0 脏区间、5 张上游派生公开表全交易日身份一致、边界行数一致与原始表无新更新后复用已发布预热窗口，任意不满足即 fail-closed 回退全量 250 天。隔离 PG17 端到端证实预热暂存行降至 `0` 行、7 张发布表 100% 零差异等价、3 项故障注入全拒绝复用。合同接续至 [r1_current_business_sources_v11.json](docs/acceptance/r1_current_business_sources_v11.json)（`execution_authorized=false`，历史 `v2..v10` 原字节不变）。
- 四条 CI 验收（`9a1a5fb4`）：Main [51802914493](https://github.com/sssssssssh/ssh_stock/actions/runs/51802914493)（`9,409 passed, 1 skipped, 0 failed`，覆盖率 `90.21%`，前端 `23/23` `179/179`，Alembic `0059_publication_row_retention`）、A4-1 [51802914516](https://github.com/sssssssssh/ssh_stock/actions/runs/51802914516)、A4-2 [51802914580](https://github.com/sssssssssh/ssh_stock/actions/runs/51802914580)、Publication V1.3 [51802914693](https://github.com/sssssssssh/ssh_stock/actions/runs/51802914693) 全部 `attempt 1 SUCCESS`。详见 [STORAGE_RETENTION_AND_WARMUP_REUSE_01.md](docs/acceptance/STORAGE_RETENTION_AND_WARMUP_REUSE_01.md#storage-retention-warmup-reuse-01-result)。

---

<a id="dec-20261225-factor10-part1-part2"></a>

## DEC-20261225-FACTOR10-PART1-PART2：FACTOR-10 常规热点向量化与元组直建 DataFrame 入库，4/4 CI 全绿（生产默认开关全 `False`）

- 日期/来源：2026-12-25；负责人明确批准执行 FACTOR-10 常规热点优化、提交推送与文档收口。
- 代码与 CI 基线：Part 1 `a31e905e5616083de766f11ffe511d85f15fc458`（`factors/engine.py` 28 处 `groupby.transform(lambda)` 向量化）、Part 2 `2341b250701278f71f87a5db89de550173adfdff`（`calculation_frame.py` `result.partitions()` 元组直建 DataFrame），及治理锚点修复 **`03727fe8ccd694e167f30f6260e0e21d364e691a`**。四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`：Main [51631959050](https://github.com/sssssssssh/ssh_stock/actions/runs/51631959050)（`9,398 passed, 1 skipped, 0 failed, 0 errors`，覆盖率 `90.21%`，前端 `23/23` 文件 `179/179` 通过）、A4-1 [51631959084](https://github.com/sssssssssh/ssh_stock/actions/runs/51631959084)、A4-2 [51631959108](https://github.com/sssssssssh/ssh_stock/actions/runs/51631959108)、Publication V1.3 [51631959272](https://github.com/sssssssssh/ssh_stock/actions/runs/51631959272)。历史合同（`r1 v2..v10`、`factor02 v1..v26`、`AST v1..v16`）原字节不变。
- 实测与取舍：隔离 PG17 80 股常规三臂对照中，`arm_b_f10_vec`（Part 1 + Part 2，`F08=ON`）较 `arm_a_base`（`F08=OFF`）端到端耗时由 `46.9361 s` 降至 **`29.6427 s`（`-17.2934 s / -36.84%`）**，`factors_compute` 由 `6.3051 s` 降至 **`2.1374 s`（`-66.10%`）**，`gc_gen2` 由 `41x/4285.9 ms` 降至 **`29x/2982.1 ms`（`-1.30 s`）**，App RSS 基本持平（`298.23 → 298.16 MiB`），PG `temp=0`，10/10 表业务等价通过。叠加 `raw_preflight_batch_enabled=True` 的 `arm_c_f10_both`（`31.9354 s`）未带来端到端净收益，暂不启用。
- 安全与治理边界：全部 11 项优化/诊断开关默认仍保持 **`False`**，OFF 路径未改；零数据库迁移/索引/公式改动；未触碰本地业务容器 `ssh_stock_local-*` 与 `stock_db_local`。另记取教训：后续所有治理文档提交前均在隔离 App 容器内执行 `tests/unit/test_w04a_line_ending_integrity.py`，杜绝锚点遗漏导致 CI 失败。
- 未闭环边界与下一步：80 股对照不替代百万行 1/3/12 月 `-30%` 正式性能合同（`PERFORMANCE_OPEN`）；历史 4 次发布超时与 1 次范围核对超时继续 OPEN；用户现场状态仍 `UNKNOWN`。下一步可按负责人意愿核查本地业务环境配置（评估 F03+F04+F08 开关），或继续 `FACTOR-10` Part 3 拆解剩余常规热点。详见 [BIZ_PERF_FACTOR_10_PART1_PART2.md](docs/acceptance/BIZ_PERF_FACTOR_10_PART1_PART2.md#factor10-part1-part2-result)。

---

<a id="dec-20261224-factor09-closeout"></a>

## DEC-20261224-FACTOR09-CLOSEOUT：FACTOR-09 工程成果收口入库，停止 FETCH-01 实体查找分支深挖并转向常规热点

- 日期/来源：2026-12-24；负责人明确批准执行 FACTOR-09 工程收口与提交推送。
- 收口范围与代码基线：代码主提交 `b1922ec63b1db7bfcfc9cdd94ef3a34faeb791df` 与诊断时钟隔离修复提交 **`d163a78221c2fcb0b06f4e04b41deef1a01c34bc`**，合同接续至 [r1_current_business_sources_v10.json](docs/acceptance/r1_current_business_sources_v10.json)（`execution_authorized=false`，历史 `r1 v2..v9`、`factor02 v1..v26`、`AST v1..v16` 原字节不变）。四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`（Main [51584162177](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162177)、A4-1 [51584162525](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162525)、A4-2 [51584162189](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162189)、Publication V1.3 [51584162342](https://github.com/sssssssssh/ssh_stock/actions/runs/51584162342)）。
- 保留的工程能力：取消请求防阻塞（`CANCEL-LOCK-01` HTTP 409 忙态合同与前端适配）、执行诊断与原子发布精确归因（隔离诊断时钟与预算 `monotonic()`）、`data_publication.py` 强类型/PostgreSQL `int4`/`int8` 范围/载荷/SQL `CASE` 短路键校验加固（PG17 12/12 反例与 19/19 全生命周期通过）、本地 Docker 开发编排。
- 关键性能取舍：FETCH-01-R5 隔离 PG17 80 股双向配对首次测得双臂常规场景差值——`publication_entity_lookup_optimization_enabled` 在尖峰场景省 `-27.9407 s (-46.38%)`，但常规场景仅省 `-0.4978 s (-1.49%)` 且整库 `blks_hit` 微增 `+0.68%`。决定停止在 `FETCH-01` 实体查找单分支继续投入，仅保留代码作为默认 `False` 的尾延迟护盾；全部 11 项优化/诊断开关继续保持默认 `False`。
- 未闭环边界：历史 4 次发布超时与 1 次范围核对超时继续 OPEN；百万行 / 1-3-12 月 `-30%` 正式性能合同继续 `PERFORMANCE_OPEN`；用户现场配置继续 `UNKNOWN`；不授权生产启用、全市场实验或对外部署。
- 下一阶段方向：（1）在获准范围内只读核验用户现场配置与历史发布超时日志，评估已 12/12 验收的 F03+F04+F08（累计 `-65.6%`）落地可行性；（2）立项 `FACTOR-10` 攻克常规场景 TOP 瓶颈（`raw_prerequisites.query` 272 次 SQL 批量化、全作业 Python GC gen2 `3.48 s` 与 `factors.compute.compute` `4.81 s`）。详见 [BIZ_PERF_FACTOR_09_CLOSEOUT.md](docs/acceptance/BIZ_PERF_FACTOR_09_CLOSEOUT.md#factor09-closeout-01-result)。

---

## DEC-20261117-005：R5 PG17 基线执行证据独立核验通过，进入 R5-R1 交叉验证

- 日期：2026-11-17。R5 原始回执与证据已存在于 `docs/acceptance/FACTOR_RECOVERY_05_PG17_ISOLATED_01/`，evidence captured_at_utc=`2026-11-17T01:31:21.961230+00:00`。
- 独立核验：PG17 JUnit 74/74、离线 JUnit 4/4，均 0 failures/errors/skips；JSON 声明的 8 个证据文件 SHA256 全部匹配磁盘；PG17.12、marker/system_identifier、Alembic 0058、Docker internal 网络、资源限制、只读挂载与无 host port 均核对一致。
- 当前 base DB 只读审计：13 ABORTED publications、13 CANCELLED jobs、0 staged candidate rows、0 stock_factor_daily rows、0 active jobs。当前实例另有 R2/R3/R4 profile 数据库，未对其做任何修改或清理。
- 口径修正：74 个 PG 集成 case 中，`test_business_quality_batch.py` 有 6 个 case 明确加载 `REJECTED_CANDIDATE_NOT_CURRENT` 历史实现，只有 2 个测试当前代码；因此按当前实现计为 68 个集成 case + 6 个历史证明 case。4 个离线 case 源自未跟踪本地文件，只作补充证据。
- R5 source 记录为干净 HEAD/origin/master=`45ff428d...`，不包含 R4 未提交 JSON normalization 工作树。R4 已单独完成 120 unit + 32 PG Publication integration；仍需 R5-R1 在 R4 当前工作树上补充最小 Worker/FactorService 交叉集成验证。
- R5 benchmark 仅 NEW_ONLY 的 500/3450 行，每组 3 轮：500 行 wall +6.16%；3450 行 wall -0.46%、SQL execute -2.52%，不构成端到端瓶颈解决证据。S1-S4、144 万行、长时间多 Worker 和生产/云端验收均未执行。
- 结论：`R5_REVIEWED_PASS_BASELINE_EXECUTION_ONLY_WITH_CAVEATS`；R5 基线执行阶段通过，但整体恢复仍 `OPEN / PARTIAL`。详见 `docs/acceptance/FACTOR_RECOVERY_05_PG17_ISOLATED_01_INDEPENDENT_REVIEW.md`。
- 原 queue id `01a1e8e4-7409-7d50-a094-60f0df24f6aa` 是在 R5 工件已存在后重复排入的旧 R5 请求，仍 pending，标记为 superseded；不得再次执行或重跑 R5。Codex 当前没有活动 R5 turn。
- 下一步仅安排 R5-R1：在隔离 PG17、合成数据和重新核验安全边界下，以 R4 当前工作树运行最小 Worker/FactorService 交叉集成子集；通过后再规划 R6 S1-S4 分级规模验证。不得修改业务源码、提交/推送/触发 CI，不得触碰生产/云端数据。

---

## DEC-20261117-004：继续因子计算恢复闭环，R5 隔离 PG17 任务已下发

- 日期/来源：2026-11-17；负责人明确要求继续安排开发任务、独立审阅并持续推进，直至因子计算恢复工程完成。
- 当前已审阅阶段：R3 `R3_REVIEWED_PASS_DIAGNOSTIC_ONLY`；R4 `R4_REVIEWED_PASS_SOURCE_OPTIMIZATION_DIAGNOSTIC_ONLY`。整体因子计算恢复仍为 `OPEN / PARTIAL`。R4 源码仍是未提交工作树；HEAD/origin/master=`45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`，不得 reset/clean 或覆盖既有改动。
- 下一任务沿用现有 `docs/tasks/FACTOR-RECOVERY-05-PG17-ISOLATED-01.md`。该任务书记录的专项授权仅覆盖本机 Docker internal network 中的隔离 PostgreSQL 17、合成数据、限定迁移/SQL/FactorService/Worker execute_claimed_job/候选发布/取消失败幂等锁验证，以及 500/3450 行有界候选写入诊断；不覆盖生产/云端 PG、真实 Raw/Derived、Tushare、正式长期 Worker、全市场重算、正式容量验收、部署或云资源。
- 下发方式：通过本机 Codex CLI queue 发送到原 R4 Codex GP 会话 `01a1e853-1ea3-72b1-bc89-0bc8225c2083`；queue message id=`01a1e8e4-7409-7d50-a094-60f0df24f6aa`。截至本决策记录时，消息仍在 Codex queue 中，尚未出现新的 thread turn；因此状态准确记为 `R5_QUEUED_FOR_CODEX / EXECUTION_NOT_YET_CONFIRMED`，不得宣称 Codex 已开始或测试已运行。不得重复排队或并发启动第二个 writer。
- 隔离环境只读核验：PG 容器 `ssh-stock-factor-recovery-pg17-20261117-01` healthy；网络 `ssh-stock-factor-recovery-net-20261117-01` 为 `internal=true`；app 容器 `ssh-stock-factor-recovery-app-20261117-02` 使用 PG 容器 network namespace、2 CPU/3 GiB、read-only rootfs、`/workspace` 只读、secret volume 只读、独立 evidence volume 可写、无 host port、restart=no。旧 `ssh-stock-factor-recovery-test` 使用默认 bridge 且无资源限额，不得用于本次 PG 执行。
- 本轮只做了容器/网络/挂载/资源元数据只读检查和任务下发；未执行数据库 SQL、迁移、Python/pytest/Ruff、Worker、生产访问、commit/push/CI。R5 容器、PGDATA 和证据卷须保留到独立审阅完成；不删除。
- 已更新现有每小时自动检查 `因子计算恢复闭环`，使其跟踪 R5 queue/thread、只在实质进展时通知，并在 R5 完成后先独立审阅再规划下一任务。后续每次只允许一个 Codex writer。
- 下一步：等待同一 Codex 会话消费该 queue；完成后核验完整 receipt/evidence/测试工件、最终 DB 精确清理审计和 Git 状态。若失败下发最小整改；通过后更新治理状态并继续下一阶段。R5 本机合成 PG17 诊断不等于 144 万行容量或生产恢复。

---

## DEC-20261117-003：R4 JSON 归一化优化独立验收通过，进入 R5 规模验证设计

- 日期/来源：2026-11-17；承接 DEC-20261117-002 与负责人“完成整个因子计算恢复任务”的明确要求；R4 独立 Docker 审阅已完成。
- R4 范围：仅在基线 SHA `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908` 的未提交工作树上，修改候选写入 JSON 序列化路径；实际源文件 SHA256 分别记录于 R4 independent review sidecar。工作树仍 dirty，HEAD/origin/master 未变；无 commit/push/CI。
- 测试结果：Docker PG17.12；单元测试 120/120、真实 Publication PG17 集成测试 32/32、Ruff PASS、CLI help PASS；36/36 matrix、3/3 plan-only PASS；94/94 工件 SHA256 匹配；setup/teardown/gate VACUUM VERBOSE 报告 195+195+5 全部 VERIFIED，dead_not_removable 最大值 0；39 个 cell 精确清理通过。
- R3→R4 性能：3450 行 NEW_ONLY 364.810→261.600ms（28.29%）；EXISTING_ONLY 697.032→487.432ms（30.07%）；MIXED 503.929→383.000ms（24.00%）。12 个矩阵组改善 18.47%–35.37%，无组回退超过 10%。EXISTING_ONLY 3450 的 JSON dumps 6928→14，其中逐行 candidate.upsert dumps 6900→0；JSON bind bytes 9,594,450 完全相同。
- 等价性：36 个 matrix cells 的 normalized output digest、synthetic key digest、overlap、候选行数、SQL 分类/计数、SQL fingerprint 与 bind bytes 对照均匹配 R3。R4 不改变 SQL 语义、500 行批次、preimage、trigger、事务或发布生命周期。
- 生产边界：R4 仅是隔离合成数据诊断与应用层序列化优化。EXISTING_ONLY 首批 500 行 store 的单次 EXPLAIN server execution 为 36.139ms（R3 为 20.766ms），不支持宣称数据库 server-side 加速；观测收益主要来自 Python/JSON 准备。最终 R4 数据库审计为 stock_factor_daily/candidate/PUBLISHED/active/preimage/scope 均 0；39 publications ABORTED、39 candidate jobs CANCELLED、39 seed jobs SUCCESS；无临时集成库及其它会话。
- 最终决定：R4 诊断与最小优化阶段 CLOSED / REVIEWED_PASS_SOURCE_OPTIMIZATION_DIAGNOSTIC_ONLY；整体因子计算恢复仍 OPEN / PARTIAL。下一步建议设计 R5 有界、分级、纯合成数据的真实因子计算端到端压力验证，逐级提升规模并设定 CPU/内存/时限、checkpoint/cancel、安全清理门槛。R5 的实际负载、规模、资源预算与执行须先形成任务书并取得单独明确授权；本条不自动授权 R5 大规模执行、生产库/TuShare、正式 Worker、部署、提交推送或 CI。
- 关联证据：`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_RECEIPT.md`；`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_EVIDENCE.json`；R4 Docker sidecar `/evidence/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_R4/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_R4_INDEPENDENT_REVIEW.json`。

---

## DEC-20261117-002：R3 诊断验收通过，继续因子计算恢复 R4

- 日期/来源：2026-11-17；基于 DEC-20261117-001 的 R3 实验授权与负责人随后提出的“完成整个因子计算恢复任务”指令。
- R3 结果：PG17.12；82/82 单元测试、Ruff、CLI help 通过；36/36 matrix、3/3 plan-only 通过；94/94 工件 SHA256 匹配；五表 VACUUM VERBOSE 的 setup/teardown 各 195 条及 matrix gate 5 条全部 VERIFIED，dead-not-yet-removable 最大值 0；39 个 cell 精确清理通过；最终公开/候选行、PUBLISHED、active jobs 均为 0，39 publications ABORTED、39 candidate jobs CANCELLED、39 seed jobs SUCCESS。独立审阅 sidecar 为 R3_INDEPENDENT_REVIEW.json。
- R3 性能观察（仅 3450 合成行）：NEW_ONLY / EXISTING_ONLY / MIXED 的 upsert wall 中位数分别 364.810 / 697.032 / 503.929 ms；对应 JSON dumps 中位数 79.794 / 113.631 / 98.392 ms。EXISTING_ONLY 3450 的 6928 次 dumps 中，6900 次来自逐行 row_key/row_data 归一化，lookup/store 又进行批次级 JSON 归一化。Existing lookup 使用 idx_factor_code_date，未发现 base table 索引失效。
- 最终决定：继续 R4 最小源代码优化，目标仅是消除 PublicationWorkspace.upsert 中逐行 `_json(key)` / `_json(final)` 往返，并把 lookup/store bind 序列化改为一次直接 JSON dump；以 byte-for-byte JSON payload 等价测试证明日期、datetime、UUID、Decimal、tuple、嵌套 JSON、None、NaN 拒绝等语义不变。诊断脚本的 store plan mirror 必须同步使用相同 serializer。
- R4 允许范围：`backend/app/services/data_publication.py`、该行为的专用单元测试、R3 诊断镜像/自身测试，以及 R4 任务与验收文档。不得修改 SQL 语句形状、500 行批次、ON CONFLICT 更新列、base_row/preimage、publication state、触发器、事务边界、模型、索引或迁移。
- R4 验收：原有 82 项诊断测试及新增等价性测试通过；相关 PublicationWorkspace 真实 PG17 路径通过；新建 R4 专用 profile DB/evidence 运行受控隔离 PG17 对照矩阵并与 R3 同口径比较；记录工作树差异与修改源文件 SHA。不得把 R3 计划样本当作 R4 结果。
- 安全边界延续：仅本机隔离 Docker PG17 + 合成数据；不访问生产/云端数据库、不读取宿主 .env、不启动正式 API/Scheduler/Worker、不拉取 Tushare、不部署、不做全市场补算。当前授权不包括生产数据库操作或生产发布；提交/推送/CI 需在独立审阅通过后再按项目流程处理。
- 整体状态：R3 诊断阶段完成；R4 优化与后续端到端/规模验证仍未完成。不得宣称整体因子计算已恢复，也不得由 3450 行结果推断 144 万行容量。
- 关联证据：`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_RECEIPT.md`；`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_EVIDENCE.json`；隔离 R3 review sidecar。

## DEC-20261117-001：批准 FACTOR-RECOVERY-06 R3 隔离 PG17 性能诊断

- 日期/来源：2026-11-17；负责人在本会话明确批准：“在 SHA 45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908 上执行 R3，严格按照上述隔离 Docker PG17、纯合成数据、36+3 测试协议继续”。
- 原问题：R1 的 36+3 虽执行成功，但合成行精确删除后未清除死元组，性能证据失效；R2 因将 pg_stat_user_tables.n_dead_tup 估算值误作物理清理事实，在候选 upsert 前安全停止。
- 讨论与证据：R1 及 R2 原始数据库/证据均保留。R3 实现采用 PG17 VACUUM VERBOSE 逐表 notice、精确 COUNT(*)、独立 setup/teardown 证据和 fail-closed；预热 VACUUM 可能影响缓存，因此本轮定义为 controlled warm-cache profile，不宣称 cold-cache。
- 最终决定：批准仅在目标 SHA `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908` 上，使用现有隔离 Docker PostgreSQL 17、专用合成测试数据库 `ssh_stock_recovery_profile_r3_test` 和新证据目录 `/evidence/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_R3`，执行 36 个 EXPLAIN-free matrix cells 与 3 个独立 plan-only cells；并允许在同一隔离环境内运行该诊断脚本单元测试、Ruff 和 CLI help。
- 硬边界：只使用纯合成数据；先核验容器、PG17 server_version_num、物理 system_identifier、`v14.test_instance` marker、secret、只读源码挂载及独立证据卷。身份/清理/notice 解析/精确行数任一失败即停止；不得覆盖 R1/R2 数据库或证据，不得伪造或预填 R3 结果。
- 未授权事项：不连接生产/云端业务库，不读取主机 `.env`，不启动 API/Scheduler/正式 Worker，不拉取 Tushare，不做全市场补算/容量/生产性能验收，不修改业务算法、SQL、Schema 或迁移，不部署，不操作 GitHub Environment/Secrets，不提交、推送或触发 CI。R3 结果不能单独宣称因子计算已恢复或生产性能通过。
- 影响与接续：本决策只解除 R3 隔离诊断许可；整体因子计算恢复仍为 OPEN/PARTIAL。R3 完成后先审阅实际 SQL/EXPLAIN/调用链与资源归因，再确定最小修复及其独立验收范围；若需要改动业务代码或访问业务数据库，须先按其影响范围取得明确授权，不从本条推导生产许可。
- 关联任务：`docs/tasks/FACTOR-RECOVERY-06-R3-VACUUM-VERBOSE.md`；回执与证据：`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_RECEIPT.md`、`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_EVIDENCE.json`。

# ssh_stock 重要决策日志

## DEC-20261106-001：G0 事实技术审阅通过与治理文档最终交付授权

- 来源：前轮 G0-W00 只读事实核查及补充报告已完成独立技术审阅，事实核查通过；
  不将 ChatGPT 技术审阅表述为负责人已完成全部治理验收。原始核查基准为 master /
  `cac3a1c38b23167d0f30fac99994def12d84a8b2`。
- 授权接续：前轮仅批准本地治理文档修改和 Diff 审阅；负责人本轮“G0 / GOV-20261102-001
  治理收口最终交付”新增明确批准两处文字完善、Diff 审查、三份文档提交推送 master 及
  推送后精确 SHA 普通 CI 核验。仅限 PROJECT_STATUS.md、docs/tasks/README.md、
  DECISION_LOG.md；PROJECT_ROADMAP.md 和阶段顺序不变。
- 完成判定：CI 完成前保持 REVIEW_PENDING / CI_PENDING；真实 SHA、Run/Job/Step 和结果
  以本次 GitHub 返回为准。全部验证通过后仅提出
  G0_CLOSEOUT_VERIFIED / OWNER_FINAL_CONFIRMATION_PENDING，负责人最终确认后才能 DONE。
  不在提交前预填成功，不用旧 SHA、skipped 或自检代替验收，不为追填自身 SHA 连续提交。
- 保留验收边界：04-E CLOSED、04-F NOT_STARTED；03-A-R1 PARTIAL，Windows OFF
  `0xC0000005` 根因 UNKNOWN，三对额外开销 ≤3% NOT_VERIFIED；正式容量 PENDING，
  生产读性能授权 NOT_AUTHORIZED。既有工程成功不提升这些资格。
- 03-B：保留已有环境适配及初始 DEC-20261105-001 的适配授权边界。负责人本轮确认历史
  [Run 41991816127](https://github.com/sssssssssh/ssh_stock/actions/runs/41991816127)
  completed/success、attempt 1、SHA `057dfe861f940a5284b594db9ef45c2257cec688`，
  日志为 `BIZ03_COMPLETE_DIAGNOSTIC_ONLY`；历史证据索引见
  [04-A 历史事实](docs/acceptance/BIZ_PERF_04_A.md#历史事实与根因)。后续运行审批引用尚未
  完整登记，不推测历史违规，不补造审批，不从运行成功推导当前运行授权或正式性能通过。
- 未授权：P0-W01/W02、PG17、OFF/ON、三对性能测量、GitHub Environment/Secrets/Variables/
  Reviewers、03-B W02 优化、正式实验、生产、部署及 04-F/P1/P2/P3。本机不运行测试、
  安装、数据库、Worker 或容器，不读取业务凭据；仅允许本次 push 自动产生的普通 CI，
  不手动 dispatch 或重跑工作流。
- 编号消歧：历史 `DEC-20261104-001` 有两个同号条目，分别为“CI-OPT-01 提交推送与普通 CI
  授权”和“CI-OPT-02 先审计再批准并行”。引用时必须同时注明标题及原任务来源；
  本次不重编号、不覆盖历史文本，也不把任一旧授权扩大为当前许可。
- 下一步：完成本次文档交付及工程核验后等待负责人最终确认，随后申请 P0-W01 独立授权；P0-W02 的机器、
  命令、预算、证据位置及后续隔离环境须分别明确批准。本条不启动 P0，不调整
  G0 → P0（03-A-R1）→ P1 → P2 → P3 顺序。

## DEC-20261105-001：批准BIZ-PERF-03-B环境适配，不批准真实实验

- 来源：负责人已接受W00/W01审计与Actions可行性报告，明确批准第一阶段适配开发及master交付。
- 决定：仅新增独立dispatch入口/controller、既有测量脚本单次模式、冻结协议/脱敏工件和离线合同；
  精确登记第七Workflow，原六份及未知文件拒绝不降低。
- 硬边界：4股/2025-01/原900日/Raw≤5000；五开关false；180/180/60及总420秒，绝对330/60/30。
- 不授权：新Environment/审批人/Secrets/Variables设置、性能dispatch或rerun、业务库、W02、
  业务SQL/金融/模型/迁移/原工作流改动；CI-OPT-02 B0继续WITHDRAWN，observer UNKNOWN另案处理。
- 交付后停止等待审阅；普通CI不能作为本实验或正式容量通过。真实执行须另审最终SHA/协议/唯一run_id。

## DEC-20261104-001：CI-OPT-01 提交推送与普通 CI 授权

- 日期/来源：2026-11-04，负责人明确回复“提交并推送 master，继续 CI 验收”。
- 前置：本地218项定向测试及Ruff通过；系统代理端口变更已定位，Git/API实时核实远端仍为e697fc80。
- 决定：一次性提交推送实现，在master验证对应精确SHA普通完整CI及真实文档快速路径；禁止强推/重写历史或新分支。
- 边界：原高成本授权、金融/发布合同及生产操作权限不变；当前CI未结束不得宣布通过，R1继续PARTIAL。
- 接续：记录真实Run/Job/Step与状态，不能为追填文档自身SHA重复触发全量CI；无合规backend/PR事件时保留DEFERRED。

## DEC-20261103-003：批准 CI-OPT-01 最小安全分流

- 日期/来源：2026-11-03，负责人审阅 W00 审计方案后回复“开始修改”。
- 原问题：纯文档 push 仍触发约65分钟主 CI，旧编排冻结又禁止新增文档分流步骤。
- 决定：实施精确非契约说明分流、原检查名与完整回归保留、真实结果失败闭合；仅对必要编排合同做版本适配。
- 限制：不改业务/SQL/迁移/策略、历史 manifest、正式 Gate 或实验授权；不删测试，不降低70%覆盖率，不改 pytest 收集/安全插件。
- 影响：CI-OPT-01 为当前支撑任务，不替代性能主线，BIZ-PERF-03-A-R1 仍 PARTIAL；并行化 DEFERRED。
- 变更条件：扩大免测路径、改变检查身份/正式门禁、性能实验或生产操作仍需明确批准；提交推送按负责人明确指令执行。

版本：治理基准 v1 草案；2026-11-02。编号永久保留；追加新条目可替代旧决定的适用范围，
不得删除旧条目、重写历史验收或凭空补造讨论/审批。下列历史决策只概述可查证记录。
负责人本次明确要求已构成对应范围约束；五文档表达仍待审阅。

## DEC-20261102-001：长期目标与模块解耦

- 决策日期：2026-11-02；来源：负责人本轮明确要求第四、六部分。
- 原问题：不同会话重定目标、重复规划，数据、计算与 Agent 可能相互侵入。
- 原因与讨论依据：现有仓库已包含 Raw/Derived、研究、组合、模拟与 Agent；重新从零规划会丢失身份/安全合同。未记录的口头讨论不作补写。
- 最终决定：长期建设 TuShare/PostgreSQL 趋势研究系统，固定七类目标；数据、计算引擎、选股、回测、模拟交易和 Agent 解耦。
- 影响：以 PROJECT_CHARTER 为目标地图；后续任务复用现有模块，Agent 不取得底层写入或计算权限。
- 可否变更：仅负责人明确批准长期目标/边界变更后追加决策，联动章程、路线图与业务设计；新会话无单方变更权。

## DEC-20261102-002：master 单线与本轮文档范围

- 决策日期：2026-11-02；来源：本轮 Git 和交付要求；历史合并依据为 Git 3940d9b。
- 原问题：分支与会话混用、未审阅就发布改动会导致当前基准不清。
- 原因与讨论依据：已核查远端仅 master，当前 e610a92；负责人本次明确禁止新分支及提交推送。
- 最终决定：只在 master 整理五份管理 Markdown，本轮禁止业务代码、Schema、配置变更，禁止提交推送。
- 影响：本轮交付 diff 等待审阅；旧会话的推送授权不适用于本次禁止提交的请求。
- 可否变更：Git/交付权限须负责人新的明确指令；不强推、不重写历史，不把批准文档视为批准部署/数据库操作。

## DEC-20261102-003：保留性能失败与证据层级

- 决策日期：2026-11-02（历史结果登记及本轮确认）；来源：8f4e607、fe94bdd、BIZ_PERF_02_closeout。
- 原问题：质量写入局部提速可能被解释为整链性能问题已解决。
- 原因与讨论依据：原记录 18 样本/9 对全等；质量阶段改善约 42%–46%，1 月整链回退 5.34% 超过登记的 5%。R1 还明确 A05/A06 为 PARTIAL。
- 最终决定：BIZ-PERF-02 优化已撤回，保留失败与候选提交；工程 CI、功能正确性、性能和容量分别判断。
- 影响：不得默认恢复候选或宣布历史读取/写入问题已解决；阶段提速、skipped、旧 SHA 绿灯、未执行百万行测试均不能代替正式结果。
- 可否变更：新优化须独立批准并预注册范围、整链门槛与回滚；旧结论不改写，新证据追加记录，不能追溯放宽旧阈值。

## DEC-20261102-004：当前只做治理，诊断续项待批

- 决策日期：2026-11-02；来源：负责人本轮第三、五、六部分；代码依据 e610a92。
- 原问题：上一轮已实施部分 BIZ-PERF-03-A，新的治理请求称其为候选下一阶段，存在状态误读风险。
- 原因与讨论依据：已查到真实诊断代码及未完成交付记录；开销 5.6501% 超过 3%，后续复测 INCOMPLETE，不能当成未开发，也不能当成已验收。
- 最终决定：承认部分代码已合入 master；后续诊断收口仍为候选，先完成整体审阅和五文档确认，本轮不再实施。
- 影响：当前唯一任务 GOV-20261102-001；原读取/计算/写入性能主线不丢失；不撤回既有代码、不自动启用诊断或扩展优化。
- 可否变更：负责人明确批准续项的任务范围、验收及环境后才能启动；旧任务批准不能覆盖本次暂停业务实施的最新要求。

## DEC-20261102-005：数据库未知状态不得推断

- 决策日期：2026-11-02；来源：本轮第三部分及 AGENTS 数据安全边界。
- 原问题：历史聊天、迁移文件和测试库事实容易被误当成当前云端数据事实。
- 原因与讨论依据：本轮只静态读代码/文档和 GitHub；未连接数据库，仓库末端迁移并非业务库 current。
- 最终决定：业务库版本、覆盖、行数、任务、持仓与启用配置均 UNKNOWN，除非有明确目标及时间的实际核验证据。
- 影响：不在状态文件推测“已清空/已升级/已有完整数据/Worker 运行中”；历史约 144 万行读取只作为历史问题。
- 可否变更：经授权只读核查后，可更新已核实字段及证据时间；读许可不扩展为写、清理、迁移或生产计算许可。

## DEC-20261102-006：日常验证与历史冻结分离

- 决策日期：2026-11-02 登记；历史记录日期为 2026-10-30，来源 README/PROJECT_RULES 与 afdaede、47d432d、483d726、8d6d322 提交。
- 原问题：历史源码冻结与合法日常开发冲突，或历史性能凭证被转用于当前源码。
- 原因与讨论依据：仓库已有 development.source.v1 与历史路由实现；原记录要求保留历史 manifest 和正反测试。
- 最终决定：沿用已实现的版本化分离，不在本轮重新改造；历史验收仅绑定历史源码，普通 CI 验证当前代码但不签发高风险执行权限。
- 影响：不因业务改动扩大发布资格、不删测试刷绿；任何阶段均保留来源和授权边界。
- 可否变更：负责人明确审批并提供版本化迁移/回归；不得改写历史原件。本条仅登记现行规则，不追认未运行的容量或生产验收。

## DEC-20261102-007：跨会话单一状态源

- 决策日期：2026-11-02；来源：本轮长期治理要求。
- 原问题：会话摘要缺失、不同电脑状态不一致，任务编号与下一步丢失。
- 原因与讨论依据：代码/文档存在多个历史“待合并/已封版/当前阶段”段落，不能用最新出现的标题判断全项目状态。
- 最终决定：PROJECT_STATUS 维护唯一当前任务和下一步，PROJECT_ROADMAP 管依赖，任务记录保留证据，DECISION_LOG 管调序与边界变化。
- 影响：新会话必须重新核验实际 Git/CI，再读取治理指针；文档审阅通过但未提交时，另一台电脑不能被宣称已可通过仓库获取。
- 可否变更：治理表达可由负责人审阅后修订；主线/阶段调序必须新增决策与批准记录。不得用状态文件“DONE”代替验收。

## 新决策模板

DEC-YYYYMMDD-NNN；日期/来源；原问题；讨论与证据；最终决定；影响范围；
负责人批准引用；变更条件；关联任务/替代决策。未知部分填 UNKNOWN/PENDING，
不得将 Codex 建议写成负责人已批准决定。

## DEC-20261104-001：CI-OPT-02 先审计再批准并行

- 来源：负责人提供CI-OPT-02任务书，要求拉取最新代码、按任务书修改并推送。
- 本轮授权：仅master，W00收集及耗时审计、文档/证据交付推送；任务书另设分片与并发上限审批。
- 当前事实：5407个唯一节点；历史PG层累计约2371秒，unit约413秒，离线进程约149秒。
- 建议：独立Job方案B，最大并发2，先8项纯单测试点，再在物理PG隔离证明后考虑两分片。
- 批准状态：建议未获负责人确认，W01–W03 NOT_AUTHORIZED；不修改workflow，不启动大规模并行。
- CI-OPT-01失败闭合、原历史合同/负例、70%覆盖率和专项高成本授权均保留。
- R1与业务性能仍PARTIAL；工程CI提速不提供金融业务、现场、生产或性能资格。


## DEC-20261103-001：批准 R1 最小整改及保留停止条件

- 日期/来源：2026-11-03，负责人明确回复“确认，开始修改”，对应 BIZ_PERF_03_A_R1_plan.md。
- 原问题：诊断生命周期与开销缺口，原生停滞尚未归因。
- 决定：批准方案内有界定位、最小诊断修复和验证；允许完成后 master 提交推送。
- 实证：安装失败残留与 observer 串计数可复现；OFF 原生访问冲突、ON 成功，不能归因为仅 ON 问题。
- 影响：当前唯一执行任务 R1，父阶段仍 PARTIAL；GOV 待最终验收不自动改 DONE。三对矩阵因缺配对停止。
- 变更要求：触及调用点、测量口径、生产、全量负载或下一阶段仍需负责人另行批准；不删除旧失败记录。


## DEC-20261103-002：最终工程证据与 R1 性能状态分别判定

- 日期/来源：2026-11-03，负责人提供 BIZ-PERF-03-A-R1-DOC-CLOSEOUT 任务书并要求完成后推送。
- 原问题：16ef3062 的四条 workflow success 容易被误读为 skipped 性能实验或 R1 已通过。
- 证据与原因：精确 SHA 16ef3062dc538b0f4def0f30edb297a831c32510 的四条 push/attempt 1 均 success；
  主 CI 41558957304 为 5347 passed、816 warnings、90.02%、Ruff 成功；A4-2 41558957295 合同为 342 passed。
  A4-1 41558957308 isolated-baseline、A4-2 laboratory/a42-acceptance-gate、Publication 41558957367
  candidate-performance 及各 authorize 均 skipped。完整证据见 R1 closeout 第 6 节与 verification.json。
- 最终决定：工程回归 PASS；R1 与父阶段仍 PARTIAL，Windows OFF 0xC0000005 根因 UNKNOWN，
  三对有效配对未完成、≤3% NOT_VERIFIED。保留原失败与本机记录，不混用 SHA/attempt 或本机统计。
- 影响：当前执行任务仅最终 CI 证据与治理同步；后续先审阅原生异常定位、恢复有效配对，再验证开销，不能跳至 B 阶段。
- 变更要求：仅允许文档/证据提交推送，不授予生产、数据库、业务实现、实验授权或门槛变更权限；
  后续实施仍需负责人明确批准，GOV 继续 REVIEW_PENDING，不自动将 R1 标记完成。


## DEC-20261104-002：批准B0后按真实失败退出并回退原串行

- 负责人回复“已确认”，授权方案B、上限2和条件B1；实施44ad3d8及一次P1修复be2773c已推送。
- 实际Linux为pilot8通过、serial5289通过/128失败；不是有效提速样本，不做W03性能PASS。
- 依据任务书W03停止条件撤回不合格执行改造，恢复原5407测试与原串行CI，B1未启用。
- 保留两个提交、128失败清单与原始ZIP/JUnit摘要；父测试库迁移遗漏为待证原因候选。
- 不降断言/覆盖率、不访问业务库、不触发高成本专项；后续先审阅，不无限追加修复或重跑。


## 2026-11-17 R5-R1 independent result / R6 design pointer
- R5-R1 PASS_WITH_SCOPE_LIMITATIONS: 34/34, zero failures/errors/skips; archived review and JUnit in docs\acceptance\FACTOR_RECOVERY_05_R1_COMBINED_PG17. HEAD 45ff428d plus uncommitted R4.
- Current task: docs\tasks\FACTOR-RECOVERY-R6-STAGED-SCALE-PLAN.md (offline design only); new scale execution and formal production gates remain NOT_AUTHORIZED / OPEN. No change to historical decisions or acceptance.

## DEC-20261119-001 — S2 lookup root cause confirmed; R5 equality fix authorized

- R6-R1 independent review passed; the 197 focused tests also passed on host and in the isolated App Docker container. S2 baseline/publish then timed out under the unchanged 1,800-second cap; no case passed and S3 remains blocked.
- Reviewer-owned read-only audit found the second synthetic worker job stopped at 120 calculate trend states, specifically stock_state_daily candidate lookup batch 18/93 (8,500/46,500 rows). The previous two 500-row lookup batches each took about 3.85 seconds; the store phase took about 12 ms.
- PG17 EXPLAIN ANALYZE reproduced the root cause: old composite tuple >=/<= candidate lookup took 3,921–5,400 ms per 500 keys and generated 297k–421k shared buffer hits. Direct equality on the unique (publication_id, table_name, row_key) PK took 3.8–5.8 ms and 2.5k–3k shared hits. Result equivalence was checked for 500 new, 500 existing and 500 candidate-present keys.
- Decision: implement narrowly scoped R5 direct-equality candidate lookup; preserve the base-table lateral lookup, R4 JSON normalization, publication semantics, S2 fixture/cap/resources and all historical evidence. Update exact baseline guard and explicit R5 labeling. No new S2 workload until Codex changes pass independent review.
- Next: after review and fresh admission/preflight, one uniquely named R5 S2 publish diagnostic only; baseline is not to be blindly rerun. S3 remains blocked. Formal >=30% end-to-end gate remains OPEN.
- Evidence: docs/acceptance/FACTOR_RECOVERY_R6_S2_LOOKUP_ROOT_CAUSE_20261119.md; task: docs/tasks/FACTOR-RECOVERY-R6-01-R6-R2-PUBLICATION-LOOKUP-EQUALITY.md.
## DEC-20261119-002 — R6-R2 test-quality follow-up authorized

- GPT-6.1-sol Codex R6-R2 review confirms the R5 equality query/AST guard/r5 labels were already present before dispatch; this round added a 500-key five-state PG17 test and negative AST guard cases.
- Independent app-container unit run with process-local Git safe.directory passed 241 tests (R6 offline + candidate-write); no global Git config was changed.
- Ruff identified F811 in the new integration fixture import and E501 in an existing runner docstring. The 500-key test uses StockFactorDaily (DATE/UUID/Float), so add a separate StockStateDaily JSONB round-trip/preimage test. The publication registry has no native Numeric model; do not claim native Numeric coverage.
- Authorize only the narrow R6-R2-R1 test/lint follow-up in docs/tasks/FACTOR-RECOVERY-R6-01-R6-R2-R1-LINT-JSONB-COVERAGE.md. PG17 remains NOT_RUN until a safe isolated test route is explicitly available. No DB, S2/S3/S4, commit, push or CI.
## DEC-20261119-003 — R6-R2-R1A import-order correction

- Independent container review: 241 focused unit tests PASS; PG17 integration test collection PASS (2 collected, no DB execution).
- Ruff now reports only I001 import ordering in tests/integration/test_publication_lookup_equality.py; F811 and runner E501 are resolved.
- Authorize one-file import-order-only fix via docs/tasks/FACTOR-RECOVERY-R6-01-R6-R2-R1A-RUFF-IMPORT-ORDER.md. No DB, PG17 execution, S2/S3/S4, commit, push or CI.
## DEC-20261119-004 — R6-R2-R1A scoped verification PASS; PG17 execution remains pending

- GPT-6.1-sol completed the one-file import-order correction. Final RUFF check in the isolated App container: All checks passed. Real pytest collection of the new integration module: 2 tests collected, exit 0.
- Independent App-container unit run (R6 offline + candidate-write): 241 passed in 10.15s. Host R6 offline: 203 passed in 54.88s. git diff --check and AST checks pass.
- New integration coverage now includes 500-key five-state StockFactorDaily lookup and StockStateDaily JSONB/DATE/UUID candidate/preimage equivalence. Actual PG17 execution is still NOT_RUN; collection is not execution. No database connection or secret access was made.
- R6-R2 remains PARTIAL / INDEPENDENT_REVIEW_PENDING. Next gate is an explicitly safe isolated PG17 test connection for the two integration tests. S2 stays blocked until PG17 integration evidence is independently reviewed. S3/S4 and >=30% end-to-end gate remain OPEN.
- Receipt: docs/acceptance/FACTOR_RECOVERY_R6_01_R6_R2_PUBLICATION_LOOKUP_RECEIPT.md.
## DEC-20261119-002 — R6-R2 PG17 integration exposed an over-specific plan assertion

- Authorized PG17.12 integration execution used only two newly generated m166_test_<uuid> databases via the existing isolated fixture. Both databases were migrated and dropped by their own fixture; before/after database inventory is identical. All retained R6 databases were untouched.
- First execution: JSONB/DATE/UUID/public-preimage test PASS. Mixed 500-key test passed all data-equivalence and five-state assertions, then failed only because the plan assertion required pk_data_publication_row.
- Actual PG17.12 plan is a Hash Join on row_key with one idx_publication_row_date candidate-table index scan constrained by publication_id and table_name (300 rows, one loop). This is a valid set-based plan; requiring a PK point-index node is too strict for the fixture. Do not claim a PK index was selected.
- Decision: test-only correction to accept either a PK equality probe or a single indexed candidate-subset scan plus row_key hash equality. Preserve SQL equality and semantic assertions. Production SQL unchanged. Re-run both PG17 tests after independent review. S2/S3/S4 remain blocked.
- Task: docs/tasks/FACTOR-RECOVERY-R6-01-R6-R2-R2-PLAN-ASSERTION.md.
## DEC-20261119-003 — R5 S2 optimized-only publish diagnostic independently PASS

- R5 PG17 integration: 2/2 PASS; R6 offline 203/203; candidate-write unit 38/38; scoped Ruff PASS. Exact baseline guard and source-manifest admission PASS.
- Fresh S2 admission/preflight passed on local Docker PG17.12, 2 CPU / 3 GiB, internal network, no host ports.
- One R5-only S2 publish diagnostic completed under the 1,800-second cap: total 621.374s, workload 600.824s, peak RSS 1.806GB. Three sequential worker jobs all SUCCESS, three publications all PUBLISHED, no active jobs, token_matches true.
- Fixture: 150 stocks, 60 target, 250 warmup, 307 support sessions, 430-day lookback, 92,550 loaded symbol-days. Phase chain COMPLETE (98 events, 2,004 batches, 451,056 batch rows, zero inflight SQL).
- The run's unique DB was DROPPED_VERIFIED after group validation. Before/after DB inventories and counts match; no active sessions. All historical timeout DBs remain.
- This is optimized-only diagnostic evidence, NOT a paired baseline comparison. Formal >=30% performance gate remains OPEN. S2 tier is not complete: cancel/failure/gap/interrupt scenarios remain. S3 remains blocked.
- Independent review: docs/acceptance/FACTOR_RECOVERY_R6_S2_R5_OPTIMIZED_ONLY_REVIEW_20261119.md; evidence JSON /evidence/r6-s2-r5-independent-review-20261119-01.json.
- Next: fresh admission then R5-only S2 remaining four scenarios under unchanged resource/time caps. No baseline blind retry, production data, commit/push/CI.
## DEC-20261119-004 — S2 R5 remaining scenario matrix authorized

- R5 S2 publish-only diagnostic independently reviewed PASS; it is optimized-only and not paired.
- S2 is not tier-complete. Remaining scenarios are cancel, failure, gap and interrupt/recovery.
- Decision: run those four scenarios on R5 only, fresh admission/preflight, existing Docker PG17.12 at 2 CPU / 3 GiB, 1,800-second cap per scenario. Use the normal parent runner and group validation/cleanup; do not rerun publish or baseline.
- If any scenario fails or times out, preserve all new DBs and stop. S3 remains blocked until all four scenario receipts and cleanup are independently reviewed.
- Task: docs/tasks/FACTOR-RECOVERY-R6-S2-R5-REMAINING-SCENARIOS.md.
## DEC-20261119-005 — S2 R5 remaining scenario matrix independently reviewed

- The R5 S2 publish-only diagnostic was already independently reviewed PASS in FACTOR_RECOVERY_R6_S2_R5_OPTIMIZED_ONLY_REVIEW_20261119.md, with 3/3 jobs SUCCESS, 3/3 publications PUBLISHED, 621.374 s total, 1.806 GB peak RSS, verified cleanup, and PG17 integration 2/2 PASS.
- The remaining R5 S2 scenarios (cancel, failure, gap, interrupt/recovery) completed through the normal R6 parent runner with one runtime-selected R5 round. The wrapper calls runner.main(); parent group validation and cleanup_successful_group were preserved.
- Independent review revalidated the fresh admission/preflight, 444-file source manifest, inspect digest, child/intent/creation/phase/recovery artifacts, four cleanup receipts, inventory chain and live PG17 state. All 28 checks PASS. Review: docs/acceptance/FACTOR_RECOVERY_R6_S2_R5_REMAINING_SCENARIOS_REVIEW_20261119.md; machine evidence /evidence/r6-s2-r5-remaining-independent-review-20261119-01.json, SHA-256 09cce26039b4ce44077c7552cf07392e3e92ee5832275f881db085f57cffda28.
- S2 R5 is PASS_REVIEWED_DIAGNOSTIC_ONLY; comparison remains NOT_PAIRED, formal >=30% end-to-end performance/capacity gate remains OPEN. No production, cloud, Tushare, real Raw/Derived, full-market, deployment, resource increase, commit, push or CI.
- User's existing authorization covers the isolated synthetic R6 S1-S4 progression. S2 review now satisfies the explicit S3 prerequisite. Next authorized gate is fresh S3 admission/preflight and one R5-only S3 publish diagnostic (752 stocks, 250 warmup + 120 target sessions, 307 support sessions, 509,104 loaded symbol-days, 3,600 s per-case cap, 2 CPU / 3 GiB). Review publish before running the remaining S3 scenarios; S4 remains blocked until S3's full matrix is reviewed.
## DEC-20261119-006 — S3 fresh admission and preflight independently reviewed

- S2 R5 full five-scenario matrix is PASS_REVIEWED_DIAGNOSTIC_ONLY. S3 is admitted based on S2's independent review.
- S3 fresh admission and runner preflight passed 18/18 independent checks. HEAD and origin/master both 45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908; 444-file source manifest exact; S3 fixture SHA-256 83b016efb113ca30d240f44c3f0d3a16469b096bc414401815c6a523de8a9252.
- S3 fixed contract: 752 stocks, 250 warmup + 120 target sessions, 307 support sessions, 430-day lookback, 509,104 loaded symbol-days, 3,600-second cap, 2 CPU / 3 GiB.
- Live PG17.12 system identifier 7708940558694703150; 13-database inventory unchanged; zero active sessions and prepared transactions. Internal Docker network and container IDs/images/resources/mount policies unchanged; >1 TB evidence free space.
- Machine review /evidence/r6-s3-preflight-independent-review-20261119-01.json, SHA-256 d2f58bfb2b169ac0adf14f95736d2e6ef11eaf67a000a4989792ee79bbb48d78; review document docs/acceptance/FACTOR_RECOVERY_R6_S3_PREFLIGHT_REVIEW_20261119.md.
- No S3 Worker/database/migration/calculation started during preflight. Codex local sandbox cannot access host Docker named pipe; its blocked process was stopped. Authorized Remote Desktop Commander executed the read-only preflight.
- Next authorized gate: exactly one S3 R5 publish-only diagnostic via normal parent runner and normal parent cleanup; task docs/tasks/FACTOR-RECOVERY-R6-S3-R5-PUBLISH-01.md. Stop for independent review before remaining S3 scenarios.
- Evidence is optimized-only / NOT_PAIRED. Formal >=30% end-to-end performance/capacity gate remains OPEN. No production, cloud, Tushare, real Raw/Derived, full-market, long-term Worker, deployment, resource increase, commit, push or CI.

## DEC-20261124-001 — NEXT-21 C2 native offline implementation authorized

- Owner approved the NEXT-20 GitHub Actions native C2 plan. The approved implementation scope is the six exact native source/test paths and the dedicated .github/workflows/r6-c2-native.yml; no physical Windows compiler/toolchain installation.
- GitHub-hosted ubuntu-24.04 and windows-2022 runners are the proposed compilation and bounded-test environments. Existing local Docker is retained only for later separately approved inert runtime/channel and isolated PG17/Worker synthetic proof. The workflow has not been dispatched.
- NEXT-21 implementation is PARTIAL. Python contract tests and local workflow/static checks passed; C compile/link, hosted runner preflight, EVP/CNG runner tests and CI remain NOT_RUN. No commit/push.
- The implementation intentionally keeps C2 NOT_ADMITTED: native PID1 orchestration and concrete cgroup/mount measurement are not wired; child operations remain injected; approval signature verification is not yet wired end-to-end; Windows service lifecycle and directory-entry/power-loss durability remain unproven.
- R6_HOST_DISK_GUARD_UNAVAILABLE is unchanged. No Docker/PG/Worker/R6 Runner/S3/S4 operation is authorized by this decision. S3/S4 remain BLOCKED.
- Next gate: independent review of the exact source/workflow diff and completion of the offline implementation gaps. A GitHub Actions dispatch requires separate explicit approval after review; Docker runtime, PG17/Worker, commit/push and S3/S4 retain their separate approval boundaries.

<a id="dec-20261127-g01-001"></a>

## DEC-20261127-G01-001：G01 现时治理收口与分批独立审阅边界

- 日期/来源：2026-11-27；负责人 G01 GOVERNANCE CLOSEOUT 任务书及独立复核后的明确修正要求、父进程 Git preflight、完整 415 行 `ssh_stock_local_archive_audit_20261127.md`，以及本轮只读 Git/GitHub/文件核查。该审计原件在临时目录，不复制进仓库。
- 原问题：治理顶部仍指向旧 R5/R4、`45ff428d...` 和早期待办，后文已有 R6/C2 partial，容易将历史诊断、旧许可和当前未提交实现混为现时验收。
- 决定与范围：G01 原收口范围为 `PROJECT_STATUS.md`、`docs/tasks/README.md` 顶部现时入口、本日志新增决策及 `docs/acceptance/SSH_STOCK_GOVERNANCE_DOC_RESTORE_20261117.md` 追加记录；本次只修正前三份文件的 G01 新增区块，恢复证据文件不改动。原历史内容、决定、失败/pending/unknown、审批与证据全部保留；恢复文件仅是 restoration source evidence。
- 当前基线：本地 `master`、HEAD、`origin/master`、live GitHub master 均为 **`84d8374f2954ac4996254350e3d96c575ebfead7`**。该提交只修复 `tests/unit/test_biz_perf_04_e.py`。本地 Git 与 GitHub 只读连接器已核查，未改远端或配置。
- 同 SHA 的四条 CI 已核查为 push / attempt 1 / `completed/success`：Main CI [45936377210](https://github.com/sssssssssh/ssh_stock/actions/runs/45936377210)、Publication V1.3 [45936377177](https://github.com/sssssssssh/ssh_stock/actions/runs/45936377177)、A4-1 [45936377239](https://github.com/sssssssssh/ssh_stock/actions/runs/45936377239)、A4-2 [45936377054](https://github.com/sssssssssh/ssh_stock/actions/runs/45936377054)。skipped 的容量与隔离性能 Job **没有运行、没有通过**；工程 CI **不验证 pre-G01 的 200 文件未提交本地差异**，不签发性能、容量或生产资格。
- 归档基线：完整审计的 **pre-G01 200 文件 = 5 modified tracked + 195 untracked**；G01 开始时复核全部 200 项大小/哈希一致。G01 恰为 4 文件（3 tracked 修改 + 1 untracked 恢复来源文件）；编辑后、未提交前，排除本批的实际剩余 **2 modified tracked 实现/测试 + 194 untracked = 196**。整个工作区仍 **5 modified tracked + 195 untracked = 200**；分批并不表示已暂存/提交。所有其它用户工作保持原样，尤其业务源码、候选写入测试及 native workflow。
- 备份保全：`stash@{0}` 与 `refs/backup/local-pre-sync-20261127` 均为 `c99df4580a7524c543570fec96bf1de191f510ef`，继续保留，不执行 stash/reset/clean/checkout/restore/rebase/cherry-pick，不覆盖用户改动。
- R5 manifest 共 8 文件：2 XML 原字节精确匹配；3 个 source/JSON 仅在内存 CRLF→LF 投影后匹配；3 个 helper 仅在内存 CRLF→LF、再恢复最后一个 CRLF 后匹配。`core.autocrlf=true`，对应路径无显式 `text/eol/working-tree-encoding` 属性；结论仅为 line-ending projection，不得将投影冒充 raw-byte equality。当前原件、原 manifest 及原 hash 不改写，历史“8 SHA 匹配”仅保留其原时点语境。
- R5 唯一精确重复对各 16,108 bytes，共同 SHA256 **`3a3de048136735c6aabb2bde90c0619124fd603089121cf05350a0a941825570`**：`docs/acceptance/FACTOR_RECOVERY_05_PG17_ISOLATED_01/offline_test_source_untracked_local.py` 与 `tests/unit/test_factor_recovery05_offline.py`，两份均保留。审计 ID 19–21 的 `pg17_candidate_benchmark.py`、`run_pg_pytest.py`、`verify_migration.py` 有顶层副作用，作为普通工具提升前须单独审阅，不导入执行。
- 性能目标与证据层级：诊断并修复过长的因子计算/候选发布，以可复现证据证明正确性、性能、资源安全、Worker 稳定性及 PG17 行为；目前端到端因子性能恢复未获验收，仍 `OPEN / PARTIAL / PERFORMANCE_OPEN`。R6 S1 历史 paired publish 中位数约改善 1.02%，低于正式 `>=30%`，不是正式 PASS；S2 五个 R5 optimized-only 场景据历史审阅通过，但 baseline `NOT_PAIRED`、正式 Gate `OPEN`。G01 未重验外部运行工件。
- R6 事故与阻断：S3 OOM/超时、宿主磁盘耗尽及 SIGBUS，只有 2/3 publish jobs 完成；事故、保留 DB 与证据保持，不清理、不重跑。S3/S4 **`BLOCKED`**，runner 仍 `R6_HOST_DISK_GUARD_UNAVAILABLE`；contract/runner 固定 `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`，与当前 `84d8374f...` 不同。禁止静默改 pin，身份接续需独立设计/审阅；host 模块多为 offline/fake-injection/`CONFIG_ONLY`，不构成真实 runtime admission。
- W05 保持 **`HOLD_REAL_EXECUTION`**，双 Gate 未批准，不继承 R6 权限。
- C2 保持 **`PARTIAL / INDEPENDENT_REVIEW_PENDING / NOT_ADMITTED`**。当前 **51 个静态测试定义，不是通过数**，历史 7 项 PASS 不验证当前字节；`require_reviewed_runner_pins()` 对双平台为 `PIN_REVIEW_REQUIRED`，Linux/Windows workflow preflight 失败关闭，非测试 native `main()` 为 `NOT_ADMITTED`。native compile/link/EVP/CNG、PID1、实际 cgroup/mount、approval crypto、child operations、Windows service lifecycle、durability 均未证明。`.github/workflows/r6-c2-native.yml` 具有 master push / pull_request 自动触发器，G01 不修改、不暂存、不推送该用户文件，不以“未 dispatch”掩盖将来自动触发影响。
- 未验证本地实现：`backend/app/services/data_publication.py`、`tests/unit/test_factor_candidate_write.py`、`scripts/diagnostics/factor_recovery06_pg17_sql_profile.py` 未提交，尚未完成当前字节的全部独立审阅、所需 PG17 及完整回归，排除 G01，不称 validated；其测试导入依赖不能拆丢。
- 通用文档维护与归档边界：未来功能推进均按 [PROJECT_RULES 文档维护规则](PROJECT_RULES.md#文档维护规则)同步 `README.md`、`PROJECT_RULES.md`、`docs/股票机会发现系统_PRD_V1.0.md`、`docs/股票机会发现系统_系统设计_V1.0.md`；这是一般规则，不定义为 G04 工作，G01 不编辑它们。G03 排除 secrets/tokens/credentials、生产数据、PGDATA、dumps/crash dumps、完整 host logs、caches、覆盖率/build outputs，保留全部备份和原始证据，不自动清理。
- 分批执行与变更条件：按负责人指定仅 **GPT-6.1-sol / High reasoning / never ASTRA**，不做模型研究或切换；G01 保持 `REVIEW_PENDING`，只留 diff 待独立审阅，不暂存、不提交、不推送。本次修正后停止，不开展后续阶段，不执行应用测试、Docker/PG17/Worker、真实数据/性能/host 作业或 Actions dispatch。后续按已批准顺序接续；G03 每批独立审阅当前字节、依赖和所需验证证据通过后，由 Codex 实际暂存、提交并推送 GitHub。未经负责人另行明确批准，任何推送均不得包含具有 master push / pull_request 自动触发器的 `.github/workflows/r6-c2-native.yml`。
- 编号保全：新增本 ID 前已核查其不存在；历史重复 `DEC-20261104-001`、`DEC-20261119-002/-003/-004` 原样保留，引用须带日期和标题，不重编号旧决策。
- 现时权威与下一步：[PROJECT_STATUS 顶部](PROJECT_STATUS.md#g01-current-20261127) 与[任务交接](docs/tasks/README.md#g01-handoff-20261127)一致；负责人批准 G01 独立审阅通过后接 G02，无需再等待另一条任务提示；不宣告恢复、C2 或 G01 负责人验收 DONE。

负责人批准的治理与跨设备同步顺序如下；标签定义及与既有 BIZ-PERF-04 阶段的编号边界沿用 [PROJECT_STATUS](PROJECT_STATUS.md#g01-current-20261127)。

| 阶段 | 当前状态 / 前置条件 | 交付与接续 |
| --- | --- | --- |
| G01 治理文档、当前状态与决策交接 | `REVIEW_PENDING` | 留下 diff 待独立审阅；通过后下一项为 G02 |
| G02 剩余本地未提交文件只读盘点与分类 | `BLOCKED`：待 G01 独立审阅通过 | 覆盖全部剩余文件、依赖与安全；不移动、删除、改写或暂存 |
| G03 小批量审阅与归档 | `BLOCKED`：待 G02 盘点完成 | 每批独立审阅当前字节、依赖及所需验证证据通过后，由 Codex 实际暂存、提交并推送 GitHub；逐批推进 |
| G04 第二台电脑恢复验收 | `BLOCKED`：待 G03 完成相关批次同步 | 在另一台电脑 fetch/pull GitHub，核对同一预期 SHA、文档及可恢复代码；本地独有运行数据不随 Git 自动迁移 |
| G05 返回因子计算性能恢复技术主线 | `BLOCKED`：待 G04 恢复验收及对应技术前置审阅、授权 | 延续既有技术任务与阻断门禁，按各自独立审阅和授权推进 |

本地 JSON/equality、profile 镜像与测试依赖、所需 PG17 等价/计划/Publication 和完整回归缺口归 G05 技术主线；R6 身份接续、C2 pin/准入问题另行设计、独立审阅和授权。G02 只读识别这些依赖及安全风险，G03 逐批满足归档验证要求；G04 是第二台电脑的 GitHub 恢复验收，不承接业务源码整改或技术门禁，不假定本地独有运行数据可恢复。


<a id="dec-20261127-g02-001"></a>

## DEC-20261127-G02-001：G02 剩余本地归档只读清单与独立审阅门禁

- 日期/来源：2026-11-27；负责人 G02 READ-ONLY LOCAL ARCHIVE INVENTORY 任务书及本次 G02 independent-review closeout / exact G03 plan correction 要求。负责人确认 G01 独立审阅 PASS，仍为 `INDEPENDENT_REVIEW_PASS_LOCAL_ONLY / NOT_COMMITTED / NOT_PUSHED`；本条不重验或改写 G01 决策，其原文及历史阶段表完整保留，现时指针以本条为准。
- 基线：`master`，HEAD、`origin/master`、GitHub 只读连接器 live master 均为 `84d8374f2954ac4996254350e3d96c575ebfead7`；SSH 读取遇 host-key 校验失败后使用连接器，未更改配置或 refs。预存快照 `ssh_stock_G02_before_20261127.json` 位于临时目录，不复制本机绝对路径或敏感值。
- 精确范围：pre-G02 **200 = 5 modified tracked + 195 untracked**；排除 G01 四文件后 **196 = 2 modified tracked 实现/测试 + 194 untracked**，逐路径分类、原始大小/哈希、依赖、风险、处置和未来批次全部覆盖，无遗漏/重复。新增报告不属于原 196，交付后预期工作区 **201 = 5 modified tracked + 196 untracked**。
- 报告：LOCAL_ARCHIVE_INVENTORY_20261127.md（退役历史路径：`docs/acceptance/LOCAL_ARCHIVE_INVENTORY_20261127.md#g02-inventory-20261127`）；本次更新后报告 raw SHA256 **`51184d822f15ce3a401c2a8001e95080b70c11a6e681aa9bae0338c22a341271`**。独立审阅对象的原报告 SHA256 **`13b625678013f903cfe5fc73f3274fb94cb75c6266ed9c7152aab190df7c1adf`** 保留为历史。G02 现为 **`INDEPENDENT_REVIEW_PASS_LOCAL_ONLY / NOT_COMMITTED / NOT_PUSHED`**，仅清单/报告通过，不代表源码 validated 或任何推送批准。
- 处置：116 个文档/证据候选；36 个待源码/测试审阅；6 个 native 文件因 workflow 依赖/pins/平台证明缺口阻断；32 个含绝对路径/宿主信息指标的文档待另行审阅；排除 6 个（自动 workflow 1、R5 helper 3、疑似敏感回执 2）。只记录疑似敏感路径/类别与排除建议，不复制值；候选不是推送批准，不假定全部 196 应进入 Git。
- 关键依赖：实际 tracked diff 同时包含 JSON 直接序列化与候选 equality lookup；候选单测直接导入未跟踪 profile 的 store_statement。报告 C02 将两个 tracked 文件、profile、其单测与 PG17 equality 测试五文件紧耦合；须独立源码审阅、指定单测/PG17 等价与计划/Publication/Worker 和完整 pytest/Ruff，G02 均不运行。profile 有 if __name__ == "__main__" guard，无 run-on-import main，但 --run 做真实 PG17 工作；其 EXPECTED_HEAD=`45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`，当前 HEAD=`84d8374f2954ac4996254350e3d96c575ebfead7`，明确接续源码身份前不执行 --run 或改 pin。equality 使用 publication_db → isolated_contract_database，新建唯一 m166_test_* 库，检查 server_version 17、正式迁移后删除自有库；本地执行前须明确隔离 TEST_DATABASE_URL 并验证精确 server identity。ci.yml 的独立 postgres:17 服务有对应隔离 TEST_DATABASE_URL；这些仅为静态事实；技术整改仍归 G05 及对应独立授权。
- 特别保全：R5 16,108-byte 精确重复对双份保留；8 项 manifest 的 2 raw XML / 3 CRLF→LF source-JSON / 3 加末尾 CRLF helper 投影关系已在内存复核，原字节/manifest/hash 不改。helpers 19–21 顶层副作用，不导入、不运行；先排除、另审。native workflow 有 master push/PR 自动触发，任何 G03 推送均排除，除非负责人另行明确批准；native contract 读取该 workflow，因此六文件不能在依赖缺失下冒称可独立验证。文档新增也可能触发现有 full CI。
- 安全与不变项：G02 仅允许报告和三个获准现时治理块；原 196 文件与 G01 恢复来源 SHA256 不变，历史治理块与完整 G01 决策保留；Git index SHA256 `217e3764ffba086c8cb11cde7e7fc54b67600bc792ded911bb1e07758fa4f4a8` 不变，暂存清单为空；stash@{0} 与 refs/backup/local-pre-sync-20261127 保持 `c99df4580a7524c543570fec96bf1de191f510ef`。不移动/删除/改写原件，不操作 stash/reset/clean/checkout/restore/rebase/cherry-pick，不暂存、提交、推送。
- 检查与限制：仅文件/Git/GitHub 只读及文档一致性、diff --check/链接锚点/唯一编号检查；不运行测试、Docker、PG17、Worker、host/性能、Actions 或生产操作。当前源码未 validated，整体恢复 OPEN / PARTIAL / PERFORMANCE_OPEN，C2 NOT_ADMITTED，S3/S4 BLOCKED，W05 HOLD_REAL_EXECUTION；不因归档清单解除技术门禁。
- 独立审阅结论：196 unique manifest rows 与快照排除 G01 四路径精确相等；raw 大小/SHA256 全匹配，196-way 分组无遗漏/重复/错配；全为 UTF-8、无 NUL，2,960,898 bytes，最大 154,743 bytes。116 D 候选静态安全复扫无 private-key marker、URI credential、bearer 或 long token-like literal；W05 AUTHORIZATION_PENDING 只是状态，R5 combined plan 是读取本地 secret 文件并构造 DB URL 的示例，没有字面密码，记为 secret-file-handling example requiring payload review，不记为凭据泄露，不复制值或本地 secret 路径。三个 X-HELPERS 有模块级 secret 读取、环境修改、验证/engine 和/或 pytest/DB 副作用，继续排除，不导入执行。详见报告独立审阅节（退役历史路径：`docs/acceptance/LOCAL_ARCHIVE_INVENTORY_20261127.md#g02-independent-review-20261127`）。
- 下一门禁：G03 = **IN_PROGRESS / DOCUMENTATION_WAVE_REVIEW_PENDING**，先对 D01–D23 各自完成内容/来源/安全审阅，23 组均尚待通过。本轮 closeout/更正 diff 停止供独立核验，任何 G03 暂存/提交/推送尚未执行；G02 PASS 不批准推送。仅 GPT-6.1-sol / High reasoning / never ASTRA，不切换或研究模型。
- G03 发布方案与 CI 依据：D01–D23 是独立审阅单元，不是一组一次 commit/push。23 组内容、来源与安全审阅全部通过后，精确 **116 个 D 路径 + 5 个 G01/G02 治理路径 = 121 路径**汇为 **ONE documentation archive publication wave / commit / push**，文档最多推送一次。五个治理路径为 `PROJECT_STATUS.md`、`docs/tasks/README.md`、`DECISION_LOG.md`、`docs/acceptance/SSH_STOCK_GOVERNANCE_DOC_RESTORE_20261117.md`、`docs/acceptance/LOCAL_ARCHIVE_INVENTORY_20261127.md`；116 路径以报告 D01–D23 精确列表的并集为准。所有修改仍仅本地，尚无推送。
静态检查 `ci.yml` 的 push / pull_request 无路径过滤；ci-scope 只允许 README.md、PROJECT_STATUS.md、docs/tasks/CI-OPT-01.md 注册 prose 块内的修改。本次治理修改及 D 组归档不满足该窄规则，单独推送每组会触发 23 次 full CI；汇总一波只触发一次 full CI，不另拆治理推送。此为效率方案，不构成本任务的暂存/推送许可。
H01–H06、X-HELPERS、X-SENSITIVE、X-WORKFLOW 继续 held/excluded，C15 BLOCKED，不进入文档波次。C01–C14 仍 SOURCE_REVIEW_PENDING，按报告依赖顺序逐组审阅，仅在源码审阅及所需 focused / PG17 / full regression 门禁通过后，汇入最少的安全代码发布波次，保持 C02 等耦合依赖完整；本任务不运行这些验证。

| 阶段 | 当前状态 / 前置条件 | 交付与接续 |
| --- | --- | --- |
| G01 治理文档、当前状态与决策交接 | `INDEPENDENT_REVIEW_PASS_LOCAL_ONLY / NOT_COMMITTED / NOT_PUSHED` | 负责人确认独立审阅 PASS；仍仅本地，未提交、未推送 |
| G02 剩余本地未提交文件只读盘点与分类 | `INDEPENDENT_REVIEW_PASS_LOCAL_ONLY / NOT_COMMITTED / NOT_PUSHED` | 196 路径清单/报告已通过独立审阅；不验证源码、不批准推送 |
| G03 小批量审阅与归档 | `IN_PROGRESS / DOCUMENTATION_WAVE_REVIEW_PENDING` | D01–D23 各自审阅，全部通过后将精确 116 D 路径 + 5 治理路径汇为一次 121 路径文档发布；尚未暂存/提交/推送，C01–C14 源码审阅待完成 |
| G04 第二台电脑恢复验收 | `BLOCKED`：待 G03 完成相关批次同步 | 在另一台电脑核对批准同步清单、同一预期 SHA 与恢复内容；本地独有运行数据不随 Git 自动迁移 |
| G05 返回因子计算性能恢复技术主线 | `BLOCKED`：待 G04 恢复验收及对应技术前置审阅、授权 | 延续既有任务与阻断门禁，技术整改和运行另按独立审阅及授权推进 |

G01/G02/G03/G04/G05 是治理与跨设备同步标签，不重命名既有 BIZ-PERF-04 阶段。G04 仅核验批准清单的第二台电脑恢复，排除项/本地运行数据不假定通过 Git 恢复；G05 技术/运行另按前置审阅及授权。现时入口：[PROJECT_STATUS](PROJECT_STATUS.md#g02-current-20261127)、[任务交接](docs/tasks/README.md#g02-handoff-20261127)。


<a id="dec-20261127-g03-d01-001"></a>

## DEC-20261127-G03-D01-001：D01 历史文档静态审阅完成，来源门禁 HOLD

- 日期/来源：2026-11-27；负责人仅启动 G03 D01 六文件内容、来源与安全审阅，明确禁止暂存/提交/推送及运行验证。仅 GPT-6.1-sol / High reasoning / never ASTRA；不委派或切换模型。
- 结果：**D01 = HOLD / REVIEW_COMPLETE_LOCAL_ONLY / NOT_COMMITTED / NOT_PUSHED**。完整六文件逐项结果见 D01 回执（退役历史路径：`docs/acceptance/LOCAL_ARCHIVE_INVENTORY_20261127.md#g03-d01-review-20261127`）。数值与已引用本地 JUnit/benchmark 一致，未发现疑似敏感字面值；但原始执行/保全材料、R1 执行时间与源 SHA/日志绑定尚缺，不能将历史声明提升为当前验证或自动纳入归档。
- 来源边界：PG17 八项 manifest 仅两份 XML 原字节匹配，三份经 CRLF→LF、三份 helper 再恢复最终 CRLF 后匹配；不改原件或历史 hash。离线源码历史 Git blob 的 LF→CRLF 投影可匹配记录；当前 publication 字节不同。D02 仅为 D01 引用检查其指定 JSON/XML 的 hash/结构/统计，不构成 D02 内容审阅；C01/C02、W05 和 X-HELPERS 仅必要依赖/哈希检查，未导入或执行源码。未查询历史外部运行端点、Docker/DB/证据卷；未知来源保持未核实。
- 现时状态：G03 仍 **IN_PROGRESS / DOCUMENTATION_WAVE_REVIEW_PENDING**；D01 HOLD，**D02–D23 pending**。G01 PASS 为负责人已确认；G02 清单/报告 PASS 为前轮助手独立审阅，两者仍 local-only / NOT_COMMITTED / NOT_PUSHED。本条仅更新 D01，之前决定及阶段表保留原文；其旧 all-D-pending 指针由本条对 D01 的结果接续。
- 发布边界：196 manifest rows、原始 hash、全部 batch lists 及精确 **116 D + 5 G01/G02 治理 = 121 路径**单次文档发布方案均不变；D01 HOLD 或任一 pending 均阻断该完整波次，不删减替换 allowlist，不含新的推送批准。G04/G05 BLOCKED；整体 OPEN / PARTIAL / PERFORMANCE_OPEN；C2 NOT_ADMITTED；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION。
- 完整性：本轮只修改报告、PROJECT_STATUS.md、docs/tasks/README.md、本日志；原 196 文件及 G01 恢复来源逐字节保留，manifest section SHA256 仍 `d4927de439eef7a7e559577433f398d1eaea79e608523fcfd2f45e1d01d4f497`。报告本轮前 SHA256 `30e5319f4c889396ddc4530aa20a79cac19137be7864d38d7f7cfb3e17423497`；当前 raw SHA256 **`978e5236eb2967ac3e49068e42cbacb00236ff659dd2db86efe32c3957201a3c`**，同步本日志 G02 当前报告 pin；历史 pre-closeout `13b625678013f903cfe5fc73f3274fb94cb75c6266ed9c7152aab190df7c1adf` 保留。
- 验证/停止点：仅静态读取、JSON/引用工件/链接锚点、字节与 hash、Git index/ref 及 diff --check 检查；HEAD/origin/master/live master 基线仍 `84d8374f2954ac4996254350e3d96c575ebfead7`，index 与空 staged list、stash/backup ref 保持。未执行测试、应用导入、Docker/PG17/Worker、host/性能、Actions、生产访问或 Git 暂存/提交/推送。完成本回执后停止；来源缺口需原始工件或另行授权审阅的来源说明，不借本任务重跑历史工作负载。


<a id="dec-20261127-g03-d02-001"></a>

## DEC-20261127-G03-D02-001：D02 历史 JSON/JUnit 静态审阅完成，来源与内部环境元数据门禁 HOLD

- 日期/来源：2026-11-27；负责人明确仅继续 G03 D02，范围取自报告六文件精确列表 I012–I014、I018–I020。仅 GPT-6.1-sol / High reasoning / never ASTRA；未委派。Repository Private 沿用负责人已核实事实，不访问外部端点，不修改可见性或设置。
- 结果：**D02 = HOLD / REVIEW_COMPLETE_LOCAL_ONLY / NOT_COMMITTED / NOT_PUSHED**。完整 JSON、三份 XML 的全部 112 个 case/properties/plan 及两份文档已静态审阅；逐文件内容、来源、安全及缺失材料见 D02 回执（退役历史路径：`docs/acceptance/LOCAL_ARCHIVE_INVENTORY_20261127.md#g03-d02-review-20261127`）。无 D03–D23 内容审阅、无 C01/C02/source PASS。
- 已核对：JUnit 74/4/34，均 0 failures/errors/skips，suite 110.703/8.565/363.118s；R5 68 当前 subject + 6 历史 subject，其中复用集合有 2 个 pure case；R1 32 PG + 2 pure。benchmark 12 个交错样本与 D01 嵌入数据完全一致；500/3450 行 wall 改善 +6.16%/-0.46%，全部中位数、残余计时和百分比一致，不构成统计显著性、数据库吞吐或性能恢复证明。
- HOLD 明细：D02 含数据库/role/物理实例、容器/hostname、进程及会话关联元数据，须有保留原件/原 hash 的隔离或脱敏衍生版处置；仅记录路径/类别，不复制值。Private 仓库仍可能跨归档暴露基础设施关联信息。benchmark helper 未生成最终 JSON 的补充摘要/解释，缺加工来源及逐轮时间；R1 的 372s 对 JUnit 363.118s 缺原始 timer 边界，dirty R4 源码/diff、六 fixture 清单/hash、采集/容器副本 hash、runner/exit/隔离清理审计亦未完整绑定。前两份 JUnit 推算结束早于 D01 01:31 UTC capture；R1 11:55 UTC 起跑，不能借用该早期 capture。推算结束时间不冒充独立结束事件。
- 依赖边界：D01 **HOLD 保持且不修订**，原因仍是证据来源而非仓库可见性；其原回执、日期/hash 和安全历史结论保留。D01 仅必要依赖引用；原八项 manifest 仍 2 raw XML、3 LF 投影、3 helper 加最终 CRLF 投影。必要源码/历史 Git blob 只做静态规则或 hash/身份检查，X-HELPERS 仍 EXCLUDED_QUARANTINE，不导入、不执行；缺失原始来源不以邻组或当前本地 hash 替代。
- 现时阶段：G03 **IN_PROGRESS / DOCUMENTATION_WAVE_REVIEW_PENDING**；D01/D02 HOLD，D03–D23 pending。G01 owner-confirmed、G02 assistant-reviewed 清单/报告 PASS 的归属与 local-only / NOT_COMMITTED / NOT_PUSHED 保持。既有 G02/G03 阶段历史不改写，仅 G02 当前报告 SHA pin 随本次报告更新；D01 日期化 SHA 保留。
- 发布与保全：196 manifest rows、manifest section SHA256 `d4927de439eef7a7e559577433f398d1eaea79e608523fcfd2f45e1d01d4f497`、全部 batch lists、精确 **116 D + 5 governance = 121 路径**单次文档波次均不变；原 196 文件和 G01 恢复来源逐字节保留。任何 D01–D23 未通过均阻断完整发布。G04/G05 BLOCKED；整体 OPEN / PARTIAL / PERFORMANCE_OPEN；C2 NOT_ADMITTED；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION。
- 当前报告 raw SHA256 **`51184d822f15ce3a401c2a8001e95080b70c11a6e681aa9bae0338c22a341271`**；本轮前 SHA256 `978e5236eb2967ac3e49068e42cbacb00236ff659dd2db86efe32c3957201a3c`，仅本轮新增 D02 回执/状态，不改 manifest rows、清单和 D01 历史。只修改报告、PROJECT_STATUS.md、docs/tasks/README.md、本日志四个获准路径。
- 验证/停止：静态 schema/统计/时间线/引用/链接锚点、hash/完整性、diff --check 与 Git index/ref 检查。HEAD/origin/master 仍 `84d8374f2954ac4996254350e3d96c575ebfead7`；实时 GitHub 不查询，前轮核查仅为历史。index 原 hash 与空 staged list、stash/backup refs 保持。未运行测试、基准、CI、Docker/PG17/Worker/runtime/host/生产、外部调用或 Actions，未暂存、提交、推送；无新提交 SHA/推送分支。完成 D02 回执后停止。

<a id="dec-20261128-gp-simplify-02-001"></a>

## DEC-20261128-GP-SIMPLIFY-02-001：精简方案获批，停止全量历史归档与 Native 路线

- 来源：负责人 GP-G03-SIMPLIFY-02，ChatGPT 已审阅 SIMPLIFY-01 的 REVIEW、KEEP_DELETE_PLAN、SOURCE_DIFF 后有条件批准实际整改。原 CSV 为唯一清理范围：201路径、13保留、157删除候选+31先提取结论后删除=188个 untracked。不是扩大正式仓库删除授权。
- 本轮保留全部 tracked 文件、Git 历史/正式冻结 manifest/append-only artifact。核心治理内保存后续开发所需结论，退役两份恢复/盘点报告、过程任务/回执/JSON/JUnit、重复源码、profile/专用测试、11组 host模拟模块及 Native闭包，不再做D01–D23真实性补证或121路径全量归档。
- 基线：master、HEAD、origin/master及实时GitHub master起点 `84d8374f2954ac4996254350e3d96c575ebfead7`。该SHA的四条历史工程CI success及 skipped边界见当前状态；最终当前SHA CI另核，不借历史PASS。
- 业务：保留最小JSON单次序列化与PK等值JOIN；单测脱离profile，直接 RecordingSession 观察真实SQL/bind，legacy金标不改。普通JSON键按字符串化/最后键胜出保持JSONB语义；重复键不声称普遍wire相等。NaN/Infinity/非法键仍失败，Decimal值不转float；新增晚批次失败的事务回滚、重复写入首次原像回归。
- 从31项提取的性能结论：R5旧clean SHA不覆盖dirty R4/当前字节，68+6 subject含pure case；R1 372s/363.118s未绑定timer。D01/D02 HOLD作为历史限制，不阻塞无关业务提交。JSON准备优化不是PG server-side/整链通过；cursor/EXPLAIN/wall/残余分层；n_dead_tup估算不证明物理清理，旧污染基线不作有效性能比较。
- 继续保留S1约1.02%未达正式>=30%、S2 optimized-only/NOT_PAIRED、S3 OOM/超时/磁盘耗尽/SIGBUS与仅2/3 jobs完成的事故事实。原DB、容器、镜像和卷不在清理范围；不因退役本地过程文件重写历史失败或主张已恢复。
- 生命周期约束：B遮蔽A/NULL/tombstone、首次preimage、500批次、owner/source/identity、锁序、原子发布/回滚不变。取消注入复用primary写事务避免第二写连接自锁；异常与未知提交失败关闭。唯一DB的token/marker/OID、原claim、精确进程退出及完整case/group校验不齐则不清理、不广域drop/kill、不重试未知删除。子进程bootstrap缺backend和阶段缺证据先拒绝；恢复/退出探针纳入总预算，不泄露异常凭据。
- 资源约束：宿主物理盘/VHDX不由容器statvfs代证；freshness/单调时钟/文件身份/max-duration/监视器失联/满盘及精确App graceful stop须验证；不可停止PG或不属于本次的执行者。OS flush/readback、CONFIG_ONLY、模拟签名/callback不等于物理durability或独立运行准入。
- 停止C2 Native开发，退役6 Native文件+未跟踪native workflow及11组模拟层/测试；metadata probe已提交工作流及测试保持。R6三模块及其三个测试保留，不做大规模重构；S3/S4连接前硬拒绝不改，C2 NOT_ADMITTED、W05 HOLD_REAL_EXECUTION。旧pin不改，目录清理作废旧source manifest/admission，另行设计当前身份与简化隔离协议，不移除安全检查后运行。
- 备份：逐blob核查现有stash/backup对188项仅5项raw覆盖，183项未覆盖。清理期全部201原件已作当前用户/SYSTEM受限临时可恢复副本并逐SHA确认，不上传、不入库、不成为永久档案；旧stash/backup不动。
- 运行验证：本地Docker Linux daemon不可用，不启动可能带起保留容器的服务。使用任务书允许的独立验证分支及既有Actions隔离PG17/完整pytest/Ruff/CI契约；必要门禁通过后才可正常接续master，失败则保留整改和恢复材料。不执行S1–S4性能负载/生产访问，不修改策略/迁移/已提交C2 metadata。
- 后续路线：当前候选正确性/Worker取消失败恢复与完整回归→最小受审负载/资源保护及新源码身份→有预算的分级性能验证。正式端到端目标不降低；本轮完成后停止，不自动启动性能优化新任务。确切执行数、例外、当前SHA与CI结果在仓库外 GP_SIMPLIFY_02_RECEIPT.md 记录，不预填未来成功。
- 执行例外：精确清理命令被自动审批策略拒绝，仅返回 blocked by policy，未执行任何删除；当前实际0/188，Native文件仍在、状态RETIREMENT_PENDING_LOCAL。全部恢复副本保留，不改用其他删除渠道绕过拒绝。最初已推送的验证提交只包含获准13路径，验证通过也不代替本地清理完成。
- 首轮当前验证10488个case，43失败/1跳过。5项为SQL空格、旧04离线序列化夹具及固定逐键计划的兼容问题，已本地最小修正待运行验证；新增两个既有tracked测试整改，候选从13扩为15，删除仍188。22项W04A拒绝源于三份治理文件旧字节pin，16项R1拒绝源于publication旧源码pin；静态逐hash核对证实。旧身份失效不伪装PASS；不改旧manifest/hash、不迁移或跳过正式安全测试来消除失败。全量回归及当前源码验收HOLD，保留整改/恢复材料，不向master提交或推送。


<a id="dec-20261128-gp-simplify-02-r1-001"></a>

## DEC-20261128-GP-SIMPLIFY-02-R1-001：历史冻结与当前可维护源码分离

- 来源：负责人 GP-G03-SIMPLIFY-02-R1；只在现有验证分支整改、普通提交推送及验证CI，禁止合并master。前轮SIMPLIFY-02仍PARTIAL，master及其未提交188文件保持保护。
- 原因：验证提交e9d011b6的CI 46113793334完整pytest 8320 passed、38 failed、1原有skip、90.04%覆盖率；22项W04A将三份可维护治理文档误作现时冻结字节，16项R1将新publication源码与V3旧身份混用。
- W04A：逐项核实18文件既有LF/CRLF哈希均对应8443b7cd524a6964b24cecd60df5be5b6c46783b的明确Git blob。准备阶段可读取该提交的正规blob，逐SHA验证；实际完整性校验和全部篡改/缺失/链接负例不调用Git。PROTECTED、FROZEN_CONTENT、PROTECTION_BASELINE不覆盖。当前治理允许合法追加，另查结构/门禁/引用和历史决策原文保护，不以当前文件生成预期哈希。
- R1：V1/V2/V3的固定常量、manifest及历史证据不改。V4绑定当前业务源码和必要Controller/Seed Loader适配的固定LF SHA256，manifest固定可审阅，不在运行时生成信任依据；baseline=e9d011b675f882db38118cccebc84369c3495b7a仅为整改起点，最终源码以sources固定内容哈希为准，避免提交自引用。V3仍只接受其原源码且拒绝当前实现，无自动fallback；历史V3接受/篡改回归使用45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908原blob，当前行为测试继续对当前适配器。
- 安全：V4仅OFFLINE_INTEGRITY_ONLY且execution_authorized=false；保留未知版本、manifest/source/路径缺失/符号链接/junction拒绝、Controller损坏检测、独立seed oracle与双加载证明、历史隔离测试。无真实数据库、性能或生产授权；两项既有业务优化保持，不退回旧实现。
- 验证：先定向历史契约及其模块，再业务/Worker/离线因子/安全门禁、隔离PG17及完整pytest、70%覆盖率、Ruff、diff检查；未执行或环境不满足如实HOLD/NOT_RUN，不跳过失败或关闭安全插件。精确最终SHA/CI结果由本轮短回执记录，不预填成功。
- 清理：原188精确CSV不扩大；已有删除命令blocked by policy，当前0删除。未经正常删除许可不重试破坏性操作，不换工具/环境绕过；CLEANUP BLOCKED独立于代码验证。受保护临时副本、stash和backup ref保留，不上传备份。
- 停止边界：S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、PERFORMANCE_OPEN；不启动S1–S4或Native，不改性能门槛、历史决策或已提交metadata workflow。本轮推送验证分支后等待完整CI并停止供ChatGPT独立审阅。

- 提交前本机事实：现有Python/pytest及安全插件，在一次性LF副本中5模块159通过，原38失败逐节点匹配全部通过；工作树W04A 74通过。未改冻结文件换行或安装依赖。业务集合因缺loguru收集中止；Ruff本机不可用，完整Linux/隔离PG17及Ruff交由既有普通Actions，不预填结果。

- 首轮R1当前源码CI事实：485e009980c2688849a070e46d87b08318cf96fa / Run46128163325，8368 passed、25 failed、1原有skip、90.04%。原38失败全通过，606业务单元及57相关PG17/Publication记录全通过。25失败是W04A测试模块被旧60dacb8六文件精确字节保护的入向依赖遗漏，未改旧hash刷绿。
- 最小补充：恢复原W04A测试模块完整字节；新增历史准备和当前治理检查移到非冻结测试区，仅A20的显式fixture在准备阶段提取固定历史树，原测试体/实际校验无Git。新回归直接在禁止运行时Git的情况下执行原A20测试体；旧六文件校验器、V1/V2/V3及原历史隔离源文件均不改，不扩大历史路由或跳过当前安全测试。补充提交仍需同SHA完整CI，未提前宣称PASS。

- 补充提交前定向闭包：8模块197 passed（安全插件启用，LF测试副本），包括原38与新增25失败所涉及模块；原六文件当前精确字节检查6/6通过。未删除测试、添加skip/xfail或更新旧pin；等待补充SHA完整CI。


<a id="dec-20261128-gp-simplify-final-001"></a>

## DEC-20261128-GP-SIMPLIFY-FINAL-001：精简代码验收接续、正式发布与性能主线回归

- 来源：负责人 GP-G03-SIMPLIFY-FINAL；ChatGPT 已独立核对 GitHub 差异、工作流与完整日志，认可业务优化、W04A 历史分离及 R1 V4 接续。本轮最终收尾，不开发新功能；本条接续 R1 当时“仅验证、不合并”的范围，旧决定原文保留。
- 已验证事实：`358faf0d5bba7bd3c51f9356b04aa5ca28b44a25` 的 [CI 46132408023](https://github.com/sssssssssh/ssh_stock/actions/runs/46132408023) completed/success；完整 pytest 8395 passed、1既有skipped、0 failed，覆盖率90.03%。原38项与后续25项失败均通过；单次JSON序列化与候选复合PK等值JOIN通过当前正确性/隔离PG17回归，历史身份约束整改通过。这些数字只属于该SHA，不归属于本轮新提交。
- 最小整改：当前治理任务从明确唯一入口读取，PROJECT_STATUS 与任务 README 必须一致；不永久固定 SIMPLIFY-02/R1 编号。保留结构、链接/锚点、门禁及历史决定保护，新增合法换号和不一致拒绝回归；不修改 W04A 原冻结身份、R1 V1/V2/V3/V4 manifest 或已验证业务源码。
- 发布：在现有 `codex/gp-simplify-02-validation` 干净工作树完成定向验证、Ruff/diff及普通提交推送；新提交必要完整 CI 成功且 master 未意外变化后，按既有规则正常合并或快进 master，不force、不绕过保护。最终SHA及同版CI以实际交付回执为准，不预填自身成功。
- 清理与本地：停止全量历史归档和Native继续开发。精确188项仍全部保留，实际0/188，既有删除自动审批 blocked by policy，CLEANUP BLOCKED；无正常许可不重试或换渠道。原stash、backup ref、逐hash受保护恢复副本保留。云端正式发布不以清理完成为前提；原203路径脏工作区在清理/保留差异未确认前不强制同步或覆盖。
- 恢复与下一步：以独立干净检出核对最终master治理入口、必要业务源码/测试和依赖，不要求退役本地报告/Native/profile；不恢复生产数据或凭据。下一阶段回归因子计算性能优化，整体性能尚未验收，保持PERFORMANCE_OPEN；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false。完成收尾即停止，不自动运行性能负载或重启Native。


<a id="dec-20261129-gp-g03-closeout-001"></a>

## DEC-20261129-GP-G03-CLOSEOUT-001：治理审阅、本地审批清理与性能主线暂停

- 来源：负责人GP-G03-CLOSEOUT，暂停BIZ-PERF-FACTOR-01，先收口原电脑精简/同步及正式治理；不开展功能或性能实验。此前停止D01–D23全量归档、121路径归档工程及Native开发的决定继续有效，正式历史记录和研究产品内的不可变证据功能不删除。
- 已发布事实：master cc380a2bdf862e8086281ed3ced667605a0c62bf的[Main CI46162744772](https://github.com/sssssssssh/ssh_stock/actions/runs/46162744772)、[Publication46162744791](https://github.com/sssssssssh/ssh_stock/actions/runs/46162744791)、[A4-1 46162744790](https://github.com/sssssssssh/ssh_stock/actions/runs/46162744790)、[A4-2 46162744768](https://github.com/sssssssssh/ssh_stock/actions/runs/46162744768)均SUCCESS；8400 passed、0 failed、1原有skip、覆盖率90.04%，独立干净克隆202项通过。两项业务优化、W04A历史分离和R1 V4已正式发布，结果只归属该SHA，本轮治理提交单独核验CI，不追填自身提交循环。
- 本地实际：原HEAD84d8374f仍203路径（7 tracked修改、196 untracked），暂存空、无冲突。原188精确路径均未跟踪、路径/类型/大小/hash匹配，无越界/链接，201受保护恢复副本逐项匹配；stash/backup保留。其仅5项由Git备份raw覆盖，另外183项依赖真实临时恢复副本，不仅凭ref存在认定可恢复。
- 删除审批：本轮实际0/188，CLEANUP BLOCKED。此前自动审批仅返回blocked by policy，详细原因不可见；当前通道未提供单次审批。必须在原拒绝记录受支持入口取得正常许可，无入口由环境管理方恢复审批通道；不重复被拒操作、不更换工具/环境或扩大权限规避。原工作区DIRTY、同步BLOCKED，不用另一个干净检出宣称原电脑问题解决。
- 保留15项：12源码/测试与cc380a2b Git内容一致（2raw相同，10仅CRLF/LF不同），3治理旧稿由正式版本接续，无独有业务改动。原件继续保护，未满足清理/同步前置条件不覆盖。原有7项tracked修改是任务前既有现场，本轮不增改原工作区文件。
- 治理取舍：审阅10份正式入口，增加当前导航/版本范围与已验证能力分级，修正PG17/入队/禁用直写CLI等明确过时说明；旧正式决策和冻结内容不重写，不改pin/manifest/测试/工作流。章程及路线图形成v1.1技术审阅建议，待ChatGPT独立审阅、负责人明确确认长期范围和阶段顺序，不自行升级为APPROVED。
- 接续：原电脑清理/合法快进与CLEAN验收、章程路线图确认、当前提交CI和干净正式检出接续均为关闭条件。之后待执行BIZ-PERF-FACTOR-01，另行批准输入/资源/测量协议；沿当前因子业务链路最小等价优化，不重启Native或大型归档工程。
- 安全：S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、PERFORMANCE_OPEN；V4 execution_authorized=false。工程CI不等于性能或生产权限，不访问生产/TuShare、不启动Worker负载或删除Docker资源。交付后停止供独立审阅。


<a id="dec-20261129-gp-g03-closeout-final-001"></a>

## DEC-20261129-GP-G03-CLOSEOUT-FINAL-001：负责人正式批准治理基准、原电脑安全同步与性能主线接续

- 来源：负责人GP-G03-CLOSEOUT-FINAL于2026-11-29正式批准PROJECT_CHARTER v1.1、PROJECT_ROADMAP v1.1的长期业务范围、能力分级及后续顺序；只登记批准，不重设计章程或路线图。原v1草案、旧决定及其当时待批准/阻塞事实不改写。
- 已验证基准：22bd37eb41f07a7f1e3b35969fcf3d5de5db48e6的Main CI46216695108、Publication46216695105、A4-1 46216695102、A4-2 46216695116均SUCCESS；8400 passed、0 failed、1原有skipped，覆盖率90.04%。本轮五份治理文件新提交须自行取得实际CI，不继承旧SHA成功或为追填自身SHA重复提交。
- 清理与保护：负责人手动删除原CSV限定188项，逐路径复核188/188不存在；15项原始哈希未变，原1671个tracked文件完整，无清单外误删。原201份受保护恢复副本及15项当前原件副本逐项匹配；原stash和backup ref保留，Codex未重试被拒删除、不清理数据库或Docker资源。
- 同步结果：12项源码/测试与22bd37e Git内容相同（2原始字节相同、10仅CRLF/LF差异），3治理旧稿由正式记录接续，无独有业务修改。通过限定15路径的正常Git stash保存现场，原master从84d8374f快进22bd37e；本轮登记前已实测原电脑HEAD/origin/master/实时GitHub master一致、工作区CLEAN、暂存空且无冲突，新增保护stash保留。五份文档提交推送后再做同样最终验收，不用另一干净检出替代。
- 接续决定：停止全量历史归档、D01–D23/121路径工程及Native开发；复用已实现业务模块。当前状态和任务入口统一登记BIZ-PERF-FACTOR-01为待执行/NOT_STARTED；回归因子计算真实链路瓶颈及最小等价优化，输入/资源/测量协议另行明确，性能验收后再进入独立批准的部署与现场验证，产品功能按实际需求单独推进。
- 边界：本轮只修改五份指定治理文档，不改业务源码、测试断言、迁移、历史manifest或工作流。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、PERFORMANCE_OPEN及V4 execution_authorized=false保持。必要同SHA CI及原电脑最终同步通过后停止，交ChatGPT独立审阅，不自动开始下一阶段。

<a id="dec-20261201-biz-perf-factor-02-001"></a>

## DEC-20261201-BIZ-PERF-FACTOR-02-001：独立测量器接续与资源准入延期

- 负责人已认可FACTOR-01独立审阅PASS，本轮唯一任务FACTOR-02；业务实现固定4f78d020。仅按明确资源/时间预算授权隔离合成数据九臂baseline，不继承旧R6/W05/C2授权，不开发业务算法或Native平台。
- 采用显式FACTOR-02模式及专用小范围观测/监督helper；旧biz03、first-token、冻结源码和V4 manifest保持。执行进程不DROP，独立监督在联合身份、执行域退出、连接/事务及发布确认后才允许精确UUID清理；失败、未知状态一律保留并停止，不补跑。
- 实际预检Docker desktop-linux引擎不可达，F02_DOCKER_UNAVAILABLE，RESOURCE_DEFERRED；0资源/0根/0臂，无wave.json，8小时预算未启动。不自行启动Docker以免复活既有资源；强制指标未知时不降低门禁试跑。M1–M5代码及169项本机定向回归完成，完整Linux/PG17/Ruff须查新提交同SHA CI；旧基准成功不能归属新版本。
- 简洁[基线摘要](docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)保留当前事实和恢复条件；原始预检LOCAL_ONLY，不能冒称跨电脑恢复或实测热点。下一步仍CP-D资源接线至CP-H九臂/分析，不自动启动FACTOR-03，不预选优化；性能PERFORMANCE_OPEN及全部原安全门禁不变。


<a id="dec-20261201-biz-perf-factor-02-resume-001"></a>

## DEC-20261201-BIZ-PERF-FACTOR-02-RESUME-001：资源恢复、首臂准入中止与整改待审

- 负责人已独立审阅e303f913主要源码/工程结果并授权恢复FACTOR-02 CP-D至CP-H；不是M1–M5重新开发。代码e303f913与业务4f78d020保持，四条同SHA CI成功，8499 passed/1既有skip、90.04%；首次Worker断言失败仍UNCONFIRMED。
- 重新核验Docker Linux/WSL2、内存/CPU及VHDX/主证据/独立备用卷，宿主预检通过；随后正常创建本轮独占PG17.12、数据卷和首臂App，核实物理marker/system_identifier、2CPU/3GiB和2CPU/4GiB、无额外swap及网络/挂载边界。原容器和卷未启动、删除或重置。
- 波次3d368d02-ee6a-40cc-92e5-e3d9d3b62e09已开始；首臂0791f91c-59e5-47c3-8ab5-1d24b9dcd324实时初始准入为UNCONFIRMED/F02_INITIAL_ADMISSION_FAILED，整波随即封闭。消费1次准入尝试，业务根任务0、业务库0、有效样本0；App已退出1/PID0，PG/控制库/卷及原8小时预算文件保留。禁止补跑、继续后八臂或重置时钟；无性能基线/中位数/TOP5。
- 原始精确拒绝点因通用异常处理而UNKNOWN。只读排查另观察到旧磁盘sample的VHDX身份变化错误；size/mtime随活动文件变化而被整体比较，后续单次带stat采样未复现，不能将该诊断冒充最初拒绝的确定首因。另记录begin-wave输出wave_started未更新的缺陷，以实际wave.json记录预算。
- 依负责人RESUME第7节，先保留证据并交ChatGPT审阅最小整改：FACTOR-02专用宿主采样适配、初始拒绝安全错误证据、波次状态字段及对应回归。未改源码、旧R6、manifest、业务或断言，不关闭监督，不运行完整CI。当前仅四份治理文件更新待审；后续整改和任何恢复/预算安排另依审阅授权。
- 当前PARTIAL/CP-D/STOPPED_FOR_REVIEW；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false及PERFORMANCE_OPEN保持，不进入FACTOR-03。

<a id="dec-20261201-biz-perf-factor-02-cpd-fix-01"></a>

## DEC-20261201-BIZ-PERF-FACTOR-02-CPD-FIX-01：限定采样整改与失败关闭证据接续

- 负责人明确批准CP-D三项工程整改；唯一任务仍BIZ-PERF-FACTOR-02，业务基准4f78d020、整改起点e303f913。仅指定三份测量/监督/离线测试及四份治理文件，保留RESUME既有差异；正常提交推送master并核对最终SHA四条CI，完成即交ChatGPT独立审阅，不重新开发M1–M5或进入FACTOR-03。
- 取舍：仅FACTOR-02区分活动VHDX稳定身份与动态指标；只读持有文件、独立核对路径/文件/物理卷并夹持实际分配读取。有限窗口内增长取最大、余量取最小，缩减或未知失败关闭，原新鲜度和全部预算不变；旧R6/冻结pin/manifest不修改。离线已确认旧整体mtime/size比较的设计缺陷，不将后续只读诊断或回归复现归为原首次准入的已证实首因，原始精确原因仍UNCONFIRMED。
- 失败关闭：固定阶段/安全错误码及类别，不输出异常消息或秘密；claim、观察器构造、首份采样和lease写入均纳入初始保护。撤销lease、封闭波次及回执保存分别尝试，存储失败不跳过其他保护，无法确认的保护明确UNCONFIRMED；保留资源并拒绝后续臂。波次持久化事实与回执分开，已有/封闭/不确定写入路径不覆盖，不重建时钟。
- 验证：固定e303f91参考函数RED 28 failed/2 passed，当前FACTOR-02 150 passed；旧R6/历史/治理扩大闭包748 passed/1既有Windows CRLF/LF精确字节失败，原件/断言未改，20项LF合同独立核对通过。最终Linux完整回归、PG17及Ruff须按本次实际提交CI验收，不将旧SHA绿灯归属新版本，不安装宿主新依赖或创建验证容器，不靠重复重跑消除Worker偶发风险。
- 现场与授权：旧波次3d368d02-ee6a-40cc-92e5-e3d9d3b62e09保持封闭，已消费1次准入尝试、0业务执行、0有效样本；原wave/blocked/claim/lease及失败回执、App/PG/独占卷保留，预算不重置。本次新增Docker资源0、业务根任务0；新波次尚未授权，原始证据仍LOCAL_ONLY，性能基线NOT_MEASURED。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false及PERFORMANCE_OPEN保持。


<a id="dec-20261202-biz-perf-factor-02-ci-stability-01"></a>

## DEC-20261202-BIZ-PERF-FACTOR-02-CI-STABILITY-01：离线监督器测试准备时钟分离与有限安全断言诊断

- 负责人批准本轮限定测试整改；唯一主任务仍BIZ-PERF-FACTOR-02 / CP-D / CPD-FIX-01 / CI_HOLD，基准d75cad55、业务4f78d020。原测量器三项整改、历史监督器/R6/PG17/Worker实现、manifest、阈值及工作流不变。
- 已验证历史：d75cad55三条辅助CI成功，Main 46644659354 attempt 1为8550 passed/1 failed/1原有skip；原PG17节点失败，随后5次定向调用通过且REVIEW_PASS。负责人仅授权一次完整attempt 2，结果8549 passed/2 failed/1原有skip、90.04%；PG17/Worker/FACTOR-02 150项通过，新增离线监督器native_exit/setup_hang失败，后续工程未执行、聚合FAIL。原Run不执行attempt 3，不将历史偶发问题宣称修复。
- 因果边界：目录准备、prefix持久化、fsync注入消耗启动预算，原测试6/6在MOCK_CHILD_REAPED断言失败，监督器正确MOCK_START_TIMEOUT且未启动子进程。证明原测试将启动前保护与启动后回收合同混淆；并不证明原CI精确失败原因，PG17、Worker、两项原CI失败及首次测量准入原因均保持UNCONFIRMED。
- 取舍：仅测试在准备阶段冻结时钟，before_start恢复真实单调时间，启动/执行阶段原250ms预算和清理有界等待保持；启动前拒绝与启动后故障分别验证，保留真实固定模拟子进程、14场景、原回收/首因/prefix/授权断言。相同注入6 GREEN；本机监督器111、合同/导入隔离/parity 197、安全插件/脱敏155、FACTOR-02 150项通过。治理/历史合同、全仓Ruff及diff检查通过；新SHA完整CI仍按实际结果验收。
- 安全诊断复用既有机制，仅对固定审阅文件Blob、函数、14合法参数节点和七断言位置扩展标签；未知身份/位置/异常返回UNKNOWN，原observer白名单、JUnit脱敏、测试结果/选择/覆盖率不变，不输出异常消息或局部变量。
- 资源及交付：负责人另批1个无网络App供15分钟总执行预算回归，无PG/新卷，不启动旧容器；旧波次3d368d02-ee6a-40cc-92e5-e3d9d3b62e09、原8小时预算、原失败资源、已停止诊断资源、证据/stash/backup ref保留，业务根0，新波次未授权，LOCAL_ONLY及NOT_MEASURED不变。有效整改通过必要回归后正常提交推送master，新SHA仅一次既有四条CI；任一失败保留证据并停止，交独立审阅，不自动开始性能负载或FACTOR-03。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持。

<a id="dec-20261202-biz-perf-factor-02-resume-02"></a>

## DEC-20261202-BIZ-PERF-FACTOR-02-RESUME-02：工程审阅通过、新波次授权与历史现场差异待确认

- 正式审阅：CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，CI_HOLD解除；工程1f75b680五条同SHA首次CI成功，8686 passed/0 failed/1既有skip、90.04%，业务4f78d020不变。不回填旧失败根因，不重复旧SHA完整CI。
- 负责人已批准一个独立新波次、1PG/1卷/最多9个串行App及独立8小时预算，沿原规模、监督和失败停止合同完成CP-D至CP-H；不逐臂重复请示，不实施优化或进入FACTOR-03。
- 实际只读宿主预检通过，Docker Linux/WSL2、内存/CPU、活动VHDX、主/独立备用证据卷满足启动阈值；普通preflight未创建wave.json。历史精确ID核对发现原失败App、两个PG17诊断容器和CI-STABILITY容器已不在当前daemon，原PG已Exit255，原因待负责人说明。原PG/两卷、镜像、六项关键原证据哈希、stash/backup ref仍保留，不把当前资源缺失误记为本轮删除。
- 取舍：原现场保护证据不完整时停于CP-D，不启动新波次或消费新预算。新增资源0、根任务0、三规模各0/3，基线NOT_MEASURED；LOCAL_ONLY原始证据保存本次检查和差异。历史波次仍封闭，原预算不重置，未知原因不自动重建或补跑。治理仅登记真实结果，最新提交结果独立核验。
- 安全：S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；不访问生产/TuShare，不修改测量/业务/阈值或停止删除既有资源。下一步先核实现场差异及恢复条件，交ChatGPT独立审阅。


<a id="dec-20261202-biz-perf-factor-02-resume-02-admission-stop"></a>

## DEC-20261202-BIZ-PERF-FACTOR-02-RESUME-02-ADMISSION-STOP：负责人现场说明及新波次初始准入失败封闭

- 负责人确认此前主动清理或停止过历史容器，批准按现有现场继续；不再等待原现场说明。现存原PG/两卷、六份原证据哈希、stash及backup ref保留；缺失旧容器不记作全部保留，本轮不重建或操作旧资源。
- 重新只读宿主预检通过；测量工程固定1f75b680、业务4f78d020，独立只读干净副本无.env，无业务/测量器/阈值/工作流修改。003d5dbd治理基准四条同SHA首次CI成功，8686 passed/0 failed/1原有skip、90.04%；不将该结果冒充后续治理提交或业务性能验收。
- 只创建唯一新波次0de53cb4-d078-4346-843d-221413e2d179，begin-wave真实返回true，独立8小时原始时钟持久化；新建1PG/1App/1卷。首臂632355e4-c2e3-4f9d-b833-69cdd066ee04初始采样在CONTAINER_RESOURCES失败，ValueError/F02_DOCKER_UNAVAILABLE，精确子命令及根因UNCONFIRMED，不归因到旧故障。
- 撤销lease、封闭波次及失败证据持久化已确认，未签发ADMITTED lease，约35.359秒后封闭；App Exit1/PID0/未OOM，PG和卷保留，不DROP。没有业务数据库创建或根任务，三规模0/3、有效样本0，基线/中位数/TOP5 NOT_MEASURED，原始证据LOCAL_ONLY。
- 取舍：按首次失败即停止合同，不补跑、不创建第二波、不重置新旧预算、不修改工具以继续。集中提交四份治理事实，必要合同及新SHA既有CI路由独立核验，交ChatGPT决定下一步有界诊断；不进入FACTOR-03。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false及PERFORMANCE_OPEN保持。


<a id="dec-20261202-biz-perf-factor-02-resume-03-diag-01"></a>

## DEC-20261202-BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01：历史Docker故障未确认与安全诊断补强

- 负责人限定只读诊断及最小监督器/离线测试整改，主任务仍FACTOR-02/CP-D。起点a12182a四条首次CI成功、8686 passed/0 failed/1既有skip、90.04%，仅为该SHA工程结果。本轮不改业务、测量逻辑、阈值、旧R6、manifest或工作流。
- 2026-12-02 01:28:30–01:30:00 UTC历史事件可见App/PG cgroup命令Exit0，随后App Exit1；PG仍运行。没有原Docker stderr或完整事件证明，空daemon事件及当前状态不替代当时因果证据，具体失败命令/根因ROOT_CAUSE_UNCONFIRMED。不执行原命令采样、exec、宿主日志读取或资源变更。
- 取舍：仅Docker封装增加固定操作/目标角色、阶段、返回码、时间、字节数和stderr哈希/白名单分类；拒绝原文及任意异常消息外泄，未知为null或OTHER。超时/OS错误用安全原生异常重新抛出，原失败语义/截止/失败关闭保持；诊断自身故障不开放准入，后续清理错误不覆盖首次诊断。
- 回归RED 25 failed/1 passed，GREEN 179 passed（原150项保留、新增29项）。旧R6/治理冻结及最终同SHA工程验证独立登记，CI未执行前不标成功；不为测试新建容器或安装依赖。正常提交推送master，一次既有CI，失败即停止不重跑。
- 原波次0de53cb4及更早3d368d02不恢复、预算不重置，1次准入/0业务执行/0有效样本事实不变。原资源和证据、stash/backup ref保留；新材料仅指定S盘仓库外LOCAL_ONLY，性能NOT_MEASURED。完成即独立审阅，新波次另需明确授权；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持。


<a id="dec-20261202-biz-perf-factor-02-resume-03-diag-02"></a>

## DEC-20261202-BIZ-PERF-FACTOR-02-RESUME-03-DIAG-02：保守Daemon分类与真实清理失败分支回归

- DIAG-01工程接续：223f9c4394fd5ecd517d8b33dbb7ab9c0866395b四条首次CI成功（Main 46807580924、A4-1 46807580937、Publication 46807581023、A4-2 46807581068），8715 passed/0 failed/1原有skip、90.04%，FACTOR-02 179 passed。状态接续为DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW，不将旧CI归属本轮新SHA，不宣称原Docker故障已修复。
- 负责人独立代码审阅指出两处有限缺口，批准DIAG-02：泛化connection refused/error during connect不能区分容器内服务与Daemon；原二次失败测试未进入EXIT_REQUIRES_VERIFICATION清理分支。仅改现有监督器分类、离线测试及指定五份治理文件，不扩展业务/测量/阈值/旧R6/manifest/工作流。
- 取舍：仅明确Docker daemon短语归DAEMON_UNAVAILABLE，PostgreSQL/内部服务/来源不明连接错误归OTHER；不新增推测规则。保留原错误码、返回内容及失败关闭。8项分类正反例RED 4 failed/4 passed；真实清理分支新增1项基准即通过，证明覆盖补全而非伪称生产缺陷；合并RED 4 failed/5 passed，GREEN 188 passed，原179项不删、不跳过、不弱化。
- 新测试通过原ResourceGuard初始门禁，用Mock观察出口记录第一次Docker资源采样失败并注入退出验证，再由真实monitor_arm先撤销lease、调用cleanup并捕获第二次模拟Docker错误，持久化UNCONFIRMED/RETAINED及有序诊断到两份结果。该注入仅为分支覆盖，不改变生产观察循环失败粘滞，不代表失败可恢复成功；无真实Docker/数据库操作。
- 本轮新SHA/CI及完整工程结果由实际执行回执核验，当前不预填新CI通过，最终独立审阅PENDING。正常提交推送master，首次必需CI失败则保留证据并停止；本机无Ruff时不安装依赖，以既有同SHA Actions Ruff记录实际结果。证据和临时材料仅指定S盘仓库外LOCAL_ONLY。
- 原波次与预算保持封闭，原App/运行PG/独占卷、证据/stash/backup ref保留，不exec、不重试历史失败命令、不新增/启动/停止/删除资源。ROOT_CAUSE UNCONFIRMED、PERFORMANCE_BASELINE NOT_MEASURED、业务根0、有效样本0/9；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false及PERFORMANCE_OPEN保持。完成即停止，独立审阅后再制定恢复方案，新性能波次另需明确授权，不进入FACTOR-03。


<a id="dec-20261202-biz-perf-factor-02-live-preflight-03"></a>

## DEC-20261202-BIZ-PERF-FACTOR-02-LIVE-PREFLIGHT-03：临时元数据简化与真实Docker命令失败停止

- 负责人通过LIVE-PREFLIGHT-03明确：默认镜像User/WorkingDir等辅助元数据不得阻塞固定镜像身份，实际容器数字非root、资源、隔离及卷数量门禁不变；临时脚本与D0独立600秒、一次完整执行，最多两次仅限非安全解析修正。新1App/1PG/1卷仍须D0通过后另行明确批准，正式性能实验未授权。
- 已审阅工程f4baf2ad：DIAG-01/02 REVIEW_PASS、诊断整改CLOSED，同SHA四条首次CI成功、8724 passed/0 failed/1既有skip、90.03%，FACTOR-02 188 passed及Actions Ruff通过。只记录原SHA事实，不归属本次治理提交，不重跑旧CI。
- 仓库外V3保留原生JSON、固定ID/OS/架构、逐项持久化及摘要校验；辅助字段有限分类，声明卷风险不能忽略，实际非root仍待容器验证。原16项测试仅按新契约调整T05/T14，增加8项，标准库24 passed，无真实Docker或新依赖。原Go模板及V2 User拒绝保持原证据，不能归因正式采样器。
- 唯一完整D0的首个Docker命令version真实返回1（2026-12-02 20:55:33 +08:00），ValueError/F02_DOCKER_UNAVAILABLE、172ms、stderr_class OTHER；安全字节数/哈希已保存，具体原因UNCONFIRMED。按真实命令失败停止规则不重试、不使用临时修正许可继续，无新资源、D1—D4或新预算；当前宿主及Docker身份/容量均未完整确认，不以旧成功观测拼接准入。
- 取舍：集中同步四份治理文档，原始材料仅S盘LOCAL_ONLY；正式源码、业务、旧R6、manifest、阈值、工作流不改。0de53cb4索引11项及前两轮67份D0材料原字节/mtime/hash、stash/backup ref保留，旧波次不恢复、预算不重置。本轮无Docker资源变更，当前旧资源运行状态仍UNCONFIRMED。
- 下一步交独立审阅真实失败安全证据及恢复D0的范围，不自行改宿主或正式源码，不为定位反复发起辅助工具工程。新资源、独立备用卷、正式collect/Lease时序及新性能波次须分别满足其准入/授权。BUSINESS_ROOT_RUNS=0、有效样本0/9、基线NOT_MEASURED；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false及PERFORMANCE_OPEN保持。


<a id="dec-20261202-biz-perf-factor-02-ci-stability-02"></a>

## DEC-20261202-BIZ-PERF-FACTOR-02-CI-STABILITY-02：隔离Worker测试共享等待与Docker恢复阻塞

- 92ca2d2首次Main 46886799961失败，8723 passed/1 failed/1既有skip、90.04%；另三条辅助CI成功。Worker节点AssertionError缺少精确断言位置，历史失败保持原结论，不将新验证覆盖旧失败。
- 确定性注入证明旧测试全局time.sleep替换可使Git POSIX等待或其他模块等待插入额外backoff；配置访问未隔离亦可独立失败。确认测试隔离缺陷，不确认历史CI唯一根因，不认定生产缺陷或真实数据库泄漏。scheduler_setting读取缓存配置，不直接查库。
- 取舍：仅改原Worker测试模块，隔离Worker局部time引用、source/config/session依赖；保留精确顺序及真实重连路径，补足退避参数/次数、异常类型、心跳join及上下文恢复。标准库函数体诊断RED 3失败/GREEN 3通过，不冒充正式工程测试；本机依赖不足不安装，正式pytest/Ruff由新SHA既有Actions验证。四份文档和本轮任务书集中接续，新CI未执行前不预填通过，任一失败停止且不重跑。
- Docker一次有界核验确认29.1.3客户端、desktop-linux及ENGINE_PIPE_NOT_FOUND，Server不可达；只读客户端context返回0，未做引擎资源采样或D0重试，不改宿主配置。D0阻塞，D1—D4未执行，新资源0且本轮资源创建尚未授权。当前端点事实不回溯归因历史性能准入失败。
- DIAG-01/02独立审阅通过及V3离线24项结果保持；两次封闭波次、预算、原始材料、stash/backup ref不变。旧容器当前完整状态因引擎不可达未确认，不能宣称已逐项验收保留。证据LOCAL_ONLY；正式性能基线NOT_MEASURED、业务根0、有效样本0/9。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持；交独立审阅，不进入FACTOR-03。


<a id="dec-20261203-biz-perf-factor-02-resume-05"></a>

## DEC-20261203-BIZ-PERF-FACTOR-02-RESUME-05：接受Worker验收与一次环境恢复失败停止

- 负责人独立接受CI-STABILITY-02 REVIEW_PASS/Worker CLOSED：498a442四条首次CI成功，8734 passed/0 failed/1既有skip、90.04%，Worker40/FACTOR-02 188/治理97/历史PG17四项通过。只记该SHA结果，历史Worker唯一根因仍UNCONFIRMED，不重开已闭合整改或重跑旧CI。
- E0确认前端存在而backend未观察到、WSL2 docker-desktop运行、Context/端点正确且无环境覆盖、Linux管道不存在。服务Stopped不单独归因，内部根因UNCONFIRMED；不读未经批准的宿主日志或更改配置。
- 负责人明确批准一次正常Desktop重启并知晓历史PG/其他任务可能中断。执行器错误采用125秒外层上限，CLI设120秒但实际128.187秒退出，超批准窗口8.187秒；记录TIMEOUT/返回码null及RECOVERY_WINDOW_EXCEEDED，不伪称限时通过。只一次重启和一次E2，后者仍ENGINE_PIPE_NOT_FOUND；未继续info/ps或资源采样，后台是否仍启动及原容器当前状态未确认。
- 取舍：按环境不可达分支停止Docker后续，不扩大重启、WSL/服务/配置权限，不继续编写诊断平台。原V3/claim及五个保护源码身份保持，必要HEAD/路径接续副本24项原离线测试通过；实际D0及600秒预算未启动，新资源0且创建尚未授权，D1—D4/1200秒预算未启动。集中登记四份治理事实，正常提交推送后的新SHA自动CI独立验收；失败即保存证据停止、不重跑。
- 两个封闭波次、原8小时预算、原始失败证据、stash/backup ref不改；原Docker资源重启影响不可确认，不能宣称逐项保留验收。证据LOCAL_ONLY，正式备用卷/完整collect/现场准入仍未验证，业务根0、样本0/9、性能NOT_MEASURED。下一步负责人界面确认状态或另批限定日志/恢复诊断，恢复后再按新HEAD有界接续；新资源及新性能波次分别审批。不进入FACTOR-03，S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持。


<a id="dec-20261203-biz-perf-factor-02-resume-06"></a>

## DEC-20261203-BIZ-PERF-FACTOR-02-RESUME-06：D0通过、独立资源获准及正式top真实失败停止

- 接受b5e20d5四条同SHA首次CI SUCCESS（Main46932825130、A4-146932825136、A4-246932825169、Publication46932825177），8734 passed/0 failed/1原有skip、90.04%；仅为该SHA结果。CI-STABILITY-02 REVIEW_PASS/Worker CLOSED不重开，测量内容f4baf2ad、业务4f78d020及五个保护源码身份保持。
- RESUME-05授权120秒、实际128.187秒、超8.187秒的P1执行治理FAIL保持原历史；ChatGPT随后独立确认Docker恢复，不回填旧E2。此次不重启/修改宿主或正式源码，原V3函数体不变，HEAD接续副本24项原离线测试通过；唯一D0 PASS/6.562秒，Docker29.1.3/Linux/12CPU/15.45GiB、宿主可用16.01GiB、卷余量403.53GiB。旧三容器/两卷身份和退出状态复核通过。
- 负责人另行明确批准本轮1App/1PG17/1独占卷、1200秒含安全退出、无额外swap/新镜像/新网络；诊断UUID cee69bd6-d973-4cf3-bc77-a535e9790cfc。D1真实非root及隔离通过，仅合成控制库；实际复用正式docker()/quantity()/parse_cgroup()，不签发ADMITTED或调用正式业务入口。
- 当前正式top_rss调用返回1/156ms/F02_DOCKER_UNAVAILABLE/OTHER，stderr65字节及安全SHA256保留，未记录原文或秘密。失败来自并行资源监督；已在途stats返回成功后，主序列因失败标记停止。D2 PARTIAL、D3首轮未完成、D4 NOT_MEASURED；不重试、替换参数或修改源码以继续，不将子命令成功拼成完整collect。具体原因及历史首因仍UNCONFIRMED，不认定故障已修复。
- 取舍：仅安全退出本轮新增且身份匹配App→PG，均Exit0/PID0/无OOM/RestartCount0；容器、卷及证据保留。正常工作截止1000秒、至少200秒退出预留；执行器含退出9.063秒、最终资源证据99.875秒内完成，VHDX两种增长均0字节，未超预算。RSS无法取得即停止，完整资源门禁仍未验收。1280份历史材料及原波次11项索引不变，原stash/backup ref和旧波次/预算保留。
- 集中同步四份文档，原始材料仅指定S盘仓库外LOCAL_ONLY；新治理SHA按自动CI实际结果独立验收。下一步交独立审阅top兼容与安全细分类最小方案，正式源码变更/再次诊断/新性能波次各按对应范围授权；正式备用物理卷、完整collect/时序/Lease和业务证据准入未验证。业务根0、样本0/9、基线NOT_MEASURED、S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false及PERFORMANCE_OPEN保持，不进入FACTOR-03。


<a id="dec-20261203-biz-perf-factor-02-rss-compat-01"></a>

## DEC-20261203-BIZ-PERF-FACTOR-02-RSS-COMPAT-01：PID列缺失实证与最小RSS兼容修复

- 负责人RSS-COMPAT-01接续RESUME-06 PARTIAL_WITH_HOLD，主任务仍FACTOR-02/CP-D。c8593213四条首次CI成功、8734 passed/1原有skip/90.04%仅属原SHA；旧失败/旧审阅语境保留，不把当前故障归为历史两波次首因。
- 正式补记RESUME-06宿主预装pytest及nodeids/stepwise忽略缓存更新偏差，未安装新依赖、未修改生产源码。本轮宿主仅Git/Docker/标准库和必要只读资源，正式pytest/Ruff交获准Docker或Actions；缓存大小/mtime/hash保护，不删除或重构，不因Git CLEAN掩盖忽略文件写入。
- 负责人明确批准A及条件式B：A新1App无卷/网络、2CPU/4GiB、300秒至少90秒退出；B仅A通过+新修复SHA四条CI成功+新鲜准入后新1App/1PG/1卷、1200秒至少180秒退出，各自UUID/预算；均保留资源，不复用旧资源/时钟，不授权业务或8小时性能波次。
- A实证UUID c399f861-5fad-4cc7-a8d9-4f67f35a9f10，旧top -eo rss返回1/172ms/65字节及同RESUME-06摘要；仅内存精确白名单提取Docker缺少PID列拒绝。候选top -o pid,rss成功156ms，3进程RSS45973504 bytes，父4线程不重复，/proc辅助覆盖及KiB转bytes通过。只2次top、5.703秒、VHDX两种增长0、App Exit0/PID0/无OOM，容器保留。
- 取舍：唯一实测命令、严格PID/RSS表头/列数/整数/唯一PID/正总量；诊断保持top_rss和固定TOP_INVALID_FORMAT，其他未知OTHER，无兼容自动重试/旧值/替代内存来源。只改监督器和原离线测试，原188项保留；标准库RED 0/6通过、GREEN6/6，不冒充正式pytest。ResourceGuard、2.75GiB、90%规则、5秒单命令/10秒共享及Lease等待、旧R6/manifest/业务/工作流均不改。
- 新提交正式工程CI待实际验收，B当前未执行，不提前写PASS。后续条件满足才进行最多3轮D2/D3和两种D4拒绝验证，任一正常失败即退出保留、不补轮。当前FULL_COLLECT_VERIFIED=NO、独立备用物理卷NOT_VERIFIED、LIVE_ADMISSION未验证，原波次/预算/证据/stash/backup保持，LOCAL_ONLY、业务根0、样本0/9、基线NOT_MEASURED。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false及PERFORMANCE_OPEN保持，完成即交独立审阅，不进入FACTOR-03。


### RSS-COMPAT-01 CI结果补记（2026-12-03，工作区待独立审阅）

- afe15cf81b446d1fc0e23ae45ab4533d79d42be2首次四CI为3 SUCCESS/1 FAILURE：Main47061952107失败，A4-147061952024、A4-247061952101、Publication47061952065成功。8784 passed/1 failed/1原有skip、90.04%；FACTOR-02 239、Worker40、治理97全通过。唯一失败为PG17 `test_actual_pg17_catalog_digests_and_fresh_cached_plans_are_stable`，不是旧conditional-table节点，安全错误工件无匹配身份，精确原因UNCONFIRMED。
- 按失败停止边界，B尚未执行、资源/claim/预算均0，不本地复现、不自动修复历史实现、不重跑或额外触发CI。后续Ruff/构建/前端等NOT_RUN、聚合FAIL，不能宣称完整工程通过。仅在工作区集中补记实际CI_HOLD供独立审阅，不制造另一CI提交。A已安全退出、原波次/资源/证据及预算保留，性能NOT_MEASURED、根0、有效样本0/9。
- 工具输出一次显示短期签名工件下载链接的偏差单列；未保存于仓库或证据文件，后续仅ID/hash/安全摘要。宿主pytest/Ruff未运行、忽略缓存不重构；最终保全结果见本轮LOCAL_ONLY回执。S3/S4、W05、C2、V4及PERFORMANCE_OPEN门禁保持。


<a id="dec-20261203-biz-perf-factor-02-ci-stability-03"></a>

## DEC-20261203-BIZ-PERF-FACTOR-02-CI-STABILITY-03：保留原CI失败与资源准入停止

- 负责人接受RSS源码及239项/Worker40项结果，批准仅对actual_pg17稳定性节点定位/最小整改，不改RSS、资源门槛、历史协议或业务实现。原afe15cf8 Main47061952107 attempt 1 FAILURE及另三条SUCCESS保持；原节点阶段/断言/精确根因UNCONFIRMED，不将8.104秒或其他节点异常归因于它。
- 负责人另批本轮独立1App/1PG17/1卷及1800秒含退出预算，并将未使用B授权条件式延续至新SHA；B仍以实际整改、新SHA四CI成功、RSS不变、新鲜D0为前提，两个阶段独立且不并行，不启动性能波次。
- 实际资源创建前宿主可用5525151744 bytes（5.15GiB）低于10GiB，故不创建资源或启动资源预算；Docker可达、镜像匹配、六停止容器及九卷保留。取舍：保持RESOURCE_DEFERRED/CI_HOLD，不降低门槛、清理旧资源、在宿主运行测试或制造无修复提交。当前资源不足不解释历史失败。
- 五份已审阅文档差异逐字节保护后追加本轮接续，正式代码/测试未改，PG17实际调用0。旧RSS回执写入被策略拒绝，当前无正常审批入口，未换工具重试。原证据LOCAL_ONLY、两波次/预算/lease、stash/backup ref不改；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN及业务根0/样本0/9保持。下一步恢复合格资源后在现有批准范围内核验接续，不自动扩大实验。


### CI-STABILITY-03接续资源复查（2026-12-03）

负责人要求沿未使用授权接续。本地HEAD、origin/master、GitHub master仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，当前仍只有治理接续差异。新鲜只读检查：宿主实际可用内存1784983552 bytes（约1.66GiB），未达10GiB；Docker Linux可达、12CPU/16589733888 bytes，六个历史容器均未运行、九卷仍在，VHDX身份不变。上述是本次复查，上文5.15GiB为前一次观察。保持RESOURCE_DEFERRED/CI_HOLD；PG17复现及B均未启动，资源claim不存在、原1800秒预算未启动，新资源/测试/提交/推送均0。不降低门槛、不重建准备工具或重启历史容器；待宿主可用内存实际达到10GiB后，在既有授权范围内复核接续。原PG17根因仍UNCONFIRMED，性能NOT_MEASURED。


<a id="dec-20261204-biz-perf-factor-02-ci-stability-03-not-reproduced"></a>

## DEC-20261204-BIZ-PERF-FACTOR-02-CI-STABILITY-03-NOT-REPRODUCED：保留未复现历史失败并停止强行整改

- 宿主可用12.90GiB后沿负责人批准范围启动唯一独立PG17复现资源；原节点1次与四项模块全部通过，共5次真实调用，原目标执行2次。统计/计划/模式/结果及原负例保持，未取得原CI具体阶段或根因；NOT_REPRODUCED / HISTORICAL_ROOT_CAUSE_UNCONFIRMED，不将观察到的默认autoanalyze变化、正确fallback或本地pytest捕获兼容现象归为历史首因。
- 取舍：执行任务书第12.4/17节无可证实缺陷时不强改测试、不制造提交的分支。源码/测试/协议/pin/RSS/阈值/工作流不变；旧Main失败与三辅助成功保留，不自动重跑。治理集中记录实际结果，待独立审阅决定同SHA一次工程复验或明确诊断补强，不提前启动B。
- 新1App/1PG/1卷总时钟1544.765秒，低于1800秒，退出剩余255.235秒；256监督样本、最大实际间隔6.406秒，VHDX两种增长0、无OOM/监督故障。App→PG均Exit0/PID0并保留，旧资源/证据/缓存/备份保护；本轮claim已消费，不重建或重置预算。先前两次收集调用失败及有限收集诊断、一次导入探针5秒超时均保留，不计为通过或性能样本。
- B条件式授权仅保留未执行资格，不因定向通过而代替新SHA四CI门禁；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN和性能NOT_MEASURED/业务根0/样本0/9保持。完成本轮回执后独立审阅，不进入FACTOR-03。


<a id="dec-20261204-ci-stability-04-evidence-hold"></a>

## DEC-20261204-CI-STABILITY-04：原始资源指标口径差异先审阅（未提交）

在afe15cf81b446d1fc0e23ae45ab4533d79d42be2上，原JUnit指定哈希和真实1+4项PG17通过记录匹配。复核发现旧回执所称cgroup峰值实际对应memory.current采样最大值，原始memory.peak记录更高但未超资源门槛。按CI-STABILITY-04 A1统计差异停止要求，保持EVIDENCE_INCONSISTENT/CI_HOLD，原始证据、旧回执及既有决策不改写；不把标签差异推导为历史PG17失败根因或资源超限。

本轮未触发原SHA完整重跑，保留Main attempt 1 FAILURE及三辅助SUCCESS；插件现有接口不提供整轮重跑，浏览器导航超时，未调用部分重跑替代。仅治理工作区补记，源码/测试、RSS及安全门禁不改，不产生无意义提交。原资源claim/波次保持封闭，B未准入，预算不重置；旧RSS回执的策略拒绝仍保留，未换工具重试。下一步独立审阅确认指标口径及受支持的整轮复验入口；同SHA通过也不自动修改B原新SHA条件。性能仍NOT_MEASURED，不进入FACTOR-03。

见[本轮任务](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04.md)和[当前状态](PROJECT_STATUS.md#ci-stability-04-current)。


<a id="dec-20261204-ci-stability-04-resume-01-reporting-correction"></a>

## DEC-20261204-CI-STABILITY-04-RESUME-01：更正资源指标并解除报告口径阻塞（未提交）

ChatGPT已独立审阅原始资源及JUnit，本轮只读复核一致。总记录256，App/PG有效采样255/256、OOM均0。App sampled_memory_current_max_bytes=292491264、recorded_memory_peak_max_bytes=294645760（差2154496）；PG分别137314304、140374016（差3059712）。旧max_cgroup对应memory.current采样最大值，不能当作完整生命周期峰值；memory.peak本次只表示原始记录读取到的内核高水位最大值。原始数据、旧回执及JUnit未改，两份JUnit仍1 passed/4 passed且哈希匹配；未重新测试PG17。

原CI-STABILITY-03第2.1/9/14节、负责人授权、claim及监督配置已核对：App/PG各2CPU、4GiB/3GiB，无额外swap，App RSS<2.75GiB、临时监督current<各90%内存；两类内存指标分别比较均未超限。1544.765/1800秒，退出剩255.235秒，配置预留200秒高于授权最低180秒；VHDX两类增长0、监督故障0，Exit0/PID0/Restart0/无OOM，资源保留。原A4未另外设置数值化最大相邻采样间隔，监督采样后等待5秒，实际最大间隔6.406秒；不将该等待误读为5秒硬间隔，也不改变原5秒Docker/10秒共享采样及Lease合同。

负责人依据ChatGPT独立审阅及原合同无超限的条件明确授权解除A1；本轮核验满足，A1_REPORTING_BLOCKER=RESOLVED。保留旧回执、原始数据、失败CI和历史决定，追加更正，不将报告缺陷当作原PG17失败根因。原一次完整Main复验授权未消费，当前只受执行渠道限制：gh不可用、连接器无整轮重跑、Chrome附加要求network policy；未更改客户端或权限，已给出官方Re-run all jobs手动交接。无真实代码修复则治理继续未提交，不造新SHA；同SHA成功也不自动替换B原新SHA四CI条件。原资源/预算/门禁保留，性能仍NOT_MEASURED，不启动B或FACTOR-03。

[当前状态](PROJECT_STATUS.md#ci-stability-04-resume-01-current) · [接续任务](docs/tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)。


## CI-STABILITY-04-RESUME-01完整复验授权消费补记

负责人已确认原Run47061952107官方Re-run all jobs一次；实际queued、SHA未变。原一次复验授权已消费，随后只查询该Run，API暂未确认attempt2前不伪报任务范围，禁止再次触发。A1已解除但工程CI_HOLD保持至实际结果及独立审阅；不修改B原准入条件。


## Main attempt2真实调度接续

GitHub已确认Run47061952107 / attempt2 / BASE_SHA / in_progress，四个主工程Job均为新ID，初始整轮任务集合匹配，最终结果待测。原一次完整授权已消费，不重复触发；此前queued/attempt1观察及手动等待记录只属历史。Job列表读取超时单独记录，不当作CI失败。A1已解除，原PG17根因UNCONFIRMED，B未开始，业务根0/样本0/9/性能NOT_MEASURED。


## attempt2当前接续检查点

原Main47061952107的attempt2及BASE_SHA已确认，工作流仍in_progress。负责人唯一一次完整重跑已消费授权，初始四主Job新ID匹配；当前Job列表/专属列表持续超时，单Job步骤为空或超时，因此pytest、原PG17节点、覆盖率、最终路由/聚合门禁均NOT_MEASURED。不能将旧queued快照当现状，也不把接口读取失败当CI测试失败。只接续同一Run/attempt2，不再次触发。A1已解除，历史根因UNCONFIRMED；治理未提交，B未启动/业务根0/样本0/9/性能NOT_MEASURED。


<a id="dec-20261204-factor02-governance-closeout-01"></a>

## DEC-20261204-FACTOR02-GOVERNANCE-CLOSEOUT-01：同SHA复验通过及RSS B准入准备

正式基准afe15cf81b446d1fc0e23ae45ab4533d79d42be2；Main47061952107 attempt2完整SUCCESS，实际8785 passed/0 failed/1原有skip、90.04%，原PG17目标8.050秒真实PASS、同模块4/4。同SHA的A4-1（Run47061952024）、A4-2（Run47061952101）及Publication（Run47061952065）均为原attempt1 SUCCESS；唯一完整Re-run授权已消费，本轮没有再触发CI。Ruff、Alembic current=heads=0058_data_publication、Compose、Worker/原子发布、前端及最终聚合实际PASS，无强制步骤跳过；可选实验SKIPPED仍如实保留。

原Main attempt1失败和历史资源/证据/回执不改写，历史PG17失败未在本地或当前CI复验中重现；HISTORICAL_ROOT_CAUSE=UNCONFIRMED，ROOT_CAUSE_CONFIRMED_FIXED=NO。A1_REPORTING_BLOCKER=RESOLVED，current/peak正式更正保留，无新PG17源码/测试修复。依负责人本轮治理任务确认RSS修复工程条件已满足；B仍NOT_STARTED，需要Git同步/CLEAN、源码身份与新鲜D0等原准入。业务根0/样本0/9/性能NOT_MEASURED，S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持。只治理、不提交推送、不建资源、不开始B或FACTOR-03，完成后交ChatGPT独立审阅。

本决策依据实际GitHub API、Main test步骤日志、脱敏JUnit及路由/Worker工件核验，非仅工作流绿色：8785 passed/0 failed/1原有skip、3755.58秒、覆盖率90.04%；原目标PASS8.050秒，完整路由及最终聚合PASS。Main capacity、A4-1 isolated-baseline、A4-2 laboratory/a42-acceptance-gate、Publication candidate-performance等实验Job跳过，不能转成容量/性能通过。

取舍：RSS代码工程条件按负责人最新任务已满足，解除此前工程CI_HOLD，不要求无证实缺陷的新源码修改或新SHA。历史失败根因仍未知，不宣称ROOT_CAUSE_FIXED。A1报告定义已更正且原资源合同无超限；原始current/peak记录、旧失败及旧决定不回写。

下一步仅登记BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE；仍需独审、正常治理发布/同步CLEAN、新鲜D0、当前身份、监督及退出前置。当前八份治理未提交，远端新clone尚不含本轮补记；不把本地文档齐备声称为云端发布完成。B资源和1200秒原预算不增加，历史资源/预算不复用。因本轮仅文档授权且B现场条件未验证，不启动B或正式性能。既有所有长期安全门禁继续保持。

[当前状态](PROJECT_STATUS.md#factor02-governance-closeout-current) · [当前入口](docs/tasks/README.md#factor02-governance-closeout-current) · [下一阶段任务入口](docs/tasks/BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md#rss-compat-01-b-phase-next)。


<a id="dec-20261204-rss-b-phase-publication"></a>

## DEC-20261204-RSS-B-PHASE-PUBLICATION：发布已独审治理并保留B准入边界

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / GOVERNANCE_PUBLICATION_PENDING / B_NOT_STARTED / WAVE_CLOSED**。

2026-12-04负责人任务书确认：**GOVERNANCE-CLOSEOUT-01=REVIEW_PASS；CI-STABILITY-04=CLOSED；ENGINEERING_CI_HOLD=RELEASED**。八份治理文档8/8已独立审阅，历史内容保全；本次按授权准备正常提交和推送这八份文档，非治理源码、测试、依赖及安全阈值保持原身份。

发布前正式基准为 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2**。该SHA的Main47061952107 attempt2及三条辅助CI通过；8785 passed、0 failed、1原有skipped、90.04%仅属于该SHA。**新治理提交CI=PENDING，尚无新提交实际结果，不预填新SHA或将旧CI归属新SHA。** 历史attempt1失败保留，历史PG17根因UNCONFIRMED；RSS实际故障根因CONFIRMED、正式修复PASS。

下一执行步骤为本B阶段G1治理发布→G2新SHA四条工程CI→核对新SHA授权适用范围→新鲜D0→D1—D4→安全退出。原B_PLAN及历史准备副本原样保留；其“首次CI”旧门禁的接续依据为本轮负责人已审阅工程条件和新治理SHA实际CI，不改写原attempt1。新SHA如不在旧授权明确范围内，集中申请一次授权延续，资源数量及预算不增加。

**B=NOT_STARTED，D0—D4=NOT_MEASURED，B claim未创建、1200秒预算未启动。** D1前必须Git同步/CLEAN、新SHA必需CI通过、授权有效、新鲜D0通过及正式源码/固定镜像身份符合。仍限新1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷；无额外swap/新镜像/新网络/端口；总1200秒含创建及退出、至少200秒退出预留、最多3轮完整采样、单命令5秒/每轮共享10秒、原Lease等待10秒；失败停止、不替换、不补轮。原资源、证据、stash及backup ref保留。

**FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式性能准入与诊断兼容性分别验收；业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。本轮不开始正式性能波次或FACTOR-03。


<a id="dec-20261204-rss-b-phase-complete"></a>

## DEC-20261204-RSS-B-PHASE-COMPLETE：诊断通过与正式性能准入分开判定

日期：2026-12-04。八份已独审治理由6c7f3e2312992409d8842c3f8daed852206e9f78正式发布，同SHA四条自动CI attempt1均SUCCESS（Main47278310535、A4-1 Run47278310511、A4-2 Run47278310577、Publication47278310518）；全量8785 passed/0 failed/1原有skip、3936.76秒、90.04%。源码/测试/阈值不变，旧PG17失败和UNCONFIRMED根因保留。

负责人将B授权延续至该SHA；D0通过后，仅消费一次独立B claim 5c4ef05e-43c0-4409-bf40-c751c1076579，新1App+1PG17+1卷，D1—D4诊断通过，3轮共享10秒序列4.171/3.672/3.625秒，两项Lease拒绝真实通过、无ADMITTED。含最终资源证据130.781/1200秒，200秒退出预留未削减，VHDX两类增长0、无OOM/监督故障；新容器Exit0并保留，原8容器/10卷/证据及Git备份保全。

B_STAGE=PASS仅限诊断范围；OVERALL_RESULT=PARTIAL供独审：预算及资源创建前发生一次授权JSON编码读取错误，出现非敏感原始回溯输出；等义ASCII输入纠正、前后哈希保留，未重试任何失败Docker命令或重置预算，后续仅安全投影。另有本地准备/证据处理错误输出非敏感技术回溯或工具错误：包括差异核对、输入解码和证据处理的Python回溯及工具执行错误，均不涉及凭据或真实Docker stderr；完整处理事实见执行回执。不掩盖这些输出约束偏差。

FULL_COLLECT_VERIFIED=NO，独立备用物理卷NOT_VERIFIED；业务镜像白名单、业务数据库/执行者及完整Lease准入尚未覆盖，正式性能准入HOLD。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN，业务根0、样本0/9、性能NOT_MEASURED。原波次不重开；停止全量历史归档及Native开发的既有决定保持。

本轮B结果补记留工作区待独审，不制造第二个自引用CI提交；原始证据仍LOCAL_ONLY，不声称跨电脑完整归档。下一步由ChatGPT审阅并决定正式CP-D准入补齐方案，不自动开始性能实验或FACTOR-03。


<a id="dec-20261204-cpd-final-admission-01"></a>

## DEC-20261204-CPD-FINAL-ADMISSION-01：归档B诊断结果并核验正式业务静态准入

- 日期：2026-12-04。唯一主任务BIZ-PERF-FACTOR-02，当前子任务[BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01](docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-01.md)，CP-D HOLD。
- 原五份治理补记与B原回执补丁一致，正式归档；B诊断门禁PASS与输出偏差PARTIAL同时保留，原始证据LOCAL_ONLY。6c7f3e23四条成功CI及8785/0/1、90.04%不归属于本轮新提交。
- 负责人授权只读静态审查、独立候选物理卷一次小文件读写、必要离线检查器及正常提交推送。不得据此创建或启动Docker资源、数据库、ADMITTED Lease、正式collect或性能波次；旧波次、预算、资源和证据保留。
- 独立物理备用卷、正式镜像白名单、数据库/迁移、真实执行者及Lease/collect分别核验；任一缺失保持HOLD，不以诊断App替代业务App。冻结业务和两份正式测量源码保持原SHA256。
- 性能NOT_MEASURED、样本0/9、FACTOR-03 NOT_STARTED；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN。


<a id="dec-20261204-cpd-final-admission-hold"></a>

## DEC-20261204-CPD-FINAL-ADMISSION-02：保留正式准入HOLD，独立检查器不替代执行授权

- 当前主任务BIZ-PERF-FACTOR-02 / CPD-FINAL-ADMISSION-01；原五份治理补记已随d88e4504正常归档推送，B诊断PASS/整体PARTIAL与LOCAL_ONLY证据保留。
- 物理映射证明D为独立磁盘，65-byte有界读回通过；迁移链静态58 revisions/head0058，不连接现有PG或创建数据库。
- 配置传入的镜像ID校验不能替代正式启动白名单；现有最早Lease读取仅检查Harness/App/PG格式，真实路径的早期精确绑定仍缺证明。因本轮禁止改固定测量核心，不擅自扩权整改或宣称已具备准入。
- 独立检查器新增离线精确绑定及证据完整性拒绝，复用原ResourceGuard，无issuer/业务回调/资源创建；32项标准库测试通过。STATIC_CONDITIONS_MATCH不是READY_FOR_OWNER_AUTH，不认证外部JSON真实性。
- [七份审查报告](docs/acceptance/BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_01/CPD_FINAL_ADMISSION_REVIEW.md)记录缺口与最小后续建议；新代码CI在提交时PENDING，最终实际结果由回执绑定最终SHA，不将旧CI转归新版本。
- 最终CP-D HOLD，性能NOT_MEASURED、样本0/9、业务根0、FACTOR-03 NOT_STARTED；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN。停止交独立审阅，不开展正式测量。


## DEC-20261204-CPD-FINAL-ADMISSION-FIX-01：正式Lease早期绑定与候选镜像策略接续

负责人授权仅修复FACTOR-02正式安全准入实现，不授权业务算法修改或实际波次。已用旧main与数据库连接替身复核三个精确身份缺口，根因是早期读取仅校验格式，非历史Docker失败已确认根因；未观察到未经授权的真实执行。

采用宿主在App create后、start前独占生成的只读身份文件：完整容器ID来自独立创建事实，不能来自Lease；源码、证据及身份挂载分开，拒绝链接和可写别名。正式App在首次DB连接前检查HEAD/源码/控制实例预期与全部Lease绑定，续期不可改变身份或延长原硬截止。该信任模型防配置错配，不宣称防任意恶意宿主管理员。

镜像策略独立于调用方配置，当前固定候选运行合同接入正式监督器及App，默认没有正式批准，继续HOLD。原镜像默认User/Healthcheck缺省不等于容器可root运行或健康已验证；运行必须10001:10001及原隔离/资源边界，实际完整collect与物理PG核验不减少。原外部正式启动脚本待定位，最小适配合同及原8小时九臂清单先供审阅，不拿B诊断脚本或离线检查器替代真实编排。

当前来源采用明确v2固定合同；旧三源pin、历史Git blob、R1 manifest、R6与七份旧报告保留。54项标准库离线测试通过，当前新SHA工程CI仍PENDING_AT_COMMIT，最终实际结果归入执行回执。原174/54证据、stash/backup及10容器/11卷保留；D物理独立性只读复核，不新建目录、不运行collect、不签发真实ADMITTED、不消费或恢复任何旧波次。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false及PERFORMANCE_OPEN保持；样本0/9、业务根0，首次历史失败仍UNCONFIRMED。下一步仅独立审阅与后续明确授权。


## DEC-20261205-CPD-FINAL-ADMISSION-FIX-02：正式编排与运行批准分开

6a31756d的Main47362915554 attempt1失败如实保留（8837/2/1、90.04%，其余三条SUCCESS）。两个旧夹具未提供新版真实可信身份，在初始准入提前失败；本轮标准库原函数体RED/GREEN复核，只修夹具而不为生产缺身份增加默认值。根会话、create/claim/dispatch同步检查同一args.execution_expected，已创建根失效沿原取消合同保留，不声称读取消除全部并发撤销窗口。

负责人授权一次集中开发及正常master提交/CI，仍不授权真实资源或性能波次。新增专用最小宿主启动器，复用原监督器/ResourceGuard及九臂8小时预算，不增加监控/证据平台；每arm新Lease路径保留旧REVOKED证据，成功清理前核验同规模输入输出，失败封闭保留，不替换补轮。独立备用盘按实际Disk身份重验，不以不同盘符当作独立磁盘。Windows真实挂载/权限及10秒首次时序仍交下一轮CP-D真实验收。

镜像策略候选补齐实际运行合同，策略及新Wave批准门禁仍None；本地ID/架构与B诊断记录可核验，完整构建/依赖/远端manifest缺口不能推测补齐，形成负责人限定合成baseline风险决策申请。后续激活仍需受控源码变更、新身份及工程验收，不消费旧授权。

本轮73项标准库离线测试通过，当前最终SHA完整CI提交时PENDING，由回执绑定实际Run及结论，不追填自身SHA反复提交。v3当前身份与v1/v2历史分离；冻结业务、RSS、原阈值、旧波次/证据/容器/卷及Git备份保留。停止全量归档和Native开发的既有决定保持。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；业务根0、样本0/9、性能NOT_MEASURED。交独立审阅，不自动开始LIVE-BASELINE或FACTOR-03。


## DEC-20261205-CPD-FINAL-ADMISSION-FIX-03：绝对预算、证据成功和批准范围各自核实

2a19d956四条attempt1工程CI因两行Ruff E501失败的事实保留；8858/0/1与90.04%不是完整工程通过。独立审阅确认启动器三个离线可复现缺陷，本轮RED再现，限定修复而不扩展测量或准入框架。两行拆行保持整份运行合同测试AST；唯一Wave/arm绝对时间贯穿创建、monitor、撤销、退出和持久化，保留330秒退出空间，预算耗尽无法确认停止则明确人工接管，不重新追加完整预算。

最终COMPLETE必须主证据返回及读回均匹配；备用成功仍UNCONFIRMED，保留已完成九轮，不重跑、不重复清库或停止。失败回执及封闭证据也独立确认，不把调用persist视为已持久化。独立只读部署批准记录精确绑定路径、VHDX身份、资源、有效期和实际Harness；受控入口默认None，批准文件在激活提交后绑定最终SHA，不从调用方配置自建信任，不以路径绑定代替现场物理磁盘核验。普通配置、环境变量及仅Wave匹配不能授予运行资格。

89项标准库离线测试及两个旧节点函数体探针通过；当前提交工程CI为PENDING_AT_COMMIT，实际Run及最终结论归入回执。v4为新固定来源身份，v1/v2/v3与历史字节保留。原304份受保护证据、10停止容器/11卷、Git备份及缓存保留；业务、RSS、原资源阈值和Lease边界不变。仅更新下一正式波次申请草案，不激活策略/Wave/独立批准记录；历史镜像来源缺口仍须负责人限定风险决策。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；新资源0、业务根0、样本0/9、性能NOT_MEASURED。停止全量归档与Native开发的旧决定保持；不恢复旧Wave或进入FACTOR-03。


## DEC-20261205-CPD-FINAL-ADMISSION-FIX-04：目录所有权按调用取得，主备证据独立确认

3b69b5e0四条attempt1失败保留，8874/0/1及90.04%不是完整工程通过。独立审阅指出历史目录写入缺口，本轮实际Launcher/Host RED复核两次失败写入尝试，未实际污染历史；备用前置阻断也已实际复现，结论由SUSPECTED转CONFIRMED。

限定采用Host内本次调用的每目录排他创建事实及稳定身份，不从历史标记、配置布尔或单一prepare状态取得所有权。创建未知不登记、重入不继承、替换不写；所有Launcher持久化及监督器Lease/pending替换按本次所有权校验。主证据异常不先否定独立备用；备用必须自身全部准入通过，固定分类、UNCONFIRMED，不转成功、不重置绝对预算或重复清理。该机制防配置和现场身份错误，不宣称抵御任意恶意宿主管理员。

负责人仅另行批准一个最小隔离Ruff容器。Ruff0.16.4实际复现旧B023；首扫I001修正后同容器、原180秒预算内全目录无缓存PASS，总97.978秒、两类VHDX增长0，已退出保留，无新PG/卷/镜像/网络。标准库语法及行宽不冒充Ruff，宿主不装依赖、不运行第三方Ruff/pytest。新源码以v5固定合同接续，v1-v4原身份不改；同SHA完整工程CI提交时PENDING，结果归入回执，不额外提交追填。

原361份证据、10历史容器/11卷、缓存和Git备份保留；冻结业务、RSS、原资源阈值和Lease边界不变。只接续原正式波次申请草案，不批准镜像策略、Wave或运行。停止全量历史归档及Native开发的旧决定保持。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；业务根0、样本0/9、性能NOT_MEASURED，停止交独立审阅。


## DEC-20261205-CPD-FINAL-ADMISSION-FIX-05：复用已验证写入器，备用成功不冒充主证据封闭

83dd3a5的8891/0/1及90.04%与三个辅助CI成功保留；Main上游全部成功、聚合145553171013无步骤失败的精确原因UNCONFIRMED，不猜测、不重跑旧SHA、不改CI或聚合验证器。本轮有必要源码整改，通过新提交的一次正常四工作流验收，不将旧结果归属新SHA。

独立审阅及本轮RED证实Supervisor默认guard ValueError无法转入备用，而Launcher既有Host.write_output可处理。选择显式本次调用结果写入器上下文复用，避免两套存储异常分类分叉；有限已知存储错误转换为安全OSError，任意业务ValueError/程序缺陷保持失败关闭。原目录所有权、批准路径、磁盘独立性、硬截止和Lease/pending/replace不放宽。初始波次主封闭确认与备用保存确认分开，备用不升级COMPLETE；原详细诊断、Run/Wave身份保留，不重放arm或重复清理。上下文正常/异常恢复，独立Supervisor原合同不自动取得正式目录所有权。

12项新增及118项合计标准库测试通过，Ruff0.16.4固定镜像全目录无缓存通过；负责人条件式授权仅消费1个新隔离Ruff容器、6.469/180秒、VHDX两类增长0，退出保留，无PG/卷/镜像/网络新增，不启动旧资源。新v6固定身份接续、v1-v5及406份原证据保持。冻结业务/RSS/ResourceGuard/时间/Lease边界不变；当前新SHA CI=PENDING_AT_COMMIT，真实最终结果由回执绑定，不额外提交追填。

停止全量归档与Native开发的旧决定保持；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN，业务根0、样本0/9、性能NOT_MEASURED。策略、Wave和独立批准门禁仍None；不启动性能实验。完整工程和独立审阅后才考虑拟议LIVE-BASELINE-WAVE-01批准。


## DEC-20261205-FACTOR02-LIVE-BASELINE-WAVE-01：有限策略激活与独立最终运行批准分离

57abe299342345a65585ea91ef7cd9b48f712969四条CI均attempt 2 SUCCESS，Main8903 passed/1原有skip、90.04%、2791.82秒及最终聚合通过，ChatGPT REVIEW_PASS；attempt 1失败和历史偶发根因UNCONFIRMED原事实保留。本次新SHA不能继承这些工程结果，四条完整CI在提交时PENDING，最终结果由执行回执绑定。

负责人于2026-12-05明确接受固定App/PG镜像完整历史构建、依赖供应链、Registry来源未完整验证以及Windows正式挂载权限/full collect待准入的限定风险，仅批准FACTOR02_SYNTHETIC_BASELINE_9三个源码入口激活和v7来源接续。候选策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c内容不改；Wave固定f129cd9d-a474-42b8-9f35-1e25a6052583，独立只读scope入口固定。工件15935962641五处样式已逐项对应明确合成拒绝夹具，不认定为真实凭据泄露，原始ZIP未落盘。

选择保留v1-v6原manifest和原Git身份，v7固定当前来源；v6转为57abe299历史blob核验，当前合法激活不覆盖旧pin。静态sidecar仍OFFLINE_INTEGRITY_ONLY，execution_authorized=false。120项标准库测试通过，旧关闭负例显式None隔离，原拒绝断言保留；唯一另批Ruff容器实际0.16.4无缓存全目录通过，7.204秒/180秒，两类VHDX增长0，退出保留，不启动旧资源。

本次源码激活不是运行信任根：新最终SHA四条CI和独立审阅通过后，核验新鲜现场，负责人独立批准/部署只读scope并明确≤8小时期限。Codex不自行生成批准和部署信任根；新Wave未创建、一次调用未消费，三个最终目录不预建。任一必需CI失败即停，不擅自重跑。原资源、Wave、预算和证据保留，不重置或补臂；原始证据LOCAL_ONLY。

冻结业务、RSS、Guard阈值、Lease、CI及全部性能预算不变；不进行算法优化、生产访问或新辅助框架开发。停止全量历史归档和Native开发的既有决定保持。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false和PERFORMANCE_OPEN保持；当前业务根0、样本0/9、性能NOT_MEASURED，FACTOR-03不启动。


<a id="dec-20261206-factor02-pg-readiness-001"></a>

## DEC-20261206-FACTOR02-PG-READINESS-001：关闭已消费Wave授权，限定修复PG就绪及安全诊断

- 负责人明确批准PG-READINESS-FIX-01限定源码、回归、v8来源接续、一次PG冷启动及必要独立Ruff资源、一次集中master提交推送和新SHA四条完整CI；不批准新正式性能Wave或FACTOR-03。
- 原555bfeab正式Wave f129cd9d-a474-42b8-9f35-1e25a6052583已消费封闭、CP-D失败、0业务/0样本，退出CONFIRMED。原批准、资源、日志事实及全部证据保持。临时初始化服务竞争STRONGLY_SUPPORTED，原唯一具体异常语句仍UNCONFIRMED，不能用新验证回填历史根因。
- 采用固定镜像实际entrypoint可证明的PID 1最终进程与内部TCP，再进行原安全SQL身份及配置/数据库允许集检查；60秒就绪子预算受原绝对截止减330秒约束，不扩大Wave/arm/业务预算，不重试未知错误或Docker失败。Launcher复用原安全分类及上下文，保留首个阶段/具体码/Docker诊断和单调终止快照；主备证据与失败关闭不变。
- 两项旧实际函数RED复现，135项标准库定向GREEN。唯一真实PG冷启动PASS：就绪4.140秒、总体6.906/600秒，实际通过晚于最终服务就绪，退出及资源保留确认；一次成功不证明历史竞争必然消失。独立Ruff0.16.4全目录无缓存PASS，总66.953/180秒，VHDX两类增长0。无宿主pytest/Ruff或依赖安装。
- 三个正式运行授权常量关闭为None，镜像策略不改；v8只绑定当前源码且execution_authorized=false，v1-v7历史原身份和Git对象保留。新提交CI=PENDING_AT_COMMIT，由精确SHA执行回执记录真实结果，禁止自动重跑或追填自身SHA产生重复提交。
- S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4无执行权及PERFORMANCE_OPEN保持。下一步为本轮工程CI与ChatGPT独立审阅；新正式Wave需另批，不能恢复本次已关闭Wave。


<a id="dec-20261207-factor02-live-baseline-wave-02"></a>

## DEC-20261207-FACTOR02-LIVE-BASELINE-WAVE-02：新Wave源码激活与最终独立运行批准分离

- 负责人确认ae162902d000099a2ff34a02099462f31fd13825的PG_READINESS_FIX_REVIEW_PASS；四条CI均attempt 1 SUCCESS，8920 passed/1原有skip/90.04%、真实就绪4.140秒及原证据核验仅属于该基准。原失败Wave f129cd9d-a474-42b8-9f35-1e25a6052583已消费封闭，0业务/0样本；启动竞争强支持但原唯一精确根因UNCONFIRMED，原批准/预算/资源/证据保留。
- 负责人接受两个固定本地镜像来源及Windows完整运行域待实测的限定风险，仅批准合成baseline策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c继续使用。一次分配新UUID d12a4e4f-974b-4ba8-8eb1-abb64bc1f743，确认无历史冲突及既有最终目录；仅激活三个入口、v9固定来源及必要测试适配，安全函数、冻结业务、配置/迁移、阈值、工作流和已验证PG就绪/诊断行为不改，v1-v8原身份保留，sidecar无执行权。
- 源码激活不是正式信任根。先集中一次提交推送并以新最终SHA四条CI和ChatGPT独立审阅验收，任何必要CI失败停止、不自动重跑；不追填自身SHA提交。其后新鲜CP-C与固定解释器核验、必要上级目录准备完成，再由负责人对具体scope/摘要/确切期限独立确认并只读部署，≤8小时且调用前剩余≥28200秒；不在等待CI期间提前消费批准窗口。
- 138项标准库定向unittest通过，0失败/错误/跳过；原135项全部保留，新增3项覆盖ae162902关闭历史、旧Wave在批准读取前拒绝及全部安全函数AST不变。18份历史冻结文件LF/CRLF、当前入口及链接/锚点检查通过。唯一获批Ruff容器实际0.16.4全目录无缓存PASS，6.578/180秒，两类VHDX观测增长0，退出0并停止保留；无新PG/卷/镜像/网络，不启动历史资源。这些是提交前验证，不代替新最终SHA的完整pytest及工程CI。
- 正式方案一个新PG17/一个卷/最多九个串行App、同时≤2容器，原28800秒及全部arm/root/退出预算不变；仅一次Launcher，失败不补轮/替换Wave。当前新Wave未消费、正式资源0、调用0、业务0、样本0/9、NOT_MEASURED。本轮仅允许必要时一个另批隔离Ruff容器，不再PG专项诊断或工具开发。原始证据LOCAL_ONLY，不公开批准/执行身份/凭据/磁盘唯一身份。
- 停止全量历史归档和Native开发的既有决定保持；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN。不自动进入FACTOR-03；后续正式性能目标与本轮合成基线分别验收。


<a id="dec-20261207-factor02-path-ast-001"></a>

## DEC-20261207-FACTOR02-PATH-AST-001：授权路径可迁移与完整安全AST保护

- 负责人批准FACTOR-02-CP-C-PATH-AST-HARDENING-01，仅整改路径、保护测试、工程验证及文档；基线f5b8974fba0f3f2b1e6a2dbe1a8c6cd099434a78四条CI成功，8923 passed/0 failed/1原有skipped、90.04%仅适用原SHA。
- 根因分别为模块级批准路径含机器工作区，以及原AST循环4模块与保护记录8模块/186函数声明不一致。批准路径复用Path模块文件定位方式，独立证据目录和固定Wave文件名保持，无外部覆盖；不改变正式授权、链接、身份或发布语义。
- 以ae162902历史对象建立8模块显式AST合同，186函数全部比较并逐一注入违规变化验证拒绝；模块缺失/新增和非白名单模块语句亦拒绝。白名单只包含必要的身份及路径绑定，不允许豁免任何函数。原CP-C保护记录和全部历史证据不回写。
- 路径变更需新源码身份：v1–v9固定哈希保持，v9验证原f5b8974f；新增v10固定当前实际源码且execution_authorized=false。准入模块仅接续常量，函数AST保持，避免用改旧pin消除冲突。
- 定向146项标准库测试通过，路径旧实现3项RED及AST漏检证据保留。完整pytest、Ruff及最终同SHA四条CI为本次提交后的必要门禁，提交时PENDING；最终结果由执行回执绑定，不为追填自身SHA反复提交。
- 本轮不部署批准、不执行旧授权命令、不调用Launcher或启动性能阶段，不访问用户数据库、不创建/清理Docker资源。旧候选过期事实及全部证据保留。性能基线NOT_MEASURED；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。交ChatGPT独立审阅后才另行规划CP-C。


<a id="dec-20261207-factor02-app-startup-001"></a>

## DEC-20261207-FACTOR02-APP-STARTUP-001：委托授权正式登记及启动校验限定修复

- 负责人最新决定：在明确任务、具体范围、资源和期限内，可通过OWNER_CHAT批准并委托Codex执行已审阅部署程序及APPROVE确认；实际部署执行者为CODEX_DELEGATED，manual_owner_terminal_input=false。上一轮真实只读授权已成功部署并通过正式authorize，不伪称负责人亲自操作终端。该决定不取消凭证、原子不覆盖、身份、资源、期限或独立审阅门禁，也不授权Codex自行批准其他任务；不修改已验证部署工具。
- 原Wave d12a4e4f-974b-4ba8-8eb1-abb64bc1f743仅调用一次Launcher后安全封闭，App启动ValueError/退出1造成后续top_rss/CONTAINER_NOT_RUNNING，监督器和Launcher分别保留F02_DOCKER_UNAVAILABLE与F02_APP_MONITOR_FAILED；Lease撤销、App/PG停止确认，1次准入、0业务、0/9样本。原批准、资源、预算及证据保留，不恢复、补轮、重部署或以剩余预算授权重跑。
- 本任务有限诊断在相同固定镜像及Windows只读工作区重现verify_checkout的5秒git status超时；首个仅延长有界校验的候选又暴露Linux未继承宿主系统core.autocrlf=true，1540个路径被误判修改，失败候选保留。最终固定Git规范化口径，共享30秒启动检查并受实际臂截止/330秒退出预留约束，HEAD/全量洁净/业务diff/.env等要求不减、无重试、无总体或业务预算延长。GREEN检出12.15秒通过，进入真实无Lease等待10.09秒后正确拒绝继续，无数据库或业务调用。原历史异常全文不可恢复，因果依据来自匹配条件复现，不伪造历史诊断字段。
- 原失败回执抹平安全错误码和位置；现以固定码白名单及真实注册代码对象来源保留必要阶段/仓库相对模块/函数/行号，未知异常继续通用，保留FAILED/UNCONFIRMED/RETAINED及排他写入，不输出异常字符串、SQL、路径、locals或秘密。
- 历史v1–v10及原AST合同不改。v11固定来源和v2保护只接续verify_checkout及其git子函数、record_executor_failure、repository_facts及其git子函数，以及新增executor_failure_details；原181个其余函数不变，8模块187函数均检查且逐函数篡改拒绝。静态execution_authorized=false，当前策略、Wave、批准源码入口均关闭为None，不绑定新正式Wave。
- 实际资源累计2App/0PG/0卷；修复前后共享3600秒，最终GREEN复用本任务第二个App，未启动19个历史容器。171项标准库定向unittest通过；最终SHA、Ruff、完整pytest及四条实际工程CI由外部回执绑定，提交时CI_PENDING_AT_COMMIT，不追填自身SHA。工程验收及独立审阅不代表性能验收。
- PERFORMANCE_BASELINE仍NOT_MEASURED，S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false和PERFORMANCE_OPEN保持；本轮只交工程修复审阅，不自动开始新正式Wave或FACTOR-03。

- 定向回归进一步确认repository_facts的同型5秒Git采样超时，最小接续保留真实字段、输出边界和有限拒绝，不转移或弱化原source-integrity测试。171项标准库定向含25项新增负例通过，全目录Ruff通过；Linux扩大回归受64MiB /tmp容量ENOSPC影响的实际失败结果保留，不扩容/清理历史资源/跳过断言，交最终SHA完整CI验证。


<a id="dec-20261208-factor02-app-startup-ci-fix-001"></a>

## DEC-20261208-FACTOR02-APP-STARTUP-CI-FIX-001：固定历史Git对象绑定及跨平台严格字节校验

- 负责人批准本轮仅修正当前未验收v2历史对象绑定、对应测试、治理及普通master提交/四条工程CI。5bb4505a原Main失败，实际8955 passed/1 failed/1原有skip、90.04%，三条辅助CI成功；后置工程步骤未完整执行。该结论不改写前轮PENDING_AT_COMMIT的历史语境。
- 根因已独立确认：Windows工作区原ASTv1合同58个CRLF，原字节哈希b5fcfd76…；固定88716b013fd17f3cfd25524bbb11da1d24e67d6a的Git对象为LF，哈希d6cb9d0a950a6ec5d87b13ac270fcbdea2480d77f44246955d0524a7e1ddc3f0。规范化后字节相同，历史对象没有篡改。本轮仅改v2该字段，不更新旧pin或以当前工作区动态生成信任。
- 测试分别验证固定历史对象哈希、当前HEAD同对象原字节、工作区只作CRLF转LF的完整字节比较；新增跨平台正例及真实内容/非换行字节/Git失败超时/错误哈希负例，不以JSON语义比较替代完整性。8模块187函数、5获准修改+1新增及181历史不变节点的摘要/范围保持；正式源码、历史v1–v11及ASTv1不改，不增加v12或修改CI。
- 原启动修复、共享30秒预算及330秒退出预留、安全报告和已消费两Wave封闭保持；本轮无新增Docker资源、无启动停止/删除历史资源、无Launcher/批准部署/数据库访问。原始资源当前不可访问时注明限制，不以空列表伪报资源清零。
- 新提交结果由外部回执绑定，提交时CI_PENDING_AT_COMMIT；最终SHA完整pytest、后续强制工程步骤及四条CI成功后仍交独立审阅。失败则保存实际证据并停止，不重跑刷绿。本轮性能NOT_MEASURED、样本0/9，S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；不激活新Wave或进入FACTOR-03。


<a id="dec-20261208-factor02-live-baseline-wave03-001"></a>

## DEC-20261208-FACTOR02-LIVE-BASELINE-WAVE03-001：第三次合成Wave最小激活与分阶段运行批准

- 负责人提供LIVE-BASELINE-WAVE-03任务书，确认91acc701的APP_STARTUP_FIX_INDEPENDENT_REVIEW_PASS，四条CI成功、8966 passed/0 failed/1原skip、90.04%及181定向/81治理的既有结果，仅归于原SHA。本轮允许分配UUIDv4、最小身份激活、v12、必要测试/治理及一次集中master提交推送/新SHA四条工程CI。
- 新Wave 16e42bfe-b412-4e0b-b6fc-501fefcb8606，固定策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c不变；动态仓库同级批准路径无机器绝对路径/CLI/env覆盖。仅接续模块级授权及来源常量，8模块187安全函数、v1–v11及ASTv1/v2原件保持，v11历史固定91acc701，v12仍OFFLINE_INTEGRITY_ONLY、execution_authorized=false。旧关闭状态以固定历史提交验证，负向授权保护不删除。
- 两个已消费正式Wave封闭及原资源/证据/备份保留。Docker清单本次只读失败，实时容器/卷身份未验证，阶段B需重新核验；不以查询失败推断资源为0，不擅自重启。新批准文件及最终目录未创建；本阶段不生成8小时候选、不部署批准、不调用Launcher、无业务执行或性能样本。
- 阶段A完整工程CI和独立审阅通过后，还须负责人明确批准具体新Wave、最终SHA及固定实验范围，才进入新鲜现场、OWNER_CHAT/CODEX_DELEGATED部署及唯一一次正式Launcher。保留28320秒部署/28200秒启动门禁、28800秒总预算、330秒退出、1PG/1卷/9串行App/同时2容器，任何必要失败即停，不补轮或恢复旧Wave。
- 原30秒Git共享预算、core.autocrlf、PG正式就绪、安全错误报告、真实collect/ResourceGuard/Lease均不修改。最终SHA及实际CI由外置回执绑定，提交时CI_PENDING_AT_COMMIT，不重跑刷绿。NOT_MEASURED、0/9、PERFORMANCE_OPEN及S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false保持；不重启Native/全量归档，不进入FACTOR-03。


<a id="dec-20261208-factor02-app-full-admission-fix-02"></a>

## DEC-20261208-FACTOR02-APP-FULL-ADMISSION-FIX-02：保持正式关闭，诊断能力不自动授予独立业务权限

- 第三次Wave 16e42bfe-b412-4e0b-b6fc-501fefcb8606的聊天委托部署及authorize双校验成功，原38项部署安全测试通过；原部署超时未准确复现。实际PG及初始ResourceGuard/ADMITTED通过，App先ValueError退出，随后Docker采样失败；业务根0、正式样本0/9，现有安全证据不能确认App接受Lease或底层准确异常语句。该Wave及前两次Wave保持消费封闭，原批准/容器/卷/证据不可复用或改写。
- 选择修复业务测量入口重复Git检查的换行口径缺陷，使用与现有verify_checkout一致的core.autocrlf=true；实际Git临时仓库同夹具RED/GREEN证明只消除换行误报，内容变化和untracked仍拒绝。此确定性缺陷不等于已确认历史Docker异常；冻结业务算法、500行候选批次、数据库模型、PIT、事务及Publication规则不改。
- 最小扩展已有失败证据协议：可信main代码对象（含实际__main__）、固定阶段及最后完成阶段；已知安全码仍同时要求可信最内层来源，第三方错误保留可信上层边界但不输出原文。未知类名通用化、失败证据排他写入、FAILED/UNCONFIRMED/RETAINED及原退出机制保持，不以诊断状态作为运行许可。
- 以固定24b8bdc76历史提交接续v13来源和ASTv3，保留v1–v12/ASTv1/v2原字节；6个合法历史函数修改、6个新增函数，181个旧函数不变，全部8模块193函数逐项验证和违规变更拒绝。静态execution_authorized=false；三个正式源码入口关闭None，不激活第四次Wave。
- 负责人授权的独立合成Smoke仍要求合法独立身份及真实监督Lease。现有入口绑定正式policy/Wave，不能通过手工构造正式形状记录、修改常量或借用既有批准来运行诊断。因此真实Docker/Smoke停为DIAGNOSTIC_AUTHORIZATION_HOLD/NOT_RUN，资源预算未消费；外置最小独立准入方案须另行审阅，未实现新执行入口。
- 本次正常工程提交及最终SHA四条CI由外部回执记录，提交时PENDING_AT_COMMIT，不继承24b8bdc76的8972/0/1及90.04%结果，不重跑失败CI或追填自身SHA。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4无执行权、PERFORMANCE_OPEN保持；下一步仅独立审阅，不进入FACTOR-03。


<a id="dec-20261208-execution-auth-simplification"></a>

## DEC-20261208-EXECUTION-AUTH-SIMPLIFICATION：单人执行意图与技术保护分离（有效）

负责人在BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01明确决定：单人项目采用OWNER_COMMAND = EXECUTION_INTENT，Codex直接执行明确任务、ChatGPT独立审阅。不读取聊天或创建证明聊天的凭证；取消当前执行链路的Owner Approval、APPROVE及凭证部署。此决定替代先前针对新合成执行要求重复负责人文件的安排，也替代APP-FULL-ADMISSION-FIX-02的独立诊断授权方案待审阻塞；不追溯改变任何旧执行、批准、失败与样本结论。

Wave只负责唯一批次、计划、样本追溯及防重复；Lease只负责进程/配置身份、排他运行、心跳、期限、撤销及异常退出。保留ResourceGuard、固定源码/Policy SHA、PG17物理身份、生产拒绝、隔离、资源与330秒退出预算。Smoke与正式Baseline共用原业务引擎，开发Smoke记录未提交实际指纹，Baseline要求洁净固定提交。旧三个Wave及其批准和全部历史资源封闭保留，不续期或重用。

原因：重复审批阻碍单人开发且混淆技术故障与执行意图。影响仅FACTOR-02合成测量与当前交接规则，不授予生产、删除历史数据、对外部署或通用代理执行权。生产等不可逆风险仍独立确认。Docker优先，不在宿主安装依赖；GitHub保存必要结论/版本/测试/已知缺口，原始临时日志无需整体归档。历史manifest和原安全负例保留，当前合法修改用v14/ASTv4接续。

本轮真实Smoke与最终提交CI待实际验收。正式性能NOT_MEASURED、0/9、PERFORMANCE_OPEN；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false保持。


本轮实际补充：统一入口已经无Owner凭证启动真实根任务。首次Smoke因监督器OID JSON类型差异误取消，已在同一新PG只读证实并以两个显式bigint最小修复，未修改冻结业务或身份相等断言。失败结果和封闭Wave保留，不把只读验证当作完整Smoke通过，不为取得绿色而新建第二PG或复用封闭Wave。当前Smoke HOLD，后续仅在独立审阅及明确执行安排下接续。


<a id="dec-20261208-factor02-smoke-retest-01"></a>

## DEC-20261208-FACTOR02-SMOKE-RETEST-01：真实业务成功与监督退出竞争分开验收

负责人本轮授权在累计7200秒/3次独立Smoke、3PG/3App/3卷范围内定位最小工程缺陷并复测，成功即停止。沿用统一入口，无Owner/APPROVE凭证；不授正式九轮或生产执行权。efaa2ca原工程9021 passed/0 failed/0 errors/1原skip、90.04%、四条CI成功已独立确认，只归于该SHA。

第一轮Wave530bd1de业务SUCCESS/PUBLISHED、事务确认及输出检查通过，OID修复有效，但正常App退出与Docker资源采样竞争造成监督UNCONFIRMED/RETAINED。保留封闭失败和合成库，不把后续成功回写第一轮。最小修改observe_loop只识别有此前有效采样、有限新鲜/预算、固定APP资源命令CONTAINER_NOT_RUNNING并由原独立身份检查确认退出的情况，继续原严格终态/资源/数据库/提交/输出检查，而非直接放行；其他故障保持原失败关闭。

第二轮Wave17ae7113全链COMPLETE，真实SUCCESS/PUBLISHED、事务/输出/OID/退出核验通过；独立证明后仅本轮成功合成库按原合同清理，2PG/2App/2卷均停止保留，第三次未用，历史25容器/16卷和备份不改。根83.093秒、因子总68.064秒、SQL6467次/驱动1.787秒、Publication5.085秒仅为单次Smoke观测；包含计时及未归因等待不宣称CPU/数据库根因，正式0/9、NOT_MEASURED、PERFORMANCE_OPEN。

静态v15/AST v5接续9模块201函数，旧v1–v14和AST v1–v4保留；金融算法/数据库结构/业务身份和资源门槛不改。18项退出回归及493项定向通过；最终SHA工程CI由实际Actions与外置回执绑定，提交时PENDING_AT_COMMIT，不冒用父版本结果或重跑刷绿。完成后交独立审阅，再另行明确正式Baseline；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false保持，不进入FACTOR-03。


<a id="dec-20261208-factor02-baseline-01"></a>

## DEC-20261208-FACTOR02-BASELINE-01：保留七个有效样本，Lease失败后不补轮

负责人授权固定7cbe1c8b干净版本、统一Runner一次串行九轮、原8小时和资源合同；不恢复Owner凭证、不改源码或提前优化。本轮实际Wave03879378-f654-40dd-aaac-faa1ad5033ae，Smoke3/3、Small3/3、Medium1/3，七轮完整SUCCESS/PUBLISHED及事务/输出/退出确认；相应中位87.792/119.479秒，Medium唯一250.858秒不作三轮中位。

第8臂APP_MONITOR的FileExistsError及Lease待发布文件残留导致继续/撤销失败；首次残留底层异常未保存，保持UNCONFIRMED。Wave安全封闭，App8退出137但无OOM，PG停止，Lease撤销UNCONFIRMED单独保留，不删除pending或伪报撤销。选择PARTIAL_BASELINE、保留7样本、停止第9臂，遵守不补轮/重试/热修规则。原29容器/18卷、1748原tracked、备份引用及历史证据保护。

因子首次读取前固定区间占Small根wall约55.24%，但具体源码扫描/Git成本无独立计时，不以推断冒充根因；500行候选查询不是该规模已确认主要瓶颈。先独立审阅工程故障与部分基线，另行明确最小修复及测量安排，FACTOR-03仅候选设计。PERFORMANCE_OPEN及原S3/S4、W05、C2/R1安全状态不变；不重启Native/历史归档。测试SHA与本次后续文档提交分开，实际文档CI由外部回执绑定，不追填自身SHA。


<a id="dec-20261209-factor02-lease-fix-baseline-resume-01"></a>

## DEC-20261209-FACTOR02-LEASE-FIX-BASELINE-RESUME-01：Lease 修复实测通过，新暴露建库窗口竞态按规则停机待审

- 负责人下达 `BIZ-PERF-FACTOR-02-LEASE-FIX-BASELINE-RESUME-01`（`OWNER_COMMAND = EXECUTION_INTENT`），授权完成 Lease 缺陷离线 RED 复现、最小工程修复、回归测试、4/4 CI 验收及唯一一次新九轮正式 Baseline，不修改冻结业务（`4f78d020`）、配置、迁移、CI 工作流或历史 manifest（`v1`–`v15`/`AST v1`–`v5`）。
- Lease 缺陷在离线 RED 中确定性复现（write/fsync/guard/replace 与 Windows 并发读 `.pending` 残留、`monitor_arm()` 撤销失败逃逸跳过单臂回执并覆盖主异常、已撤销 Lease 复活）；历史 Wave `03879378` 第 8 臂首次残留原始异常未持久化，仍严格保持 `ROOT_CAUSE_UNCONFIRMED`。
- 执行 SHA `71d71d25d44d1d852645d98bbf2f35f6aa61bb0d` 在 `scripts/factor02_supervisor.py` 实施最小修复（按 `monitor()` 隔离跟踪己方 `.pending` `(st_dev, st_ino)` 并在失败路径清理己方残留；拒绝未知 `.pending`/符号链接/已撤销复活；仅对 Windows `PermissionError` `winerror in {5, 32}` 做 ≤1.0s 有界重试并强校验替换后身份与 JSON 读回；`monitor_arm()` 独立保护最终 `REVOKED` 撤销、保留 `primary_failure` 不被掩盖、确保单臂与 Wave 阻塞回执持久化且撤销未确认绝不清库）。合同接续 `v16`/`AST v6`（9 模块 204 函数），新增 16 项 Lease 回归测试，定向 509 passed、治理 512 passed，四条 GitHub Actions CI（Main `48106559120`、A4-1 `48106559378`、A4-2 `48106559202`、Publication `48106559025`）全部 `attempt 1 SUCCESS`。
- 在洁净执行 SHA 上仅调用一次统一 `factor02_runner baseline`，分配 Wave `dccf18a1-3425-4a6a-a460-fb52b8e887ba`。Arm 1 在 11 次采样续租后，Supervisor 5 秒轮询恰巧落入正常 75ms `CREATE DATABASE` 窗口（`arm-1.db-intent.json` `01:34:35.187` → `arm-1.db-created.json` `01:34:35.262`），触发 `scripts/factor02_supervisor.py:529-533` 既有的 `EXECUTOR_EVIDENCE / ValueError / F02_DATABASE_CREATION_UNCONFIRMED`（已在离线脚本 100% 确定性复现）并取消根任务。**Lease 修复在真实中止路径中 100% 验证通过**（0 `.pending` 残留、`REVOKED` 确认、主失败无掩盖、回执与安全退出确认、运行锁已释放）。
- 严格遵守“不自动补轮、不创建替代 Wave、不在正式 Wave 中途热修”原则：本轮正式有效样本记为 **0/9**，Arm 2–9 `NOT_STARTED`，新增 1 PG/1 App/1 卷停止保留（+32 MiB VHDX，0 运行中容器），历史 38 容器/19 卷与 Wave `03879378`（含 `lease-8.pending`）完整保留。历史参考基线仍为 Wave `03879378` 7/9，不跨 Wave 拼凑。
- 最终分级 **`FACTOR02_BASELINE_HOLD`**。下一步交 ChatGPT 独立审阅，通过后先另立最小工程任务修复 `F02_DATABASE_CREATION_UNCONFIRMED` 建库窗口竞态（`v17`/`AST v7` + 4/4 CI）并完成 9/9 正式 Baseline，再立项进入 `FACTOR-03`。`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false` 保持；文档提交与执行 SHA 分别验收，不追填自身 SHA。


<a id="dec-20261209-factor02-lease-identity-db-create-race-fix-01"></a>

## DEC-20261209-FACTOR02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01：两项修复实测通过，Baseline 6/9 因退出会话竞争停机待审

- 负责人下达 `BIZ-PERF-FACTOR-02-LEASE-IDENTITY-DB-CREATE-RACE-FIX-01`（`OWNER_COMMAND = EXECUTION_INTENT`），授权完成 Lease 跨 `run_id`/身份保护修复、数据库 75ms 创建窗口竞态修复、回归测试、合同接续、4/4 CI 及唯一一次九轮正式 Baseline，不修改冻结业务 `4f78d020`（`backend/`、`config/`、`migrations/`）、CI 工作流、依赖或历史合同（`v1`–`v16`/`AST v1`–`v6`）。任务书第 8.4 节策略哈希末位笔误已按仓库固定原值 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c` 执行，未改策略。
- 执行 SHA `b3894a1dee585e5d4f60493aca8aa345b1b9afca` 完成两项最小修复与 RED/GREEN 回归：`_check_existing_lease()`/`renew_lease()` 全路径强制校验 `run_id` 与 `LEASE_IDENTITY_FIELDS`；`LiveObservation._observe_database()` 与 `ResourceGuard.check()` 实现 6 状态有限等待（30s 绝对上限、`CREATION_PENDING` 强制 `db_bytes = "NOT_YET_AVAILABLE"`、双文件与 PG 实时 OID/owner 强核验，`check_terminal`/`cleanup`/`cleanup_permitted` 原字节未改）。接续 `v17`/`AST v7`（9 模块 206 函数），定向 FACTOR-02 524 passed、治理/历史/R6 383 passed，四条 GitHub Actions CI（Main `48209287719` 63/63、A4-1 `48209287754`、A4-2 `48209287870`、Publication `48209287765`）全部 `attempt 1 SUCCESS`。
- 在洁净执行 SHA 上仅调用一次统一 `factor02_runner baseline`，分配 Wave `1d040694-bce5-44f2-af27-74454bea8f66`，取得 **6/9 有效正式样本**：Smoke 3/3 中位 `84.437s`、Small 3/3 中位 `112.517s`，组内及跨 Wave（对比历史 `03879378`）6 项摘要 100% 字节一致、SQL 次数 6467/6794 精确一致；7 个真实 Arm 共 252 次续租与撤销零 `.pending` 残留、7/7 `lease_revocation = CONFIRMED`、零 `F02_DATABASE_CREATION_UNCONFIRMED`。
- Arm 7（Medium-1）真实业务 `SUCCESS / PUBLISHED / CONFIRMED`（`238.078s`、App 退出码 0、输出与历史一致），但退出清理阶段 `arm-7.exit-proof.json` 录得 `database.sessions = 1`（PG17 `autovacuum worker` 或短暂关闭中连接），被 `cleanup_permitted()` 判定 `F02_DATABASE_FACTS` → `UNCONFIRMED / RETAINED`（不计正式样本，Arm 8–9 `NOT_STARTED`）。Wave 在 `1337.813s` 安全封闭，新增 1 PG + 7 App + 1 卷全部 `ExitCode=0` 停止保留（+768 MiB VHDX，0 运行中容器，运行锁释放），历史 40 容器/20 卷与所有历史证据完好保留。
- 最终分级 **`FACTOR02_FIX_PASS_PARTIAL_BASELINE`**。遵守不热修、不建替代 Wave、不跨 Wave 混算原则，停机交 ChatGPT 独立审阅；后续先另立最小工程任务修复 `cleanup()` 退出瞬态 `sessions = 1` 竞争（升 `v18`/`AST v8` + 4/4 CI）并补齐完整 9/9 正式 Baseline，完成后才进入 `FACTOR-03`。`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false` 保持；文档提交与执行 SHA 分别验收，不追填自身 SHA。


<a id="dec-20261209-factor02-baseline-pass-9-of-9"></a>

## DEC-20261209-FACTOR02-BASELINE-PASS-9-OF-9：退出排空与两项边界整改完成，9/9 正式性能基线全部验收通过

- 负责人下达 `BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01`（`OWNER_COMMAND = EXECUTION_INTENT`），授权修复数据库退出会话竞争（P0）、数据库创建 30s 迟到截止边界（P1-a）与 Lease 撤销对称身份检查（P1-b），升级合同至 `v18`/`AST v8` 并完成唯一一次 9 轮正式性能 Baseline，不进入 `FACTOR-03`，不修改冻结业务 `4f78d020`（`backend/`、`config/`、`migrations/`）、CI 工作流、依赖或历史合同（`v1`–`v17`/`AST v1`–`v7`）。
- 坚持不通过忽略 `autovacuum worker`、关闭 autovacuum、放宽 `sessions == 0` 或使用 `DROP DATABASE FORCE` 规避问题：`LiveObservation._drain_database_sessions()` 在 10s 绝对上限（服从 `deadline - 40`）内每 0.25s 聚合 `pg_stat_activity` 非敏感 `backend_type`，任何非零会话均计入总数、空/未知类型立即 fail-closed，须连续 2 次零会话确认才进入原 `cleanup_permitted()`；独立 `session_drain` 写入 `arm-X.exit-proof.json`（不混入 `database` 字典）；超期严格保留库绝不 `DROP`；`DROP DATABASE` 保持无 `FORCE` 不重试。历史 Wave `1d040694` Arm 7 未采集 `backend_type`，历史触发类型严格保持 `UNCONFIRMED`。
- 代码执行 SHA `a77541eab728914a676ea55a1d364d9d328258c3` 完成先 RED（15 failed）后 GREEN（47 passed）回归、隔离 Docker PG17.12 实时集成（4/4 passed）、全部 10 个 FACTOR-02 测试文件 540 passed、治理/历史/R6 383 passed、`v18`/`AST v8`（9 模块 208 函数），四条 GitHub Actions CI（Main `48242458534` 63/63、A4-1 `48242458475`、A4-2 `48242458524`、Publication `48242458457`）全部 `attempt 1 SUCCESS`。
- 在洁净执行 SHA 上仅调用一次统一 `factor02_runner baseline`，Wave `181fb70d-be64-48e5-9a25-e10b91305125` 耗时 `1968.250s / 28800s`，完整达成 **9/9 COMPLETE（`FACTOR02_BASELINE_PASS_9_OF_9`）**：Smoke 3/3 中位 `84.080s`、Small 3/3 中位 `112.902s`、Medium 3/3 中位 `233.793s`，组内与跨三轮 Wave 六项摘要 100% 字节一致，9/9 删库/排空/Lease 撤销确认、0 `.pending`、0 OOM、1 PG + 9 App 全 `ExitCode=0` 停止保留（VHDX +512 MiB，证据 4.67 MiB），历史 48+1 容器与 21 卷完整保留。
- 决定将 FACTOR-02 正式合成性能基线状态定格为 **`FACTOR02_BASELINE_PASS_9_OF_9`**，停止开发交 ChatGPT 独立审阅；获准后正式启动 `FACTOR-03` 业务性能优化（方向 A `runtime_source()` 归因与分场景优化 → 方向 B `factor_cpu_optimization_enabled` 与引擎 → 方向 C `factor_input_reuse_enabled` 与 Medium 趋势/`candidate.lookup/store` 治理）。长期百万行 -30% 目标仍 `PERFORMANCE_OPEN`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false` 保持；文档提交与代码 SHA 分别验收，不追填自身 SHA。


<a id="dec-20261210-factor03-source-verify-optimization-01"></a>

## DEC-20261210-FACTOR03-SOURCE-VERIFY-OPTIMIZATION-01：重复源码检查归因与安全优化 12/12 配对达标，待独立审阅

- ChatGPT 独立审阅确认 FACTOR-02 9/9 基线通过（`FACTOR02_BASELINE_INDEPENDENT_REVIEW_PASS`）；负责人下达 `BIZ-PERF-FACTOR-03-SOURCE-VERIFY-OPTIMIZATION-01`（`OWNER_COMMAND = EXECUTION_INTENT`），正式启动 FACTOR-03，要求先精确归因、再以最小安全改动优化并执行 12 轮 OFF/ON 真实配对验证，不修改因子算法/选股规则/数据库结构/配置/CI 工作流/依赖，不开启既有 6 项开关，新开关默认关闭。
- 同步修复上轮 `LiveObservation._drain_database_sessions()` 截止时间边界（`DOCKER_DEADLINE` ContextVar 严格取更严截止时间并在 `finally` 恢复，查询前后及二次零会话确认前复核截止时间，绝不忽略 `autovacuum`、不使用 `FORCE`；RED 5 failed → GREEN 20/20 passed）。
- 隔离 App 容器归因（`f03-source-verify-attribution-01`）与 12 轮进程内实测双重确认：原 63–74s 因子前置耗时 99.9%+ 来自每块 1 次的 `runtime_source()` 在 Docker WSL2 9P 绑定挂载下的放大（`git status` 100% 触发 2s 硬超时占 `30.06s / 34.07s`、`rglob` 遍历占 `26.04s / 29.53s`、串行读 379 文件占 `15.31s / 17.29s`；SHA256 仅 `0.38s / 0.42s` 排除为主要瓶颈）。
- 决定采用零缓存、全字节校验的组合最小优化（仅改 3 个 `backend/` 文件：`config.py` 新增默认关闭开关 `source_verify_optimization_enabled=False`；`calculation_policy.py` 新增 `active_source_metrics` 指标采集、方向 A 单遍 `os.scandir` + 有界 8 线程 `O_NOFOLLOW`/`fstat` 并行读 + 串行 SHA256、方向 B 在 Worker 启动/`freeze`/`Publication` 保留实时 Git 审计而 `FactorService.recalc()` 块级仅做全字节内容校验并诚实记 `commit_sha=None, worktree="UNAVAILABLE"`；`factors/service.py` 1 行调用点标注；`data_publication.py` 保持 0 改动以满足 R6 合同）。合同接续 `v19`/`AST v9`/`r1 v5`，全部历史合同（`v1`–`v18`、`AST v1`–`v8`、`r1 v2`–`v4`）原字节不变。
- 候选代码 SHA `256963ce3a0d0c6fca2193c1330898e2a7190a89` 四条 GitHub Actions 全部 SUCCESS（Main `48333405236` `attempt 2` `9157 passed, 1 skipped, 0 failed, 0 errors`，覆盖率 `90.06%`；A4-1 `48333405403`、A4-2 `48333405447`、Publication `48333405519` 均 `attempt 1`）。
- 正式配对 Wave `e07b67ff-7994-48cc-9ba0-affd3f60f889`（`factor03-compare`，耗时 `2514.125s / 28800s`，VHDX `+0.500 GiB`，证据 `7.06 MiB`）取得 **12/12 COMPLETE**：Small E2E **`110.773s → 46.571s`（-57.96%）**、Medium E2E **`225.002s → 152.603s`（-32.18%）**，`verify_source` `-92.63% / -93.01%`，因子前置 `-95.60% / -95.65%`；12/12 金融输出在 OFF vs ON 及跨 Wave 对比 FACTOR-02 `181fb70d` **100% 字节一致**，业务/控制 SQL 次数零变化，12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM。
- 定格本轮状态为 **`FACTOR03_SOURCE_VERIFY_OPTIMIZATION_REVIEW_READY`**，停止开发交 ChatGPT 独立审阅，决定是否将 `source_verify_optimization_enabled` 设为默认并立项 `FACTOR-04`（新头号瓶颈为 `engine.factors.compute` `69.020s / 45.23%`，建议优先单变量实测 `factor_cpu_optimization_enabled` 与 `factor_input_reuse_enabled`）。不自动启动 FACTOR-04 或百万行级实验；`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5 execution_authorized=false` 保持；文档提交与代码 SHA 分开验收，不追填自身 SHA。


<a id="dec-20261210-factor04-cpu-optimization-01"></a>

## DEC-20261210-FACTOR04-CPU-OPTIMIZATION-01：遗留安全与持久化加固完成，因子引擎 CPU 优化 12/12 单变量配对达标待审

- 负责人下达 `BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01`（`OWNER_COMMAND = EXECUTION_INTENT`），先补齐 FACTOR-03 独立审阅遗留的三项问题，再对 `factor_cpu_optimization_enabled` 开展严格单变量 12 轮 OFF/ON 配对实验（固定 `source_verify_optimization_enabled=true`，其余开关 `false`），不改因子公式/选股规则/数据库结构/配置/CI 工作流，不改生产默认开关（全部 `False`）。
- 三项遗留问题处理决策：（1）B1 源码并发安全边界在 `calculation_policy.py` 确定性复现 3 项缺口后，最小加固 POSIX `O_DIRECTORY|O_NOFOLLOW` `dir_fd` 安全遍历、读后目录项/inode 复核与 `st_ctime_ns`/读后 `lstat` 校验，零缓存，7 场景 RED→GREEN 8/8 通过且 Linux CI 真实符号链接/原子替换全绿；（2）B2 开关持久化采用无 DB 迁移的 `biz-perf-01.execution.v1` / `v2` 元数据版本区分，`v2` 显式持久化 `source_verify_optimization_enabled` 且严格拒绝 OFF↔ON 误接续与缺键，历史 `v1` 遇 OFF 原样保留、遇 ON 拒绝，RED→GREEN 8/8 通过；（3）B3 通过原始 CI 产物确认 `48333405236` attempt 1 失败系无关历史离线测试 `test_perf03_lnx_offline_supervisor.py:693` 在 Runner CPU 抖动下命中 `child.wait(timeout=.5)` 报 `TimeoutExpired`，遵守不放宽超时/断言原则未修改测试。
- 同步修复首个试运行 Wave `e7a7dd09` 暴露的 App 正常退出瞬间并发 `docker exec` 收到 `SIGKILL 137`（`stderr_bytes=0`）时序竞态，限定仅在精确 APP 探针且 `executor_finished()==True` 时转入原 `EXIT_REQUIRES_VERIFICATION` 全量终态检查（+8 回归测试）。合同接续 `v21`/`AST v11`/`r1 v6`，全部历史合同（`v1`–`v20`、`AST v1`–`v10`、`r1 v2`–`v5`）原字节不变。
- 候选代码 SHA `23dcf985b1054ed1d402710d4c6905d2df45d3d2` 四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`（Main `48473730351` `9216 passed, 1 skipped, 0 failed, 0 errors`，覆盖率 `90.01%`，Ruff 全绿；A4-1 `48473730394`、A4-2 `48473730410`、Publication `48473730423`）。
- 正式单变量配对 Wave `099b90ad-d09f-444b-87d9-4728cea79f41`（`factor04-compare`，耗时 `1941.546s / 28800s`，VHDX `+0.500 GiB`，证据 `6.91 MiB`）取得 **12/12 COMPLETE**（前两轮封闭 Wave `e7a7dd09`、`39af9e10` 严禁混入）：Small E2E **`47.587s → 31.971s`（-32.81%）**、`engine.factors.compute` **`20.061s → 4.503s`（-77.55%）**；Medium E2E **`154.401s → 106.687s`（-30.90%）**、`engine.factors.compute` **`69.075s → 14.746s`（-78.65%）**；App 内存峰值零增长（Medium `-0.04%`）；12/12 金融输出与 F03 `e07b67ff` 及 F02 `181fb70d` **100% 字节一致**，业务 SQL 次数与读写行数零变化，12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM。同时如实记录 Medium ON 因块间更密集导致的 `candidate.lookup` `+7.28s` 突发争用现象，供下一阶段专项治理。
- 定格本轮状态为 **`FACTOR04_CPU_OPTIMIZATION_REVIEW_READY`**，停止开发交 ChatGPT 独立审阅，决定是否立项 `FACTOR-05`（推荐优先单变量实测 `factor_input_reuse_enabled` 并剖析 `candidate.lookup` 争用与 `trend.total`）及评估开关默认化策略。不自动启动 FACTOR-05 或百万行级实验；`FACTOR-05=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false` 保持；文档提交与代码 SHA 分开验收，不追填自身 SHA。


<a id="dec-20261210-factor05-input-reuse-01"></a>

## DEC-20261210-FACTOR05-INPUT-REUSE-01：因子输入复用局部达标但被全历史校验抵消，定位 PG17 临时溢写后转入数据库优化方向

- 负责人下达 `BIZ-PERF-FACTOR-05-INPUT-REUSE-OPTIMIZATION-01`（`OWNER_COMMAND = EXECUTION_INTENT`），严格单变量验证仓库既有 `factor_input_reuse_enabled`（固定 `source_verify_optimization_enabled=true`、`factor_cpu_optimization_enabled=true`，其余开关 `false`），不修改业务金融公式、数据库结构、配置或生产默认开关。
- 源码审计确认 `FactorInputWindow` 实现完整、根任务隔离、零跨任务缓存且 `blocks_to_frame()` 重建新 DataFrame 杜绝原地污染，无需修改 `backend/`。仅在 `scripts/` 最小适配 `factor05-compare` 模式及零侵入被动观测（分块复用统计、`validate.factors.input_verify` 计时、终态 `pg_stat_database` 只读快照），合同接续 `v22`/`AST v12`（9 模块 209 函数，0 删除），`r1 v6` 与全部历史合同原字节不变。候选代码 SHA `4fe2731a4be67ab80a9747faa31a9777c904f398` 四条 GitHub Actions 全部 `attempt 1 SUCCESS`（Main `48497405424` `9222 passed, 1 skipped, 0 failed, 0 errors`，覆盖率 `90.01%`，Ruff 全绿）。
- 正式单变量配对 Wave `1afa2889-7c15-475c-9334-6121df5268e1`（耗时 `1786.734s / 28800s`，VHDX `+0.469 GiB`，证据 `7.16 MiB`）一次取得 **12/12 COMPLETE**，金融输出与 F04/F03/F02 **100% 字节一致**，12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM。
- 严格按冻结三层验收标准定级为 **`LOCAL_READ_OPTIMIZATION_PASS / OVERALL_E2E_TARGET_NOT_MET`**：第一层 `read.factors.*` 降 `-77.67%`（Small, 3/3）/ `-83.23%`（Medium, 3/3），SQL 行数降 `86.2%–87.3%`，缓存峰值仅 `1.49 / 4.52 MiB`；但 `FactorInputWindow._verify()`（14/16 次扩张窗口 `LOCK TABLE` + `to_jsonb` SHA256 哈希校验，耗时 `3.319s / 11.854s`）100% 抵消读取节省并推高 PG CPU `+26%–31%`，导致端到端仅 `+2.49%`（Small）/ `-0.93%`（Medium），未达 `-5%` 目标。决定**不建议当前在生产启用 `factor_input_reuse_enabled`**。
- 终态 `pg_stat_database` 快照首次证实：全部 12 轮 `deadlocks=0`、`conflicts=0`、缓冲命中 `>99.998%`，但 Medium 单轮在 `work_mem=4MB` 下产生 `1,849` 个临时文件 / `6.30 GiB` 临时磁盘溢写（ON `1,867` 个 / `6.80 GiB`），且与 `candidate.lookup`（`16.86–17.05s`）强正相关。决定停止等待 ChatGPT 独立审阅，推荐 **FACTOR-06** 优先开展数据库查询、`candidate.lookup` 临时溢写只读执行计划剖析与优化，并同步评估轻量校验释放 `-11.8s` 输入复用收益。不自动启动 FACTOR-06 或百万行实验；`FACTOR-06=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false` 保持；文档提交与代码 SHA 分开验收，不追填自身 SHA。


<a id="dec-20261211-factor06-pg-query-optimization-01"></a>

## DEC-20261211-FACTOR06-PG-QUERY-OPTIMIZATION-01：PG17 临时溢写消除 -99.64% 并定位 B-tree 上界 Filter 机理，12/12 单变量实测定级局部达标待审

- 负责人下达 `BIZ-PERF-FACTOR-06-PG-QUERY-ATTRIBUTION-OPTIMIZATION-01`（`OWNER_COMMAND = EXECUTION_INTENT`），授权先在隔离合成 PG17 环境精确归因 `6.30 GiB` 临时文件溢写与 `candidate.lookup` 耗时，再实施单一方向、默认关闭、零表结构/迁移/全局 `work_mem` 改动的最小 SQL 优化，并完成 12-Arm 单变量配对实验与 4/4 CI。
- P0 隔离 PG17 归因与 `work_mem`（`4/8/16/32MB`）矩阵 100% 证实：全库约 98%–99.6% 临时文件溢写直接来自 `PublicationWorkspace._lookup_batch()` 在空表/陈旧统计（`reltuples=-1`）下选入 `Hash Left Join` 并将 `data_publication_row` 作为内表反复全扫 23k–47k 行并在 `4MB` 下溢写 4–8 个 Hash Batches；`work_mem` 仅是放大器（升至 32MB 仍全扫 47k 行耗时 54.18ms）；该机理同时解释了 FACTOR-04 ON 提速后 `candidate.lookup` 反弹（`9.40s → 16.68s`）的悖论。
- 业务提交 SHA `7c91221680f50ba153c8c80235b934bc5041facd` 仅改动 3 个允许的 `backend/` 文件：`config.py` 新增默认 `False` 开关 `publication_candidate_lookup_optimization_enabled`；`calculation_policy.py` 新增向后兼容 `EXECUTION_SCHEMA_V3` 持久化及恢复隔离（不改表结构、不破坏历史 `v1`/`v2`）；`data_publication.py` 在 `_lookup_batch()` 门控接入 `V11` SQL（OFF 路径原字节保留 R5）。新增 41 项单元与 3 项真实 PG17 集成回归，4/4 CI `attempt 1 SUCCESS`（Main `48578093257` `9296 passed, 1 skipped, 0 failed`，覆盖率由 `90.01%` 恢复至 **`90.03%`**）。
- 前置执行过程中，Wave `2644352e` 在 `FIRST_ARM_PREFLIGHT` 因宿主机内存跌破 `10 GiB` 触发 `F02_RESOURCE_DEFERRED` 安全退出（0 App）；经负责人确认后 Wave `7c357aba` 在 Arm 1 暴露 `checkout_snapshot()` 在 1,787 文件 WSL2 9p 挂载下重复 `~10,700` 次父目录 `lstat()` 触发 `30s` `F02_CHECKOUT_TIMEOUT`（回查证实 FACTOR-05 12 轮均已在 `29.1–30.6s` 踩线）。在提交 `afcc2fcfc3ac3bdbc545c0d3744f7f4c1f478129` 中最小修复 `scripts/factor02_runtime_contract.py`（父目录 `lstat()` 去重 + 有界 8 线程只读哈希，保持 `30s` 截止、符号链接校验与 `fingerprint` 完全不变，业务代码零改动），合同接续 `v24`/`AST v14`（9 模块 210 函数）与 `r1 v7`，4/4 CI `attempt 1 SUCCESS`（Main `48599422471` **`9300 passed, 1 skipped, 0 failed`**，覆盖率 **`90.03%`**）。
- 经负责人明确确认后执行正式单变量 Wave `540fecc3-cc8d-4f96-a65a-6f7d9c383820`（耗时 `1698.797s / 28800s`，VHDX `+0.2188 GiB`，证据 `7.11 MiB`），**完整达成 12/12 COMPLETE**，100% 金融输出等价（组内与 F02/F03/F04/F05 全表字节一致），12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM（总保留 `128` 容器 / `31` 卷，历史零删除）。
- 实测结果按冻结三层标准如实定级为 **`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`**：Medium PG17 临时溢写降 **`-99.64%`**（`4,761.18 → 17.25 MiB` / `1,377 → 3` 文件）、Small 降 **`-97.49%`**、`tup_fetched` 降 **`-61.29%`**，`trade_status`/`trend` lookup 分别降 **`-78.11%` / `-82.71%`**；但 `V11` 分列不等式导致非 `row_key` 序分块写入的 `factor.total`/`opportunity.total` 在 B-tree 上界退化为 `Filter`，产生 `+4.09s / +1.98s` 每块锯齿抵消收益，致汇总 `candidate.lookup` `+1.23%`、Small/Medium E2E `-0.15% / -0.09%`（无 >3% 回退）。决定**生产默认保持 `publication_candidate_lookup_optimization_enabled=False`**，停止交 ChatGPT 独立审阅，建议 **FACTOR-07** 优先以 PostgreSQL 原生组合 `RowCompareExpr` `(c.table_name, c.row_key) >= ... AND <= ...` 补齐 B-tree 上界停止键，彻底解锁 `candidate.lookup` 与 Medium E2E 收益。`FACTOR-07=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7 execution_authorized=false` 保持；文档提交与代码 SHA 分开验收，不追填自身 SHA。


<a id="dec-20261211-factor07-stage1-stop"></a>

## DEC-20261211-FACTOR07-STAGE1-STOP：PG17 实测证伪 `RowCompareExpr` 上界终止假设，触发第一阶段停止门禁（零代码修改）

- 负责人下达 `BIZ-PERF-FACTOR-07-CANDIDATE-LOOKUP-INDEX-BOUND-FIX-01`（起点基线 `095a30ad6c4923ef816bac0b65b8e9057d9cb4c0`），明确规定“先在隔离 PG17 中验证 `RowCompareExpr` 执行计划，若任意关键场景无法证明有效则停止第一阶段、保留全部证据、不得直接修改正式业务代码”，且本轮不执行 12 轮正式实验、不改生产默认开关。
- 在严格合规的隔离 PG17.12（1 PG `2 CPU / 3 GiB` + 1 App `2 CPU / 4 GiB` + 1 卷 + 1 内部网络，0 新镜像/公网端口，宿主机启动前空闲内存 `12.179 GiB ≥ 11 GiB`）上，对 OFF、V11、`RowCompareExpr` 完成 22 组场景的 `EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)` 与行级输出等价实测：
  1. `RowCompareExpr` 满足 22/22 输出等价、全场景选用 `pk_data_publication_row`、0 临时溢写、0 Sort、0 Filter 移除，并在 `UNCOMMITTED_9K` 与 `SAWTOOTH` 消除了 `V11` 误选 `idx_publication_row_entity`/`idx_publication_row_date` 的问题；
  2. **但关键门禁 #3/#4 实测失败**：PG17 B-tree 对双侧 `ROW(table_name, row_key) >= ... AND <= ...` 仅将下界 `>=` 用于起始定位，上界 `<=` 未触发 `continuescan = false` 终止扫描。在非单调 miss 场景下，`RowCompareExpr` 依然扫尽该 `table_name` 全部剩余叶页——`R1_never_analyzed_47k_0pct_nonmonotonic` `6,241.59 ms`（`270,500` hits，vs OFF `3.26 ms` / `1,500` hits）、`R2_stale_mcv_47k_state_0pct_nonmonotonic` `6,397.50 ms`（`527,350` hits）、`R3_analyzed_multitable_factor_0pct_nonmonotonic` `6,278.35 ms`、`UNCOMMITTED_9K_0pct_nonmonotonic` `1,135.75 ms`、`SAWTOOTH_chunk2_batch1..6` 仍呈线性增长 `2.96 → 37.82 → 70.98 → 104.19 → 139.01 → 183.57 ms`（`1,500 → 11,604` hits）。
  3. 补充只读诊断探测同时证实，在 `UNCOMMITTED_9K`（`reltuples=0`）下，纯等值 `LATERAL` 变体 `P1–P6` 仍会因三索引共享前缀 `(publication_id, table_name)` 而误选更窄的 `idx_publication_row_entity`（`4.56M` hits / `2.29–3.64s`）。
- 决定严格执行第一阶段停止门禁（**`STAGE1_SQL_VERIFICATION_FAILED_STOP`**）：**0 行业务源码修改**，无数据库迁移、无 12 轮实验、生产默认优化开关全部保持 `False`，两只临时测试容器已安全停止（`RUNNING_CONTAINERS=0`，历史容器/卷与 FACTOR-06 证据完整保留）；同步在 `docs/acceptance/BIZ_PERF_FACTOR_06_PG_QUERY_OPTIMIZATION.md` 补齐诊断样本（`3,470.69 MiB`，`output_digest` 占 `1.30%`）与正式 12 轮实验（`4,761.18 MiB → 17.25 MiB`）及 FACTOR-05（`6.30 GiB`）的临时文件统计口径区分。交 ChatGPT 独立审阅后再决定下一阶段方向（优先评估：写入前按 `row_key` 升序排列批次实现全链路单调化，或验证 OFF 三列等值 + 单语句 `SET LOCAL enable_hashjoin = off`）。`FACTOR-08=NOT_STARTED`。


<a id="dec-20261215-factor07-r2-exact-lookup-stop"></a>

## DEC-20261215-FACTOR07-R2-EXACT-LOOKUP-STOP：完成 P0 遗留项整改，`B1` 等值 SAOP 正式实测回退停机（生产默认保持 `False`）

- 负责人下达 `BIZ-PERF-FACTOR-07-R2-CANDIDATE-EXACT-LOOKUP-OPTIMIZATION-01`（起点基线 `b36fd8d8a806f97d3d028ec5ea77958fd996ca4d`）。本轮首先完整交付全部 4 项 P0 遗留项：（1）新增 `scripts/factor07_r2_perf_gate.py` 与 7 项测试修复自动性能门禁，重评历史 `STAGE1_PG17_SQL_VERIFICATION.json`（原字节保留）并输出外部 `FACTOR07_STAGE1_VERDICT_CORRECTION.json`（`stage1_pass: True → False`）；（2）修正 `R3_analyzed_multitable_factor_0pct_nonmonotonic` 统计勘误（`270,500 → 483,650`）；（3）只读查明历史容器 `ExitCode=137` 根因（`StopTimeout=1s` + PID 1 `sleep`/活动 checkpoint），本轮诊断双容器均优雅退出 `ExitCode=0`、`OOMKilled=false`；（4）原字节归档 `PROJECT_STATUS.md` 至 `docs/archive/PROJECT_STATUS_HISTORY_THROUGH_FACTOR07_STAGE1.md`，主文档由 `262,077` 字节瘦身至 `49,174` 字节（`48.02 KiB <= 160 KiB`），W04A 治理测试全绿。
- 隔离 PG17 四方向诊断淘汰方向 A（`enable_hashjoin=off` 在 `UNCOMMITTED_9K` 退化至 `1,918 ms`）、方向 C（`ANALYZE` 锁/不可见未提交行）与方向 D；在代码提交 `6c73e6ebc8f8e28fde6e3013386497d19970f9b1` 中接入 `B1_BOUND_JSONB_ARRAY_SAOP`（仅改 `data_publication.py` ON 分支，OFF 与默认 `False` 零改动，合同接续 `r1 v8`，`v24`/`AST v14` 与历史合同原字节不变），获 4/4 GitHub Actions CI `attempt 1 SUCCESS`（Main `49584023950` **`9308 passed, 1 skipped, 0 failed`**，覆盖率 **`90.04%`**）。
- 正式单变量配对 Wave `9e4259d6-be6d-43c0-b917-af1aa7062254` 完成 7/12 Arms（Small 6/6 + Medium Arm 7 ON）后于 Arm 8 前检因 `host_ram_free = 9.56 GiB < 11.0 GiB` 安全触发 `F02_RESOURCE_DEFERRED` 关闭（0 替代 Wave，7/7 金融输出 100% 一致与安全退出全确认）。实测暴露真实业务新表缺统计（`reltuples=-1`）下 PG17 走 `idx_publication_row_entity` 并执行 `O(N × 500)` CPU 线性 JSONB 过滤，致 Small E2E `+78.53%`（`33.929→60.571s`）、Medium Arm 7 ON `250.256s`（`trade_status` 独占 `122.37s`，PG CPU `313.68s`），同时证实连续三套纯 SQL 方案（`V11`/`RowCompareExpr`/`B1`）均受限于现有索引与缺统计边界。
- 决定定级 **`FACTOR07_R2_FORMAL_REGRESSION_STOP_KEEP_DEFAULT_FALSE`**，**生产默认保持 `publication_candidate_lookup_optimization_enabled=False`**，停止交 ChatGPT 独立审阅，建议 **FACTOR-08** 转向更高收益的 Python 计算热点（`trend.total 20.4s` + `opportunity.total 18.1s`）。`FACTOR-08=NOT_STARTED`、`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6/V7/V8 execution_authorized=false` 保持；文档提交与代码 SHA 分开验收，不追填自身 SHA。


<a id="dec-20261216-factor08-recalculation-latency-01"></a>

## DEC-20261216-FACTOR08-RECALCULATION-LATENCY-01：B1/B2/B3 最小优化集合 12/12 单变量实测五层全通过，生产默认保持关闭待审

- 负责人正式下达 `BIZ-PERF-FACTOR-08-RECALCULATION-LATENCY-01`（起点 `c8fdb750a99780d1658ac98bbc9758fd3109bfb6`，F07-R2 文档 4/4 CI 全绿）。工作包 A2 在既有固定 App 镜像 `ssh-stock-factor-recovery-app:20261117-01`（`--network=none`，pandas `3.0.5` / numpy `2.3.3`）完成日更 150 股单日与 Small/Medium 月块无库微基准，全部 B1/B2/B3 候选通过非恒价 `check_exact=True`（0 ULP）等价验证。
- 提交 `e36880a6de0c3d9e498e412fdf079018364815d5` 新增单一默认 `False` 开关 `recalculation_latency_optimization_enabled` 与向后兼容 `v1`–`v3` 的 `EXECUTION_SCHEMA_V4`，门控接入 B1（`factors/engine.py` 仅对 `[start, end]` 输出行计算 `max_drawdown60` 并复用 `low20`）、B2（`opportunity/engine.py` 原生 Cython `rolling.rank` + `_left_scores` 向量化 + 提前裁剪）与 B3（`trend/engine.py` 提前裁剪 + 向量化打分与逐段精确插值 + 排序字典状态推进），并在现有 `factor02_runner` 扩展 `factor08-compare` 模式，合同接续 `v25`/`AST v15`（210 函数）与 `r1 v9`。`e36880a` A4-1/A4-2/Publication 三条 CI `attempt 1 SUCCESS`，Main `49713229053` 暴露 F03 允许路径负例失败；随即以 `b69dbb00632ce5448b152a3b7650495338fbbcfe` 严格拆分 `FACTOR08_ALLOWED_BUSINESS_PATHS` 与 `FACTOR03_ALLOWED_BUSINESS_PATHS`（`backend/` 业务代码零字节变化，本地 `134 passed` + 容器 `96 passed`）。
- 正式单变量配对 Wave `c4b47157-a198-428b-b663-f77112af7db5`（固定 F03/F04 ON、F05/F06 OFF，仅切换 F08；耗时 `25m 23s`，启动前空闲内存 `16.26 GiB`）**一次达成 12/12 COMPLETE，五层门禁全部 PASS**：Small E2E `32.065s → 26.390s`（`-17.70%`，3/3 改善）、Medium E2E `105.252s → 80.513s`（`-23.50%`，净省 `24.739s`，3/3 改善）、Medium `engine.factors.compute` `-23.33%`、`factor.total` `-7.82%`、`trend.total` `-53.53%`（引擎 `-91.44%`）、`opportunity.total` `-57.75%`（引擎 `-83.88%`）；12/12 金融输出与 F06 100% 一致，业务 SQL 0 增加，App RSS `+7.31% <= +10%`，PG 内存与临时溢写 `0.00%` 持平，12/12 安全退出全确认。
- 决定定级 **`FACTOR08_RECALCULATION_LATENCY_REVIEW_READY / WAVE_12_OF_12_PASS / SITE_PENDING`**，生产默认开关全部保持 `False`；同步交付独立可采用的 F03/F04 启用核验卡（现场状态 `UNKNOWN`），停止交 ChatGPT 独立审阅。本轮不替代百万行 `-30%` 正式验收（`PERFORMANCE_OPEN`）；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false` 保持。


<a id="dec-20261216-factor08-r1-review-fix-01"></a>

## DEC-20261216-FACTOR08-R1-REVIEW-FIX-01：完成 FACTOR-08 独立审阅三项整改（P0-1/P0-2/P1），保留 12/12 历史成果待复审

- 负责人下达 `BIZ-PERF-FACTOR-08-R1-REVIEW-FIX-01`（起点 `b57244b80e81ac6decbdfce474568ef008e2adce`，FACTOR-08 文档收口 4/4 CI 全绿），要求最小修复独立审阅发现的两项 P0 缺陷与一项 P1 统计口径问题，不启动新 12-Arm 正式实验，不修改生产默认开关。
- **P0-1（`scripts/factor02_runner.py:build_plan()`）**：RED 复现洁净 `b57244b` 上 `build_plan("factor08-compare", ...)` 误用 `factor03_business_sources_verified` 致 `F02_CHECKOUT_IDENTITY`；修复为按模式精确分派（`factor08-compare → factor08_business_sources_verified`，`factor03/04/05/06-compare → factor03_business_sources_verified`，`baseline → business_sources_verified`，`smoke` 不变）。洁净代码提交 `f9c78234a29e2d64fd2b76d318ddcc521b46cc3f` 真实 `repository_facts()` 返回 `pinned_sources_verified=true`、`business_sources_verified=false`、`factor03_business_sources_verified=false`、`factor08_business_sources_verified=true`；宿主机定向/合同/治理套件 `680 passed`。
- **P0-2（`backend/app/services/factors/engine.py:_max_drawdown60_output_only()`）**：在锁定 App 镜像 `ssh-stock-factor-recovery-app:20261117-01`（`pandas 3.0.5 / numpy 2.3.3`，`cpu=False/True`）RED 复现 `+inf → -1.0`、`-inf → -inf`（vs OFF `None`）；将 `not np.isnan(window).any()` 最小替换为 `np.isfinite(window).all()`，新增首/中/尾/滑出/零值/负值/59-60-61 行/跳过内核/取消/S5 边界回归，锁定容器套件 `42 passed`（`check_exact=True`）。
- **P1（Wave `c4b47157` 只读 PG CPU & `memory.peak` 勘误）**：12 轮原始文件原字节不变；确认 12 轮共享 PG 容器 `7719744337160450086`，正式撤回原“Medium ON PG CPU `+21.82%`”累计口径结论，给出相邻 Arm 近似差值（Medium OFF `38.210s` vs ON `37.777s`，`-1.13%`；Small OFF `8.282s` vs ON `8.349s`，`+0.81%`，附跨轮活动限制声明），并明确共享 PG cgroup `memory.peak`（`490.58 → 1,229.50 MiB`）不可独立判定单轮峰值，据此限定原“五层门禁全部通过”适用范围。
- 合同接续至 `v26` 与 `AST v16`（9 模块 210 函数，0 删除），`v25`、`AST v15`、`R1 v9`（未列 `factors/engine.py`）与全部历史合同原字节不变。代码提交与文档提交严格分开并各自核验 4/4 GitHub Actions CI；生产默认开关全保持 `False`，用户现场状态 `UNKNOWN`，`PERFORMANCE_OPEN`、`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4–V9 execution_authorized=false` 保持。

<a id="dec-20261231-docs-cleanup"></a>

## DEC-20261231-DOCS-CLEANUP：按负责人指令执行方案 B 精简 `docs/` 与退役历史验收封条测试

- 负责人明确要求精简 `docs/`，仅保留根目录五份核心项目治理文档以及 `docs/股票机会发现系统_PRD_V1.0.md`、`docs/股票机会发现系统_系统设计_V1.0.md`。
- 执行范围：删除 `docs/` 下全部历史验收留档、阶段收口文档、历史任务书与草图（共 593 个文件，约 21.8 MB），同步退役依赖上述历史留档的 A4/BIZ-PERF/FACTOR-02/R1 一次性封条审计单测，并清理 `.github/workflows/ci.yml` 中对已退役封条单测的显式引用。
- 业务与质量边界：所有真实业务源码、数据库迁移、业务单元测试、PG17 集成测试与前端测试 100% 保留；历史留档仍完整保存于 Git 提交历史中。
