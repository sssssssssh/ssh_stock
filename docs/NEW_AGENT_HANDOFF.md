# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor02-baseline-pass-9-of-9-current) 和 [任务索引](tasks/README.md#factor02-baseline-pass-9-of-9-current) 顶部交叉确认唯一任务；历史状态不授予执行权。

1. 只在 `master`；先核对 `HEAD`、`origin/master`、GitHub `master` 和工作区，保护已有改动、`stash`/backup ref 及历史资源，不 `reset`/`clean`/`force push`。
2. **FACTOR-02 正式 9/9 性能基线已全部通过（`FACTOR02_BASELINE_PASS_9_OF_9`）**：子任务 [BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01](tasks/BIZ-PERF-FACTOR-02-CLEANUP-SESSION-RACE-FIX-01.md) 已完成收口，现停止等待 ChatGPT 独立审阅，通过后将正式立项启动 **FACTOR-03 业务性能优化**。
3. **代码与工程质量基线**：代码执行 SHA `a77541eab728914a676ea55a1d364d9d328258c3`（合同 `v18`/`AST v8`，9 模块 208 函数，冻结业务 `4f78d020` 零改动），完成 P0 数据库退出有界会话排空（10s/0.25s/连续 2 次零会话、零豁免）、P1-a 30s 迟到建库截止边界与 P1-b Lease 撤销对称身份校验。定向 FACTOR-02 540 passed、治理/历史/R6 383 passed、隔离 Docker PG17.12 集成 4/4 passed，四条 GitHub Actions CI 全部 `attempt 1 SUCCESS`（Main `48242458534` 63/63、A4-1 `48242458475`、A4-2 `48242458524`、Publication `48242458457`）。
4. **9/9 正式性能基线（Wave `181fb70d-be64-48e5-9a25-e10b91305125`，耗时 1968.250s）**：
   - **Smoke（3/3 COMPLETE）**：`83.849 / 84.564 / 84.080s` → 正式中位 **`84.080s`**
   - **Small（3/3 COMPLETE）**：`113.572 / 112.881 / 112.902s` → 正式中位 **`112.902s`**
   - **Medium（3/3 COMPLETE）**：`239.888 / 233.793 / 233.757s` → 正式中位 **`233.793s`**
   - 全量验收：组内 3/3 与跨三轮 Wave（`03879378`、`1d040694`、`181fb70d`）六项输出摘要 **100% 字节一致**；9/9 删库确认、9/9 排空确认（2 次轮询 0.531–0.594s，历史 Arm 7 触发 `backend_type` 保持 `UNCONFIRMED`）、9/9 Lease 撤销确认、0 `.pending` 残留、0 OOM。详见 [9/9 基线验收记录](acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-pass-9-of-9-result)。
5. **下一阶段 FACTOR-03 明确方向（待独立审阅批准后执行，当前未启动）**：
   - **优先级 1（方向 A）**：先归因 `FactorService.recalc()` → `ExecutionPolicy.verify_source()` → `runtime_source()` 的真实耗时（Small 占 56.25% / 63.511s，Medium 占 31.61% / 73.894s，均摊 4.85–4.93s/块），再按 4 类运行场景（不可变镜像 / 只读挂载 / 可变开发目录 / 长驻 Worker 跨 Job 必检）做安全优化；
   - **优先级 2（方向 B）**：单变量 OFF/ON 实测既有 `factor_cpu_optimization_enabled` 与因子引擎剖析（Medium `71.370s / 30.53%`，Small→Medium 3.47×）；
   - **优先级 3（方向 C）**：单变量 OFF/ON 实测既有 `factor_input_reuse_enabled` 并治理 Medium 趋势（`21.814s`，4.16×）与超线性增长的 `candidate.lookup/store`（Medium `9.031s / 7.638s`，lookup 总耗放大 9.36×）。
6. **资源与入口边界**：运行中 Docker 容器 0，总保留 59 容器 / 22 卷（全部 `ExitCode=0` / `OOMKilled=false` 停止保留，`factor02-active.lock` 已释放），历史资源与证据零删除零修改。技术入口见 [环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)，无 Owner Approval/APPROVE，固定策略 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c` 与全部运行安全边界不变。
7. 固定镜像构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`，生产库、TuShare、百万行和部署均未获权。

`FACTOR02_BASELINE_PASS_9_OF_9`、`PERFORMANCE_OPEN`、`FACTOR-03=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4 execution_authorized=false`。完整结果已保存在仓库正式文档与独立外置归档目录，新电脑 Agent 无需历史聊天即可直接接手。
