<a id="rss-b-phase-result"></a>

# RSS B阶段实际结果：诊断门禁通过，输出偏差待独审

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / B_DIAGNOSTIC_GATES_PASS / OUTPUT_DEVIATION_PENDING_REVIEW / WAVE_CLOSED**。

已正式发布八份治理文档，GOVERNANCE_SHA=**6c7f3e2312992409d8842c3f8daed852206e9f78**，父提交afe15cf81b446d1fc0e23ae45ab4533d79d42be2。八份文档此前8/8独审REVIEW_PASS；CI-STABILITY-04=CLOSED，工程CI_HOLD=RELEASED。RSS修复提交仍为afe15cf8，正式测量器、业务源码、测试、依赖及阈值的Git身份均未因治理提交改变，冻结业务基准仍为4f78d02035c55c33bba5f46cbf16a154c1b2ff87。

新治理SHA四条自动CI均attempt1 SUCCESS：Main47278310535、A4-1 Run47278310511、A4-2 Run47278310577、Publication47278310518。Main实际full路由，**8785 passed、0 failed、1原有skipped，3936.76秒，覆盖率90.04%**；FACTOR-02 239/239、Worker40/40、PG17模块4/4通过，旧目标8.239秒。依赖、工作流合同、Ruff、Alembic current=heads=0058_data_publication、Compose、Worker/原子发布、前端/浏览器及ci-opt-01-ci聚合均实际SUCCESS。可选实验Job按原合同SKIPPED，未作为性能验收。安全JUnit SHA256=3d803a5f812ff6f9aba29529d70054d9220b0dd620ca73f7674b79ee6baee8dd。旧afe15cf8 attempt1失败与attempt2复验分别保留；历史PG17根因仍UNCONFIRMED，没有宣称已修复。

负责人已明确将未消费B授权延续至本治理SHA；新鲜D0实际PASS（13.953秒）：宿主可用13.218GiB、Docker15.450GiB/12CPU、Client/Server29.1.3，原8容器均停止、10卷及固定镜像身份保留。Git同步且CLEAN后才开始资源预算。B独立UUID=5c4ef05e-43c0-4409-bf40-c751c1076579；实际新增1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷，无新镜像/网络/端口/额外swap；独立claim已消费并封闭，未使用任何历史波次或预算。

**D1安全边界PASS；D2逐项真实资源探针PASS；D3恰好3轮完整序列PASS；D4两个Lease拒绝PASS。** 三轮耗时4.171/3.672/3.625秒，共享10秒截止未重置；最长命令2.188秒。正式sample_app_rss/parse_app_rss及固定top命令实际调用；三轮RSS均22491136 bytes，记录的top进程数1、KiB转换保持。双容器stats/cgroup、PG及App证据挂载df、PG17参数与控制身份均已验证。D2按真实逐项命令证据验收，D3另核验完整顺序和共享截止，没有额外增加完整采样轮次。

App sampled_memory_current_max_bytes=24616960、recorded_memory_peak_max_bytes=26902528；PG分别123473920、129957888。后者仅表示读取到的memory.peak最大值，不声称完整生命周期峰值无遗漏。宿主观测App启动返回至首次完整序列结束4.406秒，本诊断链小于原10秒等待；容器与宿主monotonic时基不同，不交叉相减，也不据此证明正式业务App的Lease时序。缺失Lease实际等待10.030秒后拒绝；身份完整且新鲜的REVOKED输入0.005秒内拒绝，未签发ADMITTED，业务入口调用0。

监督8次记录、无监督故障/OOM；正常诊断及退出39.422秒，含最终资源身份及证据为**130.781/1200秒**，剩余1069.219秒；预留至少200秒，实际安全退出1.485秒。VHDX逻辑/实际分配最大增长均0，证据低于64MiB。App→PG退出并复核：两者Exit0/PID0/Restart0/无OOM，新容器和独占卷保留；原8容器、10卷、历史证据、stash/backup ref均保全。

**B_STAGE=PASS（真实诊断范围）；OVERALL_RESULT=PARTIAL，待独立审阅本地处理输出偏差。** 准备输入的中文UTF-8授权JSON被旧启动器按GBK读取，预算/claim/资源创建前发生UnicodeDecodeError，工具输出曾出现不含凭据的原始回溯；原始回溯未保存。将本轮新输入改为等义ASCII JSON后继续，前后哈希及语义相等证明保留；该纠正不涉及Docker失败重试、预算重置或资源补建。后续输出捕获于内存，仅保存安全投影。另有本地准备/证据处理错误输出非敏感技术回溯或工具错误：包括差异核对、输入解码和证据处理的Python回溯及工具执行错误，均不涉及凭据或真实Docker stderr；完整处理事实见执行回执。不能把这些输出偏差隐藏成全流程无偏差。

