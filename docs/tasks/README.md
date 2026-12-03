<a id="rss-compat-01-current"></a>

# 当前任务入口：FACTOR-02 CP-D / RSS-COMPAT-01（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RSS-COMPAT-01**，检查点 **CP-D / RSS_CODE_FIXED_PENDING_CI / WAVE_CLOSED**。

RESUME-06独立审阅PARTIAL_WITH_HOLD；D0/D1通过、D2部分、D3/D4未完成。旧top失败及宿主pytest/两个忽略缓存更新偏差保留并集中补记；未安装新依赖或修改生产源码。本轮宿主仅标准库/Git/Docker，正式pytest/Ruff交获准Docker/Actions，缓存大小/mtime/hash独立保护，不删除重构。

c8593213四条首次CI成功（Main47014959956、A4-147014959663、A4-247014959788、Publication47014959732），8734 passed/0 failed/1原有skip、90.04%，只属于原SHA。A阶段已获批且PASS：独立App下旧命令失败确认缺少PID列，新top -o pid,rss覆盖3进程、RSS45973504 bytes，线程不重复。两次top、总5.703秒、VHDX两种增长0、App Exit0/PID0并保留，历史两次波次根因仍UNCONFIRMED。

正式最小修复仅监督器及原离线测试，保持RSS当前全进程求和/bytes、2.75GiB及全部资源/时间/Lease门禁。原188项完整保留；标准库诊断RED 0/6通过、GREEN6/6，不冒充pytest。新SHA四条CI尚待实际执行；通过且新鲜资源准入满足后，按已批准条件式B接续新1App/1PG/1卷、1200秒内含至少180秒退出预留，最多3轮及两种Lease拒绝。当前B未执行，不复用A或旧容器/卷/预算，不签发业务ADMITTED Lease。

FULL_COLLECT_VERIFIED=NO、FORMAL_FALLBACK_VOLUME=NOT_VERIFIED、LIVE_ADMISSION=NOT_VERIFIED；原波次封闭，业务根0、样本0/9、基线NOT_MEASURED，证据LOCAL_ONLY。**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** 完成后交ChatGPT审阅，不启动性能波次或FACTOR-03。

