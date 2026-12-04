<a id="rss-b-phase-review-handoff"></a>

# RSS B阶段：治理正式发布及真实采集链路验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / GOVERNANCE_PUBLICATION_PENDING / B_NOT_STARTED / WAVE_CLOSED**。

2026-12-04负责人任务书确认：**GOVERNANCE-CLOSEOUT-01=REVIEW_PASS；CI-STABILITY-04=CLOSED；ENGINEERING_CI_HOLD=RELEASED**。八份治理文档8/8已独立审阅，历史内容保全；本次按授权准备正常提交和推送这八份文档，非治理源码、测试、依赖及安全阈值保持原身份。

发布前正式基准为 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2**。该SHA的Main47061952107 attempt2及三条辅助CI通过；8785 passed、0 failed、1原有skipped、90.04%仅属于该SHA。**新治理提交CI=PENDING，尚无新提交实际结果，不预填新SHA或将旧CI归属新SHA。** 历史attempt1失败保留，历史PG17根因UNCONFIRMED；RSS实际故障根因CONFIRMED、正式修复PASS。

下一执行步骤为本B阶段G1治理发布→G2新SHA四条工程CI→核对新SHA授权适用范围→新鲜D0→D1—D4→安全退出。原B_PLAN及历史准备副本原样保留；其“首次CI”旧门禁的接续依据为本轮负责人已审阅工程条件和新治理SHA实际CI，不改写原attempt1。新SHA如不在旧授权明确范围内，集中申请一次授权延续，资源数量及预算不增加。

**B=NOT_STARTED，D0—D4=NOT_MEASURED，B claim未创建、1200秒预算未启动。** D1前必须Git同步/CLEAN、新SHA必需CI通过、授权有效、新鲜D0通过及正式源码/固定镜像身份符合。仍限新1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷；无额外swap/新镜像/新网络/端口；总1200秒含创建及退出、至少200秒退出预留、最多3轮完整采样、单命令5秒/每轮共享10秒、原Lease等待10秒；失败停止、不替换、不补轮。原资源、证据、stash及backup ref保留。

**FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式性能准入与诊断兼容性分别验收；业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。本轮不开始正式性能波次或FACTOR-03。



---

## 发布前历史记录（原文完整保留，当前执行以上方入口为准）

<a id="ci-stability-03-final-handoff"></a>

# CI-STABILITY-03最终接续：保留未复现历史失败

正式基准afe15cf81b446d1fc0e23ae45ab4533d79d42be2；Main47061952107 attempt2完整SUCCESS，实际8785 passed/0 failed/1原有skip、90.04%，原PG17目标8.050秒真实PASS、同模块4/4。同SHA的A4-1（Run47061952024）、A4-2（Run47061952101）及Publication（Run47061952065）均为原attempt1 SUCCESS；唯一完整Re-run授权已消费，本轮没有再触发CI。Ruff、Alembic current=heads=0058_data_publication、Compose、Worker/原子发布、前端及最终聚合实际PASS，无强制步骤跳过；可选实验SKIPPED仍如实保留。

原Main attempt1失败和历史资源/证据/回执不改写，历史PG17失败未在本地或当前CI复验中重现；HISTORICAL_ROOT_CAUSE=UNCONFIRMED，ROOT_CAUSE_CONFIRMED_FIXED=NO。A1_REPORTING_BLOCKER=RESOLVED，current/peak正式更正保留，无新PG17源码/测试修复。依负责人本轮治理任务确认RSS修复工程条件已满足；B仍NOT_STARTED，需要Git同步/CLEAN、源码身份与新鲜D0等原准入。业务根0/样本0/9/性能NOT_MEASURED，S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持。只治理、不提交推送、不建资源、不开始B或FACTOR-03，完成后交ChatGPT独立审阅。

