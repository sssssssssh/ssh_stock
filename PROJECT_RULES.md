# 当前执行规则补充（2026-12-08）

单人项目当前FACTOR-02执行意图来自负责人明确任务，不再依赖Owner Approval/APPROVE或凭证部署；旧条款涉及这些文件时仅按原日期/版本解释。Wave唯一身份、Lease运行锁和心跳、源码/Policy SHA、PG17隔离身份、ResourceGuard、事务、资源预算及安全退出继续有效。生产/不可逆操作仍需明确范围。决定见[执行简化](DECISION_LOG.md#dec-20261208-execution-auth-simplification)，唯一状态见[项目状态](PROJECT_STATUS.md#factor02-execution-auth-simplification-current)。

# 项目开发规则

<a id="current-rule-index"></a>

## 现行规则索引与历史适用范围（2026-11-29）

业务权威顺序仍为 PRD → 系统设计 → 本规则 → README；执行入口见[AGENTS](AGENTS.md)，
唯一任务和结果见[当前状态](PROJECT_STATUS.md#gp-g03-closeout-current)。下文同名“当前阶段”、
“本轮”“暂不适配”“禁止合并”均需结合其日期/提交与后续明确决定理解，不作为永久开发冻结。

| 分类 | 本文现有入口及有效边界 |
| --- | --- |
| 长期工程 | 文档权威顺序、架构规则、安全规则、可迁移规则、文档维护规则；PG17/Alembic、API入队、独立Worker/Scheduler、Provider协议 |
| 长期业务 | PIT/缺失非0、当前身份过滤、历史快照append-only、S0–S6/收益/Decimal冻结；M13–M17版本和owner/generation合同 |
| 写入与可靠性 | 数据任务队列、安全取消、V1.1原子发布与V1.2安全入口；B优先遮蔽A、首次preimage、tombstone、500批次、锁序及原预算 |
| 现行安全门禁 | S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、PERFORMANCE_OPEN；真实执行/资源/生产授权分别判断 |
| 历史阶段约束 | A4/G1/BIZ各段保留原协议、固定hash和当时负例；其历史身份不授予当前业务源码运行资格 |
| 已完成接续 | W04A历史字节与当前治理分离，R1 V1/V2/V3保留，V4仅OFFLINE_INTEGRITY_ONLY且execution_authorized=false；不修改旧manifest |
| 已退役路线 | D01–D23逐批全量归档、旧121路径归档计划与Native继续开发停止；本机188项删除仍需正常审批 |

当前文档可合法维护；历史冻结内容仍从其明确原提交/固定材料验证，不用当前字节替换旧pin，
不按整个目录转移安全测试。旧正式决策、原manifest和正反例继续保留。新增临时任务限制写入
任务入口/状态和必要决策，不继续堆入本规则。具体接续见 DEC-20261128-GP-SIMPLIFY-02-R1-001、
DEC-20261128-GP-SIMPLIFY-FINAL-001及 DEC-20261129-GP-G03-CLOSEOUT-001。

下方原业务条款和历史记录保持原文；长期不变量继续有效，临时限制按上表的版本范围适用。

## BIZ-PERF-04-E 只读证据包（2026-11-06）

负责人授权独立标准库A～D证据索引、离线校验及master提交推送。
integrity=VALID只证明固定12项原始字节、结构及身份/阶段语义一致，不授予任何执行资格。
原件append-only，A历史SQL归属UNKNOWN、B合成元数据边界、C未评估状态分别保留；
D真实安装Run42156106471已核验VERIFIED，不覆盖旧离线NOT_VERIFIED快照。
字段/schema、规范JSON摘要、固定历史来源、输入上限、原子报告和非声明项见
[04-E合同](docs/acceptance/BIZ_PERF_04_E.md)。不接入应用或旧控制器，不改现有8份Workflow。
旧源码/锁/manifest/测试断言、金融/SQL/PIT/发布和授权机制不变，03-A/R1仍PARTIAL。
04-F、数据库、Worker、资源探针、容量/性能实验、生产和部署均须另行授权。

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

## CI-OPT-01 编排合同版本（2026-11-03）

负责人审阅 W00 后明确回复“开始修改”，批准最小文档分流及必要编排合同适配。
当前开发工作流以 e697fc80 的完整步骤为基准，仅允许显式说明块分流、真实结果汇总与新增回归；
旧命令、覆盖率、金融/PIT/发布/Owner/未知 ACK 负例保留，历史 Git 对象、manifest 和授权策略不改。
未修改旧 pytest 收集/安全插件，不把文档检查记为完整回归或性能资格；详见 docs/tasks/CI-OPT-01.md。
本支撑任务不关闭 BIZ-PERF-03-A-R1 的 PARTIAL，不授予新的生产或高成本实验权限。

## BIZ-PERF-03-A-R1 受限诊断整改（2026-11-03）

负责人已批准预注册方案。仅修复诊断事件安装/清理、根上下文归属与失败 FETCH 未知行数，
保留默认关闭及原业务、SQL、事务、身份和发布语义。有界定位 OFF 出现原生崩溃、ON 成功，
原因未定，三对开销与完整验收未完成，继续 PARTIAL，不声明提速或进入后续阶段。
实现、回归与停止证据见 [R1 交付](docs/acceptance/BIZ_PERF_03_A_R1_closeout.md)。

## BIZ-PERF-03-A 诊断边界（2026-11-02）

负责人已审阅 W00 并授权实施、提交推送。新 PERF_DIAGNOSTICS_ENABLED 默认 false，
与旧 Worker 诊断独立；只写本地任务工件，不增加业务查询或改变事务、取消、身份和发布语义。
未知计数保持 null，execute/fetch 不是纯服务器/网络时间；嵌套 inclusive 时长不能相加。
诊断异常不得替换业务异常，子任务终态不得覆盖根状态，未知提交不能伪称成功。
开销超过 3% 或完整回归未通过时保持 PARTIAL；不授权生产、百万行实验或后续优化。
实际映射与缺口见 docs/acceptance/BIZ_PERF_03_A_closeout.md。

## BIZ-PERF-02 候选质量写入范围（2026-11-02）

PR #1 已按负责人明确授权合并，后续在 master 开发，未经新指令不再新建开发分支。
本阶段实测了跨表质量五行合并候选，但 18 个对照中 1 月整链中位数回退 5.34%，
超过预先登记的 5% 上限，业务优化已撤回；当前质量实现恢复基线的六次单行写入。
候选提交和原始证据保留；新增六项候选专用测试显式加载被拒绝的 6c4096e 版本，
不代表当前启用，不改变原测试路由；另有当前实现的质量安全回归。
自然键、串行 ID、首次原像、校验顺序、事务、A/B、500 行上限、300 秒预算及所有金融公式保持原样。
无跨根任务/连接/事务缓存，四个原优化开关仍默认 false，不操作云端、Raw、迁移或生产服务。
新旧实际执行计划、计时和三轮交替小样本必须独立留证；不足百万行不能宣称容量或 30% 整链验收。
九对输入、输出、身份和发布结果全等，但不能用阶段提速替代整链保留条件；不追加轮次或放宽门槛。
撤回结果和剩余验收见 docs/acceptance/BIZ_PERF_02_design.md 与 BIZ_PERF_02_closeout.md。
R1 核验仅将 8f4e6071 的工程 CI 记为已通过；A05/A06 保留 PARTIAL，历史候选测试、
DIRTY 本地回执及脱敏 CI 用例结果不得混成同一身份的完整验收；性能/容量仍开放。
历史源码合同、manifest、原正反例及旧验收记录不改写；生产和高成本实验继续单独授权。

## 源码合同治理新授权（2026-10-30）

项目负责人在当前任务明确授权版本化分离，取代下方各历史阶段“日常源码继续匹配旧冻结集合”
和“治理迁移尚未获准”的限制；不追认历史测试结果，不授予高风险执行或合并权限。
`development.source.v1` 只验证当前静态内容身份和历史原件完整性，无性能、容量、恢复、G1
或生产读取授权。日常合法修改不以历史 33-path/40-path 集合作为准入条件。
历史 `a42366.source.v1` 绑定完整历史 SHA/tree，仅在其对应源码上适用；不得回填当前 identity。
历史 manifest、原测试及记录不改写，原始正反例必须继续在对应版本执行；跨版本、缺对象、
失败、跳过或缺证据不能当作成功。历史节点登记必须逐节点且有明确理由，不能使用目录通配
把当前业务安全测试转移到历史版本。新路由和原执行授权不得共用“已批准”状态。
工作流、金融公式、A/B 发布、Schema、恢复权限及高成本授权/门槛保持原样；本轮不读写生产库。
日常 pytest 的唯一历史阶段集合节点在独立 checkout 执行并标注 SHA，其余原测试保持当前执行。
完整七模块历史回归另有明确子进程计数，不混入当前 backend 覆盖率或容量证明。
实施与回滚见 docs/acceptance/source_contract_governance_20261030.md；该阶段 PR #1 已经负责人批准合并，
其历史“等待审阅”记录不改写，后续动作继续按各自明确授权执行。

## BIZ-PERF-01 业务补算性能边界

2026-10-27 用户任务书授权修改真实业务热点，不以 G1 平台或性能资格作为依赖。
用户最新决定：先做业务优化，暂不适配旧冻结合同；历史 manifest、负例和金融/发布断言不改。
新输入复用、Raw 范围预检、CPU 等价优化均默认关闭；未完成同条件百万行整链对照不得默认启用。
复用只属于当前根任务/物理连接/配置/版本，紧凑列块与 SQL NULL 掩码还原标量后整列推断 dtype。
每月保留一个滚动窗，不长期积累 Python 行字典；全 NULL/NaN 与淘汰边界必须保持原 dtype。
SHARE 锁下核验公开来源及当前根全部交易状态 patch，跨提交和最终发布再次核验，变更失败关闭。
缓存保留预算 1 GiB、进程检查阈值 3 GiB；并非 NumPy 分配期间的硬内存隔离，容量验收必须测 RSS。
新增发布前来源核验也计入原 300 秒发布预算，每条核验 SQL 前复核剩余预算，不另开免费时间窗。
预检复用 RawCompleteness 原评估器和 IPO 例外，不修改采集、持久化质量或缺失口径。
250 交易日预热、430 日回看、全市场 RPS、金融版本、A/B/墓碑、首次原像、取消、FIFO 与发布预算不变。
云端业务库读取/任务/部署/DDL 均未授权，结果必须注明 `REAL_CLOUD_RECALC_NOT_AUTHORIZED`。
整体未验证或不足 30% 时保持 `PERFORMANCE_OPEN`，不能以冒烟或单测数量替代业务性能结论。

## A42351 失败证据真实性与精确叠层

本轮用户明确授权旧 Reviewer 最小补丁及精确测试例外，不修改 runner/schema/阈值/旧协议或生产。
失败类型不能豁免 ON/OFF、joined/lifecycle、整线程资源与独立清理的交叉校验；合法原始失败快照保留。
7681b57 历史树及 a4235_baseline_freeze.md 不变；55bd6328 以上差异由新清单固定路径全集/补丁字节，
并独立核对完整 HEAD/已提交树/工作字节。新身份叠加 overlay 摘要，旧 frozen_sha256 不冒充新文件事实。
静态完整性不是人工审批；所有准入恒 false。G1 仅离线前置包，本轮实机 SQL/容器/探针/采集为 0。
G2 保持 PENDING、有效总8次；16或32待单独裁决，G3 未授权，C1/P95/L2/生产仍证据不足。
不注册真授权、不实现签名/持久消费、不提权、不重签旧工件；交付后停在本阶段等待人审。
新增状态与真实结果见 docs/acceptance/a42351_closeout.md，以下旧缺口声明保留历史语境。

## A4235 能力合同与三道独立人审

基线 7681b57；只新增 a4235 离线合同/反例/文档，冻结全部旧工具、工作流、协议、Gate 和生产目录。
新工件只可 STATIC_ONLY/MOCK_ONLY；匹配的模拟 fixture/grant 不能证明物理身份、签名或持久单次消费。
G1=NOT_RUN_NOT_AUTHORIZED、G2=PENDING、G3=NOT_AUTHORIZED，分别判断，任何一个不自动提升另两个。
旧8次不变，16/32均未批准，不动态升档、补采或 rerun；不读业务.env、不启动新PG/云/探针/128点。
新CLI无0退出；新real骨架无完整workload方法，probe无条件拒绝。真实CPU不可得不填0，cached plan未验证。
旧Reviewer STOP_TIMEOUT/joined矛盾仍开放，新合同另行严格拒绝，不回写旧证据或以CI绿灯抹去该缺口。
当前BLOCKED_WITH_EVIDENCE，详情见docs/acceptance/a4235_closeout.md；交付后停等人审。

## A42342 未完成证据与模拟 CLI 不准入

仅修 A42341 Reviewer 及现有单测，不改 mock.v1 模型、runner、冻结提案、旧协议和正式工作流。
INCOMPLETE 同样须校验连续样本/已开始 block 的预热与探针前缀、时间预算及失败末点身份。
未 join 的稳定快照不等于 cleanup 完成；清理码不覆盖首发错误，只有全部 128 点完成才可仅报最终清理失败。
离线模拟 CLI 恒非零：2=模拟接受但未授权，3=合法模拟不合格，1=结构/身份/参数拒绝；只输出固定 JSON。
这些数字和 mock_contract_validated=true 不能作为真实性能/生产 Gate 凭据，CI 成功仍来自 pytest/Ruff。
旧 v2 总 8 次、v3 USER_APPROVAL_PENDING、两道人审及所有真实准入 false 保持；到代码验收即停止。
详情见 docs/acceptance/a42342_remediation_closeout.md，原 A42341 历史记录不回写。

## A42341 模拟工具与两道人审

基线f5c0fe4d08f37c01714a3085d49f30da4bc4f1d4。旧v2/manifest/input/guard/contract与历史证据仍冻结，
不为新模块扩充旧guard来源白名单；原execute硬拒绝、8次prepared_readiness阻塞保持。
新v3为PROPOSED/USER_APPROVAL_PENDING：16次仅在同真实连接/driver SQL/参数OID键前提下的必要下界。
只实现a42341纯内存Mock与独立离线一致性审阅，不连接数据库或GC/线程/容器采集，不调用实际lookup。
模拟128点/64对与16条候选预热记录不等于执行预热；mock统计合格也只能SIMULATED_ACCEPT，全部准入false。
首错sticky、末不完整点/未join快照保留；worker未知CPU为None，不把未join报为cleanup完成。
先由用户批准协议/预热预算，再在工具验收后单独批准真实exact SHA/profile/token/预算/环境和角色能力。
本轮Git提交/推送授权不通过这两道门，旧one-shot不能复用。真实CPU/物理fixture/cached plan仍未实证，
当前BLOCKED_NEEDS_USER_PROTOCOL_DECISION，工具代码验收与真实性能不混同。
只许专项新增三步+三paths精确白名单及对应旧测试显式投影，原五workflow/Gate/policy及生产目录不变。
边界/真实结果见docs/acceptance/a42341_closeout.md；交付后停止等待人工审阅。

## A4234 校准准备停止线

基线5215145152ae732fdba2cc5104c022eb0bed2618；A4233.1最终同SHA验收归档于
docs/acceptance/a4233_1_final_review.md，代码通过不授予性能资格，旧PARTIAL原文不覆盖。
用户确认预热**全批共8次**。四独立进程、C0/C1、2000键/500批、prepare_threshold=5不变，
每条件仅4条SQL不足越过阈值；不得增加隐藏预热/探针、强制prepare、共享连接或把正式样本充预热。
当前BLOCKED_NEEDS_SPEC_OR_CAPABILITY：仅协议v2、顺序定义、typed模拟身份与离线硬拒绝，
W03–W05停止，不冒称18项校准合同完整或工具ready。普通push/PR/旧token/环境变量均不能执行。
所有准入false；不创建正式数据集、不采128次、不访问.env/业务库、不改生产、旧脚本/协议/evidence/
policy/consumed/正式Gate。仅在a4233专项追加unit/paths及独立a4234测试收据，主CI字节保持。
详情见docs/acceptance/a4234_calibration_readiness.md；解除冲突及任何真实测量均须另行审阅。

## A4233.1 测试隔离与异常生命周期

本轮在7bc2974上只整改测试/观测器/证据。迁移降级测试须新建并双验证自有UUID合成PG17库；
Session/Alembic同时比较物理实例、database/schema/revision，显式传connection，不靠改环境
假定全局SessionLocal已换库。归档非空拒降级不变，清理只限本fixture创建对象且失败关闭。
observer v2 INIT/RUNNING/STOP_REQUESTED/JOINED或STOP_TIMEOUT/RECEIPT；
2秒停止预算，连接由worker关闭，未join仅发布稳定有界失败快照，不声称cleanup完成。
历史v1及旧A4231/A4232协议/证据/policy/one-shot不改；本轮授权主CI test job精确证据例外，
其余正式authorize/capacity/publication-release-gate与生产SQL/模型/迁移继续冻结。
本阶段不校准/归因/P95/L2；最终同SHA主CI、A4233合同与Ruff均成功才可标ACCEPTED。

## A4-2.3.3 观测器准备边界

仅新增 a4233 独立只读 PG17 observer/合同/reviewer 和微型测试，候选采样预算尚非正式实验合同。
账号/字段/时钟/身份/跨视图矛盾/未知目标/清理失效均失败关闭；完整保留已捕获和异常末点。
不自行授权或更改角色，不取原始 query/参数/用户名/业务数据；计数/累计统计不伪装精确维护事件。
本轮不校准/归因/补样/性能测量；旧协议、one-shot、原五workflow和正式Gate冻结73a3273。
新独立 contracts 无dispatch/归因/容量，所有准入false，停止等待审阅。
新实验 profile/校准/单因素归因必须另行任务书与审批，不能从新草案推导运行许可。

## A4-CI-1.1 正式验收事件边界

普通 push/PR 和 CI dispatch experiment=none 只请求 L0；none 不调用 authorize，
也不生成 suite 或授权替代凭据。原完整 L0 检查、工作流来源/预算与清理不得削弱。
CI publication-release-gate 仅 always() + dispatch + capacity + boolean确认true；
A4-2 a42-acceptance-gate 仅 always() + dispatch + boolean确认true。
正式 Gate 不以 readiness、授权成功或实验成功为调度前提；上游失败/跳过/取消、缺失或错误凭证
必须保留原严格拒绝。只允许调整事件 if，不改 needs/steps/validator 或 capacity_ready 来源。
跳过未请求的正式 Gate 不等于性能认证通过；L0 绿色不等于生产批准。
Environment 保护仍须管理员配置且 NOT_VERIFIED_LIVE，本阶段不授权任何新性能实验。

## A4-CI-1.0 工作流授权边界

普通 push/PR、提交消息和旧一次性标记不得启动高成本测量；保留自动合同/安全/Core/审计。
昂贵 Job 仅 dispatch，先于依赖/PG 校验显式确认、完整目标 SHA、master、attempt1、
dirty tree、协议/来源/模型/fixture；旧 A4231/A4232 ID 已消费且不得复用。
手动工作流共享非取消 mutex，L0 使用独立组；原矩阵内部并行只沿用冻结协议。
Environment reviewers 和 ACK 须管理员另行配置，不得将名称或配置声明当作现场审批已验证。
治理收据仅 GOVERNANCE_ONLY，不能作为容量或发布凭据；原 strict Release Gate/历史证据不变，
1.1 对应已确认的正式请求中 capacity skipped/缺证据仍失败关闭，普通事件不请求正式 Gate。
治理完成不批准生产、性能复核、L2或下一阶段。
详见 docs/acceptance/a4_ci_workflow_governance.md；仅治理提交等待审阅，不自动实跑。

## A4-2.3.2 统计稳定性边界

新任务仅P0/P1，按docs/acceptance/v14_a4_2_3_2_protocol.md先单独冻结协议、再一次性诊断。
只允许新建双物理身份PG17合成UUID库；优先手动ANALYZE，条件式四表autovacuum控制仅限采样前。
统计/计划漂移、缺证据或中断立即INCOMPLETE，不重跑、不补样，不用MVCC快照冒充统计冻结。
历史文件字节不变；生产SQL/模型/预算/AB开关/正式5/100及L2仍冻结，P2/P3待另行审阅。
一次批次64/128因后台worker守卫中止，四表统计未观察到差异；不能把活动守卫失败写成ANALYZE漂移事实。
部分样本/计划探针不能替代完整四进程合同；结论INSUFFICIENT_EVIDENCE/STOP，不追加试验。

## A4-2.3.1 单轮归因边界

新任务只授权先冻结协议、再单轮受控归因；不再把缺因果证据等同于不得采集归因证据。
历史与新诊断分别标识HISTORICAL_NOT_ACCEPTANCE/DIAGNOSTIC_ONLY，均不得授权生产。
仅对Telemetry生命周期做对称full/minimal反事实，保留原lookup计时/SQL/GC自然行为。
固定样本、顺序、独立进程规则、20分钟软预算；缺样本或中断保留INCOMPLETE，不自动重跑。
P2修复与新5/100性能复核仍需再次审阅；生产C0/AB开关/正式容量及源码冻结保持。
协议见docs/acceptance/v14_a4_2_3_1_attribution_protocol.md；不改原历史冻结证据。
128样本采集完成不等于有效因果反事实：统计漂移须单列INCOMPLETE，不能只验证MVCC数据快照。
本轮H3未全部满足、as_seeded自动ANALYZE，结论INSUFFICIENT_EVIDENCE；无修复候选、不重复实验。

## A4-2.3 条件准入边界

审阅基线44e46b0的失败必须按原inclusive分位数、完整1100样本复算，不重写原工件。
历史复核标HISTORICAL，当前拒绝收据标DIAGNOSTIC_ONLY，二者均不能充当FORMAL_ACCEPTANCE。
GC只相关而未证明可修复因果时，P1/P2/P3均NOT_AUTHORIZED；不因提交自动重跑100次刷绿。
任何observer/计时合同调整需版本化并经用户审阅，不扣GC、不删异常、不改门槛。
正式capacity仍须性能/安全/资源/源码精确匹配及完整同SHA证据；拒绝收据永不产生准入true。
本轮停止在P0审阅，不修改生产C0、模型、索引、迁移、公式或业务.env；不连接阿里云。
协议及阶段缺口见docs/acceptance/v14_a4_2_3_protocol.md和v14_a4_2_3_closeout.md。

## L2 容量诊断边界

从审阅提交 `66a5ca6` 增加容量驱动观测；冻结生产仍为 `02c69c6`。
`run_level` 全函数 AST、500 行批次、按日 commit、真实 upsert/update_job、读者和两项回滚不变。
独立 progress schema 不是正式 capacity schema，不允许作为 merge/release 证据或续跑凭据。
进度只记录固定阶段/表名、计数、耗时、脱敏异常和进程高水位；不持久化 SQL、参数或逐行对象。
嵌套 SQL/阶段时间不能重复相加；旧日志相邻时间差不能当作原始阶段精确计时。
预期回滚探针的异常不冒充实际失败；真实首发故障与清理终态异常分别保留。
无完整规模证据不得改变默认批次、提高预算、宣称提速或扩大生产发布修改范围。
最新 SHA 的 L2 和聚合门禁未通过，整体验收保持 OPEN；不连接业务库、不推进 A4-3/B/C。

## V1.4 A4-2.2 诊断边界

当前专项以 master `4a095883` 为起点，先诊断 `_lookup_batch`，再决定是否仅改该查询。
诊断必须来自 CI 新建、marker 与 system_identifier 双核验的 PG17；同实例、同键集合、
同模型索引比较 C0/C1/C2/C3，统计状态分开报告，五轮交替，不伪称受控冷缓存。
代表负载、诊断夹具与正式 L2 收据分离；正式规模、SQL/发布预算、A/B 安全语义均不降低。
未达到门槛不得改生产；不能用诊断通过、skipped 或历史证据关闭 Release Gate。
业务 `.env`、阿里云、在途业务任务不在授权范围；不进入 A4-3 或阶段 B/C。
依赖审计保留风险清单语义，合法 exit 1 不能当执行故障；网络失败不能当零漏洞。
独立审计 Job 不阻断 Core 前端调度，最终发布仍需同身份、同 lockfile 的完整合法报告。
首批快 EXPLAIN 不得替代真正慢批次计划；诊断须覆盖 A-only/B-covered 键，
真实 auto_explain 在计时外执行并关闭参数日志，prepared 状态仅观测、不强制修改。
尾延迟复核按事先冻结协议：慢表五次、快表全方案各 100 次，保留全部样本与原 P95 阈值；
GC 只观测、不关闭/强制/改阈值。未满足全部条件不改生产查询，也不盲目重跑正式 L2。

## V1.4 A4-2.1 CI 整改边界

本轮执行报告仍为验收 OPEN；c4 全实验/Core/L1/L3 的绿色不能填充追补 HEAD 或替代资源延期的 L2。
用户暂无独立 Runner，保留 RESOURCE_DEFERRED，不自动采购/借用业务机器；原失败工件不可回填。
测试软截止的真实触发事实不得被清理异常遮蔽；保留终态异常/SQLSTATE，不按耗时猜测分类。
计划证据不得写入完整绑定参数；只在非计时探针关闭参数日志，DECLARE/实际计数/EOF/close 不减。
基线 master `02c69c612786`，P1/P2/P3 分阶段提交。仅脚本/CI/测试/Markdown，生产与 A4-1 证据不变。
矩阵必须与旧必需 1002 组精确相等；每组原子收据、同 HEAD/attempt/model/fixture、EOF 与真实计划不可省略。
容量三个等级保留原 workload 与预算，主 CI 和全部容量成功才允许 release gate 成功。
原容量 `run_level` 与发布 release assertions 有 AST/步骤冻结测试，不能借拆 CI 降低保护。
受控 scope 不接受行数/轮次/variant override；独立 summary 不授权验收，缺物理证明禁止任何 DDL。
取消/缺证据失败关闭，性能与正确性分开；不授权 A4-3、B/C 或生产读取。

## V1.4 A4-2 隔离研究

本轮基线 f8df915，只新增 scripts/tests/文档及独立 CI；backend、config、migrations 和 A4-1 证据冻结。
安全等价必须区分现有 E0 观测契约与跨事务 ABA 的更强契约；未知能力不得标为安全等价。
实验结论不能开启 AB_MERGE_READ_ENABLED、批准 A4-3 或推进历史复用 B/C；生产性能不宣称 PASS。
禁止连接业务云库或操作实际 Worker/Scheduler。契约见 docs/acceptance/v14_a4_2_experiment_contract.md。
E1 指纹记忆与 E2 调用方代次证书已有反例；E3 事务计数还存在特权绕过和回滚后代次复用问题，
不得作为可信失效或历史血缘凭据。SQL 黄金相同仅证明沿用 E0 的读取语义，不证明全事件可观测。
逐项门禁与未完成项见 docs/acceptance/v14_a4_2_experiment_results.md；否定性 ADR 不自动放行后续阶段。
实验准备或核对失败必须保留已取得的目录元数据、阶段和脱敏 SQLSTATE；无计时样本不能报告速度结论。
实验完整单读/窗口须有最终复核；连续三个月链按真实根生命周期仅链尾一次 T8，逐次读入 E0 校验不省略。

## V1.4 读路径专项

A4-1 诊断冻结审阅提交 `4b158c10f22119374c2e0891308ba935ff91d4ca` 的生产读链路，
仅在隔离测试进程中观测；不借诊断改 SQL、索引、planner 参数或删除保护。
Q0 旧测量路径与真实服务逐批 checkpoint 的差异须分别报告，不能暗换对照。
读入与最终来源复核分别计时且同时报告总保护成本；嵌套计时不得重复相加。
缓存/网络/云端未证明项保持 UNPROVEN；诊断 CI 成功不等于 READ_PERFORMANCE_PASS。

基线 c9f3b1a；先交付并验收阶段 A，再由用户确认是否进入 B。无血缘证据不得复用历史。
测试必须同时验证专用 PG17 实例标记与物理 ID，loopback/_test 本身不足以证明隔离。
补算入队与执行均要求完整逐日日历；确认零开市日明确拒绝，缺失/不可信失败关闭。
不以 Raw 无行情推断休市；不改变预热/公式/身份/原像/原子发布/预算/未知提交占槽。
本轮无业务云库连接授权，不自动部署、处理旧任务或启动 Worker/Scheduler。
新 A/B 读取默认关闭；B 任意同键（含删除、错版本）遮蔽 A，合并后才过滤身份。
候选日期冗余字段必须先验证，读期间保持 pinned connection，跨 checkpoint 公开输入变更失败关闭。
读窗仅限制 SQL 工作集/传输；全日期/股票横截面、NULL/dtype 和最终单次引擎输入必须与 Q0 相同。
阶段 A 百万级探索新路径更慢，READ_PERFORMANCE_OPEN；不得开启生产开关或宣布性能封版。
最终约 6GB/受控缓存/网络/同 SHA CI 等缺口见阶段 A 审阅报告，未获确认不得进入 B。

## V1.3 候选性能专项

冻结基线为 9a377e4，按测量、查询、写入、scope 评估、取消与回归、手册分提交。
合成测量在应用导入前拒绝非 loopback 或非显式测试目标；生产状态核对只读。
不修改 Raw、计算身份/公式、首次原像、原子发布、预算和未知提交占槽原则；无额外授权不部署或重跑。
实际性能和未关闭项必须逐项记录，不以新增日志、暖缓存或更小样本代替前后对照。
候选核对只针对本批自然键，使用同事务 public 原像和候选覆盖值；首次 base_row 不随冲突更新。
每 500 条候选写入前保留独立取消/执行身份检查；接受取消不等于执行退出，不得提前释放占槽。
取消入口使用 NO KEY UPDATE 与候选外键 KEY SHARE 兼容，仍串行化领取和终态操作。
阶段终态区分 complete/failed/cancelled，范围核对完成不得冒充候选写入或原子发布完成。
完整交付状态以 `docs/acceptance/v13_closeout.md` 及最终 HEAD CI 为准；性能与生产验收分别关闭。

## 计算批次可观测性

读取、计算、核对、暂存和发布的诊断不得改变计算输入、批量写入、提交边界或原子发布。
批次快照只保存固定标签、计数和时间及最多 12 个事件，无 SQL/参数/凭据；沿用现有 Job 元数据，
不新增业务表或迁移。输入总量未知时不能用 0 或虚假的完成率替代。
独立心跳仅在 RUNNING + worker_id + execution_token 匹配时合并明细，锁等待 1 秒、SQL 最多 3 秒；
失败只记录脱敏告警，不提交计算 Session、不覆盖队列身份/取消/发布字段、不改变业务终态。
旧快照不得回盖新明细；业务推进时间仅根据真实读取/处理完成更新，不因重复心跳或等待计时刷新。
本步骤行数不是阶段 row_count、正式发布计数或可续跑凭据；任务结束前不得据此宣称成功。
当前在途 Worker 不为日志升级而重启；不扩展 Raw、Scheduler 或候选发布架构。

## 大范围计算读取边界

交易状态、因子、市场、行业、题材、趋势和机会查询保持原筛选/排序/事务/完整预热输入，
仅以服务端游标每批接收 5000 行；先收齐再计算，不以传输批次划分横截面、状态或滚动窗口。
FETCH 使用既有 SQL 超时，批间沿用所有权/安全取消检查，不提高保护预算、不自动重试或发布部分结果。
读取日志仅包含固定查询名、计数、耗时和错误类；数据库原因只映射白名单错误码，不输出 SQL/参数。
失败阶段保留在 failed_stage；本修复无 Schema/计算身份变化，不改变 Raw 或冻结历史。

## 冷启动正确性与安全入口 V1.2

本专项基线 f3158dd，修复技术布尔/缺失语义，不改变公式、参数、PIT、Decimal、冻结财务或历史 Hash。
以下规则优先于 V1.1 保留旧单表 CLI 的例外及后文旧 v1 当前版本描述：

- 交易状态只接受 bool/np.bool_ 或标准标量空值；缺失 presence 为严格 False，禁止 object 按位反转。
  is_active 仅在来源记录存在且有效时优先，否则用原上市/退市事实；自然键重复失败关闭。
- 机会比较只接受有限数值，布尔只认显式真；None/NaN/pd.NA/非法对象不得触发原因。
  保留既有组件缺省分与有效值权重归一化，不用统一补零改变排序。
- 当前 Factor/Market/Sector/Theme/Trend/Signal/Opportunity CALC_VERSION 为 v2，TradeStatus 仍 v1。
  所有门禁引用 analysis_identity 常量；不改旧行版本或 config_hash/algo_version 算法，不自动回算。
  当前来源不兼容必须拒绝，不用旧结果 fallback；冻结历史不重签或原地升级。
- 旧 recalc-* / evaluate-signals CLI 无条件在 DB 会话前拒绝，非零退出，不留 Job 或候选。
  显式 recalculate 表示完整安全队列流水线，不是旧命令参数的自动等价转换，无生产强制直写开关。
- 0058 不改，无 Schema 变化不建空迁移；性能测试仅用显式专属 PG17 合成库，不代替生产容量证明。
  根全范围仍一次原子发布，默认 1000 万行/300 秒保护预算不提高、不分段偷发布、不自动 GC。

版本差异见 docs/design/cold_start_version_decision.md；验收与容量见 docs/acceptance/*v12.md。

## 数据候选发布与调度可靠性 V1.1

本专项基线 ff3f221，按用户“仅网页操作”接入既有队列/Worker/Scheduler；不重编号业务里程碑。
策略公式、版本/Hash、PIT、Decimal 与历史 Artifact 字节不变；本节优先于旧阶段提交即发布描述。

- 根任务计算只提交正式 0058 候选 patch，public 为已发布切片，不能先覆盖 A。内部专用连接 overlay
  读取自身候选，归池前销毁私有 VIEW，失败 invalidate；普通连接不得读取候选。
- 请求已验证的完整日期范围跨表一次发布，暖启动额外日期不发布。子任务 SUCCESS 不发布，继承根候选、
  保留子来源。质量不得借用 A，候选变更使凭据失效；身份/scope 复核后 token/worker/status/取消 CAS、
  preimage 审计、public 替换、ledger 与 SUCCESS 同事务。缺旧 A 不得用候选冒充成功。
- 失败/取消/断连候选保留；提交未知保守占槽，不重放、不把真实提交 SUCCESS 改 FAILED。终态 ledger 与
  证据不可变，新增 Job 引用必须被 retention 保护。发布行数/时间有界，超限保留 A，不切段/GC。
- 公共多语句发现读取使用独立 REPEATABLE READ/READ ONLY 快照，与认证写分离；冻结下游快照不改。
- Scheduler 唯一计划、有限退避、成功/就绪复核、取消不重放，错误码可见；不改 FIFO/通道优先级。
- 只读诊断永不证明远端进程退出；人工恢复先冻结、核实所有执行者/SQL、子先父后、预期身份 CAS/审计。
  无一键解锁、强杀或自动接管。日常网页无需终端。
- 旧 recalc-* / evaluate-signals 直写 CLI 原样保留，不宣称受保护，部署禁止混跑；原像改变时明确拒绝发布，
  不将其当任意直写 fencing。生产容量/Provider/维护验收另行审批，不由合成 CI 替代。

证据入口：docs/design/data_job_publication_adr.md、docs/runbooks/data_job_manual_reconcile.md、
docs/acceptance/data_queue_reliability_closeout.md。

## 数据任务队列与安全取消专项（2026-10-18）

本次用户授权基线为 `7babdd2356dd3dd1dd52f60a8d8c85c84a474d22`，不重新编号或解封 M17 业务。
本专项替代历史版本的“有活跃任务即拒绝”和“心跳超时直接释放数据执行槽位”规则；
历史 UI-only 冻结与金融/研究版本不变量不变。验收见 `docs/acceptance/data_queue_20261018.md`。

- DATA_MUTATION 覆盖 daily/sync_basic/backfill/recalculate/validate_data/catchup；多个请求持久化等待，
  规范化参数与计算身份去重，默认最多 100 条等待，满载明确拒绝。API/CLI/Scheduler 共用同一入口。
- 领取在 advisory transaction lock 内确认无顶层数据 RUNNING、无运行中 Research，
  按 started_at/id 领取最早可运行任务；数据队首行锁不跳过。相邻非数据通道保留 SKIP LOCKED。
  未满足依赖可等待；依赖终态非 SUCCESS 则 BLOCKED。依赖只允许既有顶层数据任务，创建后不可改。
  数据库同时约束链接创建次序与不可修改，禁止绕过 API 造环；BLOCKED 保守保留历史诊断。
- RUNNING + cancel_requested 仍占执行槽位；实际退出安全点、回滚未提交事务及完成 Dirty/子任务清理后，
  才发布 CANCELLED。取消 API 不覆盖业务进度，终态不可覆写；原领取凭据必须随派发传递，不能冒领新 token。
- 数据终态/进度按 status/worker_id/execution_token 校验；SUCCESS/PARTIAL 同时校验未请求取消。
  已提交完整阶段保留，不清理 Raw/Derived/PIT 或金融历史。Catch-up 子补算继承父身份，不独立领取槽位。
- 合法数据队列不按 24 小时过期。数据和运行中的 Research 心跳失联时保守阻塞，不自动重放或放行。
  数据连接失效、执行结果不确定时保留 RUNNING/执行待确认，不能一律 FAILED 后放行下一 Writer。
  人工恢复必须先证实旧执行者及数据库写事务已停止；本实现不支持抢占式硬取消或逐行写入 fencing。
- 新队列冻结计算版本/配置，执行前复核；旧队列缺完整快照时保留失败审计并要求显式重提，
  不推断历史身份或改写 started_at。旧已完成记录新增字段为 NULL，前端耗时兼容回退。
- 心跳与 last_progress_at 分离；SQL/Provider 有配置化有限等待，取消延迟仅告警，不能伪报已停止。
- 新增 Job 父子/依赖 FK 必须纳入保留引用清单；被引用的旧 Job 不删除。0057 仅增量迁移，
  发布需维护窗口及旧 Writer 已退出；不得混跑旧 Worker 或直接回滚旧程序消费新队列。

## UI 纯视觉升级边界

本轮 UI-only 基线为 `0136ee9e03727314102cc041d52dd488cca50def`，不推进或重新解释 M17 业务封版。
生产代码仅修改样式；所有 Vue 模板/脚本、服务、类型、工具、依赖与后端保持原字节。
不得因原型简化而删改入口/字段/文案/条件，也不得新增原型示意功能。保留原图表序列、
精度、涨跌含义、证据/比较许可及 PAPER 人工审批。表格在窄屏内部滚动或沿用完整事实卡。
本轮冻结清单、范围门禁和验收边界见 `docs/ui-upgrade/`；后续业务开发须另行冻结新基线。

## 运行可靠性修复边界（2026-10-18）

本次用户授权的运行可靠性修复冻结基线为 `0be92820ed077929437b8706714dbf75bea5d2e0`。
UI-only 交付维持历史冻结；本次仅允许任务轮询、心跳告警和数据库异常处理变化。
不改变策略、指标、PIT、身份 Hash、财务口径、既有阶段提交或迁移，不自动部署或重放任务。

- 任务轻量轮询必须 single-flight；覆盖统计与之独立，不能因慢统计阻塞任务状态更新。
- 历史覆盖率和日历仅在实际进度变化时后台刷新，普通刷新间隔至少 60 秒；终态转换额外刷新一次。
  统计失败显式展示错误并节流重试；未完成请求不得叠加，卸载/退出后的响应不得回写状态。
- Job GET 仅派生 `heartbeat_stale`，沿用配置的运行心跳超时阈值，不写库或擅自改终态。
  心跳超时必须提示执行状态待确认，不得把其他 Worker 存活当成本任务仍在运行。
- 补算异常先 rollback，再记录 FAILED/Dirty 失败；记录失败不得覆盖最初异常。
  已提交结果/质量证据保留，数据库错误仅记录安全错误类型，不输出连接与 SQL 参数。
- Worker 数据库故障后关闭失效 Session，按既有轮询间隔退避并创建新 Session 恢复轮询；
  不重放 RUNNING/FAILED 任务，仍由既有超时恢复流程对账并要求显式重试。

## Milestone 12 安全规则

- 生产环境必须在 Settings 层拒绝默认、空或不足 12 位的管理员密码，并要求安全 Cookie。
- 登录失败保护不得区分“用户不存在”和“密码错误”，不得记录明文密码；当前单进程实现必须保留可替换存储接口。
- 认证请求只有在 `last_seen_at` 超过配置更新间隔时才能提交数据库。

## Milestone 12 Research V2 规则

- `retN` 只能表示目标日可执行退出 gross 收益；`mark_retN` 表示目标日持仓市值收益；`delayed_exit_retN` 表示配置窗口内首次可执行退出收益，三者不得混用。
- 交易成本只能写入独立 `net_*` 字段，不得覆盖 gross return。事件评价不应用依赖账户成交金额的最低佣金。
- Research Analytics 必须同时报告目标日不可退出率、延迟天数和三种收益口径，避免无法卖出的下跌样本造成乐观偏差。

## Milestone 12 Realtime 规则

- API 和 Worker 的外部行情调用必须共用带独立事务日志的 Provider Gateway。
- Realtime Kline expected dates 必须受上市/退市范围和 PIT 停牌状态约束，只能请求合并后的真实缺口区间。
- Realtime 缓存仅缓存 Provider 响应且不写 Raw 表，TTL 必须配置化并可设为 0 关闭。

## Milestone 12 运行可靠性规则

- backend、worker、scheduler 必须独立维护服务实例心跳；任务心跳不得替代空闲 Worker 存活状态。
- Runtime API 的服务状态按配置阈值计算，数据库状态来自当前 API 请求的真实连通性。
- EOD 重试必须复用任务互斥锁，同日不得重复创建活跃任务；完整 Production identity ready 后必须允许后续检查触发 Research。

## 文档权威顺序

1. `docs/股票机会发现系统_PRD_V1.0.md`
2. `docs/股票机会发现系统_系统设计_V1.0.md`
3. `PROJECT_RULES.md`
4. `README.md`

发现冲突时，不擅自改业务口径；在代码 TODO、README 和开发总结中说明冲突。

## 当前阶段

历史预热/合并读取 V1.4 专项当前仅推进阶段 A：交易日守卫和默认关闭的专用读取已实现，
审阅记录见 docs/acceptance/v14_ab_read_closeout.md。READ_PERFORMANCE_OPEN，
不批准生产启用，不代表历史预热候选已减少；阶段 B/C 尚未开始，不推进金融里程碑。

冷启动/安全入口 V1.2 专项：新派生版本 v2、默认封禁旧直写 CLI，保留 0058 协议与网页操作。
代码验收以最终同 SHA CI 为准；生产容量、部署/备份与指定历史回补须另行批准。

数据任务可靠性 V1.1 专项采用 0058 候选隔离/原子发布与持久调度补偿，不推进 M17 金融里程碑。
代码门禁以本提交对应 CI 收据为准；业务库升级、全年容量、真实 Provider 与历史事故对账需另行审批。
当前专项验收见 docs/acceptance/data_queue_reliability_closeout.md。

M17.1.2 停复牌兼容整改分批进行。0056 仅无损扩大 suspend_timing 为可空 TEXT，
旧 0010/0054/0055 不修改。缩列前持排他锁并拒绝任何 >32 字符值，禁止截断/删行回退。
开发与隔离测试不授权业务库 DDL、重拉、服务重启；G1 真实回填验收单独记录。
取证/验收/运维见 docs/acceptance/M17_1_2_*；最终同 SHA CI 验证 nullable TEXT、0056 单头，
不以合成库通过代替实际业务 backfill + validate-data 的 Job 终态与质量核对。
停复牌描述仅标准缺失值/纯空白归 NULL，合法文字不得 str 强转或截断。
S/R 缺失或非法、复杂对象、非法日期/代码与错日快照必须拒绝并保留 ERROR 质量证据，
不得默认 S、丢弃坏行或伪装成功空快照。全局解析器、其他 Raw、Dirty 和财务语义不变。

M17.1.1 A 批 44578b7 / CI 38679638700、B 批 4cbb86d / CI 38682664315 均完整通过。
最终以同 HEAD 的完整 CI 与精确回执关闭，36 项及剩余边界见 docs/M17_1_1_closeout.md。
来源 Job 保留与有效性是两件事；FAILED/遗留缺证仍保守拒绝。默认关闭 Job 删除。
任意持久化 calc_run_id/source_job_id/job_id 或新增 Job FK 必须更新引用清单和覆盖测试。
不允许以清理、补录假 Job、改时间戳、重算 NAV 或删除 Dirty 绕过 M17.1。
清理按 Job 行锁后用 READ COMMITTED 新语句复核引用，旧 SET NULL BACKTEST FK 也不得改写。
0054 在线大表先并发预建有效索引；默认不开 Job 删除，预检超限/结构不符整批回滚。
0055 保护不可变观察 data.candidates[].calc_run_id 的规范 Job 引用，后续 Typed 结果替换不能丢证。
提案/委托/持仓副本依托不可变观察链；Agent 的 BACKTEST Run UUID 不误当 Job。
任何新增冻结 Job 引用路径也必须登记/测试；保留不是验证通过，不允许重写旧 Hash 来补证。
不确定的 COMMIT 响应明确标 UNKNOWN、删除计数 null，不以 0 或虚假回滚掩盖结果未知。

上阶段 M17.1 的 P1 第一批 CI `38669794915`、连续运行 CI `38671738207` 均通过。
正式关闭须最终 HEAD 的完整 CI SUCCESS，不以旧提交绿灯替代；证据和 36 项对照见 `docs/M17_1_closeout.md`。
DirtyRange 是 Raw 变化日期闭区间，不代表派生影响在结束日消失。
PAPER 的区间交集门禁与历史依赖血缘门禁分开；未知/缺失证据失败关闭，不能仅按 resolved_at 放行。
同一只读快照验证历史实际行、当前版本、Job 日期/时序以及跨任务依赖顺序；不修改旧财务与 Hash。
本轮无新迁移，不修改 0053；阶段证据见 `docs/M17_1_closeout.md`。
P2 升级/继承与容量监控仅设计交付，未实施资金迁移、监控端点或依赖升级；告警保持公开记录。
开发前端默认 loopback，不因为静态 Nginx 部署或 XSS 探针通过就声明库级漏洞已修复。

当前实现推进至 Milestone 17，A→F 已于 2026-10-15 验收封版。最终功能提交 `ad38b7e` 的
完整 CI `38663846267` 通过隔离 PG17、1641 pytest（88%）、Ruff、0053、容器、
122 项前端和真实双视口浏览器。250 个交易日真实逐日推进最多 205 SQL/日，明细见验收记录。
52 项映射、性能证据及遗留依赖安全风险见 `docs/M17_release_acceptance.md`。
功能和自动运行默认关闭，启用仍须用户明确选择；后续 M13-M16 的冻结规则见本文后续章节：

D 隔离 PG17 CI `38514217405` 通过：1518 pytest、88% 覆盖率、Ruff、0053 current=heads、
容器与前端历史回归。E 新增 owner 隔离分页 API、冻结金融汇总、独立模拟界面及后验复盘。
图表只读取冻结 NAV，缺口断线；Decimal 以字符串传输。二次来源校验拒绝盘中采集/计算记录。
E 提交 `e920652` / CI `38528878133` 已通过全部 PG17、Ruff、迁移、容器和浏览器验收。
F 接入 PAPER_DAILY/REVIEW/OBSERVATION，入队凭据不可变，账户锁与 Job worker identity
共同防止重复执行。账本/复盘/观察结果与 Job SUCCESS 同事务，取消与失去归属在提交前校验。
账户使用 NO KEY UPDATE 串行锁，允许取消审计 FK 校验；独立进度/取消的 Job 锁同样允许
日终记录持有的 FK KEY SHARE，避免跨事务自阻塞。恢复跳过正在执行的账户。
清理不删除 PAPER 任务及账本；默认关闭自动推进/观察，自动批准恒禁止。
资金/权重保持 Decimal；风险计数严格整数、比例最多八位小数。历史汇总先验行数及字节预算，
默认 `max_history_bytes=33554432`；资源预算变更不改冻结财务身份。

B 独立 PG17 CI `38506248886`、C CI `38509773000` 已通过（C 完整 1480 pytest，87%）。
C 人工确认按 request→account→proposal 锁序，
审批事件、唯一委托和终态同事务；仅 ACTIVE、未过真实下一开盘时窗且冻结风控通过才可批准。
WATCH/拒绝不成交，失败独立审计不污染草案；自动推进须先完成单账户人工结算灰度。

B 只读一致性快照验证 T 日 Raw/Derived/质量/成功计算来源，冻结规则候选与人工草案。
重试幂等，修正后旧证据不变；M16 报告只作为 owner/hash/date 绑定的上下文，不授权执行。
独立账户初始资金只入账一次，配置/来源身份冻结；只允许连续开放日完整 EOD 后结算。
D 将三个阶段检查点、Attempt/Fill/Ledger/Position/NAV 在一个有界事务内提交，失败全回滚。
封账后只许 REVIEW_REQUIRED，不能改账；公司行动失败关闭，暂停保留委托、关闭取消待执行委托。
D/F 真实 PG 与调度验收已通过；不改生产策略或旧 Hash，不替用户开启自动推进。

M17 按 A→B→C→D→E→F 独立提交及验证。A 新增 0053、独立 PAPER/Decision 模型、
默认关闭配置和数据库不可变/owner 约束；决策审批 API、独立界面与任务接入均已通过验收。
准确验收状态和部署边界见 `docs/M17_release_acceptance.md`，代码封版不等于业务库已迁移或上线。
A 隔离 PG17 CI `38501965762` 通过：1420 pytest、87% 覆盖率、Ruff、0053 迁移往返、
current/heads、容器及前端历史回归。未授权开启自动模拟。
M17 只能人工确认，禁止 auto_approve、LIVE、Broker 或 Agent 写交易工具。M13 BACKTEST
入口保护、M14/M15 成果、M16 历史 Hash 不变；不得把 BACKTEST Run 改为 PAPER 冒充持续账户。

M16.5 已按 A–F 完成实现、本地与 GitHub CI 验收，默认关闭归档，新增 0051 存储；
B 原子捕获完成、C 离线复核只加载归档及 Chat/Report，不查询最新业务数据或调用模型。
D 的 v3 报告只有真实归档及字段复核通过才授予 FROZEN_TOOL_EVIDENCE；旧 v1/v2 不补档。
E 新比较政策版本化；日期/标识只能作口径上下文，不生成差值。跨实体无显式配对只安全并列，
UI 不消费旧审计 result。归档存在不授予金融可比性，完整 M14/M15 冻结证明仍缺失。
聊天原子写入、离线复核、报告绑定及 UI 已通过验收；仅新真实归档支持冻结事实重验，
不授予原计算重跑或完整 M14/M15 比较契约等级。远端 CI 记录见 M16_5_evidence_archive_closeout.md。
M16.5.1 对 Report v3 新增按 Claim 类型的冻结字段/支持图校验，并将完整读取侧校验前移到创建事务提交前；事实字段、比较口径、推断支持状态独立，旧快照与 0050/0051 不改写。验收见 `docs/M16_5_1_archive_report_consistency_closeout.md`。

M16.6 A–F 已完成并验收封版。功能提交 `4f5f2d453704e73fac8c29c084baf10ffa27082a` 的独立 PostgreSQL 17 CI 全部通过（1298 pytest、Ruff、0052 current/heads、Docker、前端及 1440/390 浏览器），详情见 `docs/M16_6_closeout.md`。新合同捕获默认关闭；只从当次工具精确来源捕获，与 Assistant/Turn/原 Archive 原子提交。历史 Archive/Report/Comparison 不回填、不升级权限。

M16.6 冻结不变量：Report v4 双锚点绑定创建时的原 Manifest/合同子 Manifest，复核只读历史档案且原归档/子合同共享 deadline；同 Evidence/kind/subject/role 的不同合同内容必须拒绝。比较需同时通过完整性、事实、合同语义、全局与逐项许可；TRAIN/OOS 只用精确同窗口的 M15 原公式，percent 差值明确为百分点，不作一般收益排名。`calculation_reproduced` 恒为 false。后续变更合同模型或比较含义必须显式版本化，不重新解释或重写已发布历史。继承 npm 审计告警属独立 P2 升级，不以功能验收声称依赖风险已清零。

- 工程骨架
- 数据库与迁移
- Provider 抽象
- Tushare 原始数据同步
- daily/backfill CLI
- 幂等 upsert
- 运行日志和原始数据质量检查
- 因子表 `stock_factor_daily`
- 复权 OHLC、MA、收益率、斜率、ATR、突破、higher-low、回撤、趋势效率、Eligible Universe、RPS
- 市场温度表 `market_daily`
- 行业元数据表 `sector`、行业成分表 `sector_member`
- 行业热度表 `sector_factor_daily`
- Market Score、Regime、Sector Heat、Heat Momentum、Lifecycle
- `recalc-market` / `recalc-sectors` CLI，并接入 daily/recalculate
- 状态表 `stock_state_daily`
- 策略信号表 `strategy_signal`
- RightSideScore / TrendScore
- S0-S6 状态机
- RIGHT_SIDE_NEW / TREND_ENTER / MAIN_UP_ENTER / TREND_DECAY / LEADER_BREAKOUT 信号生成
- `recalc-states` CLI，并接入 daily/recalculate
- 完整 REST API：dashboard / stocks / sectors / jobs / research
- 数据覆盖率接口：`GET /api/v1/system/data-coverage`
- 前端数据任务入口：通过 `POST /api/v1/jobs/sync-basic` 同步基础信息，通过 `POST /api/v1/jobs/backfill` 创建原始行情回填任务
- 前端任务状态面板：轮询 `GET /api/v1/jobs` 展示当前任务、最近任务、进度条、步骤和行数
- 后验评估表 `signal_forward_eval`
- `evaluate-signals` CLI
- Vue 3 + TypeScript + Vite + ECharts 前端
- Milestone 8 数据可靠性改造：历史股票池 Point-in-Time、动态日线覆盖率、行业历史成分有效期、NULL upsert 保护、dirty range 向后重算、计算版本追踪
- pytest

当前阶段 M16.1 的确定性只读工具保持兼容；M16.2 增加默认关闭的可选 LLM Chat Runtime，
M16.2.1 完成端到端时间预算、Claim 证据强绑定、请求内容幂等和基础比较策略；
M16.2.2 进一步收口 TRAIN/OOS 持久化同源、独立回测三态可比性与有界定性推断；
M16.3 增加窗口级血缘工具、三态回答契约和前端智能研究工作台；M16.4 增加基于已验证
assistant message 的不可变研究报告、稳定导出和冻结快照比较。
启用后模型也只能编排 Registry 中九个只读工具，所有数值事实与引用必须来自工具 Evidence v2。本轮不继续
修改生产策略权重、阈值或 S0-S6 定义。

## 架构规则

- API 与 worker 共用 `backend/app` Python package。
- 前端代码放在 `frontend/`，通过 `/api/v1` 调用后端。
- Tushare 只允许出现在 `backend/app/providers/tushare_provider.py`。
- 当前 Tushare 使用代理版 SDK 初始化：`ts.set_token(...)`、无参数 `ts.pro_api()`、再设置 `_DataApi__http_url` 为 `TUSHARE_HTTP_URL`。
- Tushare Provider 必须执行进程级请求节流，间隔由 `TUSHARE_MIN_INTERVAL_SECONDS` 控制，默认 1.5 秒；历史回填失败频繁时优先调大到 2-3 秒。
- 业务服务依赖 `MarketDataProvider` 协议，不依赖具体 SDK。
- 日期在业务层使用 `YYYY-MM-DD` / `datetime.date`，调用 Tushare 时才转换为 `YYYYMMDD`。
- 原始数据表和任务表必须幂等写入。
- 数据库迁移用 Alembic，不手写临时建表脚本替代迁移。
- 配置阈值放在 `config/strategy.yaml`。
- `stock_basic` 必须同步 `L`、`D`、`P` 状态；历史股票池必须使用 `list_date/delist_date/trade_date` 判断，不得只依赖当前 `list_status == L`。
- `daily` 原始数据质量不得使用固定 `min_rows=1`；必须按当日 Point-in-Time 股票池计算 expected_count，并按 `config/strategy.yaml` 的 `data_quality.daily` 阈值判定 PASS/WARNING/ERROR。
- `data_quality_daily` 记录日线覆盖率和跨表完整性；`data-calendar` 状态支持 `DEGRADED`，表示有原始数据但质量 ERROR。
- 跨表质量必须支持 ERROR 阈值；`adj_vs_daily`、`basic_vs_daily`、`factor_vs_daily`、`state_vs_factor` 出现 ERROR 时，`daily` / `recalculate` 必须失败，不得标记 SUCCESS。`backfill` 只负责原始行情同步，必须按 `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily`、`stock_st`、`suspend_d`、`stk_limit` 七个 Raw 数据集逐项判断完整性并做数据集级跳过/补拉。`sector_factor_daily` 与股票粒度不同，不得直接按股票行数阻断。
- `sector_member` 历史计算必须使用 `valid_from/valid_to`，`is_latest` 只可用于当前展示，不得参与历史回测过滤。
- 申万行业成分必须按一级行业 `L1` 分批请求 `is_new=Y/N`，保存当前和历史成分，去重键必须包含行业、股票和有效日期，不能只按 `ts_code` 去重。
- 原始事实表启用 NULL upsert 保护时，新 NULL 不得覆盖已有非空值；历史原始非空值发生修订时必须记录 `data_dirty_range`。
- `recalculate` 支持 `manual` 和 `dirty_repair` 两种模式；`dirty_repair` 从最早可修复 dirty date 重算到最新已拉取交易日，完成后标记 RESOLVED。可修复范围为 `OPEN` 或 `FAILED` 且 `retry_count < app.scheduler.dirty_max_retry_count`；失败后 dirty range 必须标记 `FAILED`，累加 `retry_count`，并写入 `last_error`、`last_failed_at`。
- `stock_factor_daily`、`market_daily`、`sector_factor_daily` 必须写入 `calc_version`、`config_hash`、`calc_run_id`、`calculated_at`。
- Raw 表只保存 Provider 事实数据；衍生表的范围重算是 authoritative，计算 scope 内本次未再生成的 stale rows 必须删除，不得仅 upsert 后保留旧结果。
- `stock_factor_daily`、`market_daily`、`sector_factor_daily`、当前 `algo_version` 的 `stock_state_daily` 和 `strategy_signal` 重算必须使用 authoritative replace-slice；仍成立的信号必须保留原 `signal_id`，删除信号时由外键级联删除 `signal_forward_eval`。
- 后验收益只能写入 `signal_forward_eval`，不得反写当日因子、状态或信号表。
- 前端 API 地址用 `frontend/.env` 的 `VITE_API_BASE_URL` / `VITE_API_PROXY_TARGET` 控制，不在源码里写死云端地址。
- 网页用户可见名称和浏览器标题统一使用“空间”，不要显示“股票机会发现系统”。
- 前端一级目录固定为 `总览`、`数据`、`长线`、`短线`。基础信息同步入口、原始行情拉取入口、补算因子入口、任务状态、数据覆盖日历和数据覆盖表必须放在 `数据` 页面；长线股票池和行业热度放在 `长线` 页面；短线风险池、信号计数和短线动量放在 `短线` 页面。
- 数据页面的主要面板必须支持点击标题收起/展开；收起时只保留标题行和右侧操作区，不卸载任务轮询和数据状态。
- 股票池中的股票代码必须可点击查看实时 K 线；实时 K 线使用 `GET /api/v1/stocks/{ts_code}/realtime-kline?days=180`，只从 Tushare 查询并返回前端绘图，不写入本地数据库。默认展示 180 个自然日，并支持 90 / 180 / 365 日切换。
- 后端必须提供 `POST /api/v1/jobs/sync-basic` 作为页面基础信息同步入口，只同步 `stock_basic`、SW `sector/sector_member`、THS Theme Catalog 和同步当天的真实 Theme Member Snapshot，不得触发因子、市场、热度、状态、机会池、信号或后验计算。
- 后端必须提供 `POST /api/v1/jobs/backfill` 作为页面原始数据拉取入口，同步交易日历、七类核心 Raw 数据集（`stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily`、`stock_st`、`suspend_d`、`stk_limit`）及 THS Theme Daily/可选增强源；不得伪造历史 Theme Member Snapshot，不得接受或展示 `evaluate_signals`，不得触发任何衍生计算。
- 后端必须提供 `POST /api/v1/jobs/recalculate` 作为页面补算入口，按因子、市场、行业、题材、状态、机会池、跨表质量、信号评估的顺序运行；因子阶段必须按自然月分块执行，并持续更新 `job_run.step`、`row_count`、`job_metadata.progress_pct`、`factor_chunk_index`、`factor_chunk_count`、`factor_chunk_start` 和 `factor_chunk_end`。
- `recalculate` 的 `row_count` 在因子分块完成写库后更新；前端在分块计算中必须提示“当前因子分块完成后更新行数”，避免把 0 行误解为卡死。
- 数据覆盖日历使用 `GET /api/v1/system/data-calendar`，状态含义固定为 `CLOSED` 休市、`MISSING` 未拉取、`DEGRADED` 数据质量异常、`RAW_ONLY` 已拉未算、`ANALYZED` 基础分析完成、`COMPLETE` 行业热度也完成。
- 前端数据覆盖明细表必须分页展示，默认每页 20 条，支持 10 / 20 / 50 / 100 条切换；不得直接全量渲染成长页面。
- `GET /api/v1/system/data-coverage` 不传 `limit` 时必须返回全部已拉取交易日；可选 `limit` 不设置后端最大上限，前端默认不得写死最近 120 条。
- 修改 `frontend/src/style.css` 或页面主布局后，必须重启 Vite 开发服务并用浏览器检查 `.workspace-shell`、`.nav-button` 等关键样式是否命中，避免新模板加载旧 CSS。
- API 触发基础信息同步、数据拉取、补算或存量校验时必须创建 `job_run` 记录；同一时间只允许一个 `daily/sync_basic/backfill/recalculate/validate_data` 任务处于 `QUEUED/RUNNING`。
- 长任务必须持续更新 `job_run.step`、`row_count` 和 `job_metadata.progress_pct`，前端不得只显示“已提交”。
- 前端任务面板必须根据 `job_run.started_at/finished_at` 展示耗时；运行中任务显示实时已耗时，完成/失败任务显示总耗时。
- 前端任务列表必须展示 `error_message`，不能只显示“失败”。
- 前端任务列表默认请求最近 30 条任务，列表内部滚动展示；步骤、日期范围、耗时和错误信息必须提供完整 `title`，方便鼠标悬停查看完整文本。
- 前端任务列表的错误信息必须跨整行展示，并占用独立网格行撑开当前任务行，不能挤在步骤/日期列下面，也不能覆盖下一条任务。
- 前端必须把 `job_run.step` 的英文内部步骤映射成中文可读步骤，同时在 `title` 中保留原始步骤便于排查。
- backfill 仅负责原始行情拉取；补算任务 `recalculate` 在因子阶段必须按自然月分块更新进度，写入 `factor_chunk_index`、`factor_chunk_count`、`factor_chunk_start`、`factor_chunk_end`；进入市场、行业、趋势和信号阶段前必须清理上一交易日拉取阶段的 `current_trade_date`，避免前端展示过期日期。
- `row_count` 在长时间批量计算阶段可能只在阶段或分块完成后更新，前端必须给出“当前计算阶段完成后更新行数”的提示。
- `backfill` 和 `validate-data` 启动前必须检查 `stock_basic` 已具备 `L` 和 `D` 状态；缺失时必须失败并提示 `stock_basic is missing or incomplete, run sync-basic first`。
- `trade_calendar` 返回为空、无有效日期或返回范围不覆盖请求日期时必须失败；`daily` 遇到目标日期休市时必须以 `SUCCESS` + `noop=true` 结束，不继续拉行情或计算。
- backfill 重跑同一日期范围时必须按七类 Raw 数据集分别判断和跳过；`stock_st`、`suspend_d` 即使返回 0 行，也必须存在当次成功同步的质量证据后才可视为完整。
- backfill 遇到 `data_quality_daily(stock_daily)` 缺失的旧历史数据时，必须先用库内已有数据补做质量校验；只有 PASS/WARNING 才能跳过原始数据下载，ERROR 必须重新拉取。
- backfill 跳过完整交易日时必须更新任务步骤为 `30 skip existing raw {date}`，并在 `job_metadata.skipped_raw_days`、`current_day_datasets`、`synced_dataset_count`、`skipped_dataset_count`、`error_dataset_count` 记录当前数据集状态。
- 后端必须提供 `POST /api/v1/jobs/validate-data` 和 `python -m app.cli validate-data`，用于不访问 Tushare 的存量历史 Raw 质量补校验；任务元数据必须包含 `total_trade_days`、`completed_trade_days`、`pass_days`、`warning_days`、`error_days` 和 `progress_pct`。
- stale `PROCESSING` dirty range 超过 `dirty_processing_timeout_minutes` 后必须恢复为 `FAILED`，增加 `retry_count` 并保留错误信息。
- `TushareProvider.get_stock_basic()` 如果核心状态 `L/D` 缺失，最终异常必须包含缺失状态和对应 Tushare 原始错误；不得只返回 `required statuses missing` 这类聚合错误。
- Tushare 代理请求的 `requests` 网络异常必须自动重试；重试耗尽后再写入 FAILED。
- `index_daily` 历史回填必须优先使用指数代码 + 日期区间批量拉取，避免对每个交易日重复请求同一指数。
- `provider_api_log` 必须使用独立数据库 Session 写入；Provider 日志成功或失败不得提前提交业务 Session。
- `config/strategy.yaml` 的 `provider.tushare.safe_limits` 用于标记疑似截断的 Tushare 响应；达到安全行数时 Provider 日志应记录 WARNING。
- `stock_daily` 的 expected 股票池必须按交易日使用 `active_on_date - suspended_on_date`；`adj_factor`、`daily_basic` 保持各自经实证确认的 expected 语义，不得机械照搬停牌扣除口径。
- `validate-data` 必须调用 `check_raw_completeness()`，并用 `RawCompletenessResult.overall_status` 汇总 `pass_days/warning_days/error_days`，不得单独按 `stock_daily` 覆盖率统计。
- `validate-data` API 进度必须包含当前七类 Raw 数据集状态；CLI 只创建 `QUEUED` 任务，实际校验及事务提交由 Worker 完成。
- `sync_daily()` 负责写入 `stock_daily` 首次采集阶段的 `duplicate_count/null_count`；`RawCompleteness` 和 `validate-data` 这类二次完整性校验不得覆盖已有的明细计数。
- Raw 完整性必须只把有效字段计入 actual：`stock_adj_factor.adj_factor` 非空且大于 0；`index_daily.close/pre_close` 非空且大于 0；`stock_daily_basic` 只检查 `close/total_mv/circ_mv` 非空。
- Raw 字段无效记录必须写入 `data_quality_daily.issue_codes.invalid_count/invalid_codes`，`invalid_codes` 最多保留 100 个。
- `sector_member` 当前成员批次 `is_new=Y` 返回空结果必须失败，历史批次 `is_new=N` 返回空结果允许；错误信息必须包含 L1 code。
- Milestone 8 Raw 数据层保持封版；Milestone 9 只新增 `stock_st_daily`、`stock_suspend_daily`、`stock_limit_daily` 及衍生的 `stock_trade_status_daily`，不借此重构既有 Raw 拉取架构。
- 本地开发时如果后端端口从 8000 改为 9034，必须同步修改 `frontend/.env` 的 `VITE_API_PROXY_TARGET`，否则前端会继续请求旧端口。
- `DailyJob` 在七类 Raw 同步后必须执行 `check_raw_completeness(..., persist=True)` 作为计算前 Gate；ERROR 禁止进入 `stock_trade_status_daily`、因子、市场、行业、趋势和信号计算，WARNING 当前允许继续。
- `DailyJob` 的 RawCompleteness Gate 和跨表质量 Gate 必须先提交 `data_quality_daily` 证据，再把任务置为 FAILED；不得因为后续 rollback 丢失 ERROR 明细。
- `run_recalculation()` 在趋势状态计算后、信号评估前必须执行范围 Cross Table Quality Gate；`start~end` 内任一交易日 `stock_daily_vs_expected`、`adj_vs_daily`、`basic_vs_daily`、`factor_vs_daily`、`state_vs_factor` 为 ERROR 时，必须先提交质量证据，再把 `recalculate` 标记 FAILED，且不得继续执行 Signal Evaluation。
- API、Scheduler 和 CLI 数据任务入口必须共用 `app.services.job_guard`；创建新 `daily/sync_basic/backfill/recalculate/validate_data/catchup` 前必须恢复 stale 任务并拒绝活跃任务。
- stale recovery 必须区分 `queued_stale_hours`、`running_heartbeat_timeout_minutes` 和 `dirty_processing_timeout_minutes`；Worker 约每 60 秒检查一次，不得只在启动时恢复。
- Scheduler 必须按 `app.timezone` 计算当前日期，不得直接使用系统默认 `date.today()`；`daily_cron` 的工作日字段必须正确传给 APScheduler。
- Scheduler 触发时执行 Catch-up，而不是只跑当天；CatchUp 每次必须按 `sync_trade_calendar -> sync_stock_basic -> classify` 顺序执行，`stock_basic` 失败时禁止继续分类、Raw repair 或 Recalculate。Raw/Analysis 必须使用最近 `max_catchup_trade_days` 个 open_date 作为同一候选窗口逐日分类，先判断 Raw，只有 Raw 完整才判断 Analysis，不得把窗口外未检查 Raw 的历史日期误归为 analysis-only。
- Analysis Complete 必须同时满足当前 `config_hash`、`factor_v1/market_v1/sector_v1`、当前 `algo_version`，并且 `factor_vs_daily` 与 `state_vs_factor` 覆盖率达到现有跨表质量 PASS 阈值；不得只用 `MAX(stock_state_daily.trade_date)` 或单表存在 1 行判断完整。
- Catch-up 中 Raw 缺口只能执行 Raw-only 修复：每日 CatchUp 开头统一刷新一次 `stock_basic`，逐缺口修复时不得重复同步；同步七类 Raw 并执行 RawCompleteness，不得按缺口日期运行完整 `DailyJob`。任一 Raw ERROR 必须先提交质量证据并阻止后续重算；通过后先生成 PIT 交易状态再计算因子。
- Catch-up 的 Raw 缺口全部修复后，必须合并 `raw_required_dates` 与 `analysis_required_dates`，从最早日期到 `latest_raw_trade_date` 统一且只调用一次 `run_recalculation()`；历史 Raw 新插入行即使未产生 Dirty Range，也必须触发该向后重算。只有 Analysis 缺口时不得访问 Tushare Raw。
- Scheduler 自动 refresh 最近 `refresh_recent_trade_days` 个交易日 Raw 时必须是 Raw-only，只同步七类 Raw，不得重复同步 `stock_basic`，不得按日复用完整 `DailyJob`。
- Recent refresh 必须在 Catch-up 统一重算后执行，并跳过本轮刚完成 Raw-only 修复的日期；之后继续按现有逻辑执行 Dirty Repair。
- Recent refresh 后如存在可修复 dirty range，Scheduler 必须自动执行 Dirty Repair，从最早 dirty start 重算到最新 Raw 交易日；成功标记 `RESOLVED`，失败标记 `FAILED`，超过 `dirty_max_retry_count` 的 FAILED dirty range 不再自动重试并提示人工介入。
- `index_daily` 区间预拉取只是性能优化，失败时必须降级为逐日拉取，并最终由 RawCompleteness 判断成败。
- Milestone 8、既有 Raw 数据层和自动运行层保持封版；本轮按阶段任务书进入 Milestone 9，不得超出三个新增可交易性 Raw 数据集继续扩展 Raw/Scheduler/Job 架构。
- 历史 ST 判断只允许使用 `stock_st_daily(trade_date, ts_code)`；禁止使用当前 `stock_basic.name` 推断历史 ST。2000-01-01 以前必须保存 `is_st=NULL` / `st_status_unknown=true`，不得伪造状态。
- `stock_trade_status_daily` 是 PIT 衍生表：`tradable = is_active AND NOT is_suspended`；`strategy_eligible` 在此基础上应用 ST 策略过滤；ST 本身不得令 `tradable=false`，涨跌停收盘标志保持独立字段。
- `stock_basic` 必须按 `L/D/P × SSE/SZSE/BSE` 最多 9 个分片拉取；L/D 任一分片失败则整体失败，P 可选；任一分片触发截断 warning 时，聚合 DataFrame 必须保留该 warning。
- `index_member_all` 不得传递未文档化的 `src` 参数；L1 分片达到 `provider.tushare.safe_limits.index_member_all` 时不得接受原结果，必须按 L2，必要时按 L3 继续拆分后聚合去重。
- `sector_member.in_date` 缺失时不得回退到股票上市日或 `1900-01-01`；历史记录标记为 `PIT_INVALID` 并跳过，当前 `is_new=Y` 记录缺日期时 `sync-basic` 必须失败。
- Sector 元数据同步必须保留历史行；本次源中消失的既有 `source_code` 只更新为 `is_active=false`。Scheduler 按 `app.scheduler.basic_info_cron` 每周复用 `BasicInfoJob` 刷新基础信息。
- `python -m app.cli provider-smoke-test` 只调用 Provider、不写数据库；必须检查任务书列出的 11 个接口返回 DataFrame 且含必需字段。
- 所有 State/Signal API 的默认 latest date 必须先按请求或当前 `algo_version` 过滤；系统状态、数据日历和覆盖率不得让旧算法版本或旧配置结果垫高当前完成度。
- 因子、市场和行业当前结果的统计口径固定为各自 `factor_v1/market_v1/sector_v1 + current config_hash`；状态和信号按 current `algo_version`。API meta 必须返回当前 `algo_version/config_hash`。
- `stock_state_daily` 和 `strategy_signal` 必须写入 `calc_version/config_hash/calc_run_id/calculated_at`；同一次趋势计算的状态与信号共用一个 `calc_run_id`。
- 状态机逻辑或信号定义变化必须 bump `algo_version`；普通参数变化通过 `config_hash` 区分，不得混用旧配置结果。
- Trend 状态机中 `S0/S1/S2` 遇到 raw `S4/S5` 必须先限制到 `S3`，设置 `fast_transition=true` 并记录 `FAST_TRANSITION_LIMITED_TO_S3`；下一交易日才能从 `S3` 进入 `S4`，禁止跳过右侧确认。该修复对应当前 `algo_version=v1.1`。
- API、Scheduler 与 `daily/sync-basic/backfill/validate-data` CLI 只允许原子创建 `JobRun(status=QUEUED)` 并立即返回；`daily/sync_basic/backfill/recalculate/validate_data/catchup` 只能由 DB Worker 领取。CatchUp 内同步执行的 Recalculate 子任务必须直接以 `RUNNING` 创建并标记 `execution_owner=catchup`。
- DB Worker 必须使用 `SELECT ... FOR UPDATE SKIP LOCKED` 领取任务，并写入 `worker_id/heartbeat_at`；领取后由使用独立 `SessionLocal` 的后台线程按 `job_id + RUNNING + worker_id` 所有权条件周期刷新 heartbeat，任务结束必须停止，不能依赖业务 `update_job()` 保活。
- “检查 active -> 创建任务”必须在 PostgreSQL transaction advisory lock 内完成，API、Scheduler 和 CLI 共用 `create_queued_ingestion_job()`；禁止引入 Redis/Celery/Kafka。
- Dirty Range 进入 PROCESSING 时必须写 `processing_started_at`；Worker 周期性把超时 PROCESSING 恢复为 FAILED，增加 retry_count 并记录 `stale processing recovered`。
- Signal 后验默认使用 `eval_v3 + NEXT_OPEN + MARKET_TRADING_DAY`；NEXT_OPEN 的 Day 0 是入场日，`retN` 使用入场后第 N 个市场交易日收盘价，同时支持 SIGNAL_CLOSE/NEXT_CLOSE，不得按个股下一条可用行情偷偷顺延 horizon。
- eval_v3 必须根据 PIT 停牌和涨跌停判断 entry/exit executable；不能成交时 `entry_price/return` 保持 NULL 并记录原因。MFE/MAE 使用与入场价一致复权口径的 Entry 后第 1~20 个市场交易日 high/low。
- `signal_forward_eval` 以 `signal_id + eval_version + entry_basis` 唯一，允许历史 eval_v1/eval_v2 与当前 eval_v3 并存；eval_v2 为历史 signal-relative 版本，不得用 entry-relative 新算法继续写入。研究 API 必须支持 eval_version、entry_basis、executable_only 筛选。
- `stock_st_daily`、`stock_suspend_daily`、`stock_limit_daily` 必须按交易日权威快照对账；Provider 成功返回 0 行表示无事件，必须删除该日旧行、写 PASS 质量证据，并在确有变化时创建 Dirty Range。
- `expected_stock_daily_codes()` 是 `sync_daily`、RawCompleteness、Cross Table、validate-data、Backfill、CatchUp 唯一日线 expected universe 定义；ST/停牌必须先于日线同步。
- `sync_daily()` 只能删除数据库中 `existing_codes - expected_codes` 的确定无效日线，Provider 暂时漏回但仍在 expected universe 的旧行不得删除；Provider 返回的停牌等 authoritative extra 不得重新写入。执行删除前必须确认 `stock_basic` 完整、当日 `suspend_d` 有 PASS 源同步证据且 expected universe 非空，删除或修改均须创建 Dirty Range。
- `run_recalculation()` 必须在 TradeStatus 前让请求区间及预热区间逐开市日通过七类 Raw prerequisites；TradeStatus、Factor、Market、Sector、Trend 均向前扩展最多 250 个开市日进行 current-config warmup，并使用同一 `calc_run_id`。Cross Table Gate 与 Signal Evaluation 仍只执行请求区间 `start~end`。
- 当前 State 必须同时匹配 current algo、`trend_v1`、current config hash；当前 Signal 必须同时匹配 current algo、`signal_v1`、current config hash。Market/Sector/Trend 服务不得读取 old-config 上游结果。
- SW `sector_member` 只在完整 Provider 快照成功并通过 PIT 校验后，对 active SW sector 执行 stale natural-key 删除；inactive sector 的历史成员永久保留。任何分片失败、空快照或重复键都禁止删除。

## 安全规则

- `TUSHARE_TOKEN` 只能来自环境变量。
- `TUSHARE_HTTP_URL` 只能来自环境变量或配置默认值，当前默认代理地址为 `https://fastapic.stockai888.top`。
- `.env` 不进入版本控制。
- 日志中不得输出 token。
- 本地服务默认只绑定 `127.0.0.1`。

## 可迁移规则

- 禁止在代码中写入本机绝对路径。
- Docker Compose 是本地和上云的共同部署基线。
- 迁移到新电脑时，以 README 的“换电脑继续开发”为准。
- Python 依赖以 `pyproject.toml` 为主；`requirements.txt` 和 `requirements-dev.txt` 作为传统 pip 安装入口同步维护。
- 前端依赖以 `frontend/package.json` 和 `frontend/package-lock.json` 为准。

## 文档维护规则

每次功能推进后同步更新：

- `README.md`
- `PROJECT_RULES.md`
- `docs/股票机会发现系统_PRD_V1.0.md`
- `docs/股票机会发现系统_系统设计_V1.0.md`
- 对应 `.docx` 版本仅在用户明确要求或准备正式导出时更新

Markdown 是源码级文档，`.docx` 是面向阅读的导出版。
## Phase 7 部署与依赖规则（2026-09-15）

- 部署使用外部 PostgreSQL 17；业务容器必须等待迁移容器成功执行 `alembic upgrade head` 后才能启动。
- API、DB worker 和 scheduler 是三个独立进程；API 只入队，worker 消费 `job_run`，scheduler 只负责定时编排。
- `/health` 必须同时验证 API 存活和数据库 `SELECT 1`，数据库不可用时返回 HTTP 503。
- `backend`、`worker` 使用 `restart: unless-stopped`；scheduler 同样按长期服务运行。
- Python 部署依赖以 `requirements.lock` 为准，尤其不得自行猜测或漂移 Tushare 版本。
- Tushare 代理地址只能由 Provider 内 `_configure_tushare_http_url()` 配置；SDK 私有结构变化时必须明确失败，禁止静默退回官方地址。
- CI 必须在 PostgreSQL 17 上实际执行 Alembic，随后运行完整 pytest、ruff 和前端生产构建。
## Phase 8 性能与可维护性规则（2026-09-15）

- realtime-kline 必须先检查 `stock_daily` 与 `trade_calendar`；本地交易日覆盖完整时禁止实例化或调用 Provider，存在缺口时才拉取并按交易日合并，且不写库。
- 关键业务日期统一通过 `app.core.clock.business_today()` 按 `APP_TIMEZONE` 计算；禁止在业务入口裸用 `date.today()`。
- 历史指数区间请求按 730 天分块；任一分块失败仍由 Backfill 保留逐日 fallback。
- Provider 只重试超时、断连、SSL EOF、临时不可用和限频等瞬时错误；token、权限、参数和积分错误不得重试。
- 日线源数据触发 duplicate/其他 Raw ERROR 时，必须先把 `duplicate_count`、`null_count` 和 issue code 提交到 `data_quality_daily`，再使任务失败。
- Backfill 的全区间指数完整性预检必须使用单次批量查询，禁止为每个交易日重复运行完整七数据集校验。
- 前端职责组件固定为 Dashboard、StockPool、SectorHeat、DataQuality、JobCenter、Research；`App.vue` 负责状态编排，不再堆叠这些页面的完整模板。

## Milestone 10 题材与机会池规则（2026-09-17）

- SW Sector 与 THS Theme 是两个独立维度，禁止把同花顺概念写入 `sector/sector_member`。
- `theme_member_snapshot` 只保存实际同步当天的真实快照，禁止用当前成员回填历史。完整性审计使用 strict `PASS` 快照；ThemeFactor/Opportunity 可使用达到成员错误覆盖阈值的 usable `WARNING` 快照，并必须隔离缺失题材。
- Theme 和 Opportunity 参数只允许放在 `config/opportunity.yaml`，使用 `theme_v1/opportunity_v1 + opportunity config hash`；Factor/Market/Sector/Trend 继续使用既有 strategy hash 和版本。
- `moneyflow_cnt_ths`、`limit_cpt_list` 缺失时对应指标必须为 NULL，Heat 按可用权重归一化；`data_coverage < 0.50` 时禁止生成 Heat。
- Left Pool 仅允许 `eligible=true AND state IN (S1,S2)`；Right Side 复用 S3；Trend Pool 复用 S4/S5，不新增或修改状态机。
- Opportunity 必须同时保留 Left、Right、TrendRank、Position、Context 和最终阶段分数；趋势榜默认按 `trend_rank_score` 排序，不得用总机会分替代。
- Pipeline 顺序固定为 TradeStatus、Factor、Market、Sector、ThemeFactor、Trend、Opportunity、CrossTable、SignalEval。Theme 原始源失败只记录状态并降级，不得破坏核心 Raw Gate。
- 行业热榜 API/UI 默认只显示 SW L1；题材与机会 API 的 latest date 必须匹配当前版本和独立配置哈希，并支持显式历史日期。
- Theme Daily ERROR 不允许参与 Theme Heat，也不得删除或覆盖旧可信 Theme Raw/ThemeFactor；只有 PASS/WARNING 日期可以生成 ThemeFactor。
- Theme Raw 成功权威快照的新增、修改和删除必须创建 Dirty Range；Provider ERROR、权限错误和瞬时错误禁止 destructive reconcile。
- THS Member Snapshot 的 `is_new` 存在有效 Y/N 时只保存 Y；列缺失或全空时保存全部。Catalog 成员数大于 0 但 current member 为空时必须报 `CURRENT_MEMBER_EMPTY` 并隔离该题材；不得伪造 0 成员，也不得在整体覆盖率仍可用时丢弃其他正常题材。
- CatchUp Analysis Complete 必须检查当前 `opportunity_config_hash` 的 ThemeFactor（源可用时）与 Opportunity（State 存在时），不得让旧哈希结果垫高完成度。
- Strategy config hash 与 Opportunity config hash 必须分离；Provider runtime Safe Limit 不得进入任一策略哈希。
- `ThemeFactorDaily.source_coverage` 表示 Theme Daily 源覆盖率，`data_coverage` 表示 Heat 特征覆盖率，禁止混用。
- Theme Catalog 日更，Theme Member Snapshot 周更。管理、审计及明确要求完整成员的查询只加载 strict `PASS`；ThemeFactor/Opportunity 加载 start 前最近 usable 快照与区间内 usable 快照，其中 `WARNING` 覆盖率必须不低于 `member_snapshot.error_coverage_rate`。
- 禁止使用 `Theme.is_active` 直接构造历史 Theme Board universe；有 `list_date` 时必须以它为历史下界，只有缺失时才用代表系统首次观察的 `first_seen_date`。有值的 `last_seen_date` 是历史上界且只能表示最后一次真实出现在 Catalog 的日期，发现消失时不能改写。Board 历史回填不得伪造第一份 PASS 快照之前的成员 PIT。
- ThemeFactor 完整性的应有行数必须基于源质量 PASS/WARNING 当天实际落库的 `ThemeDaily` 行数；`DataQualityDaily.actual_rows` 可能包含源 extra 代码，不能直接作为衍生结果分母。源 ERROR/权限不可用仍跳过 ThemeFactor 完整性检查。
- Theme Raw 只在源质量可信（PASS/WARNING）时执行 destructive reconciliation；ERROR/TRANSIENT_ERROR/PERMISSION_UNAVAILABLE 不得删除旧 Raw。CatchUp 必须区分 Core Raw 与 Theme Raw 修复，Theme 缺失/ERROR/TRANSIENT_ERROR 可重试，权限不可用可降级且不无限重试。
- Moneyflow 三日滚动不得使用非可信日期的旧 Raw；`SOURCE_EMPTY` 不得伪装为零。`left_reversal_new` 必须同时检查上一真实交易日的 state 与 score，缺上一日记录不能标新。Lifecycle STARTING/DIVERGENCE 必须使用显式配置阈值。
- `ths_member` 运行时安全阈值设为 6000，依据当前代理单题材已正常返回 5536 行、无筛选请求在 6000 行附近出现疑似截断的只读实测；这是代理侧经验保护阈值，不宣称 Tushare 官方上限。达到阈值必须记录题材级 `POSSIBLE_TRUNCATION`，最终状态由结构校验和快照覆盖率判定，禁止让单个警告无条件丢弃整份快照；不得把目录 `count` 当成精确行数。
- Theme Raw repair 失败不得阻断已判定为 `analysis_required` 的 Opportunity/Core Analysis 补算；Theme 是增强数据源，失败时允许降级 Opportunity。

## Milestone 11.2.3 Raw 与 Theme 快照可靠性规则（2026-09-23）

- `stk_limit` 必须区分 source rows 和当日目标股票 rows；覆盖率、重复键检查、权威对账及入库均以目标股票 Universe 为准。额外证券只记录诊断并从目标表清理。
- Provider `POSSIBLE_TRUNCATION` 属于 source warning。目标覆盖率达到 warning 阈值时质量为 `WARNING` 且 Backfill 可继续；低覆盖、目标内重复键、必填字段缺失和非法涨跌停价仍为 `ERROR`。
- 二次 RawCompleteness 校验必须保留采集阶段的 source warning 与诊断，不得把可信 `WARNING` 提升为 `PASS` 或覆盖既有 issue metadata。
- 业务当天 `daily` 空结果必须转换为 `EOD_NOT_READY`，Backfill 保留已完成历史日期并延迟当天剩余 Raw；历史交易日空结果仍写 `DAILY_EMPTY/ERROR`。
- THS 成员按题材分片调用；空结果和 Provider 异常最多额外重试一次并复用限速器。诊断必须结构化记录 empty、failed 和 warning codes，禁止硬编码异常题材白名单。
- 成员快照阈值固定在 `config/opportunity.yaml`：warning 0.95、error 0.90。低于 error 或结构错误为 `ERROR`；可接受 partial 为 `WARNING`，只保存成功题材，缺失题材成员派生字段保持 `NULL`。
- 同日成员快照实行质量单调保护：`WARNING -> PASS` 允许替换，既有 `PASS` 不得被 `WARNING/ERROR` 覆盖，`ERROR` 不得删除既有成员行；BasicInfo 核心数据不因 Theme 快照异常回滚。
- Theme Member 的 `is_new` 有效性必须在每个 `theme_code` 内独立判断；一个题材的 Y/N 不得导致另一个 `is_new` 全空题材被过滤。
- `stk_limit` authoritative reconcile 的目标 Universe 不得为空；为空时必须在任何质量写入、DELETE 或 reconcile 前失败，禁止把已有日期切片删除。
- `EOD_NOT_READY` 保持 `SUCCESS/eod_deferred`，但完成交易日少于请求交易日时 `progress_pct` 必须小于 100，只有完整 Backfill 才能写 100。
- 合法 IPO 无涨跌幅限制日属于有效 `stk_limit` Raw：SSE/SZSE 只允许上市起前 5 个开市日，BSE 只允许上市首个开市日，必须依据 `stock_basic.list_date/exchange` 与连续 `trade_calendar` 证据批量判定，禁止硬编码证券代码或仅凭 `down_limit=0` 放行。
- Price Limit exemption 不得改写 Provider 原始值，也不得进入策略配置或配置哈希。证据缺失、交易所元数据冲突、普通日期的 0/NULL/负值继续 `INVALID_LIMIT_VALUE/ERROR`；Ingestion 与 RawCompleteness 必须调用同一判定语义并持久化 exemption/unclassified 诊断。

## Milestone 11 研究验证层规则（2026-09-22）

- Research 只评价 Production，不得自动修改 `strategy.yaml`、`opportunity.yaml` 或状态机；`research_config_hash` 必须独立，研究配置变化不能使 Production 数据失效。
- Source Snapshot 只能读取 Base/Event Trade Date 当天及之前的派生值；未来数据仅用于收益、Benchmark、MFE/MAE 和状态转化结果，不能回填历史源快照。
- 股票研究默认 T+1 NEXT_OPEN，题材研究默认 T+1 NEXT_CLOSE；同一 Horizon 的绝对、Benchmark 和超额收益必须使用同一入场/退出市场交易日。
- 每个 Horizon 分开记录 Mature 与 Executable；未成熟收益必须为 NULL，禁止写 0。Benchmark 缺失时保留绝对收益并记录警告。
- 研究评估按交易日批量查询、按代码分块批量 upsert，不得按事件执行未来数据 N+1 查询；相同自然键重跑必须更新同一结果行，并允许未来 Horizon 成熟后补齐。
- Left Threshold 必须逐阈值动态重建 crossing，要求上一真实市场交易日 Opportunity 存在；不能复用生产 `left_reversal_new`。
- TopN 是 event-level cohort，不是组合资金曲线；状态机参数改变不能靠过滤既有研究结果模拟。
- `RESEARCH_EVAL` 是独立队列任务；失败只标记自身，不得影响 Daily/CatchUp。近期通过每日 65 交易日回看更新，较早修订靠手工区间重跑。
- Transition maturity 要求 horizon 内连续完整的当前版本 `StockStateDaily`；缺失 State 属于 UNKNOWN，不得按未转化处理。`days_to_state` 只能在 Day1 起连续可信状态前缀中计算。
- Research Job 的 stale QUEUED/RUNNING 必须恢复；Worker 和 Scheduler 均须清理 stale Research。
- Research Forward Eval 自然键必须包含 Production strategy identity、calc version、opportunity/research identity；不同 `strategy_config_hash` 结果不得互相覆盖。Transition 与 Forward Eval 关联必须匹配完整 strategy/opportunity/research identity。
- Context Analytics 必须明确 Universe：LEFT/RIGHT 使用对应事件，TREND/POSITION 使用 S4/S5；Opportunity Bucket 按研究类型筛选，不能在对应 Tab 默认混用全部 Opportunity。
- Research 执行必须避开 active Production mutating job；Research 运行时 Worker 不得认领 Production mutating job。
- Score bucket 按数值排序，UNKNOWN 最后；bounded 0~100 score 的 100 分归入最后一个 0~100 分段，非 bounded 动量保留负数分段。
- Research batch 的 current identity + base_dates 是 authoritative slice；重跑必须删除当前 Slice 已失效的 Opportunity、Theme 与 Transition 行，不能只 upsert，且其它 strategy/opportunity/research 身份不得互删。
- `StockOpportunityDaily` 与 `ThemeFactorDaily` 必须记录 `source_strategy_config_hash`；旧行 `legacy-unverified` 不得进入 current Research。Research 写入的策略身份必须来自已过滤验证的源行，不得只根据运行时配置推断。
- Research LEFT Context 依赖的生产 `left_reversal.strong_score` 必须在 `research.left_thresholds` 中。
- Research queue 创建必须持独立 advisory lock 完成 stale recovery、active-check 与入队，防止多 Scheduler/API 重复排队。
- Research Job Queue 时必须冻结完整 Research Identity；执行前 current identity 与 queued identity 不一致时必须失败，不得用新配置执行旧 Job。
- ResearchTransitionEval identity 必须包含 trend_calc_version 与 opportunity_calc_version。
- stale Research recovery 的持久化不能因为后续 queue conflict rollback。
- Docker Compose 管理 migration/backend/worker/scheduler/frontend，数据库使用外部 PostgreSQL；四个 Python 服务必须复用同一镜像，frontend 使用固定版本 Node 构建和 Nginx 运行。
- LEFT/RIGHT Context 的 Transition EXISTS 必须与 OpportunityForwardEval 匹配 opportunity_calc_version，禁止跨 Opportunity calc version 复用旧事件。
- 0020 downgrade 如果多个新版本 Transition 会在 legacy natural key 下冲突，必须明确拒绝回退，禁止静默删除研究历史。
- CI 必须验证 docker compose config 与 docker compose build。

## Milestone 11.3 系统一致性规则（2026-09-24）

- 除 `/health` 和 `/api/v1/auth/login` 外，业务 API 默认使用 Router 级 Session 鉴权；浏览器只保存 HttpOnly、SameSite=Strict Cookie，数据库只保存 Session Token 的 SHA-256，不得在前端存密码或 Token。
- 默认管理员只在不存在时初始化，已有密码不得被启动覆盖；初始密码登录后必须强制改密。密码使用 Argon2，修改或 CLI 重置密码后撤销该用户全部 Session。
- Production HTTPS 必须设置 `AUTH_COOKIE_SECURE=true`。管理员重置只能交互输入，不得通过命令参数传密码。
- Derived 和 Research 的策略身份必须使用 `analysis_strategy_hash()`，只包含 `universe/benchmark/factor/right_side/trend/market/sector`；Raw/Data Quality 与 Provider 运行参数不能改变分析身份。
- 计算版本字符串只允许在 `analysis_identity.py`、migration 和必要测试 fixture 中硬编码；业务代码统一引用版本常量。
- ThemeFactor、Opportunity、Theme/Opportunity API 与 Research 必须共用 `ThemeMembershipResolver`，不得各自选择成员快照。可靠 interval 优先，usable snapshot 只能补无可靠 interval 证据的 pair，明确结束的 pair 禁止被旧快照重新加入。
- `is_new=N + in_date + NULL out_date` 只能保存为 `INCOMPLETE` 诊断，不能进入 PIT；`member_snapshot_date` 只保存真实参与 fallback 的物理快照日期，纯 interval 必须为 NULL。
- ThemeFactor 与 Opportunity 的 current identity 查询必须同时检查 calc/algo version、opportunity config hash 和 `source_strategy_config_hash`；策略身份不一致的旧行不得进入 API、质量、调度或 Research。
- Research Scheduler 只有在 Raw、State 和 Opportunity 都达到最近应有交易日时才可入队，否则记录 `RESEARCH_SOURCE_STALE`。
- 当日 `EOD_NOT_READY` 在 CatchUp 中属于 deferred；历史交易日空数据仍是 ERROR。`stk_limit` 任意非 exemption 非法值必须令完整性 ERROR，即使覆盖率超过阈值。
- ThemeFactor 和 Opportunity 大区间按自然月分块；Trend 保持连续计算，除非有等价性测试证明分块不会破坏 previous state。长任务只允许通过 `cancel_requested` 在安全点结束为 CANCELLED，不通过杀 Worker 实现业务取消。
- RUNNING 取消只支持 backfill、recalculate、RESEARCH_EVAL；Dirty Repair 取消必须恢复 OPEN，且不得增加 retry_count 或更新 last_failed_at。
- 前端 A 股业务日期必须通过 `Intl.DateTimeFormat` 和 `Asia/Shanghai` 生成；容器显示时区为上海，数据库和 Python aware datetime 继续使用 UTC。
- Retention 只清理 90 天前 Provider 日志、180 天前成功/部分/取消任务、365 天前失败任务及失效 30 天后的 Session；不得自动清理 Raw、Derived、DataQuality 或 Research Eval。
- 外部 PostgreSQL、`.env` 和 `config/*.yaml` 是部署核心资产；升级或恢复流程遵循 `docs/部署与备份.md`。

## Milestone 12 工程质量规则

- Strategy 配置必须先通过 typed schema；所有层级禁止未知键，新增配置时同步修改 schema、YAML 和测试。
- CI 的后端覆盖率门槛为 70%，不得通过排除关键业务模块或空测试绕过；前端测试必须执行 coverage 模式。
- 生产 Python 容器必须使用无特权用户。需要写入的数据必须放在显式挂载或授权目录，不得依赖 root 权限。
- 对既有大模块采用低风险边界拆分：认证限流、Provider 构造、服务心跳与配置类型保持独立；涉及 ORM 元数据初始化顺序的拆分必须另行验证后再做。

## Milestone 12.7 Research 正确性规则

- Horizon Exit 与最终可退出必须调用同一个股票退出校验器；缺 Raw 或 Trade Status 的日期不可视为可成交。
- Mark Carry Forward 只能在 Entry Date 至目标 Horizon Date 间向前取最近有效价格，禁止未来数据泄漏，并持久化估值来源日期。
- Research Future Window 必须由批次长度、配置 Horizon 与延迟退出搜索天数计算，不得写死 61、65 或 66。
- 自动 Research 以目标交易日和完整 Research Identity 判断成功幂等；该限制不适用于手工重跑。
- Realtime Provider 必须延迟到确认存在缺口后初始化；空响应使用独立负缓存 TTL。

## Milestone 12.8 Research 边界规则

- 退出原因必须先解释完整 Trade Status：停牌优先于 Raw 缺失，`is_active=false` 必须为 `NOT_ACTIVE`，只有状态完整且非停牌后才能以 `NO_STOCK_ROW` 表示 Raw 缺失。
- 自动 Research 最小回刷跨度为 `max(horizons) + 1 + executable_exit_search_days`；配置只能扩大，不能缩短此下限。
- MFE/MAE 只允许在明确停牌日 carry forward 前一有效收盘价；非停牌的行情或状态缺失不得被 carry forward 掩盖。
- 最终退出统计必须同时报告成功和超过搜索窗口仍未解决的样本，分母为已成功入场样本。

## Milestone 13.1 Portfolio 基础规则

- Portfolio 只能消费指定交易日且符合当前 Opportunity identity 的 `stock_opportunity_daily`，不得回退日期或重新计算 Factor、State、Sector、Theme。
- 金额、价格、交易成本和权重在配置与领域对象中使用 Decimal，数据库使用 Numeric，不得用 Float 构造组合账本。
- Backtest Definition 必须冻结 Strategy、Opportunity、Portfolio、Execution 完整配置和版本/哈希；创建时只允许 `CREATED`，M13.1 不开放运行接口。
- Portfolio Policy 与 Backtest Loop 不得导入 ORM/SQLAlchemy；Repository 不得包含选股、配权或成交规则。
- Candidate source 的 `READY/INCOMPLETE/UNAVAILABLE` 与“READY 但筛选后候选为空”必须区分。Preview 不得写数据库。
- Agent 只能调用认证 API/Application Service，禁止直接访问 Repository/ORM；PAPER/LIVE、Broker、真实 Execution Resolver 和 Agent Runtime 不在 M13.1 范围。

## Milestone 13.1.1 Portfolio 正确性收口规则

- M13.1.1 当时的 Backtest Engine identity 为 `backtest_v2`；历史 `backtest_v1` Definition 不改写。未来运行入口必须拒绝 stored engine version 与 current engine version 不一致的 Definition。
- 每个交易日严格按 `OPEN execution -> CLOSE valuation -> AFTER_CLOSE signal` 编排。D 日收盘候选只能生成下一真实开市日的 OrderIntent，不得在 D 日开盘执行。
- Portfolio Candidate source 必须基于 current Core Analysis 与 current identity State/Opportunity `ts_code` 精确集合判定。只有 `READY` 可构建 Target；`INCOMPLETE/UNAVAILABLE` 必须 fail closed，不能解释为无机会。
- `READY` 且筛选后无 Candidate 是合法空信号，Target 保持 100% 现金。
- Fill 必须通过 `(order_id, run_id)` 复合外键归属同一 Run；持仓可用数量不得超过数量，long-only Position/Target weight 必须位于 0..1。
- M13.1.1 不开放 `/run`，不实现真实 Execution Resolver，不接 Broker/PAPER/LIVE，不修改 M12 Research 语义。

## Milestone 13.1.2 Portfolio Source Integrity 规则

- Backtest Engine identity 为 `backtest_v3`；历史 `backtest_v1/v2` Definition 不改写。
- Portfolio Source READY 必须同时满足 Core context ready，且 Expected Universe、StockDaily Raw、current Factor、current State、current Opportunity 的 `ts_code` 集合完全一致。
- Expected Universe 必须复用 `expected_stock_daily_codes()`；不得在 Portfolio 内重写 active/suspend 规则，也不得修改 Production/Research 的全局覆盖率语义。
- 任意一层 missing/extra code 或 old identity 均为 `INCOMPLETE` 并 fail closed；五层全空为 `UNAVAILABLE`。诊断样本每层最多返回 20 个排序后的代码。
- 五层完整但 Portfolio stage/score 过滤后无 Candidate 仍为 READY，合法生成 100% 现金 Target。
- M13.1.2 不新增迁移，不修改 0030，不修改 OPEN/CLOSE/AFTER_CLOSE 时间模型，不实现 M13.2 Execution。

## Milestone 13.3.2 Ledger and Frozen Run Consistency rules

- Current immutable identities are `portfolio_v3`, `execution_v3`, `accounting_v3`, and `backtest_v6`. Historical accounting v2/backtest v5 definitions remain read-only and are never upgraded in place.
- Execution, Accounting, Rebalance, and the production AccountGateway share `validate_current_backtest_contract()`. Every write requires a current-identity `BACKTEST/RUNNING` run, valid frozen config snapshots and hashes, current source identity compatibility, and the same run-row `SELECT FOR UPDATE` lock.
- Portfolio and Execution decisions use typed configuration reconstructed from `run.config_snapshot`, never mutable runtime YAML. Effective per-run initial cash and benchmark values are part of the frozen portfolio snapshot.
- Every real trading day is ordered as START_OF_DAY -> OPEN -> CLOSE -> AFTER_CLOSE. START_OF_DAY uses the calendar row's exact `pretrade_date`; it never falls back to the latest NAV. A target built at D close may create only `NEXT_OPEN` orders for the next real trading day.
- A persisted NAV and all PositionDaily rows must reconcile by count, positive quantities, available quantity, price, market value, total assets, and NAV ratio before use. Missing or inconsistent rows are `ACCOUNTING_SOURCE_INCOMPLETE`, never an inferred empty account.
- A same-day NAV or RebalancePlan seals OPEN. Once a Plan exists, Accounting may only return an identical rebuilt Close and Rebalance must match the authoritative persisted Close; conflicting retries make zero writes.
- Existing positions preserve raw economic target quantities. New positions are floored to legal buy quantities. Illegal small deltas are skipped without pretending that `projected_quantity` reached the economic target; full liquidation may sell the complete odd lot.
- Each `portfolio_v3` rebalance plan has a canonical `rebalance_input_v1` hash over dates, frozen portfolio config identity, target, and close account snapshot. The same hash is idempotent; a different hash raises a conflict before pending-order or plan mutations.
- `RebalancePlanner` and `AccountingEngine` remain pure domain services. M13.3.2 does not add Performance, public `/run`, corporate-action settlement, PAPER/LIVE, Broker access, or M13.4 behavior.

## Milestone 13.3.3 Accounting Precision and Rebalance Integrity rules

- Current immutable identities remain `portfolio_v3`, `execution_v3`, `accounting_v3`, and `backtest_v6`; M13.3.3 adds no migration and never upgrades historical Runs in place.
- Accounting keeps full Decimal precision through fill replay and valuation, then applies PostgreSQL column semantics exactly once at the persistence boundary: money/price 4 decimals, average cost/NAV/weight/exposure 8 decimals, and adjustment factor 10 decimals, all with `ROUND_HALF_UP`.
- Accounting return values, Position/NAV rows, authoritative Close loading, Rebalance DTO comparison, and plan account snapshots use the same persisted representation. Snapshot canonicalization quantizes fields but must not repair inconsistent caller data.
- Historical Position/NAV validation includes finite values, weight/exposure, unrealized PnL, valuation source, adjustment factor, market value, total assets, and NAV. `realized_pnl` is cumulative only for the current holding cycle and disappears when the position is fully closed; run-level cumulative realized performance remains deferred.
- Rebalance and Execution share `AshareInstrumentRuleResolver` quantity legality. A complete odd-lot sale is legal as one order within the per-order maximum; larger quantities are split only when every child is independently legal. Unsafe splits return `UNSPLITTABLE_QUANTITY` and create no order.
- Mutable Portfolio/Execution/Accounting deployment configuration cannot alter an existing Run because decisions use its frozen typed snapshot. Strategy, Opportunity, and algorithm source identity drift remains a hard rejection. M13.4 may later select a compatible worker or explicitly restart a new Run, but must never silently resume under a different source identity.
- M13.3.3 does not add a runner, checkpoint recovery, Performance, corporate-action settlement, PAPER/LIVE, Broker access, or Agent table access.

## Milestone 13.2.1 Execution Integrity 规则

- Execution identity 为 `execution_v3`、ruleset 为 `cn_a_share_2026_v2`，固定 synthetic order style 为 `LIMIT_AT_OPEN`；Backtest Engine 保持 `backtest_v3`。历史 `execution_v1/v2` Definition 不改写且执行服务必须拒绝。
- NEXT_OPEN 成交 reference price 只能使用 Raw `StockDaily.open`。Raw、current TradeStatus、StockLimit row 或 StockBasic profile 任一缺失时整批 fail closed，且不得写 OrderAttempt、Order 状态或 Fill。
- Resolver 必须先 SELL 后 BUY，使用工作现金和 available quantity，遵守 A 股板块手数、单笔最大申报数量、T+1、开盘涨跌停、Decimal 税费与不利 tick 滑点；超限订单返回 `MAX_QUANTITY_EXCEEDED`，不允许自动拆单、自动缩量或 Partial Fill。
- `target_quantity=NULL` 是单订单 `REJECTED/INVALID_QUANTITY`，必须写入 requested quantity 为 0 的 Attempt，不能回滚同批合法订单；显式 0 quantity 由数据库 Order CHECK 拒绝。
- 每次真实开盘尝试写入 `portfolio_order_attempt`；第 5 次临时阻塞转 `CANCELLED/EXPIRED`，Attempt 保留底层 blocker。Fill 必须通过复合外键归属同 Run 的 Order 和 Attempt。
- `0032_m13_2_1_execution_integrity` 对 Order quantity 和 Attempt outcome/reason/quantity/price/cost 一致性提供数据库 CHECK；若历史 0 quantity Order 或脏 Attempt 存在，升级必须明确失败。存在 0 quantity Attempt 时禁止降级到 0031。
- M13.2 不实现 TargetWeight 到股数换算、Rebalance、Position/NAV Accounting、公开 `/run`、PAPER/LIVE 或 Broker 接入，不修改 M12 Research 语义。

## Milestone 13.4 Backtest Runner 规则

- 当前不可变身份为 `portfolio_v3`、`execution_v3`、`accounting_v3`、`backtest_v7`；历史 Run 不得原地升级，stored/current 版本或冻结哈希不一致时必须拒绝执行和恢复。
- 正式生产路径只有 `BacktestRunner`。每日严格执行 `START_OF_DAY → OPEN → CLOSE → AFTER_CLOSE → DAY_COMPLETED`，只遍历真实开市日；D 日信号只能形成下一段内开市日的 NEXT_OPEN 订单，末日不得生成区间外计划。
- `portfolio_backtest_checkpoint` 是恢复依据，不是普通日志。每个阶段必须记录输入与结果身份、状态、时间、attempt/version、Worker owner 和明确错误；阶段业务写入与 COMPLETED 检查点必须同事务提交。
- Execution、Accounting、Rebalance 的单独调用继续自行提交；Runner 调用必须关闭内部 commit，由 Runner 统一提交或回滚，不得通过提前写完成检查点、覆盖历史账本或删除历史记录制造幂等。
- HTTP 只创建 `portfolio_backtest` QUEUED Job。Run 所有权由 run-row lock、当前 `job_id`、`owner_worker_id` 和 Job worker identity 联合校验；同一 Run 不得有两个有效执行者，且回测不占用生产采集任务的长期互斥锁。
- 取消只在阶段安全边界生效。Worker 心跳超时只把 Job/Run 转为 FAILED 并要求显式 resume，不得自动假设阶段未提交并重放。
- 显式恢复必须逐阶段核对冻结配置、当前源算法身份、输入指纹和真实 Order/Attempt/Fill/Position/NAV/RebalancePlan 证据。输入漂移、检查点顺序异常、未封存业务证据或结果不一致时 fail closed。
- READY 且候选为空是合法空目标；INCOMPLETE/UNAVAILABLE 必须阻断。运行期间不得隐式拉取或重算 Raw/Factor/State/Opportunity。
- M13.4 不实现复杂 Performance、PAPER/LIVE、Broker、真实下单或 Agent Runtime；输入指纹不得描述为完整历史行情快照。

## Milestone 15.1 Strategy Experiment Foundation 规则

- 当前 Experiment identity 固定为 `experiment_v1`，搜索方法只允许 `GRID`。可调字段仅限 `candidate.min_score`、`candidate.top_n`、`construction.max_positions`、`construction.max_single_position_weight`、`construction.min_cash_ratio`、`construction.max_new_positions_per_day`。
- Grid 请求必须是严格嵌套 typed schema；每个 value list 非空、不超 `max_values_per_parameter`、数值升序、Decimal finite 且 canonical 后无重复。Trial 数量必须在 `1..max_trials`，禁止截断或跳过非法组合。
- 参数展开顺序固定，最右侧变化最快。每个 Trial 保存完整 6 参数、完整 `PortfolioConfig` snapshot、parameter hash 与 portfolio hash；hash 不得包含名称、时间或随机 UUID。
- `portfolio_experiment` 与 `portfolio_experiment_trial` 是本阶段唯一新增业务表。Trial 不得新增 status/job/error 状态列；`PortfolioBacktestRun.status` 与 `JobRun.status` 是执行权威来源。
- Create 只在一个事务创建 Experiment 与全部 Trial，且零 Child Run、零 Job。Start Phase A 使用 advisory transaction lock、row lock 和单事务物化全部缺失 Child Run；Phase B 只调用现有 `BacktestApplicationService.execute()`。
- 单次 Backtest 与 Child Run 必须共用同一未持久化 Run factory。Strategy/Opportunity runtime source identity 与 Experiment 冻结身份不一致时 Start 必须返回 `EXPERIMENT_SOURCE_IDENTITY_DRIFT`，并保持零物化。
- 重复或并发 Start 不得重复 Child Run 或 active Backtest Job。取消先持久化 `cancel_requested`，再逐个调用既有安全取消；单个 Child 冲突不得回滚 Parent stop gate，PLANNED Trial 不再物化。
- M15.1.1 固定生命周期锁序为 Experiment advisory transaction lock → Parent row → M13 Run/Job。每个 Child 派发必须在同一 Experiment 序列化窗口内重新读取取消门并调用 M13 `execute()`；取消提交 Parent gate 并释放 Experiment 锁后才取得 Child 锁，禁止反向锁序。
- Start 只派发 CREATED Child；FAILED/CANCELLED Child 不得隐式 resume。Phase A 崩溃重试必须复用全部 Run 绑定，Phase B 部分崩溃重试不得重复 active Job，显式恢复仍只允许复用 M13 `resume()`。
- Experiment/Trial 状态、计数和进度均为动态投影。Trial 列表不得为每行读取 Checkpoint；完整 Backtest progress 只在单 Trial Detail 中查询。
- 全 CANCELLED 投影为 CANCELLED；SUCCESS+CANCELLED 投影为 COMPLETED_WITH_ERRORS；FAILED+CANCELLED 且零成功投影为 FAILED；Parent cancel gate 已提交且无 active Child 时优先投影 CANCELLED。
- Experiment 生命周期日志只允许 ID、Trial number、安全 hash、operation/outcome/reason 和 mismatch field names；禁止记录完整 snapshot、parameter space、Token、Cookie 或其他秘密。
- M15.1 不创建 Parent JobRun，不自动触发 M14 artifacts，不实现 objective/rank/best/Pareto、非 GRID 搜索、Walk-forward/OOS、批量 resume/retry 或前端 Workbench。

## Milestone 15.2 Experiment Evaluation & Selection 规则

- Evaluation identity 固定为 `experiment_eval_v1`。Policy 只能引用固定 Metric Catalog，方向不可由调用方反转；禁止表达式、加权 magic score、任意字段路径与浮点近似 Pareto。
- 所有 Trial 必须终态且至少一个 SUCCESS。FAILED/CANCELLED 保留为 EXCLUDED 行；每个 SUCCESS 必须绑定同 Run、同 Performance owner 的完整 M14 Performance/Risk/Trade/Period Bundle，缺失或跨 Trial 不可比时整体 fail closed。
- M15.2 只读 M15.1/M13/M14，不创建或恢复 Child Run、不重算 M14、不回写 Portfolio 配置。历史 Evaluation Artifact 不 UPDATE；Policy 或任一 M14 generation identity 改变必须创建新 Artifact。
- Constraints 对 nullable required metric fail closed；Pareto 仅处理 feasible Trial 并保存完整 front；正式 rank 固定为 front、primary objective、ordered tie breakers、trial_no。零 feasible 是合法 SUCCESS，但 shortlist 和 selected trial 必须为空。
- Sensitivity 是六个固定 M15.1 参数的 marginal grid summary；统计使用 Decimal，primary objective 样本包含所有有值的 EVALUATED Trial，不受 feasibility 筛选。月度波动使用 MONTH rows 与 N-1 分母，不得描述为 OOS robustness。
- 同 Experiment + Policy 只允许一个活跃 Evaluation Job。锁 key 必须稳定 hash 到 PostgreSQL signed bigint，禁止 Python `hash()`；Artifact 与 Job SUCCESS 原子提交，heartbeat recovery fresh recheck，旧 Worker 丢失 ownership 必须回滚未提交 Artifact。
- API 与文档只能把 selection rank 1 称为 selected in-sample research candidate，不得称为 production best strategy、live recommendation 或自动部署候选。

## Milestone 15.2.1 Evaluation Integrity Closeout 规则

- `experiment_eval_v1`、0042 数据结构、Constraint、Pareto、Ranking、Sensitivity 与 Monthly robustness 口径继续冻结；本轮不新增 Migration 或 Evaluation Version。
- M15.2 每次读取 Trial 时必须重新验证完整六参数 key set 及 M15.1 canonical JSON SHA-256 `parameter_hash`。任一异常返回 `EXPERIMENT_EVALUATION_SOURCE_INVALID`，且不得进入 Constraint、Pareto、Ranking、Sensitivity 或落库 Artifact。
- Readiness 必须返回完整状态计数、缺失 M14 阶段和精确兼容性 mismatch fields。Missing Performance/Risk/Trade/Period 不得触发任何 M14 计算。
- Evaluation detail 在保留既有顶层身份字段的同时，必须提供结构化 `identity`，包含 evaluation、experiment、version、config、policy 与 source identity。
- PostgreSQL Acceptance 必须真实覆盖 composite FK、unique/check constraints、Policy/M14 generation identity、mixed terminal exclusion 与六参数 sensitivity 计数；仅检查 SQLAlchemy Metadata 不构成验收。

## Milestone 15.3 Walk-forward / OOS Validation 冻结规则

- 当前唯一可写身份为 `walk_forward_v1`。窗口必须来自完整 TradeCalendar 开市日集合；Rolling/Expanding 的步长固定等于 test days，测试窗口不得重叠，尾部不足一个完整 test window 时直接丢弃。
- Study 创建时必须冻结 M15.1 Base、完整六参数 Grid、M15.2 Policy、Strategy/Opportunity source identity、Portfolio/Execution/Accounting/Backtest identity 及对应 canonical hash。历史 Study 不受当前 YAML 修改影响，也不得升级重写。
- 每个窗口只允许一个训练 Experiment。OOS 参数只能来自该窗口不可变 Evaluation Artifact 的 rank 1 selected in-sample research candidate；selected 为空时必须停在选择阶段，禁止回退次优 Trial。
- OOS Run 必须通过标准 M13 `BacktestRunFactory` 创建，使用该窗口冻结参数和独立 initial cash；不得继承上一个窗口的账户、持仓、订单或 NAV。
- Walk-forward 只编排和读取 M13/M14/M15.1/M15.2。不得隐式创建、重算或恢复 M14 Performance/Risk/Trade/Period；缺失、owner 不匹配、日期集合不匹配、配置或 generation identity 漂移都必须 fail closed。
- Validation Source Gate 必须重新核对 Study definition hash、Window calendar hash、训练 Experiment、选中 Trial/Run、OOS Run 及完整 M14 Bundle。Validation Artifact 与 Window Validation 行只追加、不覆盖。
- 所有收益、NAV、退化度和稳定性运算使用 Decimal。领域层禁止依赖 ORM、SQLAlchemy Session、FastAPI、JobRun、NumPy、Pandas 或 float。
- Validation Job 的 Artifact 写入与 SUCCESS 必须同事务提交；worker/job ownership 丢失时回滚。heartbeat stale recovery 只标记失败，不自动创建 replacement 或重放验证。
- API、日志和文档只能把结果描述为 walk-forward/OOS research evidence；不得称为 production best、自动部署建议或实盘保证。

## Milestone 15.3.1 Walk-forward Integrity Closeout 规则

- `walk_forward_validation_policy_v1` 只包含 stitched OOS 样本门槛、短样本提示和参数稳定性 warning 阈值；`max_actions_per_advance` 等运行参数不进入 Policy hash。Policy 改变只能生成新的 append-only Artifact。
- Validation 必须读取 selected Trial Evaluation 钉住的精确 Train M14 Bundle，并要求 Train PerformanceDaily 日期集合与冻结 `train_trade_dates` 完全相等；禁止用当前最新 Artifact 替换。
- Window Validation 保存结构化 `walk_forward_window_validation_identity_v1`、Train/OOS 日期 hash 和精确 owner UUID；0044 复合外键与 append-only trigger 是数据库强制门槛。
- 稳定性必须同时保存完整参数 hash 的相邻切换和六个参数各自的 canonical value 相邻切换。Warning 仅描述研究证据质量。
- Study stop gate 持久化后，QUEUED Validation Job 转为 CANCELLED，RUNNING Job 协作取消；终态锁序固定为 Study advisory/row → Validation identity advisory → Job row，取消或丢权不得落 SUCCESS Artifact。
- Readiness 的缺失诊断必须包含 code/window/scope/stage/action；identity drift 使用 fail-closed source error 且不得建议自动补算。API 根路径固定为 `/api/v1/portfolio/walk-forwards`。

## Milestone 15.3.2 Validation Identity 与历史升级规则

- Validation Policy 必须从完整 Walk-forward 运行配置中独立生成 canonical snapshot 和 SHA-256。`walk_forward_config_hash` 只作为编排配置审计元数据；Validation 结果去重不得受 `max_actions_per_advance` 等非计算设置影响。
- 当前结果身份固定为 `(study_id, walk_forward_version, policy_identity_version, validation_policy_hash, source_hash)`。相同 source+policy 必须复用同一 Artifact；Policy 改变必须形成新 Artifact。
- 0045 前的 Validation Artifact 必须标记为 `legacy_v0` 并保持只读，禁止重写为 `policy_v1` 或与当前结果合并。新写入身份为 `policy_v1`。
- Validation Job 从 QUEUED 到终态必须冻结并核对 Policy version/snapshot/hash 与 source hash。仅运行配置变化允许继续；Policy 变化必须以 `WALK_FORWARD_VALIDATION_POLICY_CHANGED` 拒绝。
- Readiness 必须只读遍历全部窗口，稳定返回所有可安全识别的 blocker；Study 优先，其后按 window、TRAIN→OOS、固定 stage 排序。不可恢复的血缘或日期错误只能提示 `NO_AUTOMATIC_REPAIR`。
- 0045 升级必须先做冲突预检并保持事务原子性。存在独立 policy/config hash 的当前 Artifact 时必须拒绝降级，禁止通过修改 append-only 历史数据强行回退。
## Milestone 16.1 Read-only Agent 规则

- M16.1 的三个接口固定为确定性只读工具语义，并在默认配置
  `tools_only + llm_enabled=false` 下不依赖真实 LLM。M16.2 的可选 Chat 不得改变这些接口，
  也不得写策略参数或触发任何数据、回测和研究计算。
- 默认 Registry 必须显式发布九个 V1 工具，包含窗口级 `walk_forward.window_lineage`；目录数量从实际 Registry 计算。Registry 禁止反射注册、动态 import、任意 SQL/HTTP/Python/Shell/文件路径参数和未声明工具。
- Agent 只可经 DTO 读取 L1/L2/L3 已持久化结果，禁止把 ORM、Session 或 Provider 对象返回给调用方；所有输入模型必须 `extra=forbid`。
- 市场、行业、题材、机会必须使用当前身份过滤；历史题材必须使用已持久化 PIT snapshot identity，禁止用当前成员覆盖历史。
- M14/M15 报告证据必须使用已存 UUID、version、config hash、source hash；同一 Run 多报告时不得暗取 latest。
- Agent API 复用现有认证。当前系统没有角色/租户模型，只能表述为单租户管理员访问，不得宣称多租户 RBAC。
- Agent 数据库会话必须只读、设置查询超时并 rollback；任何 Agent 调用不得新增 JobRun 或改变业务表行/hash。
- 缺失值不得按 0 解释；使用 `null` 与 `DATA_UNAVAILABLE`/readiness。单次输出不得超过 64 KiB，条数服从各工具硬上限。
- 日志只允许 request ID、用户哈希、tool/version、耗时、状态、记录数和证据数；禁止记录 Cookie、Token、完整输入、Prompt 或结果正文。

## Milestone 16.1.1 Agent Reliability Closeout 规则

- 工具 `timeout_seconds` 是同步 handler 返回后的端到端软预算与观测指标，不是抢占式中止；单 SQL 硬超时由 PostgreSQL `statement_timeout` 提供，部署层 HTTP 超时仍不可省略。不得用超时线程遗留 Session。
- `max_records` 只约束顶层 `records`。Coverage dataset、Evidence、Warnings 和最终序列化字节必须分别有显式上限；结构数量超限使用 `RESOURCE_LIMIT_EXCEEDED`，64 KiB 字节超限使用 `OUTPUT_LIMIT_EXCEEDED`，禁止静默截断后仍声称统计完整。
- 新证据固定为 `evidence_version=v2`，`source_record_id` 只负责业务定位，`evidence_id` 必须绑定源身份、真实运行/报告身份、质量限制和确定性内容哈希。请求 ID、当前时间不得进入 Evidence ID；历史 Evidence 不回写。
- `performance.summary` 不得选择 latest 解决歧义。必须用公共只读 M14 Bundle validator 核对 owner、状态、日期和版本/配置/来源身份；Period 在概览中可缺失但必须 warning，存在时必须通过同 Bundle 校验。
- Registry 安全性由显式 Spec allowlist、唯一合法名称、合法版本/layer、只读属性及正向预算保证，不得仅以固定数量替代约束。默认构建必须精确返回当前发布的九个工具。
- 所有成功、输入校验失败、业务错误、SQL 超时和未知异常都必须记录结构化耗时审计及安全错误码；日志不得包含完整输入、SQL、DSN、Cookie、Token 或结果正文。

## Milestone 16.2 Evidence-backed Chat 规则

- Chat Runtime 默认关闭；无模型 Key 时应用和 M16.1 工具接口必须正常启动。启用时优先从
  `LLM_API_KEY` 读取密钥，未设置时兼容 `api_key_env` 指定的环境变量；YAML、日志、数据库和
  响应均不得保存或回显密钥。有效地址、模型与鉴权方式可由环境覆盖，但只能使用受控的
  `bearer` 或 `raw` Authorization 格式，不改变只读工具和 Evidence 约束。
- 模型只允许调用 Registry 中 enabled 且 `read_only=true` 的工具。Schema 必须来自严格
  Pydantic 输入模型；未知/禁用工具、无效参数、重复 call ID 和越权请求一律 fail closed。
- 每次实际工具调用必须使用单独的 Agent `READ ONLY` Session 并 rollback；聊天写事务必须短，
  不得跨 Provider 网络等待，也不得与工具 Session 共用。
- 编排必须限制 Provider 请求超时、全流程单调时钟 Deadline、工具轮数、单轮/总调用数、上下文、
  用户输入、答案字符数和输出 token。同轮相同请求只执行一次，但每个 call ID 都要得到响应与审计。
- 最终模型输出必须是结构化草稿。正式引用只能来自当前轮真实工具输出中的 Evidence ID，且
  `quality_status=ERROR` 不得引用；marker 由服务端分配，证据不足返回
  `INSUFFICIENT_EVIDENCE`。日期、身份、readiness 与历史/OOS 口径冲突必须产生 warning。
- 会话必须按 `owner_user_id` 隔离，跨用户访问统一不可见。同一会话最多一个 RUNNING turn；
  `(session_id, request_id)` 是幂等键。只保存消息、状态、usage、参数哈希、Evidence ID 和安全错误码，
  不保存原始大型工具结果。
- Provider 错误只返回安全本地错误码；禁止输出远端响应体、完整 URL、堆栈、数据库 DSN、Cookie、
  用户完整标识或工具正文。审计必须保留 trace/request、耗时、调用状态、错误码和 token usage。
- `0046_m16_2_agent_chat` 存在历史时拒绝 downgrade；`0047_m16_2_constraint_names` 只能幂等
  规范约束名称，不得改写数据。配置关闭是首选运行时回滚；任何导出、删除历史和 schema 降级
  都是需要单独批准的破坏性运维操作。
- M16.2 不包含流式输出、租户 RBAC、自动保留策略、外部网页检索、自主 Job、策略修改、交易或 Broker。

## Milestone 16.2.1 Reliability & Evidence Integrity 规则

- 单轮总预算从进入 `AgentChatApplication` 即开始，覆盖上下文、Provider、多轮工具、缓存、审计、
  Evidence 编译及终态持久化。每次工具调用收到剩余秒数，工具软预算和 PostgreSQL
  `statement_timeout` 均不得超过剩余预算；统一错误码为 `TOTAL_DEADLINE_EXCEEDED`、
  `TOOL_TIMEOUT`、`STATEMENT_TIMEOUT`。同步 Python handler 仍只能在返回后拒绝超时结果，
  不得声称具备抢占式硬取消能力；SQL 超时由 PostgreSQL 硬取消。
- 模型草稿可兼容缺省 `claims` 字段，但任何可验证事实必须使用结构化 Claim。FACT/COMPARISON
  必须把 Evidence ID、受控 `records` 路径、值、单位、交易日和实体绑定到同一轮真实工具记录；
  Decimal 按确定性规则比较，百分数只允许显式的小数到百分比换算。错误值、实体、日期、单位、
  路径或 Evidence 一律拒绝，服务端只用验证后的事实重建对外文本，不能复用模型中的未验证数字。
- INFERENCE 必须绑定证据并标记 WARNING；无 Claims 的旧草稿和不完整定量 Claim 降级为
  `INSUFFICIENT_EVIDENCE`。单轮最多 16 Claims，每 Claim 最多 8 个 Evidence ID、12 个结构化事实；
  这些限制与原有 token、字符、字节、轮数及调用数限制同时生效。
- 比较许可由后端 `EvidenceComparisonPolicy` 决定。同日排名要求相同日期和完整计算身份；同实体跨日
  允许但必须逐事实列日期并提示上下文；独立回测要求可审计的 run/config/calc/source 身份；
  TRAIN 与 OOS 不得混称。不可比返回 `COMPARISON_INCOMPATIBLE`，需要解释时添加
  `COMPARISON_REQUIRES_CONTEXT:*`，Provider 无权放宽规则。
- 新 Turn 将规范化内容、chat ID、owner ID 和契约版本生成无盐 SHA-256
  `request_content_hash`。规范化固定为 Unicode NFKC、统一 LF、移除行尾空白且不移除语义行；
  同 request ID 仅在 hash 相同且 COMPLETED 时重放，不同 hash 或旧 NULL hash 返回
  `IDEMPOTENCY_CONFLICT`。RUNNING/FAILED 继续使用受控冲突，不新增消息、工具调用或账单。
- `0048_m16_2_1_request_hash` 只新增可空 hash 与格式约束，历史行保持 NULL；
  `0049_m16_2_1_hash_name` 仅幂等规范预发布环境的约束名称。回滚不得删除消息或证据；配置关闭仍是
  首选运行时回滚。八个 M16.1 工具、Session Cookie 鉴权、owner 隔离和只读数据库边界保持不变。

## Milestone 16.2.2 Research Integrity 规则

- TRAIN/OOS 比较只能依据已持久化的 Study → Window → Train Experiment → Selected Trial
  → Train Run 与同一 Window Validation 的 OOS Run 强关联。模型自报的 Study、Window、Run
  或 sample role 均不是可信归属；Study 级 `walk_forward.summary` 不得冒充单窗 OOS。
- 独立回测比较必须解析完整 M14 Performance/Risk/Trade/Period bundle 及 Run 快照，由服务端
  输出 `COMPARABLE` / `CONTEXT_REQUIRED` / `INCOMPATIBLE`。未知身份、不完整 bundle 或关键
  统计口径冲突不得默认可比。
- 日期/样本、benchmark、初始资金、执行与会计快照差异必须显式给出原因码；频率、
  币种、关键版本或超额收益所依赖的 benchmark 冲突必须拒绝定量优劣结论。
- 新式 INFERENCE 必须引用已验证的非推断 Claim，且只能使用后端枚举的 hypothesis、
  uncertainties 和 limitations。用户可见文本由服务端模板生成，不得带入模型新增的
  数字、日期、排名或确定因果。被拒绝的比较/推断不得覆盖同轮已验证事实。
- `lineage_decision`、`comparison_state`、`reason_codes`、`verified_fact_refs`、策略版本与
  Evidence v2 身份保存在既有 assistant message JSON 元数据。本阶段不新增迁移；历史会话和
  旧 INFERENCE 固定安全声明保持可读。

## Milestone 16.3 智能研究工作台规则

- `walk_forward.window_lineage` 只能按明确 Study、Validation 和可选 Window 读取已持久化 M15/M14 关系；必须校验 Window、Selected Trial、Evaluation、Train/OOS Run 与完整报告 Bundle，禁止把 Study 聚合 OOS 当作单窗口事实。
- 回答状态固定为 `COMPLETED`、`PARTIAL_VERIFIED`、`INSUFFICIENT_EVIDENCE`。只有已验证 Claim 可以进入正式文本；被拒绝 Claim 只能保存和返回 ID、类型、原因码、比较状态及策略版本，不得回显其原始文本或数值。
- 旧会话在读取时映射到新三态并脱敏，不改写历史消息 JSONB。本阶段没有数据库结构变化，不新增 Alembic 迁移。
- 前端上下文入口只提供显式选择器，不是 Evidence。事实仍必须经认证 API、只读工具、Evidence v2 与服务端字段校验；前端不得自行提升比较状态或绘制不兼容结果排名。
- 智能研究工作台复用 Session Cookie、owner 隔离和现有 API 客户端。默认 `llm_enabled=false`，关闭时只允许查看历史并明确显示配置状态，不自动启用模型。

## Milestone 16.3.1 工作台可靠性规则

- 一次用户提交只分配一个 request_id。网络结果未知时先读取受 owner 鉴权保护的 Turn 状态；只有服务端尚未发现该请求才允许沿用原 ID 和原内容重发。明确业务拒绝不得自动重放，FAILED 只能由用户显式作为新请求提交。
- 消息查询保留旧升序 offset/limit 契约；工作台显式使用 latest=true 读取最新 50 条，再通过 before_sequence 向前分页。消息按 sequence_no 去重，前插保持视窗锚点，新回复只在底部时自动滚动。
- 浏览器只在按登录用户分区的 sessionStorage 保存 chatId/requestId/state/createdAt，最长 24 小时；不保存问题正文、Evidence、Token 或完整会话。RUNNING 状态可由会话查询中的 active_turn 恢复。
- 导航身份只能由已验证工具 Evidence 生成。窗口使用明确 Study/Validation/Window，回测使用明确 Run，股票与行业携带实体和交易日；目标不可定位必须明示，不自动切换到其他身份。
- 自动状态轮询每 2 秒一次，最多 12 次；后台标签页、离开工作台和组件卸载时停止。达到上限后提供人工刷新，不能将未知结果误显示为失败或完成。
- 本轮没有 Schema、Raw/Scheduler/Job 或研究计算契约变化；验收记录、API 兼容性和回滚说明见 `docs/M16_3_1_workbench_reliability.md`。

## Milestone 16.4 研究报告规则

- 报告只能从当前 owner 的 `COMPLETED` assistant message 生成，且至少保留一个引用已归档 Citation 的 verified Claim。USER、FAILED、未完成、跨 owner、无证据或 `INSUFFICIENT_EVIDENCE` 来源一律拒绝。
- 报告固定为 `CLAIM_SNAPSHOT_ONLY`。快照保存 verified Claims、脱敏 rejected Claims、实际被引用的 Citations、确定性章节/图表和来源契约；不保存原始工具 payload，因此必须明示 `SOURCE_PAYLOAD_NOT_ARCHIVED` 与 `REPLAY_UNAVAILABLE`，不得声称可重放原查询。
- `agent_research_report` 的快照、hash、来源、类型、标题、版本和身份创建后不可改写，仅 `archived_at` 可幂等更新。`agent_research_report_comparison` 全量冻结，不因当前数据库或策略变化重算。
- 同 owner 的 `request_id` 绑定规范化请求 hash；同请求返回同一对象，不同请求体返回 409。所有读取、导出、归档和比较均按 owner 过滤，跨 owner 统一 404。
- 比较状态固定为 `COMPARABLE`、`CONTEXT_REQUIRED`、`INCOMPATIBLE`。只有 `COMPARABLE` 可输出 Decimal 差值；其余状态只能并列冻结事实及原因码，不输出差值、排名或胜负结论。
- 图表只允许 `line`、`bar`、`table`，且只能来自快照中的 structured facts。当前聊天不归档完整日序列时不得伪造净值曲线，应使用表格/同日柱状图并提示 `SERIES_NOT_AVAILABLE`。
- 默认 `llm_enabled=false` 不影响报告列表、生成、导出、比较和归档；这些操作不调用模型、不运行工具、不触发数据、研究、回测或策略计算。详细边界与上线/回滚见 `docs/M16_4_research_report_closeout.md`。

## Milestone 16.4.1 报告比较与读取完整性规则

- 新比较政策为 `m16.4.1-report-comparison-v2`。指标身份来自受控完整字段路径、来源实体类别、实体、样本角色、单位和日期粒度；运行 UUID 属于来源，不作为跨运行配对的全等条件。逐事实 Citation 必须唯一绑定，冲突重复和未配对事实须显式保留诊断。
- `comparison_intent` 默认 `AUTO`；显式意图不能补充证据或放宽权限。同主体历史日期与 source/content hash 变化为上下文差异，不能静默忽略，也不能一律按配置冲突拒绝。跨实体缺少映射、独立回测缺完整 M14 Bundle、TRAIN/OOS 缺冻结 M15 Window lineage 均不输出差值。
- 全局状态和每对指标的 `pair_status` 同时为 `COMPARABLE` 才能输出 Decimal `right - left`。存在歧义、来源缺口、上下文差异或输出裁剪时关闭全部差值，不生成排名或赢家。
- 详情、导出、比较、归档与幂等复用必须重算原 canonical Hash，并核对元数据、Claims/Citations/SourceContract、左右报告与比较结果绑定。失败只读拒绝，使用安全 HTTP 409；列表允许轻量查询。
- 新快照在 JSON 内绑定 `source_contract_hash`，无需 Schema 迁移；旧快照无该摘要时只做可证明的结构一致性核验，不能宣称旧契约被 snapshot hash 覆盖。历史比较不改写，API 提供独立 `display_result/display_safety`，旧政策差值只保存在冻结审计结果中、不得作为新政策验证结果展示。
- 柱状图必须包含冻结的完整指标、同日、同角色、实体类别与统一单位，并能逐点绑定 Claim/Citation。缺口退回表格；`CLAIM_SNAPSHOT_ONLY` 不绘制完整历史曲线。`0050` 与现有历史数据保持不变，部署/验证见 `docs/M16_4_1_report_comparison_integrity_closeout.md`。

## Milestone 16.5 Evidence Archive 规则（分阶段实施）

- 归档仅取启用后当次工具受控响应和 Evidence 生成时的真实内容投影。M16.4 历史消息/报告不回填、不改 Hash；不从当前业务表补历史洞。现有九工具契约及只读边界保持不变。
- 0051 三张归档表以 owner/chat/turn/audit 复合外键和 UPDATE 不可变 Trigger 保护；父对象删除受 RESTRICT 阻止。存在归档时拒绝 downgrade，不添加隐式 TTL 或普通删除 API。
- Evidence v2 原 canonical/content/identity 算法保持原样；内部投影不进入模型或公开工具响应。完整性、冻结事实复核、M14/M15 口径复核和算法重跑必须分别标识，SHA 只证明一致性，不提供防数据库管理员篡改保证。
- 启用后的新 Turn 以同一事务写 Archive/Binding/Manifest、Assistant 和 COMPLETED。失败回滚后保存 FAILED；同 request_id 幂等复用已提交结果，缓存保留 origin 审计。提交前受原 Deadline 与写 SQL 超时约束；已提交结果不能因网络响应丢失而被重写为失败。

## A4236 能力诊断离线边界

- af08f872后仅新精确overlay、Mock合同、默认拒绝接口、测试及文档；既有生产SQL、模型、工作流、依赖和历史协议/授权记录不改。
- Git/工件哈希仅证明字节绑定，不是审批签名。没有独立issuer/持久消费/受信harness时状态PARTIAL/BLOCKED，真实G1硬拒绝，不以Fake替代现实信任链。
- SQL16条含投影的100ms/2s/8行预算只是未批准G1草案；不等于16预热。G2有效总8，G3真实128点未授权；cached结构、CPU映射、维护缺口不得转成稳态/生产/容量/因果PASS。
- 资源生命周期和清理审计必须精确归属；离线工件首错sticky、cleanup单列、owner-only且manifest最后发布，失败marker不能被当作完整证据。详见docs/acceptance/a4236_closeout.md。

## A42361 真实适配器整改边界

- 仅新命名空间/独立infra源、测试与文档；第三精确overlay维持旧manifest/历史树，旧source_guard一函数按用户明确例外逐层兼容，不削弱其他308断言。
- 本轮未形成完整可部署服务端链，状态PARTIAL_OFFLINE_TESTED/BLOCKED；客户端接口/真实密码学/Mock不能代替持久、独立身份、OS终止或absent实证。
- 没有G1运行授权，不读业务.env/库，不启动新PG/容器/云；G2总8/G3未授权，生产/性能/容量/因果资格全部false。见docs/acceptance/a42361_unresolved_methods.md。

### A42361 2026-10-26续作边界

- B接收器仅受控监听FD、固定SO_PEERCRED ACL；消费/日志确认必须commit后新连接重验控制实例读取，禁止自RPC回调与未知提交重试。
- probe预连接lease不可自报backend_start；连接后独立owner session回执交叉绑定租约/进程/实例/角色，失败前不发送探针SQL。
- 没有扩大原16探针SQL/8初始化SQL或其他预算；不能以owner自身pg_settings或角色默认值冒称probe实际会话GUC。
- 仍PARTIAL/BLOCKED：owner/E/partial-create回收/独立launcher与写盘监督等未齐，无实机/部署授权；不能由本轮代码或CI升级资格。

### A42362 精确叠层、方法阻断和非资格回执

- 新层以 b32b927 为基线精确固定48路径，历史三份manifest不改；保留旧完整HEAD/NUL/中文/
  assume-unchanged/no-follow/竞态检查，不以目录前缀放行。authority文档只追加。
- 持久消费同时保存完整已验签payload；资源预约/动作必须有B提交后新连接回执，UNKNOWN不退款/
  不重建。C自身成功或相似命名前缀不授权删除，E无原始独立观察不得ABSENT。
- 子进程被reap不等于整个执行域终止。无不可逃逸scope、独立UID和fd隔离证明时保持
  TERMINATION_NOT_PROVEN；首错与清理错误独立，阻塞IO测试不代表实际G1硬终止已验证。
- 目标会话GUC目前只能标CONFIGURED_NOT_INDEPENDENTLY_OBSERVED，方法为
  METHOD_BLOCKED_NEEDS_PROTOCOL_DECISION；旧worker/创建入口在连接/资源前拒绝，不追加SQL。
- 整体PARTIAL_OFFLINE_TESTED：真实Owner后端、C/E/D接线、E持久审计、完整launcher/cgroup/
  工件监督和安装manager尚缺，不得标SOURCE_CLOSED或CODE_READY。详见a42362_closeout.md。
- 普通CI和受控本地进程/UnixIPC只证明代码/故障合同。G1物理NOT_RUN、G2总8待决、G3未授权；
  生产/性能/容量/因果资格恒false。本轮不触及业务.env/库、PG/Podman/云/服务安装或手动dispatch。

### A42363 收尾源码与证据分级边界

- 新增第五精确叠层；旧四份 manifest、历史协议、probe SQL、生产源码和 CI 工作流不变。
- v1 UID 兼容保留；新 v2 Worker 必须与七域 UID 分离。新 RPC 方法按显式矩阵和 OS peer ACL 校验。
- UNKNOWN 后恢复必须保留此前 OBSERVED_CREATED 身份，禁止用最新同名 inspect 替代历史身份。
- 独立 E 与 D 原始证据缺失、事务结果未知、工件未完成均不得升级物理成功。
- A42363 仍限 L0/L1；方法审批、源码缺口、安装配置与物理能力分别报告，见 a42363_closeout.md。
- G1/L2 NOT_RUN_NOT_AUTHORIZED、SQL0、G2有效总8 PENDING、G3未授权及生产等资格false不变。

### A42363 集中整改不变量

- 新第六叠层精确登记修改并逐层核验旧五份 manifest/历史 blob；旧模板/授权不重写。
- FixtureIdentity 从已消费 Scope 与独立安装规范派生；动态数据库/角色/Socket/资源身份不混用。
- CREATED 不代表 RUNNING/READY；初始化建库、角色认证及镜像 bootstrap 不得隐藏在预算外。
  当前至少9>8条 SQL、初始化命令预算不足时，在凭据/连接/资源前拒绝，不放宽标准。
- Volume inspect 的 ID/StorageID 不证明 rm 的不可变目标语义；未证明隔离排他回收时，保持
  SAFE_DELETE_UNPROVEN/隔离，禁止按名称或前缀删除。UNKNOWN 不重复副作用、不退款。
- E 在两轮及结束时复核独立账本/销毁回执；D 最终 TERMINATED 必须在工件发布确认后提交。
  Guardian 必须先 arm，所有运行时命令须约束完整后代；普通文件和进程组不是内核证明。
- 整体 ENGINEERING_BLOCKED，源码工程/协议/平台缺口分别列举；G1 SQL0、G2总8待决、
  G3未授权、全部生产/性能/容量/归因资格 false，详见 a42363_complete_closeout.md。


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

A42365 仅为 G1 工程增量，PARTIAL_ENGINEERING_BLOCKED。业务源码及历史九个 manifest 保持冻结；新第十层精确 overlay 独立。D1/D2/D3 和 G1_L2_EXECUTION 均未签，实际 G1 SQL/Podman/initdb/服务安装=0；G2总预热8 pending，G3未授权；BIZ性能验收仍开放。

集中材料：[A42365 closeout](docs/acceptance/a42365_closeout.md)。

## A42366 发布与运行安全边界（2026-10-28）

新精确 overlay 保留十份历史 manifest、所有原测试、工作流、预算和探针原字节。
最终发布必须核对原四资源×两轮、逐条 ABSENT、fresh B/C、root 终止及独立 Reviewer；
永久批准/意图/PUBLISHED 必须先于 marker 删除，FINALIZED 在目录 fsync 后提交，
不得声称 SQLite 与文件系统单事务。UNKNOWN 不重放、不退款、不按同名接管。
新增 v5 FD 域接收器不是物理授权。独立 Reviewer/native census/内核排他/root 与只读挂载
源码仍未闭环，SOURCE_PARTIAL_ENGINEERING_BLOCKED；G1 实际 SQL/Podman/initdb/cgroup/mount
均为 0，旧预算 8/12/2s、预热总 8、G3 未授权与 BIZ PERFORMANCE_OPEN 不变。
详见 [A42366 能力矩阵](docs/acceptance/a42366_capability_matrix.md)。

## BIZ-POLICY-01 计算身份与 Git 溯源分离（2026-10-28）

本轮以 2779a2a7a7120c86f67b4991bce196c652b5ebb0 为基线，仅修业务补算身份误判。
计算内容摘要、三项优化开关、schema、根/子 Job 和范围仍需严格匹配；Git HEAD/工作树
仅作审计，不参与内容等价判断。旧任务及常驻 Worker 的冻结源码/Git 快照不得重新贴标，
当前观测独立记录。缺失/错误身份、真实业务字节变化和开关漂移继续失败关闭。
原因仅使用安全枚举与摘要，保留主错误码；失败元数据须受原 owner/token CAS 和 SQL 合并保护。
不热更新 Worker、不连接云库、不重拉 TuShare、不修改金融、A/B、DDL、默认开关或 G1 门禁。
现场具体 H1/H2 原因仍未证实；本轮源修复和隔离回归不能标 BUSINESS_POLICY_CONFIRMED，
性能仍 PERFORMANCE_OPEN。验收见 docs/acceptance/BIZ_POLICY_01_closeout.md。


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
规则、实证和剩余缺口见 [revision交付](docs/acceptance/WORKER_02_revision_closeout.md)。


## WORKER-02-R2：迟到观察与恢复竞态（2026-10-29）

lease时间不回退，健康快照按规范UTC观测顺序CAS写入；迟到线程不能覆盖终态或最终
UNCONFIRMED，终态诊断须匹配实际任务状态。recent快照复制，缺失指标仍NOT_INSTRUMENTED。
三个真实队列根任务OFF/ON合成小输入验证财务发布等价并记录成本，默认开关不变。
内部恢复锁定root/账本并提交前再次核验authority；未知ACK仅新连接只读核对，不重放。
生产authority未安装、合同未独立签署、Linux全量及百万行矩阵仍阻断，现场未授权未复测。
不合并/部署，不改金融公式、生产A/B SQL、schema或历史合同。详见[R2交付](docs/acceptance/worker02_r2/closeout.md)。

## WORKER-02-R4：恢复收据一致性边界

重复调用和丢失 ACK 的只读复核必须执行同一完整收据判定，不能仅凭旧审批 ID 或 FAILED/ABORTED 两个状态确认成功。
根/账本 token、owner、审计执行指纹及原终态转换必须匹配；发布开始/完成证据或活跃子任务存在时保持未确认。
合法重复调用只读回执，不重新执行中止、不追加审计、不重新消费 authority；未知提交不自动重放。
上述判定不是全主机退出或独立生产授权证明。旧合同、负例、金融/Raw/发布 SQL/默认开关保持原样。
无独立签署不激活新合同，不将普通 CI 或小样本结果当容量准入。R4 仅推送现有特性分支，PR 保持 Draft；
合并/部署仍未授权，详见 docs/acceptance/worker02_r4/merge_readiness.md。

## WORKER-02-R5：证据与准入边界

R5 仅增加显式启用的测试诊断与平台预检，不改业务后端、冻结合同、原测试、工作流或默认开关。
诊断结果不得把未知值写成零、改写原失败，或用 standalone PASS 关闭 full-context 未归因项。
合同迁移保持 activation_allowed=false，独立签署、最终树身份及审批缺失时必须 BLOCKED；不得扩大旧路径集合。
不具备 pidfd 的平台不能证明独立进程安全验收；小型合成回归不能替代 1,443,097 行三轮容量。
原合并/发布门槛不降级，现场仍 FIELD_NOT_RETESTED，无自动合并、删分支、部署或下一阶段授权。
详见 [R5 合并结论](docs/acceptance/worker02_r5/merge_readiness.md)。
