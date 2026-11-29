# A股机会发现与趋势研究系统 PRD

<a id="prd-current-scope"></a>

## 当前范围澄清（2026-11-29，原V1.0需求及历史验收保留）

本次只校正现时导航，不改变S0–S6、权重/阈值、收益、PIT、版本或验收目标。
用户可见名称“空间”；长期能力和已有模块分级见[章程建议](../PROJECT_CHARTER.md#charter-reviewed-proposal)、
[路线图建议](../PROJECT_ROADMAP.md#roadmap-reviewed-proposal)，实际执行见[当前状态](../PROJECT_STATUS.md#gp-g03-closeout-current)。

- 数据基线已为PostgreSQL17；原第21节及早期进度中的PostgreSQL16仅为旧设计语境。
  当前单管理员鉴权、会话、强首次改密和生产安全Cookie已有实现，原“未来增加认证”不表示当前无认证。
- 数据接入/历史质量、派生因子/机会、Research收益、Backtest/Portfolio会计、Experiment/Walk-forward、
  PAPER及只读Agent分别通过既有身份和任务入口协作；不增加实盘或自主写入需求。
  M16.5/M16.6与M17的明确历史验收按其原提交/closeout成立，默认关闭与现场启用边界仍有效。
- Raw拉取不等于计算，API/数据CLI只入队。禁用的单表派生写入命令由显式完整recalculate入口接续，
  不静默扩大用户请求。缺失/质量错误不得当0或成功；取消、失败回滚、未知执行状态保护保持。
- 单次JSON序列化及候选复合主键等值JOIN仅改变内部成本；B遮蔽A、首次原像、tombstone、结果类型、
  原子发布和错误语义不变，不引入新表或策略。当前正确性通过不代表因子整链性能收益验收。
- 原第18.1节工程体验目标与既有正式百万行/1、3、12月三轮≥30%合同分开验收，仍PERFORMANCE_OPEN。
  历史全量归档及Native基础设施开发已停止，不影响产品中既有不可变研究证据功能。
  本轮GP-G03-CLOSEOUT；下一BIZ-PERF-FACTOR-01暂停，不能据此自动开发或实验。

以下原需求、历史实现和验收数字保留各自日期/版本；真实业务库覆盖、生产启用和策略盈利能力未在本轮验收。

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

## CI-OPT-01 工程反馈范围（2026-11-03）

文档反馈与完整工程回归分层：显式非契约说明块可快速验证，其余高风险及未知变更保守完整回归。
保留全部原测试和 70% 覆盖率门槛；文档、工程、性能、容量和生产资格分别判断。
本任务不改变股票功能、业务公式或诊断主线的 PARTIAL；专项实验继续独立授权。

## BIZ-PERF-03-A-R1 受限诊断整改（2026-11-03）

负责人已批准预注册方案。仅修复诊断事件安装/清理、根上下文归属与失败 FETCH 未知行数，
保留默认关闭及原业务、SQL、事务、身份和发布语义。有界定位 OFF 出现原生崩溃、ON 成功，
原因未定，三对开销与完整验收未完成，继续 PARTIAL，不声明提速或进入后续阶段。
实现、回归与停止证据见 [R1 交付](acceptance/BIZ_PERF_03_A_R1_closeout.md)。

## BIZ-PERF-03-A 任务性能可观察性（2026-11-02）

仅增加默认关闭的 Worker 本地诊断与离线报告命令，不新增页面或改变计算任务功能。
报告应区分阶段、SQL、FETCH、CPU 与未知时间，未采集字段和未覆盖阶段明确标记。
本阶段开销及完整回归未收口，不能宣称性能已改善；详见 acceptance/BIZ_PERF_03_A_closeout.md。

## BIZ-PERF-02 验收范围（2026-11-02）

只优化既有补算的派生质量写入往返，不新增产品入口、因子或策略。金融输出、排序、身份、
ID、首次原像和发布内容必须逐项等价，失败、取消、未知提交和重复任务保护不能弱化。
先保存真实计时计划与单行调用证据，再对唯一热点做最小合并；三轮交替无稳定收益则撤回。
实测质量阶段中位数改善约 42%～46%，但 1 月整链回退 5.34% 超过登记的 5% 上限，
业务优化已撤回。九对输出全等仅证明本次小样本正确性，不构成性能验收通过。
小样本与完整工程 CI 分别报告；正式百万行 1/3/12 月矩阵未完成时保持 PERFORMANCE_OPEN。
PR #1 已合并且仅在 master 开发；本任务不授权云端、生产服务、恢复、部署或数据库结构操作。

## 日常开发与历史验收分离（2026-10-30）

本轮负责人授权仅调整源码合同治理，不新增股票功能或改变金融口径。日常 CI 可验证当前
合法开发源码，不再因不同于历史 A4/G1 文件集合而拒绝。历史原件和正反安全用例保留，
历史性能仅对应其原提交，不能替代当前源码的性能/容量验证。
当前静态验证、历史正反例通过、业务正确性、平台能力、真实容量及生产恢复授权必须分别报告。
历史合同不得授权当前源码执行高风险操作；普通 CI 通过不提供生产读取、恢复、发布或合并许可。
PR #1 已经项目负责人批准合并；旧阶段的待审阅/禁止适配描述保留其历史语境，
本轮治理范围以本节新授权为准；其金融和高风险安全边界仍有效。

## BIZ-PERF-01 补算性能验收范围

只优化现有数据补算，不增加产品入口、不改变选股公式、资格、日期覆盖或历史血缘。
验收包含相邻月输入重用、Raw 预检查询下降、金融字段/dtype 全等、失败与取消不污染已发布结果。
最终容量门槛仍为同 PG17/同输入/同资源的 1、3、12 月整链交错对照、旧新各至少三轮、
超百万行情和整体中位数至少降低 30%，实际任务 SUCCESS 与根 PUBLISHED。
小规模合成验证不能替代该门槛，更不能推定真实云端已解决；未满足保持 `PERFORMANCE_OPEN`。
新开关默认关闭。用户暂不授权适配旧 G1 冻结合同，其回归失败应原样披露，不得删改合同冒充通过。

## A42351 证据可信性整改，不扩展产品

无产品、UI、接口、股票策略或计算变动。旧 Reviewer 拒绝矛盾终态，不因 SIMULATED_REJECT 就认为输入合法；
合法未完成快照仍保留。精确冻结叠层与离线 G1 前置设计仅属代码合同，不是性能、容量或生产资格。
G1 实机未运行，G2 未批准/有效8次，G3 未授权；C1 因果/P95/L2 仍 INSUFFICIENT_EVIDENCE。
本轮交付、原始 RED 与独立状态见 acceptance/a42351_closeout.md；不覆盖下方历史结论。

## A4235 能力准备，不改变产品

无业务、UI、接口、策略、金融或读取路径变更。仅验证离线检测器合同；不执行新实机能力探针。
模拟通过、旧微型观察、CI成功三者都不能提供性能/归因/容量/生产准入。C1历史结论仍证据不足。
用户尚未裁决A/B/C预热协议，旧8次继续有效；真实128点未授权。能力矩阵/交付见acceptance/a4235_closeout.md。

## A42342 模拟审查防误用

无产品、业务、页面或接口变更。未完成模拟证据必须保持真实的失败前缀与清理状态；不能把矛盾工件当合法失败。
模拟 CLI 接受/拒绝都非零，工具合同可验收但不提供真实校准或发布资格。总 8 次条件与待批 v3 不变。
本轮不批准 prepared 稳态、Observer 开销、C1 修复、P95/L2 或生产；见 acceptance/a42342_remediation_closeout.md。

## A42341 校准模拟工具链（非性能验收）

无用户功能、股票/交易/回测、SQL或指标变化。保持旧8次有效约束，新增至少16次的v3修订提案但不启用。
模拟合同覆盖固定128点、同缓存键、CPU/RSS/GC/计划/后台活动及失败工件；模拟接受不证明真实环境或因果。
第一关为协议预算裁决，第二关为具体真实实验单独批准；当前两关均未通过，所有准入false。
真实prepared/计划和backend CPU缺证不能靠模拟数字补齐，继续BLOCKED_NEEDS_USER_PROTOCOL_DECISION。
范围与AT验收见acceptance/a42341_closeout.md，原A4231/A4232证据不足与生产冻结不变。

## A4234 校准准备（能力阻塞，非性能验收）

无产品、策略、计算或交易功能变更。A4233.1代码同SHA验收已复核，性能授权仍无。
用户确认全批8次预热；在四独立进程和现有driver阈值下不足以建立全部C0/C1 prepared条件，
本轮BLOCKED_NEEDS_SPEC_OR_CAPABILITY并停止后续校准实现，不靠增加预热或放宽门槛达成ready。
只交付候选协议、离线定义及拒绝入口和低成本测试；W03–W05未完成，128点校准未执行。
历史因果仍INSUFFICIENT_EVIDENCE；见acceptance/a4234_calibration_readiness.md与a4233_1_final_review.md。

## A4233.1 验收可靠性整改

本轮无产品功能变更。修复隔离测试连接身份不一致及observer异常停止/失败工件可靠性；
既有Archive不可变、非空拒绝降级及所有金融口径保持原样。
只有最终同一SHA主CI与A4233合同/Ruff实际成功才能通过本轮整改，不以历史专项成功替代。
无新性能实验或生产授权，A4231/A4232因果证据不足结论继续保留；见acceptance/a4233_1_ci_remediation.md。

## A4-2.3.3 诊断准备

仅建设隔离后台活动可见性：PID与进程起点、目标关系、进度与观测窗口，不改变产品功能。
微型合同通过不代表 C1 尾延迟解决；空进度不证明维护不存在，时间重合不证明唯一修复。
旧 A4232 INSUFFICIENT_EVIDENCE 保留；开销校准、归因、正式 L2和生产仍未授权。
协议仅DRAFT，范围与实证见 acceptance/v14_a4_2_3_3_closeout.md。

## A4-CI-1.1 CI 结果分层

普通提交与手动 CI none 的基础检查可独立判定，不因未请求昂贵实验而执行正式性能 Gate。
对应已确认手动请求才执行正式 Gate，缺失/错误证据仍必须拒绝；基础 CI 绿色、实验 skipped
均不是性能或容量认证，也不授权生产发布。产品功能和股票口径不变，不运行新性能实验。
事件矩阵与验收见 acceptance/a4_ci_workflow_governance.md。

## A4-CI-1.0 自动检查与诊断授权

本轮没有产品功能变化。普通提交运行必要安全/合同检查，不隐式消费性能实验资源；
大规模诊断必须人工确认目标 SHA/原因/冻结协议并通过管理员配置的审批保护。
手动诊断许可不等于性能、容量或生产许可；1.1 已确认正式请求缺完整证据时 Gate 继续拒绝，
普通事件不请求正式认证。
原股票/策略/财务口径、页面和历史实验结论不变；治理验收见 acceptance/a4_ci_workflow_governance.md。

## A4-2.3.2 统计稳定性诊断

仅复核隔离实验可比性与C1尾延迟机制，不改任何产品功能、策略/财务或生产SQL。
一次预注册analyzed稳态诊断与历史结果、正式性能/容量准入分离；无唯一修复候选必须STOP/OPEN。
协议见acceptance/v14_a4_2_3_2_protocol.md，P2/P3未授权。
实际只采集64/128，后台维护守卫触发后停止；无唯一修复候选，完整稳态/性能仍OPEN。
不以部分反事实或微型PG17测试表示C1尾延迟已修复，见acceptance/v14_a4_2_3_2_closeout.md。

## A4-2.3.1 因果诊断范围

只在隔离合成PG17验证尾延迟假设，完整保留异常与原性能门槛；不改变产品功能或业务流程。
一次受控诊断与未来正式性能/容量验收分离。无因果机制则如实不足，不以采集完成表示生产提速。
P2/P3默认未授权，不进入A4-3或历史复用；协议见acceptance/v14_a4_2_3_1_attribution_protocol.md。
本轮128样本结论INSUFFICIENT_EVIDENCE，无唯一修复候选；性能与正式容量仍OPEN，
不以观察器模式下C1未出现长GC宣称原尾延迟已解决，见acceptance/v14_a4_2_3_1_attribution_closeout.md。

## A4-2.3 尾延迟关闭前置

当前控制表P95失败保留，GC相关性不是生产修复证明。无明确因果修复候选时仅交付诊断，
生产C0不变，正式603040行L2不得启动。历史样本/小型安全回归不能解释为生产提速或正式发布成功。
当前状态PERFORMANCE_OPEN，P1/P2/P3 NOT_AUTHORIZED；详见acceptance/v14_a4_2_3_closeout.md。
产品功能、页面、公式、A/B安全与既有预算完全不变，不进入A4-3/B/C。

## L2 容量可诊断性

测试任务中断后应能从独立原子进度工件确认最后阶段、表、已处理行数和耗时；
处理行数不代表提交/发布成功。完整结果仍须正式 L2、真实回滚/读者检查及 exact-SHA 门禁验证。
本轮不改用户页面、生产任务、计算或发布语义，不以小规模诊断或进度完成替代容量验收。
历史阶段瓶颈已定位但 L2 内部根因仍待细分，见 [诊断报告](acceptance/v14_a4_2_1_l2_diagnosis.md)。

## V1.4 A4-2.2 候选查找专项

本轮只诊断 L2 候选查找与独立修复 npm audit 证据可靠性。先交付真实执行计划、
原始计时、资源与正确性对照，达到门槛才考虑最小生产查询变更。
原 L2 603040 行、原发布/取消/未知提交保护和校验标准不变；诊断 2000 键负载不作替代。
本轮验收 OPEN，实际基线与缺口见 `acceptance/v14_a4_2_2_lookup_closeout.md`。
依赖审计须区分完整风险清单与网络 INCOMPLETE；本地前端测试独立调度，
最终发布仍必须同时通过审计、Core、查找诊断和正式全部容量等级。
性能证据须覆盖候选缺失的首次写入批次；未达到既定门槛保持生产查询不变。
已识别范围负探测的 SQL 成本，仍需关闭快表客户端尾延迟问题；单表/整体 median 提速
不能代替 P95、资源和正确性。固定复核仍失败则交付诊断并保持 OPEN。

## V1.4 A4-2.1 验收流水线

P3 执行结果见 [报告](acceptance/v14_a4_2_1_closeout.md)：c4 全实验/Core/L1/L3 成功，L2 资源延期，整体 OPEN。
用户暂无独立 Runner，超预算保留 RESOURCE_DEFERRED，不降低规模或安全标准；追补 HEAD 仍需单独 exact-SHA 验收。
不向用户宣称生产提速；部分工件、旧 SHA 或较小规模不能替代尚未完成项。
仅修复实验与 CI 证据完整性，不增减产品功能。原规模、保护、容量、完整回归均不降低；
取消、旧 SHA、缺组不能放行。基础设施/正确性通过不等于生产读取性能通过，后续阶段仍需批准。
P1/P2 已实现；c4 的 1002 必需组齐全，但完整容量/发布验收仍 OPEN，见 [专项矩阵](acceptance/v14_a4_2_1_matrix.md)。

## V1.4 A4-2 研究边界

只交付隔离实验与 ADR，不改变页面、计算结果、生产开关或用户任务；不得将实验绿色表示为生产提速。
允许无安全赢家的完整实验结论；保护弱化或无法证明时不得批准 A4-3，历史复用仍未开启。
本轮安全实验拒绝 E1/E2 捷径，E3 保持 UNPROVEN；结果报告区分测试断言通过、完整规模测量、
最终提交 CI 和生产验收。未完成项保留 OPEN，不把 NO_SAFE_WINNER 宣传为超时已经解决。
详见 [A4-2 验收](acceptance/v14_a4_2_experiment_results.md)。
样本准备/核对失败与实际读取失败分开报告，没有完成测量就不能展示为优化成功。
单次读控制与连续月链成本分开；旧逐读最终复核收据不得静默解释为链尾一次复核的真实任务成本。

## V1.4 交易日与读取专项

A4-1 只交付性能定位证据：相同隔离样本、串行交替三轮、完整 FETCH/Golden、
保护分段和真实游标收据；不改变任何用户功能、数据口径或默认开关。
须明确区分“诊断完成”“优化达标”“云端已验证”，后两项不得因诊断测试通过自动放行。
详见 [A4-1 基线](acceptance/v14_a4_baseline.md)；进入后续 SQL 改造等待本阶段审阅。

补算请求在完整可信日历中无开市日时明确拒绝（422/NO_TRADING_DAYS），不产生任务候选或预热。
日历不完整必须提示 TRADE_CALENDAR_UNVERIFIED，不可当作休市。旧队列执行时同样拒绝并保留失败原因。
后续读路径优化仅改变数据读取方式，不缩小全市场/滚动输入，不改变业务计算与候选发布语义。
历史复用须阶段 A 验收后用户批准；当前未实现，不以读优化宣称避免重复预热。
新读取默认关闭，失败不允许回退出被 B 遮蔽的 A；不能向用户展示部分读取为成功。
SQL 读窗不得作为指标计算分块，缺失日历拒绝，不减少历史输入或股票池。
阶段 A 读性能仍 OPEN，新方案探索结果未达目标；不表示生产补算已经提速或历史已可信复用。

## V1.3 候选性能整改范围

保持网页入口和批次展示，候选查询/暂存优化必须与冻结基线输出一致，成功前仍不可公开候选。
性能测量与真实云端补算验收分离；失败、取消和执行结果未知均不得借优化放行另一 Writer。
已交付候选查询/有界写入、取消可达性与终态明细；本步骤已取消不能标为计算失败，
范围核对完成不能标为候选已暂存或已发布。既有页面布局和历史任务兼容性保持不变。
验收矩阵见 [V1.3 收尾](acceptance/v13_closeout.md)，性能 OPEN 与云端未验收不得表示为产品封版。

## 补算过程明细

数据页须在整体进度之外展示阶段内操作：读取/计算/核对/候选暂存、当前批次/总批次、已处理行数、
操作持续时间与步骤耗时；最近 12 条处理记录可展开，桌面与窄屏不得重叠或横向溢出。
历史任务明细默认折叠，展开后必须撑开当前行，不能覆盖下一条任务。
未知总量不伪造分母或完成率；候选暂存不等于已提交、已发布或可从该批次续跑。
等待 SQL 返回时仍应有脱敏等待日志，但不能据此刷新业务推进时间或声称计算有进展。
旧任务没有明细时保持兼容，不重写历史、不重启在途 Worker 或自动重跑；本次不承诺解决候选查询性能。

## 跨网补算读取可靠性

大范围预热输入允许分批传输，但必须完整保留计算范围、顺序、空值及横截面；不得按传输批次
分别计算 RPS/状态或缩短历史窗口。任务仍通过完整校验后原子发布，失败不替换旧结果。
交易状态、因子、市场、行业、题材、趋势和机会读取支持安全取消检查及脱敏耗时诊断；失败保存真实阶段，
区分 SQL 超时和主动取消。不得通过调大超时、清库或让用户重拉 Raw 掩盖读取问题。

## 计算冷启动与安全入口 V1.2

历史交易状态不全时，存在记录的股票不得误报 TRADE_STATUS_MISSING；确实缺失与 ST_STATUS_UNKNOWN
保持可解释区分。is_active 缺失沿用上市/退市事实，不凭空视为活跃或不活跃；重复状态键明确失败。
早期 MA/RPS/ATR 和布尔缺失不令机会计算崩溃，不产生无依据原因码，合法完整样本得分/排序不变。

修复传播可能改变 eligibility 和 RPS 横截面，当前七类派生计算采用显式 v2 身份；
旧 v1 留存但不算当前就绪，不自动回算、补造身份或改写冻结研究/财务历史。
网页所有按钮、筛选、接口和发布流程保持；管理员旧单表直写命令默认不可执行且无强制开关。
完整补算只由现有队列/Worker 执行，非等价旧参数不得静默转成全量任务。
本节取代 V1.1 旧 CLI 例外，其他 FIFO、取消、原子发布和金融边界不变。
验收以 acceptance/cold_start_cli_closeout_v12.md 及同 SHA CI 为准；生产上线须另行授权。

## 数据发布可靠性 V1.1（网页范围）

用户日常仅网页操作，不要求运行终端。B 补算候选不替换已发布 A；取消/失败/执行结果未知时 A 内容和
身份保持；缺 A 时不把候选当成功。B 请求完整验证范围跨派生表原子发布，并与根 SUCCESS 一致。
暖启动算法不变，额外暖启动日期不发布，不能出现新因子配旧机会；子任务完成不代表根已发布。
最新日期、JOIN、列表、分页/count 和下游读取同一已发布切片，跨语句查询用一致快照，旧 NULL 来源兼容。
冻结历史/版本/PIT/金融账本不回写。

页面展示候选、发布身份/时间、未发布原因与调度补偿错误码；取消接受仍等待安全点。Scheduler 满载/暂时
失败持久登记、限速补偿、去重，取消不自动重提；成功事实和当前完整性同时满足才算计划完成。
没有强制解锁按钮，管理员诊断只读，人工恢复必须证明旧执行者/SQL 结束并审批。旧单表直写 CLI 保留但不
属于本期保护入口，禁止混跑。验收/未执行生产项见 acceptance/data_queue_reliability_closeout.md。
本节优先于下节旧阶段物理发布描述，不改变其他里程碑口径。

## 数据任务队列与安全取消专项

用户可以连续提交不同参数的数据任务，服务器持久化等待队列；同参数活跃任务返回原 ID 并说明去重，
不是通用 409。默认等待容量 100，满载明确返回 QUEUE_CAPACITY_EXCEEDED。数据写入仍严格串行，
不增加因子/策略/研究/交易功能。依赖只引用既有顶层数据任务，前置失败/取消导致 BLOCKED，不盲目执行。

数据页分别展示当前 RUNNING、完整等待队列及最近历史/其他通道；当前运行不得被新 QUEUED 替代。
运行与等待使用不同计时起点，展示提交、执行、业务进度和心跳时间；依赖、超时、失败和取消原因可解释。
排队可立即取消；运行中的六类数据任务在阶段/日期块/Provider 重试边界安全退出。请求取消后显示
“取消中 · 等待安全点”，不得把请求接受当作已取消，也不得提前放行下一 Writer。已提交完整批次保留。
提交按钮只在提交请求期间禁用，取消有确认、防双击、真实错误反馈及主动刷新；刷新/重登录恢复服务器事实。

失联不等于已停止；数据和运行中的 Research 保守等待人工确认，不自动续算、抢占或重放。
数据库执行结果不确定也不直接 FAILED 放行，界面明确提示“执行结果待确认”，不提供虚假取消完成反馈。
数据队列无隐式 24 小时过期。排队时冻结计算身份，变化时明确失败；旧排队记录无完整身份时要求重新提交，
不伪造历史配置。升级只新增可空字段/索引，旧结果及历史时间戳不变。部署与逐项验收见
`acceptance/data_queue_20261018.md`。不修改 M13-M17 的收益、PIT、generation、人工审批或 Agent 只读边界。

## UI 视觉升级 V1

以 `0136ee9` 的现有八主导航与全部次级视图为功能基线，仅统一导航、卡片、表单、
表格、图表容器和响应式外观。按钮、原文案、字段、筛选、排序、分页、弹窗、权限、
状态和操作入口零增减，事件/接口/策略/算法零变更；原型的搜索/通知/演示数据不纳入产品。
桌面 1440/1280/1024、窄屏 768/390 与短屏应保留所有操作和信息；验收见 `ui-upgrade/UI-2_delivery.md`。
本轮不改变下述里程碑的业务范围或启用状态。

## M17.1.2 停复牌描述兼容性

合法停复牌描述不得因超过 32 字符而阻断 Raw 回填，也不得被截断。
S/R、自然键、质量证据和 Dirty 语义保持不变；仅结构扩容不等于实际业务验收。
当前分批交付，真实源取证与验收状态见 `acceptance/M17_1_2_suspend_audit.md`。
描述的标准空值、缺字段和纯空白为 NULL；合法文字不裁剪。无效 S/R、代码、日期或复杂值
必须整批拒绝并可查看 ERROR，不得伪装当日无停牌；交易状态不以描述长度或 NULL 判停牌。
G1 需经审批部署 0056、单日 2024-09-13 backfill/validate-data 真实成功及源值核对，
代码/隔离库/CI 验证不能代替该业务验收；完整 Checklist 见 acceptance/M17_1_2_closeout.md。

## M17.1.1 长期血缘保留

仍被持久化来源引用的任务不能因达到 180/365 天保留期而消失；无引用过期任务仍可清理。
清理预检和资源失败必须保守保留任务，不授权 PAPER 自动审批或修改旧金融证据。
历史失证必须可诊断，不能伪造任务恢复可信。最终 PG/容量/CI 验收完成前不标记关闭。
A 批完整 CI 已通过；新增仅运维使用的只读 inventory/check、显式审批清理和索引预建入口。
百万行与 400 天来源/日终案例纳入最终门禁，资源拒绝不得阻断独立日终或伪造统计总数。
B 批完整 CI 也通过。当前计算行被替换后，仍由冻结观察候选引用的旧任务继续保留；
旧观察/审批/金融字节不改。提交响应未知不能伪报零删除；最终同 HEAD 证据见 M17_1_1_closeout.md。

## M17.1 数据就绪整改

闭区间/依赖校验 CI `38669794915` 和连续运行 CI `38671738207` 通过；最终关闭要求同 HEAD 完整 CI 成功。
不相关且依赖已证明完好的历史脏区间不得永久阻断当前 PAPER；仍受污染的历史滚动输入必须拒绝。
区间含首含尾，OPEN/PROCESSING/FAILED 相交才直接阻断；RESOLVED 不单独授予就绪。
在同一一致性快照验证实际派生行、计算任务/版本、输入修正及依赖先后顺序；缺证据失败关闭。
不改变人工审批、连续交易日、T+1、旧快照 Hash、成交与 NAV；无新迁移。验收见 `M17_1_closeout.md`。
账户版本策略、容量监控设计与依赖审计为 P2 交付；继承/资金迁移、容量界面及库升级未实现。

## M17 研究决策与模拟组合（已验收，默认关闭）

目标为独立、人工确认、owner 隔离的 PAPER 决策与模拟账本闭环。日终候选必须冻结 T 日
证据，委托必须审批先于下一真实开盘，成交只能在目标日完整 EOD 数据就绪后事后模拟。
不得自动批准、实盘交易、通过 LLM 下单或改写既有研究 Hash；观察/反事实不并入 NAV。
A→F 已于 2026-10-15 通过隔离 PG17 完整 CI `38663846267`，功能提交 `ad38b7e`。
52 项验收及真实 1/30/250 日推进测量见封版记录；默认关闭，未迁移用户业务库。
T 日规则观察、人工草案、审批与委托
原子且幂等；报告不授权执行，WATCH/拒绝不成交，暂停/关闭、冲突或超限拒绝批准。
D 已通过隔离 PG17 的 1518 项完整回归。E 提供独立决策与模拟页面、owner 隔离分页、
冻结净值/基准/回撤/现金/成本曲线、阶段归因与反事实窗口复盘，已通过完整验收。
缺失基准/交易日断线且不补零，金融值以 Decimal 字符串返回。F 已完成并验收封版。
结算/复盘/观察由独立 Worker 执行，金融成功与 Job SUCCESS 同事务；取消提交前回滚，
异常中止经心跳超时标为 FAILED，人工重试保留旧审计。自动推进/观察默认关闭，禁止自动批准。
风险计数严格整数，比例最多八位小数；历史汇总有行数/字节事前预检，容量告警不得伪装空结果。
成功日终会记录过期草案终态；减仓不改剩余持仓的冻结买入阶段，归因继续标明非因果。
账户资金一次性注入，不支持入出金；配置冻结，连续交易日推进，暂停后须逐日补齐。
事后模拟不是实际可成交承诺；缺价格/量、停牌、资格未知或开盘涨跌停均保守阻断。
源数据修正只提示复核，不覆写旧账；复权/公司行动不支持时停止推进。
实际验收矩阵与遗留依赖风险见 `M17_release_acceptance.md`，设计见 `M17_design_decisions.md`。

M16.5-C 验收边界：归档完整性与逐 Claim 冻结事实复核独立展示；无档的历史报告不可复核，
未知投影版本不可解释。复核不得调用模型、策略或最新业务数据，不表示原计算已重跑。
M16.5-D 报告独立冻结已验证的 Manifest 身份和复核范围；归档状态、事实复核、比较许可独立，
不因新快照存在而授予独立回测或 TRAIN/OOS 的收益差值。旧报告按原 Hash 读取。
M16.5-E 工作台/报告提供分离的归档、完整性、事实复核状态，冻结证据详情与可重复只读复核；
合法日期和 ID 作为上下文，真正不同实体只并列事实，不排序、不作伪差值。
M16.5 A–F 已完成本地验收（1192 后端测试、90 前端测试、PG 17、1440/390 浏览器）；功能默认关闭。
功能交付 e05b36a 的 GitHub CI #76 已成功；详情见 M16_5_evidence_archive_closeout.md。
不提供历史补档或删档，明确 M14/M15 口径缺口及原算法未重跑；正式上线依部署/回滚与 CI 验收记录。
M16.5.1 收口验收：新 v3 报告必须按 Claim 类型校验冻结字段和有限推断支持链，首次完整校验先于提交；字段、比较结论和推断支持状态分别展示。旧快照/Hash 不改写，缺 M14/M15 仍不得输出收益差值。

M16.6 A–F 已完成验收封版：新研究合同在工具选定来源的只读事务内捕获，并与完成回答原子归档。独立 PostgreSQL 17 CI 全量 1298 pytest、前端 100 项、Ruff、迁移、Docker 和 1440/390 浏览器均通过；36 类验收映射见 `M16_6_closeout.md`。功能默认关闭，尚未迁移用户业务库。新报告双锚点绑定创建时的合同；旧报告不回填、不扩权。比较必须同时通过全局和逐项许可；窗口退化使用原 M15 公式而非普通收益差值，percent 差值标为百分点。算法未重跑，保留明确 Gap 和独立 P2 依赖风险。

**版本**：V1.0  
**日期**：2026-08-25  
**产品定位**：面向个人投研的 A 股日线级“市场理解 + 热点识别 + 趋势发现 + 机会池压缩”系统  
**主数据源**：Tushare Pro  
**核心运行方式**：交易日收盘后运行一次；支持本地电脑手动运行、定时运行和后续迁云  

---

## 1. 产品背景

A 股股票数量超过 5000 只，个人投资者无法在每日收盘后逐一阅读全部 K 线、板块变化和相对强弱。传统行情软件通常提供涨幅榜、板块榜、资金榜和单股技术指标，但用户仍需自行完成：

1. 判断当前市场环境是否适合做趋势；
2. 判断近期真正的热点/主线板块，而非只看单日涨幅；
3. 从全市场发现“左侧下跌/筑底 -> 右侧确认”的股票；
4. 识别已经形成持续趋势的强势股；
5. 把“热点板块”和“强势个股”交叉，形成更小的重点观察池；
6. 记录系统历史判断，用数据验证策略是否有效。

因此，本产品不定位为实时交易终端，也不直接给出“买入/卖出”结论，而定位为：

> **A 股机会发现与趋势研究系统：由机器完成 5000+ -> 10~30 只候选的压缩，由用户完成最终研究和交易决策。**

---

## 2. 产品目标

### 2.1 V1 核心目标

V1 每个交易日收盘后自动回答以下问题：

1. **市场怎么样？** 当前是强势、震荡还是弱势环境？
2. **市场在炒什么？** 当前最热的行业/板块是什么，哪些正在升温、主升、分歧、退潮？
3. **哪些股票刚从左侧转右侧？** 今日哪些股票从筑底状态进入右侧确认状态？
4. **哪些股票已经形成趋势？** 全市场当前最强的趋势股有哪些？
5. **哪些股票同时满足热点 + 趋势共振？**
6. **今天相较昨天发生了什么变化？** 包括市场状态、板块热度排名、股票状态跃迁和新增/退出候选。

### 2.2 V1 成功标准

- 每个交易日可完成全 A 股数据更新和计算；
- 5000+ 股票经过筛选后，最终重点观察池原则上控制在 5~30 只；
- 每只入选股票必须给出结构化“入选原因”，禁止黑盒结果；
- 每个交易日保存因子、状态、信号，能够回看任意历史日期当时系统的判断；
- 能对“右侧确认”信号做 5/10/20/60 个交易日的后验统计；
- 系统规则可配置，不把阈值硬编码到业务代码中；
- 本地部署与未来阿里云部署使用同一套 Docker 化架构。

### 2.3 非目标（V1 不做）

- 不做盘中高频或 Level-2 实时交易；
- 不做自动下单；
- 不做收益承诺或确定性涨跌预测；
- 不以大模型直接预测个股涨跌；
- 不把新闻/研报 NLP 作为 V1 主筛选依据；
- 不在 V1 实现完整短线打板系统，仅预留模块和数据结构。

---

## 3. 用户与核心使用场景

### 3.1 目标用户

首期为单用户本地使用：具备一定技术分析/股票研究能力，希望每天收盘后快速完成市场复盘和趋势机会发现。

### 3.2 核心场景

#### 场景 A：收盘后快速判断市场

用户打开首页，希望在 1 分钟内知道：

- 市场状态：RISK_ON / NEUTRAL / RISK_OFF；
- 市场综合分；
- 上涨家数比例；
- MA20/MA60 以上股票比例；
- 新高/新低数量；
- 成交活跃度；
- 与上一交易日相比是改善还是恶化。

#### 场景 B：发现热点板块

用户希望知道：

- 热度 TOP20 板块；
- 每个板块当前生命周期；
- 1/3/5/20 日收益与相对基准超额；
- 板块内部上涨广度、趋势广度、新高比例；
- 热度变化率 Heat Momentum；
- 哪些板块是“刚启动/快速升温”，而不是已经高潮。

#### 场景 C：发现刚右侧确认的股票

用户希望系统自动找到：

- 昨日处于 S1/S2、今日首次进入 S3 的股票；
- RightSide Score；
- 触发原因，如“20 日平台突破、MA20 拐头、RPS 加速、量能确认”；
- 所属板块及板块热度；
- 排除 ST、长期停牌、新股、低流动性标的。

#### 场景 D：查看当前趋势强股

用户希望看到：

- Trend Score TOP N；
- RPS20 / RPS60 / RPS120；
- 趋势状态 S4/S5；
- 所属板块和热点共振程度；
- 最大回撤、趋势效率、均线结构等解释性指标。

#### 场景 E：每日变化复盘

系统自动展示：

- 新进入 S3 的股票；
- S3 -> S4、S4 -> S5 的股票；
- S4/S5 -> S6 的趋势衰退股票；
- 新进入板块热度 TOP10 的行业；
- 板块状态由“观察 -> 启动”“升温 -> 主升”“主升 -> 分歧”等变化。

---

## 4. 产品总体信息架构

```mermaid
flowchart TD
    A[市场总览] --> B[热点板块]
    A --> C[右侧启动]
    A --> D[趋势强股]
    A --> E[每日复盘]
    C --> F[个股详情]
    D --> F
    B --> G[板块详情]
    H[短线体系-预留] --> H1[情绪周期]
    H --> H2[涨停/连板]
    H --> H3[题材梯队]
```

V1 页面：

1. 市场总览 Dashboard
2. 热点板块
3. 右侧启动
4. 趋势强股
5. 个股详情
6. 每日复盘
7. 系统运行/数据状态

P2 预留：短线情绪、涨停梯队、题材龙头、AI 复盘。

---

## 5. 全局股票池规则

系统所有趋势计算先建立 Eligible Universe，可配置：

### 5.1 默认排除

- 已退市股票；
- 当日停牌且无行情数据；
- 名称包含 `ST` 或 `*ST`；
- 上市交易日不足 120 个交易日；
- 最近 20 日平均成交额低于 5000 万元（配置项）；
- 可选：收盘价低于 2 元；
- 数据缺失超过允许阈值的股票。

### 5.2 配置要求

所有过滤阈值写入 `config/strategy.yaml`，前端后续可配置，V1 不要求做配置页面。

---

## 6. 市场环境模块（Market Regime）

### 6.1 页面输出

首页展示：

- Market Score：0~100；
- Market Regime：RISK_ON / NEUTRAL / RISK_OFF；
- 市场状态相较昨日变化；
- 主要指数 1/5/20 日表现；
- Breadth20：收盘价高于 MA20 的股票比例；
- Breadth60：收盘价高于 MA60 的股票比例；
- NewHigh20 / NewLow20 数量；
- 上涨家数、下跌家数、涨跌比；
- 全市场成交额及 Amount20 Ratio；
- 可选短线指标：涨停/跌停数量。

### 6.2 Market Score V1

各子分数先统一映射到 0~100，再加权：

| 因子 | 权重 | 说明 |
|---|---:|---|
| Index Trend Score | 25% | 沪深300、中证1000、上证指数趋势综合 |
| Breadth Score | 30% | MA20/MA60 以上股票比例 |
| Advance/Decline Score | 15% | 上涨股票比例、涨跌比 |
| New High/Low Score | 15% | 20/60 日新高新低结构 |
| Liquidity Score | 15% | 全市场成交额相对 20 日均值 |

`MarketScore = 0.25*IndexTrend + 0.30*Breadth + 0.15*AD + 0.15*NewHighLow + 0.15*Liquidity`

默认状态：

- `RISK_ON`: MarketScore >= 70
- `NEUTRAL`: 45 <= MarketScore < 70
- `RISK_OFF`: MarketScore < 45

阈值全部可配置，后续以回测优化。

---

## 7. 热点板块模块（Sector Heat）

### 7.1 V1 板块口径

**主口径：申万行业一级/二级。**

原因：分类稳定、成分可追溯、易于历史回测。概念板块作为增强层，不作为 V1 成功运行的硬依赖。

### 7.2 板块核心因子

对每个交易日、每个行业计算：

- Return1 / Return3 / Return5 / Return20；
- ExcessReturn5 = SectorReturn5 - BenchmarkReturn5；
- ExcessReturn20；
- Breadth20 = 成分股 close_adj > MA20 的比例；
- Breadth60；
- UpRate = 当日上涨成分股比例；
- NewHigh20Rate = 20 日新高股票比例；
- RPS60Median = 成分股 RPS60 中位数；
- RPS60Top20Rate = RPS60 >= 80 的成分股比例；
- AmountRatio20 = 板块当日成交额 / 板块 20 日平均成交额；
- LimitUpDensity（可选）= 涨停股数 / 有效成分股数；
- MoneyFlowScore（可选）= 板块资金流截面分位数。

### 7.3 Sector Heat Score V1

核心指标在**当日板块截面内做 percentile rank**，统一为 0~100，避免固定涨幅阈值在不同市场环境下失真。

默认权重：

| 因子 | 权重 |
|---|---:|
| 5日超额收益分位 | 20% |
| 20日超额收益分位 | 15% |
| Breadth20 分位 | 15% |
| Breadth60 分位 | 10% |
| NewHigh20Rate 分位 | 10% |
| RPS60Median 分位 | 10% |
| AmountRatio20 分位 | 10% |
| 当日上涨率分位 | 5% |
| 资金/涨停增强因子 | 5% |

如果可选数据不可用，剩余权重按比例归一化。

### 7.4 Heat Momentum

- `HeatMomentum1 = Heat_t - Heat_t-1`
- `HeatMomentum3 = Heat_t - Heat_t-3`
- `RankChange = Rank_t-1 - Rank_t`，正值表示排名提升。

产品重点展示 `Heat` 和 `HeatMomentum3`，因为“正在升温”往往比“绝对热度最高”更值得观察。

### 7.5 板块生命周期 V1

生命周期判断按优先级执行：

1. **高潮 CLIMAX**：Heat >= 90 且 Breadth20 >= 80% 且 5 日收益分位 >= 90；
2. **分歧 DIVERGENCE**：Heat >= 70 且 HeatMomentum3 <= -8；
3. **主升 MAIN_UP**：Heat >= 75 且 HeatMomentum3 >= 0；
4. **升温 HEATING**：Heat >= 60 且 HeatMomentum3 > 5；
5. **启动 STARTING**：上一交易日 Heat < 55，今日 Heat >= 55 且 HeatMomentum3 >= 10；
6. **观察 WATCH**：40 <= Heat < 60；
7. **退潮 COOLING**：Heat < 60 且 HeatMomentum3 < 0；
8. **冷却 COLD**：Heat < 40。

阈值必须配置化。

---

## 8. 个股因子体系

### 8.1 价格统一口径

原始 OHLCV 永久保存。趋势计算使用复权价格：

- `adj_close = close * adj_factor`
- `adj_open = open * adj_factor`
- `adj_high = high * adj_factor`
- `adj_low = low * adj_factor`

采用乘复权因子的稳定序列用于趋势计算；因子以比例/排名为主，不依赖价格绝对值。

### 8.2 基础技术因子

每个股票每日计算：

- MA5 / MA10 / MA20 / MA60 / MA120 / MA250；
- Return5 / Return20 / Return60 / Return120 / Return250；
- MA20Slope5 = `(MA20_t / MA20_t-5 - 1) / 5`；
- MA60Slope10；
- ATR14、ATR20、ATR20Pct = ATR20 / adj_close；
- AmountMA20；
- AmountRatio20 = amount / AmountMA20；
- High20 / High60 / High120；
- Low20 / Low60；
- DrawdownFromHigh60 / 120；
- MaxDrawdown60；
- TrendEfficiency20 = `abs(close_t/close_t-20 - 1) / sum(abs(daily_return), 20)`；
- HigherLowScore；
- Breakout20 / Breakout60；
- DistanceToMA20 / 60 / 120；
- DistanceToHigh60 / 120。

### 8.3 RPS 相对强度

对 Eligible Universe 计算：

- `RPS20 = percentile_rank(Return20) * 100`
- `RPS60 = percentile_rank(Return60) * 100`
- `RPS120 = percentile_rank(Return120) * 100`
- `RPS250 = percentile_rank(Return250) * 100`

同时计算：

- RPS20Delta5 = RPS20_t - RPS20_t-5；
- RPS60Delta5；
- RelativeReturn20 = StockReturn20 - BenchmarkReturn20；
- RelativeReturn60。

### 8.4 突破定义

为避免把当天最高价本身包含进滚动高点：

- `PrevHigh20 = max(adj_high[t-20:t-1])`
- `Breakout20 = adj_close_t > PrevHigh20`
- `PrevHigh60 = max(adj_high[t-60:t-1])`
- `Breakout60 = adj_close_t > PrevHigh60`

可增加近突破：`adj_close / PrevHigh20 >= 0.98`。

### 8.5 Higher Low

V1：

`HigherLow = min(adj_low[t-19:t]) > min(adj_low[t-59:t-20])`

并保存两段低点的涨幅百分比。

---

## 9. RightSide Score（右侧启动评分）

目标：寻找“过去弱/筑底，当前开始被市场确认”的股票，而不是单纯寻找已经涨很多的股票。

默认权重：

| 子因子 | 权重 | 规则示例 |
|---|---:|---|
| Breakout Score | 20% | 20/60 日平台突破或接近突破 |
| MA20 Turn Score | 15% | MA20 由下行 -> 走平 -> 上行 |
| MA Recovery Score | 15% | 重新站上 MA20/MA60 |
| RPS Acceleration | 20% | RPS20、RPS60 快速提升 |
| Volume Confirmation | 10% | AmountRatio20 >= 1.2 等 |
| Higher Low | 10% | 中短期低点抬升 |
| Volatility Structure | 10% | 筑底期波动收敛、突破时波动扩张 |

输出 0~100。

默认 S3 候选要求：

- RightSideScore >= 70；
- adj_close > MA20；
- MA20Slope5 > 0；
- `Breakout20 = true` **或** 当日由下向上穿越 MA60；
- RPS20 >= 70；
- 不触发全局股票池排除条件。

---

## 10. Trend Score（趋势强度评分）

Trend Score 只衡量个股自身趋势质量，**不掺入板块热度**，避免后续综合评分重复计权。

默认权重：

| 子因子 | 权重 |
|---|---:|
| RPS20 | 15% |
| RPS60 | 25% |
| RPS120 | 15% |
| 均线结构 MA Structure | 15% |
| MA20/MA60 斜率 | 10% |
| Trend Efficiency | 10% |
| Drawdown Quality | 10% |

其中 MA Structure 可按以下方式打分：

- close > MA20：25 分；
- MA20 > MA60：25 分；
- MA60 > MA120：25 分；
- MA20/MA60 均向上：25 分。

最终映射 0~100。

---

## 11. 股票趋势状态机

### 11.1 状态定义

| 状态 | 名称 | 产品含义 |
|---|---|---|
| S0 | DOWN | 明确下跌趋势 |
| S1 | DECELERATING | 下跌减速/弱势修复 |
| S2 | BASE | 筑底/震荡，趋势未确认 |
| S3 | RIGHT_CONFIRMED | 右侧首次确认 |
| S4 | TREND | 趋势形成 |
| S5 | MAIN_UP | 强趋势/主升 |
| S6 | DECAY | 趋势衰退 |

### 11.2 V1 判定建议

#### S0 DOWN
满足多数条件：

- close < MA60；
- MA20 < MA60；
- MA20Slope5 < 0；
- RPS60 < 50。

#### S1 DECELERATING

- 仍未形成上升趋势；
- MA20Slope5 相较 5 日前明显改善；或 close 重回 MA20；
- 最近 20 日不再持续创新低；
- RPS20Delta5 > 0。

#### S2 BASE

- 不满足 S0；
- MA20 走平或轻微向上；
- close 与 MA60 距离在可配置区间（默认 ±10%）；
- 20 日价格区间收敛，或 HigherLow 为真；
- 未达到 S3 条件。

#### S3 RIGHT_CONFIRMED

- RightSideScore >= 70；
- close > MA20；
- MA20Slope5 > 0；
- Breakout20 或 CrossAboveMA60；
- RPS20 >= 70；
- S3 作为“刚确认状态”，默认最长保留 5 个交易日，随后进入 S4/S2/S6。

#### S4 TREND

- close > MA20 > MA60；
- MA20Slope5 > 0；
- MA60Slope10 >= 0；
- RPS60 >= 70；
- TrendScore >= 70。

#### S5 MAIN_UP

- TrendScore >= 85；
- RPS60 >= 90；
- RPS120 >= 80；
- close > MA20 > MA60 > MA120；
- 60 日最大回撤不超过可配置阈值。

#### S6 DECAY

从 S3/S4/S5 进入，满足任一强衰退或多个弱衰退：

- 连续 2 日 close < MA20；
- MA20Slope5 < 0；
- RPS20 < 50；
- TrendScore 较 5 日前下降 >= 20；
- 跌破关键 20/60 日结构位。

### 11.3 状态优先级

每日分类优先级：`S5 -> S4 -> S3 -> S6 -> S0 -> S1 -> S2`，同时结合 `previous_state` 约束非法跳转。

禁止无解释地从 S0 直接跳到 S5；即使因极端涨停导致条件满足，也先记为 S3，并记录 `fast_transition=true`。

---

## 12. 综合机会评分 Opportunity Score

最终候选池需要把个股与板块、市场结合：

`OpportunityScore = 0.45*StockScore + 0.35*SectorHeat + 0.10*SectorHeatMomentumScore + 0.10*MarketScore`

其中：

- 对 S3 股票，`StockScore = RightSideScore`；
- 对 S4/S5 股票，`StockScore = TrendScore`。

页面必须同时显示原始分项，禁止只显示综合分。

---

## 13. 页面需求

### 13.1 市场总览

模块：

1. 日期、最后更新时间、数据完整状态；
2. Market Regime 卡片；
3. 市场宽度；
4. 主要指数；
5. 热点板块 TOP10；
6. 今日新 S3 股票 TOP10；
7. 趋势强股 TOP10；
8. 今日关键变化。

验收：用户不进入二级页，也能在首页理解当天市场主线和系统发现的核心机会。

### 13.2 热点板块

列表列：

- 行业名称；
- Heat；
- HeatMomentum1/3；
- Rank / RankChange；
- Lifecycle；
- Return1/5/20；
- Breadth20/60；
- NewHigh20Rate；
- RPS60Median；
- AmountRatio20。

支持按 Heat、HeatMomentum3、RankChange 排序。

### 13.3 右侧启动

默认只显示今日 `state=S3` 且 `is_new_state=true`。

字段：

- 股票代码/名称；
- RightSideScore；
- OpportunityScore；
- 昨日状态 -> 今日状态；
- RPS20/60；
- Breakout20/60；
- AmountRatio20；
- 所属行业；
- SectorHeat；
- 入选原因标签。

### 13.4 趋势强股

默认显示 S4/S5，按 TrendScore 降序：

- TrendScore；
- RPS20/60/120；
- 状态；
- 状态持续天数；
- 20/60 日收益；
- 60 日最大回撤；
- TrendEfficiency；
- SectorHeat；
- OpportunityScore。

### 13.5 个股详情

顶部：状态、RightSideScore、TrendScore、OpportunityScore、RPS、所属板块、SectorHeat。

图表：

- 日 K + MA20/60/120；
- S0~S6 状态带；
- S3 信号标记；
- RPS20/60/120 曲线；
- RightSideScore / TrendScore 曲线；
- 成交额及 AmountRatio20。

历史表：最近 60 个交易日状态变化。

### 13.6 每日复盘

自动生成结构化内容：

- 市场状态变化；
- 板块 Top10 和新进入 Top10；
- 今日新 S3；
- S3 -> S4；
- S4 -> S5；
- 进入 S6；
- 退出重点观察池；
- 昨日候选今日表现。

V1 可先模板化文本，P2 再接 LLM 生成自然语言总结。

### 13.7 系统运行状态

展示：

- 最近交易日；
- 数据库最新 trade_date；
- 每张事实表最新日期；
- 当日股票行情条数；
- 因子计算条数；
- 状态计算条数；
- 任务执行状态、耗时、错误信息；
- 手动执行“补数据/重算因子/重算状态”。

---

## 14. 每日运行流程

```mermaid
flowchart TD
    A[启动 daily job] --> B{是否交易日/是否需要补历史}
    B -->|否| Z[结束]
    B -->|是| C[拉 trade_cal/stock_basic必要更新]
    C --> D[拉当日 daily]
    D --> E[拉 adj_factor]
    E --> F[拉 daily_basic]
    F --> G[拉指数/行业相关数据]
    G --> H[数据完整性校验]
    H --> I[计算复权价格与基础因子]
    I --> J[计算全市场RPS]
    J --> K[计算 Market Score]
    K --> L[计算 Sector Heat]
    L --> M[计算 RightSide/Trend Score]
    M --> N[计算 S0-S6]
    N --> O[生成 strategy_signal]
    O --> P[生成每日复盘快照]
    P --> Q[任务成功]
```

要求：

- 所有任务幂等；
- 同日期重复运行不得产生重复主键；
- 支持指定 `trade_date` 重跑；
- 支持从数据库最后日期自动补缺；
- 某可选数据源失败不能阻断核心链路；
- 核心行情缺失则禁止生成当天最终信号。

---

## 15. 历史回填与回测

### 15.1 初始化

默认首次回填最近 5 年交易日；支持配置 10 年。

顺序：

1. `sync-basic`：同步 `stock_basic`、申万行业分类和申万行业成分，不触发计算；
2. `backfill`：同步交易日历、日线、复权因子、daily_basic 和指数日线，不触发计算；
3. `recalculate`：按因子、市场温度、行业热度、趋势状态、策略信号和可选后验评估顺序计算。

`backfill` 启动前必须确认 `stock_basic` 至少具备 `L` 当前上市和 `D` 退市状态；缺失时提示先执行 `sync-basic`。回填失败后重跑同一日期范围时，系统按 Raw 数据集逐项判断完整性，完整数据集跳过，不完整数据集补拉。

### 15.2 信号后验统计

对每个 S3 信号保存未来收益评估（注意不能反写到当日可见特征中）：

- ForwardReturn5；
- ForwardReturn10；
- ForwardReturn20；
- ForwardReturn60；
- MFE20（20 日最大有利涨幅）；
- MAE20（20 日最大不利跌幅）。

V1 验证指标：

- S3 信号数量；
- 5/10/20/60 日平均、中位收益；
- 正收益比例；
- 分板块热度区间统计；
- 分 Market Regime 统计；
- 按 RightSideScore 分组统计。

---

## 16. 数据源需求

### 16.1 P0 必需接口

| 数据 | Tushare API | 用途 |
|---|---|---|
| 交易日历 | `trade_cal` | 判断交易日、补数 |
| 股票基础 | `stock_basic` | 股票池、上市日期、状态 |
| A股日线 | `daily` | OHLCV 核心行情 |
| 复权因子 | `adj_factor` | 复权趋势计算 |
| 每日指标 | `daily_basic` | 换手、市值、估值、量比等 |
| 指数日线 | `index_daily` | 市场环境/基准 |
| 申万行业分类 | `index_classify` | 板块维度 |
| 申万行业成分 | `index_member_all` | 股票-行业映射 |

### 16.2 P1 增强接口

| 数据 | API | 用途 |
|---|---|---|
| 同花顺板块行情 | `ths_daily` | 概念/行业板块增强 |
| THS行业资金 | `moneyflow_ind_ths` | Sector Heat 增强 |
| DC板块资金 | `moneyflow_ind_dc` | Sector Heat 增强 |
| THS个股资金 | `moneyflow_ths` | 个股增强因子 |

### 16.3 P2 短线预留

| 数据 | API | 用途 |
|---|---|---|
| 涨跌停池 | `limit_list_ths` | 涨停、连板、炸板、跌停 |
| 最强概念 | `limit_cpt_list` | 短线题材/板块热度参考 |

**要求**：P1/P2 无权限时，系统仍应正常完成 V1 核心计算。

---

## 17. 数据质量要求

每个交易日核心链路至少校验：

- `daily` 行数与正常交易股票数量合理；
- `daily` 主键无重复；
- OHLC 合法：high >= max(open, close)，low <= min(open, close)；
- vol/amount 非负；
- adj_factor 缺失率低于配置阈值；
- 基准指数当天有数据；
- 行业覆盖率达到配置阈值；
- 当日数据未通过完整性校验时，任务标记 `PARTIAL/FAILED`，不生成最终信号。

---

## 18. 非功能需求

### 18.1 性能

本地 4 核 8G 参考目标：

- 日常单日增量：原则上 5 分钟内完成；
- 5000+ 股票日因子扫描：原则上 2 分钟内；
- 首页 API P95 < 500ms（结果已预计算）；
- 个股 3 年日线详情 P95 < 1s。

这些是工程目标，不作为首轮阻塞条件。

### 18.2 可维护性

- 数据源 Provider 抽象，不能把 Tushare SDK 调用散落在策略代码；
- 因子、状态、评分参数配置化；
- 数据迁移用 Alembic；
- 每个核心因子有单元测试；
- 每日任务有运行日志和 `job_run` 记录；
- 所有日期统一使用交易日 `YYYY-MM-DD`，调 Tushare 时转换为 `YYYYMMDD`。

### 18.3 安全

- TUSHARE_TOKEN 只能放环境变量，不进入 Git；
- 数据库密码使用 `.env`；
- 本地默认仅监听 `127.0.0.1`；
- 未来上云再增加认证、HTTPS 和访问控制。

---

## 19. V1 验收标准

### 19.1 数据链路

- 可执行一次历史初始化并入库至少 5 年日线；
- 任意停机数日后重新运行，能自动补齐缺失交易日；
- 重跑同一天不重复写数据；
- 核心表可查询最新日期和行数。

### 19.2 计算链路

- 每个有效股票每日存在基础因子记录；
- RPS20/60/120 在截面上可解释；
- 每只股票每日有 S0~S6 之一；
- S3 信号有解释原因；
- 每个行业每日有 Heat 和 Lifecycle；
- 每日有 Market Score / Regime。

### 19.3 产品链路

- 首页可看到市场、热点、右侧、趋势四块核心内容；
- 支持查看历史日期；
- 点击股票可查看 K 线、状态、评分和信号；
- 每日复盘能够展示“今日新增/状态变化”。

---

## 20. 版本规划

### V1.0 - 趋势发现主链路

- 数据仓库；
- Market Regime；
- Sector Heat；
- RPS；
- RightSide Score；
- Trend Score；
- S0~S6；
- Dashboard；
- 历史后验统计。

### V1.1 - 策略研究增强

- 参数回测；
- 分行业/市值/市场环境统计；
- 策略版本管理；
- watchlist；
- 候选股备注。

### V2.0 - 短线体系

- 情绪周期；
- 涨停/连板/炸板；
- 热点题材；
- 龙头/中军/趋势核心分类；
- 短线候选池。

### V2.1 - AI 复盘

- 结构化数据 -> LLM；
- 自动每日市场复盘；
- 个股入选原因自然语言解释；
- 不允许 LLM 直接修改因子结果。

---

## 21. 默认假设与待用户后续确认项

这些不阻塞 Codex 开发，全部已有默认值：

1. 数据库默认 PostgreSQL 16；
2. 后端/量化统一 Python 3.12 + FastAPI；
3. 前端 Vue 3 + TypeScript + Vite + ECharts；
4. 本地优先，Docker Compose 部署；
5. 调度时区 `Asia/Shanghai`；
6. 日常自动任务默认 18:10 执行，同时支持手动运行；
7. 首次历史回填默认 5 年；
8. 基准指数默认沪深300，市场环境同时参考上证指数和中证1000；
9. 行业主口径默认申万一级，页面支持切换二级；
10. P1/P2 高积分 Tushare 接口全部按“有权限则启用”设计。

---

## 22. 参考资料

- Tushare A股日线 `daily`：https://tushare.pro/document/1?doc_id=27
- Tushare 股票基础 `stock_basic`：https://tushare.pro/document/1?doc_id=25
- Tushare 交易日历 `trade_cal`：https://tushare.pro/document/2?doc_id=26
- Tushare 复权因子 `adj_factor`：https://tushare.pro/document/2?doc_id=28
- Tushare 每日指标 `daily_basic`：https://tushare.pro/document/2?doc_id=32
- Tushare 申万行业成分 `index_member_all`：https://tushare.pro/document/2?doc_id=335
- Tushare THS板块行情 `ths_daily`：https://tushare.pro/document/2?doc_id=260
- Tushare THS行业资金 `moneyflow_ind_ths`：https://tushare.pro/document/2?doc_id=343
- Tushare DC板块资金 `moneyflow_ind_dc`：https://tushare.pro/document/2?doc_id=344
- Tushare THS个股资金 `moneyflow_ths`：https://tushare.pro/document/2?doc_id=348
- Tushare 涨跌停榜 `limit_list_ths`：https://tushare.pro/document/2?doc_id=355
- Tushare 最强板块 `limit_cpt_list`：https://tushare.pro/document/2?doc_id=357
- Sequoia-X：https://github.com/sngyai/Sequoia-X

---

## 23. 实现进度（2026-08-26）

### 23.1 当前已落地范围

当前已完成 Milestone 0、Milestone 1、Milestone 2、Milestone 3 和 Milestone 4，不提前实现页面、完整 REST API 和后验统计。

- 已创建后端工程骨架：Python 3.12、FastAPI、SQLAlchemy 2.x、Alembic、pytest。
- 已创建 Docker Compose：PostgreSQL 16、backend、worker。
- 已补充 `requirements.txt` 和 `requirements-dev.txt`，支持传统 pip 方式安装依赖。
- 已实现配置系统：`.env` + `config/app.yaml` + `config/strategy.yaml`。
- 已实现 `MarketDataProvider` 抽象与 `TushareProvider`。
- 已实现 `stock_basic`、`trade_calendar`、`stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily` 原始数据表。
- 已实现 `job_run` 和 `provider_api_log` 运行日志表。
- 已实现 daily / sync-basic / backfill / scheduler CLI；其中 `sync-basic` 只同步股票与行业基础信息，`backfill` 只同步历史原始行情。
- 已补充 `check-config` 和 `check-tushare`，用于脱敏检查配置与 Tushare token 可用性。
- 已按代理版 Tushare 要求调整 SDK 初始化方式：`ts.set_token(...)`、无参数 `ts.pro_api()`、设置 `_DataApi__http_url` 为 `TUSHARE_HTTP_URL`。
- 已将 Tushare 请求节流调整为进程级限流，`TUSHARE_MIN_INTERVAL_SECONDS` 对所有 Provider 实例生效。
- 已增加 Tushare 返回行数安全上限告警，达到 `config/strategy.yaml` 的 `provider.tushare.safe_limits` 时在 Provider 日志中记录 WARNING。
- 已实现 `stock_factor_daily` 因子表和 Alembic 迁移 `0002_stock_factor_daily`。
- 已实现 Factor Engine：复权 OHLC、MA、收益率、斜率、ATR、突破、higher-low、回撤、趋势效率、Eligible Universe、RPS，并补充 `return1` / `return3` 支撑行业短周期收益。
- 已实现 `recalc-factors` CLI，并接入 daily / recalculate 任务链路。
- 已实现 `market_daily` 市场温度表和 Alembic 迁移 `0003_market_sector`。
- 已实现 Market Score V1：指数趋势、市场宽度、涨跌家数、新高新低、成交额活跃度，并输出 Regime。
- 已实现 `sector`、`sector_member`、`sector_factor_daily` 行业表和申万行业元数据/成分同步。
- 已实现 Sector Heat V1：行业收益、超额收益、宽度、RPS、成交活跃度、Heat Momentum、Heat Rank、Lifecycle。
- 已实现 `recalc-market` / `recalc-sectors` CLI，并接入 daily / recalculate 任务链路。
- 已修复 PostgreSQL 单条 SQL 参数上限问题，`upsert_rows` 会按参数数量自动分批写入，避免 `number of parameters must be between 0 and 65535`。
- 已兼容代理接口的申万行业口径：行业分类使用 `SW2021`，行业成员使用 `SW` 返回的 `l1_code` 映射到一级行业。
- 申万行业成分已改为按一级行业 `L1` 分批请求 `is_new=Y/N`，同时保存当前和历史成分。
- 已实现 `stock_state_daily` 状态表和 `strategy_signal` 信号表，新增 Alembic 迁移 `0005_trend_state_signal`。
- 已实现 RightSideScore V1、TrendScore V1、S0-S6 状态机、OpportunityScore。
- 已实现 RIGHT_SIDE_NEW、TREND_ENTER、MAIN_UP_ENTER、TREND_DECAY、LEADER_BREAKOUT 信号生成。
- 已实现 `recalc-states` CLI，并接入 daily / recalculate 任务链路。
- 已实现原始日线数据的基础质量检查。
- 已实现 pytest 单元测试与 API health 导入测试。

### 23.2 验证结果

- `python -m pytest`：25 passed，1 个 FastAPI/Starlette TestClient 第三方弃用警告。
- `python -m ruff check .`：All checks passed。
- `python -m alembic heads`：当前单头为 `0005_trend_state_signal`，迁移链可被 Alembic 正常加载。
- `python -m app.cli --help`：CLI 入口可正常显示 daily、backfill、recalc-factors、recalc-market、recalc-sectors、recalc-states、evaluate-signals、scheduler。
- `python -m app.cli check-tushare`：代理连接验证成功，返回 `tushare_ok=true rows=10`。
- `python -m app.cli daily --trade-date 2026-08-26`：执行成功，写入 `stock_daily` 5547 行、`stock_daily_basic` 5547 行、`index_daily` 3 行、`stock_factor_daily` 5547 行、`market_daily` 1 行；当前仅单日数据，Eligible Universe 为 0，所以 `sector_factor_daily` 暂为 0 行。
- `python -m app.cli recalc-states --start 2026-08-26 --end 2026-08-26`：执行成功，写入 `stock_state_daily` 5547 行，`strategy_signal` 0 行；当前仅单日数据，全部股票为基础 S0 状态。

### 23.3 已在后续补齐

- Milestone 5：完整 REST API。
- Milestone 6：Vue 前端。
- Milestone 7：后验统计和研究接口。

### 23.4 换电脑继续开发要求

新电脑继续开发前，先阅读 `README.md` 和 `PROJECT_RULES.md`。后续 Codex 开发必须保持以下约束：

- 先完成当前 Milestone 的验收标准，再进入下一 Milestone。
- 不把策略阈值硬编码进业务代码。
- 服务层不得直接 import `tushare`。
- token 和密码只来自 `.env` 或环境变量，不写入代码和日志。
- 每次功能推进后同步更新 README、PROJECT_RULES、本 PRD Markdown 和系统设计 Markdown；对应 DOCX 仅在用户明确要求或正式导出时更新。

---

## 24. 实现进度（2026-08-27，Milestone 5-7）

### 24.1 当前已落地范围

当前已完成 Milestone 5、Milestone 6 和 Milestone 7，项目从后端计算链路推进到可查询、可展示、可做后验研究的完整 V1 闭环。

- 已新增 Dashboard API：`GET /api/v1/dashboard/summary`，返回市场温度、状态分布、信号分布、行业热度 Top、右侧新增和趋势领先股票。
- 已新增数据覆盖率 API：`GET /api/v1/system/data-coverage`，返回每个已拉取交易日在核心数据表里的行数。
- 已新增行业 API：`GET /api/v1/sectors/heat`、`GET /api/v1/sectors/{sector_id}`、`GET /api/v1/sectors/{sector_id}/history`。
- 已新增股票 API：`GET /api/v1/stocks/right-side`、`GET /api/v1/stocks/trends`、`GET /api/v1/stocks/decay`、`GET /api/v1/stocks/{ts_code}/overview`、`GET /api/v1/stocks/{ts_code}/history`、`GET /api/v1/stocks/{ts_code}/factors`。
- 已增强任务 API：`GET /api/v1/jobs` 支持 `status`、`job_type`、`limit`、`offset`。
- 已新增任务触发 API：`POST /api/v1/jobs/daily`、`POST /api/v1/jobs/sync-basic` 和 `POST /api/v1/jobs/backfill`，用于从页面发起单日完整日更、基础信息同步或历史原始行情回填。
- 已新增后验评估表 `signal_forward_eval` 和 Alembic 迁移 `0006_signal_forward_eval`。
- 已实现 `evaluate-signals` CLI，计算信号后 5/10/20/60 个交易日收益、MFE20、MAE20。
- 已新增研究接口：`GET /api/v1/research/signals/stats` 和 `GET /api/v1/research/signals/buckets`。
- 已新增 Vue 3 + TypeScript + Vite + ECharts 前端，目录为 `frontend/`。
- 前端已接入系统状态、Dashboard 摘要、右侧池、趋势池、衰退池、行业热度和后验统计。
- 前端浏览器标题和首页显示名称已统一为“空间”。
- 前端已改为左侧目录的页面切换结构，一级目录为“总览 / 数据 / 长线 / 短线”。
- 数据页面主要面板支持点击标题收起/展开，收起后只保留标题行和右侧操作区。
- 长线股票池和短线风险池支持点击股票代码查看实时 K 线，默认展示最近 180 个自然日，并支持 90 / 180 / 365 日切换；K 线数据实时来自 Tushare，不写入本地数据库。
- 已修复 Vite 开发服务返回旧样式导致目录按钮裸露的问题，并将前端视觉调整为固定侧边目录的工作台布局。
- “数据”页面已新增“补算因子与股票池”入口，调用 `POST /api/v1/jobs/recalculate` 后台补算因子、市场、行业、状态和信号后验。
- 已新增数据覆盖日历接口 `GET /api/v1/system/data-calendar` 和前端月份日历视图，直观看到休市、未拉取、已拉未算、基础已算、行业完成等状态。
- 前端“数据”页面已新增“数据覆盖”面板，用于查看已经拉取了哪些交易日。
- 前端“数据覆盖”明细表已改为分页展示，默认每页 20 条，可切换 10 / 20 / 50 / 100 条，避免页面无限下拉。
- 数据覆盖明细默认加载数据库中全部已拉取交易日，不再固定限制为最近 120 条。
- “数据覆盖”面板已新增“同步基础信息”按钮，以及日期范围输入和“拉取原始数据”按钮。基础信息调用 `sync_basic`，原始行情调用 `backfill`，两者都不会触发因子和股票池计算。
- “数据覆盖”面板已新增任务状态展示，轮询 `GET /api/v1/jobs` 显示当前任务、最近任务、进度条、当前步骤、当前交易日、已处理交易日数量和已写入行数。
- 补算因子任务已按自然月分块执行，任务状态会显示当前分块范围、累计写入行数和进度百分比，避免大区间补算时页面长时间停留在同一个步骤。
- 因子补算的已写入/处理行数在当前分块完成写库后更新；分块计算期间页面会提示“当前因子分块完成后更新行数”。
- 前端任务列表已展示 `error_message`，失败时可直接看到 Tushare 代理、数据库或计算阶段的真实错误。
- `TushareProvider` 已对 `requests` 网络异常做 3 次自动重试，降低代理 HTTPS 瞬断导致的任务失败概率。
- `TushareProvider` 已新增请求节流，默认每次 Tushare 请求之间等待 `TUSHARE_MIN_INTERVAL_SECONDS=1.5` 秒；代理不稳定时可在 `.env` 调大到 `2` 或 `3`。
- 前端开发代理默认指向 `http://127.0.0.1:9034`，可通过 `frontend/.env` 改为 8000 或其他后端端口。

### 24.2 验证结果

- `python -m alembic upgrade head`：已在当前 PostgreSQL 执行成功，迁移到 `0006_signal_forward_eval`。
- `python -m pytest`：28 passed，1 个 FastAPI/Starlette TestClient 第三方弃用警告。
- `python -m ruff check backend tests migrations`：All checks passed。
- `python -m app.cli evaluate-signals --signal-type RIGHT_SIDE_NEW --algo-version v1.0`：执行成功；当前 `strategy_signal` 为 0 行，所以 `signal_forward_eval` 写入 0 行。
- API smoke test：`/api/v1/system/status`、`/api/v1/dashboard/summary`、`/api/v1/sectors/heat`、`/api/v1/stocks/right-side`、`/api/v1/stocks/trends`、`/api/v1/research/signals/stats` 均返回 HTTP 200。
- `npm run build`：前端生产构建成功。

### 24.3 当前数据状态说明

当前数据库仅同步了 `2026-08-26` 单日行情，因此 Eligible Universe 为 0，行业热度和策略信号暂时为空。完成足够历史回填后，重新运行 `recalc-factors`、`recalc-market`、`recalc-sectors`、`recalc-states` 和 `evaluate-signals`，前端股票池、行业热度和后验统计会随数据自动填充。

### 24.4 后续增强入口

- 补充历史回填后的真实样本验证，检查阈值是否需要调参。
- 增加信号后验导出、按市场环境/行业生命周期分层统计。
- 增加前端个股详情页和行业详情页的交互入口。
- 增加生产部署、权限控制和可观测性面板。

---

## 25. 实现进度（2026-09-01，Milestone 8 数据可靠性）

本轮按《ssh_stock 数据层优化改造任务书》完成数据层正确性和可追溯性改造，产品侧新增或强化以下能力：

- 历史股票池改为 Point-in-Time 口径：任意历史交易日根据 `list_date` 和 `delist_date` 判断股票是否属于当日可研究股票池。
- 股票基础信息同步范围扩展为 `L` 当前上市、`D` 退市、`P` 暂停/其他历史状态，降低幸存者偏差。
- 日线原始数据质量检查改为动态覆盖率，不再使用固定 `min_rows=1`。系统按当日历史股票池计算 expected_count，并输出 actual_count、coverage_rate、missing_codes、extra_codes。
- 数据质量结果写入 `data_quality_daily`，后续页面可以看到每日质量状态；数据日历新增 `DEGRADED` 状态，表示原始数据存在但质量 ERROR。
- 行业成分使用 `valid_from/valid_to` 做历史匹配，`is_latest` 只用于当前展示，不再参与历史计算过滤。
- 原始核心表启用 NULL upsert 保护，避免接口偶发缺字段把数据库已有非空值清空。
- 原始历史数据非空值发生修订时记录 `data_dirty_range`，支持后续从最早 dirty date 向后重算。
- `recalculate` 任务新增 `manual` 和 `dirty_repair` 模式；`dirty_repair` 会从可修复 dirty range 的最早日期重算到最新已拉取交易日。
- `stock_factor_daily`、`market_daily`、`sector_factor_daily` 增加 `calc_version`、`config_hash`、`calc_run_id`、`calculated_at`，便于解释某条结果由哪个配置和哪次计算任务产生。

本轮用户可见变化：

- 数据日历可能出现 `差` 状态，含义为质量异常且不应继续生成当日最终机会池。
- 如果历史 raw 数据被 Tushare 修订，系统不会只重算当天，而是记录 dirty range，后续可触发向后修复。

验证结果：

- `python -m alembic upgrade head`：已升级到 `0007_data_reliability`。
- `python -m pytest`：42 passed，1 个第三方弃用警告。
- `python -m ruff check backend tests migrations`：All checks passed。
- `npm run build`：前端生产构建成功。

### 25.1 追加更新（2026-09-01）

- 数据页面任务面板新增耗时展示：当前运行任务显示实时“已耗时”，最近任务列表显示每条任务的耗时。
- 已完成或失败任务使用 `finished_at - started_at` 显示总耗时；运行中任务使用当前前端时间减 `started_at`，每秒刷新一次，不增加后端轮询频率。
- 最近任务列表默认展示最近 30 条，列表内部滚动；步骤、日期范围、耗时和错误信息支持鼠标悬停查看完整文本。
- 最近任务的错误信息改为独立整行展示，并撑开当前任务行，避免错误文本挤在步骤列、日期列下方或覆盖下一条任务。
- 前端将后端 `job_run.step` 的英文内部步骤映射为中文可读阶段，并在悬停提示中保留原始步骤。
- recalculate 的因子计算阶段改为按自然月分块上报进度，显示当前分块序号、总分块数和分块日期范围；backfill 只负责原始行情拉取。
- 市场温度、行业热度、趋势状态与策略信号等批量计算阶段不再展示日线拉取阶段遗留的“当前交易日”；页面改为展示当前计算阶段和覆盖交易日数量。
- 长时间批量计算期间，前端会提示行数可能在当前阶段或分块完成后更新，避免把行数暂时不变误判为任务卡住。
- backfill 失败后重跑同一日期范围时，系统会跳过已完整写入的交易日原始数据，页面显示累计跳过数量；不完整或质量 ERROR 的日期仍会重新拉取。
- 股票基础信息同步失败时，任务错误会展示缺失的 `L/D` 核心状态以及 Tushare 原始报错，帮助区分限频、代理异常和真实空数据。

### 25.2 收尾修复（2026-09-02）

- Dirty Repair 失败后 dirty range 标记为 `FAILED`，记录 `retry_count`、`last_error`、`last_failed_at`；后续如需重试，应由用户或后续明确流程重新打开。
- 新增 `validate-data` 存量校验任务和 CLI，用数据库已有历史 raw 数据补写 `data_quality_daily`，不重新下载 Tushare 数据。
- backfill 遇到旧历史数据 `quality_status=None` 时，会先执行库内质量补校验；PASS/WARNING 才跳过，ERROR 会重新拉取。
- 新增 `sync-basic` 独立基础信息任务，页面按钮为“同步基础信息”，只同步 `stock_basic`、`sector`、`sector_member`。
- `backfill` 拆为只拉原始行情，不再同步股票基础信息，也不再触发因子、市场、行业、状态、信号或后验计算。
- 跨表质量校验增加 ERROR 阈值；`adj_vs_daily`、`basic_vs_daily`、`factor_vs_daily`、`state_vs_factor` 严重缺失时，`daily` / `recalculate` 不允许标记成功。`backfill` 按 Raw 数据集完整性决定跳过或补拉，不触发计算。
- 数据日历继续使用 `差` 展示质量 ERROR 日期，便于先修复数据再做策略判断。

### 25.3 数据拉取链路优化（2026-09-02）

- `backfill` 完整性判断从“表里有记录”升级为 `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily` 四个 Raw 数据集覆盖率检查，并在任务元数据写入每个数据集状态。
- 已增加 `stock_basic` 前置校验，`backfill` 和 `validate-data` 在基础信息缺失或 `L/D` 状态不完整时直接失败，提示先执行 `sync-basic`。
- `trade_calendar` 返回空、无有效日期或不覆盖请求范围时会失败；`daily` 遇到休市日会标记 `SUCCESS` 并写入 `noop=true`。
- Provider API 日志改为独立数据库 Session 写入，避免日志写入提前提交业务数据。
- 历史 `index_daily` 回填改为按指数代码和日期区间批量拉取，减少 Tushare 请求数量。
- `daily` 不再同步申万行业分类和行业成分；行业基础信息只由 `sync-basic` 独立维护。
- `backfill` API 去掉 `evaluate_signals` 含义，拉取原始数据和信号评估彻底分离。
- 当前 Raw 完整性检查尚未扣除停牌股票，expected 股票池按上市/退市日期判断；停牌数据留到 Milestone 9 以后扩展。

### 25.4 Raw 数据层最终收尾与封版（2026-09-02）

- `validate-data` 改为复用 `check_raw_completeness()`，与 `backfill` 使用同一套 Raw 完整性定义。
- `pass_days`、`warning_days`、`error_days` 按 `RawCompletenessResult.overall_status` 汇总：任一 Raw 数据集 ERROR 则当日 ERROR；无 ERROR 但任一 WARNING 则当日 WARNING；全部 PASS 才是 PASS。
- `validate-data` API 进度增加当前四类 Raw 数据集状态和当日整体状态，方便定位是哪张 Raw 表导致异常。
- CLI `validate-data` 成功后显式提交质量结果，异常时回滚。
- 二次完整性校验只更新覆盖率、状态、缺失和无效字段信息，不覆盖 `sync_daily()` 首次采集写入的 `duplicate_count/null_count`。
- Raw 核心字段质量已纳入有效行判断：复权因子必须非空且大于 0，指数收盘/昨收必须非空且大于 0，每日指标只要求 close、total_mv、circ_mv 三个核心字段。
- 字段无效记录会写入 `data_quality_daily.issue_codes.invalid_count/invalid_codes`，无效代码最多保留 100 个。
- 申万行业成分当前批次 `is_new=Y` 空结果直接失败并携带 L1 行业代码；历史批次 `is_new=N` 空结果允许。
- Raw 数据层在 Milestone 8 范围内封版，后续进入 Milestone 9 可交易性数据，不继续扩展本轮数据拉取架构。

### 25.5 自动运行与可靠性优化（2026-09-04）

本轮按《ssh_stock 数据自动运行与可靠性优化任务书》完成 P0/P1，目标是让已有 daily/scheduler 从“能定时跑”增强为“能长期无人值守并自动补漏”。

- `DailyJob` 新增 RawCompleteness Gate：四类 Raw 表同步后先检查 `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily` 完整性，并把各 dataset 状态写入 `job_run.job_metadata`。
- Raw Gate 遇到 ERROR 时，`DailyJob` 直接失败并禁止进入因子、市场、行业、趋势和信号计算；WARNING 当前允许继续，以兼容 Milestone 9 前尚未扣除停牌股票的口径。
- 新增统一任务互斥 Guard，API、Scheduler 和 CLI 的核心数据任务入口共用，避免 `daily`、`sync_basic`、`backfill`、`recalculate`、`validate_data` 并发。
- 新增 stale job recovery：超时的 `QUEUED/RUNNING` 任务会自动标记为 `FAILED`，避免断电或进程崩溃后永久阻塞新任务。
- Scheduler 改为按 `app.timezone` 取当前日期，并正确解析 `daily_cron` 的工作日字段，默认周一到周五 18:10 触发。
- Scheduler 触发后执行 Catch-up：发现最近少量漏跑交易日或 Raw 不完整交易日后，先逐日执行 Raw-only 修复，再统一向后补算；不对 Raw 缺口逐日复用完整 `DailyJob`。
- Catch-up 受 `max_catchup_trade_days` 保护，缺口过大时不自动大规模回填，提示用户手动执行 `backfill` 和 `recalculate`。
- Scheduler 会 refresh 最近 `refresh_recent_trade_days` 个交易日，用现有 NULL 保护和 dirty range 机制识别 Tushare 历史修订。
- `BackfillJob` 的 `index_daily` 区间拉取失败时不再直接拖垮任务，而是记录 warning 并降级为逐日指数拉取。

本轮没有修改 Raw 表结构，没有新增 Alembic migration，没有扩展 suspend、涨跌停、历史 ST 等 Milestone 9 数据。

### 25.6 自动运行最终收尾与封版（2026-09-04）

本轮完成《ssh_stock 数据自动运行最终收尾任务书》的自动运行收尾项；后续由 Milestone 8 最终封版任务补足 P1 retry 和 Analysis Complete 强校验。不扩展 advisory lock、heartbeat、startup catchup，也不进入 Milestone 9。

- RawCompleteness Gate 和跨表质量 Gate 在判定 ERROR 后，会先提交 `data_quality_daily` 证据，再把任务置为 FAILED，确保页面和排查脚本能看到 ERROR 明细。
- Catch-up 不再只用最新 `stock_state_daily` 日期判断是否已完成，会区分 `raw_required_dates`、`analysis_required_dates` 和 `refresh_dates`。最终封版口径下，Raw / Analysis 使用同一候选窗口逐日分类；Raw 完整但分析缺失时只计算，不重新访问 Tushare，Raw 缺失时才补 Raw 并继续计算。
- 分析完整性至少要求 `stock_factor_daily`、`market_daily`、`sector_factor_daily` 和当前 `algo_version` 的 `stock_state_daily` 同日存在。
- 最近交易日 refresh 改为 Raw-only，只同步 `stock_daily`、`stock_adj_factor`、`stock_daily_basic`、`index_daily`，不重复同步 `stock_basic`，不复用完整 `DailyJob`。
- Raw-only refresh 后如果发现可修复 dirty range，会自动从最早 dirty start 重算到最新 Raw 交易日；成功标记 `RESOLVED`，失败标记 `FAILED`。

### 25.7 Milestone 8 最终封版（2026-09-04）

本轮按《ssh_stock Milestone 8 最终封版任务书》只完成 2 个 P0 和 2 个 P1，不继续扩展 Raw/Scheduler/Job 架构，不提前开发 Milestone 9。

- `run_recalculation()` 在趋势状态计算后、信号评估前执行范围 Cross Table Quality Gate，覆盖 `start~end` 内所有交易日；任意 ERROR 会先提交 `data_quality_daily` 证据，再把任务置为 FAILED，并跳过 Signal Evaluation。
- Catch-up 的 Raw / Analysis 判断改为同一候选窗口逐日分类，候选范围为最近 `max_catchup_trade_days` 个 open_date。Raw 不完整进入 `raw_required_dates`；只有 Raw 完整才允许进入 Analysis 判断；窗口外历史缺口不自动处理。
- FAILED dirty range 在 `retry_count < dirty_max_retry_count` 时可被 Scheduler 和 API 的 dirty repair 再次拾取；超过上限保持 FAILED，并提示需要人工介入。Retry 成功后标记 `RESOLVED`。
- Analysis Complete 增加当前 `config_hash`、`factor_v1/market_v1/sector_v1`、当前 `algo_version` 和 `factor_vs_daily` / `state_vs_factor` 覆盖率 PASS 校验，不再以单表存在行作为完成依据。

Milestone 8、Raw 数据层、数据拉取层和自动运行层正式封版；后续需求进入 Milestone 9。

### 25.8 Milestone 8 最后一项历史一致性封版（2026-09-08）

本轮只修复历史 Raw 缺口补回后的向后计算一致性，不扩展 Raw、Scheduler、Job 架构，也不提前开发 Milestone 9。

- Catch-up 对 `raw_required_dates` 逐日执行 Raw-only 同步和 RawCompleteness Gate，不运行完整 `DailyJob`；任意 ERROR 先提交质量证据，再终止本次 Catch-up。
- 全部 Raw 缺口通过后，合并 `raw_required_dates` 与 `analysis_required_dates`，以最早修复日期为 `recalc_start`、数据库最新 Raw 交易日为 `recalc_end`，统一且只执行一次 `run_recalculation()`。
- 向后重算直接由 Catch-up 分类结果触发，不依赖补回的新 Raw 行是否生成 Dirty Range。
- Recent Refresh 在统一重算之后执行，并排除本轮刚完成 Raw 修复的日期；Refresh 后的 Dirty Repair 保持原有逻辑。

至此 Milestone 8、Raw 数据层、数据拉取层、Catch-up 和自动运行层正式 DONE；后续开发进入 Milestone 9 可交易性数据。

### 25.9 全量优化 Phase 1：衍生结果一致性（2026-09-15）

- 因子、市场、行业热度、当前算法版本的状态和信号范围重算采用 authoritative replace-slice，scope 内本次不再生成的旧结果会被删除。
- 仍成立的信号通过自然键更新并保留原 `signal_id`；删除失效信号时，关联 `signal_forward_eval` 由数据库外键级联删除。
- 禁止使用“整段先删除再全部插入”的实现，避免破坏仍有效信号的标识和研究数据引用。

### 25.10 Milestone 9 Phase 2：PIT 可交易性（2026-09-15）

- 产品新增历史 ST、停复牌、涨跌停价格三类按日 Raw 数据，并形成统一的 `stock_trade_status_daily`。
- 长短线候选资格必须依据目标交易日的 PIT 状态；当前股票名称不得参与历史 ST 判断。
- 可交易定义为当日有效上市且未停牌；ST 是策略资格过滤条件，不等同于不可交易。涨停/跌停收盘作为独立状态展示和后续策略输入。
- 数据完整性日历和任务 Gate 扩展到七类 Raw 数据；`stock_daily` 的 expected universe 扣除当日停牌股票。
- 2000-01-01 以前不具备官方 ST 历史覆盖，界面和数据层必须表达“未知”，不得显示为“非 ST”。

### 25.11 Phase 3：Provider 与基础信息可靠性（2026-09-15）

- 股票基础信息按状态和交易所分片，避免单次全市场响应截断；核心 L/D 数据不完整时任务失败并展示具体分片源错误。
- 行业成员历史有效期禁止推测；当前关键记录缺生效日时基础信息任务失败，防止错误 PIT 数据进入后续计算。
- 行业元数据采用停用而非删除，历史分析仍可引用旧行业。
- 基础信息支持每周自动刷新；新增只读 Provider smoke-test，为代理参数、返回类型和字段契约提供上线前验收入口。

### 25.12 Phase 4：版本口径一致性（2026-09-15）

- 总览、股票池、个股概览和系统数据覆盖只展示当前算法版本/当前配置的有效结果，历史版本不得提高当前完成度。
- 系统接口 meta 暴露 `algo_version/config_hash`，便于界面和问题排查确认当前口径。
- 状态与信号结果具备计算版本、配置哈希、任务运行 ID 和计算时间，可从用户可见任务追踪到具体结果批次。

### 25.13 Phase 5：自动运行与恢复（2026-09-15）

- 长任务提交与执行解耦，API 接收成功仅表示任务已持久化排队；刷新页面或重启 API 不会丢失 QUEUED 任务。
- 任务详情展示 Worker 标识和最近 heartbeat；Worker 中断后的超时任务会标记失败，可重新提交。
- Dirty 补算处理中断后自动进入现有重试机制。所有任务入口使用数据库原子互斥，避免重复拉取或重复补算。

### 25.14 Phase 6：研究评价 v2（2026-09-15）

- 默认以信号下一交易日开盘作为研究入场价，收益周期按市场交易日固定，不因个股缺行情产生幸存偏差。
- 研究结果区分可执行与不可执行样本，并保留停牌、涨停买入、跌停卖出等原因；不可执行样本不伪造价格。
- MFE/MAE 使用复权最高/最低价。统计支持样本数、可执行数、均值、中位数、胜率、P25/P75、MFE/MAE，并可按评价版本和入场口径筛选。
### 36.20 Phase 7：部署、CI 与依赖锁定（2026-09-15）

- Docker 运行单元明确拆分为 PostgreSQL 17、一次性 migration、FastAPI backend、DB-backed worker 和 APScheduler。
- PostgreSQL 通过 `pg_isready` 判定健康；migration 成功后才允许业务进程启动，避免旧 schema 运行。
- `/health` 同时代表 API 可响应和数据库 `SELECT 1` 成功；数据库异常时返回 HTTP 503。
- 容器服务启用自动重启，任务执行仍以 PostgreSQL `job_run` 为唯一队列，不引入 Redis、Celery 或 Kafka。
- GitHub Actions 在 PostgreSQL 17 service 中执行真实 Alembic 升级、完整后端测试、Ruff 和前端构建。
- 新增 `requirements.lock` 固定当前验证依赖，其中 Tushare 固定为 `1.4.29`；代理私有字段由单一 Provider 方法封装并进行 SDK 兼容性检查。

### 25.16 基础平台最终一致性收尾（2026-09-16）

- ST、停牌和涨跌停 Raw 改为按交易日权威快照对账，成功空结果会清除旧事件记录并生成 PASS 质量证据。
- 日线 expected universe 统一为 PIT active 减 suspend=S；Daily、Backfill、CatchUp 的同步顺序保证停牌数据先于日线覆盖率判断。
- Recalculate 新增七类 Raw 前置 Gate，缺少 Milestone 9 质量证据时不允许进入 TradeStatus 或因子计算；因子阶段向前扩展最多 250 个开市日预热当前配置上下文。
- API、Scheduler 和核心数据 CLI 只入队，QUEUED 任务只由 Worker claim；CatchUp 同步子任务直接以 RUNNING 创建。
- 当前分析身份覆盖 Factor、Market、Sector、State、Signal 的固定计算版本、当前配置哈希和当前算法版本，页面默认查询不会混入旧配置结果。
- Signal Eval V2 的 NEXT_OPEN 收益改为入场后第 N 个市场交易日，MFE20/MAE20 从入场后的第 1 到 20 日计算。
- 完整 SW 成员快照成功后清除已消失的历史错误成员；Provider 任一分片失败不执行 reconciliation delete。
### 36.21 Phase 8：性能与可维护性（2026-09-15）

- 个股 realtime-kline 改为本地优先，并返回 `local/tushare/mixed` 来源；只有交易日历显示存在本地缺口时才访问 Provider，回退结果不入库。
- 默认业务日期按 `Asia/Shanghai` 生成，不再依赖服务器本地时区的 `date.today()`。
- Backfill 指数历史区间按两年分块；区间失败继续逐日兜底，指数全区间完整性使用单次批量 SQL 预检。
- Provider 重试区分瞬时网络问题与永久业务错误，token、权限、参数和积分问题立即失败并保留原始异常。
- 日线重复主键等 Raw ERROR 在任务失败前先持久化 `duplicate_count/null_count/issue_codes` 证据。
- 前端拆分 Dashboard、StockPool、SectorHeat、DataQuality、JobCenter、Research 六类组件，保持原有页面行为和视觉样式。

### 36.22 Milestone 10：热点题材与机会发现（2026-09-17）

- 保留申万行业，新增独立的同花顺 Concept Theme；完整成员历史从系统实际采集的首份 PASS 快照开始，达到质量阈值的 WARNING 仅对成功题材提供局部成员证据，禁止当前成员回填历史。
- 题材榜综合超额收益、成员广度、RPS、资金、涨停强度和换手活跃度；缺失增强源时按可用权重归一化，覆盖不足 50% 不输出 Heat。
- 新增左侧反转池（S1/S2）、新右侧确认池（S3）和趋势强股池（S4/S5）。趋势池分开展示趋势质量、当前位置和过热风险。
- 首页形成热门行业、热门题材、左侧反转、新右侧确认、趋势强股五个观察区；题材详情支持成员状态分布和历史日期查询。

### 36.23 Milestone 10 收口（2026-09-17）

- CatchUp 完整性增加 ThemeFactor 与 Opportunity：Theme 源 PASS/WARNING 时要求当前机会配置哈希的 ThemeFactor，当前 State 存在时要求同哈希、同算法版本的 Opportunity。
- Theme Daily ERROR 不产生或覆盖 ThemeFactor；WARNING 可计算并展示 `source_coverage`。`data_coverage` 仅描述 Heat 特征可用比例，完整时为 1.0。
- Theme 三类日频 Raw 使用成功快照权威对账，新增、修订和 stale 删除均触发 Dirty Repair；源错误保留旧数据。
- Theme Catalog 日更，成员周更。成员接口返回有效 `is_new` 标志时只保存 Y，保证历史 PIT 不包含已退出成员。
- 系统日历新增 CORE_COMPLETE、OPPORTUNITY_COMPLETE，数据覆盖页同时展示 Theme Daily、ThemeFactor 和 Opportunity。
# Milestone 10 历史正确性补充（2026-09-21）

历史题材 Board 范围优先以 `list_date` 为下界，仅在其缺失时以系统首次观察日 `first_seen_date` 为保守下界；有值的 `last_seen_date` 为上界，当前 active 状态不能抹掉历史数据。成员 PIT 的完整全量语义从第一份质量 PASS 快照开始；达到阈值的 WARNING 只对已返回题材可用，缺失题材保持未知。首次运行前已永久下架且不可发现的题材无法恢复。ThemeFactor 完整性以可信源当天实际落库的 ThemeDaily 行数为分母，不使用可能含 extra 代码的源返回总数。CatchUp 对缺失或失败的历史题材原始数据独立重试，权限不可用允许降级。资金三日净额要求连续三个可信交易日；左侧首次强信号要求上一真实交易日存在。STARTING/DIVERGENCE 阈值在机会配置中显式维护。

`ths_member` 单题材返回达到 6000 行时记录可能截断警告；6000 是当前代理侧经验保护阈值，并非官方最大行数。成员快照按题材分片隔离，最终状态由结构校验和题材覆盖率判定，单个警告不再无条件丢弃全部正常题材。Theme 修复失败不得过滤已判定需要补算的 Opportunity/Core 日期。

## Milestone 11：历史效果验证（2026-09-22）

- 新增独立 Research Validation Layer，以历史 Opportunity、Theme 和 State 快照评价 Left、Right、Trend、Position 与 Theme，不自动调整生产参数。
- 股票以 T+1 开盘、题材以 T+1 收盘为入场；评估 5/10/20/60 个后续市场交易日的绝对收益、Benchmark 超额收益和 MFE20/MAE20，并分别展示成熟、可成交、收益样本分母。
- 左侧按阈值穿越重建事件，右侧追踪 S4+/S5 转化和失效；TopN、热度桶、位置风险、市场环境均是事件级分组研究，而非组合回测。
- 研究任务独立于生产 Daily/CatchUp，结果逐行持久化并在未来数据成熟后幂等更新；提供 CLI、调度、REST API 和总览内研究工作台。

## Milestone 11.2.3：Raw 与 Theme 快照可靠性（2026-09-23）

- 涨跌停价同步只持久化当日目标 A 股 Universe。Provider 额外证券不进入 `stock_limit_daily`；`POSSIBLE_TRUNCATION` 在目标覆盖率合格时记录为 `WARNING`，不单独中断历史 Backfill。
- 当天收盘数据尚未形成时，任务显示 `EOD_NOT_READY` 并保留已完成历史数据；历史交易日空数据仍按 `DAILY_EMPTY/ERROR` 处理。
- THS 成员单题材空结果或异常额外重试一次，失败题材进入隔离清单。整体覆盖率不低于 95% 且无缺失时为 `PASS`；存在局部缺失或覆盖率在 90% 至 95% 之间时为 `WARNING`；低于 90% 或结构错误为 `ERROR`。
- 可用 partial 快照只服务正常题材。缺失题材不得显示 0 成员或 0 breadth，成员相关字段保持未知；审计仍只把 `PASS` 视为完整快照。
- 同日重跑只能提升快照质量：完整快照不会被临时 partial/error 覆盖，上游恢复后 partial 可自动升级为完整快照。
- 成员接口合并多个题材后，`is_new` 必须逐题材解释；有 Y/N 的题材过滤历史成员，全空题材保留全部返回成员，避免误报 missing。
- 涨跌停价目标股票 Universe 为空属于上游前置条件错误，任务必须失败且不得删除该日已有数据。
- 当日 EOD 延迟任务保留成功状态，但进度展示为历史交易日实际完成比例而非 100%，并明确提示今日 EOD 待更新。
- IPO 无涨跌幅限制是合法行情语义，不是质量退化：SSE/SZSE 上市起前 5 个交易日、BSE 上市首个交易日的 Provider 特殊涨跌停值计入 `stk_limit` 覆盖率，并保留原始值和可追溯原因。
- 系统不得仅根据 `99999.99/0` 猜测 exemption。上市日期、交易所与连续交易日历不能共同证明时仍按非法涨跌停值阻断；采集校验和存量 RawCompleteness 使用同一规则。

## Milestone 11.3：安全访问、可信研究与可运维部署（2026-09-24）

- 系统提供单管理员登录、退出、当前用户、强制首次改密和服务器 CLI 密码重置；除健康检查和登录外，所有数据、任务和研究功能必须登录后访问。
- 页面由 Nginx 提供并同源代理 `/api`，Compose 一次启动 migration、backend、worker、scheduler、frontend；数据库继续使用外部 PostgreSQL 17。
- 数据页显示 Worker 心跳、活跃任务、队列数量、调度时间和 Raw/分析/机会最新日期；排队任务可立即取消，运行任务在安全点取消。
- Analysis Identity 排除 Raw 质量和 Provider 运行参数，避免无关配置变化导致 Derived 全量失效；涉及因子、趋势等分析语义的配置变化仍必须产生新 Hash。
- 题材详情与实际因子计算使用同一成员快照，partial 快照必须明确提示。历史研究只使用真实历史成员区间或当时已存在的快照，并记录上下文是否可用及覆盖率。
- Research 自动任务只在 Raw、状态和机会池都更新到最近应有交易日时运行；不得研究落后的生产快照。
- 本里程碑不调整 Left/Right/Trend/Opportunity 权重、阈值、S0-S6 定义或 Research thresholds。

## Milestone 11.3.1：Theme PIT 与运行正确性收尾（2026-09-24）

- 同一历史交易日的题材成员由统一 Resolver 提供给 ThemeFactor、Opportunity、题材详情、机会筛选和 Research；返回 INTERVAL、SNAPSHOT、INTERVAL_SNAPSHOT 或 UNAVAILABLE 口径及覆盖率。
- 未知退出状态的区间只保留诊断，不作为可靠 PIT；已明确结束的区间优先于旧快照，防止退出成员重新出现。
- 当前 ThemeFactor/Opportunity 必须同时匹配生产策略身份；仅 opportunity hash 相同但策略 hash 过期的数据不展示、不计质量完整性，也不能触发 Research。
- 运行中任务只在实现安全检查点的三类任务上允许取消；Dirty Repair 取消后可再次执行且不消耗失败重试。
- 前端默认业务日期和所有容器显示时区统一为 Asia/Shanghai；“心跳”明确表示最近任务心跳，不声称 Worker 进程存活。
## Milestone 12.1 安全加固（2026-09-25）

生产配置不再允许默认或弱管理员密码，也不允许关闭安全 Cookie。登录增加轻量失败锁定，所有失败使用统一凭据错误；认证 Session 活跃时间采用节流写入，默认十分钟更新一次。

## Milestone 12.2 Research V2 正确性（2026-09-25）

研究结果新增目标日持仓市值收益、延迟可执行退出、退出延迟与交易成本后的净收益。原可执行 gross 收益含义保持不变。Analytics 和页面同时展示可执行收益、持仓市值收益和延迟退出收益，明确报告不可退出比例，避免跌停或停牌样本被排除后产生乐观偏差。

## Milestone 12.4 Realtime Kline 优化（2026-09-25）

实时 K 线外部请求纳入统一 Provider 日志。系统按股票有效上市区间和 PIT 停牌状态判定应有交易日，只查询合并后的缺失区间，并对同一代码与区间提供短期进程缓存；返回数据仍不写入 Raw 仓库。

## Milestone 12.5 服务可靠性（2026-09-25）

系统可独立观察 Backend、Worker、Scheduler 和数据库状态，不再用最近任务心跳推断空闲 Worker。收盘数据尚未就绪时，Scheduler 会在当日晚间按固定窗口幂等重试；数据与当前版本分析完成后，同一检查链继续触发 Research 刷新。

### 运行可靠性修复（2026-10-18）

任务状态继续每 5 秒轻量轮询，但慢请求不重叠。历史覆盖率与日历统计独立刷新：
只有任务进度变化时才需后台更新，普通刷新至少间隔 60 秒；任务到达终态后再刷新一次。
统计失败明确可见并节流重试，不能伪装为最新空结果；退出或卸载后不显示旧请求结果。
单个任务心跳超过配置阈值时显示“心跳超时，状态待确认”，保留数据库原状态及所有操作入口；
查询不得写 FAILED，也不把心跳失联误称为完成。Worker 断线后可恢复队列轮询，
但不自动续算或重放已领取/失败任务；旧任务仍由原超时恢复机制确认终态，再由用户显式重试。
补算异常先回滚当前未提交事务，再保存失败证据；不得撤销已提交阶段，也不得用失败记录异常掩盖首因。

## Milestone 12.6 工程可维护性（2026-09-25）

系统启动时必须拒绝包含未知字段的 Strategy 配置，CI 必须同时验证后端覆盖率、前端覆盖率、数据库迁移和容器构建。生产 Python 容器以无特权账号运行，降低容器进程被利用后的宿主风险。上述约束不改变股票池、因子、状态机或机会评分语义。

## Milestone 12.7 Research 与调度正确性（2026-09-25）

Research V3 统一股票退出完整性规则，在停牌日以目标日前最近有效价格估值，并保留估值来源日期。研究批次必须覆盖最大 Horizon 及延迟退出窗口。自动调度对同一交易日和同一研究身份只允许一次成功执行，身份变化或人工操作仍允许重算。研究统计区分可执行、持仓市值、最终可退出和净收益样本，并单独报告真实延迟比例。

## Milestone 12.8 Research 边界正确性（2026-09-25）

Research V4 区分停牌、非活跃和普通行情缺失，自动刷新完整覆盖 Next Open、60 日 Horizon 与 5 日退出搜索。明确停牌日的 MFE/MAE 使用前一有效收盘价估值，其他缺失仍保持未知。研究工作台增加最终退出未解决率，用于识别搜索窗口结束后仍占用资金的尾部样本。

## Milestone 12.8.1 Research 正确性收尾（2026-09-25）

Research V5 统一入场与退出的状态优先级，并将最终退出区分为成功、完整观察后未解决、尚待观察三种状态。自动 Research 必须确认整个回刷窗口的生产分析完整，窗口中间存在缺口时不得启动替换式写入。目标日处于退市日之后时不得沿用退市前最后成交价；具体退市结算与损失规则由 M13 Execution Rule 定义。

## Milestone 12.8.2 Research 最终退出状态（2026-09-26）

Research V6 将最终退出固定为 SUCCESS、PENDING、UNRESOLVED、DATA_INCOMPLETE 四种可审计状态。成功与未解决组成完成观察分母；待观察和数据不完整均不作为失败。题材来源暂不可用时跳过对应日期并保留已有研究结果，不得影响股票 Research。

## Milestone 12.8.3 Research 输入可信度收尾（2026-09-26）

Research V7 将第一可退出日定义为可证明的路径结果：若首个可执行日前出现行情、交易状态或价格缺口，最终退出状态为 DATA_INCOMPLETE，后续价格不得覆盖该结论。Opportunity 与 Theme 的手工批处理都使用生产覆盖质量门禁，ERROR 日期只跳过、不进入 replace-slice，避免部分生产数据删除已有完整研究结果。

## Milestone 13.3 Rebalance and Accounting Ledger (2026-09-30)

Portfolio targets are converted from signal-day weights to legal share quantities using signal-day Raw close and close total assets. Existing pending orders are reconciled before deterministic child orders are created for the next real trading-day open. The daily new-position cap applies only to the first new BUY for a zero-position code.

Persisted fills are the only accounting input. Daily cash, holdings, available quantity, moving-average cost, realized/unrealized PnL, valuation source, and NAV are rebuilt from the prior close snapshot. Missing active prices, inactive holdings, and unsupported adjustment-factor changes fail closed. Public run orchestration, performance statistics, corporate-action settlement, PAPER/LIVE, and Broker access remain out of scope.

## Milestone 13.2.1 Execution Integrity（2026-09-29）

模拟执行身份升级为 `execution_v3`，固定使用 `LIMIT_AT_OPEN` 数量口径。沪深主板、创业板、科创板和北交所分别执行 100 万、30 万、10 万和 100 万股的单笔申报上限；超限订单直接以 `MAX_QUANTITY_EXCEEDED` 拒绝，不自动拆单或缩量。历史或异常的 NULL 数量订单只影响自身，记录 `INVALID_QUANTITY` Attempt 后继续处理同批合法订单。数据源缺口仍保持整批 fail-closed。本阶段不提供 Rebalance、Position/NAV Accounting、公开运行接口或 Broker 接入。
## Milestone 13.3.1 correctness closeout (2026-09-30)

- New backtest definitions use Portfolio v3, Execution v3, Accounting v2, and Backtest Engine v5. Older definitions remain visible but cannot be resumed by current write services.
- A trading day cannot execute orders until its exact prior open-day account snapshot, held-stock status, and adjustment factors pass validation.
- Rebalance retries are idempotent only when the canonical target and closing account inputs are identical. Conflicting same-day inputs are rejected without changing pending orders.
- Existing-position targets are not rounded as new positions. An illegal small adjustment is retained as an unmet economic target and is not represented as executed exposure.
## Milestone 13.3.2 ledger consistency closeout (2026-09-30)

- New definitions use Portfolio v3, Execution v3, Accounting v3, and Backtest Engine v6. Older accounting v2/backtest v5 definitions remain visible but read-only.
- A Run always executes its frozen Portfolio, Execution, and Accounting configuration. Changing deployment YAML cannot silently change an existing Run.
- Previous-day NAV and position details must reconcile before OPEN. Missing position rows, inconsistent market value, or a material NAV mismatch stop execution without order mutations.
- NAV and RebalancePlan rows seal completed phases. Rebalance only accepts the persisted Close, and a sealed Plan prevents later fills from rewriting that day's account truth.

## Milestone 13.3.3 accounting precision and liquidation correctness (2026-09-30)

- Accounting output and persisted Position/NAV rows share one field-level Decimal normalization contract, preventing a valid close or rebalance from failing only because PostgreSQL rounded the stored value.
- Previous ledger validation covers weight, exposure, unrealized PnL, valuation source, adjustment factor, invalid numerics, suspended carry-forward valuation, and pure-cash accounts.
- Complete odd-lot liquidation follows the same quantity rules as Execution. Every generated child must be executable; an unsafe decomposition produces an explicit skip instead of an illegal order.
- Existing frozen identities remain unchanged. Runtime source-identity drift stays fail-closed, while compatible recovery orchestration remains outside this milestone.

## Milestone 13.4 完整回测运行器需求（2026-09-30）

- 用户可从 CREATED Backtest Definition 异步发起历史回测，并查询 Run、关联 Job、当前交易日/阶段、完成天数、进度及错误；重复提交不得产生多个执行者。
- 每个真实交易日固定执行 START_OF_DAY、OPEN、CLOSE、AFTER_CLOSE、DAY_COMPLETED。D 日收盘目标仅影响区间内下一开市日，末日不得执行或生成区间外交易。
- 系统必须持久化订单、尝试、成交、每日持仓、NAV、调仓计划与阶段检查点；阶段业务结果和完成检查点保持原子一致。
- 取消只在安全阶段边界生效并保留完成结果。FAILED/CANCELLED 只有经过显式恢复审核才能重新进入 RUNNING；心跳超时不得自动重放。
- 恢复审核必须验证冻结配置、算法/来源身份、输入指纹及账本证据；历史数据漂移、检查点与业务结果冲突、或无法证明安全时拒绝恢复并返回明确错误。
- READY 空候选是合法空目标；INCOMPLETE/UNAVAILABLE 阻断运行。回测执行不拉取、不重算、不改写上游历史数据。
- 提供 NAV、持仓、订单/尝试/成交的 run_id 隔离分页查询。复杂绩效归因、风险指标、PAPER/LIVE、券商和 Agent 不属于 M13.4。

## Milestone 15.1 策略实验基础需求（2026-10-05）

- 用户可以用一个固定日期区间、初始资金、Benchmark 与 Portfolio 参数 Grid 创建实验。允许调节的参数固定为候选最低分、Top N、最大持仓数、单仓上限、最低现金比例和每日最大新开仓数。
- 省略的参数继承当前 Base Portfolio Config；系统必须显示并持久化每个 Trial 的完整有效参数，不能只记录请求 delta。重复、空、非 finite、越界或跨字段不一致的 Grid 整体拒绝。
- Experiment Create 必须原子创建 Definition 和全部 Planned Trial，但不启动回测。Experiment Start 才原子绑定所有 Child Backtest Run，随后通过既有 M13 队列逐个派发。
- 同一定义允许重复创建，但 definition hash、parameter-space hash、Trial parameter hash 与 Portfolio config hash 必须跨机器、请求键顺序和创建时间稳定。
- 用户可以查询 Experiment 派生状态、完成比例和各状态计数，分页筛选 Trial，并在单 Trial 详情查看 Child Backtest progress。Trial 状态必须来自 Child Run，不维护第二份执行状态。
- 重复和并发 Start 必须幂等。任何 Trial 物化失败都回滚整个 Phase A；Runtime Strategy/Opportunity Source Identity 漂移时不得创建任何 Run 或 Job。
- 用户可以取消 Experiment。系统先保存全局停止门，再安全取消 active Child Run；已成功、失败或取消的事实保留，未物化和未派发 Trial 不再启动。
- M15.1 不包含自动 M14 评估、排名/最优策略、Pareto、非 Grid 搜索、样本外验证、Walk-forward 或前端实验工作台。

## Milestone 15.3 Walk-forward / OOS Validation 产品需求（2026-10-08）

- 用户可以创建 Rolling 或 Expanding Walk-forward Study，明确训练交易日数、测试交易日数、日期范围、初始资金、Benchmark、六参数搜索空间和 Evaluation Policy。系统只使用真实开市日并只生成完整窗口。
- 创建 Study 时系统冻结全部研究输入与算法身份，展示稳定 definition hash、calendar hash 和窗口计划；后续修改部署配置不得改变已创建 Study 的含义。
- 用户通过有界 `advance` 推进 Study。系统按窗口依次复用 M15.1 创建/启动训练 Experiment，等待其终态，再复用 M15.2 产生或读取精确 Evaluation Artifact。
- 每个窗口只采用 rank 1 selected in-sample research candidate。若没有可行候选，系统明确记录原因并停止该窗口后续流程，不能偷偷选择 rank 2 或默认参数。
- 系统为选中参数创建独立 OOS Backtest Run，测试日期必须与窗口完全一致，初始账户独立。运行完成后只接受精确匹配的 M14 四阶段结果；缺少结果时 readiness 必须说明缺口，而不能自动补算。
- 所有可验证窗口准备完成后，用户可异步提交 Validation。重复提交在同一稳定 source identity 下必须幂等；历史 Artifact 永不覆盖，源证据变化时产生新的 identity。
- Validation Detail 提供逐窗口训练/OOS lineage、逐日拼接收益/NAV/Benchmark/相对 NAV、总收益、年化收益、最大回撤、N-1 样本波动率、Sharpe、训练到 OOS 的退化度、告警及六参数稳定性。
- 用户可取消 Study、查询动态状态/进度、窗口详情、Validation 历史和稳定性。取消只阻止新工作并复用下游安全取消语义，不删除已完成研究证据。
- M15.3 输出是研究证据，不是生产最优策略、自动部署候选、实盘推荐或收益承诺。

### M15.3.1 完整性收口（2026-10-09）

- 每个 Validation Window 必须提供可直接审计的 Train/OOS lineage；训练证据必须来自选中 Evaluation 已钉住的 M14 Bundle，并与冻结训练交易日集合逐日一致。
- 用户可查看完整参数组合及逐参数的相邻窗口切换次数/比例和确定性质量 warning。Warning 不构成部署判断。
- Study 取消是持久化 Stop Gate：尚未完成的 Validation Job 不得产生新 SUCCESS Artifact；既有 SUCCESS 历史证据保持不变。
- Readiness 必须指出第一个阻断窗口、Train/OOS scope、缺失阶段和外部动作；identity 不匹配必须明确拒绝且不建议覆盖快照。
- 所有接口位于 `/api/v1/portfolio/walk-forwards` 及其子资源。
## Milestone 16.1：只读研究 Agent 工具层

本阶段面向后续研究助手提供可审计、可复现的读取能力，而不是聊天产品或自动交易能力。系统固定提供数据覆盖、市场快照、行业榜、题材榜、机会列表、回测摘要、绩效摘要和 Walk-forward 摘要八个工具。所有结果包含来源身份、Evidence、Warnings 和 Readiness；无数据、未就绪、来源降级和版本错配必须明确区分。

本阶段不接真实 LLM，不提供买卖建议，不自动调参、下单、补算或修复数据，不读取真实持仓。网页现有单管理员登录是唯一授权边界。研究结果只表示历史或样本外证据，不得描述为收益保证或实盘建议。

### M16.1.1 Agent Reliability Closeout（2026-10-10）

- 已发布的三个 API、统一 envelope 和八个工具名保持兼容。目录中的 `max_records` 只表示顶层 `records` 上限；`data.coverage` 的 `dataset_coverage` 独立限制为最多 32 个数据集，Evidence、Warnings 和最终 64 KiB 序列化结果分别受限，超限时明确失败而不伪装成完整统计。
- `timeout_seconds` 是工具端到端软预算，只能在同步 handler 返回后观测并拒绝超时结果，不表示 Python 计算被抢占中止。单条 SQL 继续由 PostgreSQL `statement_timeout` 硬限制；两者使用不同错误码，部署层仍需提供 HTTP 超时。
- 新产生的 Evidence 使用 `evidence_version=v2`，区分业务定位符 `source_record_id` 与内容版本 `evidence_id`，并附带可选 `calc_run_id` 和确定性 `content_hash`。相同事实序列化稳定，来源身份或返回事实变化会形成不同 Evidence ID；历史字段继续保留。
- `performance.summary` 只接受无歧义的 Performance 身份，并用 M14 公共只读 Bundle 校验核对 Run、Performance、Risk、Trade 及存在时的 Period owner、状态、日期和来源身份。Period 在只读概览中仍可缺失，但必须返回降级 warning，不能描述为完整四件套。
- 默认 Registry 仍显式发布原八个只读工具，但不再用数量硬编码验证安全性；名称、版本、层级、只读属性和正向资源预算均须通过校验，客户端仍不能指定导入路径、SQL 或任意 handler。

## Milestone 16.2：证据化研究对话（2026-10-11）

- 用户登录后可创建、查看、继续和归档本人研究会话，通过自然语言询问现有数据覆盖、市场、行业、
  题材、机会、回测、绩效与 Walk-forward/OOS 结果。跨用户会话不可见。
- 对话功能默认关闭且不影响原八个只读工具。启用后，模型只能选择这八个工具，不能执行任意 SQL、
  网络访问、代码、文件、任务、回测、策略修改、下单或调仓。
- 每个答复展示结论、真实 Evidence ID 引用、证据日期、关键警告、工具摘要、消耗统计和 trace ID。
  没有可验证证据时必须返回 `INSUFFICIENT_EVIDENCE` 或追问精确 ID，不能补造行情、收益率或 UUID。
- 系统必须区分当前/历史日期、训练期/OOS、回测/实时事实及不同来源身份。错误质量、空结果、
  readiness 未就绪或版本冲突不能被描述为“策略已经验证有效”，历史收益不得外推为未来承诺。
- 同一会话同一时刻只处理一轮；同 request ID 幂等。上下文只取本人当前会话最近的有界消息，
  裁剪必须提示。Provider/工具/总时限和调用次数超限以安全错误结束，不留下 RUNNING 僵尸状态。
- 会话历史与精简工具审计可查询，但不保存模型密钥或原始大型工具结果。DELETE 是软归档，
  不删除上游 Evidence 或业务表。当前版本是同步 API，不要求流式 UI。

## Milestone 16.2.1：对话可靠性与证据完整性（2026-10-11）

- 用户的一轮提问只有一个端到端时间预算。模型重试、工具调用、缓存、审计和答复持久化均消耗该
  预算；超时后返回明确安全错误并把当前轮标为 FAILED，不能显示成功或长期停留在 RUNNING。
- 定量结论以 Claim 为最小验收单元。每个事实必须能够定位到本轮某个只读工具的具体记录字段，
  同时核对 Evidence ID、值、单位、交易日和实体。展示文本由服务端根据已验证事实重建，模型给出的
  错误收益率、回撤、排名、数量或日期不能借用一个真实 Evidence ID 通过审核。
- 推断必须有证据并显式标记；纯解释或澄清可以不引用，但不得包含未验证市场数值。旧式无 Claims
  定量回答安全降级为 `INSUFFICIENT_EVIDENCE`，顶层 answer/citations/warnings 保持兼容。
- 产品允许同一实体跨日期观察变化，也允许不同独立回测与训练/OOS 对比，但必须展示每个事实的日期、
  样本角色和可审计计算身份。身份或口径不足时不能给出收益优劣结论；训练结果不得描述成 OOS。
- 相同会话中的 request ID 仅代表同一规范化请求。相同内容的已完成重试直接返回保存结果；不同内容
  复用 request ID 返回 HTTP 409，不调用模型、工具或新增账单。历史 NULL hash 记录保持可读但不自动
  重放，以防把旧答案错误绑定到新问题。
- 本阶段不新增前端、工具、自动回测、策略写入、交易、外部检索或长期记忆；原八个只读工具及登录
  鉴权方式保持兼容。

## Milestone 16.2.2：研究证据同源与可信推断（2026-10-11）

- TRAIN/OOS 同源声称必须由持久化 Study、Window、Experiment、Selected Trial、Train Run、
  Validation 和 OOS Run 关系校验，不采信模型自报关系。链路不完整只能分开展示事实，
  关系冲突则拒绝比较。
- 独立回测对比必须显式产生 `COMPARABLE`、`CONTEXT_REQUIRED` 或 `INCOMPATIBLE`。
  不同日期、样本、benchmark、成本、滑点、初始资金或执行/会计假设必须告知用户；
  身份缺失、bundle 不完整或关键统计口径冲突时不得声称策略优劣。
- 定性推断必须引用已校验 FACT/COMPARISON Claim，并显式呈现限定措辞、不确定性与限制。
  推断不得新增未验证的收益率、价格、日期、排名或确定因果。
- 同一轮部分比较或推断被拒绝时，仍保留已验证事实并明示拒绝原因。原八个只读工具、
  API envelope、鉴权、幂等、Deadline 和历史会话保持兼容。

## Milestone 16.3：智能研究工作台（2026-10-12）

- 登录用户可以在“智能研究”页面管理本人会话、发送问题、查看工具轨迹和 Evidence v2 身份，并从股票池、行业热度和回测分析带入显式上下文选择器。
- 新增窗口级 `walk_forward.window_lineage` 只读工具，以 Study/Validation/Window 精确定位 Selected Trial、Evaluation、Train/OOS Run 与 M14 报告；缺失或身份冲突时拒绝结果，不触发补算。
- 回答明确区分全部验证、部分验证和证据不足。部分验证只展示通过的结论；拒绝项只展示 Claim ID 与原因码，不显示未验证金融数值。
- 比较视图展示字段、单位、日期、样本角色、比较状态和原因码。`INCOMPATIBLE` 不得生成优劣排名；TRAIN/OOS 必须标明训练期与窗口级样本外。
- 默认关闭 LLM 时页面明确提示配置状态并禁止发送，但仍可查看历史。工作台不保存 API Key，不提供自动回测、策略修改、数据任务或交易能力。
- 管理员可通过部署环境启用兼容 Chat Completions 的模型并设置地址、模型 ID、鉴权方式和 Token；默认关闭不要求密钥。启用只影响“智能研究”的问答，不改变数据拉取、衍生计算、股票池和回测流程。

### M16.3.1 工作台可靠性验收

- 用户断线、超时或丢失 HTTP 响应后仍可确认原请求结果；重试复用原请求标识，已完成请求不得重复调用模型或产生重复消息。业务拒绝、运行中、未知结果、完成和失败必须区分。
- 长会话默认展示最近消息，能够逐页加载全部历史；前插消息保留视窗位置，切换会话和返回工作台保留草稿与滚动位置。
- Evidence 支持明确 Run、股票、行业及 Study/Validation/Window 定位；旧证据或目标页缺乏所需身份时必须明确降级，不能静默跳转到其他结果。
- 401、409、模型关闭、总时限、工具超时、离线、刷新和会话切换均有受控展示。三态回答与脱敏拒绝原因继续保留；失败回答不得标为已验证。

## Milestone 16.4：不可变研究报告（2026-10-12）

- 登录用户可以把本人已完成、且至少含一个完整引用的 verified Claim 的助手回答冻结为研究报告。证据不足、失败、用户消息、未完成消息和其他 owner 的消息不能作为来源。
- 报告提供列表、详情、归档、Evidence 索引、限制/警告、事实图表，以及 Markdown/HTML 下载。报告创建后正文和来源身份不可编辑；归档不删除快照。
- `PARTIAL_VERIFIED` 可以生成报告，但必须同时展示未纳入 Claim 的脱敏原因。`INSUFFICIENT_EVIDENCE` 不允许生成。
- 报告声明快照级别为 `CLAIM_SNAPSHOT_ONLY`，明确原始工具 payload 未归档且无法从报告独立重放。没有完整时间序列时不得绘制或暗示完整 NAV 曲线。
- 报告比较固定输出 `COMPARABLE`、`CONTEXT_REQUIRED`、`INCOMPATIBLE`。仅第一种状态允许展示精确 Decimal 差值；后两种状态不得输出排名、赢家或无条件优劣结论。
- 所有 API 复用登录 Session 和 owner 隔离，跨 owner 统一 404；重复 request ID 的相同请求幂等返回，不同请求体返回 409。LLM 默认关闭时报告功能仍可使用。

### M16.4.1 报告比较正确性验收（2026-10-13）

- 多实体记录顺序不影响配对；同名不同完整指标、实体类别、单位或样本角色不得混合。同指标冲突重复必须明确告知，未匹配事实可安全并列展示，不能生成跨实体错配差值。
- 用户的比较意图由后端验证。相同主体历史观察允许不同日期与来源，但须展示上下文变化并关闭差值；缺执行/会计/成本/基准/样本日期集合的独立回测、缺真实冻结窗口血缘的 TRAIN/OOS 均拒绝优劣结论。
- 每个差值须有独立 `pair_status`、双方事实、日期、角色、Claim/Evidence 和来源身份。只有全局及逐项均可比时提供 `right - left`，其余状态不提供差值或排名。
- 详情、导出、比较和重复请求返回前核验原快照 Hash、元数据与冻结关联；损坏以安全 409 拒绝。旧报告/比较保持不可变，旧政策比较明显提醒并隐藏未经新政策验证的差值。
- 仅从语义、日期、角色和单位一致且逐点可核对的冻结事实绘制柱状图。缺真实时序不绘制线图，异常数据回退表格。手机布局与键盘使用须通过浏览器验收。

## Milestone 16.5 Evidence Archive（分阶段实施）

目标是对启用后新对话的真实工具证据进行冻结事实复核。归档完整/部分/不可用、Hash 完整性和逐 Claim 复核分别展示；不能将其描述为行情重拉、回测重算或算法复现。旧消息和报告保持快照级别且不回填。A 阶段先交付存储与捕获契约，用户可见功能须等待 B–F 完整验收。

B 的新对话归档必须与完成回答原子一致，异常/超限不能留下伪完整档案；重复 request_id 和网络丢失重试不得重复执行工具或调用模型。

## A4236 合成测量能力准备（仅离线）

本阶段不新增用户产品功能，不改“空间”的业务流程或生产查询。交付纯Mock安全合同、默认拒绝入口和能力缺口材料。
独立issuer/持久一次性消费/受信PG17 harness未配置时必须PARTIAL/BLOCKED；真实G1未授权且SQL=0。
prepared合成模型不能证明C0/C1稳态、cached结构、CPU可用、生产容量或因果。G2有效总8次仍待决，G3真实128点未授权。
验收包括AT01–36离线项、旧Reviewer假join真实异常回归、安全工件和新SHA既有CI；普通CI绿灯不授予G1执行权。

## A42361 适配器源码整改（不扩展产品）

只交付受限验签/事务/合成执行器/证据源码与离线验收，不改变“空间”任何用户功能。
完整owner/独立审计/隔离supervisor/部分创建回收仍缺，阶段PARTIAL/BLOCKED，不能宣称CODE_READY或物理G1。
AT01–40必须区分密码学、纯单元、故障模型与未授权物理NOT_RUN；G2总8和G3未授权保持不变。

### A42361 2026-10-26受控服务续作

仅补B接收/提交回执和probe前后两阶段租约/会话绑定，不增加“空间”产品功能或操作入口。
源码/离线测试不能代替控制库持久性、owner会话原始证明、独立清理及硬终止；整体继续PARTIAL/BLOCKED。
保持原预算、G1未运行/G2总8待决/G3未授权与所有生产/容量/性能/因果资格false。

### A42362 安全控制源码整改（未闭环）

仅推进独立审批/账本/恢复/审计与进程监督源码和离线故障合同，不改变“空间”业务或股票口径。
目标会话GUC方法保持METHOD_BLOCKED_NEEDS_PROTOCOL_DECISION；真实Owner、C/E/D接线、
审计存储及完整隔离监督仍有源码缺口，整体PARTIAL_OFFLINE_TESTED，不因测试数或CI成功宣称完成。
G1物理未执行、G2有效总8待决、G3未授权，所有生产/性能/容量资格false；不得部署或执行新探针。
实现与72项逐项证据层级见acceptance/a42362_closeout.md及a42362_test_traceability.md。

### A42363 G1 收尾开发验收范围

仅增加独立控制面源码、固定资源恢复、审计监督和离线证据验证，不增减“空间”业务功能。
W00–W13/AT01–AT88 按 L0、L1 与未经授权的 L2 分级报告；代码、模拟、安装、实机能力不可互代。
GUC 模板与 allowlist 变更必须另行批准。新旧协议和一次性记录不重写；物理 G1、G2、G3不自动启用。
实际源码状态、测试与仍未完成条目见 acceptance/a42363_closeout.md，不能以普通 CI 绿色替代。

### A42363 集中整改验收边界

仅整改独立控制面工程，不改变“空间”功能、业务 API、股票公式或策略。
单一身份、资源启动/就绪区分、未知 ACK、独立 E 与 D 发布先后均需回归；AT01–AT60
按 L0/L1/DB_MODEL_ONLY 与未授权 L2 分栏。源码尚缺完整 bootstrap/认证与安全卷回收时
保持 ENGINEERING_BLOCKED，不以测试数或普通 CI 提升资格。GUC 候选只在独立 ADR 中，
旧16SQL和有效总8次预热不变。见 acceptance/a42363_complete_closeout.md。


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
详见 [集中交付](acceptance/a42364_closeout.md)、
[能力矩阵](acceptance/a42364_capability_matrix.md)、
[运行恢复手册](acceptance/a42364_runbook.md)；本轮不改变业务应用部署方式。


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

A42365 不增加用户业务功能，不改变选股、回测、研究、PAPER 或任何前端流程。G1 工程验收尚未通过，不能据 L1/ordinary CI 认定已具备可用或物理合格的运行服务。

集中材料：[A42365 closeout](acceptance/a42365_closeout.md)。

## A42366 工程安全验收范围

本轮不新增“空间”用户功能，不改变选股、研究、PAPER、Raw 或业务补算口径。
整改工件发布、严格域接收、持久恢复和身份绑定；单元/Unix L1、独立平台审批与物理
验收分开记录。当前源码仍 SOURCE_PARTIAL_ENGINEERING_BLOCKED，缺少 Reviewer、
内核排他、native 完整计数及完整 root/RO 安装；不得因普通 CI 或模型成功标记物理通过。
逐项验收与遗漏见 [A42366 测试矩阵](acceptance/a42366_test_matrix.md)。

## BIZ-POLICY-01 补算身份可靠性

无关文档、测试、脚本提交及日志导致的 Git 审计变化不得误报业务计算政策漂移。
真实业务代码、配置、优化开关和冻结 Job 身份变化仍必须终止，失败候选不得替换已发布结果。
错误仍使用 CALCULATION_POLICY_CHANGED，并显示安全枚举原因；原冻结溯源保持可审计。
不新增界面或数据入口、不自动重试、不重拉行情，不将此正确性修复描述为补算提速。
现场重新验证需用户确认安全停止及部署后创建新 Job；G1 状态独立、仍源码部分阻断。
详见 [BIZ-POLICY-01 验收](acceptance/BIZ_POLICY_01_closeout.md)。


## BIZ-WORKER-02：心跳与安全人工对账（2026-10-28）

保留 BIZ-POLICY 的业务内容身份，Git-only 不作为计算漂移。心跳续租与进度 JSONB 使用
独立短事务，owner/token CAS、1s 锁/3s SQL 时限、单调进度和取消保持生效；失败不解锁未知 Writer。
新增只读 reconcile --dry-run；维护原语须独立核验所有执行者退出和提交确定，默认没有生产 authority。
历史冻结迁移待独立签署，旧 manifest/测试/工作流不改；CONTRACT_MIGRATION_BLOCKED。
百万级三轮容量因资源预检不足尚未执行，PERFORMANCE_OPEN / FIELD_NOT_RETESTED；
不得部署长补算或把隔离心跳回归表示为现场 57014 根因已关闭。
详见 [BIZ-WORKER-02 整改记录](acceptance/BIZ_WORKER_02_review.md)。


## WORKER-02 revision：运行观测闭环（2026-10-28）

独立 WORKER_DIAGNOSTICS_ENABLED 默认 false；普通 Worker 安装根任务诊断上下文，心跳期间及
成功/失败/取消后以独立短事务 owner/token CAS 合并快照，不能提交或回滚主计算的 pinned Connection。
有限标签/数值、128组/32事件；缺失为 NOT_INSTRUMENTED，FETCH 为混合耗时，嵌套阶段不可相加。
PG 会话登记真实 PID/backend_start/实例事实与固定角色/根UUID/token摘要；名字或空列表均非退出证明。
HEARTBEAT_DEGRADED 仅为通信诊断，不能替代执行状态、证明计算成功或自动释放 Writer。
新恢复审批时间/子身份拒绝保护不等于生产 authority 已安装；仍无普通维护 apply/force/unlock 入口。
历史合同审批缺失仍 BLOCKED、PR 保持 Draft；百万行三轮 RESOURCE_DEFERRED，现场 FIELD_NOT_RETESTED。
无新 schema/金融算法/生产 A/B SQL/优化开关变化；不部署、不操作云端或物理 G1。
产品边界、实证和剩余缺口见 [revision交付](acceptance/WORKER_02_revision_closeout.md)。


## WORKER-02-R2：迟到观察与恢复竞态（2026-10-29）

lease时间不回退，健康快照按规范UTC观测顺序CAS写入；迟到线程不能覆盖终态或最终
UNCONFIRMED，终态诊断须匹配实际任务状态。recent快照复制，缺失指标仍NOT_INSTRUMENTED。
三个真实队列根任务OFF/ON合成小输入验证财务发布等价并记录成本，默认开关不变。
内部恢复锁定root/账本并提交前再次核验authority；未知ACK仅新连接只读核对，不重放。
生产authority未安装、合同未独立签署、Linux全量及百万行矩阵仍阻断，现场未授权未复测。
不合并/部署，不改金融公式、生产A/B SQL、schema或历史合同。详见[R2交付](acceptance/worker02_r2/closeout.md)。

## WORKER-02-R4：恢复确认不得误报

本轮不增加用户功能或强制解锁入口。内部重复恢复在执行身份、审计收据、发布状态或子任务不一致时，
不得返回“已完成核对”；丢失提交确认时沿用新只读会话复核，不重放写操作。
正常已完成恢复只保留一次审计，诊断开关、业务数据与金融结果不变。
历史合同独立签署、生产 authority、完整回归及百万行容量均为独立门槛，未满足不得宣告可合并或部署。
本轮现场 FIELD_NOT_RETESTED，合并建议及验收见 [R4 结论](acceptance/worker02_r4/merge_readiness.md)。

## WORKER-02-R5：合并阻断证据收敛

本轮不新增用户功能，不改变补算、发布、人工恢复流程或生产权限。
两项全量失败只有获得因果证据及回归后才能关闭，单独或模块通过不能替代全量上下文验证。
保留原合同、完整回归、覆盖率、容量和现场门槛；缺审批或支持环境时明确 BLOCKED，不宣称可合并。
逐项结果及独立责任人见 [R5 验收](acceptance/worker02_r5/merge_readiness.md)。