[当前状态](../../PROJECT_STATUS.md#factor02-governance-closeout-current) · [任务入口](README.md#factor02-governance-closeout-current) · [基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-governance-closeout-baseline)

本地原PG17节点1次与完整模块4项全部通过，未复现旧CI失败；不为消除历史记录而盲改测试。原独立资源1544.765/1800秒结束并封闭，原始证据LOCAL_ONLY保留。此次同SHA工程复验成功不等于性能验收。

---

## 历史任务正文及原始执行记录（全文保留，不作为当前执行指针）

# BIZ-PERF-FACTOR-02-CI-STABILITY-03：最新接续状态


## attempt2当前接续检查点

原Main47061952107的attempt2及BASE_SHA已确认，工作流仍in_progress。负责人唯一一次完整重跑已消费授权，初始四主Job新ID匹配；当前Job列表/专属列表持续超时，单Job步骤为空或超时，因此pytest、原PG17节点、覆盖率、最终路由/聚合门禁均NOT_MEASURED。不能将旧queued快照当现状，也不把接口读取失败当CI测试失败。只接续同一Run/attempt2，不再次触发。A1已解除，历史根因UNCONFIRMED；治理未提交，B未启动/业务根0/样本0/9/性能NOT_MEASURED。

---

## 之前任务正文及历史执行记录（原文保留）

# BIZ-PERF-FACTOR-02-CI-STABILITY-03

## 实际定向结果与停止点（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-03**，检查点 **CP-D / PG17_NOT_REPRODUCED / INDEPENDENT_REVIEW_PENDING / CI_HOLD / WAVE_CLOSED**。

正式SHA仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2。原Main47061952107 attempt 1 FAILURE、8784 passed/1 failed/1原有skip、90.04%及另三条SUCCESS保持；没有新提交、推送或CI，不把本地通过改写为历史失败已修复。

本次新鲜宿主可用13850861568 bytes（约12.90GiB），Docker Linux/12CPU/15.45GiB，满足原启动门槛后才使用已批准独立资源。UUID b8f47434-b52a-4410-a20c-904030cc6a1a，新1App/1PG17/1独占卷；固定镜像、2CPU4GiB+2CPU3GiB、无新网络/端口/额外swap，App非root/只读根/CapDrop ALL/no-new-privileges，PG网络none，marker及物理身份验证后仅运行原owned合成测试。

原目标一次通过，原四项完整模块一次全部通过，共5次真实PG17调用、0失败/skip，目标实际执行2次。独立命令24.609秒，模块命令35.578秒；安全JUnit分别1/1、4/4。目标首次stabilize为[false,true]，模块内目标[true]；四表统计完整、观测活动autovacuum数0，最终统计身份及fresh/cached摘要稳定，C0 custom/C1 generic模式、结果一致性和全部原负例通过。默认窗口出现autoanalyze可见性变化并按原合同fallback，不等于确认原CI根因。**历史失败NOT_REPRODUCED，具体阶段/断言/根因仍UNCONFIRMED**，未证实正式实现或测试缺陷。

本地最初单节点/模块调用停在pytest收集，未执行测试体；有限收集诊断将FileNotFoundError定位到pytest捕获模块，标准sys捕获参数下同一原测试正常完成。仅本地执行参数变化，安全插件、原测试和CI工作流未改；不把该本地兼容现象当作原CI原因。另有一次只读导入探针达到5秒超时，保留该失败，未将其计为PG17通过。局部固定阶段投影属于临时诊断，失败阶段经CI安全工件取得仍NOT_MEASURED。

资源总时钟1544.765秒（1800秒上限，退出时剩余255.235秒），256次监督样本，实际最大间隔6.406秒；VHDX逻辑/分配增长0，App RSS峰值237490176 bytes，App/PG cgroup峰值292491264/137314304 bytes，未OOM、监督无故障。已按App→PG停止，两者Exit0/PID0/Restart0，容器和卷保留；原六容器/九卷及证据/缓存/备份继续保护。本轮资源授权及claim已使用，不能重建同一环境或重置预算；原历史波次不恢复。

按原任务书无可证实缺陷时不强行改测试或制造提交的分支停止，正式源码/测试、RSS、ResourceGuard、历史协议及pin均未改。RED/GREEN、扩大回归、Ruff及新SHA四CI NOT_MEASURED；治理接续仍在工作区，待集中处理，不为补记重复触发CI。B原条件式延续授权仍有效但前提未满足，B未开始。下一步交ChatGPT独立审阅实际5次调用及原失败，明确后续是否授权一次同SHA完整Main CI复验，或明确诊断补强范围；本轮不自行重跑。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；业务根0、有效样本0/9、性能NOT_MEASURED。FULL_COLLECT_VERIFIED=NO，FORMAL_FALLBACK_VOLUME=NOT_VERIFIED，不进入FACTOR-03或正式性能波次。

---

## 历史开工及资源等待记录（以下原文保留）


## 当前状态（2026-12-03）

唯一主任务 **BIZ-PERF-FACTOR-02**，检查点 **CP-D / RESOURCE_DEFERRED / CI_HOLD / WAVE_CLOSED**。
正式起点afe15cf81b446d1fc0e23ae45ab4533d79d42be2；业务冻结
4f78d02035c55c33bba5f46cbf16a154c1b2ff87。
本轮PG17复现、源码/测试整改及新SHA工程CI均未执行，不预填通过。

## 目标与已知事实

仅定位真实PG17统计/查询计划稳定性用例的失败阶段和根因，证明实际缺陷后作最小整改。
目标为 `tests/integration/test_tail_stability_pg17_a4232.py` 的
`test_actual_pg17_catalog_digests_and_fresh_cached_plans_are_stable`。
原Main [47061952107](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107)
attempt 1 FAILURE：8784 passed、1 failed、1原有skipped、覆盖率90.04%，3692.84秒。
该目标8.104秒，同模块另三项通过；JUnit SHA256
3a807b5cc9b949a0b51dd56769c190e9b53296aa0369524c52f016a6f302a66b已匹配。
阶段/断言/历史根因UNCONFIRMED；安全错误工件没有匹配节点，不借用其他节点异常。
不重跑旧CI，不将此前conditional-table失败认作同一已确认根因。

RSS-COMPAT-01源码、正式top -o pid,rss、多进程RSS语义及239项FACTOR-02/Worker40项
已获独立审阅；不重开RSS整改，不改ResourceGuard、阈值、5秒/10秒、Lease、业务或Worker源码。

## 批准范围与实际资源阻塞

负责人明确批准新1App（2CPU/4GiB）、1PG17（2CPU/3GiB）、1独占卷；固定镜像，
无新镜像/网络/宿主端口/额外swap，1800秒含至少180秒退出预留，VHDX逻辑/分配增长各≤1GiB，
证据≤64MiB。目标调用最多10次、修复前最多3次；原节点一次→四项模块→依据证据限定复现。
App非root/只读根/CapDrop ALL/no-new-privileges/私有PID与cgroup；PG网络none，
App只共享本轮PG网络命名空间，marker/system_identifier核验先于原fixture的owned UUID数据库操作。
结束仅停止本轮App→PG并核对退出，保留容器、卷和证据。

实际创建前宿主可用内存5525151744 bytes（约5.15GiB），低于10GiB启动门槛。
Docker29.1.3/Linux可达、12CPU/15.45GiB，固定镜像匹配；六旧容器均已停止、九卷保留。
临时启动器创建前退出，无新容器/卷、无资源claim，1800秒资源预算未启动；目标调用0。
现有五份治理补记的完整差异已逐字节保护，忽略缓存和RSS/业务源码保持。
必要LF测试副本及局部固定阶段投影仅在指定S盘仓库外目录，LOCAL_ONLY，尚非正式pytest验证。
不清理资源、安装依赖、改宿主配置或在宿主运行pytest/Ruff以替代准入。

## 整改与验证边界

- 先审查fixture、统计观察、prepared/fresh/cached计划及物理隔离，取得安全阶段/断言与因果证据。
- 保留四次观测、2秒间隔、原一次四表fallback、全部统计/索引/设置/计划/模式/参数身份比较。
- 优先修复经证实的测试准备/隔离缺陷；若涉及冻结诊断协议或指标语义，先提出最小方案等待审阅。
- 保留四个真实PG17测试、人工ANALYZE负例、错误目标拒绝及fallback范围；无skip/xfail或无限重试。
- 固定阶段/安全投影须在现有安全工件实际可读；不改全局插件、工件脱敏规则或工作流。
- 定向RED/GREEN、四项模块、相关合同/FACTOR-02/Worker/治理、Ruff/diff与新SHA四CI按实际结果验收。
  当前均NOT_MEASURED；无证实缺陷不强行改测试、提交或触发CI。

## B阶段条件式授权延续

负责人已批准原未使用B授权延续至本轮新SHA，不增加原1App/1PG/1卷、4CPU/7GiB及1200秒预算，
沿原更严格200秒正常退出预留；与本轮PG17复现资源独立，不能并行或混用。
仅实际整改、新SHA四CI成功、RSS身份保持和新鲜D0通过后执行D0—D4；最多3轮共享10秒采样，
正式RSS、双cgroup/df、PG控制、缺失及REVOKED Lease拒绝均须实测。
当前B未开始，FULL_COLLECT_VERIFIED=NO，FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。

## 接续与交付

本轮治理接续留在工作区，尚未提交/推送，不为无修复补记制造新CI。
上一轮RSS Markdown回执写入曾被策略拒绝，当前无支持的单次审批入口，仍未换工具重试；
不将本任务书当作缺失回执已完成。原失败工件、波次、预算、stash/backup ref均保留。
恢复足够可用内存后按已批准资源范围重新核验、接续定向复现；新SHA任一必需CI失败即停止，
不自动重跑或进入B。完成后交ChatGPT独立审阅，不开展下一性能阶段。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；
PERFORMANCE_OPEN。** 业务根0、有效样本0/9、PERFORMANCE_BASELINE NOT_MEASURED；
原波次封闭，不重置预算、不启动新8小时性能波次或FACTOR-03。

[当前状态](../../PROJECT_STATUS.md#ci-stability-03-current) ·
[任务入口](README.md#ci-stability-03-current) ·
[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-03-baseline) ·
[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-ci-stability-03)


### CI-STABILITY-03接续资源复查（2026-12-03）

负责人要求沿未使用授权接续。本地HEAD、origin/master、GitHub master仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，当前仍只有治理接续差异。新鲜只读检查：宿主实际可用内存1784983552 bytes（约1.66GiB），未达10GiB；Docker Linux可达、12CPU/16589733888 bytes，六个历史容器均未运行、九卷仍在，VHDX身份不变。上述是本次复查，上文5.15GiB为前一次观察。保持RESOURCE_DEFERRED/CI_HOLD；PG17复现及B均未启动，资源claim不存在、原1800秒预算未启动，新资源/测试/提交/推送均0。不降低门槛、不重建准备工具或重启历史容器；待宿主可用内存实际达到10GiB后，在既有授权范围内复核接续。原PG17根因仍UNCONFIRMED，性能NOT_MEASURED。


## CI-STABILITY-04复核补记（2026-12-04）

本轮原始JUnit的1 passed/4 passed及指定哈希匹配，原256次监督和1544.765秒预算匹配。上文cgroup峰值292491264/137314304 bytes实际为memory.current采样最大值；原始memory.peak最大值为294645760/140374016 bytes，均未超限。保留原文和原始证据，按CI-STABILITY-04 A1指标口径差异门禁停止，EVIDENCE_INCONSISTENT/CI_HOLD；未重跑Main、修改源码/测试、创建资源或重新使用claim。历史PG17根因UNCONFIRMED。B未准入，D0至D4未执行，性能NOT_MEASURED。详见[本轮接续](BIZ-PERF-FACTOR-02-CI-STABILITY-04.md)及[当前状态](../../PROJECT_STATUS.md#ci-stability-04-current)。


## CI-STABILITY-04-RESUME-01独立审阅及正式口径更正（2026-12-04）

ChatGPT已独立审阅原始资源及JUnit，本轮只读复核一致。总记录256，App/PG有效采样255/256、OOM均0。App sampled_memory_current_max_bytes=292491264、recorded_memory_peak_max_bytes=294645760（差2154496）；PG分别137314304、140374016（差3059712）。旧max_cgroup对应memory.current采样最大值，不能当作完整生命周期峰值；memory.peak本次只表示原始记录读取到的内核高水位最大值。原始数据、旧回执及JUnit未改，两份JUnit仍1 passed/4 passed且哈希匹配；未重新测试PG17。

原CI-STABILITY-03第2.1/9/14节、负责人授权、claim及监督配置已核对：App/PG各2CPU、4GiB/3GiB，无额外swap，App RSS<2.75GiB、临时监督current<各90%内存；两类内存指标分别比较均未超限。1544.765/1800秒，退出剩255.235秒，配置预留200秒高于授权最低180秒；VHDX两类增长0、监督故障0，Exit0/PID0/Restart0/无OOM，资源保留。原A4未另外设置数值化最大相邻采样间隔，监督采样后等待5秒，实际最大间隔6.406秒；不将该等待误读为5秒硬间隔，也不改变原5秒Docker/10秒共享采样及Lease合同。

资源合同复核PASS、无资源超限，按负责人本轮授权A1_REPORTING_BLOCKER=RESOLVED；原报告和全部旧决定保留，不将更正归因于历史PG17失败（根因仍UNCONFIRMED）。Main复验尚未触发、原一次授权未消费；现有工具无法完整重跑，等待官方Re-run all jobs手动接续，预期同Run attempt2。未提交、推送或新建资源；B条件不变、未开始，性能NOT_MEASURED。见[接续任务](BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)。


## 原同SHA完整Main复验已由负责人触发

负责人确认Re-run all jobs仅一次；Run47061952107已queued、SHA未变，API暂仍attempt1且jobs为空，后续确认预期attempt2及整轮范围。原一次授权已消费，不得重复触发。A1已解除，历史PG17根因UNCONFIRMED，未取得新CI最终结果；没有代码提交、本地资源或B执行。下方/上方手动等待记录保留为触发前历史。


## Main attempt2真实调度接续

GitHub已确认Run47061952107 / attempt2 / BASE_SHA / in_progress，四个主工程Job均为新ID，初始整轮任务集合匹配，最终结果待测。原一次完整授权已消费，不重复触发；此前queued/attempt1观察及手动等待记录只属历史。Job列表读取超时单独记录，不当作CI失败。A1已解除，原PG17根因UNCONFIRMED，B未开始，业务根0/样本0/9/性能NOT_MEASURED。
