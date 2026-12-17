# 空间：开发与接续入口

当前版本以 Git HEAD 和 GitHub `master` 为准；唯一任务见 [PROJECT_STATUS](PROJECT_STATUS.md#factor06-pg-query-optimization-01-current) 及 [任务索引](docs/tasks/README.md#factor06-pg-query-optimization-01-current)。新电脑按 [环境恢复](docs/DEVELOPMENT_ENVIRONMENT_SETUP.md) 准备，Agent 按 [交接说明](docs/NEW_AGENT_HANDOFF.md) 接续，不依赖历史聊天。

FACTOR-02（9/9 基线 Wave `181fb70d`）、FACTOR-03（源码校验优化 Wave `e07b67ff`，Small -57.96% / Medium -32.18%）、FACTOR-04（因子引擎 CPU 优化 Wave `099b90ad`，Small -32.81% / Medium -30.90%，累计 -71.68% / -54.37%）与 FACTOR-05（输入复用局部读取达标 Wave `1afa2889`，保持关闭）均已达成 100% 金融等价。当前 **FACTOR-06 PG17 查询归因、临时溢写治理与候选查询优化**（业务代码 SHA `7c912216`、执行 SHA `afcc2fcf`，`v24`/`AST v14`/`r1 v7`，4/4 CI `attempt 1 SUCCESS`，`9300 passed` / `90.03%`，生产默认开关全 `False`）在正式 Wave **`540fecc3-cc8d-4f96-a65a-6f7d9c383820`** 完成 **12/12 COMPLETE**，定级 **`FACTOR06_LOCAL_QUERY_PASS_E2E_TARGET_NOT_MET`**：Medium PG17 临时文件溢写由 **`4,761.18 MiB / 1,377 文件` 降至 `17.25 MiB / 3 文件`（-99.64% / -99.78%）**、Small 降 **`-97.49%`**，`trade_status`/`trend` lookup 降 **`-78.11%` / `-82.71%`**；但 `V11` 分列范围条件在非 `row_key` 序分块写入的 `factor.total`/`opportunity.total` 上因 B-tree 上界退化为 `Filter` 产生锯齿抵消，汇总 `candidate.lookup` `+1.23%`、端到端 `-0.15% / -0.09%`，**当前不建议生产开启**。详见 [FACTOR-06 验收记录](docs/acceptance/BIZ_PERF_FACTOR_06_PG_QUERY_OPTIMIZATION.md#factor06-pg-query-optimization-01-result) 与 [FACTOR-05 验收记录](docs/acceptance/BIZ_PERF_FACTOR_05_INPUT_REUSE.md#factor05-input-reuse-01-result)。

统一入口为 `factor02_runner smoke|baseline|factor03-compare|factor04-compare|factor05-compare|factor06-compare`，明确任务即执行意图，无 Owner 凭证；源码/策略/数据库/容器身份、锁、Lease、会话排空、资源和超时保护仍强制。当前停止交 ChatGPT 独立审阅，建议立项 `FACTOR-07` 以组合 `RowCompareExpr` 补齐 B-tree 上界停止键彻底释放 `candidate.lookup` 与 Medium E2E 收益，不擅自修改业务算法、生产或 TuShare。长期百万行目标保持 `PERFORMANCE_OPEN`、`FACTOR-07=NOT_STARTED` 及 `S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`。

## 历史说明与现有产品运行文档（生产操作仍需明确授权）

# A 股机会发现与趋势研究系统

<a id="current-operation-entry"></a>

## 空间：当前运行与开发入口（2026-11-29）

“空间”是A股日线投研系统：Raw与质量/PIT → 因子、市场/行业/题材、趋势机会 → 历史研究、
回测/组合会计与风险 → 只读证据化智能研究；模拟账户独立于BACKTEST，默认关闭，未接实盘。
当前任务/正式版本/CI与遗留见[项目状态](PROJECT_STATUS.md#gp-g03-closeout-current)，
能力及验收分级见[路线图](PROJECT_ROADMAP.md#roadmap-reviewed-proposal)。先读[AGENTS](AGENTS.md)。

### 当前部署和开发要求

- 数据库基线 **PostgreSQL 17**；根 `docker-compose.yml` 使用已有外部PG17，未定义postgres服务。
  `DOCKER_DATABASE_URL` 是容器可达连接，`DATABASE_URL` 用于获准的开发/命令环境；私密值只在本机配置，
  不上传或打印。先核对目标与授权，迁移仅改表结构，不等于拉取数据或完成业务验收。
- 首选已有Docker与GitHub Actions；主机只需已有Docker环境。Python镜像3.12，前端Node22构建、Nginx服务；
  依赖见 `requirements.lock`、`requirements-dev.txt` 和前端 `package-lock.json`。本轮不安装新主机依赖。
- 获准部署时从 `.env.example` 准备私有 `.env`，设置真实目标和强初始管理员密码；生产启用HTTPS及安全Cookie。
  旧段落中的弱默认密码是历史说明，当前生产校验拒绝弱密码；不得用占位配置启动。
- 根Compose五服务：一次性 `migration` 成功后启动 `backend/worker/scheduler`，backend健康后启动 `frontend`。
  正常命令为 `docker compose config`、`docker compose up -d --build`、`docker compose ps`；config输出可能含私密配置，
  仅本机检查，不粘贴日志。up会启动Worker/Scheduler和待处理队列，只能在明确允许的部署环境执行，本轮不执行。
  前端默认loopback:5173，后端loopback:9034，`/health` 包含数据库连通性；对外访问须反代/TLS/防火墙保护。
- 已配置的开发环境可独立运行 `python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 9034`；
  设 `PYTHONPATH=backend` 后Worker/Scheduler分别为 `python -m app.cli worker` / `python -m app.cli scheduler`。
  前端在 `frontend/` 使用 `npm ci` / `npm run dev`；仅在已有依赖及获准测试环境使用，不由文档自动启动。
  登录会话保护业务API，首次改密及交互式密码重置见下方登录章节；不以旧“未来增加认证”说明替代当前鉴权。

### 初始化、拉取与计算职责

1. 允许的新环境先核对PG17及私有配置，执行Alembic upgrade/current/heads；current与heads须一致，不清库。
2. 通过“数据”页/API或 `sync-basic` 入队基础信息同步；等待Worker完成，再按批准区间 `backfill --start ... --end ...`
   入队七类Raw及支持的增强源拉取。真实Provider会访问TuShare，必须有明确运行授权。
3. `validate-data --start ... --end ...` 入队库内质量校验，不重拉Raw；质量和足够预热满足后，在“数据”页
   或 `recalculate --start ... --end ...` 显式提交完整补算。API/CLI接受只表示持久入队，Worker才执行长任务。
4. `recalc-factors/recalc-market/recalc-sectors/recalc-states/evaluate-signals` 旧直写命令已安全禁用，
   不静默映射为完整补算。下方旧命令示例只保留历史语境，不是当前可执行路径。
   Research、Backtest、Experiment、Walk-forward各有独立任务/身份；不在Raw拉取时顺带执行。

任务取消在安全点生效；心跳失联不能当作退出或成功。异常先回滚未提交业务事务再保存失败证据；
未知提交/执行者仍阻塞，不提供普通apply/force/unlock入口。维护和备份见[部署与备份](docs/部署与备份.md)，
历史迁移/运维步骤须核对当前源码、目标和独立授权，不能照搬旧时间点的命令操作业务库。

### 验证与接续

已有测试环境先定向回归，再完整 `python -m pytest`、`python -m ruff check backend tests migrations scripts`
及 `git diff --check`；PG17集成仅用明确自有隔离fixture。前端执行test:coverage/build，容器/迁移按AGENTS矩阵。
CI仅在精确登记的非契约说明块变化时快速分流；本次关键治理文档变更应走现有完整路由，不改工作流或70%覆盖率。
cc380a2b的四条CI已通过，8400 passed/1原有skip/90.04%；后续SHA须核对自身Actions，普通绿灯不等于性能达标。

停止全量历史归档与Native开发；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、PERFORMANCE_OPEN。
本地188项清理及原电脑同步已经完成，FACTOR-01只读审查已独立通过；当前任务为BIZ-PERF-FACTOR-02，按其明确预算整改测量器并在资源准入通过后运行隔离合成baseline。阅读本入口不自动启动Worker或生产访问；实际检查点与阻塞以PROJECT_STATUS为准。
下方原业务说明及历次记录保留；标注旧版本/日期的实施状态、PostgreSQL16、直写CLI及旧Compose示例以本入口和实际配置接续。

## BIZ-PERF-04-D 实验依赖锁（2026-11-06）

新增独立Linux x86_64/CPython3.12.14完整wheel哈希锁，原根锁和部署入口保持原样。
目标wheel闭包已验证，Linux实际安装NOT_VERIFIED；普通CI不提供该验收或实验/生产权限。
来源、工具链区分、验证命令和限制见 docs/acceptance/BIZ_PERF_04_D.md。

## BIZ-PERF-04-C 状态解耦（2026-11-06）

独立离线状态合同明确资源、数据集、容量、性能资格和生产授权；未检查为NOT_ASSESSED。
本版不接受容量评估或性能/生产授权为true；旧capacity_ready=false历史语义不变。
字段来源、转换及可信边界见 docs/acceptance/BIZ_PERF_04_C.md，不接入业务或实验执行。

## BIZ-PERF-04-B 离线合成输入（2026-11-06）

新增独立、显式执行的S1～S4确定性JSONL生成与流式校验，不改变产品功能、金融计算或旧实验。
普通CI仅小样本合同；大规模只准备合成文件，不执行Worker或签发容量/生产资格。
运行方法、身份、摘要和限制见仓库 docs/acceptance/BIZ_PERF_04_B.md。

## BIZ-PERF-04-A 终态计数合同（2026-11-05）

仅修复合成测量终态快照一致性，不改变股票功能、SQL、公式、发布或一次性授权。
根计数覆盖 Worker 内部清理，排除独立实验销毁；旧证据不改写，新完整证据要求同一快照。
容量、性能和生产资格仍分别判定；04-B～F 与新实验未授权。

## CI-OPT-01 文档反馈与完整回归

普通 push/PR 保留原工作流和检查名。只修改下方显式非契约说明块、且完整 Git 比较及静态校验
通过时，运行文档快速检查；全量 pytest、迁移、Docker 构建与浏览器步骤标记 NOT_RUN。
主 CI 的 PostgreSQL service 初始化仍保留。代码、前端、迁移、依赖、工作流、验收 JSON、
关键业务文档、说明块外修改及未知/重命名/删除/比较失败继续完整回归；coverage 仍为 70%。
手动专项的授权、Environment 与正式 Gate 不变，文档收据不能提供性能或生产资格。
范围、限制及回滚见 [CI-OPT-01](docs/tasks/CI-OPT-01.md)。

<!-- ci-opt-01:noncontract-prose:start -->
阅读本节可以了解普通说明的检查方式。
需要了解检查情况时，可先阅读对应小节，再核对相关记录。
<!-- ci-opt-01:noncontract-prose:end -->

## BIZ-PERF-03-A-R1 受限诊断整改（2026-11-03）

负责人已批准预注册方案。仅修复诊断事件安装/清理、根上下文归属与失败 FETCH 未知行数，
保留默认关闭及原业务、SQL、事务、身份和发布语义。有界定位 OFF 出现原生崩溃、ON 成功，
原因未定，三对开销与完整验收未完成，继续 PARTIAL，不声明提速或进入后续阶段。
实现、回归与停止证据见 [R1 交付](docs/acceptance/BIZ_PERF_03_A_R1_closeout.md)。

## BIZ-PERF-03-A 可选性能诊断（2026-11-02）

新增 `PERF_DIAGNOSTICS_ENABLED=false` 与 `PERF_DIAGNOSTICS_DIRECTORY`，启用并重启 Worker 后
为后续任务输出本地 JSON。离线汇总：`python -m scripts.performance_diagnostics_report 报告.json`。
实现、测量边界、原始开销和未完成验收见 [交付说明](docs/acceptance/BIZ_PERF_03_A_closeout.md)。
当前诊断开销及完整工程回归未收口，保持 PARTIAL，不代表计算提速或生产性能通过。

## BIZ-PERF-02 质量写入验证（2026-11-02）

PR #1 已合并到 master，开发分支已删除；下方 Draft/待合并描述仅保留历史语境。
本轮完成五行质量合并候选及 18 个受控对照，九对结果全等，但 1 月整链中位数慢 5.34%，
超过预先登记的 5% 回退上限，已撤回业务优化，当前恢复原单行质量写入。
候选提交、原始计划和失败记录保留；质量阶段提速不能等同于整链性能通过。
不启用原优化开关，不修改 Raw、数据库结构、策略或发布协议，不连接云端库或重启服务。
小样本和普通 CI 不等于百万行性能通过，当前继续 `PERFORMANCE_OPEN`。
隔离测量、真实计划捕获限制和回滚见 [设计](docs/acceptance/BIZ_PERF_02_design.md)、
[操作](docs/acceptance/BIZ_PERF_02_runbook.md)、[验收](docs/acceptance/BIZ_PERF_02_closeout.md)。
[R1 证据收口](docs/acceptance/BIZ_PERF_02_closeout.md#r1-evidence-closure) 已核实
`8f4e6071` 的工程 CI；A05/A06 因测试对象和逐根血缘证据限制仍为 PARTIAL，不代表性能通过。

## 源码合同版本治理（2026-10-30）

项目负责人已在本轮明确授权将日常开发校验与历史 A4/G1 验收分离，替代下方历史阶段的
“暂不适配”限制；这不是生产恢复、容量实验、部署或合并授权。
日常静态合同为 `development.source.v1`：核验当前提交/工作字节、完整树及历史 manifest
不被改写，不再要求最新业务源码等于旧阶段的文件集合。静态成功不提供性能或执行资格。
历史 `a42366.source.v1` 仅对应固定提交 `2779a2a7a7120c86f67b4991bce196c652b5ebb0`，
不能授权当前源码。历史 manifest、原测试、记录和工作流均保留原字节。

标准 `python -m pytest` 自动加载显式历史节点路由：唯一描述旧阶段测试文件集合的原用例
在独立历史 checkout 中原样执行；JUnit 记录版本和历史 SHA，不跳过、不修改断言。
其余原安全测试仍针对当前代码。新增离线回归还完整运行七个历史模块的 73 项正反例；
子进程数量不能冒充当前业务测试数，也不进入当前 backend 覆盖率。
单独复核历史合同可执行 `python -m scripts.source_contract_history`，不需要数据库或 `.env`。
缺历史 Git 对象、失败、缺 JUnit 或跳过均失败关闭；不从网络自动获取或回退到当前源码。
Linux 完整测试仍须真实支持 pidfd 等原有平台能力，覆盖率阈值仍为 70%。

现有 CI 的触发条件、性能实验授权、Release Gate 和工作流字节不变；仅修正静态合同的
版本调用关系。普通 CI 成功不能继承历史性能结论。改动、前后 CI 对照及回滚步骤见
[源码合同治理说明](docs/acceptance/source_contract_governance_20261030.md)。PR #1 已经负责人批准合并；
旧验收记录中的 Draft/待合并状态仅代表当时事实，不是当前分支状态。

## BIZ-PERF-01 业务性能整改（验收未收口）

本轮实际修改补算后端：根任务内滚动输入复用、按月只读 Raw 预检、实测 CPU 热点的等价实现。
三个独立开关见 `.env.example`，默认均为 `false`；`AB_MERGE_READ_ENABLED=false` 不变。
不改变 250 交易日预热、430 自然日回看、金融版本、500 行候选批次及 300 秒原子发布预算。
输入复用跨候选提交时核验来源，发布前再次锁定核验；漂移/内存超限失败保留旧 A。
本轮不连接云端库、不部署、不重启现有服务，不自动重跑用户任务。

测量只使用显式标记和物理 ID 双校验的独立 PG17，不读取 `.env`。
小规模 SUCCESS/PUBLISHED 不代表百万行容量或云端超时已解决；当前状态 `PERFORMANCE_OPEN`。
按用户最新决定，旧 G1 冻结合同暂不适配，相关失败单列，不能用删测或跳测消除。
详情见 [设计](docs/acceptance/BIZ_PERF_01_design.md)、
[验收](docs/acceptance/BIZ_PERF_01_closeout.md)、[运维](docs/acceptance/BIZ_PERF_01_runbook.md)。

## A42351 Reviewer 整改与 G1 前置审查

本轮新增失败证据终态独立校验及精确字节冻结叠层，原先已记录的 joined/STOP_TIMEOUT 漏检
用先 RED 后 GREEN 回归关闭；历史 A4235 报告保留其当时事实，不回写为已修复。
A4235 静态身份新增绑定 Reviewer/叠层与当前完整 HEAD，历史 frozen_sha256 含义不变；
有效静态检查仍 exit2，不是人工签名或运行许可。工作区/源字节/目标与 origin/master 必须一致。
G1 仅新增离线设计合同和[前置清单](docs/acceptance/a42351_g1_runbook_and_trust.md)，实机 NOT_RUN_NOT_AUTHORIZED；
16 条拟议短 SQL 不等于 16 次预热，本轮真实 SQL 为 0。G2=PENDING/有效8次，G3=NOT_AUTHORIZED。
所有真实入口继续硬拒绝，生产与工作流不变。实际验证及未关闭项见[交付](docs/acceptance/a42351_closeout.md)。

## A4235 PG17 能力准备（未运行真实探针）

新增独立离线身份/最小权限、prepared、资源、环境、长窗及四 JSON 工件合同；不改生产或旧工具。
静态 CLI `python -m scripts.a4235_capability_guard --check-static --target-sha <完整SHA>`
只读 Git/文件且拒绝环境 DSN/代理、脏树、漂移；有效检查 exit2，不是运行许可。
离线 `python -m scripts.a4235_capability_review --directory <新工件目录>` 有效也只 exit3，拒绝 exit1。
live 探针/execute/approve/force/token/repeat/budget 均硬拒绝，不会连接数据库。
G1 未批准、G2 待 A/B/C 裁决、G3 未授权；8 次旧协议不变，16/32 只是未批准固定候选。
状态 BLOCKED_WITH_EVIDENCE / CAPABILITY_IMPLEMENTED_NOT_YET_PROVEN，不代表可测或性能通过。
详见[能力矩阵](docs/acceptance/a4235_capability_matrix.md)、[交付状态](docs/acceptance/a4235_closeout.md)。
旧 CI 已真实核对，但遗留 Reviewer 矛盾缺口未关闭，见[追加回执](docs/acceptance/a42342_final_review.md)。

## A42342 模拟证据与 Reviewer 安全整改

仅补强 A42341 离线审阅：完整/未完成工件共同校验事件前缀、失败末点、Observer 终态和清理一致性。
CLI 输出固定 JSON：有效模拟接受 exit 2；有效模拟拒绝或未完成 exit 3；坏工件/身份/参数 exit 1，永不返回 0。
这些退出码不是性能资格；CI 仍仅依据原 pytest/Ruff/合同检查成功，不将模拟 CLI 接入正式 Gate。
旧 mock.v1 schema、总 8 次约束、待批 v3/16 次下界、工作流及生产代码不变。真实校准仍禁止。
范围、复现、T01–T20 和最终同 SHA 验收见[整改记录](docs/acceptance/a42342_remediation_closeout.md)。

## A42341 预热修订提案与模拟工具（待人审）

在f5c0fe4上新增v3**待审批**提案、同连接prepare条件、128点纯内存模拟器、资源/漂移合同及离线Reviewer。
总8次的旧v2与原guard保持原字节；方案A的16次仅必要下界，未获用户批准，也不证明prepared/计划稳态。
内部SIMULATED_ACCEPT仅验证mock合同，所有真实执行/性能/容量/生产准入恒false；
当前BLOCKED_NEEDS_USER_PROTOCOL_DECISION，真实CPU、同会话prepared与cached plan能力仍未验证。
详见[提案](docs/acceptance/v14_a4_2_3_4_calibration_protocol_v3_proposal.md)、
[决策记录](docs/acceptance/a42341_protocol_decision.md)与[交付/AT矩阵](docs/acceptance/a42341_closeout.md)。
开发/推送许可不等于批准8→16或真实校准；原主CI与正式Gate不变，专项只增精确白名单的轻量mock合同。

## A4234 校准准备：8次总预热能力阻塞

上一轮A4233.1同SHA主CI/专项及工件已独立复核：代码验收通过，性能仍未授权，见
[最终审阅](docs/acceptance/a4233_1_final_review.md)；下方旧PARTIAL报告保留推送前历史。
本轮用户确认“全批共8次，能力不足则标阻塞”。四个独立进程×C0/C1各只能预热一次，
每次2000键/500批为4条SQL，不能越过现有prepare_threshold=5；不额外预热或改变driver设置。
当前 **BLOCKED_NEEDS_SPEC_OR_CAPABILITY**，只有离线定义与拒绝guard；W03–W05停止，
真实128次lookup、正式数据集与校准/性能/容量/生产准入均未执行、未授权。
[协议v2](docs/acceptance/v14_a4_2_3_4_calibration_protocol.md)、
[分项状态与剩余问题](docs/acceptance/a4234_calibration_readiness.md)。普通CI只增纯unit，不触发实验。

## A4233.1 验收整改（非性能验收）

迁移测试改用自有 UUID 合成 PG17 库，Session 与 Alembic 显式复用经核验的 engine/connection；
生产 0051 非空归档拒绝降级保护不变。observer v2 只有确认 join 且证据完整才能完成，
超时输出稳定失败快照；历史 v1 工件继续可读。主 CI 保留去敏的完整 JUnit 和 exact-SHA 失败收据，
跳过的浏览器/容器阶段不再因缺目录二次报错。所有覆盖率与正式 Gate 标准不变。
实现与真实验收记录见 [整改报告](docs/acceptance/a4233_1_ci_remediation.md)；
报告提交时 CI 尚待最终 HEAD 验收，不能继承旧 SHA 绿灯或推导性能/生产授权。

## A4-2.3.3 后台活动观测准备（非性能验收）

新增独立 `a4233` 只读 PG17 observer、严格收据与离线 reviewer；只在双身份合成库的
受限账号运行微型合同自检。普通 push/PR 的新 contracts job 不包含 lookup、seed 或性能入口。
后台 PID/起点/关系/进度及时间窗口分列；进度空不证明无维护，关联不等于性能因果。
当前无开销校准、C1 P95/正式 L2/生产授权；旧 A4232 不足结论不变。
基线/权限见 [W00](docs/acceptance/a4233_baseline_and_contract.md)，
候选预算/新阶段审批见 [草案](docs/acceptance/v14_a4_2_3_3_observation_protocol_draft.md)，
实际验证见 [交付](docs/acceptance/v14_a4_2_3_3_closeout.md)。

## A4-CI-1.1 普通 CI 与正式门禁

普通 push/PR 自动运行原有 L0 检查，不请求正式性能/容量 Gate；手动 CI 选择 `experiment=none`
同样只运行 L0，不进入 authorize、昂贵实验或正式 release gate。
正式 CI release 仅 `workflow_dispatch + experiment=capacity + confirm_expensive_run=true`，
A4-2 正式 Gate 仅 `workflow_dispatch + confirm_expensive_run=true`；均保留 always()，
即使上游失败/取消/跳过或缺少证据，也由原严格 validator 拒绝放行。
Gate skipped 不代表性能 PASS，普通 CI 绿色不等于生产批准；本轮不执行性能实验。
完整触发矩阵、管理员 Environment 要求及回滚见 [治理文档](docs/acceptance/a4_ci_workflow_governance.md)。

## A4-CI-1.0 工作流触发治理

普通 push/PR 只自动执行原 Core、审计、read 级 PG 合同/安全回归及历史工件离线复核，
不自动运行 A4-1/A4-2/Publication 性能矩阵或 A4231/A4232 归因。
高成本 Job 须 workflow_dispatch、完整已审阅 SHA、显式确认、原因、固定协议/hash、master、
attempt1 和干净工作区；旧一次性 ID 已消费，不允许复用。
1.0 只读盘点时没有配置 GitHub Environment；1.1 现场保护状态为 NOT_VERIFIED_LIVE。
管理员仍需为 `a4-expensive-measurements` 核实 reviewers、master 分支保护及 Environment ACK，
缺确认值时 guard 拒绝。声明 Environment 名称不是审批生效证明。
1.1 普通事件跳过正式 Gate；对应已确认手动请求中容量未执行/未准入，Release Gate 继续失败。
轻量 CI 绿色不代表性能通过。
盘点、操作/失败/回滚与管理员事项见
[工作流清单](docs/acceptance/a4_ci_workflow_inventory.md)和[治理手册](docs/acceptance/a4_ci_workflow_governance.md)。
本轮不运行新性能实验、不改生产、不迁移业务库；提交后等待审阅，不自动进入下一阶段。

## A4-2.3.2 统计稳定性复核（仅P0/P1）

从29ee8454继续；[v2协议](docs/acceptance/v14_a4_2_3_2_protocol.md)先单独提交，
随后只执行一次128样本的analyzed稳态诊断。先手动ANALYZE与独立目录观察，
仅预检漂移时允许新UUID合成库四表条件式autovacuum控制，采样后漂移立即停止，不补样。
数据MVCC/统计/计划结构/prepared计数分开核验；旧1100/128结果只作历史诊断。
无唯一因果修复候选就INSUFFICIENT_EVIDENCE/STOP，生产C0与正式L2不变。
本轮唯一批次实际64/128：block1末轮后检测到活跃autovacuum worker，按协议停止且未补样。
四表已记录统计未变，不伪称发生新ANALYZE；完整稳态未验证，无唯一候选，
见[实际交付/工件](docs/acceptance/v14_a4_2_3_2_closeout.md)，P2/P3继续未授权。

## A4-2.3.1 因果诊断（仅诊断授权）

从3bdfc371继续，P0先核对历史七个异常及邻近C0；[假设注册表](docs/acceptance/a4231_hypotheses.md)
与[运行前协议](docs/acceptance/v14_a4_2_3_1_attribution_protocol.md)明确单因素Telemetry反事实。
唯一一轮128个快表样本已完整采集，双统计状态、对称C0/C1及独立子进程；不是旧100×5验收矩阵。
结论INSUFFICIENT_EVIDENCE：H3分块条件未全部满足，as_seeded发生自动ANALYZE统计漂移；
[诊断交付](docs/acceptance/v14_a4_2_3_1_attribution_closeout.md)保留全部样本与失败关闭审阅，未重跑。
不修改GC策略、生产SQL或原门禁。归因采集完成不代表因果成立，更不授权正式L2。
P2方案/复核和P3生产/容量仍须另行审阅批准；当前capacity_ready保持false。

## A4-2.3 尾延迟复核（PERFORMANCE_OPEN）

从审阅SHA `44e46b0`继续；[基线](docs/acceptance/v14_a4_2_3_baseline.md)保留400点控制表序列和全部异常。
离线复算命令：`python scripts/publication_lookup_tail_review_a423.py --archive SOURCE.zip --output NEW.json`。
SOURCE必须是固定历史工件12429939366，ZIP摘要不符拒绝；已有输出拒绝覆盖，不读取业务配置或连接数据库。
GC相关性未形成唯一修复候选，按[预注册协议](docs/acceptance/v14_a4_2_3_protocol.md)停止进入条件阶段。
lookup CI不重复100次性能矩阵，只做历史复核与小型隔离PG17安全回归，当前拒绝收据绑定新SHA/run/attempt。
CAPACITY_NOT_AUTHORIZED不等于性能通过或资源延期；生产仍C0、正式L2未执行、Release Gate仍拒绝。
完整状态与未关闭项见[交付记录](docs/acceptance/v14_a4_2_3_closeout.md)；不操作业务库，不开启AB新读取。

## L2 容量诊断补强（验收 OPEN）

本轮从 master `66a5ca6` 继续，只补充容量测试的诊断，不改变生产发布和批次默认值。
原容量命令会在正式结果旁生成 `capacity.progress.json`（由 `--output` 的文件名派生）：
记录实际阶段、表级行数、批次、按日提交、Python/SQL 调用耗时和进程内存高水位。
它是 `DIAGNOSTIC_ONLY`，`DIAGNOSTIC_FINISHED` 也不是容量验收通过；门禁仍只读取正式 `capacity.json`。
每次实验使用新的输出目录；已有进度文件拒绝隐式续跑，正式收据保持 INCOMPLETE。
批次内低频落盘，表和阶段边界保留检查点；不记录 SQL、绑定参数或连接信息。
Windows 文件短暂占用只对诊断文件有限重试，不重试数据库或提高 SQL/发布预算。
现有 CI 的 always 工件上传已包含同目录进度，无需更改 CI 或重跑业务任务。
历史瓶颈证据、中规模结果及未完成验收见 [L2 诊断报告](docs/acceptance/v14_a4_2_1_l2_diagnosis.md)。
本轮最终本地 2490 项 pytest 与 Ruff 已通过；专用 PG17 current=heads 为 0058，未升级业务库。
600×3 合成测试不能替代正式 L2 5000×20；完整 L2 与本轮 exact-SHA 门禁未通过前整体保持 OPEN。

## V1.4 A4-2.2 候选查找诊断（开发中，验收 OPEN）

基线为 `4a095883`；[基线与实验计划](docs/acceptance/v14_a4_2_2_lookup_closeout.md)
记录原 L2 超时逐表证据。新增 CI 隔离 PG17 的 C0/C1/C2/C3 诊断，使用正式
5000×20 public 夹具，但只测固定 2000 键代表负载，不能替代正式 L2。
未取得计划/正确性/性能证据前不修改生产查询、不盲目重跑全量 L2；Release Gate 保持 OPEN。
不读取业务 `.env` 或连接阿里云，不进入 A4-3/B/C。
`dependency-audit` 独立执行 Node22 风险审计（90 秒×最多三次/报告，有界退避）；
网络失败只生成 INCOMPLETE 诊断并失败关闭，不阻断 Core 前端测试调度，但阻断最终发布。
审计与诊断工件均绑定同 SHA/run/attempt，不能以旧报告补齐。
首轮计划不足以解释 SFE 的 A-only 慢批次；跟进诊断同时覆盖 B 存在/缺失键，
在计时外采集真实 auto_explain 与 prepared counters，不改生产规划器配置。
P3 已定位 B 缺失的范围负探测瓶颈，但快表 P95 尚不通过；生产仍为 C0。
后续按[固定尾延迟协议](docs/acceptance/v14_a422_tail_protocol.md)追加 100 次快表复核，
不丢异常样本、不改阈值、不关闭 GC；不是重试至通过。

## V1.4 A4-2.1 CI 专项（开发中，验收 OPEN）

执行结果与未关闭项见 [P3 执行报告](docs/acceptance/v14_a4_2_1_closeout.md)。
c4f7d3e 的实验 1002 必需组（另 6 对照）、主 CI 2471 项、L1/L3 已完成；L2 资源延期，发布 gate 正确失败。
用户暂无独立 Runner，超预算保留 RESOURCE_DEFERRED，不采购、不降规模。追补提交的 exact-SHA CI 仍须独立验收。
真实计划只在非计时探针关闭完整参数日志；中断保留 INCOMPLETE profile，不能补成成功。
以 master `02c69c612786` 冻结生产实现，仅无损拆分实验/容量 CI 和加强工件门禁。
P1 设计与 1002 组测试契约见 [验收矩阵](docs/acceptance/v14_a4_2_1_matrix.md)。
P2 新入口例：`python scripts/ab_read_experiment_v14_a4_2.py --scope million-full --job-id a42-million-full-0 --container a421-pg17 --output .codex_tmp/a421/a42-million-full-0/manifest.json`。
各 job 参数/规模由版本化矩阵决定，不能另传较小行数。旧无 scope CLI 保持兼容。
容量可用 `--confirm-synthetic --level L1`（或 L2/L3-scaled-10pct），与旧 `--levels` 互斥；默认仍 all。
所有实验/容量均必须显式提供双重身份核验的独立 PG17，普通 localhost 或 `_test` 不足以放行。
完整组各存一次 gzip JSON；manifest/setup/status 同步上传。独立 summary 只是诊断，必须由 release gate 验收。
软截止保存真实定时器触发标记，防止 rollback 清理异常遮蔽 RESOURCE_DEFERRED；不把普通数据库错误冒充资源不足。
整体验收仍 OPEN，不宣称提速或生产通过；不进入 A4-3/B/C，不连接云端业务库。

## V1.4 A4-2 实验（不改变生产）

本轮只进行 A/B 安全保护成本、SQL/游标与窗宽的隔离比较，不开启生产开关，不部署或重跑业务任务。
实验目标必须同时验证 PG17 随机标记和物理 ID；Windows 运行冻结脚本时设置 `PYTHONUTF8=1`。
范围与公平对照见 [实验契约](docs/acceptance/v14_a4_2_experiment_contract.md)。
仅完成诊断不代表读取超时已修复；后续 A4-3、历史复用 B/C 均须再次批准。
安全反例与逐项验收见 [A4-2 结果](docs/acceptance/v14_a4_2_experiment_results.md) 和
[ADR](docs/design/adr_v14_a4_2_read_evidence.md)。E1/E2 淘汰，E3 未证明；
当前结论 `A4_2_NO_SAFE_WINNER`，不表示生产读取性能已通过，未完成测量仍明确列为 OPEN。
独立 A4-2 CI 使用专属 PG17；不能用旧提交的绿色 CI 代替最终 HEAD 结果。
本地 a6679c8 完整回归 2361 项及旧口径 1 万/10 万矩阵通过；后续实验修正的相关回归 124 项通过。
旧本地百万样本在计数核对阶段失败，尚无读取计时；最终代码改为全量快照游标核对且不提高 SQL 预算。
最终规模/读者矩阵以独立 CI 原始工件为准，不以该失败推断业务库错误或宣布性能通过。

## V1.4 读路径专项（阶段 A 待审，性能 OPEN）

A4-1 仅增加隔离基线诊断，不改生产读取、公式、发布或开关；
测量/复现/剩余门禁见 [A4-1 性能定位](docs/acceptance/v14_a4_baseline.md)。
专用 `A4-1 read baseline diagnosis` CI 串行执行 1 万、10 万、百万级，
其 SUCCESS 只代表诊断及 Golden 完成，不表示尚未实施的优化已经通过性能门槛。
最终主 CI 或专用 CI 未完成/失败时，代码验收仍 OPEN；A4-1 的边界不授权生产改造或阶段 B/C。

补算 API 与 Worker 会先检查完整日历：确认休市返回 `NO_TRADING_DAYS`，
日历缺失/不完整返回 `TRADE_CALENDAR_UNVERIFIED`，不创建候选、不启动预热。
旧队列执行时拒绝无效范围，保留 FAILED 原因，不伪报成功或发布。
隔离规则和冻结读基线见 [A0 记录](docs/acceptance/v14_read_baseline.md)。
`AB_MERGE_READ_ENABLED` 默认 false；新读仓储先仅供 `factors.trade_status` 选择，
语义/性能与门禁状态见 [阶段 A 审阅](docs/acceptance/v14_ab_read_closeout.md)。
启用新读取时按完整日历拆 SQL 窗口，全部输入收齐后才计算；不会按 5 日分别算 RPS/均线。
本轮不自动部署/重启服务/迁移/补算；Scheduler 继续保持停止，阶段 B 历史复用尚未开启。

## V1.3 候选写入整改

本轮已交付精确键查询、有界集合写入、批次取消保护及回归工具；不自动部署、迁移、重启 Worker/Scheduler 或重提任务。
基线与安全测量入口见 [V1.3 基线](docs/acceptance/v13_baseline.md)。
只能显式设置独立 loopback `TEST_DATABASE_URL`（数据库名以 `_test` 结尾）运行性能脚本；
不得复用云端业务库。结果见 [验收矩阵](docs/acceptance/v13_closeout.md)；
试运行与回退见 [操作手册](docs/runbooks/publication_v13_rollout.md)。
安全取消增加每批检查成本，不能把早期写入 SQL 减半当成最终总往返减半；性能整改仍为 OPEN。
本地完整 pytest 2169 项通过，后补测试单独记录；代码验收仍须最终提交的 CI 全部必需任务成功。
无需新增 migration，schema 仍为 `0058_data_publication`；本轮没有替用户重跑云端补算。

## 补算批次与操作明细（2026-10-19）

数据页的当前任务新增阶段内明细：读取、计算、范围核对、候选查询、正式结果核对和候选暂存，
展示当前批次/总批次、该步骤处理行数、步骤耗时、当前操作持续时间及最近 12 条处理记录。
历史任务的阶段内明细默认折叠，按需展开，不挤占最近任务列表。
输入读取不额外执行全表 COUNT，未知总批次/总行数显示 `--`；“本步骤百分比”不是整体任务进度。
阶段原有 `row_count` 可能仍为 0，应结合批次明细判断；候选处理包含预热范围，不等于最终发布行数。

Worker 的 `calculation batch` 日志记录步骤和批次开始/完成，`calculation activity` 随原任务心跳
记录正在等待的操作、批次、已完成行数和操作耗时（默认每 45 秒）；每次等待上报不会刷新业务推进时间。
页面保留现有 5 秒轮询，明细落库频率随心跳配置；时钟计时不代表数据库查询已经返回。
批次中间计数是处理证据，不是持久提交或续跑检查点，事务回滚时可以撤销，整体发布仍保持原子性。
最终发布事务持有任务锁时，独立明细写入可能暂缓；日志仍可观察各表发布操作，页面以最终发布状态为准。

本改动不优化候选查询性能、不提高 SQL 超时、不改变公式/预热/版本、不增加迁移或自动重跑。
正在运行的旧 Worker 不会热加载这些明细；待任务安全结束或取消后再重启 Worker，下一次任务生效。
本次开发不会为展示进度直接重启正在执行任务的 Worker，也不修改已有历史记录。

## 远程补算读取超时修复（2026-10-19）

交易状态、因子、市场、行业、题材、趋势和机会的 DataFrame 读取使用 PostgreSQL 服务端游标，
每批接收 5000 行，避免整个历史预热结果在一次缓冲读取中触发 SQL 超时。
读取完整结果后才运行原计算，日期、排序、公式、版本和发布范围不变；不是按 5000 行分别计算。
单次 FETCH 继续遵守原 SQL 超时，批间检查安全取消；不调大超时，不分段发布。
这只限制传输批量，不代表计算内存也只有 5000 行，云端数据库跨网传输仍可能较慢。

Worker 日志以 `calculation read` 记录固定查询名称、行数和耗时，不记录 SQL 参数或凭据。
数据库失败摘要可附 `query=trade_status.stock_daily`、`reason=STATEMENT_TIMEOUT` 等脱敏诊断，
补算失败元数据保留 `failed_stage`，原始数据预检阶段记录日志，不为展示进度而提前提交事务。
已有历史错误不回写；代码更新后须在无运行任务时重启 Worker，失败任务需显式重提。
无需新增迁移、清库或重新拉取 Raw；Scheduler 仍遵守下文的停止/审批要求。
复现证据及验证边界见 [补算读取超时验收](docs/acceptance/20261019_recalculation_read_timeout.md)。

## 计算引擎冷启动与安全入口 V1.2

网页日常操作不变：在“数据”页提交完整补算，独立 Worker 计算候选，通过质量校验后原子发布。
修复历史交易状态部分缺失的 object 布尔掩码、可空上市状态降级，以及机会计算 None/NaN/pd.NA
比较/布尔/rolling 异常。未知数据不会伪装为强信号，数值公式、权重、阈值和金融口径不变。

此次 Factor/Market/Sector/Theme/Trend/Signal/Opportunity 计算版本提升至 v2；TradeStatus 未变。
config_hash/algo_version 算法和旧历史身份不变。升级后旧 v1 不计当前就绪，可能暂时显示无当前结果；
旧排队身份漂移明确失败，须确认后重提。**不自动回算**，历史日期回补需单独批准。
这里“不自动回算”指本次交付不执行或添加历史迁移启动器，不是关闭既有调度逻辑的开关。
**部署时必须保持 Scheduler 停止**：既有 catchup 会把 v1→v2 视为分析缺口，恢复调度前须
批准具体日期范围、完成手动安全补算并核对其候选窗口及旧取消计划；不能直接重启调度来批量升级历史。
冻结研究/报告/账本不改写，来源不符继续拒绝执行。见
[版本与黄金样本决定](docs/design/cold_start_version_decision.md)。

旧 `recalc-factors/market/sectors/states` 与 `evaluate-signals` 现在永久拒绝直接写库，
退出码 1、`UNSAFE_DIRECT_DERIVED_WRITE_DISABLED`，不创建 Job/候选，也不静默替换参数。
下文旧命令示例仅为历史记录，不再可执行；此安全边界替代 V1.1“保留旧直写”的例外。
没有强制直写开关。终端管理员如明确需要**完整流水线**，可用：

```bash
python -m app.cli recalculate --start YYYY-MM-DD --end YYYY-MM-DD --no-evaluate-signals
```

默认开启信号后验，可显式关闭。此命令比旧单表计算范围更大；不支持按 signal_type/limit/eval_version/
entry_basis 等旧评价参数等价映射。普通网页用户无需终端。
`daily/sync-basic/backfill/validate-data/research-eval` 仍按原队列执行；Worker/Scheduler 是既有运行入口。
`data-job-diagnose/retention-inventory/check/indexes` 默认只读（indexes --apply 属显式运维写）；
`retention-run/reset-admin-password/provider-smoke-test` 属既有受控运维操作，不是派生重算后门。

不新增迁移，0058 保持原字节；不得新旧 Worker/CLI 混跑。部署前另行授权生产只读预检、备份恢复、
磁盘/WAL/Provider 容量及停旧 Writer。代码推送不等于迁移、部署或回补许可。
合成容量/一致性实验及 S01–S26 见
[容量报告](docs/acceptance/data_publication_capacity_v12.md)、
[专项验收](docs/acceptance/cold_start_cli_closeout_v12.md)。

## 派生发布可靠性 V1.1（2026-10-18）

网页操作方式不变，无需终端提交任务。补算先保存私有候选检查点，页面与下游继续读取旧的已发布结果；
完整请求范围逐日质量/版本/Hash 合格后，全部派生表与根任务 SUCCESS 一次事务发布。失败、取消或结果
待确认不会用候选替换旧结果；缺旧结果时明确无已发布数据。Raw 为事实数据，不因取消删除。
暖启动仍计算，但请求验证范围外的暖启动行不对外替换。

任务中心区分候选、已发布身份/时间、未替换旧结果，处理行数不等于发布行数。调度队列满/数据库暂不可用
登记补偿并显示错误码，默认 300 秒限速、最多 12 次后需人工处理。Scheduler 启动及每分钟检查补偿，
追补沿用原缺口/最大窗口规则；周末补上最近周六基础信息计划。取消计划不自动重提，配置变化/超窗口
不伪装完成；告警为最近整页刷新快照，刷新查看最新状态。

管理员只读诊断 `python -m app.cli data-job-diagnose --job-id <UUID>`，日常网页不需要运行；
不能凭心跳超时解锁，无网页强制解锁入口。见 [人工对账手册](docs/runbooks/data_job_manual_reconcile.md)。
用户限定本期网页操作：旧 recalc-* / evaluate-signals 单表直写 CLI 保留，但不受候选保护，
不得与网页数据任务或新旧 Worker 混跑。

0058 仅增加空候选/发布/调度表，不改原主键、旧历史和冻结 Artifact。上线先备份、停止旧 Scheduler/所有
Writer 并核验 SQL 已停，再维护窗口迁移与统一部署；本次提交不等于业务库迁移授权。默认发布上限
1000 万行、300 秒，超限保留旧结果、明确失败，不能分段偷发布。长期证据磁盘/WAL、真实年度规模和
Provider 负载需另行验收。见 [ADR](docs/design/data_job_publication_adr.md) 与
[可靠性收尾](docs/acceptance/data_queue_reliability_closeout.md)。本节替代下节的旧 Derived 物理发布语义，
其他 FIFO/取消/金融边界不变。

## 数据任务队列与安全取消（2026-10-18）

当前专项基线 `7babdd2`。可以连续提交不同日期/参数的数据任务；相同参数的活跃任务返回原 ID，
页面区分“已加入队列”和“已存在同参数任务”。六类数据任务仍全局串行，默认最多 100 条等待。
数据页新增当前执行、完整等待队列、历史/其他通道；等待时长从 started_at 计算，执行耗时优先用
execution_started_at，旧历史行回退原时间。接口 `/api/v1/jobs/queue` 不受最近 30 条历史挤出。

排队点“取消排队”立即结束；运行点“请求取消”并确认后，只表示已接受请求，仍显示“取消中”。
必须等当前 SQL/Provider 调用或计算块到安全点、回滚未提交事务及清理完成，才显示“已取消”并运行下一项。
已提交完整 Raw/Derived 保留，不清库、不自动续算；重提时仍走原完整性/PIT/版本门禁。
新格式派生结果在来源任务成功前不计入已就绪/覆盖统计，避免已取消的半完成阶段被展示为已就绪。
Catch-up 取消联动同步执行的内部补算；Dirty 取消重开且不增加失败重试数。

可选依赖：daily/backfill/recalculate/validate-data POST 可带 `depends_on_job_id`（既有顶层数据任务 ID）。
前置未结束时等待，只有前置 SUCCESS 才执行；FAILED/CANCELLED/PARTIAL/BLOCKED 导致消费者 BLOCKED。
任务不自动推测日期重叠依赖。若不指定依赖，后续补算仍必须通过 Raw 完整性门禁，失败不会伪装成功。

运行心跳与最近业务进度分开展示。默认 600 秒无进度、取消等待 120 秒仅告警，不意味着已停止。
数据和运行中 Research 的失联记录保守占用执行槽位，不再仅凭旧心跳自动释放。合法数据排队不会等 24 小时就失败。
必须确认旧 Writer 与数据库写事务已停止后，在另行批准的维护操作中人工对账；不能直接改 QUEUED 重放。
“执行结果待确认”表示数据库断连后无法证明旧 SQL 已停止，执行槽位仍阻塞；不是普通失败或取消成功。
此时取消返回 JOB_EXECUTION_UNCONFIRMED，需按验收说明人工核对，不能靠重复点取消解锁。
旧队列缺完整配置快照明确 FAILED/JOB_CONFIG_SNAPSHOT_MISSING，保留记录并要求重新提交，不补造历史身份。

配置位于 `config/app.yaml`：data_queue_capacity=100、data_statement_timeout_ms=300000、
data_lock_timeout_ms=5000、cancel_warning_seconds=120、progress_warning_seconds=600；
Provider request_timeout_seconds=30、max_attempts=3、retry_max_seconds=10。启动时拒绝无效或无界值。
SQL 超时只在任务/队列事务内生效；第三方调用和大计算块不提供抢占式硬取消。

升级需要先备份并安排维护窗口、停止旧 Scheduler 入队、等待/安全收尾所有旧 Writer，确认退出后再升级 0057，
统一部署 API/Worker/Scheduler 和前端。不要混跑旧 Worker，也不要让旧程序直接消费多条新队列。
0057 的普通索引构建会扫描历史任务并短暂阻塞写入；锁等待 5 秒、DDL 10 分钟超限整次失败，不偷偷清理数据。
优先保留增量 Schema 回滚应用；存在新格式活跃队列时拒绝 downgrade，需先冻结领取并人工对账。
本次代码交付不授权升级业务库或重启服务器。完整运维步骤、验证结果与 S01-S30 对照见
[专项验收与发布说明](docs/acceptance/data_queue_20261018.md)。下文旧里程碑中的互斥/过期说明是历史口径，
与本专项冲突时以本节为准。

本项目按 `docs/` 下两份 V1.0 Markdown 文档开发：

- `docs/股票机会发现系统_PRD_V1.0.md`
- `docs/股票机会发现系统_系统设计_V1.0.md`

当前实现范围：Milestone 0 到 Milestone 17。包括数据可靠性、PIT 可交易性、题材与机会池、Research 验证层、Portfolio Backtest、Performance、Experiment、Walk-forward/OOS、管理员 Session 鉴权、Vue/Nginx/Compose 部署、智能研究工作台、不可变研究报告与冻结证据离线复核，以及人工确认的独立决策与 PAPER 模拟账本。

已在 2026-09-01 增加 Milestone 8 数据可靠性改造：历史股票池 Point-in-Time、动态日线覆盖率检查、行业历史成分有效期、原始表 NULL upsert 保护、dirty range 向后重算、因子/市场/行业计算版本追踪。2026-09-02 追加数据拉取链路优化：Raw 数据按数据集完整性恢复、基础信息前置校验、Provider 日志独立事务、Tushare 进程级限流和指数区间拉取。

当前网页显示名称为“空间”。

## UI 视觉升级 V1（业务基线不变）

视觉以独立原型为参考，生产改动仅位于 `frontend/src/style.css`：深蓝导航、浅色卡片、
统一表单/表格与窄屏排版。八个主导航、全部次级页面、按钮/文案/条件、接口与图表数据不变；
没有新增搜索、通知、快捷键或任何交易功能，也不启用 PAPER/LLM，不需要数据库迁移。
功能冻结 SHA、逐控件清单与验收记录见 [UI 交付记录](docs/ui-upgrade/UI-2_delivery.md)。
`node scripts/ui_visual_integrity.cjs` 校验本轮 74 个受保护前端文件与冻结提交逐字节一致；
该门禁用于本轮 UI-only 分支，不是未来业务功能变更的通用许可。
额外浏览器对照运行真实 `App.vue`，所有 API 使用带标记的合成验收数据，不访问业务库。
独立 `ui-visual-acceptance` CI 仅在 UI 分支推送及该分支向 master 的 PR 上运行，使用
Node 22、临时 Playwright 1.64.0 和匹配 Chromium；原 `test` Job 完整保留。
干净 checkout 可在仓库根目录依次复现（需要 Node 22，安装浏览器需要网络及系统库）：

```bash
git cat-file -e 0136ee9e03727314102cc041d52dd488cca50def^{commit}
npm --prefix frontend ci
npm --prefix frontend run test:coverage
npm --prefix frontend run build
node scripts/ui_visual_integrity.cjs
node scripts/ui_visual_integrity.cjs --self-test
UI_ACCEPTANCE_TEMP=$(mktemp -d)
npm install --prefix "$UI_ACCEPTANCE_TEMP/tooling" --no-save --package-lock=false playwright@1.64.0
export PLAYWRIGHT_MODULE="$UI_ACCEPTANCE_TEMP/tooling/node_modules/playwright"
export PLAYWRIGHT_BROWSERS_PATH="$UI_ACCEPTANCE_TEMP/browsers"
node "$PLAYWRIGHT_MODULE/cli.js" install --with-deps chromium
export BROWSER_ARTIFACT_DIR="$UI_ACCEPTANCE_TEMP/evidence"
node scripts/ui_visual_browser.cjs
node scripts/m16_6_browser_smoke.cjs
node scripts/m17_browser_smoke.cjs
git diff --check
```

已有 Chrome 时可显式设置 `PLAYWRIGHT_CHANNEL=chrome`，不是缺 Chromium 后自动跳过或回退。
新脚本只启动 `127.0.0.1` 上的临时 Vite，退出时关闭浏览器、停止 Vite 并验证端口释放。
默认产物为 `frontend/coverage/ui-visual/<HEAD>/`；设置 `BROWSER_ARTIFACT_DIR` 可输出仓库外。
CI 的 `ui-visual-acceptance-<完整 SHA>` Artifact 保存 `<SHA>/result.json`、逐状态
前后 JSON、`index.md`、`screenshots.json`、PNG 和日志，失败也上传，保留 14 天。
完整截图与覆盖边界见 [验收证据索引](docs/ui-upgrade/UI-3_acceptance_evidence.md)。
不提交 PNG、依赖安装目录或构建产物；`--publish-summary` 仅在浏览器完整通过后将实际结果
写入 `docs/ui-upgrade/UI-2_browser_summary.json`，不手填通过数。先运行 coverage，再运行浏览器，
避免 coverage 清理默认产物目录。CI 产物的同 SHA 结果优先于历史或本地汇总。

## M17.1.2 停复牌描述兼容修复

0056 将 `stock_suspend_daily.suspend_timing` 从 VARCHAR(32) 无损扩大为可空 TEXT；
2024-09-13 真实只读取证确认存在 35 字符描述，见 `docs/acceptance/M17_1_2_suspend_audit.md`。
本轮分批交付中；不代表业务库已升级或真实回填验收已完成。生产操作须单独批准。
部署与单日回填步骤见 `docs/acceptance/M17_1_2_suspend_runbook.md`，
逐项测试与精确 CI 身份见 `docs/acceptance/M17_1_2_closeout.md`；最终结论以同 HEAD 完整 CI 为准。
降级遇到超过 32 字符的描述会拒绝，不应删除或截断历史数据来强行回退。
停牌描述空值/NaN/空白统一为 NULL，合法长文本原样保存；非法类型、主键和错日快照
会记录质量 ERROR 并拒绝，不能当成无停牌的成功空响应。其他 Raw/策略/账本口径不变。

## M17.1.1 历史任务血缘保护与验收

修复通用清理误删仍被衍生结果或冻结观察引用的 Job。0054 为类型化来源增加约束和索引，
0055 增补冻结候选的 GIN 引用检查及写入锁，不重写旧快照；已在 0054 的库仍需 upgrade head。
不补造旧任务或改写财务记录。`config/app.yaml` 的 `retention.job_deletion_enabled`
默认 false；未单独审批前不要开启。A 批 `44578b7` / CI `38679638700`、
B 批 `4cbb86d` / CI `38682664315` 均完整通过；
引用、并发决策见 `docs/M17_1_1_retention_decisions.md`。B 批新增只读预检、失证诊断、
百万行 EXPLAIN/预算与恢复流程。最终验收、36 项对照及同 HEAD 自动回执见
`docs/M17_1_1_closeout.md`，必须核对最终整套 CI SUCCESS，不代表已部署到业务库。
操作见 `docs/M17_1_1_retention_runbook.md`：先 retention-inventory / retention-indexes，
线上经审批预建并发索引再 upgrade head；升级后 retention-check 默认只读，--details 仅运维查看。
首次 Job 删除必须同时开启配置并执行 retention-run --confirm；不要复制旧无保护删除 SQL。

## M17.1 数据就绪整改与验收

M17.1 的 P1 闭区间/历史依赖修复及隔离连续运行演练已通过分批完整 CI；
最终交付必须再核对与 HEAD 一致的完整 CI SUCCESS，见 `docs/M17_1_closeout.md` 的 36 项对照。
直接脏区间只阻断与目标日相交的未结清记录；
历史修正仍通过真实计算任务、版本和依赖时序校验，不能凭不相交或 RESOLVED 就跳过过期指标。
`SOURCE_DIRTY_RANGE_INVALID` 需要排查非法区间；`SOURCE_DERIVED_STALE` 需要使用现有补算任务
从最早相关修正日到最新 Raw 完整修复，再手动重试。不要删除脏记录、成交或 NAV。
没有新 migration、没有替你修改业务库或开启自动运行，详情见 `docs/M17_1_closeout.md`。
P2 已交付账户升级策略、容量盘点/设计和依赖审计。账户继承/资金迁移、监控 API/预警 UI、
依赖库升级明确延期，不是已上线功能。npm 告警仍存在；仅将开发前端默认监听收紧为 127.0.0.1。
部署时等待活跃业务任务安全结束，再统一重启 API、Worker、Scheduler，避免旧进程仍使用单边判断。

## M17 验收与启用

M17 A→F 已依次完成并于 2026-10-15 验收封版，默认关闭。最终功能提交 `ad38b7e` 的
[完整 CI](https://github.com/sssssssssh/ssh_stock/actions/runs/38663846267) 已通过：
隔离 PostgreSQL 17 完整 1641 项 pytest（88% 覆盖率）、Ruff、0053 迁移、Docker、
122 项前端测试及 1440/390 浏览器。
F 包含任务执行、可选调度、取消、恢复、保留保护及真实 1/30/250 日逐日推进性能验证。
页面可查看决策证据、账户账本、冻结净值图及后验复盘；
手动结算/复盘只入队，必须有独立 Worker 才会执行。
`POST /api/v1/decisions/proposals/{id}/approve` 必须提供 request_id、Decimal 字符串
target_weight 及 `confirmed: true`；未开启 PAPER 时统一拒绝写入。该操作只生成模拟委托，
不代表成交，仍需目标日完整 EOD 就绪后事后模拟；自动推进须按下方灰度顺序显式开启。
源数据或计算身份不完整、存在未修复 dirty range、Raw 更新晚于因子时会拒绝生成草案。
WATCH 和草案本身不产生订单；修正历史数据不会覆写旧决策证据。
新增迁移 `0053_m17_decision_paper_foundation`，只建独立决策/模拟账本表，不复制回测数据、
不拉取行情、不计算因子、不自动产生模拟订单。本轮开发未升级你的业务数据库。
`config/paper.yaml` 所有开关默认关闭；人工确认是唯一批准模式，`auto_approve=true` 被拒绝。
现有审批 API 不创建成交；PAPER Worker/Scheduler 已接入，默认不启用自动推进。账户配置创建后冻结，
初始资金仅入账一次，不支持入出金；历史数据修正标记复核，不删除流水重算。
迁移有 M17 历史数据时拒绝降级，应关闭功能保留证据，不得清空流水以强行回滚。
阶段设计、52 项验收与遗留依赖安全风险见 `docs/M17_design_decisions.md`、`docs/M17_release_acceptance.md`。
A 已通过隔离 PostgreSQL 17 的 1420 项完整后端测试、Ruff、迁移及前端历史回归；
[A CI](https://github.com/sssssssssh/ssh_stock/actions/runs/38501965762)、
[B CI](https://github.com/sssssssssh/ssh_stock/actions/runs/38506248886)、
[C CI](https://github.com/sssssssssh/ssh_stock/actions/runs/38509773000)、
[D CI](https://github.com/sssssssssh/ssh_stock/actions/runs/38514217405)、
[E CI](https://github.com/sssssssssh/ssh_stock/actions/runs/38528878133)。

### 决策与模拟的启用顺序

先确认当前发布的完整 CI 已通过，并备份业务库（备份保存在仓库外）。按本文现有部署流程
升级到 Alembic head；`python -m alembic upgrade head` 只升级结构，0053 不生成任何模拟数据。
执行 `python -m alembic current` 和 `python -m alembic heads`，应同为当前 HEAD；M17.1.1 为 0055。
开发过程没有替你迁移、清空或补算业务数据库。

修改 `config/paper.yaml`；首次只开启主功能，保留人工操作：

```yaml
paper:
  enabled: true
  auto_advance: false
  auto_approve: false
  scheduler_interval_seconds: 300
  max_history_bytes: 33554432
  # 保留文件原有 policy 与 decision；decision.daily_observation_enabled 仍为 false。
```

这是需要修改的字段示例，不应删除原文件的策略/风控配置。完成后重启 API 和 Worker。
已配置 Python 环境和依赖时，按原启动章节启动 API；另开终端，在项目根目录执行：

```powershell
$env:PYTHONPATH = 'backend'
python -m app.cli worker
```

API 只入队；终端看到任务已接受，不代表已完成。前端“决策与模拟”中可查看阶段、
运行耗时、完成总耗时、错误码、取消状态和分页历史。关闭浏览器不停止 Worker。
Worker 被异常中止时，重启后按既有心跳超时恢复为 FAILED；正在持有账户锁的任务不会误恢复。

1. 先同步基础信息和未来交易日历，拉取当前所需 Raw，再完成 Derived/机会池补算。
2. 登录“空间”，创建独立 PAPER 账户，填写资金/基准/风控；默认 PAUSED，需人工激活。
3. 收盘后为 T 日生成观察，选股票保存 WATCH/拟买入/拟减仓/拟退出草案；可选择本人冻结报告。
4. 拟交易须人工勾选确认，且必须在实际下一交易日开盘前批准。审批仅产生模拟委托。
5. 目标日完整盘后数据就绪后，点击“结算下一交易日”。Worker 事后回放开盘并冻结日终账本。
6. 在“执行与账本”查看审批、委托、阻断、成交、可卖数量及结算复核状态；复盘选择 1/5/20 个真实交易日窗口。

账户从下一尚未开盘的真实交易日开始；历史日期不能补填审批。WATCH/拒绝的后验观察收益
不进入 NAV。暂停后需恢复并显式逐日补齐，或关闭旧账户新建；不能直接跳到最新日期。
同一个任务的重复请求不会重复扣费。FAILED/CANCELLED 后，确认原因已解决，再点击结算提交
新请求；原任务及其审计保留。取消正在执行的任务会在提交前回滚整天账本，已成功任务不能取消。

单账户人工结算验收后，才可显式设置 `auto_advance: true`，然后运行/重启 Scheduler：

```powershell
$env:PYTHONPATH = 'backend'
python -m app.cli scheduler
```

Scheduler 每 300 秒检查当天盘后就绪和账户连续性，只为 ACTIVE 账户入队；不会批准草案。
可单独开启 `decision.daily_observation_enabled: true`，仅生成只读规则观察。首次日终结算尚未
完成时，当日观察等待下一个调度周期；暂停账户不自动推进。
Docker 部署继续使用本文 Compose 的 migration/backend/worker/scheduler/frontend 五服务；
修改配置后重建并重启相应服务，正式网页由 Nginx 提供，Node 22 用于前端构建与验收。

### 模拟任务故障处理

- `SOURCE_*`：补齐数据、版本和计算质量后手动重试；不会用旧价格或空结果假装完成。
- `PAPER_DAY_GAP`：先补最早未结算的开放日，按界面“下一结算”顺序逐日推进。
- `PAPER_SOURCE_DRIFT` / `REVIEW_REQUIRED`：查看来源和审计，保留已冻结 Fill/Ledger/NAV。
  不删除旧账重跑；确认旧账户影响后关闭并新建账户。手动结算、复盘和调度会检测历史补录漂移。
- `CORPORATE_ACTION_UNSUPPORTED`：当前政策失败关闭；核对复权变化，保留旧账，停止该账户继续推进。
- `PAPER_WORKER_HEARTBEAT_TIMEOUT`：重启 Worker、确认旧进程已退出，再手动提交新任务。
  失败路径没有半天账本；丢失提交响应时，已提交的 SUCCESS 不会被改为 FAILED。
- `PAPER_HISTORY_CAPACITY_EXCEEDED`：先检查账户历史规模，再按内存条件调整字节预算和
  `decision.max_source_rows`；前端超过 2000 点停止绘图，原冻结明细仍可分页读取。

关闭 `paper.enabled` 和两个自动开关并重启服务，可安全停止功能、保留历史只读。已有 M17 历史
时迁移拒绝降级，不能通过清空历史强行回滚。恢复数据库必须使用事先核对的整库备份，保留
账户/事件/订单/成交/账本/持仓/NAV/复盘及 PAPER JobRun 的一致集合；不要拼接不同日期的备份。
详细验收、容量测量和依赖风险记录见 `docs/M17_release_acceptance.md`。

2026-09-15 开始按全量优化规划分 Phase 推进。Phase 1 已将因子、市场、行业、状态和信号范围重算改为 authoritative replace-slice：重算范围内不再成立的旧结果会删除，仍成立的信号保留原 `signal_id`，删除信号时级联清理后验评价。

## 已实现

- Python 3.12 + FastAPI 后端骨架
- SQLAlchemy 2.x 数据模型
- Alembic 数据库迁移
- 外部 PostgreSQL 17 数据库；Docker Compose 运行应用服务
- Pydantic Settings + YAML 配置加载
- MarketDataProvider 抽象
- TushareProvider，token 只从环境变量读取
- stock_basic / trade_calendar / stock_daily / stock_adj_factor / stock_daily_basic / index_daily 入库服务
- sync-basic / backfill / recalculate 三段式任务：基础信息、原始行情、分析计算分开运行
- daily / scheduler CLI 保留收盘后一体化日更流水线
- job_run 与 provider_api_log 运行日志
- P0 原始数据质量检查
- stock_factor_daily 因子表
- Factor Engine：复权 OHLC、MA、收益率、斜率、ATR、突破、higher-low、回撤、趋势效率、Eligible Universe、RPS
- market_daily 市场温度表：Market Score、Regime、市场宽度、涨跌家数、新高新低、成交额活跃度
- sector / sector_member / sector_factor_daily 行业表：行业元数据、行业成分、Sector Heat、Heat Momentum、Lifecycle
- recalc-market / recalc-sectors CLI，并已接入 daily / recalculate
- stock_state_daily 趋势状态表：RightSideScore、TrendScore、S0-S6、OpportunityScore
- strategy_signal 策略信号表：RIGHT_SIDE_NEW、TREND_ENTER、MAIN_UP_ENTER、TREND_DECAY、LEADER_BREAKOUT
- recalc-states CLI，并已接入 daily / recalculate
- signal_forward_eval 后验评估表
- evaluate-signals CLI：计算信号后 5/10/20/60 个交易日收益、MFE20、MAE20
- Dashboard / Stocks / Sectors / Research REST API
- Vue 3 + TypeScript + Vite + ECharts 前端
- pytest 单元测试与 API 集成测试

## 先判断你的数据库环境

### 场景 A：你用云端 PostgreSQL

你已经有云端 PostgreSQL，例如 PG17。

这种情况下：

- Docker Compose 不提供 PostgreSQL 服务
- 只需要在 `.env` 里填写云端 `DATABASE_URL`
- 仍然需要执行 `python -m alembic upgrade head` 创建业务表

`.env` 示例：

```dotenv
DATABASE_URL=postgresql+psycopg://用户名:密码@云数据库地址:5432/数据库名
TUSHARE_TOKEN=你的TushareToken
TUSHARE_HTTP_URL=https://fastapic.stockai888.top
TUSHARE_MIN_INTERVAL_SECONDS=1.5
API_HOST=127.0.0.1
API_PORT=8000
APP_TIMEZONE=Asia/Shanghai
LOG_LEVEL=INFO
```

如果云数据库要求 SSL，使用：

```dotenv
DATABASE_URL=postgresql+psycopg://用户名:密码@云数据库地址:5432/数据库名?sslmode=require
```

### 场景 B：你用本机已安装的 PostgreSQL

你电脑上已经安装并启动了 PostgreSQL。

这种情况下：

- Docker Compose 不提供 PostgreSQL 服务
- 只需要把 `.env` 的 `DATABASE_URL` 指向本机 PostgreSQL
- 仍然需要执行 `python -m alembic upgrade head` 创建业务表

`.env` 示例：

```dotenv
DATABASE_URL=postgresql+psycopg://stock:stock@127.0.0.1:5432/stock_db
TUSHARE_TOKEN=你的TushareToken
TUSHARE_HTTP_URL=https://fastapic.stockai888.top
TUSHARE_MIN_INTERVAL_SECONDS=1.5
API_HOST=127.0.0.1
API_PORT=8000
APP_TIMEZONE=Asia/Shanghai
LOG_LEVEL=INFO
```

### 没有 PostgreSQL 时

先准备可访问的 PostgreSQL 17 实例，再填写 `.env`；当前 Compose 不包含数据库服务。

## 第一次启动流程

### 1. 复制环境变量文件

```powershell
Copy-Item .env.example .env
```

作用：生成本机私有配置文件。

什么时候跳过：如果你已经有 `.env`，不要重复覆盖，直接编辑现有 `.env`。

### 2. 编辑 `.env`

必须填写：

```dotenv
DATABASE_URL=你的数据库连接
TUSHARE_TOKEN=你的TushareToken
TUSHARE_HTTP_URL=https://fastapic.stockai888.top
TUSHARE_MIN_INTERVAL_SECONDS=1.5
```

说明：

- `DATABASE_URL` 控制 Alembic、API、CLI 连接哪个数据库。
- `TUSHARE_TOKEN` 用来调用 Tushare 代理接口。
- `TUSHARE_HTTP_URL` 是 Tushare SDK 的代理 API 地址，当前使用 `https://fastapic.stockai888.top`。
- `TUSHARE_MIN_INTERVAL_SECONDS` 控制整个后端进程内每次 Tushare 请求之间的最小间隔，默认 `1.5` 秒。代理频繁断开时可以改成 `2` 或 `3`；确认不限流时可以改成 `0` 关闭节流。
- `.env` 不会进入 Git，不要把密码写进 README 或代码。

本项目使用代理版 Tushare 初始化方式：先执行 `ts.set_token(TUSHARE_TOKEN)`，再执行无参数 `ts.pro_api()`，最后把 SDK 内部请求地址改为 `TUSHARE_HTTP_URL`。这段逻辑集中在 `backend/app/providers/tushare_provider.py`，业务服务不要直接调用 `tushare`。

如果你曾经在系统环境变量里单独设置过 Tushare SDK 自己使用的 token，建议删除或确保它和 `.env` 里的 `TUSHARE_TOKEN` 一致。项目代码会显式调用 `ts.set_token(...)`，但保留旧的系统级 token 容易让排查变复杂。

### 3. 安装 Python 依赖

推荐普通安装：

```powershell
python -m pip install -r requirements-dev.txt
```

作用：安装运行、开发和测试依赖。

什么时候跳过：同一台电脑已经安装过，且 `requirements*.txt` 没变，可以跳过。

也可以使用 editable 安装：

```powershell
python -m pip install -e .[dev]
```

作用：把当前项目以开发模式安装到 Python 环境。频繁开发 Python 包时更方便。

### 4. 设置 PYTHONPATH

```powershell
$env:PYTHONPATH = "backend"
```

作用：让 Python 能找到 `backend/app` 里的 `app` 包。

什么时候跳过：

- 如果你使用的是 `uvicorn --app-dir backend` 启动 API，可以不设置。
- 如果你已经执行过 `python -m pip install -e .[dev]`，多数情况下也可以不设置。
- 如果执行 `python -m app.cli ...` 提示找不到 `app`，就必须设置。

### 5. 检查数据库

确认外部 PostgreSQL 已运行，且 `.env` 的 `DATABASE_URL` 可从宿主机访问。当前 Compose 不负责启动数据库。

### 6. 自动建表

```powershell
python -m alembic upgrade head
```

作用：读取 `.env` 里的 `DATABASE_URL`，自动在目标 PostgreSQL 里创建或升级业务表。

什么时候跳过：

- 第一次连接一个新数据库时不能跳过。
- 后续代码没有新增 migration 时可以跳过。
- 拉到新代码后如果 `migrations/versions/` 有新增文件，需要再执行一次。

当前会创建这些表：

- `stock_basic`
- `trade_calendar`
- `stock_daily`
- `stock_adj_factor`
- `stock_daily_basic`
- `index_daily`
- `job_run`
- `provider_api_log`
- `stock_factor_daily`
- `market_daily`
- `sector`
- `sector_member`
- `sector_factor_daily`
- `stock_state_daily`
- `strategy_signal`
- `signal_forward_eval`
- `data_quality_daily`
- `data_dirty_range`

### 7. 启动 API

```powershell
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

作用：启动后端 HTTP 服务。

启动后检查：

```text
http://127.0.0.1:8000/health
```

查看系统数据状态：

```text
http://127.0.0.1:8000/api/v1/system/status
```

什么时候跳过：如果你只想跑 CLI 同步数据，不需要打开 API，可以跳过。

如果你像之前一样使用 `9034` 端口启动，命令改成：

```powershell
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 9034
```

对应检查地址就是：

```text
http://127.0.0.1:9034/health
http://127.0.0.1:9034/api/v1/system/status
```

如果 Windows 启动 8000 端口时报 `WinError 10013` 或提示端口绑定权限不允许，可以直接改用 9034；同时把 `frontend/.env` 里的 `VITE_API_PROXY_TARGET` 改成 `http://127.0.0.1:9034`。

注意：`/` 根路径没有页面，直接打开会返回 404。后端健康检查用 `/health`，前端页面用下面的 Vite 地址。

### 8. 启动前端

第一次进入前端目录需要安装依赖：

```powershell
cd frontend
npm install
```

作用：安装 Vue、Vite、ECharts 等前端依赖。

什么时候跳过：同一台电脑已经执行过，且 `frontend/package-lock.json` 没变化，可以跳过。

启动前端：

```powershell
npm run dev
```

默认打开：

```text
http://127.0.0.1:5173
```

前端默认把 `/api` 代理到 `http://127.0.0.1:9034`。如果你的后端跑在 8000，把 `frontend/.env.example` 复制为 `frontend/.env` 后修改：

```dotenv
VITE_API_BASE_URL=/api/v1
VITE_API_PROXY_TARGET=http://127.0.0.1:8000
```

## 常用命令

### 检查配置是否读到

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli check-config
```

作用：脱敏显示当前读取到的 `.env` 路径、数据库连接是否存在、Tushare token 是否存在、token 长度、首尾掩码、Tushare 代理地址和请求最小间隔。

如果 `tushare_token_length` 明显不是你预期的长度，通常是 `.env` 中 `TUSHARE_TOKEN` 填错、复制了额外内容、带了多余空格/引号，或者填成了其他平台的 token。如果 `tushare_http_url` 不是 `https://fastapic.stockai888.top`，说明代理地址没有按当前项目要求加载。如果 `tushare_min_interval_seconds` 太小，历史回填时可能更容易触发代理限流或瞬断。

### 检查 Tushare token 是否可用

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli check-tushare
```

作用：调用一个很小的 Tushare `trade_cal` 请求，确认 token 是否能被 Tushare 服务端接受。

如果返回类似 `token无效` 或 Tushare 错误码 `40101`，说明当前 `.env` 里的 token 没有被 Tushare 接受。此时先去 Tushare Pro 个人中心重新复制 token，只复制 token 本身，不要复制说明文字、前后空格或换行。

### 常见报错处理

如果 `daily` 报 SQLAlchemy 链接 `https://sqlalche.me/e/20/e3q8`，先看报错前面的真实错误：

- 检查迁移版本时分别执行 `python -m alembic current` 和 `python -m alembic heads`；正常情况下两者一致。不一致时执行 `python -m alembic upgrade head`，再运行 `python -m alembic current` 确认。不要依赖文档中硬编码的 revision 名称，始终以 `alembic heads` 为准。
- 如果看到 `number of parameters must be between 0 and 65535`，说明旧代码一次性 upsert 行数太多；当前代码已经把 `upsert_rows` 改为自动分批写入。
- 如果 `sector_factor_daily rows=0` 但任务成功，通常是因为数据库只有单日行情，Eligible Universe 需要历史 lookback。先做历史回填，再重算行业热度。

如果前端任务状态显示失败，并且错误中包含 `SSLEOFError`、`UNEXPECTED_EOF_WHILE_READING` 或 `Max retries exceeded with url: /trade_cal` / `/stock_basic`，通常是 Tushare 代理 HTTPS 连接被中途断开，不是数据库重复或建表问题。当前 `TushareProvider` 已对 `requests` 网络异常做 3 次自动重试，并默认在每次 Tushare 请求之间等待 `TUSHARE_MIN_INTERVAL_SECONDS=1.5` 秒；如果仍失败，可以把 `.env` 改成 `TUSHARE_MIN_INTERVAL_SECONDS=2` 或 `3`，重启后端后再重新点击“拉取数据”。可以先执行：

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli check-tushare
```

如果 `check-tushare` 返回 `tushare_ok=true`，说明 token 和代理当前可用。

### 健康检查

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

### 同步某一天数据

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli daily --trade-date 2026-08-25
```

作用：调用 Tushare，执行指定交易日的完整收盘后流水线。

会同步：

- 交易日历
- 股票基础信息
- A 股日线
- 复权因子
- 每日指标
- 指数日线
- 申万行业元数据
- 申万行业成分

随后会自动计算：

- `stock_factor_daily`
- `market_daily`
- `sector_factor_daily`
- `stock_state_daily`
- `strategy_signal`

什么时候使用：你想对某一个交易日执行“拉取 + 计算”的完整日更任务时使用。

什么时候跳过：如果你只是启动 API 看服务是否能跑，或者只想拉原始数据、不想计算，可以跳过。只拉原始数据时用下面的 `sync-basic` + `backfill`。

### 同步基础信息

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli sync-basic
```

作用：只调用 Tushare 同步股票基础信息、申万行业元数据和申万行业成分。

会同步：

- `stock_basic`
- `sector`
- `sector_member`

不会计算：

- `stock_factor_daily`
- `market_daily`
- `sector_factor_daily`
- `stock_state_daily`
- `strategy_signal`

什么时候使用：第一次建库、Tushare 股票状态变化后，或者前端拉原始数据前发现 `stock_basic` 缺失时使用。这个任务容易受 Tushare 基础资料接口影响，已经和原始行情回填、因子计算拆开。

### 历史回填

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli backfill --start 2021-01-01 --end 2026-08-25
```

作用：按交易日循环同步历史原始行情数据。

会同步：

- 交易日历
- A 股日线
- 复权因子
- 每日指标
- 指数日线

不会同步：

- 股票基础信息
- 行业元数据
- 行业成分

不会计算：

- 个股因子
- 市场温度
- 行业热度
- 趋势状态
- 策略信号
- 信号后验

什么时候使用：第一次初始化历史数据库时使用。

注意：历史回填会比较慢，也会消耗 Tushare 调用额度。回填前必须先完成“同步基础信息”，否则无法建立 Point-in-Time 股票池。回填同一日期范围时，已经完整并通过质量校验的 Raw 数据集会跳过，避免重复拉取。回填完成后如需更新总览、行业热度和股票池，再执行 `POST /api/v1/jobs/recalculate` 或下面的补算命令。

### 重算因子

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli recalc-factors --start 2026-08-25 --end 2026-08-25
```

作用：从数据库中的 `stock_daily`、`stock_adj_factor`、`stock_basic`、`index_daily` 读取数据，计算并写入 `stock_factor_daily`。

什么时候使用：

- 你已经同步过原始行情，想单独重算因子。
- 修改了 `config/strategy.yaml` 中的 universe / factor 参数。
- 新增或修复因子计算逻辑后，需要回填历史因子。

注意：`backfill` 当前只拉原始数据，不会自动调用因子、市场温度、行业热度、趋势状态和策略信号计算；手动 `recalc-factors` 主要用于补算或重算个股因子。`daily` 仍保留完整日更流水线。

### 重算市场温度

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli recalc-market --start 2026-08-25 --end 2026-08-25
```

作用：从数据库中的 `stock_factor_daily`、`stock_daily`、`index_daily` 读取数据，计算并写入 `market_daily`。

什么时候使用：

- 已经有原始行情和个股因子，想单独重算 Market Score / Regime。
- 修改了 `config/strategy.yaml` 中 `market` 或 `benchmark` 参数。
- 修复市场温度算法后，需要回填历史市场状态。

注意：市场温度依赖 `stock_factor_daily`，所以如果你刚改过因子逻辑，先执行 `recalc-factors`。

### 重算行业热度

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli recalc-sectors --start 2026-08-25 --end 2026-08-25
```

作用：从数据库中的 `sector_member`、`stock_factor_daily`、`index_daily` 读取数据，计算并写入 `sector_factor_daily`。

什么时候使用：

- 已经同步过行业元数据、行业成分和个股因子，想单独重算 Sector Heat。
- 修改了 `config/strategy.yaml` 中 `sector` 或 `benchmark` 参数。
- 修复行业热度或生命周期算法后，需要回填历史行业热度。

注意：行业热度依赖 `sector`、`sector_member` 和 `stock_factor_daily`。如果行业表没有数据，先执行一次 `python -m app.cli sync-basic` 或在页面点击“同步基础信息”，让系统同步行业元数据和成分。

### 重算趋势状态和策略信号

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli recalc-states --start 2026-08-25 --end 2026-08-25
```

作用：从数据库中的 `stock_factor_daily`、`market_daily`、`sector_member`、`sector_factor_daily` 和历史 `stock_state_daily` 读取数据，计算并写入 `stock_state_daily` 和 `strategy_signal`。

什么时候使用：

- 已经完成原始行情、个股因子、市场温度和行业热度计算，想单独重算 S0-S6。
- 修改了 `config/strategy.yaml` 中 `right_side` 或 `trend` 参数。
- 修复状态机或信号规则后，需要回填历史状态和信号。

注意：如果数据库只有单日行情，系统会先生成基础状态；RIGHT_SIDE_NEW 等信号通常需要足够历史 lookback 才会出现。

### 评估信号后验收益

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli evaluate-signals --signal-type RIGHT_SIDE_NEW
```

作用：读取 `strategy_signal` 和 `stock_factor_daily`，计算信号后 5/10/20/60 个交易日收益、MFE20、MAE20，并写入 `signal_forward_eval`。

什么时候使用：

- 已经完成历史回填，并且 `strategy_signal` 中有信号。
- 想查看某类信号的真实后验表现。
- 修改信号规则后，需要重新评估历史信号。

注意：后验评估只写入 `signal_forward_eval`，不会反写当日因子、状态或信号表，避免未来函数。

### 常用 API

```text
GET /api/v1/dashboard/summary
GET /api/v1/system/data-coverage?start=&end=&limit=
GET /api/v1/sectors/heat?trade_date=&level=L1&sort=heat_score&limit=30
GET /api/v1/sectors/{sector_id}?trade_date=
GET /api/v1/sectors/{sector_id}/history?start=&end=
GET /api/v1/stocks/right-side?trade_date=&new_only=true&limit=50
GET /api/v1/stocks/trends?trade_date=&states=S4,S5&limit=50
GET /api/v1/stocks/decay?trade_date=&limit=50
GET /api/v1/stocks/{ts_code}/overview?trade_date=
GET /api/v1/stocks/{ts_code}/history?start=&end=
GET /api/v1/stocks/{ts_code}/factors?start=&end=
GET /api/v1/stocks/{ts_code}/realtime-kline?days=180
GET /api/v1/research/signals/stats?signal_type=RIGHT_SIDE_NEW&algo_version=v1.1
GET /api/v1/research/signals/buckets?signal_type=RIGHT_SIDE_NEW&bucket_field=opportunity_score
GET /api/v1/jobs?status=success&job_type=daily&limit=20&offset=0
POST /api/v1/jobs/daily
POST /api/v1/jobs/sync-basic
POST /api/v1/jobs/backfill
POST /api/v1/jobs/recalculate
POST /api/v1/jobs/validate-data
```

`/api/v1/system/data-coverage` 用来查看已经拉取了哪些交易日，以及每个交易日在核心数据表里的行数。前端“数据”页面的“数据覆盖”面板已经接入这个接口。
不传 `limit` 时会返回数据库里全部已拉取交易日；传入 `start` / `end` 时只返回日期范围内的已拉取交易日；传入 `limit` 时只截取指定条数且不设置后端最大上限。

前端已经改为带目录的页面切换结构，左侧目录包含：

- `总览`：市场核心指标、市场分布图、行业热度图、信号后验统计。
- `数据`：基础信息同步、原始行情拉取、分析补算、当前任务、最近任务、覆盖日历和覆盖明细表。
- `长线`：右侧池、趋势池和行业热度列表。
- `短线`：衰退/风险池、策略信号计数和行业短线动量。

长线股票池和短线风险池里的股票代码可以点击查看实时 K 线。该功能调用 `GET /api/v1/stocks/{ts_code}/realtime-kline?days=180`，后端实时从 Tushare 查询最近 180 个自然日的日 K 数据，返回前端绘制 K 线和 MA5 / MA20 / MA60，不写入本地数据库。180 个自然日通常覆盖约 120 个交易日，适合观察中期趋势；页面也提供 90 / 180 / 365 日切换。

如果页面出现目录按钮像浏览器默认按钮、内容从最左侧裸排的情况，通常是 Vite 开发服务仍在返回旧的 `frontend/src/style.css`。处理方式：在前端终端按 `Ctrl+C` 停掉 `npm run dev`，重新执行 `npm run dev -- --host 127.0.0.1 --port 5173`，然后浏览器强制刷新页面。

“数据”页面的“拉取数据与任务”面板分成两个入口：

- 点击“同步基础信息”：调用 `POST /api/v1/jobs/sync-basic`，同步 `stock_basic`、申万行业、THS Theme Catalog 和同步当天的真实 Theme Member Snapshot，不计算因子和股票池。
- 选择开始日期和结束日期后点击“拉取原始数据”：调用 `POST /api/v1/jobs/backfill`，同步交易日历、七类核心 Raw 数据和 THS Theme 日行情/可选增强源，不计算因子和股票池，也不会伪造历史 Theme Member Snapshot。

“数据”页面里的“补算因子与股票池”“拉取数据与任务”“数据覆盖日历”三个面板支持点击标题收起/展开。收起后只保留标题行和右侧操作区，方便减少页面纵向占用。

“数据”页面第一块是“补算因子与股票池”。当你已经补拉了更早的原始行情，但总览、行业热度、股票池仍然为空时，可以在这里选择日期范围并点击“开始补算”。它会调用 `POST /api/v1/jobs/recalculate` 创建后台任务，依次重新计算：

- `stock_factor_daily`：均线、收益、RPS、Eligible Universe 等个股因子。
- `market_daily`：市场温度。
- `sector_factor_daily`：行业热度。
- `theme_factor_daily`：题材热度和生命周期。
- `stock_state_daily` / `strategy_signal`：趋势状态和股票池信号。
- `stock_opportunity_daily`：左侧反转、右侧确认、趋势质量、位置与题材上下文。
- 可选 `signal_forward_eval`：信号后验评估。

补算任务的因子阶段会按自然月拆分执行。页面任务状态会显示当前分块范围、累计写入行数和进度百分比；行数会在当前因子分块完成并写库后更新，所以单个分块计算中可能短时间保持 0。

推荐使用顺序：先“同步基础信息”，再“拉取原始数据”，最后按同一日期范围执行“开始补算”。如果只是 Tushare 基础资料接口失败，只需要重试“同步基础信息”，不会占用时间去计算因子。

“数据覆盖日历”会按月份显示数据覆盖情况：

- `休`：休市日。
- `缺`：交易日但还没有拉取日线。
- `原`：已拉原始行情，但还没有完成分析补算。
- `算`：已经完成因子、市场和状态等基础分析。
- `全`：基础分析和行业热度都已完成。
- `差`：原始数据存在，但质量检查发现 ERROR，系统会阻止当日下游计算。

### 数据可靠性规则

本项目当前数据层遵循以下规则：

- `stock_basic` 同步时会分别拉取 `L` 当前上市、`D` 退市、`P` 暂停/其他历史状态，避免历史研究只剩当前上市股票。
- 历史股票池不再依赖当前 `list_status == L`，而是使用 `list_date <= trade_date` 且 `delist_date` 为空或 `trade_date <= delist_date`。
- `daily` 不再使用固定 `min_rows=1`。系统会从 `stock_basic` 计算当日 expected 股票数，再和 Tushare 返回的实际代码集合比较。
- 覆盖率阈值在 `config/strategy.yaml`：

```yaml
data_quality:
  daily:
    warning_coverage_rate: 0.98
    error_coverage_rate: 0.95
  cross_table:
    adj_vs_daily:
      warning_coverage_rate: 0.98
      error_coverage_rate: 0.95
    basic_vs_daily:
      warning_coverage_rate: 0.98
      error_coverage_rate: 0.95
    factor_vs_daily:
      warning_coverage_rate: 0.98
      error_coverage_rate: 0.90
    state_vs_factor:
      warning_coverage_rate: 0.98
      error_coverage_rate: 0.90
raw_quality:
  adj_factor:
    warning_coverage_rate: 0.98
    error_coverage_rate: 0.95
  daily_basic:
    warning_coverage_rate: 0.98
    error_coverage_rate: 0.95
provider:
  tushare:
    safe_limits:
      stock_basic: 5800
      daily: 5800
      daily_basic: 5800
```

达到 WARNING 时可以继续入库；低于 ERROR 时会记录 `data_quality_daily` 并阻止后续因子、市场、行业、状态和信号计算。
跨表校验中，`adj_vs_daily`、`basic_vs_daily`、`factor_vs_daily`、`state_vs_factor` 出现 ERROR 时，`daily` / `recalculate` 不允许标记 SUCCESS。`backfill` 现在只负责原始数据拉取，并按 `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily` 四个 Raw 数据集逐项判断完整性；完整数据集会跳过，不完整数据集才重新请求 Tushare。

- `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily` 启用 NULL upsert 保护。新数据字段为 NULL 时不会清空数据库已有非空值。
- 如果已有原始数据被新的非空值修订，系统会记录 `data_dirty_range`。后续可以用 `POST /api/v1/jobs/recalculate` 的 `mode=dirty_repair` 从最早可修复 dirty date 重算到最新已拉取交易日。可修复范围为 `OPEN` 或 `FAILED` 且 `retry_count < dirty_max_retry_count`；repair 失败后 dirty range 会标记为 `FAILED`，并记录 `retry_count`、`last_error`、`last_failed_at`。
- `stock_factor_daily`、`market_daily`、`sector_factor_daily` 新增 `calc_version`、`config_hash`、`calc_run_id`、`calculated_at`，用于追溯这条衍生数据由哪个配置和哪次任务算出。
- `backfill` 和 `validate-data` 启动前会检查 `stock_basic` 是否同时具备 `L` 和 `D` 状态；缺失时会失败并提示 `stock_basic is missing or incomplete, run sync-basic first`。
- 申万行业成分同步按一级行业 `L1` 分批请求 `is_new=Y/N`，同时保存当前和历史成分，不再只按股票代码去重。
- `index_daily` 历史回填会优先按指数代码和日期区间批量拉取，避免逐交易日重复请求指数。
- Provider API 调用日志使用独立数据库 Session 写入，不会提前提交业务数据；业务入库成功和失败仍由同步服务自己的事务控制。
- 交易日历为空或返回范围不覆盖请求日期时会失败；`daily` 如果目标日期是休市日，会以 `SUCCESS` + `noop=true` 结束，不继续拉行情和计算。
- 当前 Raw 完整性检查尚未扣除停牌股票，expected 股票池仍按上市/退市日期判断；停牌维度留到 Milestone 9 以后增加。

Dirty repair API 请求示例：

```json
{
  "start": "2026-01-01",
  "end": "2026-08-31",
  "evaluate_signals": true,
  "mode": "dirty_repair"
}
```

`dirty_repair` 模式下后端会自动使用 `data_dirty_range` 的最早可修复日期作为开始日期，并以最新 `stock_daily` 日期作为结束日期；请求里的 `start/end` 只是为了保持接口兼容。FAILED dirty range 在未超过 `dirty_max_retry_count` 时可以被 API 或 Scheduler 再次拾取；超过上限后需要人工介入。

如果在“补算因子与股票池”里勾选“评估信号”，补算完成后会继续执行一次 `evaluate-signals`，把已有信号的后验收益写入 `signal_forward_eval`。“拉取原始数据”不会触发信号评估。

六类数据任务允许多条 QUEUED，但同一数据通道只允许一个顶层 RUNNING；重复参数去重。
历史进度可通过 `GET /api/v1/jobs?limit=30` 查看，完整活跃队列用 `GET /api/v1/jobs/queue`。

存量历史 Raw 数据质量补校验：

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli validate-data --start 2020-01-01 --end 2026-08-31
```

也可以调用 API：

```http
POST /api/v1/jobs/validate-data
Content-Type: application/json

{"start":"2020-01-01","end":"2026-08-31"}
```

`validate-data` 不访问 Tushare，不重新下载历史数据，只基于数据库中已有的 `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily`、交易日历和 Point-in-Time 股票池补写 `data_quality_daily`，并同步记录跨表质量。旧数据库升级后建议先执行 `validate-data`，再执行 backfill / recalculate。

Raw 数据层最终收尾已完成：

- `validate-data` 与 `backfill` 共用 `check_raw_completeness()`，按 Raw 四类数据集统一判断 PASS / WARNING / ERROR。
- `validate-data` 汇总的 `pass_days`、`warning_days`、`error_days` 根据 `RawCompletenessResult.overall_status` 统计，不再只看 `stock_daily`。
- API 进度元数据会返回 `current_day_datasets`、`current_day_status` 和 `current_day_invalid_counts`。
- CLI `validate-data` 在成功后显式 `commit()`，异常时显式 `rollback()`。
- RawCompleteness / validate-data 二次完整性校验不会覆盖 `sync_daily()` 首次采集记录的 `duplicate_count` 和 `null_count`。
- Raw 核心字段有效性已纳入完整性：`adj_factor` 必须非空且大于 0，`index_daily.close/pre_close` 必须非空且大于 0，`daily_basic` 只检查 `close/total_mv/circ_mv`。
- `sector_member` 当前成员批次 `is_new=Y` 返回空结果会失败并提示 L1 行业代码；历史批次 `is_new=N` 允许为空。
- Raw 数据层按当前 Milestone 8 范围封版；后续可交易性数据进入 Milestone 9。

数据覆盖面板中间会显示“当前任务”和“最近任务”：

- `当前任务`：显示排队中/运行中/已完成/失败、进度条、当前步骤、当前交易日、已处理交易日数量和已写入行数。
- `当前任务`：运行中会每秒刷新“已耗时”。
- `最近任务`：默认请求最近 30 个任务，列表区域内部滚动展示；显示任务类型、状态、步骤、日期范围和耗时。已完成/失败任务显示总耗时，运行中任务显示当前已耗时。
- 任务步骤、日期范围和错误信息如果被列宽截断，可以把鼠标移动到对应行或错误文本上查看完整内容。
- 页面每 5 秒单飞刷新任务状态；覆盖统计仅在进度变化后按至少 60 秒间隔刷新，终态再刷新。
- 底部“覆盖明细”默认加载全部已拉取交易日，并按页展示，默认每页 20 条，可切换为 10 / 20 / 50 / 100 条，避免数据多时页面无限下拉。

### 本地定时任务

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli scheduler
```

作用：启动本地 APScheduler，按 `config/app.yaml` 里的时间运行 daily job。

什么时候跳过：你打算手动执行 daily，或者用云服务器 crontab/定时任务调度时，可以跳过。

## 最简启动路径

### 你已经填好云端数据库连接

终端 1 执行：

```powershell
python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = "backend"
python -m alembic upgrade head
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

终端 2 执行：

```powershell
cd frontend
npm install
npm run dev
```

Docker Compose 运行 migration、backend、worker、scheduler 和 frontend，不运行 PostgreSQL。

## 测试

```powershell
$env:PYTHONPATH = "backend"
python -m pytest
python -m ruff check .
cd frontend
npm run build
```

## 数据任务进度说明

- 任务列表默认显示最近 30 条，列表内部滚动；错误信息会单独占整行展示，鼠标悬停可以看完整错误。
- 失败任务的错误信息会占用独立的第二行并撑开当前任务行，不会覆盖下一条任务。
- `30/40/50/60` Raw 拉取阶段会显示当前交易日和当前数据集。
- backfill 失败后可以重跑同一日期范围；系统会按 `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily` 分数据集判断完整性，已完整的数据集会跳过，未完整的数据集才重新请求 Tushare。
- 旧历史数据如果 `quality_status=None`，backfill 不会直接当作已验证；系统会先用库内已有数据补做一次质量校验，PASS/WARNING 才跳过，ERROR 会重新拉取。
- `90 计算个股因子` 阶段按自然月分块显示，行数会在当前分块完成写库后更新。
- `recalculate` 的 `100/110/120` 分别表示计算市场温度、行业热度、趋势状态与策略信号；这些批量计算阶段可能在完成后才更新处理行数。`daily` 不再同步行业元数据和行业成分，行业基础信息由 `sync-basic` 独立维护。
- `stock_basic required statuses missing` 会同时展示 Tushare 对应状态的原始错误，例如限频、代理 SSL 或接口返回异常，便于判断真实失败原因。
- 如果后端正在执行旧进程中的任务，修改后的后端进度展示规则要等该任务结束并重启后端后，才会作用于新任务。

## 自动运行与可靠性

本地或 Docker worker 启动：

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli scheduler
```

Scheduler 按 `config/app.yaml` 的 `app.scheduler.daily_cron` 运行，当前默认 `10 18 * * 1-5`，会按 `Asia/Shanghai` 时区解析为周一到周五 18:10。

当前自动运行规则：

- Worker 每 45 秒使用独立数据库 Session 刷新自己领取任务的 heartbeat，并约每 60 秒恢复 stale 任务：QUEUED 默认 24 小时、RUNNING heartbeat 默认 15 分钟、Dirty PROCESSING 默认 30 分钟。业务任务即使长时间不调用 `update_job()` 也不会因此失活。
- API、Scheduler 和 CLI 的 `daily` / `sync-basic` / `backfill` / `validate-data` 都只创建 QUEUED 任务；必须保持 `python -m app.cli worker` 运行，由 Worker 唯一领取执行。
- Scheduler 遇到已有活跃任务时只记录 warning 并跳过本次触发，不会把 worker 进程打崩。
- Scheduler 不再只跑当天，而是执行 Catch-up：每次先同步交易日历，再刷新 `stock_basic`，之后才在最近 `max_catchup_trade_days=20` 个交易日候选窗口内逐日判断 Raw 和 Analysis。`stock_basic` 失败会令整个 CatchUp 失败，不会继续使用旧 universe 做分类或日线清理；行业元数据与成员仍由 weekly `sync-basic` 刷新。
- Catch-up 先判断 Raw 完整性，Raw 不完整进入 `raw_required_dates`；只有 Raw 完整才继续判断 Analysis，避免把窗口外未检查 Raw 的历史日期误归为只计算。
- Analysis Complete 要求当前 `config_hash`、`factor_v1/market_v1/sector_v1`、当前 `algo_version`，并且 `factor_vs_daily`、`state_vs_factor` 达到现有跨表质量 PASS 阈值。Raw 已完整但分析缺失时只执行计算，不重新访问 Tushare。
- Catch-up 对每个 Raw 缺口只同步 `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily` 并执行 RawCompleteness；不会运行完整 `DailyJob`。任意 Raw ERROR 都会先提交质量证据并阻止补算。
- 所有 Raw 缺口修复后，Catch-up 合并 Raw 与 Analysis 缺口，从最早缺口到数据库的 `latest_raw_trade_date` 统一且只执行一次 `run_recalculation()`。因此补回历史新行即使没有产生 Dirty Range，也会修复其后所有受历史依赖影响的计算结果。
- 统一重算完成后，再按 `refresh_recent_trade_days=5` 执行 Recent Raw-only refresh；本轮刚修复的 Raw 日期会被排除，避免立即重复请求 Tushare。
- Recent refresh 每日 RawCompleteness 写库后会先提交质量证据；ERROR 直接失败，WARNING 继续。refresh 发现可修复 dirty range 后，会自动从最早 dirty start 重算到最新 Raw 交易日；成功标记 `RESOLVED`，失败标记 `FAILED`。
- `DailyJob` 在 Raw 四表同步后会先执行 RawCompleteness Gate，并在 ERROR 失败前提交 `data_quality_daily` 证据。Raw ERROR 时禁止进入因子、市场、行业、趋势和信号计算；Raw WARNING 暂允许继续。
- 跨表质量 Gate 写入 `data_quality_daily` 后也会在任务失败前提交证据，避免任务标记 FAILED 后页面查不到 ERROR 明细。
- `run_recalculation()` 会在趋势状态计算后、信号评估前检查 `start~end` 范围内所有交易日的 Cross Table Quality；任意 ERROR 会先提交质量证据，再失败任务，并跳过 Signal Evaluation。
- `BackfillJob` 的 `index_daily` 区间预拉取失败时会记录 warning，然后降级为逐日 `index_daily` 拉取，最终仍由 RawCompleteness 判断是否成功。

配置项：

```yaml
app:
  scheduler:
    max_catchup_trade_days: 20
    refresh_recent_trade_days: 5
    dirty_max_retry_count: 3
    queued_stale_hours: 24
    running_heartbeat_timeout_minutes: 15
    worker_heartbeat_interval_seconds: 45
    dirty_processing_timeout_minutes: 30
    stale_recovery_interval_seconds: 60
```

最后一项历史一致性修复完成后，Milestone 8、Raw 数据层、数据拉取层、Catch-up 和自动运行层按当前范围正式封版；后续只在 Milestone 9 处理可交易性数据，不继续扩展 Raw/Scheduler/Job 架构。

## 换电脑继续开发

1. 安装 Python 3.12、Docker Desktop、Git、Node.js 22 LTS。
2. 进入项目根目录。
3. 阅读根目录 `AGENTS.md`，再按其中规定的权威顺序阅读 `docs/` 下两份 Markdown 文档、`PROJECT_RULES.md` 和本 README。
4. 复制 `.env.example` 为 `.env`，填入数据库连接和 `TUSHARE_TOKEN`。
5. 执行 `python -m pip install -r requirements-dev.txt`。
6. 确认外部 PostgreSQL 可访问；容器部署还需填写可从容器访问的 `DOCKER_DATABASE_URL`。
7. 执行 `python -m alembic upgrade head`。
8. 旧数据库升级后按“PIT Raw 回填 -> validate-data -> recalculate”顺序处理，且保持 Worker 运行；具体命令见下方“基础平台一致性收尾”。
9. 执行 `python -m pytest` 确认环境正确。
10. 进入 `frontend`，执行 `npm install` 和 `npm run build` 确认前端环境正确。

## 给智能体的继续开发约束

- 先完成当前 Milestone 的验收标准，再进入下一个 Milestone。
- 不要把阈值硬编码进业务代码，必须从 `config/strategy.yaml` 或配置对象读取。
- 不要在服务层直接 import `tushare`，只能通过 Provider 抽象访问数据源。
- 不要把 token、密码、数据库 dump、缓存数据提交进项目。
- 所有信号和后验统计必须避免未来函数。
- 每次修改后同步更新 README、PROJECT_RULES 和 `docs/` 下两份 Markdown 的“实现进度”。

## Milestone 9 PIT 可交易性（Phase 2，2026-09-15）

- 新增三类按交易日同步的 Tushare Raw 数据：`stock_st_daily`、`stock_suspend_daily`、`stock_limit_daily`；重复回填使用自然键幂等写入。
- 新增 `stock_trade_status_daily`，按交易日生成 `is_active/is_suspended/is_st`、涨跌停收盘标志、`tradable` 和 `strategy_eligible`，并记录计算版本、配置哈希和运行 ID。
- `tradable` 只表示当日上市且未停牌；ST 股票仍可交易，但在 `exclude_st=true` 时不进入策略池。2000-01-01 前的 ST 状态标记为未知，不做猜测。
- 因子资格不再读取当前 `stock_basic.name` 判断 ST，只连接同日 PIT 交易状态。`stock_daily` 完整性预期集合改为当日有效股票减当日停牌股票。
- Daily、Backfill、Catch-up 均纳入七类 Raw 完整性检查；事件型接口空结果只有在存在成功同步质量证据时才可跳过。

升级现有数据库后执行：

```powershell
python -m alembic upgrade head
```

之后需要重新拉取目标历史区间的三类 PIT Raw 数据并重新补算该区间，旧的四类 Raw 行情不需要因此重拉。

## Provider 与基础信息加固（Phase 3，2026-09-15）

- `stock_basic` 现在按三种状态和三家交易所执行 9 分片聚合，L/D 分片必须全部成功，P 为可选状态；分片截断 warning 不会在 concat 时丢失。
- 申万成员接口不再发送代理未文档化的 `src`，L1 结果达到 1900 行安全阈值时改按 L2/L3 拆分，截断的原批次不会入库。
- 行业成员缺 `in_date` 不再使用股票上市日或 1900 年占位；当前成员缺日期会令 `sync-basic` 失败，历史异常记录跳过。已从源中消失的行业只标记 inactive，不删除历史元数据。
- Scheduler 新增 `basic_info_cron: "30 9 * * 6"`，默认每周六 09:30 运行 `BasicInfoJob`，并与其他数据任务共用互斥检查。
- 所有主要行情接口已使用显式 fields。可执行以下只读检查验证当前 Tushare/代理契约，不会写数据库：

```powershell
cd backend
python -m app.cli provider-smoke-test --trade-date 2026-09-15
```

真实代理验收已验证 11 个接口；其中 `suspend_d` 必须使用 `trade_date` 参数，不能使用会被当前代理忽略的 `suspend_date`。

## 版本口径一致性（Phase 4，2026-09-15）

- State/Signal API 未指定日期时，只在请求的 `algo_version` 内选择最新日期；旧算法版本的更晚数据不会令当前页面显示空结果。
- `/api/v1/system/status`、`data-coverage`、`data-calendar` 返回当前 `algo_version/config_hash`。因子、市场、行业按当前配置和固定计算版本统计，状态、信号及后验按当前算法版本统计。
- `stock_state_daily` 与 `strategy_signal` 新增 `calc_version/config_hash/calc_run_id/calculated_at`。同一补算任务生成的状态和信号可通过同一 job UUID 追踪。
- 修改状态机逻辑或信号定义时必须升级 `config/app.yaml` 的 `algo_version`；只修改参数时无需升级算法版本，配置哈希会触发分析完整性重算。

## DB Worker 与故障恢复（Phase 5，2026-09-15）

### 数据库断线与任务“卡住”排查（2026-10-18）

- Job 状态每 5 秒刷新，慢请求合并；历史覆盖统计仅在进度变化后按至少 60 秒间隔后台刷新，
  任务结束后额外刷新一次。统计出错时保留旧数据并展示错误，不把未知结果显示为成功空数据。
- “心跳超时，状态待确认”不是任务已完成，也不是确认仍在计算。检查具体任务 heartbeat 和
  Worker 服务实例；其他实例 UP 不能证明旧任务在运行。查看日志时只分享安全错误码，勿分享凭据。
- Worker 遇到数据库连接故障后会退避并用新 Session 恢复轮询；不会自动重放已领取任务。
  数据库持续不可用时仍需先恢复数据库，旧任务按既有超时恢复规则确认 FAILED 后才能显式重试。
- `Can't reconnect until invalid transaction is rolled back` 通常是连接失效后的次生错误。
  补算错误路径先回滚当前未提交事务再记录失败；此前已提交的月度因子、阶段结果及质量证据不清理。
- 不需要清库，不需要重新下载全部 Raw。失败任务不支持从原进度自动续算；重试前先确认
  数据库连接、Worker 心跳及原始数据完整性。代码推送不等于服务器已部署，服务升级/重启需单独确认。

- 页面提交 daily、sync-basic、backfill、recalculate、validate-data 后只创建 QUEUED 任务并立即返回，FastAPI 不再在自身进程运行长任务。
- 单独启动 Worker：

```powershell
cd backend
python -m app.cli worker
```

- Worker 使用 PostgreSQL `FOR UPDATE SKIP LOCKED` 领取任务，写入 `worker_id/heartbeat_at`；独立 heartbeat 线程使用单独数据库 Session，并按 RUNNING 状态及 worker ownership 每 45 秒刷新，任务成功或失败后立即停止。
- API、CLI 和 Scheduler 使用同一个 PostgreSQL advisory lock 原子创建任务，避免并发请求同时通过 active 检查。分离的 queue/heartbeat/dirty 超时配置位于 `config/app.yaml`。
- Scheduler 仍使用 `python -m app.cli scheduler`，保留 Raw Gap、Analysis Gap、Historical Repair、Recent Refresh、Dirty Repair；它和 Worker 是两个独立进程。

## Signal 研究评价 v3（Phase 6，2026-09-16）

- `evaluate-signals` 默认按下一交易日开盘入场，并以入场日为 Day 0，使用入场后第 5/10/20/60 个市场交易日收盘价；个股停牌不会把目标日顺延到下一条行情。
- 支持 `SIGNAL_CLOSE`、`NEXT_OPEN`、`NEXT_CLOSE`；停牌、涨停无法买入或跌停无法卖出时记录不可执行原因，价格和对应收益为 NULL。
- MFE/MAE 使用复权 high/low，不再用未来 close 近似。研究 API 支持 `eval_version`、`entry_basis`、`executable_only`，返回可执行数量以及 ret20 的中位数、P25、P75。

```powershell
cd backend
python -m app.cli evaluate-signals --eval-version eval_v3 --entry-basis NEXT_OPEN
```

`eval_v1` 是旧 STOCK_ROW 版本，`eval_v2` 是历史 signal-relative MARKET_TRADING_DAY 版本，`eval_v3` 是当前 entry-relative 版本。三类历史记录可通过现有唯一键并存；当前算法不再生成 `eval_v2`，升级后执行评价命令生成 `eval_v3` 数据。
## Docker 一键部署（Phase 7）

容器模式不要求宿主机安装 Python、Conda、Node.js 或 PostgreSQL，只需要 Docker Engine 和 Docker Compose。先复制并填写环境变量：

```powershell
Copy-Item .env.example .env
```

填写 `TUSHARE_TOKEN`、宿主机使用的 `DATABASE_URL` 和容器使用的 `DOCKER_DATABASE_URL`。两条数据库连接指向同一外部 PostgreSQL；容器地址必须可从容器访问。

完整启动：

```powershell
docker compose up -d --build
docker compose ps
```

先确保外部 PostgreSQL 可访问；Compose 启动顺序为 `migration 完成 -> backend/worker/scheduler -> frontend`。`migration` 容器只执行一次 `python -m alembic upgrade head`，它只升级表结构，不会重新拉取或重新计算数据。后端健康检查会访问 `/health` 并执行数据库 `SELECT 1`。

常用检查：

```powershell
docker compose logs -f migration
docker compose logs -f backend worker scheduler
curl http://127.0.0.1:9034/health
```

正常健康响应包含 `{"status":"ok","database":"ok"}`。当前 Compose 只管理应用服务，数据库由外部 PostgreSQL 提供。

本地非 Docker 开发使用 `requirements-dev.txt`。Docker 镜像安装 `requirements-runtime.lock`，它复用 CI 和历史性能验收的 `requirements.lock`，并补齐 Tushare 1.4.29 导入时需要的 `six`。镜像构建时会以应用用户导入 Tushare，无需 Token 或数据库连接。

GitHub Actions 会在 PostgreSQL 17 service 中执行实际迁移、完整 pytest、ruff，以及 `frontend` 的 `npm ci` 和 `npm run build`。

## Phase 7 部署加固进度（2026-09-15）

- CI 使用 PostgreSQL 17；部署 Compose 使用外部 PostgreSQL。
- 增加一次性 migration 服务、独立 DB worker 和独立 scheduler，业务进程不会在旧 schema 上启动。
- `/health` 已覆盖 API 与数据库连通性；数据库不可用返回 503。
- 新增 `.github/workflows/ci.yml` 和 `requirements.lock`，当前锁定 `tushare==1.4.29`。
- Tushare 代理私有字段配置已封装；SDK 结构不兼容时启动即明确报错。
## Phase 8 性能与维护优化（2026-09-15）

个股 K 线接口 `GET /api/v1/stocks/{ts_code}/realtime-kline?days=180` 现在先读取本地 `stock_daily`：

- `source=local`：交易日历范围已被本地数据完整覆盖，不访问 Tushare。
- `source=tushare`：本地没有可用数据，实时从 Provider 返回，但不写数据库。
- `source=mixed`：本地存在部分数据，Provider 补充缺口后按交易日合并，仍不写数据库。

默认展示 180 个自然日窗口，可切换 90/180/365 日。业务“今天”统一按 `.env` 的 `APP_TIMEZONE=Asia/Shanghai` 计算。

历史 Backfill 的指数区间同步按 730 天分块，区间接口失败仍自动退回逐交易日同步。全区间指数缺口预检改为单次 SQL，减少长区间启动阶段的重复质量查询。Provider 只重试网络瞬时错误；token 无效、权限不足、参数错误和积分不足会立即返回原始错误。

日线源出现重复自然键时，任务仍会失败且不会写入重复行情，但失败前会先提交 `data_quality_daily.duplicate_count/null_count/issue_codes`，页面能够保留真实质量证据。

前端已把总览、股票池、行业热度、数据质量、任务中心和研究评价拆到 `frontend/src/components/`，`App.vue` 只保留跨页面状态、请求编排和 K 线交互。

## 基础平台一致性收尾（2026-09-16）

- `stock_st_daily`、`stock_suspend_daily`、`stock_limit_daily` 按交易日执行 authoritative snapshot 对账；接口成功返回 0 行代表当天无事件，会删除该日旧行并写入 PASS 质量证据。
- `stock_daily` 唯一 expected universe 为当日 PIT 有效股票减去 `suspend_type=S` 的停牌股票；Daily、Backfill、CatchUp 都先同步 ST/停牌，再同步日线。日线同步只清理已确定不在该 universe 的旧行，Provider 暂时漏回的 expected 股票不会被删除，停牌 extra 也不会重新写回；清理前必须有完整 `stock_basic`、当日停牌 PASS 证据和非空 universe。
- `recalculate` 在 TradeStatus 之前校验请求区间及预热区间内七类 Raw；缺少 ST、停牌或涨跌停证据时直接失败并提示先 backfill。TradeStatus、Factor、Market、Sector、Trend 会统一向前扩展最多 250 个开市日建立 current-config 状态链，Cross Table Gate 与 Signal Evaluation 仍只处理用户请求区间。
- Trend 状态机已升级为 `algo_version=v1.1`：`S0/S1/S2` 遇到 raw `S4/S5` 时统一先进入 `S3` 并标记 fast transition，下一交易日才允许进入 `S4`，避免 S1/S2 被 transition block 长期卡住，同时保留右侧确认步骤。
- 升级到 `v1.1` 不需要重新拉取 Raw；需要对目标历史区间重新提交一次补算，生成当前版本的状态、信号和评价结果。补算前 CatchUp 会先刷新 `stock_basic`，手动补算则应先确认基础信息已同步。
- 当前分析结果统一按固定 `calc_version + current config_hash` 查询；状态和信号还必须匹配当前 `algo_version`。旧配置结果不会再被总览、股票池、系统日历或 CatchUp 当成当前完成结果。
- `daily`、`sync-basic`、`backfill`、`validate-data` CLI 现在只入队并输出 `job_id`，不会在 CLI 进程同步执行。必须另开终端运行 `python -m app.cli worker`。
- SW 行业成员在完整 Provider 快照成功后，仅对 active 行业按 `(sector_id, ts_code, valid_from)` 删除已消失旧成员；inactive 行业的历史成员保留。任一 Provider 分片失败时整次事务回滚，不执行删除。

历史数据库升级必须按以下顺序执行。每个 CLI 命令返回后，需要等待 Worker 中对应任务完成再进入下一步：

```powershell
python -m alembic upgrade head
python -m app.cli worker

# 另一个终端：补齐历史七类 Raw，特别是 stock_st / suspend_d / stk_limit
python -m app.cli backfill --start 2021-01-01 --end 2026-09-15

# backfill 完成后校验；该命令同样只入队
python -m app.cli validate-data --start 2021-01-01 --end 2026-09-15
```

`validate-data` 完成后，在“数据”页面提交同范围“开始补算”，或调用 `POST /api/v1/jobs/recalculate`。不要把 `alembic upgrade head` 理解为数据重拉或重算，它只升级数据库结构。

### Milestone 11 历史效果验证

研究层只评价已写入的 Production Opportunity/Theme/State 快照，不修改 `strategy.yaml`、`opportunity.yaml` 或 S0-S6。研究方法单独放在 `config/research.yaml`，其 `research_config_hash` 与策略及机会配置哈希隔离。v1 持久化列固定为 5/10/20/60 日收益及 5/10/20 日状态转化；其他 Horizon 会在配置校验时报错，需要后续版本迁移。迁移 `0017_milestone11_research` 新建 `opportunity_forward_eval`、`theme_forward_eval`、`research_transition_eval` 三张逐事件结果表；不会重拉或重算生产数据。

`0018_research_closeout` 为股票及题材 Forward Eval 增加 `strategy_config_hash` 并扩展自然键；旧行缺少可核实的策略来源，迁移后保留为 `legacy-unverified`，默认研究查询不混用，需重新提交历史研究区间生成带当前策略身份的结果。研究结果同时记录 strategy、opportunity、research 配置哈希及算法/计算版本，不同策略版本不得互相覆盖。该迁移也不会自动重拉 Raw 或重算 Production。

`0019_research_source_lineage` 在 `stock_opportunity_daily` 与 `theme_factor_daily` 增加 `source_strategy_config_hash`。升级时旧 Production 派生行统一标为 `legacy-unverified`，Research 不会把它们误标成当前策略结果。升级后必须先对计划研究区间及所需前置回看期执行 Production“开始补算”，确认机会与题材因子已有当前策略血缘，再运行 Research；仅执行 Alembic 不会重算数据。每次 Research 重跑都会将当前身份、当前日期切片视为权威结果：存在的事件更新或插入，已失效的 Opportunity/Theme Eval 和 Left/Right Transition 事件删除；其它策略、机会或研究配置身份的历史结果不受影响。

先确保历史 Raw、因子、题材与机会池已完成，再启动 DB Worker 并提交研究任务：

```powershell
$env:PYTHONPATH = "backend"
python -m alembic upgrade head
python -m app.cli worker
```

在另一个终端提交研究区间（`start/end` 是信号发生日，不是退出日）：

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli research-eval --start 2025-01-01 --end 2025-12-31
```

可选 `--opportunity-only`、`--theme-only`、`--transition-only`，三者只能选一个；不加参数时三类全部运行。也可在“总览 → 研究”提交任务，进度通过现有任务列表查看。`config/app.yaml` 中的 `research.enabled/daily_cron` 控制每日定时研究，默认 19:30 回看最近 65 个市场交易日，使 60 日 Horizon 随未来行情逐渐成熟。较早历史数据发生修订时，人工重跑相应 `research-eval --start ... --end ...` 区间。

股票事件日 T 的默认入场是 T+1 开盘价（NEXT_OPEN），题材是 T+1 收盘价（NEXT_CLOSE）。5/10/20/60 日退出日期从入场日之后按市场交易日计数；股票使用复权收盘价，题材使用题材收盘价。Benchmark 默认沪深 300，同入场/退出日期计算，超额收益为绝对收益减 Benchmark 收益。Benchmark 缺失只令 Benchmark/Excess 为 NULL，绝对收益保留。每个 Horizon 单独记录 `mature`、退出可成交性和原因；未成熟收益为 NULL，不能当成 0。MFE20/MAE20 只汇总已成熟的 20 日样本。

左侧研究按 60/65/70/75/80/85 各自重建“昨日未达、今日达到”的阈值穿越，不复用生产 `left_reversal_new`；昨日机会快照缺失时不生成事件。右侧研究以 `RIGHT_SIDE_NEW` 为事件，追踪 S4+/S5 转化及跌回 S3 以下、命中 S6。Trend TopN 与 Theme TopN 均是**事件级 Cohort**，同一股票或题材连续多日可以产生多个样本，不代表组合持仓收益。API 位于 `/api/v1/research/status`、`/opportunities/*`、`/left/thresholds`、`/right/transitions`、`/trends/topn`、`/positions/stats`、`/themes/*` 和 `/context`；旧 `/signals/*` 继续兼容。

Transition 的 5/10/20 日成熟条件是未来市场交易日存在且对应股票在整个 horizon 内有连续的当前版本 `StockStateDaily`；State 缺失表示 UNKNOWN，不按未转化处理。`days_to_state` 仅在 Day1 起连续可信的 State 前缀中计算，不跨缺失日推断。Context 的 `research_type=ALL/LEFT/RIGHT/TREND/POSITION` 分别表示全体、生产 strong 阈值穿越事件、RIGHT_SIDE_NEW 事件、S4/S5、S4/S5；Opportunity Bucket 同名参数按状态范围筛选，Trend 榜页面固定传 `TREND`。Score bucket 数值排序，100 分归入最后一个 0~100 分段，负数动量保持负数分段。

Research Job 支持过期 QUEUED/RUNNING 恢复；调度和 Worker 会避开 active daily、sync_basic、backfill、recalculate、catchup 任务。Production 忙时 Research 保持或重新进入队列，正在执行 Research 时 Worker 不认领会修改 Production 的任务，避免读取半更新快照。

研究任务入队使用独立 PostgreSQL advisory lock 做原子 active-check：已有活跃 Research 或 Production 任务时不重复入队，API 返回 409。任务元数据记录三类结果的写入与删除行数，以及目标源策略哈希。LEFT Context 使用的生产 strong 阈值必须包含在 `research.left_thresholds`；否则应用在配置校验时拒绝启动。

Research Job 入队时保存完整配置与计算版本身份。若在 Worker 真正执行前配置或计算版本变化，旧 QUEUED Job 会以 `RESEARCH_IDENTITY_CHANGED_SINCE_QUEUE` 失败，必须重新创建任务；不会用新配置执行旧任务。`0020_transition_calc_lineage` 给 Transition 增加机会计算版本并扩展自然键，旧行标为 `legacy-unverified`，不会作为当前版本展示；迁移只改表结构，不重算研究数据。

LEFT/RIGHT Context 事件只与相同 `opportunity_calc_version` 的股票 Forward Eval 关联，不复用旧计算版本的穿越事件。0020 降级到 0019 时，若同一旧版 Transition 自然键下已有多个计算版本结果，迁移会明确拒绝回退且不删除数据；需先备份并人工清理冲突版本。CI 额外检查 `docker compose config` 和 `docker compose build`，不启动 Compose 服务。

已知限制：Theme 成员 PIT 的完整全量语义只从首份 PASS 快照后可信；达到质量阈值的 WARNING 快照只对实际返回成员证据的题材可用，缺失题材保持未知。历史 Theme Board 受 THS 仍可发现的代码范围限制；重叠样本相关，未计手续费、滑点或仓位，也不做统计显著性检验。应分年份人工验证，避免按单一区间过拟合。研究层不自动调整生产阈值，也不把改动状态机的参数过滤视为新策略回测。

## Milestone 10：热点题材与机会池（2026-09-17）

Milestone 10 在既有申万行业和 S0~S6 状态机之上增加同花顺概念题材层，不改变已封版 Raw、Factor、Trend 公式。参数位于 `config/opportunity.yaml`，Theme/Opportunity 使用独立配置哈希；修改该文件不会令既有 Factor/Trend 数据失效。

首次启用顺序：

```powershell
python -m alembic upgrade head
python -m app.cli provider-smoke-test --trade-date 2026-09-16
python -m app.cli worker

# 另一个终端依次入队，并等待前一个任务完成
python -m app.cli sync-basic
python -m app.cli backfill --start 2026-05-01 --end 2026-09-16
# 在“数据”页面对同一区间执行“开始补算”
```

`sync-basic` 会同步 THS Concept Catalog，并把当天真实 `ths_member` 保存为成员快照。完整 PIT 可信度从系统第一份 `PASS` 快照开始；达到阈值的 `WARNING` 只提供已成功题材的局部 PIT。系统绝不会用当前成员回填更早日期；任何快照之前的日期仍可计算题材 OHLC、资金、涨停等自身指标，但成员 breadth 和股票题材上下文保持 `NULL`。

Daily/Backfill 会同步 `ths_daily`；`moneyflow_cnt_ths` 与 `limit_cpt_list` 是可选增强源。无权限或暂时不可用时只降低 Theme Heat 的 `data_coverage`，可用权重自动归一化，不会让核心日更失败，也不会把缺失值当作 0。Provider smoke 现在输出五个 THS 接口状态和 `theme_capability`（`FULL/NO_LIMIT_DATA/NO_MONEYFLOW/BASIC_ONLY`）。

收口后的运行规则：

- Theme Catalog 在 Daily 和 CatchUp 启动时日更一次；Theme Member Snapshot 仍由每周 `sync-basic` 采集，不能用当前成员回填历史。
- `ths_member.is_new` 至少出现一个有效 Y/N 时只保存 Y；该列缺失或全空时兼容保存全部。成员按题材分片获取，空结果或异常额外重试一次；仍失败的题材记录为 `CURRENT_MEMBER_EMPTY`/missing 并隔离，不伪造 0 成员。整体覆盖率达到阈值时保存正常题材并把快照标为 `WARNING`。
- `ths_theme_daily` 只有 PASS/WARNING 才允许生成 ThemeFactor；ERROR 会保留旧 Raw 和旧 ThemeFactor。`source_coverage` 表示源题材覆盖率，`data_coverage` 表示 Heat 特征可用权重比例，两者不可混用。
- Theme Daily、Moneyflow、Limit 的成功权威快照发生新增、修改或删除时都会建立 Dirty Range；Provider 错误时禁止删除旧 Raw。
- `config/strategy.yaml` 继续控制 Factor/Market/Sector/Trend；`config/opportunity.yaml` 控制 Theme 生命周期、仓位阈值和 Opportunity 综合权重。修改后者会使 CatchUp 识别旧 Opportunity 哈希并补算。
- Tushare 接口运行时安全上限放在 `config/app.yaml` 的 `provider.tushare.safe_limits`，不参与任何策略配置哈希。
- `/api/v1/system/data-calendar` 使用 `CORE_COMPLETE` 和 `OPPORTUNITY_COMPLETE` 区分核心分析完成与题材/机会结果完成。

新增查询接口：

- `GET /api/v1/themes`
- `GET /api/v1/themes/{theme_code}/overview`
- `GET /api/v1/themes/{theme_code}/members`
- `GET /api/v1/opportunities/left-reversal`
- `GET /api/v1/opportunities/right-side`
- `GET /api/v1/opportunities/trends`

首页同时展示申万一级热门行业、热门题材、左侧反转、新右侧确认和趋势强股。趋势池同时展示趋势质量、位置分和过热风险；题材行可打开详情查看成员状态。

### Milestone 10 历史正确性（2026-09-21）

- `Theme.is_active` 只表示当前是否仍在 THS Catalog。历史 Board universe 优先以 `list_date` 为下界，只有缺失时才以系统首次观察日 `first_seen_date` 为保守下界；有值的 `last_seen_date` 是最后一次真实出现在 Catalog 的日期和历史上界。Catalog 观察日使用实际运行日，不把历史 Backfill 截止日期伪装成观察日，也不因发现下架而改写 `last_seen_date`。历史 `ths_theme_daily.expected_rows` 使用该日 Board universe，不使用今天的 active 数量。
- 历史 Theme Member PIT 的完整全量语义从首份 `PASS` 的 `ThemeMemberSnapshot` 才可信；usable `WARNING` 只证明成功题材的局部成员关系。首次运行前已经永久下架、且当前 THS 接口不可发现的题材无法可靠恢复；历史板块数据可回溯范围受当前可发现题材代码限制。空库 Backfill 会先尝试同步当前 Catalog，但不会把当前成员冒充历史成员。
- Board 日行情历史可依 `list_date` 回填，但这不证明历史成员归属；成员广度和股票-题材归属从首份 usable 成员快照起仅对有成员证据的题材可用，缺失题材保持 `NULL`。Opportunity Quality 在 Theme Daily 源质量为 PASS/WARNING 时，以当天实际落库的 `ThemeDaily` 行数作为 ThemeFactor 应有行数；源 `actual_rows` 可包含 extra 代码，不能充当衍生结果分母。源 ERROR 等不可用状态仍跳过该项检查。
- CatchUp 将 Core Raw Repair 和 Theme Raw Repair 分开。Theme Daily 缺失、`ERROR`、`TRANSIENT_ERROR` 会在候选窗口内重试，修复成功后向后重算 ThemeFactor 与 Opportunity；`PERMISSION_UNAVAILABLE` 降级且不重复重试。Theme 源错误不会删除旧可信 Raw，也不会阻塞已判定需要补算的 Core Analysis 或 Opportunity；Theme 修复失败时 Opportunity 仍可降级计算。
- `net_amount_3d` 只在当前日和前两个市场交易日的 Moneyflow 质量均可信且该题材三日都有数值时生成。`ERROR` 日期的旧 Raw 不参与滚动；`SOURCE_EMPTY` 不解释为全题材净流入 0，相应特征为 `NULL`。
- `left_reversal_new` 要求上一真实交易日有记录：今天 S1/S2 且分数达强信号阈值，昨天非 S1/S2 或昨天分数低于强信号阈值。缺失昨天记录不判为首次触发。生命周期 `STARTING` 和 `DIVERGENCE` 分别使用 `config/opportunity.yaml` 中显式的 `starting`、`divergence_min_heat`。
- `provider.tushare.safe_limits.ths_member=6000` 是当前代理侧经验保护阈值，不是 Tushare 官方单次返回上限：达到阈值的题材记录 `POSSIBLE_TRUNCATION`，由成员分片诊断和快照覆盖率共同判定 `WARNING/ERROR`，不会仅因该警告丢弃其他正常题材。代理行为变化时需重新核验阈值。

### Milestone 11.2.3 Raw 与 Theme 快照可靠性（2026-09-23）

- `stk_limit` 将 Provider 全量返回与目标 A 股 Universe 分开：覆盖率和入库都只针对当日目标股票，额外证券只进入诊断。高覆盖率下的 `POSSIBLE_TRUNCATION` 是可追溯 `WARNING`，不会单独阻断 Backfill；低覆盖、重复自然键、必填字段或涨跌停价非法仍是 `ERROR`。
- 当且仅当业务当天的 `daily` 尚未形成并返回空数据时，Backfill 记录 `EOD_NOT_READY` 并延迟当天后续 Raw，同一区间已完成的历史日期不会回滚；历史交易日的 `DAILY_EMPTY` 仍为 `ERROR`。
- Theme Member Snapshot 使用 `config/opportunity.yaml` 的 `member_snapshot.warning_coverage_rate=0.95` 和 `error_coverage_rate=0.90`。`PASS` 是 strict 完整快照；达到错误阈值的 `WARNING` 是 usable partial 快照，可供 ThemeFactor 使用，但缺失题材的成员数、breadth、up rate、new high 和 RPS 字段保持 `NULL`。
- 同一日期的成员快照只允许质量升级：`WARNING -> PASS` 可完整替换，既有 `PASS` 不会被后续 `WARNING/ERROR` 降级覆盖，`ERROR` 也不会执行破坏性删除。诊断保存在 `data_quality_daily.issue_codes`，包含请求、返回、缺失、失败、Provider 警告及覆盖率。
- `ths_member.is_new` 按题材独立解释：某题材存在合法 Y/N 时只保留 Y；另一题材该列全空时仍保留其全部返回成员，二者不得互相过滤。
- `stk_limit` 的目标股票 Universe 为空时任务明确失败，并拒绝任何权威删除或空快照写入，已有涨跌停价数据保持不变。
- Backfill 遇到当天 `EOD_NOT_READY` 时仍以成功延迟结束，但 `progress_pct` 按已完成交易日计算并小于 100%；页面显示“历史数据已完成，今日 EOD 数据待更新”。
- `stk_limit` 将可证明的 IPO 无涨跌幅限制日视为有效 Raw：SSE/SZSE 为上市起前 5 个市场交易日，BSE 为上市首个市场交易日。判定批量读取 `stock_basic` 与 `trade_calendar`，保留 Provider 返回的 `99999.99/0` 等原始值，并在质量诊断记录 exemption 代码和原因。
- 价格特殊值本身不能证明 exemption。缺少上市日期、交易日历不完整、交易所元数据冲突或不在 IPO 窗口内时仍写 `INVALID_LIMIT_VALUE/ERROR`；RawCompleteness 复用完全相同的判定，不能把合法入库数据二次判错。

## Milestone 11.3 登录、部署与研究一致性（2026-09-24）

### 数据库升级与管理员

拉取本版本后先执行：

```powershell
python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = "backend"
python -m alembic upgrade head
```

`alembic upgrade head` 只升级表结构，不拉取 Raw，也不执行因子或 Research 计算。`0021_admin_auth` 新建管理员和 Session 表；`0022_theme_member_interval` 新建历史题材成员区间，并为研究结果增加题材上下文覆盖字段、为任务增加取消标志。

API 首次启动会在管理员不存在时创建 `.env` 中的 `BOOTSTRAP_ADMIN_USERNAME`，默认 `admin`，初始密码默认 `123456`。首次登录必须修改为至少 8 个字符的新密码；已有管理员不会被启动流程覆盖。生产环境必须修改 `BOOTSTRAP_ADMIN_PASSWORD`，通过 HTTPS 提供页面，并设置：

```dotenv
AUTH_SESSION_HOURS=168
AUTH_COOKIE_SECURE=true
```

忘记密码时在服务器交互式重置，不要把新密码写在命令参数中：

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli reset-admin-password
```

### 本地开发启动

终端 1：

```powershell
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 9034
```

终端 2：

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli worker
```

终端 3：

```powershell
cd frontend
npm ci
npm run dev
```

浏览器打开 `http://127.0.0.1:5173`。不要直接打开后端根路径；后端健康检查是 `http://127.0.0.1:9034/health`。需要自动日更时再单独运行 `python -m app.cli scheduler`。

### Compose 生产启动

宿主机只需 Docker Engine 和 Docker Compose，不要求安装 Python、Conda 或 Node.js。`.env` 中的 `DOCKER_DATABASE_URL` 必须能从容器访问外部 PostgreSQL 17。

```bash
git pull
docker compose up -d --build
docker compose ps
docker compose logs --tail=200 backend worker scheduler frontend
```

浏览器默认打开 `http://127.0.0.1:5173`；对外提供服务时设置 `FRONTEND_BIND=0.0.0.0`，并在云防火墙或反向代理中控制访问。Nginx 提供 SPA 并把同源 `/api/` 代理到 backend。五个服务为 `migration`、`backend`、`worker`、`scheduler`、`frontend`，四个 Python 服务复用同一镜像。

### 部署后的数据处理

本版本改用只包含 `universe/benchmark/factor/right_side/trend/market/sector` 的 Analysis Hash。`raw_quality`、`data_quality` 或 Provider 限流参数变化不再令分析身份失效。升级后不要清库，也不要重拉完整 Raw；对需要保留的历史区间提交一次“开始补算”，完成后再提交 Research Eval，使 Derived 和 Research 生成新身份结果。

题材因子、机会池、题材 API、机会 API 和 Research 统一调用 `ThemeMembershipResolver`：可靠历史区间优先，当日此前 usable 快照只补充没有可靠区间证据的成员；已经明确退出的成员不会被旧快照重新加入。页面显示“成员口径”、模式、覆盖率和真实 fallback 快照日期，不再用目标交易日伪造快照日期。

数据页展示最近任务心跳、当前任务、排队/运行数量以及最新 Raw/分析/机会日期。`POST /api/v1/jobs/{job_id}/cancel` 可取消任意 QUEUED 任务；RUNNING 只允许 Backfill、Recalculate 和 Research Eval 在安全点停止，其他任务返回 409。Dirty Repair 主动取消后恢复为 OPEN 且不增加重试次数。每天 03:15 清理 Provider 日志、过期任务日志和失效 Session，不清理 Raw、Derived、质量或研究数据。备份与恢复见 `docs/部署与备份.md`。

浏览器默认日期统一按 `Asia/Shanghai` 生成；Compose 中 backend、worker、scheduler 和 frontend 的 OS 日志时区也统一为上海时区，数据库时间戳仍使用 UTC。前端验证额外执行 `npm run test`。
## Milestone 12.1 安全加固（2026-09-25）

- `APP_ENV=prod` 时强制使用至少 12 位的非默认管理员密码，并要求 `AUTH_COOKIE_SECURE=true`；不安全配置会在 Settings 加载阶段直接失败。
- 登录接口按“用户名 + 客户端 IP”执行进程内失败窗口计数，默认 5 分钟内失败 5 次后锁定 60 秒；成功登录清理计数，失败响应不暴露账号是否存在。
- Session 的 `last_seen_at` 默认最多每 10 分钟更新一次，避免只读页面请求持续写数据库。

## Milestone 12.2 Research V2 收益口径（2026-09-25）

- 原 `ret5/10/20/60` 保持“目标日可执行退出的 gross 收益”；目标日不能卖出时仍为 NULL。
- `mark_retN` 使用目标日复权收盘价计算持仓市值收益，不因跌停或停牌的不可执行状态丢失样本。
- `delayed_exit_retN` 在目标日及之后最多 `executable_exit_search_days` 个交易日内寻找首个可卖出日，并记录日期、价格和延迟天数。
- `net_retN` 和 `net_delayed_exit_retN` 应用佣金、卖出印花税和双边滑点。公式为 `exit_price × (1 - commission - stamp_tax - slippage) / [entry_price × (1 + commission + slippage)] - 1`。最低佣金仅为未来组合回测预留，不在无资金规模的事件评价中应用。
- Research 页面并列展示可执行、持仓市值、延迟退出及净收益，不再把不可退出样本静默排除为看似更好的结果。

## Milestone 12.4 Realtime Kline 与 Provider（2026-09-25）

- Realtime Kline 与 Worker 共用 Logging Provider Gateway，API 触发的 Tushare 区间请求进入 `provider_api_log`。
- Expected dates 按交易日历与股票上市/退市有效期取交集，并排除已有 PIT 交易状态确认的停牌/不可交易日期。
- 仅把缺失交易日合并为连续区间后请求 Provider，不再因缺一天重拉完整窗口；区间响应使用默认 120 秒的进程内 TTL 缓存。

## Milestone 12.5 服务心跳与 EOD 重试（2026-09-25）

- 新增 `service_heartbeat`，backend、worker、scheduler 在空闲时也持续登记实例心跳；Runtime API 以 120 秒为默认阈值返回 UP/STALE/DOWN，并单独展示数据库可用状态。
- Scheduler 在 18:10 至 20:30 分段检查当日 EOD readiness。同一交易日尚未完成时通过既有任务锁幂等补排 CatchUp；Production 当前身份数据就绪后转为补排 Research，避免晚到数据让当日研究永久错过。

## Milestone 12.6 工程收口（2026-09-25）

- `config/strategy.yaml` 由 Pydantic typed schema 校验，未知字段直接报错，避免拼写错误被静默忽略。
- CI 后端测试启用覆盖率并要求 `backend/app` 不低于 70%；前端 Vitest 同步生成覆盖率报告。
- Python 生产镜像改用无特权 `appuser` 运行。迁移、Backend、Worker 与 Scheduler 仍复用同一镜像。
- 配置校验、登录防护、Provider Gateway 与服务心跳保持独立模块，后续修改无需继续扩大核心入口文件。

## Milestone 12.7 Research 与调度正确性收口（2026-09-25）

- 股票正常退出与最终可退出统一校验 Raw、Trade Status、停牌、跌停和价格完整性；Research 身份升级为 `research_eval_v3`，旧 v2 结果保留。
- 停牌 Horizon 的 Mark Return 使用入场日至目标日之间最近有效复权收盘价，并记录 `mark_trade_dateN`；绝不读取目标日之后价格。
- Future Window 按批次长度、最大 Horizon 和延迟搜索天数动态计算，消除批次尾部 H60 数据不足。
- Scheduler 对同一目标交易日和完整 Research Identity 的成功自动任务保持幂等；手工 Research 仍可重跑。
- Realtime Kline 无缺口时不初始化 Provider，空响应使用默认 1800 秒负缓存；服务心跳周期统一读取配置并保留 30 天。
- Research UI 使用“最终可退出收益”语义并展示真实延迟率；前端覆盖率门槛为 Statements/Lines/Functions 20%、Branches 10%。

## Milestone 12.8 Research 正确性补丁（2026-09-25）

- Research 身份升级为 `research_eval_v4`。真实停牌状态行即使没有 Raw，也优先解释为 `SUSPENDED`；退市或非活跃状态解释为 `NOT_ACTIVE`。
- Scheduler 回刷跨度按 `max horizon + Next Open + delayed search days` 动态下限计算，当前至少回看 66 个交易日并查询 67 个日期。
- MFE20/MAE20 在明确停牌的市场日使用前一有效收盘价作为当日 high/low mark；普通数据缺失仍拒绝计算，避免掩盖质量问题。
- Analytics 新增最终退出成功率、最终退出未解决数和未解决退出率；Realtime 当日及最近一日空响应使用短 TTL，历史空响应继续使用长负缓存。

## Milestone 12.8.1 Research 正确性收尾（2026-09-25）

- Research 身份升级为 `research_eval_v5`，入场与退出统一按 Trade Status、停牌、非活跃、Raw 完整性和价格限制的顺序校验。
- 最终退出统计区分成功、观察完成后仍未解决、搜索窗口尚未完整观察三种状态；成功率和未解决率只使用已完成观察样本作为分母。
- 自动 Research 在排队前复用生产分析完整性检查覆盖整个 67 日回刷窗口；任一中间交易日缺失时不执行 replace-slice。
- 股票目标日位于 `delist_date` 之后时，不再把退市前最后成交价作为普通停牌式 Mark Carry Forward；退市现金结算与强制损失规则留给 M13 Execution Rule 明确定义。

## Milestone 12.8.2 Research 最终退出语义收尾（2026-09-26）

- Research 身份升级为 `research_eval_v6`；股票与题材的最终退出状态持久化为 `SUCCESS`、`PENDING`、`UNRESOLVED` 或 `DATA_INCOMPLETE`。
- 最终退出成功率与未解决率只以 `SUCCESS + UNRESOLVED` 为分母；待观察和数据不完整样本分别统计，不再解释为交易失败。
- Analytics 数据库查询显式读取退出窗口成熟度和最终状态；SQLite 数据库链路测试覆盖 Opportunity 与 Theme，防止 ORM 已有字段但查询遗漏。
- Theme 原始来源不可用或当前身份因子缺失时跳过对应日期，不对已有 Research 结果执行破坏性 replace-slice；股票 Research 继续正常运行并记录警告。

## Milestone 12.8.3 Pre-M13 正确性收尾（2026-09-26）

- Research 身份升级为 `research_eval_v7`。延迟退出搜索路径一旦在首个可执行日前遇到行情、交易状态或退出价格缺口，该 horizon 立即记为 `DATA_INCOMPLETE`，不得被后续可成交日覆盖为 `SUCCESS`；停牌、跌停和非活跃等已知不可退出原因仍可继续向后搜索。
- M12.8.4 将 Research 身份升级为 `research_eval_v8`，并统一 CatchUp、Scheduler、Opportunity Research 与 Theme Research 的分析就绪判定。Opportunity 与 Theme 都先通过 factor/market/sector/state 核心完整性门禁；Opportunity 额外要求非空 state 与 `opportunity_vs_state` 可用，Theme 独立要求题材源和题材因子覆盖可用，不再被 Opportunity 覆盖率误判放行或阻断。未就绪日期不进入 replace-slice，已就绪但业务筛选为空仍会权威清空当前 v8 slice。
- M12.8.5 将 Research 身份升级为 `research_eval_v9`，并把 Sector 完整性从“当前身份至少一行”收紧为日期级 expected-set 覆盖。Expected Sector 由当天当前身份且 `eligible=true` 的 StockFactor 与当天有效的 SectorMember 区间连接后取 distinct sector_id；Actual Sector 仅统计当前 `SECTOR_CALC_VERSION` 与策略 hash。Production cross-table quality 和 Research Core Readiness 共用这一判定，Research 只接受 PASS，WARNING/ERROR 日期只跳过且不删除已有结果。
- M12.8.6 将 Research 身份升级为 `research_eval_v10`，Transition Research 在 destructive replace 前统一校验事件日、真实前一开市日的 Opportunity source readiness，以及已发生的最多 20 个未来开市日的 Core Readiness；未就绪日期只跳过并保留已有 Transition slice，尚未发生的未来日期不阻断正常未成熟结果。Sector expected coverage 达标但存在 extra sector 时降为 WARNING，Research 继续 fail-closed。Transition v10 通过包含完整 Research config 的 `research_config_hash` 与 v9 隔离，无需数据库迁移。
- M12.8.7 将 Research 身份升级为 `research_eval_v11`。Transition 的事件日和真实前一开市日改用 Opportunity/State 精确等量门禁；候选事件按 `(event_trade_date, ts_code)` 批量核对已发生未来窗口内当前 Factor 对应的当前 State。只要事件股票存在 Factor 而缺少 State，该事件日即 fail-closed、保留原 Transition slice；无候选事件的完整日期仍可权威清空。本次仅升级 Research 配置身份，不新增数据库迁移。

## Milestone 13.1 Portfolio Backtest Foundation（2026-09-27）

- 新增独立 typed `PortfolioConfig` 与 `ExecutionConfig`，金额、价格、成本和权重在业务层使用 `Decimal`；M13.1 API 只启用 `BACKTEST`。
- `0029_m13_1_portfolio_foundation` 新增 Backtest Run、Order、Fill、Position Daily、NAV Daily 五张表。Backtest 定义冻结 Strategy、Opportunity、Portfolio、Execution 四段完整配置及版本/哈希。
- Candidate Provider 只读取请求日期、当前 Opportunity identity 的 `stock_opportunity_daily`，不回退历史日期，也不重新计算 Factor/State/Sector/Theme。空候选与来源不可用通过 `source_available` 明确区分。
- `TopNEqualWeightPolicy`、Domain Contracts 和 Backtest Engine Skeleton 保持纯业务/依赖注入边界；真实成交解析、Broker、PAPER/LIVE 与 Agent Runtime 均未提前实现。
- 新增受认证保护的 `/api/v1/portfolio` 配置、候选、目标预览及 Backtest Definition 创建/查询接口；创建操作只落 `CREATED` 定义，没有运行接口。
- 详细边界见 `docs/M13_portfolio_architecture.md` 和 `docs/agent_ready_service_contracts.md`。

## Milestone 13.3.2 Ledger and Frozen Run Consistency (2026-09-30)

- Current identities are `portfolio_v3`, `execution_v3`, `accounting_v3`, and `backtest_v6`. Accounting v2/backtest v5 and older definitions are query-only.
- Run `python -m alembic upgrade head` after updating. Migration `0034_m13_3_1_closeout` adds `portfolio_rebalance_plan.input_hash` and requires it for `portfolio_v3` plans; it does not rewrite historical v2 rows.
- Execution, Accounting, Rebalance, and AccountGateway validate the frozen Strategy, Opportunity, Portfolio, Execution, and Accounting snapshots and hashes under the run-row lock. Runtime Strategy/Opportunity identity drift fails closed.
- Execution and Rebalance reconstruct decision configuration from the Run snapshot. Per-run initial cash and benchmark overrides are frozen into that snapshot and validated against Run columns.
- START_OF_DAY reads the exact calendar `pretrade_date` NAV and positions, reconciles count/value/total/NAV invariants, unlocks T+1 quantity, and then validates current status plus D-1/D adjustment factors.
- Same-day NAV or Plan rows seal OPEN. A sealed Plan permits only an identical Accounting retry, and Rebalance accepts only the persisted, internally consistent Close snapshot.
- Existing holdings keep their raw economic target quantity; only new positions are floored to legal buy quantities. Illegal small deltas remain unapplied and are visible through executable `projected_quantity`.
- Rebalance plans hash canonical target and authoritative close-account inputs. Missing Close, external DTO drift, persisted Close tampering, or changed same-day inputs fail with zero plan/order/cancellation mutations.
- The internal daily protocol is START_OF_DAY, OPEN, CLOSE, AFTER_CLOSE. Public run lifecycle, Performance, corporate-action settlement, PAPER/LIVE, and Broker integration remain deferred.

## Milestone 13.3.3 Accounting Precision and Rebalance Integrity (2026-09-30)

- Identities remain `portfolio_v3`, `execution_v3`, `accounting_v3`, and `backtest_v6`; there is no new migration after `0034_m13_3_1_closeout`.
- Accounting calculates with full Decimal precision and normalizes only the final ledger snapshot to the real PostgreSQL scales: money and prices use 4 decimals, average cost/NAV/weights/exposures use 8, and adjustment factors use 10. CLOSE return values and database reloads therefore compare identically.
- Previous snapshots additionally validate position weights, NAV exposure, unrealized PnL, valuation source, adjustment factor, finite numeric values, and pure-cash boundaries. Position `realized_pnl` is current-holding-cycle cumulative, not run-level cumulative performance.
- Rebalance delegates lot legality and child splitting to the Execution instrument rules. Complete `50/100/150/250` share liquidation is allowed when it is the whole holding and within the order cap; unsafe over-cap odd-lot decompositions return `UNSPLITTABLE_QUANTITY` without creating an illegal order.
- Existing Runs continue to use frozen business configuration. Runtime Strategy/Opportunity/algo identity drift remains fail-closed; compatible-worker selection and interrupted-run recovery are deferred to M13.4.

## Milestone 13.2.1 Execution Integrity

- `config/execution.yaml` 使用 `execution_v3`、`cn_a_share_2026_v2` 和固定 `LIMIT_AT_OPEN` 口径，包含价格 tick、禁止 Partial Fill 的成交策略，以及按日期生效的印花税和过户费配置。
- 内部 `ExecutionApplicationService.execute_open_batch()` 处理 BACKTEST Pending Order。历史 `execution_v1/v2` Backtest Definition 会被明确拒绝；`target_quantity=NULL` 会审计为单订单 `INVALID_QUANTITY`，不会回滚同批合法订单。
- 执行行情必须同时具备 Raw 日线、current TradeStatus、StockLimit row 和 StockBasic 市场资料；任何缺口整批零写入，不会伪装成市场拒单。
- `LIMIT_AT_OPEN` 单笔上限分别为沪深主板 100 万股、创业板 30 万股、科创板 10 万股、北交所 100 万股；超限直接拒绝，不拆单或缩量。
- `0031` 新增逐次开盘尝试账本；`0032_m13_2_1_execution_integrity` 收紧 Order quantity，并以数据库 CHECK 保证 Attempt 的结果、原因、数量、价格和费用一致。
- 当前仍不提供公开 backtest `/run`，不负责 TargetWeight 换算、Rebalance、Position/NAV Accounting、PAPER/LIVE 或券商下单。
- Opportunity Research 使用 `opportunity_vs_state`，Theme Research 使用 `ths_theme_daily` 源状态与 `theme_factor_vs_theme_daily` 覆盖质量作为日期级 ready gate。质量为 ERROR 的日期不会进入 replace-slice，保留已有 Research 结果；生产数据完整但研究筛选为空时仍允许正常替换为空结果。
- 股票与题材共 8 个 `final_exit_status` 字段增加数据库 CHECK，仅允许 NULL、SUCCESS、PENDING、UNRESOLVED、DATA_INCOMPLETE。

## Milestone 13.4 完整回测运行器（2026-09-30）

- 当前不可变身份升级为 `portfolio_v3`、`execution_v3`、`accounting_v3`、`backtest_v7`。历史 Backtest Definition 不改写，版本不兼容时拒绝执行或恢复。
- `0035_m13_4_backtest_runner` 为 Run 增加 Worker 所有权，并新增按 `run_id + trade_date + phase` 唯一的阶段检查点。协议固定为 `START_OF_DAY → OPEN → CLOSE → AFTER_CLOSE → DAY_COMPLETED`。
- HTTP 只负责提交 `portfolio_backtest` Job；Worker 领取后才把 Run 转为 `RUNNING`。重复 execute 返回冲突，取消只在阶段边界生效，心跳超时只转 `FAILED` 并等待显式 resume，不自动重放。
- Execution、Accounting、Rebalance 保留原有独立事务模式；Runner 使用外部事务控制，使阶段业务结果与 COMPLETED 检查点在同一事务提交。恢复前核对冻结身份、阶段输入指纹与订单/尝试/Fill/NAV/Position/RebalancePlan 证据，任何漂移或未封存业务结果都拒绝恢复。
- D 日 AFTER_CLOSE 只为区间内下一真实开市日生成计划；区间最后一天记录 `NO_PLAN_OUTSIDE_RANGE`，不会产生区间外订单。
- 新增受认证保护的 `execute`、`cancel`、`resume`、`progress`、`nav`、`positions`、`orders` 接口；结果查询按 run_id 隔离并分页，订单结果同时携带 Attempt 与 Fill 审计线索。
- 当前输入指纹用于检测运行期间及恢复时的历史数据漂移，但不等价于完整行情版本快照。复杂 Performance、PAPER/LIVE、Broker 和 Agent Runtime 仍不在本里程碑范围。

## Milestone 15.1 Strategy Experiment Foundation（2026-10-05）

- 新增严格 typed `ExperimentConfig` 与固定 `experiment_v1 / GRID` 契约。M15.1 只允许搜索 Portfolio 的 6 个字段；未提供字段继承 Base Portfolio Config，未知 Strategy、Opportunity、Execution 或 Accounting 搜索字段直接拒绝。
- Grid 会先做数值升序、Decimal canonicalization、重复值和上限校验，再按固定参数顺序展开。每个 Trial 持久化完整 6 参数、完整 Portfolio snapshot 及稳定 hash；非法组合使整个 Experiment fail closed，不跳过、不截断。
- `0041_m15_1_experiment_foundation` 只新增 `portfolio_experiment` 与 `portfolio_experiment_trial`。Experiment/Trial 不复制执行状态；Trial 的权威状态来自绑定的 `portfolio_backtest_run` 和 `job_run`。
- 创建 Experiment 只在一个事务写入定义与全部 PLANNED Trial，不创建 Run/Job。Start 先在一个事务内锁定并物化全部 Child Run，再按 Trial 顺序复用 M13 `BacktestApplicationService` 幂等派发。
- 单次 Backtest 与 Experiment Child Run 共用 `BacktestRunFactory`，冻结相同的 Strategy、Opportunity、Portfolio、Execution、Accounting 配置与版本/哈希。Start 前 Runtime Source Identity 漂移会返回 `EXPERIMENT_SOURCE_IDENTITY_DRIFT`，且零 Run、零 Job。
- 新增受认证保护的创建、启动、详情、Trial 分页/详情和取消接口：`/api/v1/portfolio/experiments`。Experiment 状态和进度从 Child Run 动态投影；取消先提交 Parent stop gate，再复用 M13 安全取消语义。
- M15.1.1 收口取消/派发 TOCTOU：每个 Trial 在 Experiment advisory transaction lock 与 Parent row lock 保护下重新读取停止门，并在同一事务窗口调用 M13 `execute()`。取消先提交 Parent gate、释放 Experiment 锁，再逐个调用 M13 generation-aware cancel；固定锁序消除反向等待。
- Phase A 物化继续一次提交、失败全回滚；Phase A 后崩溃与部分派发崩溃均可原位重试，复用既有 Run/Job。FAILED/CANCELLED Child 不会被 Start 隐式恢复，手工恢复继续只走 M13 `resume()` 并由 Experiment 动态观察。
- 状态投影补齐全 CANCELLED、SUCCESS+CANCELLED、FAILED+CANCELLED 等终态组合；生命周期结构化日志使用字段白名单，不记录完整配置、参数空间或凭据。
- 本阶段不自动生成 M14 Performance/Risk/Trade/Period，不做排名、最佳策略、Pareto、Random/Bayesian 搜索、Walk-forward/OOS、前端实验工作台或 Experiment Parent Job。
- 完整冻结、并发、恢复与取消边界见 `docs/M15_experiment_architecture.md`。

## Milestone 15.2 Experiment Evaluation & Selection（2026-10-06）

- 新增固定 `experiment_eval_v1`、严格 typed Evaluation Policy 与固定方向 Metric Catalog。Policy、静态配置和冻结来源分别生成稳定 SHA-256 identity；相同 identity 复用旧 Artifact，不覆盖历史结果。
- Evaluation 只读 M15.1 Trial 与 M14 Performance/Risk/Trade/Period 持久化结果。所有 Trial 必须终态；SUCCESS Trial 缺少任一 M14 阶段或跨 Trial 日期、版本、配置、benchmark、period keys 不兼容时整体 fail closed，且不会自动补算 M14。
- `0042_m15_2_experiment_evaluation` 新增 Report、逐 Trial Evaluation 与 Parameter Sensitivity 三张表。FAILED/CANCELLED Trial 以 EXCLUDED 行留痕；SUCCESS Trial 执行 typed constraints、Decimal Pareto fronts、确定性 ranking 和六参数 marginal sensitivity。
- 月度稳健性只从 `period_v1` MONTH rows 派生 positive month rate、worst month return 与 N-1 sample volatility，仅表示 in-sample monthly stability。无可行 Trial 仍产生 SUCCESS Artifact，但 shortlist 为空、selected trial 为 NULL。
- Evaluation Job 以 Experiment + Policy 的稳定 PostgreSQL advisory transaction lock 去重；Artifact flush 与 Job SUCCESS 同事务提交。Heartbeat recovery 先 fresh recheck，旧 Worker 丢失 lease 后回滚未提交 Artifact，且不自动创建 replacement。
- 新增 readiness、calculate、detail、trial page、sensitivity 与 history API。rank 1 只能称为 selected in-sample research candidate，不是生产最优策略或自动部署建议。详细契约见 `docs/m15_2_experiment_evaluation.md`。

## Milestone 15.2.1 Evaluation Integrity Closeout（2026-10-07）

- M15.2 Source Gate 现在会重新验证 Trial 的完整六参数集合及 M15.1 canonical SHA-256 `parameter_hash`；缺键或哈希漂移统一以 `EXPERIMENT_EVALUATION_SOURCE_INVALID` fail closed，且不会生成 Evaluation Artifact。
- Evaluation detail 保留原有顶层字段，并新增结构化 `identity`，便于后续 M15.3/M16 稳定消费 evaluation、experiment、version、config、policy 与 source identity。
- 新增真实 PostgreSQL Closeout 矩阵，覆盖 Trial 终态、四阶段缺失、八项跨 Trial 兼容性、Policy/M14 generation identity、数据库约束、mixed terminal exclusion 与 sensitivity 计数。
- `experiment_eval_v1` 的公式与 0042 结构保持冻结；本轮没有新增 Migration，也没有引入 Walk-forward/OOS、M14 自动补算或生产参数回写。

## Milestone 15.3 Walk-forward / OOS Validation（2026-10-08）

- 新增固定 `walk_forward_v1` 契约。Rolling/Expanding 窗口只基于上交所真实开市日生成，步长固定等于测试期长度，丢弃尾部不完整窗口，并冻结交易日集合与日历哈希。
- Study 冻结 M15.1 Base、六参数 Grid、M15.2 Evaluation Policy、Strategy/Opportunity 来源，以及 Portfolio/Execution/Accounting/Backtest 身份；部署配置漂移不会重写历史定义。
- 每个窗口恰好创建一个训练 Experiment，只接受已完成 Evaluation 的 rank 1 in-sample research candidate；不存在候选时不回退其他 Trial，也不生成 OOS Run。
- OOS 继续复用标准 M13 Backtest Run，窗口间不延续账户状态。系统只读取精确 owner、配置和日期集合匹配的 M14 Performance/Risk/Trade/Period Bundle，不自动计算或恢复 M14。
- Validation Artifact 不可变，冻结训练、选择、OOS 与四阶段 M14 identity；结果包含逐日拼接收益/NAV/相对 NAV、年化收益、最大回撤、样本波动率、Sharpe、退化度和参数稳定性。
- 新增 `0043_m15_3_walk_forward_validation` 五张表、Study/advance/cancel/readiness/validate/detail/history/stability API，以及 validation Job 的所有权 fencing 与 stale recovery。
- 完整边界和数据流见 `docs/m15_3_walk_forward_validation.md`。

## Milestone 15.3.1 Walk-forward Integrity Closeout（2026-10-09）

- 新增 `0044_m15_3_1_walk_forward_integrity`：Window Validation 保存自描述 Train/OOS lineage、精确 M14 owner 和冻结日期 hash，并由复合 FK 与 PostgreSQL append-only trigger 强制约束。
- Source Gate 精确读取 selected Trial Evaluation 钉住的 Train M14 Bundle，逐日比较 Train PerformanceDaily 与冻结训练日期；不选择最新替代 Artifact。
- Validation Policy 从运行时编排配置拆分为 `walk_forward_validation_policy_v1`。完整参数 hash 与六个参数均输出相邻切换统计，默认 frequent/low-dominant warning 阈值均为 `0.5`。
- Study cancel 现在覆盖 Validation QUEUED/RUNNING job；终态事务按 Study → Validation identity → Job 加锁并将 Artifact 与 SUCCESS 原子提交。
- 实际 API 根路径为 `/api/v1/portfolio/walk-forwards`，readiness 返回结构化 blocker，Validation window 子资源直接返回 `identity` lineage。

## Milestone 15.3.2 Validation Identity Closeout（2026-10-10）

- 新增 `0045_m15_3_2_validation_identity`，将完整 Walk-forward 编排配置哈希与 Validation Policy 哈希彻底分离。结果按 Study、版本、Policy identity、Policy hash 和 Source hash 去重；修改 `max_actions_per_advance` 不会重复生成报告，修改验证策略会生成独立报告。
- 0045 前的报告保留为只读 `legacy_v0`，不会伪装成当前 `policy_v1`，也不会与当前 Artifact 合并。`walk_forward_config_hash` 继续作为提交时运行配置的审计元数据。
- Validation Job 冻结 Policy snapshot/hash 和 Source hash；排队后仅非验证配置发生变化时仍可继续，Policy 漂移以 `WALK_FORWARD_VALIDATION_POLICY_CHANGED` 明确失败。
- Readiness 现在一次返回所有窗口中可识别的 Train/OOS 缺失项，并保持稳定顺序；血缘和日期集合损坏继续 fail closed，不自动触发回测、M14 或修复写入。
- PostgreSQL 17 升级、冲突预检、备份、人工处置和受限降级步骤见 `docs/m15_3_walk_forward_validation.md` 的 `0045 Upgrade Runbook`。
## M16.6 使用与验收

0052 新增冻结研究合同及子 Manifest，不改写历史归档。A–F 已完成验收，阶段与代码映射见 [设计决策与验收记录](docs/M16_6_design_decisions.md)。`config/agent.yaml` 的 `agent.frozen_contract.enabled` 默认关闭；启用必须同时开启 `agent.archive.enabled`，并先对核对过、已备份的部署库升级到 0052。业务库本轮未自动迁移或写入；已有环境不需要重建，不需要重拉 Raw 或补算因子。

研究报告新增合同列表/明细/离线复核、同样本回测/假设敏感性/窗口 TRAIN/OOS 比较及安全导出。只有创建时双锚点的 v4 报告可以请求新比较；旧报告显示“无合同归档”，不提供补历史按钮。内容完整、事实复核、合同复核与比较许可分别显示，算法未重跑。相同口径才授予全局及逐项差值；窗口按原 M15 公式解释退化，percent 差值标为百分点；敏感性默认只展示上下文，不排名。

功能提交 `4f5f2d453704e73fac8c29c084baf10ffa27082a` 的 [最终功能 CI](https://github.com/sssssssssh/ssh_stock/actions/runs/38379683263) 成功：PG17 1298 pytest、Ruff、0052、前端 100 项/81.45% 行覆盖率、build、Docker 和 1440/390 Chromium。36 窗口超过默认 100 合同/1MiB 预算，会拒绝而非假完整，建议按窗口分页查询。36 类矩阵、实测命令、P2 审计风险、开关及无损回滚步骤见 [M16.6 收尾记录](docs/M16_6_closeout.md)。关闭捕获可停止新合同产生，但必须保留 0052 数据和 v4 兼容读取；已有合同禁止强行降级或删除。

## Milestone 16.1 只读研究 Agent 工具层（2026-10-10）

- 当前仅启用 `tools_only`，`llm_enabled=false`，不需要填写任何模型 API Key，也不连接云端模型。
- 受认证 API 为 `GET /api/v1/agent/status`、`GET /api/v1/agent/tools` 和 `POST /api/v1/agent/tools/execute`；继续使用网页现有登录 Cookie。
- 固定工具只有 `data.coverage`、`market.snapshot`、`sector.top`、`theme.top`、`opportunity.list`、`backtest.summary`、`performance.summary`、`walk_forward.summary` 八个。
- Agent 只读已持久化数据，使用独立 PostgreSQL READ ONLY 事务并统一 rollback；不会拉取数据、补算、创建任务、运行回测或修改报告。
- 配置位于 `config/agent.yaml`。默认输出上限 64 KiB，SQL statement timeout 为 5 秒；生产部署无需新增环境变量。
- `performance.summary` 在同一 Run 存在多个 Performance Report 时必须提供明确 `report_id`，禁止模糊选择 latest。
- 详细依赖清单和安全边界见 `docs/m16_1_contract_inventory.md` 与 `docs/M16_agent_architecture.md`。

### M16.1.1 可靠性收口（2026-10-10）

- 工具目录的 `timeout_seconds` 表示同步调用的端到端软预算；超时结果以 `TOOL_TIMEOUT` 拒绝，但不会强制杀死 Python handler。单条 SQL 的 5 秒限制由 PostgreSQL `statement_timeout` 执行，超时返回安全的 `STATEMENT_TIMEOUT`；生产反向代理仍应配置 HTTP 超时。
- `max_records` 只表示顶层记录数。`data.coverage` 最多聚合 32 个数据集，Evidence 和 Warnings 有独立数量上限，最终结果继续限制为 64 KiB。结构上限与字节上限分别返回 `RESOURCE_LIMIT_EXCEEDED` 和 `OUTPUT_LIMIT_EXCEEDED`。
- 新 Evidence 响应兼容追加 `evidence_version=v2`、`calc_run_id` 和 `content_hash`；`evidence_id` 现在绑定确定性结果内容，历史字段未删除，也没有新增数据库迁移。
- `performance.summary` 使用公共 M14 只读 Bundle 校验，拒绝跨 Run、跨报告族、失败状态或来源身份不一致。Period 缺失时概览仍可返回，但会明确标记 `DATA_UNAVAILABLE:period_report`，不会冒充完整四件套。
- 默认仍只提供原有八个工具，三个 API 路径和鉴权方式不变；`/status` 与 `/tools` 的 `tool_count` 均来自实际 Registry。

## Milestone 16.2 可选证据化研究对话（2026-10-11）

- 新增 OpenAI-compatible Chat Completions Provider 与可替换协议；测试使用无需公网和密钥的
  `FakeLLMProvider`。默认 `config/agent.yaml` 仍为 `mode: tools_only`、`llm_enabled: false`，
  因此升级后原有 `/agent/status`、`/agent/tools`、`/agent/tools/execute` 可在没有模型 Key 时继续运行。
- 启用 Chat 可在 `.env` 设置 `LLM_ENABLED=true`；应用会将有效配置切换为 `llm_chat`。
  `LLM_ENDPOINT`、`LLM_MODEL`、`LLM_AUTH_SCHEME` 可覆盖 YAML 默认值，`LLM_API_KEY` 优先于
  `api_key_env` 指定的旧环境变量。不得把真实 Key 写入 YAML、`.env.example` 或 Git；设置
  `LLM_ENABLED=false` 并重启 Backend 可停止模型访问而保留历史。
- 模型只能看到 M16.1 Registry 中 enabled 且只读的八个工具。每次工具执行使用独立 PostgreSQL
  `READ ONLY` 事务；模型网络等待与聊天写事务分离。工具轮数、单轮/总调用数、Provider 请求、
  总 Deadline、上下文、问题、答案和输出 token 都有配置硬上限。
- 最终回答必须是结构化 JSON，引用只接受本轮真实工具返回的 Evidence ID。服务端分配 `E1...`
  marker，拒绝伪造引用和 `quality_status=ERROR` 证据，并传播日期、身份、readiness 与样本内/OOS
  警告。没有可信证据时返回 `INSUFFICIENT_EVIDENCE`。
- 新增受现有 Session Cookie 保护的会话 API：`POST/GET /api/v1/agent/chats`、
  `GET/DELETE /api/v1/agent/chats/{chat_id}`、
  `POST /api/v1/agent/chats/{chat_id}/messages`。DELETE 仅软归档；跨用户 UUID 统一返回 404。
- Alembic `0046_m16_2_agent_chat` 新增会话、消息、轮次和精简工具审计四张表。
  `(session_id, request_id)` 保证幂等，部分唯一索引阻止同一会话出现两个 RUNNING turn。
  `0047_m16_2_constraint_names` 以幂等、无数据改写方式兼容修正预发布 0046 草稿的 CHECK
  约束名称；最终 0046 的全新安装会直接 no-op。0046 在存在任何聊天历史时拒绝 downgrade，
  避免静默丢失对话和审计数据。
- 当前不提供流式输出、前端聊天页、外部网页搜索、自动创建任务、策略修改、交易或 Broker 接入。
  完整架构、安全边界与运维回滚见 `docs/M16_agent_architecture.md`。

### M16.2.1 对话可靠性与证据完整性（2026-10-11）

- 单轮总 Deadline 现在覆盖上下文读取、模型重试、多轮工具、缓存、审计、Evidence 编译和最终写库。
  工具得到实时剩余预算，实际软超时取剩余预算与工具上限的最小值；PostgreSQL
  `statement_timeout` 也不会超过该预算。超时分别返回 `TOTAL_DEADLINE_EXCEEDED`、
  `TOOL_TIMEOUT` 或 `STATEMENT_TIMEOUT`，失败轮次会落为 FAILED，不保留 RUNNING。
- 最终 JSON 新增可选 `claims`。定量 FACT/COMPARISON 必须逐项给出 Evidence ID、受控记录路径、
  值、单位、日期和实体；服务端直接核对同轮真实工具记录并重建安全答复。错误收益率、排名、实体、
  日期、单位、路径或伪造引用会降级为 `INSUFFICIENT_EVIDENCE`，不会原样展示模型数字。
- 同日排名、同实体跨日、独立回测、TRAIN/OOS 四类比较由后端确定性策略约束。合法跨日会明确每条
  事实日期并提示上下文；身份不足、计算口径冲突或把训练集冒充 OOS 的比较会被拒绝。
- 新 Turn 把规范化问题内容与 chat/owner/契约版本绑定为 SHA-256。相同 request ID 仅在内容 hash
  相同且已完成时幂等重放；复用 request ID 发送不同问题或命中旧 NULL hash 会返回 HTTP 409
  `IDEMPOTENCY_CONFLICT`。
- 升级执行 `python -m alembic upgrade head`，对应迁移为 `0048_m16_2_1_request_hash` 与
  `0049_m16_2_1_hash_name`。历史会话不回填、不改写，旧记录保持可读；不要在含用户历史的数据库上
  自行降级。详细边界、验证和已知同步取消限制见 `docs/M16_2_1_reliability_closeout.md`。

### M16.2.2 研究同源、可比性与有界推断（2026-10-11）

- TRAIN/OOS 对照现在通过 M15 已持久化强关联核验 Study、Window、Selected Trial、
  Train Run 和 OOS Run；历史链路不完整时返回 `UNVERIFIABLE`，归属冲突时返回
  `MISMATCH`。Study 级 OOS 汇总不能作为单窗 OOS 事实。
- 独立回测比较使用完整 M14 bundle 和 Run 快照生成三态决策。`COMPARABLE` 才允许
  无条件定量比较；`CONTEXT_REQUIRED` 只能并列事实并列出口径差异；
  `INCOMPATIBLE` 拒绝定量优劣结论。
- 有界 INFERENCE 只接受枚举假设、已验证支持 Claim、不确定性和限制。对外文本由
  服务端模板生成，不使用模型原文中未验证的数字、日期、排名或确定因果。
- 决策、原因码、已验证字段引用、策略版本和 Evidence v2 身份继续保存在原有
  消息 JSON 元数据，所以本阶段无新 Alembic 迁移。详见
  `docs/M16_2_2_comparison_closeout.md`。

### M16.3 智能研究工作台（2026-10-12）

- 左侧导航新增“智能研究”。页面提供会话分页、新建/切换/归档、聊天流、上下文选择器、三态回答、工具轨迹以及桌面证据栏/移动端证据抽屉。股票池、行业热度和回测分析均可通过“带入智能研究”入口传递显式选择器。
- Registry 版本为 `m16.3-v1`，当前发布九个只读工具。新增 `walk_forward.window_lineage`，输入明确的 `study_id`、`validation_id`，可选 `window_no`，并支持 `limit<=50`、`offset>=0` 分页；它只读取并验证已保存的 Window/Trial/Evaluation/M14 报告链路。
- 回答返回 `answer_status`、`verified_claims` 与脱敏的 `rejected_claims`。混合结果为 `PARTIAL_VERIFIED`；完全没有有效 Claim 才是 `INSUFFICIENT_EVIDENCE`。旧消息由 API 读取层兼容映射，不改写数据库历史。
- 默认仍为 `mode: tools_only`、`llm_enabled: false`。此时工作台可查看历史但不能发送。推荐在 `.env` 设置 `LLM_ENABLED=true` 与模型连接参数后重启 Backend；前端不保存模型密钥。
- 本阶段没有模型或表结构变化，不需要新增迁移；常规部署仍执行 `python -m alembic upgrade head` 以确认数据库位于仓库已有最新迁移。
- 上下文选择器不是 Evidence，所有数值必须来自当前轮只读工具并通过服务端校验。工作台不会触发数据拉取、因子补算、回测、参数修改或交易。

### M16.3.1 工作台请求和历史恢复

- 进入会话默认显示最新 50 条，点击“加载更早消息”可继续查看全部历史。切换会话保留该会话的草稿、已加载消息与滚动位置。
- 断线或 HTTP 响应丢失后先查询服务端结果。已经完成时显示历史回答；仍运行时显示状态并提供“刷新状态”；未知且尚未入库时可点击“沿用原请求重试”。明确失败提供“作为新消息重试”，原多行问题会恢复到编辑框。
- 发送期间可以切换会话；状态、错误与回答只更新所属会话。刷新页面会从服务端恢复运行中的请求。归档前必须先处理完该会话的待确认请求。
- Evidence 的“打开业务详情”使用验证后的定位身份。Window 打开对应 Study/Validation/Window，Run 定位回测；股票与行业高亮实体。历史证据缺少定位字段或当前页面仅支持其他日期时明确提示。
- 本轮无需新增迁移。部署更新 Backend 和 Frontend 后重启服务即可；默认 LLM 开关与密钥配置保持原样。API 兼容表、验收数据生成方式及回滚步骤见 [M16.3.1 验收记录](docs/M16_3_1_workbench_reliability.md)。

### M16.4 不可变研究报告（2026-10-12）

- “智能研究”中有已验证 Claim 的 assistant message 可进入“研究报告”页面生成四类报告：市场复盘、机会复盘、策略复盘和样本外验证复盘。生成过程不调用 LLM，也不重跑只读工具。
- 报告保存 `CLAIM_SNAPSHOT_ONLY` 冻结快照、来源契约和 SHA-256；正文创建后不可改写，只能归档。列表默认隐藏已归档报告，可显式查看。
- 报告支持 Markdown/HTML 下载。HTML 只使用转义后的快照字段，无脚本和外部样式；响应包含下载文件名、`nosniff` 和限制性 CSP。
- 两份报告可生成冻结比较。`COMPARABLE` 才显示 Decimal 差值；`CONTEXT_REQUIRED`/`INCOMPATIBLE` 仅并列事实和原因码，不生成排名。完整日序列未归档时只显示事实表/合法同日柱状图，不伪造净值曲线。
- 历史 `performance.summary` 消息未归档完整 M14 执行/会计/benchmark/交易日契约时，报告明确标记 `EXACT_M14_BUNDLE_NOT_ARCHIVED`，比较以 `EXACT_M14_BUNDLE_REQUIRED` 失败关闭，不隐式选择 latest Artifact。
- 新 API 位于 `/api/v1/agent/reports` 与 `/api/v1/agent/report-comparisons`，沿用 Session Cookie 与 owner 404 隔离。迁移为 `0050_m16_4_reports`；部署执行 `python -m alembic upgrade head`。配置、限制、验收和回滚见 [M16.4 收尾记录](docs/M16_4_research_report_closeout.md)。

### M16.4.1 报告比较正确性与完整性收尾（2026-10-13）

- 新比较按完整指标语义、实体类别/实体、TRAIN/OOS/LIVE 角色、单位和日期逐项配对。重复冲突、未配对指标和来源变化都有明确原因码；全局与逐项状态都为 `COMPARABLE` 才显示 Decimal 差值。
- 比较创建兼容增加 `comparison_intent`（默认 `AUTO`），新政策为 `m16.4.1-report-comparison-v2`。同实体跨日期/来源变化只并列展示；缺 M14 完整 Bundle 或冻结 M15 Window lineage 的策略/OOS 比较继续拒绝差值。
- 打开详情、下载、比较和幂等返回会重新校验 Hash 及冻结关联。损坏返回 `REPORT_SNAPSHOT_INTEGRITY_ERROR` / `REPORT_COMPARISON_INTEGRITY_ERROR`（HTTP 409）。历史记录保持原样；旧政策比较显示风险说明和独立安全视图，不展示历史差值。
- 新报告可展示从冻结事实验证出的同日柱状图，原始数值与单位同时保留在表格。混合单位、来源绑定不明、非法值和点数超限退回表格；没有完整日序列时显示 `SERIES_NOT_AVAILABLE`。
- 不需要 `0051`，迁移 HEAD 仍为 `0050_m16_4_reports`。更新后端与前端并重启，回滚仅回退应用代码并保留数据。部署前备份；完整验收、兼容边界和截图见 [M16.4.1 验收记录](docs/M16_4_1_report_comparison_integrity_closeout.md)。

### M16.5 Evidence Archive 与冻结事实复核（2026-10-13）

M16.5-A 已加入 Evidence Archive 的捕获契约与 `0051_m16_5_evidence_archive` 三张存储表。
`config/agent.yaml` 的 `agent.archive.enabled` 默认 false；B 已接入新聊天的原子归档，
C 已交付只读证据 API 与纯离线复核，D 已交付报告 v3 的 Manifest/Contract 双摘要绑定；
E 的研究与报告页支持归档摘要、证据详情与冻结事实复核，状态分离，旧报告明确不可复核。
不能把已有 Claim 快照描述为完整证据归档。
迁移不回填历史；有归档数据时拒绝降级。A–F 本地验收已完成；启用前备份并核对目标连接，先升级
0051，再部署后端/前端，最后显式启用 agent.archive.enabled。关闭开关不删除已存档证据。
功能交付 e05b36a 已推送 master，[GitHub CI #76 成功](https://github.com/sssssssssh/ssh_stock/actions/runs/38298587068)。
归档状态、完整性、事实复核、比较许可分离；不是行情重拉或算法重跑。M14/M15 完整冻结口径未
实现，收益差值门禁保持。API、资源预算、完整 22 项矩阵、性能、回滚与 CI 见 [M16.5 验收记录](docs/M16_5_evidence_archive_closeout.md)。

### M16.5.1 Evidence Archive 与报告一致性收尾

新 v3 报告可保留结构化有限推断继承的支持事实引用；创建时会在提交前执行与读取、导出相同的冻结契约及 Archive 校验。校验失败不会留下新报告，同 Request ID 修复后可重试。离线复核在页面上分开显示归档完整性、冻结事实字段、比较口径和有限推断支持关系；支持关系通过不代表因果已证实，缺完整 M14/M15 冻结合约仍不能生成收益差值。

本次无新迁移、无历史补档和 Hash 重写，`0051` 保持 HEAD。部署时先备份数据库，再更新后端与前端；若新校验误拒绝，回退应用代码并暂停新报告创建，保留既有 Archive 和报告，不执行降级或清理。测试与依赖审计分类见 [M16.5.1 验收记录](docs/M16_5_1_archive_report_consistency_closeout.md)。

### 智能研究 LLM 连接配置

复制 `.env.example` 中的 LLM 配置项到本机 `.env`，按实际服务填写；真实 Token 只写入本机
`.env` 或部署环境变量，不能提交到 Git。阿里云 PAI-EAS OpenAI-compatible 服务示例：

```dotenv
LLM_ENABLED=true
LLM_ENDPOINT=https://your-eas-host.pai-eas.aliyuncs.com/api/predict/your-service/v1
LLM_MODEL=your-actual-model-id
LLM_AUTH_SCHEME=raw
LLM_API_KEY=your-rotated-eas-token
```

- `LLM_ENDPOINT` 是 API 基础地址，末尾为 `/v1`；应用自动追加 `/chat/completions`，不要在变量中填写完整 Chat URL。`LLM_MODEL` 要与 EAS `/v1/models` 返回的模型 ID 一致，而不只是服务名；服务还必须支持 OpenAI-compatible Chat Completions 和 tool/function calling。
- EAS 网关的 `Authorization` 直接使用 Token，因此选 `raw`；OpenAI-compatible Bearer 服务选 `bearer`。原有 `config/agent.yaml` 的 `api_key_env`（默认 `OPENAI_API_KEY`）仍可作为未设置 `LLM_API_KEY` 时的兼容来源。
- 修改 `.env` 后重启 Backend 进程或相关容器；只重启前端不会更新后端配置。本仓库 Compose 的 Backend 使用项目目录 `.env` 作为 `env_file`；其他部署方式须自行把这些变量注入 Backend 容器。令 `LLM_ENABLED=false` 并重启可关闭新请求，历史会话仍可查看。
- LLM 只在登录后的“智能研究”工作台发送问题时调用：解析问题、按授权调用九个只读研究工具，并生成经服务端 Evidence 校验的回答。数据拉取、基础信息同步、因子/趋势计算、股票池生成、回测和定时任务不调用 LLM，也不会因配置 LLM 而自动执行。
- 未验证 EAS 实际网络请求前，先在自己的环境检查 HTTPS 可达、Token 权限、模型 ID 与 tool calling 兼容性。已在聊天或其他公开渠道暴露的 Token 应先在 EAS 轮换，再填入 `.env`。

### A4236 受控 PG17 能力探针：仅离线开发

本轮仅提供纯Mock合同、安全工件与默认拒绝骨架，代码状态PARTIAL/BLOCKED。
独立签发、持久消费、真实fixture harness未配置；没有新建或连接数据库、Docker或云资源。
`python -m scripts.a4236_cli --check-static --target-sha <完整HEAD>` 在无连接环境且HEAD等于origin时
只做静态检查，成功exit2；`--directory <离线工件>`合法也仅exit3，所有live入口exit1。
不得通过.env、token、push或Git hash放行。见[a4236交付](docs/acceptance/a4236_closeout.md)与
[能力缺口](docs/acceptance/a4236_unresolved_methods.md)；G1未授权，G2总8次待决，G3未授权。

### A42361 真实适配器整改（尚未完成可部署链）

新增真实Ed25519、专用控制库事务适配器、受限PG17命令/固定16SQL worker、watchdog原语和安全证据IO，
只开发及离线测试，未部署/连接PG或启动G1。状态仍PARTIAL/BLOCKED，不能用token/.env/CI激活。
owner/审计服务端、部分创建回收、完整隔离supervisor尚未齐，见[交付与缺口](docs/acceptance/a42361_closeout.md)。
旧CLI/run_live继续硬拒绝，G2总8/G3未授权，不改“空间”业务功能。

### A42361 2026-10-26续作：消费接收与会话绑定

补入仅管理员监听FD可调用的B接收器、固定Unix peer ACL、规范帧/绝对传输期限。
消费与资源预约提交后由另一连接重验控制实例并读回执，不再RPC回调自身；未知提交仍永久停止、不重试。
worker改为预连接lease v2→连接后session v2核验，不提前猜测backend_start，不增加16条SQL预算。
这仍是源码/离线测试交付：owner原始身份/角色/会话证明、审批写入、独立清理审计、部分创建回收和完整supervisor
仍阻断，未部署/运行任何G1或控制库，不能标CODE_READY。详见a42361交付/缺口与部署前手册。

### A42362 服务端与安全回收整改（PARTIAL / 方法阻断）

本轮新增 A 外部签名审批导入、专用控制账本 SQL/新连接回执、逐资源恢复和独立 E 拒绝合同，
修复旧 Watchdog 直接子进程退出即提前返回的问题；新增受控 Unix IPC/子进程阻塞故障测试。
但 Owner 实际初始化/租约后端、C/E/D 服务接线、E 独立审计存储、完整 cgroup/worker/工件
监督与管理员 FD 启动器仍未闭合，不能把新增类或测试绿灯写成 CODE_READY。
目标 probe 的实际 statement_timeout/read_only 无合法独立证明，保持
METHOD_BLOCKED_NEEDS_PROTOCOL_DECISION；worker/旧创建入口在凭据、连接或资源创建前停止。
没有增加第17条 SQL、改变总8次预热、运行G1或安装服务。样例配置过期且无密钥，units仅审阅模板。
完整源码缺口见 [A42362交付](docs/acceptance/a42362_closeout.md)、
[方法决策](docs/acceptance/a42362_method_decisions.md)及 [72项追踪](docs/acceptance/a42362_test_traceability.md)。
新 002 DDL 只供未来全新专用控制面审阅，不得对现有业务库/控制库执行。

### A42363 G1 服务端收尾源码（默认关闭）

新增独立 host 装配、v2 Worker UID 隔离、固定四资源命令、保留原始身份的恢复、
E 独立审计适配器、cgroup FD 与外层工件监督、六源回执审阅及第五精确冻结叠层。
仅 L0/L1 开发验证；不提供可直接安装/启用的命令。GUC 方法仍待独立批准，
源码状态与未闭合项以 [A42363 交付](docs/acceptance/a42363_closeout.md) 为准。
003 SQL 只供未来专用控制面审阅，不对业务库执行。G1 SQL0、G2 总8待决、G3未授权。

### A42363 集中整改（ENGINEERING_BLOCKED）

新增同源 FixtureIdentity、容器 prepare/start/readiness/stop 状态与原始身份恢复、闭合 RPC
参数合同，修复卷删除 API 身份混淆、E 两轮间账本漂移、Guardian 安装顺序和工件发布前
提前确认 D 终态的问题。运行时命令无真实后代隔离能力即拒绝启动。
动态建库至少9条初始化 SQL，与原8条预算冲突，资源前明确阻断；完整镜像 bootstrap/
认证和安全卷回收仍未闭合，不能称为可部署 G1。没有修改旧16SQL/allowlist或执行实机。
集中范围、60项证据分级、协议候选与剩余工程见
[集中交付](docs/acceptance/a42363_complete_closeout.md)、
[协议 ADR](docs/acceptance/a42363_complete_protocol_ADR.md)。普通 CI 不授予 G1/L2/G2/G3资格。


### A42363 20261027 集中工程审查整改

补充资源删除不重放、原始创建身份/首错持久、PG停止回执恢复、E前中后复核、
Guardian失败关闭和发布不确定保护；新增只读安装FD合同、离线候选GUC parser及
六域Orchestrator跨进程文件SQL模型。生产代码、旧16SQL/allowlist/预算/历史授权与
六份manifest、全部旧测试保持原字节。精确第七层独立校验新差异和全HEAD。

状态ENGINEERING_BLOCKED：审核镜像bootstrap、安全Volume排他删除源码仍缺失；
三份独立ADR默认NOT_APPROVED，安装NOT_DEPLOYED，真实G1/PG17/Podman/cgroup
NOT_RUN_NOT_AUTHORIZED。模型/普通CI不能提升资格，real_probe_sql_executed=0，
G2有效预热8，G3未授权。详见docs/acceptance/a42363_review_closeout.md及三个ADR；
最终SHA的CI/JUnit/ZIP审计单列交付报告，不复用基线绿色证据。


### A42364 G1 工程闭环与独立决策

新增固定 PG17 镜像和原生 bootstrap 源码、候选预算/Owner/SCRAM、持久操作日志、
只读 E 校验、安装包与 FD 入口、四槽 GUC 候选执行器及六域离线证据门禁。
当前为 PARTIAL_ENGINEERING_BLOCKED，不是“只差部署”：全写入者内核排他、
完整运行时装配、UID/socket/只读委托安装及全局成本桥接仍有源码缺口。
三份 ADR 均未签署；旧 8SQL/12commands/2s 和 session_method 拒绝保持生效。
真实 G1/PG17/Podman/cgroup/镜像构建/安装未运行、未授权，实际 G1 SQL 为 0。
G2 总预热 8 待决，G3 未授权；普通 CI 和模型回执不得授予物理或性能资格。
七份历史 manifest 不变；第八层精确锁定 66 文件。用户批准的旧测试适配实际仅
修改 AT59，AT57 无须修改且保持原字节，其他旧测试和生产代码不变。
详见 [集中交付](docs/acceptance/a42364_closeout.md)、
[能力矩阵](docs/acceptance/a42364_capability_matrix.md)、
[运行恢复手册](docs/acceptance/a42364_runbook.md)；本轮不改变业务应用部署方式。


### BIZ-PERF-01 集中整改（2026-10-27，阶段交付 PERFORMANCE_OPEN）

本轮以 master@06b4cd6ee1783c399bdb89264c8da6190f282273 为基线，按最新业务性能任务书
推进；历史 A4/G1 的八份 manifest、协议、样本和授权记录继续保留原字节。
当前业务源码使用独立 BIZ 静态指纹，历史复核明确固定 1e510532bd140110e29b10b6e4eed30fbd573159。
仅普通合同使用版本分支；历史真实测量入口继续拒绝当前业务源码，BIZ 指纹不能签发 G1 授权。
24 个原测试函数及 2 个辅助函数仅适配其历史/当前版本边界，其他原测试保持原字节，新增缺陷回归另行追加。

三项性能开关仍默认 false，不修改业务 .env 或启用生产。真实 daily/recalculate/catchup
Worker 开始时保存三开关、实际源码摘要和可用的本地 Git HEAD，并贯穿子任务；漂移失败关闭。
源码摘要以实际字节为准，Git HEAD 不能代替源码字节；无 Git 镜像明确记录 UNAVAILABLE。
Job 元数据中的 reads 为交付分片，driver_reads 另外记录 psycopg 命名游标 fetchmany 的真实调用与返回行数，
包含 priming 和 EOF；失败 FETCH 的未知返回行数不会伪装为已完整读取。阶段耗时相互嵌套，子任务计数为根累计。
修复紧凑输入中 pd.NA/NaT/Decimal 标量（含小数位和零符号）的丢失及 macOS 可用内存观测；free+inactive
仅为估算，1GiB retained / 3GiB RSS 为失败阈值，不是物理硬限制。

当前 PERFORMANCE_OPEN；百万行 1/3/12 月旧/新各三次完整矩阵尚未验收。
8 股票历史数据不是本轮容量证明；不得宣称 12 月已经改善 30%。允许的真实测量仅限独立标记
PG17 合成实例，数据库物理 ID 校验在任何建库/迁移之前执行，不访问业务云库。
资源不足记录 RESOURCE_DEFERRED，不缩减规模、样本或发布 300s/1000万行预算。
本轮不进入 G1 实机平台、A4-3、历史复用阶段 B 或生产灰度。
详见 docs/acceptance/BIZ_PERF_01_review_baseline.md 和 BIZ_PERF_01_review_protocol.md
（位于同一 acceptance 目录）。最终测试和容量结果以本轮交付记录为准。

本轮实际取得 1,043,000 日线合成 PG17 输入验证计划；完整十表 18 次矩阵因只读资源预检
可用内存 2.08GiB 低于 3.97GiB 预留而 RESOURCE_DEFERRED（不是 OOM 实测或性能通过）。
累计输入核验 3.09/3.43/7.92 秒、最终独立再验 7.92 秒；它们不是优化前后完整任务对照。
尚缺候选/质量/机会热点的代表性计划、增量验证优化和完整 12 月 ≥30% 证据。
常驻 Worker 额外保存进程起始源码身份，不能对已载入旧模块重新贴上新磁盘版本。
交付与启用边界见 BIZ_PERF_01_review_closeout.md（同 acceptance 目录）；同 SHA CI
结果以 Actions 原始工件及最终交付消息为准，正式容量/生产灰度不因普通 CI 通过而获准。


## A42365 G1 Runtime 工程增量（2026-10-28）

本轮未安装或启动 G1 服务。固定工厂、持久预算/恢复和 FD 组件有增量源码，mandatory broker/native/RO mount/服务端装配仍不完整，状态 PARTIAL_ENGINEERING_BLOCKED。不要使用签名或 ordinary CI 代替缺失源码/物理验收。

集中材料：[A42365 closeout](docs/acceptance/a42365_closeout.md)。

## A42366 真实运行安全整改（2026-10-28）

本轮不改变“空间”的启动、部署和业务计算方式，不读取业务 .env、不访问业务数据库，
不重启在途 Worker、不触发高成本实验。修复发布观察校验、持久发布顺序和未知 ACK 恢复，
新增 v5 固定域接收器、预算 RPC 与目标会话身份登记。独立 Reviewer、内核全写者排他、
native 完整计数和 root/RO 安装仍缺失，结论为 SOURCE_PARTIAL_ENGINEERING_BLOCKED。
正式 G1 继续拒绝，不代表已经可部署或物理通过。详见
[交付记录](docs/acceptance/a42366_closeout.md)、[运行边界](docs/acceptance/a42366_runbook.md)。

## BIZ-POLICY-01 补算身份误判修复（2026-10-28）

计算安全身份比较 `backend/**/*.py` 和 `config/**/*.yaml` 的实际内容摘要及原冻结开关，
Git HEAD、CLEAN/DIRTY 仅用于审计，不再因无关文档、测试或日志变动中断补算。
任务与常驻 Worker 的原冻结 Git 快照保留，当前观测另存 `source_diagnostics`；真实源码、
配置或开关变化仍拒绝。`CALCULATION_POLICY_CHANGED` 保留，并附安全枚举原因。
本次不等于提速，不读取云端故障任务、不重拉 Raw、不自动重试失败任务、不热更新 Worker。
升级与新建任务必须先确认旧 Writer 安全停止；详见
[安全重新验证](docs/acceptance/BIZ_POLICY_01_runbook.md)、
[验收与限制](docs/acceptance/BIZ_POLICY_01_closeout.md)。G1 仍未闭环、未获物理授权。

失败原因：`BUSINESS_SOURCE_CHANGED` 为业务代码/配置内容变化，
`OPTIMIZATION_FLAGS_CHANGED` 为优化开关变化，`JOB_FROZEN_IDENTITY_MISMATCH` 为旧任务
冻结身份不匹配，`SOURCE_UNAVAILABLE` 为源码无法可靠读取。不能凭旧截图确定具体原因。
用户选择暂不适配冻结合同，因此业务回归与旧冻结合同 CI 的拒绝结果须分别查看，不视为整体验收通过。


## BIZ-WORKER-02：心跳与安全人工对账（2026-10-28）

保留 BIZ-POLICY 的业务内容身份，Git-only 不作为计算漂移。心跳续租与进度 JSONB 使用
独立短事务，owner/token CAS、1s 锁/3s SQL 时限、单调进度和取消保持生效；失败不解锁未知 Writer。
新增只读 reconcile --dry-run；维护原语须独立核验所有执行者退出和提交确定，默认没有生产 authority。
历史冻结迁移待独立签署，旧 manifest/测试/工作流不改；CONTRACT_MIGRATION_BLOCKED。
百万级三轮容量因资源预检不足尚未执行，PERFORMANCE_OPEN / FIELD_NOT_RETESTED；
不得部署长补算或把隔离心跳回归表示为现场 57014 根因已关闭。
详见 [BIZ-WORKER-02 整改记录](docs/acceptance/BIZ_WORKER_02_review.md)。


## WORKER-02 revision：运行观测闭环（2026-10-28）

独立 WORKER_DIAGNOSTICS_ENABLED 默认 false；普通 Worker 安装根任务诊断上下文，心跳期间及
成功/失败/取消后以独立短事务 owner/token CAS 合并快照，不能提交或回滚主计算的 pinned Connection。
有限标签/数值、128组/32事件；缺失为 NOT_INSTRUMENTED，FETCH 为混合耗时，嵌套阶段不可相加。
PG 会话登记真实 PID/backend_start/实例事实与固定角色/根UUID/token摘要；名字或空列表均非退出证明。
HEARTBEAT_DEGRADED 仅为通信诊断，不能替代执行状态、证明计算成功或自动释放 Writer。
新恢复审批时间/子身份拒绝保护不等于生产 authority 已安装；仍无普通维护 apply/force/unlock 入口。
历史合同审批缺失仍 BLOCKED、PR 保持 Draft；百万行三轮 RESOURCE_DEFERRED，现场 FIELD_NOT_RETESTED。
无新 schema/金融算法/生产 A/B SQL/优化开关变化；不部署、不操作云端或物理 G1。
运行边界、实证和剩余缺口见 [revision交付](docs/acceptance/WORKER_02_revision_closeout.md)。


## WORKER-02-R2：迟到观察与恢复竞态（2026-10-29）

lease时间不回退，健康快照按规范UTC观测顺序CAS写入；迟到线程不能覆盖终态或最终
UNCONFIRMED，终态诊断须匹配实际任务状态。recent快照复制，缺失指标仍NOT_INSTRUMENTED。
三个真实队列根任务OFF/ON合成小输入验证财务发布等价并记录成本，默认开关不变。
内部恢复锁定root/账本并提交前再次核验authority；未知ACK仅新连接只读核对，不重放。
生产authority未安装、合同未独立签署、Linux全量及百万行矩阵仍阻断，现场未授权未复测。
不合并/部署，不改金融公式、生产A/B SQL、schema或历史合同。详见[R2交付](docs/acceptance/worker02_r2/closeout.md)。

## WORKER-02-R4：合并前收据核对

内部重复恢复与未知提交的只读核对现在使用相同的完整收据边界：根/账本执行身份、
ABORTED 且无发布开始/完成时间、原审计身份指纹和 RUNNING 到 FAILED 的转换一致，
并且没有 RUNNING/QUEUED 子任务，才报告已核对；重复调用不会再次中止、消费审批或追加审计。
这不安装生产 authority，不新增 apply/force/unlock，不自动恢复或重试，不授权现场操作。
旧冻结合同未取得独立签署，继续 CONTRACT_MIGRATION_BLOCKED；小型回归不等于容量或上线验收。
本轮不合并、不删分支、不部署。证据及 AT01–AT12 见
[R4 合并前结论](docs/acceptance/worker02_r4/merge_readiness.md)。

## WORKER-02-R5：合并阻断诊断

本轮不改变业务运行方式。新增 `scripts/worker02_r5_preflight.py` 检查实际内核和工具能力；
`scripts/worker02_r5_diagnostics.py` 仅由测试命令显式加载，记录两项未归因失败的顺序及脱敏上下文。
只读数据库快照仅允许独立标记、物理身份已验证的随机测试库，不读取业务 `.env` 或连接云端库。
它不会自动启用、修改测试断言、释放 Worker、触发补算或安装恢复授权。
诊断复用步骤、真实测试结果及不可合并原因见 [R5 验收](docs/acceptance/worker02_r5/validation.md)
与 [R5 门槛](docs/acceptance/worker02_r5/merge_readiness.md)。局部通过不替代全量、容量或现场验收。