**DIAGNOSTIC_SEQUENCE_VERIFIED=PASS；FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式业务镜像白名单、独立备用物理卷、业务数据库身份、真实业务执行者证据与完整ADMITTED准入未覆盖，故正式CP-D性能准入仍HOLD。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED，未开始新/旧性能波次或FACTOR-03。

本节是B结束后的五份治理补记，**未提交、未推送、未为追填自身SHA触发新CI**；上述CI只属于已发布治理SHA，不代表这五份新补记已执行pytest。当前HEAD/origin/master/GitHub master已同步，工作区因五份补记DIRTY，暂存区空、untracked为0；原始现场证据仍LOCAL_ONLY。仅运行原24项标准库离线检查（全mock、零真实Docker调用），未在宿主运行pytest/Ruff或安装依赖。下一步交ChatGPT独立审阅本轮证据、输出偏差和正式准入缺口；不自动执行后续实验。



---

## B结束前历史记录（以下原文保留）

<a id="rss-b-phase-publication"></a>

# RSS B阶段：治理正式发布及真实采集链路验收

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE**；检查点 **CP-D / GOVERNANCE_PUBLICATION_PENDING / B_NOT_STARTED / WAVE_CLOSED**。

2026-12-04负责人任务书确认：**GOVERNANCE-CLOSEOUT-01=REVIEW_PASS；CI-STABILITY-04=CLOSED；ENGINEERING_CI_HOLD=RELEASED**。八份治理文档8/8已独立审阅，历史内容保全；本次按授权准备正常提交和推送这八份文档，非治理源码、测试、依赖及安全阈值保持原身份。

发布前正式基准为 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2**。该SHA的Main47061952107 attempt2及三条辅助CI通过；8785 passed、0 failed、1原有skipped、90.04%仅属于该SHA。**新治理提交CI=PENDING，尚无新提交实际结果，不预填新SHA或将旧CI归属新SHA。** 历史attempt1失败保留，历史PG17根因UNCONFIRMED；RSS实际故障根因CONFIRMED、正式修复PASS。

下一执行步骤为本B阶段G1治理发布→G2新SHA四条工程CI→核对新SHA授权适用范围→新鲜D0→D1—D4→安全退出。原B_PLAN及历史准备副本原样保留；其“首次CI”旧门禁的接续依据为本轮负责人已审阅工程条件和新治理SHA实际CI，不改写原attempt1。新SHA如不在旧授权明确范围内，集中申请一次授权延续，资源数量及预算不增加。

**B=NOT_STARTED，D0—D4=NOT_MEASURED，B claim未创建、1200秒预算未启动。** D1前必须Git同步/CLEAN、新SHA必需CI通过、授权有效、新鲜D0通过及正式源码/固定镜像身份符合。仍限新1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷；无额外swap/新镜像/新网络/端口；总1200秒含创建及退出、至少200秒退出预留、最多3轮完整采样、单命令5秒/每轮共享10秒、原Lease等待10秒；失败停止、不替换、不补轮。原资源、证据、stash及backup ref保留。

**FULL_COLLECT_VERIFIED=NO；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。** 正式性能准入与诊断兼容性分别验收；业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。本轮不开始正式性能波次或FACTOR-03。



---

## 发布前历史记录（原文完整保留，当前执行以上方入口为准）

<a id="rss-compat-01-engineering-accepted"></a>

# RSS-COMPAT-01工程验收完成 / B待准入

正式基准afe15cf81b446d1fc0e23ae45ab4533d79d42be2；Main47061952107 attempt2完整SUCCESS，实际8785 passed/0 failed/1原有skip、90.04%，原PG17目标8.050秒真实PASS、同模块4/4。同SHA的A4-1（Run47061952024）、A4-2（Run47061952101）及Publication（Run47061952065）均为原attempt1 SUCCESS；唯一完整Re-run授权已消费，本轮没有再触发CI。Ruff、Alembic current=heads=0058_data_publication、Compose、Worker/原子发布、前端及最终聚合实际PASS，无强制步骤跳过；可选实验SKIPPED仍如实保留。

