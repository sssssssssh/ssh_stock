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

<a id="ci-stability-04-closed"></a>

# CI-STABILITY-04工程复验结束

正式基准afe15cf81b446d1fc0e23ae45ab4533d79d42be2；Main47061952107 attempt2完整SUCCESS，实际8785 passed/0 failed/1原有skip、90.04%，原PG17目标8.050秒真实PASS、同模块4/4。同SHA的A4-1（Run47061952024）、A4-2（Run47061952101）及Publication（Run47061952065）均为原attempt1 SUCCESS；唯一完整Re-run授权已消费，本轮没有再触发CI。Ruff、Alembic current=heads=0058_data_publication、Compose、Worker/原子发布、前端及最终聚合实际PASS，无强制步骤跳过；可选实验SKIPPED仍如实保留。

原Main attempt1失败和历史资源/证据/回执不改写，历史PG17失败未在本地或当前CI复验中重现；HISTORICAL_ROOT_CAUSE=UNCONFIRMED，ROOT_CAUSE_CONFIRMED_FIXED=NO。A1_REPORTING_BLOCKER=RESOLVED，current/peak正式更正保留，无新PG17源码/测试修复。依负责人本轮治理任务确认RSS修复工程条件已满足；B仍NOT_STARTED，需要Git同步/CLEAN、源码身份与新鲜D0等原准入。业务根0/样本0/9/性能NOT_MEASURED，S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、V4 execution_authorized=false、PERFORMANCE_OPEN保持。只治理、不提交推送、不建资源、不开始B或FACTOR-03，完成后交ChatGPT独立审阅。