详见[当前状态](../../PROJECT_STATUS.md#rss-compat-01-current)、[专项任务](BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#rss-compat-01-baseline)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-rss-compat-01)。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

<a id="resume-06-current"></a>

# 当前任务入口：FACTOR-02 CP-D / RESUME-06（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-06**，检查点 **CP-D / DOCKER_TOP_COMPATIBILITY_HOLD / WAVE_CLOSED**。

b5e20d5四条同SHA首次CI SUCCESS（Main46932825130、A4-146932825136、A4-246932825169、Publication46932825177），8734 passed/0 failed/1原有skip、90.04%；仅为该SHA结果，不归属本次治理提交，不重跑旧CI。CI-STABILITY-02 REVIEW_PASS、Worker CLOSED。测量源码内容f4baf2ad、业务冻结4f78d020及五份保护源码身份保持。

RESUME-05授权120秒而实际重启128.187秒、超8.187秒的P1执行治理FAIL保留；ChatGPT随后独立确认Docker恢复不改写历史。此次无重启或E0排查；唯一完整D0通过6.562秒，原24项离线测试通过，Docker29.1.3/Linux/12CPU/15.45GiB、宿主可用16.01GiB、卷空闲403.53GiB。旧三容器均已停止，两旧卷保留。

负责人另批本轮1App/1PG17/1独占卷、1200秒内含安全退出；D1隔离与实际非root通过。实际stats/quantity、两容器cgroup/parse_cgroup、PG df及PG17控制通过；监督中的正式top_rss命令返回1/156ms/OTHER（stderr65字节，安全哈希见基线），立即停止，不重试。D2 PARTIAL、D3首轮未完成（完整成功0轮）、App df及D4拒绝验证NOT_MEASURED；不把监督子命令的成功拼接成完整collect。新App/PG按顺序Exit0/PID0/无OOM并保留，执行器9.063秒，最终资源证据99.875秒内完成，配置至少200秒退出预留；VHDX两种增长均0字节。原三容器/两卷、1280份历史材料和原波次11项索引、stash/backup ref保持。

下一步仅交独立审阅top兼容失败与最小整改建议，待明确源码授权再继续；本轮不尝试替代参数，不重新启动诊断或性能波次。历史首次Docker故障根因UNCONFIRMED，FULL_COLLECT_VERIFIED=NO、正式独立备用卷及完整宿主准入NOT_VERIFIED。当前 **S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN**；业务根0、样本0/9、基线NOT_MEASURED，旧波次/预算不恢复，不进入FACTOR-03。

详见[当前状态](../../PROJECT_STATUS.md#resume-06-current)、[实际基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#resume-06-baseline)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-06)。原始证据LOCAL_ONLY；本次四文档治理提交按新SHA自动CI实际结果独立验收，不预填通过。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

<a id="resume-05-current"></a>

# 当前任务入口：FACTOR-02 CP-D / RESUME-05（2026-12-03）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-05**，检查点 **CP-D / ENGINE_RECOVERY_HOLD / D0_BLOCKED / WAVE_CLOSED**。

CI-STABILITY-02独立审阅REVIEW_PASS，Worker整改CLOSED；498a442四条同SHA首次CI成功，8734 passed/0 failed/1原有skip、90.04%，Worker40/FACTOR-02 188/治理97/历史PG17四项通过。这些是498a442工程结果，不归属本次治理提交，不重跑旧CI，不重开Worker任务。

E0发现GUI存在但后端进程未观察到、WSL2 docker-desktop运行、Context及端点正确、无环境覆盖，Linux通信管道不存在。内部根因UNCONFIRMED，Stopped服务不能单独归因。负责人批准一次正常Desktop重启；CLI设120秒而外层设125秒，实际128.187秒退出，超过授权窗口，明确记录执行边界错误。仅一次E2仍ENGINE_PIPE_NOT_FOUND，未继续info/ps、D0或D1—D4，不再重复重启。

原D0 V3及五个保护源码身份保持，接续副本只更新HEAD/路径且原24项离线测试通过；实际D0未执行、新claim未创建，600/1200秒诊断预算均未启动。新资源0且本轮资源创建尚未授权；既有容器重启后完整状态未确认。两个旧波次、原预算、旧claim/lease及LOCAL_ONLY证据不改；正式备用物理卷和完整collect仍未验证。

下一步：负责人界面核验引擎状态/报错；新增恢复动作、连接尝试或限定宿主日志检查先取得对应明确授权。恢复后依实际E2成功再做一次有界D0；新资源需集中申请，不能以准备副本或普通CI替代现场准入。全局 **S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN**；业务根0、样本0/9、基线NOT_MEASURED，不进入FACTOR-03。

详见[当前状态](../../PROJECT_STATUS.md#resume-05-current)、[基线及资源条件](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#resume-05-baseline)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-05)。本次仅集中登记四份治理文档，新SHA自动CI以实际回执为准；任一失败停止且不重跑。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

<a id="ci-stability-02-current"></a>

# 当前任务入口：FACTOR-02 CP-D / CI-STABILITY-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-02**，检查点 **CP-D / TEST_ISOLATION_FIXED_PENDING_CI / CI_HOLD / WAVE_CLOSED**。本轮仅Worker测试隔离整改及一次Docker只读核验，不启动性能实验。

开发基准 `92ca2d25978440779d59adcf38725963c8cf26ff` 的[Main 46886799961](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799961) attempt 1失败：**8723 passed、1 failed、1原有skipped，覆盖率90.04%**。唯一失败为 `tests/unit/test_job_worker.py::test_worker_reconnects_after_database_error_without_replaying_job`，AssertionError / call / A42331_TEST_FAILURE；安全工件未保留具体断言位置，不能用其他节点错误归因。FACTOR-02 188项、治理97项及相关PG17四项通过；后续工程步骤未完整执行。该SHA的[A4-1 46886800133](https://github.com/sssssssssh/ssh_stock/actions/runs/46886800133)、[A4-2 46886799978](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799978)、[Publication 46886799797](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799797)均首次SUCCESS，不能替代失败的Main CI。

已确认 **CONFIRMED_TEST_ISOLATION_DEFECT**：旧测试修改共享标准库time.sleep；当前runtime_source中的Git子进程在Linux有界等待路径会调用同一sleep，其他模块等待也可能额外记录backoff。以原测试/原Worker函数体和Python标准库POSIX等待体进行确定性注入，两个场景均在精确调用序列断言失败；另一个配置访问故障注入揭示未隔离的scheduler_setting。该函数读取缓存app_config，不直接查询数据库；不能把配置依赖说成已确认数据库泄漏。**HISTORICAL_ROOT_CAUSE_UNCONFIRMED**，未证明上述缺陷是历史CI失败的唯一原因，未发现需修改生产Worker的证据。

最小修复仅限 `tests/unit/test_job_worker.py`：替换Worker持有的time引用，显式控制来源身份、配置和SessionLocal边界；保留真实run_worker/重连逻辑及精确 `[loop, backoff, loop, stopped]`，补充参数/次数、PendingRollbackError、最小退避、非数据库异常、上下文恢复及心跳停止/join断言。新增回归不修改业务、测量器、旧R6、manifest、资源阈值、工作流或安全插件。三个标准库诊断场景RED 3失败、GREEN 3通过，**不是正式pytest或完整应用导入验证**。本机现有Python缺少loguru/FastAPI/Ruff，不安装依赖；正式Worker、完整回归和全仓Ruff由本次新SHA的既有Actions验证，不提前记PASS。

2026-12-02 **23:13:27 +08:00**本轮有界Docker核验：Client **29.1.3**、Context **desktop-linux**、Server不可达，version返回1/157ms/5000ms上限，固定安全分类 **ENGINE_PIPE_NOT_FOUND**，Linux引擎管道不存在。stderr 224字节，SHA256 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`；不保存原文。只继续客户端context show/ls，均返回0，不执行info、ps或其他引擎采样。该观察只确认当前端点不可达，不证明WSL/安装损坏，也不解释历史Docker性能准入失败。需负责人在Docker Desktop确认Linux引擎达到Engine running后再安排有界核验；本轮不改配置或重启服务。

DIAG-01/02仍为独立审阅REVIEW_PASS；LIVE-PREFLIGHT-01复杂模板及02辅助User字段问题保持原证据，V3标准库24项离线验证通过。当前D0 **BLOCKED**、D1—D4 **NOT_MEASURED**；新诊断资源尚未授权或创建（0），不得因旧审批自动创建本轮资源。两次历史封闭波次、原预算、REVOKED lease及原始证据不改；旧Docker资源本轮不操作，因引擎不可达其当前完整存在性 **UNCONFIRMED**。原证据与本轮诊断仅LOCAL_ONLY，不声称跨电脑完整归档。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。新波次未启动、预算未重置、不进入FACTOR-03。下一步等待本轮新SHA四条既有CI并交ChatGPT独立审阅；任一失败即保留证据停止、不自动重跑。Docker恢复与D0/资源授权单独验收，不以Worker通过代替完整现场准入。

见[当前状态](../../PROJECT_STATUS.md#ci-stability-02-current)、[本轮任务书](BIZ-PERF-FACTOR-02-CI-STABILITY-02.md)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-02-baseline)及[决策](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-02)。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

<a id="gp-g03-closeout-handoff"></a>
<a id="gp-g03-closeout-final-handoff"></a>
<a id="biz-perf-factor-01-handoff"></a>

<a id="live-preflight-03-current"></a>

# 当前任务入口：FACTOR-02 CP-D / LIVE-PREFLIGHT-03（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-04-LIVE-PREFLIGHT-03**，检查点 **CP-D / D0_DOCKER_COMMAND_FAILED / LIVE_PREFLIGHT_BLOCKED / WAVE_CLOSED**。本轮仅临时预检脚本简化与只读现场核验；未进入D1—D4，不启动正式性能实验。

DIAG-01、DIAG-02已由ChatGPT独立审阅为 **REVIEW_PASS**，Docker诊断能力整改阶段 **CLOSED**；本机Ruff由同SHA Actions结果替代，已获接受。固定测量工程 `f4baf2adf0a6e1a1b134330d1d831463ea01dad8` 的四条既有CI均首次SUCCESS：[Main 46825126334](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126334)、[A4-1 46825126250](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126250)、[A4-2 46825126271](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126271)、[Publication 46825126457](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126457)。完整pytest **8724 passed、0 failed、1原有skipped**，覆盖率 **90.03%**，FACTOR-02 **188 passed**。这些只属于f4baf2ad，不归属于本次治理提交，不等于资源或性能验收；不重跑旧CI。

前两轮D0的复杂镜像Go模板失败、V2将镜像默认User作为必要字段的拒绝均为仓库外临时预检问题，不是正式Docker采样缺陷。V3复用原生JSON、固定镜像ID/Linux/架构、逐项持久化及SHA256能力，只将User/WorkingDir/Entrypoint改为有限辅助状态；声明卷风险仍须明确覆盖。实际App必须另行以显式数字非root UID/GID及既定隔离配置验证。标准库离线回归 **24 passed**：保留原16项，仅按本次明确契约调整T05/T14辅助字段断言并增加8项；无真实Docker调用或新依赖。V3实际镜像元数据及卷风险尚未验证，不能用离线通过代替现场结果。

本轮唯一完整D0在2026-12-02 **20:55:33 +08:00**的首个Docker命令 `docker version` 处真实失败：**ValueError / F02_DOCKER_UNAVAILABLE / return_code=1 / stderr_class=OTHER**，命令耗时 **172ms**、超时上限5000ms，stdout 233字节、stderr 224字节，stderr SHA256为 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`。未记录原始输出或任意异常文本。分类不支持认定Daemon故障、镜像缺失、权限或其他具体根因；当前及历史根因均 **UNCONFIRMED**。真实命令失败后立即停止，没有重试、定向补查或修改正式源码；前置Git/原证据检查已独立保存。

本轮Docker版本、Context、实际容器状态、镜像、卷、宿主内存和VHDX均未取得新的成功观测；上一轮29.1.3、12CPU/15.45GiB及容器状态仅为历史参考，不拼接成当前准入。新容器/卷/网络/镜像均 **0**，1200秒诊断资源预算未启动；新资源未申请或创建。原0de53cb4索引11项及前两轮67份D0材料大小/mtime/SHA256一致，原stash及backup ref保留；原波次封闭及REVOKED lease未改、预算未重置。既有Docker资源本轮未变更，但当前完整存在性/运行状态 **UNCONFIRMED**。原始证据仍 **LOCAL_ONLY**，正式文档提供跨电脑可读检查点，不宣称完整原始证据已跨电脑归档。

下一步先独立审阅本次真实Docker命令失败的安全证据，重新获得可达性证据后完成D0；不自行重启Docker/WSL、修改宿主配置或读取范围外主机日志。D0通过后才集中申请本轮1App/1PG/1卷的独立诊断资源授权，实际D2命令、10秒序列及Lease拒绝路径仍待验证。独立备用物理卷 **NOT_VERIFIED**、FULL_COLLECT_VERIFIED=NO、LIVE_ADMISSION=NOT_VERIFIED；正式性能测量恢复尚不具备完整依据，任何新性能波次另需明确授权。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。不进入FACTOR-03。此次仅四份治理文档集中登记，测量/业务/旧R6/manifest/阈值/测试/工作流均不改；本次治理SHA的正常自动CI以实际回执为准，提交前不预填成功，不为追填自身SHA重复提交。

见[当前状态](../../PROJECT_STATUS.md#live-preflight-03-current)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#live-preflight-03-baseline)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-live-preflight-03)。

---

## 历史任务与接续原文（以下为原日期事实，不是当前执行指针）

# 当前任务入口：FACTOR-02 CP-D / RESUME-03-DIAG-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-02**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**。本轮为独立代码审阅指出的两个小范围问题整改，不开展性能实验。

DIAG-01已完成工程验证，状态由DIAGNOSTICS_IMPLEMENTED_PENDING_CI接续为 **DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**。正式基准 `223f9c4394fd5ecd517d8b33dbb7ab9c0866395b`：完整pytest **8715 passed、0 failed、1原有skipped**，覆盖率 **90.04%**，FACTOR-02 **179 passed**；四条同SHA首次SUCCESS：[Main 46807580924](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580924)、[A4-1 46807580937](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580937)、[Publication 46807581023](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581023)、[A4-2 46807581068](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581068)。这些结果仅属于223f9c4，不归属本次DIAG-02新提交，也不代表原始性能故障已修复或最终独立验收通过。

本轮只修改监督器的Docker分类规则及现有离线测试：移除无Daemon上下文的connection refused和error during connect匹配，只保留明确提及Docker daemon的两个拒绝短语；PostgreSQL、内部服务及来源不明的连接错误归OTHER。F02_DOCKER_UNAVAILABLE语义、成功输出、共享截止、失败关闭及资源门槛不变。分类仍是安全辅助标签，不构成历史根因确认。

新增8项分类正反例和1项真实清理异常分支测试。RED为4 failed/5 passed（179项原测试未选入RED）；修复后FACTOR-02 **188 passed**，原179项定义/参数/断言完整保留。新清理测试先通过真实ResourceGuard初始门禁，再用Mock观察出口在记录第一次资源采样失败后注入EXIT_REQUIRES_VERIFICATION；真实monitor_arm撤销lease并调用observer.cleanup，第二次模拟Docker失败由真实清理异常分支处理。验证两次诊断顺序、UNCONFIRMED/RETAINED、lease.json为REVOKED、supervisor-1.json与wave.blocked.json结果一致及无敏感原文。此分支注入不代表生产观察循环可在失败后恢复成功，原失败粘滞逻辑未改。

本次实际改动为监督器、离线测试及五份治理文档；旧R6、backend、ResourceGuard、阈值、预算、manifest、工作流及安全插件不改。相关合同、Ruff、安全/范围检查及本次新SHA四条CI以实际执行回执为准；提交时不预填新SHA成功，不为追填自身SHA重复提交。最终独立审阅仍PENDING，任一必需CI失败即停止、不自动重跑。

波次0de53cb4-d078-4346-843d-221413e2d179及更早波次保持CLOSED，预算不重置，App/运行PG/独占卷及失败证据、stash/backup ref保留；本轮不exec、不创建/启动/停止/删除Docker资源，不重新执行历史失败命令。证据与测试临时材料仅在指定S盘仓库外目录，仍LOCAL_ONLY；不安装依赖或修改物理机/系统环境配置。宿主缺少Ruff执行器时明确NOT_RUN，采用既有Actions的同SHA全仓Ruff验收。

ROOT_CAUSE=UNCONFIRMED；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_SAMPLES=0/9。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。完成本轮提交及一次必要CI后停止，交ChatGPT独立审阅；任何新性能波次须重新取得负责人明确授权，不进入FACTOR-03。

见[本轮任务接续](BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md#resume-03-diag-02-current)、[当前状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-02)。

---

## 历史任务与接续原文（DIAG-01当前状态已同步实际CI，以下其余原文保留当时语境）

# 当前任务入口：FACTOR-02 CP-D / RESUME-03-DIAG-01（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-01**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**；历史故障结论 **ROOT_CAUSE_UNCONFIRMED**，不宣称原Docker故障已修复。

上一正式基准 `a12182aa2f04fffe4ba9a7a101231e9caf342afb` 的四条既有CI均首次SUCCESS：Main 46788162850、Publication 46788162843、A4-1 46788162990、A4-2 46788162825；完整pytest **8686 passed、0 failed、1原有skipped，覆盖率90.04%**。以上仅属于a12182a，不归属于本轮待提交修改；业务冻结4f78d020、原测量工程1f75b680不被重新归属。

只读诊断覆盖2026-12-02 01:28:30至01:30:00 UTC：历史事件记录App/PG的cgroup读取分别于01:29:09.995和01:29:10.198成功退出；App于01:29:10.526退出1，PG当前仍运行、未OOM。App日志仅有通用启动/执行失败码；daemon事件查询为空，历史事件完整性及原stderr不可确认。源码顺序只能提供候选，不能由未出现的事件证明top、stats或df失败；具体失败命令及首次原因均UNCONFIRMED。不重试原命令、不exec保留容器、不读取宿主日志。

最小整改仅监督器Docker封装及现有离线测试：固定阶段/操作/APP或PG角色、返回码、耗时/有效超时、输出字节数、stderr SHA256及白名单分类；不记录命令参数、stderr原文或异常消息。分类是有界字节匹配的诊断标签，不是原始故障因果结论。超时/客户端缺失无返回码时记录null，未捕获输出大小/哈希为null；成功输出保持原UTF-8内容。保留F02_DOCKER_UNAVAILABLE语义、共享截止、无重试及门槛；初始失败撤销lease、封闭波次、保留资源，后续及清理失败按发生顺序保存安全诊断。

本机确定性RED为25 failed/1 passed；新增回归完善后FACTOR-02模块 **179 passed**（原150项全部保留，新增29项）；涵盖非零退出、超时、客户端/daemon/容器/权限、固定字段/脱敏、诊断自身失败、初始撤销/封闭和后续二次失败。旧R6、治理/冻结合同及新SHA完整工程结果由实际测试与最终回执登记，不预填CI成功；本机无合适现成测试容器，不创建资源或安装依赖，完整工程/PG17/Ruff由既有GitHub Actions验证。

封闭波次 `0de53cb4-d078-4346-843d-221413e2d179` 及更早波次保持原状态/预算；该波次1次准入尝试、0业务执行、0有效样本/9，Smoke/Small/Medium各0/3。本轮新增资源0，不启动/停止/删除现有资源；App退出、PG和独占卷及原始失败证据保留，stash/backup ref不变。新证据仅存负责人指定S盘仓库外受保护目录，仍LOCAL_ONLY；不声称跨电脑归档。PERFORMANCE_BASELINE=NOT_MEASURED，无中位数或TOP5。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。下一步完成本次正常提交及同SHA既有CI后停止，交ChatGPT独立审阅；任一CI失败停止，不重跑。任何新性能波次须重新取得负责人明确批准，不进入FACTOR-03。

见[本轮任务](BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md)、[当前状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-01)。

---

## 历史任务与接续原文（以下原文保留当时状态，不是当前执行指针）

# 当前任务入口：FACTOR-02 RESUME-02 准入失败（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-02**，状态 **PARTIAL / CP-D / INITIAL_ADMISSION_FAILED / WAVE_CLOSED**；新波次授权已消费，未授权补跑或第二个波次。

ChatGPT已确认CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，CI_HOLD保持解除。测量使用独立干净只读副本，工程SHA为`1f75b68088040cdb3477d0d786725c9d4e634307`，业务SHA为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`，无真实.env。本次没有修改业务、测量器、测试、阈值、工作流或历史身份。

负责人已确认此前主动清理或停止过历史容器，要求按当前现场继续；原现场差异的负责人说明已解决，不再等待重复确认。当前原PG仍为Exit255/PID0，两个原卷及既有镜像保留；缺失的历史容器不能记为全部保留，也没有由本轮重建。原封闭波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`六份关键证据SHA256未变，stash及backup ref保留，原1次准入尝试/0业务执行/0有效样本及原预算事实不变。

重新执行普通宿主preflight通过且未创建波次；Docker Linux/WSL2为12CPU/15.45GiB，启动宿主可用内存约15.63GiB，VHDX逻辑及实际分配约36.43GiB，物理卷余量约397.82GiB，主证据卷约25.07GiB，独立备用卷约1967.8GiB。固定镜像身份及PG17.12核对通过。正式begin-wave准确返回wave_started=true，唯一新波次为`0de53cb4-d078-4346-843d-221413e2d179`，独立28800秒预算从2026-12-02T01:28:34Z附近开始，实际精确时钟保存在原wave.json中，没有重置。

本轮实际新建1个PG、1个App及1个独占卷。首臂run_id为`632355e4-c2e3-4f9d-b833-69cdd066ee04`；初始实时准入在CONTAINER_RESOURCES阶段失败：error_class=ValueError，error_code=F02_DOCKER_UNAVAILABLE，reason=F02_INITIAL_ADMISSION_FAILED。监督器确认撤销lease并封闭新波次，未签发ADMITTED lease，未进入ResourceGuard初始门禁；首次失败回执及claim保留。约35.359秒为wave持久化至blocked记录的实际间隔，不是业务耗时或可恢复预算；失败后拒绝后续臂，没有补跑或创建第二个新波次。

App已退出，Exit1/PID0/未OOM；未生成业务数据库创建意图、实际创建回执或根任务记录，独立只读查询仅有四个控制/模板数据库，确认业务根任务0、有效样本0。PG运行中保留、独占卷及失败证据保留，不执行DROP或删除资源。当前仅能确认安全失败阶段和错误码，未保留具体Docker子命令的安全诊断细节，精确根因UNCONFIRMED；不得认定为VHDX缺陷或旧首次失败的同一原因。

Smoke/Small/Medium均0/3，CP-E至CP-H未执行，PERFORMANCE_BASELINE=NOT_MEASURED；wall time、中位数、SQL、业务阶段、CPU/内存全程数据、输出等价性、发布、事务及TOP5均NOT_MEASURED，不用静态推断补齐。宿主预检及begin-wave状态一致性在本次真实路径得到核验，初始失败撤销/封闭/保留保护已落实；全程运行资源门禁及观测开销≤3%尚未验收。

上一治理基准`003d5dbd2d16f28b132215984e3e2b5e563938e3`四条CI均attempt1/SUCCESS：Main 46708201733、Publication 46708201727、A4-1 46708201548、A4-2 46708201337，完整pytest 8686 passed/0 failed/1原有skip、覆盖率90.04%。这些是003d5dbd的工程结果，不归属本次后续治理提交，也不是性能样本；没有重跑旧CI或原失败Run的attempt3。

原始失败证据及完整执行回执仍LOCAL_ONLY。当前仅集中更新四份治理文档，实际最终治理SHA、合同测试和既有CI路由结果见本轮执行回执，不提前宣称新SHA通过。下一步交ChatGPT独立审阅新失败回执及有界诊断需求；本轮停止，不自行修复、重启波次或进入FACTOR-03。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。

见[本次封闭决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02-admission-stop)。

---

## 历史任务与接续原文（下方保留用户确认前的当时状态，不是当前执行指针）

# 当前接续：FACTOR-02 CP-D / RESUME-02（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-02**，状态 **PARTIAL / CP-D / ORIGINAL_RESOURCE_HOLD**；工程验收通过，CI_HOLD已解除，本轮独立新波次已授权，当前尚未启动。

ChatGPT已正式确认CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，并解除CI_HOLD。工程基准为`1f75b68088040cdb3477d0d786725c9d4e634307`，冻结业务仍为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`；Main CI 46687094300、Publication 46687095114、A4-1 46687095017、A4-2 46687095220、Observer contracts 46687094821均同SHA、attempt 1 / SUCCESS。完整pytest为8686 passed、0 failed、1原有skip，覆盖率90.04%；这是工程验收，不是实际性能验收。

负责人通过RESUME-02批准一个全新独立波次、1个PG17容器、1个独占卷及最多9个串行App，独立8小时预算；不需要逐臂重复批准。本轮未改业务、测量器、阈值或历史身份，也未重跑旧CI。

本轮Docker 29.1.3 Linux/WSL2可达，12CPU、15.45GiB；宿主可用内存约16.4GiB。正式工具不带--begin-wave的只读预检返回HOST_READY_CONTAINER_ADMISSION_PENDING，wave_started=false、wave_present=false；VHDX逻辑及实际分配均约36.43GiB，所在卷余量397.9GiB，主证据卷约25.3GiB、独立备用卷约1967.8GiB，证据目录限制ACL已设置。宿主预检通过不等于实时准入通过。

历史现场出现必须确认的差异：按精确ID查询，原失败App、两个PG17诊断容器及CI-STABILITY诊断容器在当前daemon中均不存在；原PG仍存在，但已Exit 255/PID 0、未OOM，与上轮运行状态不同。原独占卷和诊断卷仍存在，两份既有App/PG镜像ID匹配。未启动、停止或删除任何旧资源；缺失/退出原因UNCONFIRMED，已请求负责人说明，不能宣称原容器全部保留。

原封闭波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`的wave、blocked、claim、lease、监督及失败回执六项SHA256全部未变，stash及backup ref保留。原1次准入尝试、0业务执行、0有效样本及原预算事实不变。新波次尚未创建，新预算未消费，新增Docker资源0、业务根任务0；Smoke/Small/Medium均0/3，CP-E至CP-H未执行，PERFORMANCE_BASELINE=NOT_MEASURED，中位数及TOP5均NOT_MEASURED。

当前停止于CP-D的历史现场保护前置核验，等待缺失资源的负责人说明和接续审阅；不因宿主资源通过而越过该不确定状态。不重建旧容器、不恢复旧波次、不自动开启新波次。本轮原始证据仍LOCAL_ONLY；正式治理提交SHA与实际工具工程SHA分开，提交CI以其真实路由和结果为准，不继承1f75b680的完整工程结果。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。原PG17、Worker、Linux监督器及首次实际准入的历史精确原因仍UNCONFIRMED；不重新启动CI专项整改或FACTOR-03。

见[当前状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[接续决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02)。

---

## 历史任务与接续原文（下方原文保留对应轮次，不是当前执行指针）

# 当前接续：FACTOR-02 CP-D / CI-STABILITY-01（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CPD-FIX-01 / CI-STABILITY-01**，状态 **PARTIAL / CP-D / CI_HOLD**；FACTOR-01为REVIEW_PASS。整改基准d75cad55、业务4f78d020；原三项测量器修复保留。本轮仅三份获准测试/安全插件文件和四份治理文档，取得确定性缺陷证据后正常提交推送master，新SHA只触发既有四条CI一次；任一失败停止，不重跑原Run attempt 3。

d75cad55三条辅助CI成功，Main 46644659354两次失败：attempt 1为8550 passed/1 failed/1原有skip（PG17）；定向PG17诊断5次调用通过、REVIEW_PASS，根因UNCONFIRMED。attempt 2为8549 passed/2 failed/1原有skip、90.04%；PG17、Worker重连和FACTOR-02 150项通过，新增离线监督器native_exit/setup_hang失败，后续构建/前端/浏览器未执行，聚合FAIL，工程验收未完成。

本轮目录/prefix/fsync慢准备注入原测试6 RED，监督器正确拒绝启动；测试准备时钟解耦后同条件6 GREEN，启动后的真实250ms预算与真实固定子进程回收保持。监督器111、离线合同/导入隔离/parity 197、安全插件/脱敏155、FACTOR-02 150项本地通过；治理/历史合同、全仓Ruff及diff检查通过；新SHA完整CI待实际验收。人工注入证明测试设计缺陷，不回填原CI因果；PG17、Worker及原准入失败精确原因仍UNCONFIRMED。

安全插件只新增固定文件/函数/14参数节点/Blob/七标签白名单，旧observer合同及脱敏/结果不变。获单独批准的1个无网络App仅供15分钟总执行预算内回归，无新数据库/卷，不启动旧容器。见[当前状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-01)。

原RESUME阶段已确认Docker Linux/WSL2恢复，宿主资源和独立证据卷预检通过；创建1个专用PG17.12、1卷及第一臂App。波次3d368d02-ee6a-40cc-92e5-e3d9d3b62e09已启动并因第一臂初始实时准入失败而封闭；消费1次准入尝试、0业务根任务、0业务库、0有效样本，三规模均0/3。App已退出，PG/控制库/卷和全部失败证据保留。不补跑、不重置预算、不启动第二臂。

活动VHDX快照曾抛出身份变化错误，后续单次只读采样未复现；首次准入的具体原因仍UNCONFIRMED。本次实施已获准三项最小整改：活动VHDX稳定身份/容量分离、初始拒绝安全阶段/错误码及完整失败保护、波次持久化状态一致性。不改业务、v14_test_database、overhead、V4 manifest、business_sql_snapshot、旧R6、原断言或工作流。本机FACTOR-02 150 passed；固定旧参考函数RED 28 failed/2 passed；扩大合同748 passed/1既有Windows精确CRLF/LF失败，未改断言，最终Linux/PG17/Ruff以新提交CI为准。见[项目状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)、[基线摘要](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md)、[原中止决定](../../DECISION_LOG.md#dec-20261201-biz-perf-factor-02-resume-001)及[限定整改决定](../../DECISION_LOG.md#dec-20261201-biz-perf-factor-02-cpd-fix-01)。

原失败App/PG/独占卷及wave、blocked、claim、lease、失败回执均保留；原始证据仍LOCAL_ONLY。此次新增Docker资源0、业务执行0、有效样本0，PERFORMANCE_BASELINE=NOT_MEASURED。原8小时预算未重置；未恢复封闭波次，未授权或创建新波次。

## 正式版本与当前事实

上一正式基准master `22bd37eb41f07a7f1e3b35969fcf3d5de5db48e6`；同SHA [Main CI 46216695108](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695108)、[Publication 46216695105](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695105)、[A4-1 46216695102](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695102)、[A4-2 46216695116](https://github.com/sssssssssh/ssh_stock/actions/runs/46216695116)均SUCCESS，**8400 passed、0 failed、1原有skipped，覆盖率90.04%**。两项业务优化、W04A历史分离及R1 V4已验证发布；这些数字仅属于22bd37e，当前e303f913工程结果和本次实际准入结果见上方，不归属于本轮未提交治理修改。

原188项由负责人手动清理并逐项核验完成，15项原件未变；12源码/测试Git内容已由正式版本完整覆盖，3治理旧稿已接续，无独有业务成果。限定路径stash保护15项后，原电脑从84d8374f正常快进22bd37e；本次文档登记前实测HEAD/origin/master/云端一致且CLEAN，暂存空、无冲突。原恢复副本、旧stash及backup ref保留，本轮新增保护stash也保留。最终提交推送后再验原电脑同步，不能用其他克隆代替。

[章程v1.1](../../PROJECT_CHARTER.md#charter-v1-1-approved)与[路线图v1.1](../../PROJECT_ROADMAP.md#roadmap-v1-1-approved)已经负责人于2026-11-29正式批准；长期范围、能力分级及推进顺序确认，保留v1历史语境。全量历史归档及Native开发停止。

**S3/S4：BLOCKED；W05：HOLD_REAL_EXECUTION；C2：NOT_ADMITTED；因子计算性能：PERFORMANCE_OPEN。** R1 V4仅OFFLINE_INTEGRITY_ONLY、execution_authorized=false，不授予真实数据库、Worker、性能或生产权限；不改旧manifest/pin、测试断言或工作流。

## 新会话接续与收尾门禁

先按[AGENTS](../../AGENTS.md)核对实际master与GitHub，依次阅读章程、状态、路线图、决策和本入口，再按业务权威顺序读[PRD](../股票机会发现系统_PRD_V1.0.md)、[系统设计](../股票机会发现系统_系统设计_V1.0.md)、[规则](../../PROJECT_RULES.md#current-rule-index)、[README](../../README.md#current-operation-entry)。无需退役的188项文件、本机临时报告或旧聊天才能接续；旧入口的清理阻塞/待批准措辞由当前状态和最新决策接续。

此前GP-G03-CLOSEOUT-FINAL的治理提交已发布为4f78d020；本轮测量工具新提交须通过现有完整工程CI并核验原电脑同步。工程CI不代表资源准入或实际性能通过；最终SHA/CI以交付回执和Actions为准。本轮随后交ChatGPT独立审阅。

下一步完成CI-STABILITY-01有效整改、治理同步及新SHA一次必要CI后停止；任一CI失败保留证据、不再重跑，由ChatGPT独立审阅CPD-FIX-01，再另行决定恢复/新波次/预算授权。原波次已封闭，不能直接继续其余八臂、补跑首臂或建立新波次重置预算。当前仍为CP-D，CP-E至CP-H未完成；不关闭监督、不启动FACTOR-03或优化比较。

最新事实见[项目状态](../../PROJECT_STATUS.md#biz-perf-factor-01-current)，批准和接续见[本轮决策](../../DECISION_LOG.md#dec-20261129-gp-g03-closeout-final-001)。任务编号仅取两份文档当前区域唯一“唯一任务”行，历史编号不参与判定。

---

## 历史任务与接续原文（以下均非当前执行指针）

### SIMPLIFY-FINAL历史接续快照（保留当时事实）

<a id="g02-handoff-20261127"></a>
<a id="g01-handoff-20261127"></a>
<a id="gp-simplify-final-handoff"></a>

# 当前接续：项目精简收尾及正式版本同步（2026-11-28）

唯一任务：**GP-G03-SIMPLIFY-FINAL**。执行范围为现有验证工作树的三份治理文档与任务入口测试最小整改、新提交完整 CI、按仓库规则正式同步云端 master，以及独立干净检出恢复核对；业务源码保持已验证内容。原 master 脏工作区不强制同步，结束后停止，下一性能任务另行安排。

## 版本与验收依据

验证版本 `358faf0d5bba7bd3c51f9356b04aa5ca28b44a25` 的[完整 CI 46132408023](https://github.com/sssssssssh/ssh_stock/actions/runs/46132408023)已成功：**8395 passed、1 skipped、0 failed，覆盖率90.03%**。单次 JSON 序列化、候选复合主键等值 JOIN 的当前正确性验证及历史身份整改通过；原38项与后续25项失败全部通过。上述数字仅对应该 SHA，本轮新提交须独立取得完整 CI，不继承旧版本成功。

**S3/S4：BLOCKED；W05：HOLD_REAL_EXECUTION；C2：NOT_ADMITTED；因子计算性能：PERFORMANCE_OPEN。** 历史冻结与全部 R1 manifest 不改，V4 execution_authorized=false；工程 CI 不授予性能/生产运行资格。

停止历史全量归档、D01–D23逐批补证、旧121路径发布计划和 Native 基础设施继续开发。保留已提取的必要技术约束、正式 tracked 文件、历史 Git/manifest 和备份。清理实际 **0/188，审批 BLOCKED**；原 CSV 范围与受保护恢复材料保留，不重试此前被拒绝的删除，不换工具绕过。清理未完成不阻塞云端发布，但原203路径脏工作区同步保持 BLOCKED。

当前任务编号只从本文件和 PROJECT_STATUS 顶部的唯一“唯一任务”行提取；两者必须一致，不以历史正文里的旧编号当现时入口。结构、链接、锚点、历史决策和安全门禁检查继续有效。

下一阶段回归**因子计算性能优化**，沿真实业务链路定位当前瓶颈、最小等价优化及有预算的分级验证；正式整体性能尚未验收。本轮不启动下一阶段性能实验，不重新建设 Native 或大型历史审计工具。最新事实见[当前状态](../../PROJECT_STATUS.md#gp-simplify-final-current)及[本轮决定](../../DECISION_LOG.md#dec-20261128-gp-simplify-final-001)。

---


## SIMPLIFY-02/R1 历史接续快照（保留当时事实，已由顶部接续）


# 当前接续：GP-G03-SIMPLIFY-02-R1（2026-11-28）

本轮只在现有验证分支整改历史身份约束；原 master 保护，不合并。保留V1/V2/V3和W04A历史pin，以独立V4固定内容身份验证当前源码；仅OFFLINE_INTEGRITY_ONLY、execution_authorized=false，不提供运行许可。前轮38失败已逐节点匹配LF副本159项定向通过；完整Linux/PG17/Ruff仍待当前SHA CI，本机业务集合缺loguru收集中止，不冒充通过。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、PERFORMANCE_OPEN不变。188清理仍受既有策略拒绝约束，无正常许可则BLOCKED，不绕过。见[本轮决定](../../DECISION_LOG.md#dec-20261128-gp-simplify-02-r1-001)及[当前状态](../../PROJECT_STATUS.md#gp-simplify-02-current)。485e009的完整CI原38项已全部通过，但新增25项旧六文件保护失败；补充恢复原W04A测试模块字节，A20只在准备fixture中接收固定历史树，当前治理另行验证，旧六文件负例/固定pin不改。补充CI仍PENDING。下列为前轮精简范围和执行记录。

空间的性能恢复主线不变。负责人有条件批准 SIMPLIFY-01 精确 CSV：原 201 个未提交路径保留13个，清理188个 untracked；正式 tracked 文件全部保留。
本轮仅测试解耦、必要结论提取、精确文件清理和当前源码验证。停止 D01–D23 全量归档、旧121路径波次及 C2 Native 继续开发。两份临时恢复/盘点报告已退役，接续依据是 [当前状态](../../PROJECT_STATUS.md#gp-simplify-02-current)与 [本轮决定](../../DECISION_LOG.md#dec-20261128-gp-simplify-02-001)。

实际删除目前 **0/188**：精确清理命令被自动审批策略拒绝，未执行删除；文件仍保留，Native 为 RETIREMENT_PENDING_LOCAL。已批准的退役决定不等于文件已清理，当前整改不能宣称整体验收 PASS。

验证门禁HOLD：首轮10488个case中43失败、1跳过；5项当前测试兼容问题已本地修正待验证，38项是三份治理文档/业务源码改变后旧W04A/R1身份拒绝。旧pin、manifest及正式安全断言不改，master不接续。必要兼容整改另涉及既有tracked的candidate preparation 04和publication lookup v13两个测试文件，共15整改候选，188删除范围不变。

- 当前起点 master/HEAD/origin/master/live GitHub master：`84d8374f2954ac4996254350e3d96c575ebfead7`。旧该 SHA 四条工程 CI success 不证明当前字节或 skipped 性能/容量通过。
- Publication 保留单次 JSON 和候选 PK 等值 JOIN；candidate 单测直接捕获真实 SQL/bind 并保留 legacy 金标，不再依赖历史 profile。JSON 对象键/嵌套值及晚序列化失败回滚、新旧五状态/JSONB/首次原像均需当前测试。
- 保留三份核心治理文件、publication/候选单测、lookup equality、offline05，以及 R6 contract/runner/host disk guard 与其三个测试，共13路径。本次不大重构 runner。
- D01/D02 HOLD 只保留历史来源/计时局限；S1 未达正式目标、S2 NOT_PAIRED、S3 OOM/满盘/SIGBUS 未通过。失败/未知/旧身份不写为当前验收。
- S3/S4 保持连接前 BLOCKED；C2 NOT_ADMITTED，Native 文件及未跟踪 workflow 按精确清单退役；已提交 metadata probe 及测试不改。W05 HOLD_REAL_EXECUTION，双 Gate 不继承其他许可。
- 不改旧 EXPECTED_HEAD/source manifest；清理使旧 admission 失效。临时文件恢复与现有 stash/backup 保全均不代表 runtime admission。
- 当前 Docker Linux daemon 不可用；使用独立验证分支的 GitHub Actions 隔离 PG17/完整回归，必要门禁通过才接续 master。只精确暂存获准保留文件，不用 git add -A，不上传清理副本或凭据。
- 结束交付仅仓库外短回执和 final diff（已发布则用 SHA/CI 链接），不建立新的大型归档体系。完成后停止，下一性能任务另行安排。

正式业务边界继续遵守 PRD → 系统设计 → PROJECT_RULES → README；长期目标、功能能力与阶段依赖仍由章程/路线图/当前状态管理。历史任务/冻结原件与正式 Git 历史不删除或改写。
下方旧入口仅适用于原日期；退役链接改为带标注的历史路径，不可据此恢复执行。


下方旧“当前/下一步/已授权”、旧 SHA、R5-R1 待办和 C2 历史通过数均按原日期及证据范围保留；
它们不覆盖顶部 G01 交接，也不重新授予运行、提交或推送许可。

## 因子计算恢复闭环最新接续（2026-11-17 R5 独立审阅后）

- R3：`R3_REVIEWED_PASS_DIAGNOSTIC_ONLY`；R4：`R4_REVIEWED_PASS_SOURCE_OPTIMIZATION_DIAGNOSTIC_ONLY`；R5：`R5_REVIEWED_PASS_BASELINE_EXECUTION_ONLY_WITH_CAVEATS`；整体恢复仍 `OPEN / PARTIAL`。
- R5 已有真实 PG17 执行证据：74 个 PG 集成 case、4 个离线 case，均通过；8 个证据文件 SHA256 匹配；当前 base DB 只读审计确认无候选残留/活动任务。详见 `docs/acceptance/FACTOR_RECOVERY_05_PG17_ISOLATED_01_INDEPENDENT_REVIEW.md`。
- R5 口径限制：74 个集成 case 中 6 个是历史 rejected-candidate 实现证明，68 个测试当前实现；4 个离线 case 来自未跟踪本地文件；R5 使用干净 HEAD `45ff428d...`，未覆盖 R4 未提交工作树；基准仅 NEW_ONLY 500/3450 行且未证明端到端提速。
- 原 GP 会话 queue id `01a1e8e4-7409-7d50-a094-60f0df24f6aa` 是重复的旧 R5 请求，仍 pending，应视为 superseded，不要重跑。Codex 当前没有活动 R5 turn。
- 下一步：R5-R1，在隔离 PG17 中以 R4 当前工作树运行最小 Worker/FactorService 交叉集成子集；通过独立审阅后再规划 R6 S1-S4 规模验证。
- R4 工作树未提交；HEAD/origin/master=`45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`。禁止覆盖/清理既有修改。生产/云端 PG、真实 Raw/Derived、Tushare、正式长期 Worker、全市场重算、正式容量和部署均不在现有授权内。R5 容器/卷保留，等待 R5-R1 交叉验证。

---

## FACTOR-RECOVERY-06 当前状态（2026-11-17 17:28）

- R3：独立审阅通过（PG17.12、82 单测、36+3、VACUUM 395 条报告全部验证）。
- R4：独立审阅通过（120 单测、32 Publication PG17 集成测试、Ruff/CLI PASS、36+3、94 工件哈希匹配、VACUUM 395 条报告全部验证）。3450 行 NEW_ONLY / EXISTING_ONLY / MIXED 的 upsert wall 中位数相对 R3 分别改善 28.29% / 30.07% / 24.00%；JSON dumps 6928→14，逐行 6900→0，bind bytes 与 SQL/输出语义保持一致。
- R4 代码仍为未提交工作树；HEAD/origin/master = `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`；无 commit/push/CI。生产库、正式 Worker、Tushare、部署均未触碰。
- 整体因子计算恢复仍 `OPEN / PARTIAL`。下一步建议 R5 有界、分级、纯合成数据的真实因子计算端到端验证；先设计规模与资源预算并取得单独批准，不从 R4 自动推导大规模或生产许可。
- 详细结果：`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_RECEIPT.md`、`docs/acceptance/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_EVIDENCE.json`、Docker review sidecar。

---

## FACTOR-RECOVERY-06 R4 当前唯一执行接续（2026-11-17）

R3 已完成并独立审阅通过：36/36 matrix、3/3 plan-only、82/82 单元测试、Ruff PASS；PG17.12、Alembic current=head=0058；五表 VACUUM VERBOSE 390 条 cell 报告全部 VERIFIED，dead-not-yet-removable=0；39 组清理和最终精确审计通过。R3 仅为隔离诊断，不代表生产恢复。

当前唯一任务：FACTOR-RECOVERY-06-R4-JSON-NORMALIZATION（退役历史路径：`docs/tasks/FACTOR-RECOVERY-06-R4-JSON-NORMALIZATION.md`）。R3 的 3450 EXISTING_ONLY 测得 697.0ms upsert 中位数、113.6ms JSON dumps；逐行 row_key/row_data 产生 6900 次 dumps，批次级又重复归一化。R4 只做等价性验证后的最小 JSON 单次序列化优化，保留 preimage、SQL、500 行批次、事务和发布语义。

- 当前目标 SHA：`45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908`；R4 源码变更将是未提交工作树，必须记录源文件 SHA 与 diff SHA，不得冒称干净提交。
- R4 专用 PG17 DB：`ssh_stock_recovery_profile_r4_test`；新 evidence：`/evidence/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_R4`。
- Codex 当前只负责实现与静态检查；不得在 Windows 执行 Python/pytest/Ruff/Docker。独立审阅者之后执行等价测试、相关单测、Ruff 和真实 PG17 36+3 对照。
- R1/R2/R3 DB 与原始 evidence 保留；无生产数据库、正式 Worker、Tushare、部署、commit/push/CI。整体恢复仍 OPEN / PARTIAL。

---

## FACTOR-RECOVERY-06 最新状态（2026-11-17）

**R3_REVIEWED_PASS_DIAGNOSTIC_ONLY**：目标 SHA `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908` 的隔离 Docker PG17.12 诊断已独立验收。82/82 单元测试、Ruff、CLI help 通过；36/36 matrix、3/3 plan-only 通过；94 个工件哈希匹配；390 条五表 VACUUM VERBOSE cell 报告与 5 条矩阵 gate 报告全部 VERIFIED，dead-not-yet-removable 最大值 0；39 组数据全部清理，最终公开/候选数据及活动任务均为 0。详见 DEC-20261117-002、FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_RECEIPT.md 与独立 review sidecar。

R3 发现 3450 EXISTING_ONLY 中位 upsert 697.0ms；JSON dumps 113.6ms；每 3450 行出现 6900 次逐行 JSON dumps，且 lookup/store 批次又重复归一化。索引使用正常，当前更值得优化的是重复 Python/JSON 准备和完整 preimage payload。

**整体因子计算恢复仍 OPEN / PARTIAL。** 下一阶段 R4 为最小 JSON normalization 优化与等价性验证；不得声称 144 万行容量或生产恢复。R1/R2 保留且不覆盖；无生产库访问、无正式 Worker、无部署、无 commit/push/CI。

---

## FACTOR-RECOVERY-06 R3 当前唯一执行接续（2026-11-17）

负责人已在本会话明确批准在精确 SHA `45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908` 上执行 R3：现有隔离 Docker PostgreSQL 17、纯合成数据、36 个 EXPLAIN-free matrix cells + 3 个独立 plan-only cells。授权记录见 [DEC-20261117-001](../../DECISION_LOG.md)。

- 当前任务：FACTOR-RECOVERY-06 R3（退役历史路径：`docs/tasks/FACTOR-RECOVERY-06-R3-VACUUM-VERBOSE.md`），状态 `OWNER_APPROVED / IMPLEMENTED / DOCKER_REVIEW_PENDING`；本地 HEAD 与 origin/master 均为目标 SHA，工作区只有既有未跟踪交付物，无提交推送。
- R1：36+3 执行完成但死元组污染性能基线，`INVALIDATED_FOR_PERFORMANCE_CONCLUSIONS`；原数据库与证据保留。
- R2：估算 n_dead_tup 触发 fail-closed，候选 upsert 前停止；精确审计为空，15 组清理完成，原数据库与证据保留。
- R3：已实现 VACUUM VERBOSE 物理清理 notice 解析、精确 COUNT(*)、setup/teardown 独立证据及失败关闭；单元测试、Ruff、CLI help 和 PG17 36+3 尚待独立 Docker 审阅者执行，不预填结果。
- R3 数据库：`ssh_stock_recovery_profile_r3_test`；证据目录：`/evidence/FACTOR_RECOVERY_06_PG17_SQL_PROFILE_01_R3`。运行前须重新核验 PG17 版本、物理 system_identifier、`v14.test_instance`、secret、只读源码挂载、可写证据卷及目标 SHA。
- 本次许可仅覆盖上述隔离诊断与其定向验证。禁止访问生产/云端业务库、读取主机 `.env`、启动正式 API/Scheduler/Worker、拉取 Tushare、全市场补算、容量/生产性能验收、修改业务 SQL/算法/Schema/迁移、部署、GitHub Environment 操作、提交/推送/CI。R3 是 controlled warm-cache profile，不代表 cold-cache、生产提速或因子计算恢复完成。
- R3 完成后：独立审阅真实调用链、SQL 分类、计划与计时，形成瓶颈归因；整体因子计算恢复继续 `OPEN / PARTIAL`。若后续需要业务代码修改或业务库操作，须按其实际影响范围另行明确授权，不从 R3 许可推导。

---

# 开发任务管理与新会话接续规范

## G0 治理收口最新接续（2026-11-06）

04-E 已 CLOSED；G0-W00 只读事实核查及补充报告已完成独立技术审阅，事实核查通过，
不等于负责人已完成全部治理验收。本轮 G0 / GOV-20261102-001 文档收口及 master 提交推送
已获负责人明确批准，当前步骤为最终文档提交和普通 CI 核验。
CI 完成前保持 REVIEW_PENDING / CI_PENDING；最终 SHA、Run ID 及结果须以本次 GitHub
真实返回为准，不预填成功，不反复提交追填文档自身 SHA。验证满足后仅建议
G0_CLOSEOUT_VERIFIED / OWNER_FINAL_CONFIRMATION_PENDING，负责人最终确认后才能标 DONE。
完成后仅申请 P0-W01 独立授权；P0-W01/W02 仍须另批，不自动启动下一阶段。
03-A-R1 保持 PARTIAL，Windows OFF 根因 UNKNOWN，三对 ≤3% 未验证。
03-B 已有环境适配；历史 Run 41991816127 已完成一次合成诊断，其 completed/success
及 `BIZ03_COMPLETE_DIAGNOSTIC_ONLY` 不等于正式性能、容量或生产许可。
03-B 后续运行审批引用未完整登记；不推测历史违规，不复用旧身份或推导当前运行授权。
04-F 为 NOT_STARTED，正式容量 PENDING，生产读性能授权 NOT_AUTHORIZED。
基线、来源及完整状态见 [PROJECT_STATUS](../../PROJECT_STATUS.md)，本轮授权及旧重复编号
消歧见 [DEC-20261106-001](../../DECISION_LOG.md)。下方旧接续指针和原任务编号完整保留，
仅代表各自历史阶段，不重新授予执行或提交推送许可。

2026-11-06最新接续：[BIZ-PERF-04-E](BIZ-PERF-04-E.md)，负责人已明确授权离线证据包
开发及master提交推送。基线946db567的四条CI成功后实施；04-D真实安装原件另行追加归档。
04-E交付仍须精确提交普通CI和负责人审阅；完整性不等于性能/容量/生产资格，不进入04-F。
下方较早轮次的当前任务/禁止提交文字保留历史语境，以PROJECT_STATUS顶部及最新指令为准。

2026-11-05 当前接续：仅 BIZ-PERF-04-A SQL 终态计数一致性修复，交付后停止。
详见 [04-A 合同](../acceptance/BIZ_PERF_04_A.md)，不进入 04-B～F，不重跑 BIZ03。

2026-11-05当前接续：BIZ-PERF-03-B环境适配已获开发/离线验证/master交付授权，
真实性能Workflow、Environment设置和W02未批准。先读PROJECT_STATUS顶部和
[独立操作说明](../acceptance/BIZ_PERF_03_B_actions_runbook.md)，完成交付后停止等待审阅。
下方CI-OPT-02历史指针不授权恢复B0、修改observer或追加性能实验。

2026-11-04 当前任务入口：[CI-OPT-02](CI-OPT-02.md)。负责人已确认方案B；本轮B0因Linux128失败已撤回，
恢复原串行，W03 PARTIAL、B1禁用。先审阅失败与双PG前置差异，不追加无限试跑。下方CI-OPT-01文字为前轮记录，不能复用批准。

2026-11-03 接续补充：当前已获批支撑任务为 [CI-OPT-01](CI-OPT-01.md)，W00 已审阅、
2026-11-04 接续核验 W01/W02 本地218项通过；网络已恢复，W03 已获明确 master 提交推送及普通 CI 验收授权。
实际进度以 PROJECT_STATUS 最新指针为准。原下文治理收口范围保留历史语境。
该任务不关闭 BIZ-PERF-03-A-R1 的 PARTIAL，不授权生产或高成本实验；编排与业务验收分别报告。

版本：治理基准 v1 收口草案；2026-11-02；治理任务已交付，待负责人最终验收。
五份基础治理文件已在 `31bf700c77b86fcb9be59787a0bde76d6f7d85bd` 提交推送。
当前治理任务 [GOV-20261102-001](../../PROJECT_STATUS.md) 保持 REVIEW_PENDING；
本轮仅整理 AGENTS、PROJECT_STATUS 和本规范，不提交推送，不开展业务实施。

## 1. 文件职责与阅读顺序

1. 读取现有 AGENTS，执行 Git 状态核查，确认 master、HEAD、origin/master 和 GitHub master。
2. 完整读取[PROJECT_CHARTER.md](../../PROJECT_CHARTER.md)，确认目标与不可随意改变的边界。
3. 完整读取[PROJECT_STATUS.md](../../PROJECT_STATUS.md)，定位唯一任务、问题台账、下一步与阻塞。
4. 完整读取[PROJECT_ROADMAP.md](../../PROJECT_ROADMAP.md)，核对阶段依赖。
5. 完整读取[DECISION_LOG.md](../../DECISION_LOG.md)，核对既有决策与授权边界。
6. 完整读取本文件 [docs/tasks/README.md](README.md)，确认任务流程与接续规则。
7. 按 AGENTS 的业务权威顺序阅读相关 PRD、系统设计、PROJECT_RULES、README，再读当前任务书、真实代码和测试。

顺序是接续方法，不重排原业务文档的权威关系。负责人最新明确要求优先；本规范不能授予
超出当前会话的高风险操作权限。发现差异先写清证据与冲突，不能自行换主线。

## 2. 任务编号与存放

- 保留全部已有 BIZ-PERF、WORKER、Mxx、A4/G1 编号，不重命名历史任务或重新起同义任务。
- 新治理任务使用 GOV-YYYYMMDD-NNN；本轮唯一编号为 GOV-20261102-001。
- 现有主线续项优先沿用原任务编号并增加修订号，如 BIZ-PERF-03-A-R1；这只是命名示例，不代表获批。
- 全新业务任务只有负责人批准后才登记领域、编号和范围，避免新会话自行创造下一个 Milestone。
- 后续单任务可用 docs/tasks/<任务编号>.md；一个规范化文件记录范围、执行及验收，外部 DOCX/MD 是需求来源。
- 2026-11-03 已登记续项 BIZ-PERF-03-A-R1-DOC-CLOSEOUT（最终 CI 证据同步）：
  沿用 [R1 closeout 第 6 节](../acceptance/BIZ_PERF_03_A_R1_closeout.md#6-ci-执行结果与性能验收边界最终证据同步)
  与 [verification.json](../acceptance/biz_perf_03_a_r1/verification.json) 记录；仅文档授权，
  16ef3062 工程回归 PASS、R1 PARTIAL，不新建重复任务书或新的索引机制。
- 如附件存在本机绝对路径，接续记录提取仓库相对路径及必要摘要，不提交用户路径、秘密或生产数据。
- 没有获得附件时，先查仓库记录；确实缺失才向负责人索取，不猜测未读的任务内容。

## 3. 任务书必填信息

| 字段 | 要求 |
| --- | --- |
| 身份 | 任务编号、修订、日期、负责人、当前状态 |
| 基线 | 完整代码 SHA、分支、工作区状态、远端核查时间；文档 SHA 与代码 SHA 分开 |
| 目标/问题 | 与章程、当前主线、问题编号及路线图阶段的关系；已有实现和待解决缺口 |
| 范围/非目标 | 明确允许路径与禁止变更；不能通过建议扩展已封版模块 |
| 前置与依赖 | 数据/来源身份、资源、平台、环境、授权与前序验收 |
| 操作许可 | 本地修改、提交推送、测试、只读生产、写生产、部署、高成本实验分别记录；未授权保持 NOT_AUTHORIZED |
| 设计 | 真实函数/调用链、复用方案、事务/读取/发布影响及备选方案 |
| 验收 Checklist | 可复核输入、预期输出、指标、规模、失败/取消/未知提交与安全用例；正式实验先登记协议 |
| 证据 | 命令、退出码、用例统计、覆盖率、CI run/job/attempt、精确 SHA、artifact 摘要及证据局限 |
| 回滚/交接 | 回滚条件、数据影响、剩余项、阻塞、下一步及需负责人裁决事项 |

性能任务额外记录整链边界、warmup、数据范围、股票数/Raw 行数、资源、开关、原始各轮
计时及排列、中位数/P95 定义、重叠阶段、输出等价和保留门槛。未执行即 NOT_RUN；
阈值不能在看到结果后调整，异常与失败样本保留，不能只报告局部提速。

## 4. 流程与审批

需求核对 → 基线/现状审阅 → 设计及必要负责人审阅 → 获批范围内实施 →
定向验证 → 对应范围完整验证 → diff/证据审阅 → 业务验收 → 经授权提交推送/运维。

提交与审阅顺序以负责人当前指令为准。若允许先推送触发普通 CI，任务仍停留在待验收状态，
不能因提交已存在而标 DONE。测试失败、资源不足或现场未授权须明确披露，不删断言/跳测刷绿。
业务代码、迁移、前端、部署的验证矩阵继续遵守 AGENTS。文档任务只做文档与 diff 检查，
不导入应用、读 .env、连接业务库或顺带执行测试/服务/迁移。
生产读取、写入、部署、恢复及高成本实验需要各自明确许可，普通 CI 和文档批准不能代替。

## 5. 状态定义

| 状态 | 含义与退出条件 |
| --- | --- |
| BACKLOG | 仅记录可能需求，未获优先级或执行许可 |
| PENDING_APPROVAL | 目标/范围/环境或前置审批未完成，不开展依赖该批准的动作 |
| READY | 范围、基线、设计、验收及必要授权明确，可以开始指定步骤 |
| IN_PROGRESS | 在批准范围实施/验证，必须有可接续进度与下一步 |
| REVIEW_PENDING | 已有具体文件/diff/证据待负责人审阅；未收到明确批准不能进入被限制步骤 |
| PARTIAL | 已交付部分实现，仍有验收缺口；列明已做/未做，不伪装为完成 |
| BLOCKED | 当前有明确前置阻塞；保留原因、解除条件和可独立工作的部分 |
| DEFERRED | 阶段延期，保留原因与重启条件；不是通过或被删除 |
| WITHDRAWN | 实现/实验候选被否决或撤回，保留提交与证据；原问题不自动关闭 |
| DONE | 本任务批准范围全部实现、必要验证和逐项验收完成，负责人确认；提交推送要求已按当前授权满足 |

UNKNOWN 表示未核实的事实；PENDING 表示结论/核查仍待完成；NOT_RUN 表示未执行。
这些不是成功状态，也不能用 skipped 代替。代码、工程 CI、业务正确性、性能/容量、
生产资格与任务完成状态分字段记录；例如“CI_SUCCESS + PERFORMANCE_OPEN”必须允许并存。

## 6. 结束、暂停与状态更新

每次任务交接（包括部分完成）在授权范围内同步 PROJECT_STATUS：

1. 核查时间、实际代码 SHA、工作区和远端事实；未提交修改与已发布提交分清。
2. 当前唯一执行任务、已完成步骤、未完成 Checklist、测试/CI 证据与适用版本。
3. 问题台账状态及关闭证据，不把撤回实现写成原问题已解决。
4. 阻塞、下一项具体操作、必要批准与禁止自动执行的步骤。
5. 阶段完成才更新路线图；主线/范围/门槛变化先追加 DECISION_LOG 并取得负责人批准。

治理文档提交推送只证明交付，不等于负责人最终验收或业务阶段完成。当前状态与本轮允许
修改的文件范围以 PROJECT_STATUS 和负责人最新要求为准；不得把最初的“五份新增文件”
当作以后每轮的变更范围。后续业务推进的四文档维护仍按 PROJECT_RULES 执行。
重复任务须链接原任务并说明差异，不另起一份互相矛盾的计划。会话聊天摘要不能替代仓库状态。

## 7. 换电脑 / 新会话接续

- 先核对已批准且已提交的最新治理基准；未提交草稿只在原电脑存在，不能声称已跨电脑同步。
- 工作区不干净时识别所属任务，保留用户改动，不自动清理、stash、reset、切分支或覆盖拉取。
- master 落后时先查差异与当前授权；不得为了接续自动覆盖本机状态或创建开发分支。
- 重查 GitHub 精确 SHA 的 CI；旧 run、旧覆盖率、缓存、历史签名不能授权当前源码。
- 检查状态中每个事实的证据时间和范围；数据库状态过期或未知就保持 UNKNOWN，不先连库猜测。
- 向负责人简要说明“基线、唯一任务、已经完成、尚缺、下一步”，然后仅继续已批准的步骤。
- 如果发现代码已超出状态文件，先做差异报告并修订事实；如 e610a92 的诊断部分实现与
  新的候选续项治理要求应同时记录，不能假装不存在或自行继续。
- 若无明确下一项批准，提交可审阅方案；不把长期目标自动转换成开发授权。

## 8. 审阅与一致性检查清单

- 五文件路径与职责清楚、相互链接有效；所有任务、问题、决策编号一致。
- 当前治理任务 GOV-20261102-001 已交付、待负责人最终验收；业务主线仍为历史读取/计算/候选处理性能问题。
- SHA、CI 状态与证据时间核对；工程通过与性能、容量、生产权限分开。
- 保留约 144 万行历史问题、BIZ-PERF-02 撤回、BIZ-PERF-03-A 已有部分实现和待审批续项。
- UNKNOWN/PENDING/NOT_RUN 未被换为 PASS；没有推断业务库当前状态。
- 不改历史记录，不更改业务代码/测试/Schema/配置/CI；本轮仅修改 AGENTS、PROJECT_STATUS 和本规范。
- 提供完整 diff、diff --stat、git status、检查结果；本轮暂不提交推送。


## 2026-11-17 R5-R1 independent result / R6 design pointer
- R5-R1 PASS_WITH_SCOPE_LIMITATIONS: 34/34, zero failures/errors/skips; archived review and JUnit in docs\acceptance\FACTOR_RECOVERY_05_R1_COMBINED_PG17. HEAD 45ff428d plus uncommitted R4.
- Current task: docs\tasks\FACTOR-RECOVERY-R6-STAGED-SCALE-PLAN.md (offline design only); new scale execution and formal production gates remain NOT_AUTHORIZED / OPEN. No change to historical decisions or acceptance.

## FACTOR-RECOVERY-R6 S3 preflight (2026-11-19)

Current next task: FACTOR-RECOVERY-R6-S3-PREFLIGHT-01. S2 R5 full scenario matrix has independently passed diagnostic review; S3 is now at fresh-admission/read-only-preflight only. Do not start S3 Worker until the preflight evidence has been independently reviewed.
## FACTOR-RECOVERY-R6 S3 preflight review and publish task (2026-11-19)

- S3 fresh admission/preflight independently reviewed PASS_REVIEWED_PREFLIGHT_ONLY (18/18). Review: docs/acceptance/FACTOR_RECOVERY_R6_S3_PREFLIGHT_REVIEW_20261119.md.
- Current next authorized task: docs/tasks/FACTOR-RECOVERY-R6-S3-R5-PUBLISH-01.md. It permits exactly one S3 R5 publish case through the normal parent runner; stop for independent review afterwards. No S3 remaining scenarios or S4 yet.

## 2026-11-24 — R6 NEXT-21 C2 native implementation

- Owner-approved design: docs/tasks/FACTOR-RECOVERY-R6-S3-NEXT-20-GITHUB-ACTIONS-NATIVE-C2-PLAN.md and docs/design/FACTOR_RECOVERY_R6_C2_GITHUB_ACTIONS_VALIDATION_PLAN.md.
- Current implementation: six C2 native source/test files plus .github/workflows/r6-c2-native.yml. Status is PARTIAL / INDEPENDENT_REVIEW_PENDING; Python contract and workflow static checks pass, C compilation and GitHub CI are NOT_RUN.
- C2 remains NOT_ADMITTED_TO_RUN. The next step is independent diff review and completion of the remaining offline implementation gaps. Hosted CI dispatch, commit/push, Docker runtime, PG17/Worker and S3/S4 require their own explicit approvals.
