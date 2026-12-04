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

<a id="ci-stability-04-resume-01-closed"></a>

# CI-STABILITY-04-RESUME-01正式关闭记录

正式基准afe15cf81b446d1fc0e23ae45ab4533d79d42be2；Main47061952107 attempt2完整SUCCESS，实际8785 passed/0 failed/1原有skip、90.04%，原PG17目标8.050秒真实PASS、同模块4/4。同SHA的A4-1（Run47061952024）、A4-2（Run47061952101）及Publication（Run47061952065）均为原attempt1 SUCCESS；唯一完整Re-run授权已消费，本轮没有再触发CI。Ruff、Alembic current=heads=0058_data_publication、Compose、Worker/原子发布、前端及最终聚合实际PASS，无强制步骤跳过；可选实验SKIPPED仍如实保留。

原Main attempt1失败和历史资源/证据/回执不改写，历史PG17失败未在本地或当前CI复验中重现；HISTORICAL_ROOT_CAUSE=UNCONFIRMED，ROOT_CAUSE_CONFIRMED_FIXED=NO。A1_REPORTING_BLOCKER=RESOLVED，current/peak正式更正保留，无新PG17源码/测试修复。依负责人本轮治理任务确认RSS修复工程条件已满足；B仍NOT_STARTED，需要Git同步/CLEAN、源码身份与新鲜D0等原准入。业务根0/样本0/9/性能NOT_MEASURED，S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持。只治理、不提交推送、不建资源、不开始B或FACTOR-03，完成后交ChatGPT独立审阅。