[当前状态](../../PROJECT_STATUS.md#factor02-governance-closeout-current) · [任务入口](README.md#factor02-governance-closeout-current) · [基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-governance-closeout-baseline)

---

## 历史任务正文及原始执行记录（全文保留，不作为当前执行指针）

# BIZ-PERF-FACTOR-02-CI-STABILITY-04：最新接续状态


## attempt2当前接续检查点

原Main47061952107的attempt2及BASE_SHA已确认，工作流仍in_progress。负责人唯一一次完整重跑已消费授权，初始四主Job新ID匹配；当前Job列表/专属列表持续超时，单Job步骤为空或超时，因此pytest、原PG17节点、覆盖率、最终路由/聚合门禁均NOT_MEASURED。不能将旧queued快照当现状，也不把接口读取失败当CI测试失败。只接续同一Run/attempt2，不再次触发。A1已解除，历史根因UNCONFIRMED；治理未提交，B未启动/业务根0/样本0/9/性能NOT_MEASURED。

---

## 之前任务正文及历史执行记录（原文保留）

# BIZ-PERF-FACTOR-02-CI-STABILITY-04

## 当前执行结果（2026-12-04）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-04**，检查点 **CP-D / EVIDENCE_INCONSISTENT / INDEPENDENT_REVIEW_PENDING / CI_HOLD / WAVE_CLOSED**。

正式基准仍为afe15cf81b446d1fc0e23ae45ab4533d79d42be2；本地HEAD、origin/master与GitHub master一致。原Main47061952107 attempt 1 FAILURE，另三条同SHA attempt 1 SUCCESS；本轮没有重跑、提交、推送或新CI，不将原8784 passed/1 failed/1原有skip、90.04%归为新结果。

A1直接解析原始JUnit：单节点1 passed、完整模块4 passed，原目标执行两次均通过；两份指定SHA256一致。原256次监督样本、最大间隔6.406秒、1544.765/1800秒及安全退出事实匹配。但上一轮回执及治理文字将App/PG cgroup峰值写为292491264/137314304 bytes；这些数字对应memory.current采样最大值，原始memory.peak记录最大值实际为294645760/140374016 bytes。两类值均低于原资源门槛，没有发现OOM或资源超限；指标标签不能混用。按本任务A1“统计结果不符时停止”要求，标记EVIDENCE_INCONSISTENT（报告指标口径），保留原始证据和旧回执，等待独立审阅，不自行将该差异豁免为通过。

原8停止容器/10卷、64份RSS证据、11份历史波次文件、RSS源码及忽略缓存核验保留；原claim已消费并封闭，不重用预算。历史PG17精确阶段、断言和根因仍UNCONFIRMED，本轮未执行本地PG17或任何pytest/Ruff，未修改正式源码、测试、冻结身份或安全插件。GitHub插件只有失败Job/单Job重跑接口，未调用；浏览器打开原Run超时、未取得完整重跑入口，未误用部分重跑代替整轮复验。

本轮只追加治理交接，保留全部既有未提交内容，不为补记制造提交。B原条件式授权保持，尚需独立审阅处理证据口径及原新SHA四CI准入条件；同SHA复验也不能自动替代该条件。本轮B D0至D4均NOT_MEASURED，B_CLAIM_STARTED=NO。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。业务根0、有效性能样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。下一步交ChatGPT独立审阅指标口径差异，解除A1门禁并确认受支持的完整重跑入口后再接续同一任务；不自动启动B、正式性能或FACTOR-03。

## 批准范围和接续规则

来源：负责人提供的CI-STABILITY-04任务书；主任务沿用BIZ-PERF-FACTOR-02，仅在master操作。A0核对Git与六份既有治理修改；A1从原始JUnit、资源记录及保护证据复核；A2保留原四条同SHA CI及Main attempt 1。A通过后才允许原Main Run47061952107完整Re-run all jobs一次，不得仅重跑失败Job、触发辅助工作流或创建空提交。连接中断只查询原Run，不重复触发。

若完整同SHA通过，保留历史根因UNCONFIRMED，治理更新不提交，停止独立审阅；不宣称永久稳定。若再次失败，仅根据实际失败节点和安全证据定位；根因未确认不盲改。有确证缺陷才允许真实RED、最小修复、GREEN、完整关联回归和一次有意义提交及同新SHA四CI。当前没有证实正式缺陷，上述复验、修复和测试阶段均未执行。

本阶段新增本地容器、卷、镜像、网络均0；不安装宿主依赖或在宿主运行pytest/Ruff，不改忽略缓存或Docker配置。原1800秒资源预算已消费，不能重领。禁止B D0—D4、正式Worker/性能样本、恢复历史波次或进入FACTOR-03。旧RSS指定回执写入曾被策略拒绝，保持原阻塞，不换命令或工具绕过。

## 证据与局限

本轮独立LOCAL_ONLY证据位于仓库外ssh_stock.codex_tmp的BIZ_PERF_FACTOR_02_CI_STABILITY_04目录：原始JUnit解析、指标差异、只读资源保护、原attempt1安全ZIP和API元数据、治理前后差异、文件SHA清单及正式执行回执。原任务目录未覆盖。原JUnit存在重复显示身份，具体形成原因本轮未调查，XML记录数量与pytest实际执行数量分别记录，不将去敏后的重复显示身份计作新测试。

治理链接/锚点、当前入口及git diff --check按实际结果另存；pytest治理合同、Ruff、RED/GREEN和完整CI复验NOT_MEASURED。完成此次受限证据交接后停止，等待ChatGPT独立审阅。

[当前状态](../../PROJECT_STATUS.md#ci-stability-04-current) · [任务入口](README.md#ci-stability-04-current) · [性能基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-04-baseline) · [既有PG17结果](BIZ-PERF-FACTOR-02-CI-STABILITY-03.md)


## CI-STABILITY-04-RESUME-01独立审阅及正式口径更正（2026-12-04）

ChatGPT已独立审阅原始资源及JUnit，本轮只读复核一致。总记录256，App/PG有效采样255/256、OOM均0。App sampled_memory_current_max_bytes=292491264、recorded_memory_peak_max_bytes=294645760（差2154496）；PG分别137314304、140374016（差3059712）。旧max_cgroup对应memory.current采样最大值，不能当作完整生命周期峰值；memory.peak本次只表示原始记录读取到的内核高水位最大值。原始数据、旧回执及JUnit未改，两份JUnit仍1 passed/4 passed且哈希匹配；未重新测试PG17。

原CI-STABILITY-03第2.1/9/14节、负责人授权、claim及监督配置已核对：App/PG各2CPU、4GiB/3GiB，无额外swap，App RSS<2.75GiB、临时监督current<各90%内存；两类内存指标分别比较均未超限。1544.765/1800秒，退出剩255.235秒，配置预留200秒高于授权最低180秒；VHDX两类增长0、监督故障0，Exit0/PID0/Restart0/无OOM，资源保留。原A4未另外设置数值化最大相邻采样间隔，监督采样后等待5秒，实际最大间隔6.406秒；不将该等待误读为5秒硬间隔，也不改变原5秒Docker/10秒共享采样及Lease合同。

资源合同复核PASS、无资源超限，按负责人本轮授权A1_REPORTING_BLOCKER=RESOLVED；原报告和全部旧决定保留，不将更正归因于历史PG17失败（根因仍UNCONFIRMED）。Main复验尚未触发、原一次授权未消费；现有工具无法完整重跑，等待官方Re-run all jobs手动接续，预期同Run attempt2。未提交、推送或新建资源；B条件不变、未开始，性能NOT_MEASURED。见[接续任务](BIZ-PERF-FACTOR-02-CI-STABILITY-04-RESUME-01.md)。


## 原同SHA完整Main复验已由负责人触发

负责人确认Re-run all jobs仅一次；Run47061952107已queued、SHA未变，API暂仍attempt1且jobs为空，后续确认预期attempt2及整轮范围。原一次授权已消费，不得重复触发。A1已解除，历史PG17根因UNCONFIRMED，未取得新CI最终结果；没有代码提交、本地资源或B执行。下方/上方手动等待记录保留为触发前历史。


## Main attempt2真实调度接续

GitHub已确认Run47061952107 / attempt2 / BASE_SHA / in_progress，四个主工程Job均为新ID，初始整轮任务集合匹配，最终结果待测。原一次完整授权已消费，不重复触发；此前queued/attempt1观察及手动等待记录只属历史。Job列表读取超时单独记录，不当作CI失败。A1已解除，原PG17根因UNCONFIRMED，B未开始，业务根0/样本0/9/性能NOT_MEASURED。