原Main attempt1失败和历史资源/证据/回执不改写，历史PG17失败未在本地或当前CI复验中重现；HISTORICAL_ROOT_CAUSE=UNCONFIRMED，ROOT_CAUSE_CONFIRMED_FIXED=NO。A1_REPORTING_BLOCKER=RESOLVED，current/peak正式更正保留，无新PG17源码/测试修复。依负责人本轮治理任务确认RSS修复工程条件已满足；B仍NOT_STARTED，需要Git同步/CLEAN、源码身份与新鲜D0等原准入。业务根0/样本0/9/性能NOT_MEASURED，S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持。只治理、不提交推送、不建资源、不开始B或FACTOR-03，完成后交ChatGPT独立审阅。

[当前状态](../../PROJECT_STATUS.md#factor02-governance-closeout-current) · [任务入口](README.md#factor02-governance-closeout-current) · [基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-governance-closeout-baseline)

<a id="rss-compat-01-b-phase-next"></a>

## 下一阶段任务入口：BIZ-PERF-FACTOR-02-RSS-COMPAT-01-B-PHASE

状态：ADMISSION_PREPARATION / NOT_STARTED。本入口沿用本任务书原有B合同，不新增替代方案；本轮仅登记，禁止自动执行。

- A阶段已PASS；正式RSS命令/解析修复已在afe15cf8提交。相对RSS开发基准c8593213，该修复SHA现有四条同SHA工程CI全部通过，前置工程条件已满足；CI-STABILITY-03/04没有追造新的源码提交。旧attempt1失败和旧一次性计划“首次CI”表述保留历史语境，本轮依据负责人最新治理任务记录实际attempt2复验结论。
- 本轮独立审阅后，仍须获准通过正常Git流程发布/同步治理，满足原B计划Git同步/CLEAN、当前源码/固定镜像身份及新鲜D0资源准入；当前工作区DIRTY，不隐瞒这个执行前置。D0尚未执行，B claim未创建。
- 原资源预算保持：独立新1App（2CPU/4GiB）+1PG17（2CPU/3GiB）+1独占卷，无新镜像/网络/宿主端口/额外swap；PG network none、App共享其网络，非root/只读rootfs/CapDrop ALL/no-new-privileges及私有PID/cgroup。
- 原总预算1200秒包含创建与退出，原计划正常工作截止1000秒并预留200秒退出（不低于授权180秒）；VHDX逻辑/分配增长各<1GiB，证据<64MiB，最多3轮共享10秒采样，原单命令5秒及Lease等待/失败关闭保持。独立UUID/claim/时钟，不复用已封闭PG17的1800秒预算或历史8小时波次。
- 后续仍需D2真实stats/双cgroup/正式RSS/双df/PG控制，D3首次与稳态共享截止，D4缺失Lease及REVOKED拒绝；D2/D3/D4当前未完成，FULL_COLLECT_VERIFIED=NO、FORMAL_FALLBACK_VOLUME=NOT_VERIFIED。不签发ADMITTED，不运行正式Worker或性能样本。
- 首次正常采样失败即退出，不补轮；仅按原精确身份停止本阶段App→PG并保留资源及证据。历史容器/卷/claim及原预算保护。本轮不创建资源或执行任何B步骤。


---

## 历史任务正文及原始执行记录（全文保留，不作为当前执行指针）

# BIZ-PERF-FACTOR-02-RSS-COMPAT-01：最新接续状态


## attempt2当前接续检查点

原Main47061952107的attempt2及BASE_SHA已确认，工作流仍in_progress。负责人唯一一次完整重跑已消费授权，初始四主Job新ID匹配；当前Job列表/专属列表持续超时，单Job步骤为空或超时，因此pytest、原PG17节点、覆盖率、最终路由/聚合门禁均NOT_MEASURED。不能将旧queued快照当现状，也不把接口读取失败当CI测试失败。只接续同一Run/attempt2，不再次触发。A1已解除，历史根因UNCONFIRMED；治理未提交，B未启动/业务根0/样本0/9/性能NOT_MEASURED。

---

## 之前任务正文及历史执行记录（原文保留）

# BIZ-PERF-FACTOR-02-RSS-COMPAT-01

## 当前授权与状态（2026-12-03）

唯一主任务仍为BIZ-PERF-FACTOR-02，当前子任务RSS-COMPAT-01，CP-D。
正式开发基线c859321399830c628c37f118dfa41427009aee55；原测量内容基准
f4baf2adf0a6e1a1b134330d1d831463ea01dad8，业务冻结
4f78d02035c55c33bba5f46cbf16a154c1b2ff87。
本轮只修复监督器RSS命令/解析/安全诊断及对应离线测试，维护四份接续文档。
不修改业务、ResourceGuard、旧R6、manifest、阈值、工作流或依赖。

负责人明确批准A及条件式B阶段。A仅1个App、2CPU/4GiB、network none、
UID/GID10001、只读rootfs、cap-drop ALL、no-new-privileges、私有cgroup/PID、
无卷/端口/额外swap；300秒含至少90秒退出预留，最多4次top，VHDX两种增长
各小于256MiB，证据小于16MiB。B仅在A通过、正式修复新SHA四条CI成功且新鲜
资源准入通过后执行：新1App/1PG17/1独占卷，2CPU+4GiB/2CPU+3GiB，
PG网络none、App共享其网络、无端口/额外swap；1200秒含至少180秒退出预留，
VHDX两种增长各小于1GiB、证据小于64MiB。独立UUID/claim/时钟，不复用旧资源或预算，
不启动业务/8小时性能波次；退出后保留容器、卷和证据。

## A阶段实际证据

UUID c399f861-5fad-4cc7-a8d9-4f67f35a9f10。2026-12-03 07:49 UTC，
旧top -eo rss返回1/172ms，stderr65字节，SHA256
e6c2b6078fe8c0e47be00f553dd4f0ab861a8dd6571d7e1e58c5e8b08a7dcfff；
仅在内存精确匹配Docker拒绝缺少PID列的固定短语，未保存原始stderr/argv。
候选top -o pid,rss返回0/156ms，3个进程、RSS45973504 bytes。
只读/proc辅助确认1父2子、父4线程；Docker返回宿主PID，/proc使用容器PID，
主PID与inspect对应，进程数/父子树核对一致。线程未重复计数；不同采样时点RSS不要求字节相等。
RSS为当前全部容器进程驻留集KiB之和乘1024，不使用cgroup或stats代替。

A只执行2次top，无替代容器。外层总耗时5.703秒，VHDX逻辑/分配增长均0，
App Exit0/PID0/未OOM，容器保留。当前故障原因为缺少Docker进程过滤必需的PID列；
这确认本轮受控复现及RESUME-06同命令/同错误摘要，历史两次波次首因仍UNCONFIRMED。

## 正式修复与验证边界

采用唯一实测命令top -o pid,rss；严格PID/RSS表头、双列、ASCII整数、正PID、
唯一PID、非空数据及正总量校验，返回bytes。采样失败无重试/回退/旧值复用。
诊断同时识别旧/新精确命令为top_rss；仅top操作匹配已确认完整首行时标
TOP_INVALID_FORMAT，其他错误保持原白名单/OTHER。F02_DOCKER_UNAVAILABLE兼容，
解析拒绝用F02_APP_RSS，初始撤销/封闭/保留及后续停止合同不变。
2.75GiB RSS、App4GiB/PG3GiB、90%连续规则、单命令5秒、共享10秒、
原Lease10秒等待及退出rss_peak检查均未修改。

本机仅标准库确定性诊断RED 0/6通过（2断言失败、4缺少新接口错误），GREEN 6/6；
原188项离线测试定义/参数/断言完整保留。新增正式pytest回归覆盖解析、身份、
诊断脱敏、共享截止及真实collect/初始失败路径。正式pytest、Ruff及完整工程
交本次新SHA既有四条CI，不在宿主执行，不提前填写成功，不重跑旧CI。
B阶段尚未执行，D2—D4仍待当前新SHA工程门禁通过后接续。

## RESUME-06执行偏差整改

独立审阅PARTIAL_WITH_HOLD；D0/D1通过、D2部分覆盖、D3/D4未完成。
RESUME-06在宿主执行预装pytest并更新仓库忽略缓存nodeids/stepwise，
未安装新依赖、未修改生产源码；旧回执和证据保留。
本轮宿主仅Git/Docker CLI/Python标准库及必要只读资源检查。
两个原缓存大小/mtime/SHA256分别保护，不删除或重构；
正式测试仅获准Docker或Actions，关闭仓库缓存/字节码写入，临时环境变量只对相关子进程生效。
Git CLEAN与忽略缓存未变分别验收。

## 接续与停止点

证据仅指定S盘仓库外BIZ_PERF_FACTOR_02_RSS_COMPAT_01目录，LOCAL_ONLY。
B需实际stats、双cgroup、正式RSS函数、双df、PG控制、最多3轮共享10秒序列，
以及缺失Lease/REVOKED拒绝场景；任何正常采样失败立即安全退出，不补轮。
诊断App不等于业务App，FULL_COLLECT_VERIFIED=NO；独立备用物理卷
FORMAL_FALLBACK_VOLUME=NOT_VERIFIED，不用两个S盘子目录代证。

原波次封闭及原8小时预算不改。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、
C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持；
业务根0、有效样本0/9、PERFORMANCE_BASELINE NOT_MEASURED。
完成获准验证和回执后停止交ChatGPT独立审阅，不进入FACTOR-03。


### 本次CI实际结果（afe15cf8 / 首次attempt 1 / CI_HOLD）

修复提交 **afe15cf81b446d1fc0e23ae45ab4533d79d42be2** 已正常推送master。
[Main47061952107](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107) FAILURE；
[A4-147061952024](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952024)、
[A4-247061952101](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952101)、
[Publication47061952065](https://github.com/sssssssssh/ssh_stock/actions/runs/47061952065) SUCCESS。
完整pytest **8784 passed、1 failed、1原有skipped、829 warnings，3692.84秒，覆盖率90.04%**。
脱敏JUnit确认FACTOR-02 **239/239**、Worker **40/40**、治理合同 **97/97** 通过；
旧188项保留、新增51项。唯一失败为
`tests/integration/test_tail_stability_pg17_a4232.py::test_actual_pg17_catalog_digests_and_fresh_cached_plans_are_stable`，
与此前conditional-table节点不同。安全错误工件没有匹配该节点的记录，精确原因UNCONFIRMED，
不将其他节点RuntimeError归因于它。未改该测试/实现，未追加本地复现或重跑CI。

工作流合同、依赖审计及lookup诊断成功；全量pytest失败导致Ruff、后续迁移current/heads、
Compose配置/构建、Worker/原子发布独立验收及前端后续步骤NOT_RUN，聚合ci-opt-01-ci FAILURE。
本次仅RSS定向通过，整体验收保持CI_HOLD。B条件未满足，实际D0/D1—D4均NOT_MEASURED，
新B容器/卷0、B预算/claim未启动，准备副本不算现场执行；A容器已停止并保留。
性能仍NOT_MEASURED、业务根0、样本0/9，无新性能波次。

本次CI结果在工作区集中补记供独立审阅，不再提交/推送以触发额外CI；已推送源码保持afe15cf8。
原始证据仍LOCAL_ONLY。工具输出曾完整显示一次短期签名工件下载链接，未写入仓库或证据文件；
后续只保存工件ID/hash/脱敏摘要，不重复展示。Docker原始stderr/argv/秘密未落盘。


## CI-STABILITY-03接续补记（2026-12-03，待集中提交）

ChatGPT已独立接受RSS源码、实际命令语义及239项FACTOR-02/Worker40项，前轮整体仍PARTIAL_WITH_CI_HOLD。负责人批准将原未使用B授权条件式延续至CI-STABILITY-03的新SHA；必须实际整改、新SHA四CI成功、RSS身份保持及新鲜D0通过，不增加原资源/预算，不与PG17复现并行。当前PG17资源创建前宿主仅5.15GiB可用，低于10GiB，RESOURCE_DEFERRED；新PG17资源0、B未开始、原CI失败不改。旧Markdown回执此前策略拒绝仍未解决，不能将本补记当作该回执已完成。现时入口见[CI-STABILITY-03](BIZ-PERF-FACTOR-02-CI-STABILITY-03.md)。


### CI-STABILITY-03接续资源复查（2026-12-03）

负责人要求沿未使用授权接续。本地HEAD、origin/master、GitHub master仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，当前仍只有治理接续差异。新鲜只读检查：宿主实际可用内存1784983552 bytes（约1.66GiB），未达10GiB；Docker Linux可达、12CPU/16589733888 bytes，六个历史容器均未运行、九卷仍在，VHDX身份不变。上述是本次复查，上文5.15GiB为前一次观察。保持RESOURCE_DEFERRED/CI_HOLD；PG17复现及B均未启动，资源claim不存在、原1800秒预算未启动，新资源/测试/提交/推送均0。不降低门槛、不重建准备工具或重启历史容器；待宿主可用内存实际达到10GiB后，在既有授权范围内复核接续。原PG17根因仍UNCONFIRMED，性能NOT_MEASURED。


## CI-STABILITY-03实际定向结果（2026-12-04）

资源达标后已执行独立PG17环境：原目标一次及原四项模块共5次真实调用全部通过，原CI失败未复现、具体根因UNCONFIRMED。正式RSS源码/239项测试/资源阈值均未改；不强行制造修复提交或重跑旧CI。独立资源1544.765秒内按App→PG退出并保留，本轮claim已消费。B延续授权尚未执行，原新SHA四CI及新鲜D0前提未满足，不启动B或正式性能波次。现时入口见[PG17结果](../../PROJECT_STATUS.md#ci-stability-03-result-current)。旧RSS缺失Markdown回执仍受此前策略拒绝限制，未重试绕过。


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