[当前状态](../../PROJECT_STATUS.md#factor02-governance-closeout-current) · [任务入口](README.md#factor02-governance-closeout-current) · [基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-governance-closeout-baseline)

最终MAIN_CI_REVALIDATION=PASS，SAME_SHA_CI_REVALIDATION=PASS，PG17_FAILURE_REPRODUCED=NO；唯一一次授权已消费，attempt2已完成，不再次触发。旧Job接口超时/CI_IN_PROGRESS段落仅为此前检查点，不能再作当前指针。

---

## 历史任务正文及原始执行记录（全文保留，不作为当前执行指针）

# BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01：最新接续状态


## attempt2当前接续检查点

原Main47061952107的attempt2及BASE_SHA已确认，工作流仍in_progress。负责人唯一一次完整重跑已消费授权，初始四主Job新ID匹配；当前Job列表/专属列表持续超时，单Job步骤为空或超时，因此pytest、原PG17节点、覆盖率、最终路由/聚合门禁均NOT_MEASURED。不能将旧queued快照当现状，也不把接口读取失败当CI测试失败。只接续同一Run/attempt2，不再次触发。A1已解除，历史根因UNCONFIRMED；治理未提交，B未启动/业务根0/样本0/9/性能NOT_MEASURED。

---

## 之前任务正文及历史执行记录（原文保留）

# BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01

## 当前执行结果（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04-RESUME-01**，检查点 **CP-D / A1_RESOLVED / WAITING_MANUAL_FULL_CI_RERUN / CI_HOLD / WAVE_CLOSED**。

正式SHA仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2，本地HEAD、origin/master及GitHub master一致。Main47061952107仍attempt1 FAILURE，A4-147061952024/A4-247061952101/Publication47061952065仍同SHA attempt1 SUCCESS；未触发新CI或提交。历史8784 passed/1 failed/1原有skip、90.04%保持历史归属，不当作新结果。

ChatGPT已独立审阅原始资源及JUnit，本轮只读复核一致。总记录256，App/PG有效采样255/256、OOM均0。App sampled_memory_current_max_bytes=292491264、recorded_memory_peak_max_bytes=294645760（差2154496）；PG分别137314304、140374016（差3059712）。旧max_cgroup对应memory.current采样最大值，不能当作完整生命周期峰值；memory.peak本次只表示原始记录读取到的内核高水位最大值。原始数据、旧回执及JUnit未改，两份JUnit仍1 passed/4 passed且哈希匹配；未重新测试PG17。

原CI-STABILITY-03第2.1/9/14节、负责人授权、claim及监督配置已核对：App/PG各2CPU、4GiB/3GiB，无额外swap，App RSS<2.75GiB、临时监督current<各90%内存；两类内存指标分别比较均未超限。1544.765/1800秒，退出剩255.235秒，配置预留200秒高于授权最低180秒；VHDX两类增长0、监督故障0，Exit0/PID0/Restart0/无OOM，资源保留。原A4未另外设置数值化最大相邻采样间隔，监督采样后等待5秒，实际最大间隔6.406秒；不将该等待误读为5秒硬间隔，也不改变原5秒Docker/10秒共享采样及Lease合同。

REPORTING_METRIC_DEFECT_CONFIRMED=YES，REPORTING_METRIC_CORRECTED=YES，RAW_RESOURCE_EVIDENCE_VERIFIED=PASS，ORIGINAL_RESOURCE_CONTRACT_VERIFIED=PASS，RESOURCE_LIMIT_VIOLATION=NO，HISTORICAL_JUNIT_VERIFIED=PASS，**A1_REPORTING_BLOCKER=RESOLVED**。依据负责人本轮授权解除报告口径阻塞，无需再次确认；不将该报告缺陷归因为原PG17失败，HISTORICAL_ROOT_CAUSE=UNCONFIRMED。

原一次完整Main复验授权尚未消费。现有gh未找到；GitHub连接器只支持失败Job/单Job重跑，未调用；已连接Chrome在附加官方Actions页时返回客户端network policy要求，未重试绕过、升级软件或更改配置。当前仅为执行渠道待接续，已提供官方页面的Re-run all jobs手动交接；负责人执行后沿同一Run/attempt2监督，不重复触发、不重跑辅助CI。

本轮只更正报告投影及追加治理，保留此前七份工作区内容和全部历史决定；没有生产源码、测试、RSS、安全阈值或manifest变更，没有新提交/推送。原8停止容器/10卷、历史claim及预算、证据、缓存、stash及backup ref保留。GOVERNANCE_PYTEST=NOT_MEASURED，链接/锚点/任务入口及diff检查按实际结果另记。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。B原新SHA四CI等条件保持，同SHA复验不能自动替代；B_CLAIM_STARTED=NO，B D0—D4均NOT_MEASURED。业务根0、样本0/9、性能NOT_MEASURED，不进入FACTOR-03。

## 本轮范围及原授权接续

负责人本轮任务书确认ChatGPT已独立重算原始指标/JUnit；只要原资源合同核查无超限及A1前置完整，即授权解除报告口径阻塞。沿用父CI-STABILITY-04尚未消费的一次完整Main复验，不增加第二次授权。不重复本地PG17、不重领1800秒claim，不新增本地容器/卷/镜像/网络，不安装宿主依赖、不在宿主执行pytest/Ruff或修改忽略缓存。

仅受支持的现有gh完整rerun、官方API完整rerun或官方页面Re-run all jobs可用；不得提取其他应用凭据、使用失败Job或单Job重跑替代、创建空提交或换SHA。若已有attempt2先确认来源和整轮范围，再接续监督，不能重复触发。当前原attempt1、另三条SUCCESS及安全工件保持。

完整CI成功须核对实际各强制步骤、pytest0 failed、原PG17节点真实通过、原skip和覆盖率门槛、同SHA及独立工件；结论仅SAME_SHA_REVALIDATION_PASS，历史根因仍UNCONFIRMED，不人为制造RED/GREEN。若失败，按父任务范围只读定位全部节点，有确证缺陷才进入最小真实修复及验证，无本地新增资源授权；未知根因保持CI_HOLD，不自动再次重跑。

本任务只评估B准入，不执行B D0—D4。B原新SHA四CI要求如需调整，须独立审阅及负责人另批；工程复验不授权正式性能、Worker或FACTOR-03。

## 当前手动接续

官方入口：https://github.com/sssssssssh/ssh_stock/actions/runs/47061952107 。负责人确认仍BASE_SHA/attempt1失败后，仅点击一次Re-run jobs → Re-run all jobs，预期同Run attempt2。若已经存在新attempt则不再点击，先告知来源和范围。Codex接续读取同一Run，不重复触发。此渠道限制不再作为A1证据阻塞或生产缺陷。

## 证据及交付

独立LOCAL_ONLY证据位于仓库外ssh_stock.codex_tmp/BIZ_PERF_FACTOR_02_CI_STABILITY_04_RESUME_01：原资源合同核查、独立统计、更正补充回执、A1决定、渠道核验/手动交接、原CI身份、资源保护、治理差异、SHA清单及本轮执行回执。CI-STABILITY-03/04全部原始材料不改写；旧RSS指定回执的策略拒绝继续保留，不换工具重试。

当前治理八份文档留在工作区待独立审阅，无新提交。正式治理pytest NOT_MEASURED，静态链接/锚点/当前入口及git diff --check按真实结果记录。新CI未执行阶段不得用旧8784 passed/90.04%填充。

[当前状态](../../PROJECT_STATUS.md#ci-stability-04-resume-01-current) · [任务入口](README.md#ci-stability-04-resume-01-current) · [基线更正](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-04-resume-01-baseline) · [父任务](BIZ-PERF-FACTOR-02-CI-STABILITY-04.md)


## 原同SHA完整Main复验已由负责人触发

负责人确认Re-run all jobs仅一次；Run47061952107已queued、SHA未变，API暂仍attempt1且jobs为空，后续确认预期attempt2及整轮范围。原一次授权已消费，不得重复触发。A1已解除，历史PG17根因UNCONFIRMED，未取得新CI最终结果；没有代码提交、本地资源或B执行。下方/上方手动等待记录保留为触发前历史。


## Main attempt2真实调度接续

GitHub已确认Run47061952107 / attempt2 / BASE_SHA / in_progress，四个主工程Job均为新ID，初始整轮任务集合匹配，最终结果待测。原一次完整授权已消费，不重复触发；此前queued/attempt1观察及手动等待记录只属历史。Job列表读取超时单独记录，不当作CI失败。A1已解除，原PG17根因UNCONFIRMED，B未开始，业务根0/样本0/9/性能NOT_MEASURED。
