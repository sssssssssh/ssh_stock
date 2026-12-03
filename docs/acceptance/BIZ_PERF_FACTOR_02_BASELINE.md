<a id="rss-compat-01-baseline"></a>

# FACTOR-02 CP-D / RSS-COMPAT-01（2026-12-03）

当前状态 **RSS_CODE_FIXED_PENDING_CI / WAVE_CLOSED**，唯一主任务BIZ-PERF-FACTOR-02。起点c859321399830c628c37f118dfa41427009aee55，四条首次CI SUCCESS、8734 passed/0 failed/1原有skip、90.04%。这些不是本次新SHA结果；测量监督器本轮已改变，不再宣称与f4baf2ad完全一致，业务冻结4f78d020不变。

RESUME-06独立审阅PARTIAL_WITH_HOLD：D0/D1通过，D2部分，D3/D4未完成。宿主预装pytest执行和nodeids/stepwise忽略缓存写入偏差正式补记，未安装依赖/修改生产源码。旧证据不改；本轮宿主仅标准库/Git/Docker，正式测试交隔离环境或Actions，缓存前后大小/mtime/hash独立验证。

A已批准且实际PASS。新诊断UUID c399f861-5fad-4cc7-a8d9-4f67f35a9f10：旧top -eo rss返回1/172ms，stderr65字节及SHA256 e6c2b6078fe8c0e47be00f553dd4f0ab861a8dd6571d7e1e58c5e8b08a7dcfff与RESUME-06一致。内存白名单匹配确认Docker缺少PID列拒绝；不保存原文/argv。top -o pid,rss返回0/156ms，3进程RSS45973504 bytes；/proc父子/线程辅助核验通过，RSS单位KiB乘1024，不用cgroup/stats/历史峰值替代。历史两个波次首次故障仍UNCONFIRMED。

A仅1App无卷/网络/端口，2CPU/4GiB/无额外swap；只2次top，外层5.703秒内含安全退出，至少90秒预留、VHDX两种增长0，Exit0/PID0/无OOM并保留。正式最小修复仅监督器/原离线测试；严格PID/RSS/唯一PID/正总量，新命令故障仍top_rss/APP/CONTAINER_RESOURCES，确认固定错误为TOP_INVALID_FORMAT，未知仍OTHER。原188项保留，标准库RED 0/6通过、GREEN6/6；正式pytest/Ruff/工程CI待本次SHA，未预填成功。

B条件式授权已批准，但当前尚未执行；必须新SHA四条CI成功和新鲜准入后创建新1App/1PG/1卷、1200秒含至少180秒退出，最多3轮共享10秒，补齐App df及两种Lease拒绝。原5秒/10秒/2.75GiB/90%规则不变。D2—D4本轮B结果NOT_MEASURED，FULL_COLLECT_VERIFIED=NO、FORMAL_FALLBACK_VOLUME=NOT_VERIFIED、LIVE_ADMISSION=NOT_VERIFIED。

原两波次封闭，原8小时预算不重置，无新性能波次/业务根任务/有效样本。PERFORMANCE_BASELINE=NOT_MEASURED、0/9；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN。证据仅指定S盘仓库外RSS_COMPAT_01目录LOCAL_ONLY。见[专项任务](../tasks/BIZ-PERF-FACTOR-02-RSS-COMPAT-01.md)。

---

## 历史基线（以下为原日期事实，不是当前执行指针）

<a id="resume-06-baseline"></a>

# FACTOR-02 RESUME-06 实际Docker兼容性检查点（2026-12-03）

唯一主任务BIZ-PERF-FACTOR-02，当前CP-D / RESUME-06 / DOCKER_TOP_COMPATIBILITY_HOLD / WAVE_CLOSED。b5e20d524a4f96662c94c29a17e5bcf6ad51afda四条首次CI SUCCESS：Main46932825130、A4-146932825136、A4-246932825169、Publication46932825177；完整8734 passed/0 failed/1原有skip、90.04%，治理97；Worker40/FACTOR-02 188为上一已验收SHA。仅归属原SHA，不冒充本次提交结果，不重跑旧CI。

RESUME-05独立审阅保留P1执行治理FAIL：120秒授权、128.187秒实际、超8.187秒；旧E2失败事实不变。ChatGPT于12月3日独立确认Docker恢复，本轮仅新鲜D0及获准诊断，不重启或进行E0排查。

| 项目 | 实际结果 |
| --- | --- |
| 工程/源码身份 | 当前起点b5e20d5；测量内容f4baf2ad、冻结业务4f78d020；五个保护源码raw SHA256及Git Blob匹配、未改 |
| V3接续 | 原脚本及RESUME-05副本不变；本次仅HEAD赋值变化，函数体原样；副本SHA256 4f8c70ca3827fcd8a8dc47b22e6125efc4c2cbb2725523dbc1b628dd6071e309；原24项标准库测试通过 |
| D0 | 唯一完整执行PASS，含外层收口6.562秒；600秒独立时钟未重置，claim保留 |
| Docker | Client/Server29.1.3、desktop-linux、Linux/amd64、cgroup v2、overlayfs；12CPU、16589733888字节内存（15.45GiB） |
| 宿主/VHDX | 可用RAM17191010304字节；VHDX稳定物理卷/device/inode匹配，逻辑及实际分配各39113981952字节；卷空闲433285459968字节，S证据卷空闲433285455872字节 |
| 镜像/卷风险 | 固定App 449a25e2及PG40865bc8完整SHA256匹配；App无声明卷，PG唯一data声明卷被新独占卷覆盖，无匿名附加卷 |
| 负责人授权 | 明确批准本轮1App（2CPU/4GiB）/1PG（2CPU/3GiB）/1卷，无额外swap、新镜像或新网络，1200秒含退出；不是新性能波次授权 |
| 诊断资源 | UUID cee69bd6-d973-4cf3-bc77-a535e9790cfc；App c24c97f633676f3190a2a37eb7df0faa1b5a9cc2ab11aa78aee6fd459b0c20a4；PG 0ddcd096ea97495adc07c642f48e769ea3b8f11564670b3f4a8c61bb22e795f0；独占卷space-f02-diag06-data-cee69bd6 |
| D1 | PASS；App实际10001:10001/PID1/capability0/no-new-privileges1，rootfs只读、最小只读源码与独立证据挂载；PG network none、App共享PG网络、无hostport、private cgroup/独立PID；无正式业务入口 |
| PG控制 | 17、独立system_identifier/诊断marker，shared_buffers536870912/work_mem4194304/max_connections20/autovacuum on；仅四个预期控制/模板数据库，无业务schema |
| stats | 正式双容器命令成功，1156ms；完整ID、CPUPerc、MemUsage及quantity解析通过。失败发生时已在途，返回后未发起后续正常命令 |
| App/PG cgroup | 监督子命令各203ms，原parse_cgroup成功；App current33206272/peak35053568，PG current144916480/peak156991488字节，usage_usec有效、均无OOM；不冒充完整有序序列 |
| PG df | 监督子命令203ms、原两行整数解析成功，可用989007048704字节；App df NOT_MEASURED |
| 首次正常失败 | 01:45 UTC，监督线程top_rss / APP；正式docker top参数-eo rss返回1，ValueError/F02_DOCKER_UNAVAILABLE，156ms、5000ms上限；stderr_class OTHER，stdout0/stderr65字节，SHA256 e6c2b6078fe8c0e47be00f553dd4f0ab861a8dd6571d7e1e58c5e8b08a7dcfff；无原文/凭据 |
| D2/D3/D4 | D2 PARTIAL（top FAIL）；D3首轮因并行监督失败而中止、完整成功0/最多3轮；共享10秒deadline实际设定但未完成完整时序验收；首次/稳态总时长和RSS NOT_MEASURED；Lease两负例NOT_MEASURED |
| 启动片段 | 以资源预算起点为零：PG start返回1.734s、只读查询4.203s、App start返回4.875s、App ready5.016s、首次宿主采样5.813s、stats完成7.000s；主机单调时间及UTC对应保留，不与容器单调时钟混算 |
| 失败保护/退出 | 首次正常失败后不重试、不替换命令、不继续采样；App→PG均Exit0/PID0/无OOM/RestartCount0；停止及证据步骤1.297s，执行器含再次退出确认9.063s；最终资源存在性证据于总时钟99.875s完成，全部小于1200s |
| 资源预算 | 正常工作绝对截止1000s、至少200s退出预留（不低于180s）；逻辑/实际分配增长各0字节，诊断阶段证据小于1MiB/64MiB；无阈值降低。RSS未知即停止，完整资源门禁不记PASS |
| 历史现场 | 三个指定旧容器完整ID/镜像/波次匹配，仍为原Exited1/255/255，两旧卷仍在；新两容器和卷全部保留。三组1280份历史文件及原波次11项索引大小/mtime/hash不变；stash/backup ref保持 |
| 正式准入 | FULL_COLLECT_VERIFIED=NO；FORMAL_HOST_PREFLIGHT=NOT_VERIFIED；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED；LIVE_ADMISSION=NOT_VERIFIED。两个S盘目录不冒充独立物理卷，诊断App不冒充正式命令身份 |
| 性能 | BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED；两旧波次和8小时预算不改，新性能波次未启动/未授权 |

已确认范围是当前环境对正式top_rss调用真实返回非零，源码位置为scripts/factor02_supervisor.py的RSS采样语句；具体Docker/参数/环境原因没有安全原文或分类证据，仍UNCONFIRMED。更不能把本次现象认定为历史首臂CONTAINER_RESOURCES失败的唯一根因，或宣称原问题已修复。建议独立审阅后仅针对top命令兼容和有限安全错误细分类提出最小整改；本轮不改正式源码，不尝试替代参数或再次执行失败命令。

下一步先审阅本次实际失败证据与有限整改范围；解除top阻塞后，仍需获准接续完整10秒序列/Lease拒绝验证、正式独立备用卷和业务数据库/执行证据身份检查及新性能波次授权。原证据LOCAL_ONLY，跨电脑仅能取得本正式检查点，不能声称完整原始证据已归档。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** 本次只集中修改四份治理文档，本次新SHA的自动CI按实际回执登记，不预填成功或为追填自身SHA重复提交。见[当前状态](../../PROJECT_STATUS.md#resume-06-current)、[任务入口](../tasks/README.md#resume-06-current)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-06)。

---

## 历史基线与接续记录（以下保留原执行事实）

<a id="resume-05-baseline"></a>

# FACTOR-02 RESUME-05 环境恢复检查点（2026-12-03）

唯一主任务BIZ-PERF-FACTOR-02，当前CP-D / RESUME-05 / ENGINE_RECOVERY_HOLD / D0_BLOCKED。CI-STABILITY-02 REVIEW_PASS、Worker整改CLOSED；498a442四条首次CI成功，8734 passed/0 failed/1原有skip、90.04%，只为该SHA工程验收，不回溯修复历史唯一根因。

| 项目 | 实际结果 |
| --- | --- |
| E0 | 29.1.3客户端；desktop-linux/预期Linux端点、无环境覆盖；GUI稳定存在，backend两次未观察到；docker-desktop RUNNING/WSL2；精确管道不存在；服务Stopped不单独归因 |
| 已授权恢复 | 一次正常docker desktop restart，CLI timeout120秒；外层错误设置125秒，实际128.187秒退出，超授权窗口8.187秒，返回码null/TIMEOUT；无第二次重启 |
| E2 | 一次version返回1/140ms，ENGINE_PIPE_NOT_FOUND；context返回0。info/ps未执行；当前容器及后台启动状态UNCONFIRMED |
| 原V3 | SHA256 20b3d31e0a64d3ac75fe88435299af03b22024445d6c081da8b67d201f10493e，不改原脚本/claim |
| 临时接续副本 | SHA256 8484ae456fbbfa57cf47f72bb2a3f58eac19d8152aa7fc0dbc13e719c53850b1；仅HEAD及BASE证据路径赋值变化，函数体原样，24项原离线测试通过；副本绑定498a442，未来HEAD变化须明确适配及验证 |
| 测量/业务身份 | 测量源码内容与f4baf2ad一致、五个原保护源码SHA256一致；冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87，不回填旧历史证据 |
| D0 | NOT_MEASURED/BLOCKED；未创建本轮one-use claim，未启动600秒实际预算 |
| D1—D4 | NOT_MEASURED；新容器/卷/镜像/网络0；1200秒资源预算未启动，本轮创建尚未获授权 |
| 正式准入 | FULL_COLLECT_VERIFIED=NO；FORMAL_HOST_PREFLIGHT=NOT_VERIFIED；FORMAL_FALLBACK_VOLUME=NOT_VERIFIED；LIVE_ADMISSION=NOT_VERIFIED |
| 性能 | BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；PERFORMANCE_BASELINE=NOT_MEASURED；旧波次及8小时预算不重置、不恢复 |

本轮首次临时管道查询因路径转义未得结论，保留初始UNCONFIRMED记录，一次原生精确路径查询纠正；没有借此重复Docker version。新证据目录首次ACL账号格式无效，后以正常SID格式成功设置本目录保护，非平台拒绝或扩大权限。E0固定字段及哈希保留，无raw stderr、完整inspect、argv、环境或任意异常文本。原材料只读保护、stash/backup ref保留；原Docker资源重启实际影响及当前完整存在性UNCONFIRMED，不将未操作误写为已逐项核验。

恢复建议：负责人先在Desktop界面检查暂停/引擎状态及启动报错；必要时另行批准限定时窗和文件范围的宿主日志只读检查，不自动重启/重试或配置升级。内部根因及历史CONTAINER_RESOURCES原因均UNCONFIRMED。恢复后以实际E2为依据，一次D0须检查当前历史资源限制、固定App镜像449a25e2及PG镜像40865bc8、宿主可用内存≥10GiB、Docker≥9GiB/4CPU、VHDX余量≥20GiB、S证据余量≥8GiB，并扣除历史运行资源及安全预留；本轮未取得这些实际容量，不用旧观测拼接准入。

D0通过后新资源仍须单独明确授权：最多1 App(2CPU/4GiB)、1 PG17(2CPU/3GiB)、1独占卷；0新镜像/网络、swap0，1200秒含创建/就绪/退出，VHDX逻辑及实际分配增长各≤1GiB、证据≤64MiB。复用固定镜像，PG network=none、无宿主端口；App非root/只读根/CapDrop ALL/no-new-privileges及独立PID/私有cgroup，正式单命令5秒、collect共享10秒及Lease等待10秒不改。D3最多3轮首次失败停，Lease只测缺失/REVOKED拒绝，不签ADMITTED，不启动正式业务入口；诊断App时序不能替代正式入口和完整collect。只允许停止本轮授权且身份匹配的新容器，保留容器/卷/证据，不碰旧PG/失败App。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。证据仅指定S盘仓库外LOCAL_ONLY；本次四份治理登记新SHA以自动CI实际结果独立验收，不冒用498a442成功，不为追填自身SHA反复提交。见[当前状态](../../PROJECT_STATUS.md#resume-05-current)、[任务入口](../tasks/README.md#resume-05-current)及[决策](../../DECISION_LOG.md#dec-20261203-biz-perf-factor-02-resume-05)。

---

## 历史基线与接续记录（以下保留原执行事实）

<a id="ci-stability-02-baseline"></a>

# FACTOR-02 CP-D / CI-STABILITY-02 工程接续（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **CI-STABILITY-02**，检查点 **CP-D / TEST_ISOLATION_FIXED_PENDING_CI / CI_HOLD / WAVE_CLOSED**。本轮仅Worker测试隔离整改及一次Docker只读核验，不启动性能实验。

开发基准 `92ca2d25978440779d59adcf38725963c8cf26ff` 的[Main 46886799961](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799961) attempt 1失败：**8723 passed、1 failed、1原有skipped，覆盖率90.04%**。唯一失败为 `tests/unit/test_job_worker.py::test_worker_reconnects_after_database_error_without_replaying_job`，AssertionError / call / A42331_TEST_FAILURE；安全工件未保留具体断言位置，不能用其他节点错误归因。FACTOR-02 188项、治理97项及相关PG17四项通过；后续工程步骤未完整执行。该SHA的[A4-1 46886800133](https://github.com/sssssssssh/ssh_stock/actions/runs/46886800133)、[A4-2 46886799978](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799978)、[Publication 46886799797](https://github.com/sssssssssh/ssh_stock/actions/runs/46886799797)均首次SUCCESS，不能替代失败的Main CI。

已确认 **CONFIRMED_TEST_ISOLATION_DEFECT**：旧测试修改共享标准库time.sleep；当前runtime_source中的Git子进程在Linux有界等待路径会调用同一sleep，其他模块等待也可能额外记录backoff。以原测试/原Worker函数体和Python标准库POSIX等待体进行确定性注入，两个场景均在精确调用序列断言失败；另一个配置访问故障注入揭示未隔离的scheduler_setting。该函数读取缓存app_config，不直接查询数据库；不能把配置依赖说成已确认数据库泄漏。**HISTORICAL_ROOT_CAUSE_UNCONFIRMED**，未证明上述缺陷是历史CI失败的唯一原因，未发现需修改生产Worker的证据。

最小修复仅限 `tests/unit/test_job_worker.py`：替换Worker持有的time引用，显式控制来源身份、配置和SessionLocal边界；保留真实run_worker/重连逻辑及精确 `[loop, backoff, loop, stopped]`，补充参数/次数、PendingRollbackError、最小退避、非数据库异常、上下文恢复及心跳停止/join断言。新增回归不修改业务、测量器、旧R6、manifest、资源阈值、工作流或安全插件。三个标准库诊断场景RED 3失败、GREEN 3通过，**不是正式pytest或完整应用导入验证**。本机现有Python缺少loguru/FastAPI/Ruff，不安装依赖；正式Worker、完整回归和全仓Ruff由本次新SHA的既有Actions验证，不提前记PASS。

2026-12-02 **23:13:27 +08:00**本轮有界Docker核验：Client **29.1.3**、Context **desktop-linux**、Server不可达，version返回1/157ms/5000ms上限，固定安全分类 **ENGINE_PIPE_NOT_FOUND**，Linux引擎管道不存在。stderr 224字节，SHA256 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`；不保存原文。只继续客户端context show/ls，均返回0，不执行info、ps或其他引擎采样。该观察只确认当前端点不可达，不证明WSL/安装损坏，也不解释历史Docker性能准入失败。需负责人在Docker Desktop确认Linux引擎达到Engine running后再安排有界核验；本轮不改配置或重启服务。

DIAG-01/02仍为独立审阅REVIEW_PASS；LIVE-PREFLIGHT-01复杂模板及02辅助User字段问题保持原证据，V3标准库24项离线验证通过。当前D0 **BLOCKED**、D1—D4 **NOT_MEASURED**；新诊断资源尚未授权或创建（0），不得因旧审批自动创建本轮资源。两次历史封闭波次、原预算、REVOKED lease及原始证据不改；旧Docker资源本轮不操作，因引擎不可达其当前完整存在性 **UNCONFIRMED**。原证据与本轮诊断仅LOCAL_ONLY，不声称跨电脑完整归档。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。新波次未启动、预算未重置、不进入FACTOR-03。下一步等待本轮新SHA四条既有CI并交ChatGPT独立审阅；任一失败即保留证据停止、不自动重跑。Docker恢复与D0/资源授权单独验收，不以Worker通过代替完整现场准入。

见[当前状态](../../PROJECT_STATUS.md#ci-stability-02-current)、[当前任务](../tasks/README.md#ci-stability-02-current)、[任务书](../tasks/BIZ-PERF-FACTOR-02-CI-STABILITY-02.md)及[决策](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-02)。

---

## 历史基线与接续记录（以下为原日期事实，不是当前执行指针）

<a id="live-preflight-03-baseline"></a>

# FACTOR-02 LIVE-PREFLIGHT-03 当前检查点（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-04-LIVE-PREFLIGHT-03**，检查点 **CP-D / D0_DOCKER_COMMAND_FAILED / LIVE_PREFLIGHT_BLOCKED / WAVE_CLOSED**。本轮仅临时预检脚本简化与只读现场核验；未进入D1—D4，不启动正式性能实验。

DIAG-01、DIAG-02已由ChatGPT独立审阅为 **REVIEW_PASS**，Docker诊断能力整改阶段 **CLOSED**；本机Ruff由同SHA Actions结果替代，已获接受。固定测量工程 `f4baf2adf0a6e1a1b134330d1d831463ea01dad8` 的四条既有CI均首次SUCCESS：[Main 46825126334](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126334)、[A4-1 46825126250](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126250)、[A4-2 46825126271](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126271)、[Publication 46825126457](https://github.com/sssssssssh/ssh_stock/actions/runs/46825126457)。完整pytest **8724 passed、0 failed、1原有skipped**，覆盖率 **90.03%**，FACTOR-02 **188 passed**。这些只属于f4baf2ad，不归属于本次治理提交，不等于资源或性能验收；不重跑旧CI。

前两轮D0的复杂镜像Go模板失败、V2将镜像默认User作为必要字段的拒绝均为仓库外临时预检问题，不是正式Docker采样缺陷。V3复用原生JSON、固定镜像ID/Linux/架构、逐项持久化及SHA256能力，只将User/WorkingDir/Entrypoint改为有限辅助状态；声明卷风险仍须明确覆盖。实际App必须另行以显式数字非root UID/GID及既定隔离配置验证。标准库离线回归 **24 passed**：保留原16项，仅按本次明确契约调整T05/T14辅助字段断言并增加8项；无真实Docker调用或新依赖。V3实际镜像元数据及卷风险尚未验证，不能用离线通过代替现场结果。

本轮唯一完整D0在2026-12-02 **20:55:33 +08:00**的首个Docker命令 `docker version` 处真实失败：**ValueError / F02_DOCKER_UNAVAILABLE / return_code=1 / stderr_class=OTHER**，命令耗时 **172ms**、超时上限5000ms，stdout 233字节、stderr 224字节，stderr SHA256为 `e9133cf10b02b0b91c8b119848513db0ac541e7c3c19681266939e4b9952f7cc`。未记录原始输出或任意异常文本。分类不支持认定Daemon故障、镜像缺失、权限或其他具体根因；当前及历史根因均 **UNCONFIRMED**。真实命令失败后立即停止，没有重试、定向补查或修改正式源码；前置Git/原证据检查已独立保存。

本轮Docker版本、Context、实际容器状态、镜像、卷、宿主内存和VHDX均未取得新的成功观测；上一轮29.1.3、12CPU/15.45GiB及容器状态仅为历史参考，不拼接成当前准入。新容器/卷/网络/镜像均 **0**，1200秒诊断资源预算未启动；新资源未申请或创建。原0de53cb4索引11项及前两轮67份D0材料大小/mtime/SHA256一致，原stash及backup ref保留；原波次封闭及REVOKED lease未改、预算未重置。既有Docker资源本轮未变更，但当前完整存在性/运行状态 **UNCONFIRMED**。原始证据仍 **LOCAL_ONLY**，正式文档提供跨电脑可读检查点，不宣称完整原始证据已跨电脑归档。

下一步先独立审阅本次真实Docker命令失败的安全证据，重新获得可达性证据后完成D0；不自行重启Docker/WSL、修改宿主配置或读取范围外主机日志。D0通过后才集中申请本轮1App/1PG/1卷的独立诊断资源授权，实际D2命令、10秒序列及Lease拒绝路径仍待验证。独立备用物理卷 **NOT_VERIFIED**、FULL_COLLECT_VERIFIED=NO、LIVE_ADMISSION=NOT_VERIFIED；正式性能测量恢复尚不具备完整依据，任何新性能波次另需明确授权。

**S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。** BUSINESS_ROOT_RUNS=0，VALID_PERFORMANCE_SAMPLES=0/9，PERFORMANCE_BASELINE=NOT_MEASURED。不进入FACTOR-03。此次仅四份治理文档集中登记，测量/业务/旧R6/manifest/阈值/测试/工作流均不改；本次治理SHA的正常自动CI以实际回执为准，提交前不预填成功，不为追填自身SHA重复提交。

见[当前状态](../../PROJECT_STATUS.md#live-preflight-03-current)、[任务接续](../tasks/README.md#live-preflight-03-current)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-live-preflight-03)。

---

## 历史基线与接续记录（以下保留原执行事实）

# FACTOR-02 RESUME-03-DIAG-02 工程整改与接续（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-02**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**。本轮为独立代码审阅指出的两个小范围问题整改，不开展性能实验。

DIAG-01已完成工程验证，状态由DIAGNOSTICS_IMPLEMENTED_PENDING_CI接续为 **DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**。正式基准 `223f9c4394fd5ecd517d8b33dbb7ab9c0866395b`：完整pytest **8715 passed、0 failed、1原有skipped**，覆盖率 **90.04%**，FACTOR-02 **179 passed**；四条同SHA首次SUCCESS：[Main 46807580924](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580924)、[A4-1 46807580937](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580937)、[Publication 46807581023](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581023)、[A4-2 46807581068](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581068)。这些结果仅属于223f9c4，不归属本次DIAG-02新提交，也不代表原始性能故障已修复或最终独立验收通过。

本轮只修改监督器的Docker分类规则及现有离线测试：移除无Daemon上下文的connection refused和error during connect匹配，只保留明确提及Docker daemon的两个拒绝短语；PostgreSQL、内部服务及来源不明的连接错误归OTHER。F02_DOCKER_UNAVAILABLE语义、成功输出、共享截止、失败关闭及资源门槛不变。分类仍是安全辅助标签，不构成历史根因确认。

新增8项分类正反例和1项真实清理异常分支测试。RED为4 failed/5 passed（179项原测试未选入RED）；修复后FACTOR-02 **188 passed**，原179项定义/参数/断言完整保留。新清理测试先通过真实ResourceGuard初始门禁，再用Mock观察出口在记录第一次资源采样失败后注入EXIT_REQUIRES_VERIFICATION；真实monitor_arm撤销lease并调用observer.cleanup，第二次模拟Docker失败由真实清理异常分支处理。验证两次诊断顺序、UNCONFIRMED/RETAINED、lease.json为REVOKED、supervisor-1.json与wave.blocked.json结果一致及无敏感原文。此分支注入不代表生产观察循环可在失败后恢复成功，原失败粘滞逻辑未改。

本次实际改动为监督器、离线测试及五份治理文档；旧R6、backend、ResourceGuard、阈值、预算、manifest、工作流及安全插件不改。相关合同、Ruff、安全/范围检查及本次新SHA四条CI以实际执行回执为准；提交时不预填新SHA成功，不为追填自身SHA重复提交。最终独立审阅仍PENDING，任一必需CI失败即停止、不自动重跑。

波次0de53cb4-d078-4346-843d-221413e2d179及更早波次保持CLOSED，预算不重置，App/运行PG/独占卷及失败证据、stash/backup ref保留；本轮不exec、不创建/启动/停止/删除Docker资源，不重新执行历史失败命令。证据与测试临时材料仅在指定S盘仓库外目录，仍LOCAL_ONLY；不安装依赖或修改物理机/系统环境配置。宿主缺少Ruff执行器时明确NOT_RUN，采用既有Actions的同SHA全仓Ruff验收。

ROOT_CAUSE=UNCONFIRMED；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_SAMPLES=0/9。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。完成本轮提交及一次必要CI后停止，交ChatGPT独立审阅；任何新性能波次须重新取得负责人明确授权，不进入FACTOR-03。

见[正式任务接续](../tasks/BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md#resume-03-diag-02-current)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-02)。

---

## DIAG-01历史执行与状态同步（当前CI结果见上方，以下原始事实保留）

# FACTOR-02 RESUME-03-DIAG-01 诊断与工程接续（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-01**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**；历史故障结论 **ROOT_CAUSE_UNCONFIRMED**，不宣称原Docker故障已修复。

上一正式基准 `a12182aa2f04fffe4ba9a7a101231e9caf342afb` 的四条既有CI均首次SUCCESS：Main 46788162850、Publication 46788162843、A4-1 46788162990、A4-2 46788162825；完整pytest **8686 passed、0 failed、1原有skipped，覆盖率90.04%**。以上仅属于a12182a，不归属于本轮待提交修改；业务冻结4f78d020、原测量工程1f75b680不被重新归属。

只读诊断覆盖2026-12-02 01:28:30至01:30:00 UTC：历史事件记录App/PG的cgroup读取分别于01:29:09.995和01:29:10.198成功退出；App于01:29:10.526退出1，PG当前仍运行、未OOM。App日志仅有通用启动/执行失败码；daemon事件查询为空，历史事件完整性及原stderr不可确认。源码顺序只能提供候选，不能由未出现的事件证明top、stats或df失败；具体失败命令及首次原因均UNCONFIRMED。不重试原命令、不exec保留容器、不读取宿主日志。

最小整改仅监督器Docker封装及现有离线测试：固定阶段/操作/APP或PG角色、返回码、耗时/有效超时、输出字节数、stderr SHA256及白名单分类；不记录命令参数、stderr原文或异常消息。分类是有界字节匹配的诊断标签，不是原始故障因果结论。超时/客户端缺失无返回码时记录null，未捕获输出大小/哈希为null；成功输出保持原UTF-8内容。保留F02_DOCKER_UNAVAILABLE语义、共享截止、无重试及门槛；初始失败撤销lease、封闭波次、保留资源，后续及清理失败按发生顺序保存安全诊断。

本机确定性RED为25 failed/1 passed；新增回归完善后FACTOR-02模块 **179 passed**（原150项全部保留，新增29项）；涵盖非零退出、超时、客户端/daemon/容器/权限、固定字段/脱敏、诊断自身失败、初始撤销/封闭和后续二次失败。旧R6、治理/冻结合同及新SHA完整工程结果由实际测试与最终回执登记，不预填CI成功；本机无合适现成测试容器，不创建资源或安装依赖，完整工程/PG17/Ruff由既有GitHub Actions验证。

封闭波次 `0de53cb4-d078-4346-843d-221413e2d179` 及更早波次保持原状态/预算；该波次1次准入尝试、0业务执行、0有效样本/9，Smoke/Small/Medium各0/3。本轮新增资源0，不启动/停止/删除现有资源；App退出、PG和独占卷及原始失败证据保留，stash/backup ref不变。新证据仅存负责人指定S盘仓库外受保护目录，仍LOCAL_ONLY；不声称跨电脑归档。PERFORMANCE_BASELINE=NOT_MEASURED，无中位数或TOP5。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。下一步完成本次正常提交及同SHA既有CI后停止，交ChatGPT独立审阅；任一CI失败停止，不重跑。任何新性能波次须重新取得负责人明确批准，不进入FACTOR-03。

见[正式任务](../tasks/BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01.md)及[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-03-diag-01)。

---

## RESUME-03-DIAG-01 之前的历史记录（以下保留当时状态）

# FACTOR-02 RESUME-02 实际准入结果（2026-12-02）

**PARTIAL / CP-D / INITIAL_ADMISSION_FAILED / WAVE_CLOSED；基线NOT_MEASURED。**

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

## RESUME-02 用户确认前的历史快照（以下保留当时状态）

# FACTOR-02 RESUME-02 基线与接续（2026-12-02）

**PARTIAL / CP-D / ORIGINAL_RESOURCE_HOLD；ENGINEERING_PASS；CI_HOLD解除；PERFORMANCE_BASELINE=NOT_MEASURED。**

ChatGPT已正式确认CI-STABILITY-01 REVIEW_PASS、CPD-FIX-01 ENGINEERING_PASS，并解除CI_HOLD。工程基准为`1f75b68088040cdb3477d0d786725c9d4e634307`，冻结业务仍为`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`；Main CI 46687094300、Publication 46687095114、A4-1 46687095017、A4-2 46687095220、Observer contracts 46687094821均同SHA、attempt 1 / SUCCESS。完整pytest为8686 passed、0 failed、1原有skip，覆盖率90.04%；这是工程验收，不是实际性能验收。

负责人通过RESUME-02批准一个全新独立波次、1个PG17容器、1个独占卷及最多9个串行App，独立8小时预算；不需要逐臂重复批准。本轮未改业务、测量器、阈值或历史身份，也未重跑旧CI。

本轮Docker 29.1.3 Linux/WSL2可达，12CPU、15.45GiB；宿主可用内存约16.4GiB。正式工具不带--begin-wave的只读预检返回HOST_READY_CONTAINER_ADMISSION_PENDING，wave_started=false、wave_present=false；VHDX逻辑及实际分配均约36.43GiB，所在卷余量397.9GiB，主证据卷约25.3GiB、独立备用卷约1967.8GiB，证据目录限制ACL已设置。宿主预检通过不等于实时准入通过。

历史现场出现必须确认的差异：按精确ID查询，原失败App、两个PG17诊断容器及CI-STABILITY诊断容器在当前daemon中均不存在；原PG仍存在，但已Exit 255/PID 0、未OOM，与上轮运行状态不同。原独占卷和诊断卷仍存在，两份既有App/PG镜像ID匹配。未启动、停止或删除任何旧资源；缺失/退出原因UNCONFIRMED，已请求负责人说明，不能宣称原容器全部保留。

原封闭波次`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`的wave、blocked、claim、lease、监督及失败回执六项SHA256全部未变，stash及backup ref保留。原1次准入尝试、0业务执行、0有效样本及原预算事实不变。新波次尚未创建，新预算未消费，新增Docker资源0、业务根任务0；Smoke/Small/Medium均0/3，CP-E至CP-H未执行，PERFORMANCE_BASELINE=NOT_MEASURED，中位数及TOP5均NOT_MEASURED。

当前停止于CP-D的历史现场保护前置核验，等待缺失资源的负责人说明和接续审阅；不因宿主资源通过而越过该不确定状态。不重建旧容器、不恢复旧波次、不自动开启新波次。本轮原始证据仍LOCAL_ONLY；正式治理提交SHA与实际工具工程SHA分开，提交CI以其真实路由和结果为准，不继承1f75b680的完整工程结果。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。原PG17、Worker、Linux监督器及首次实际准入的历史精确原因仍UNCONFIRMED；不重新启动CI专项整改或FACTOR-03。

见[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-resume-02)。

## CI-STABILITY-01及此前历史快照（以下保留当时状态）

# FACTOR-02 当前测量基线与接续（2026-12-02）

**PARTIAL / CP-D / CPD-FIX-01 / CI-STABILITY-01 / CI_HOLD；PERFORMANCE_BASELINE=NOT_MEASURED。**
FACTOR-01 REVIEW_PASS。业务固定 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`，
本轮没有修改 backend、config、migrations、冻结源码、manifest 或工作流。
测量器身份取本文件与工具所在的实际提交；同SHA工程结果查该提交的Actions，不能借用业务基准的CI。

## 当前工程接续：CI-STABILITY-01

整改基准d75cad55de5cb20d345a1e682edd75b267ac40a6的三条辅助CI成功；Main 46644659354 attempt 1为8550 passed/1 failed/1原有skip（PG17），attempt 2为8549 passed/2 failed/1原有skip、90.04%。第二次PG17、Worker重连及FACTOR-02 150项均通过，但离线监督器native_exit/setup_hang失败，后续构建/前端/浏览器未执行、聚合FAIL，工程仍CI_HOLD。两轮真实PG17定向诊断5次调用、74.67秒通过，已独立审阅REVIEW_PASS；不执行第三轮诊断或原Run attempt 3，PG17及Worker历史精确原因仍UNCONFIRMED。

本轮仅修测试与安全诊断：目录、prefix、fsync三类准备耗时注入原测试6/6在child_reaped断言失败，实际MOCK_START_TIMEOUT且未启动；测试准备时钟暂停、before_start恢复真实单调时间后同条件6/6通过。另验证慢准备必须拒绝启动、真实固定子进程故障/超时和回收、首因与prefix保护；不改历史监督器实现和250ms预算。该注入确认测试设计缺陷，不证明原CI实际走了该分支。

本机监督器111 passed（含14失败场景及两个指定场景各固定10次）、离线合同/导入隔离/parity 197、安全插件/脱敏155、FACTOR-02 150项通过。安全插件仅扩展固定文件/函数/合法参数/Blob和七标签；未知保持UNKNOWN，原observer身份、JUnit脱敏及结果/覆盖率口径保留。治理/历史合同、全仓Ruff及diff检查通过；新SHA完整CI待实际验收，不将旧结果归属新版本。

负责人另行批准1个独立无网络Linux App回归容器，复用既有镜像，无PG/新卷/宿主端口，定向验证总执行预算15分钟；旧失败资源及两个PG17诊断容器不启动或清理。新SHA只允许正常四条CI一次，失败即停止。原波次封闭、已消费1次准入尝试/0业务执行/0有效样本、原预算与LOCAL_ONLY证据不变；新波次仍未授权，性能NOT_MEASURED。

下方为原RESUME与CPD-FIX-01轮事实，当前工程状态以本节及实际CI为准。见[本轮决定](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-01)。

## 当前实测事实

前轮引擎不可达的预检和0/9记录保留为当时事实；RESUME本轮重新核验后，Docker 29.1.3 Linux/WSL2已恢复，Docker分配15.45GiB/12CPU，宿主启动预检可用12.18GiB。VHDX逻辑/实际分配初值36.36GiB，所在卷余量397.9GiB；主证据卷27.61GiB、独立备用卷1967.8GiB。宿主只读预检为HOST_READY_CONTAINER_ADMISSION_PENDING，不构成实时运行许可。

本轮建立1个PG17.12（2CPU/3GiB）、1个本轮数据卷和第一臂App（2CPU/4GiB），无额外swap；PG network=none，App共享该私有网络命名空间，物理marker/system_identifier及4个初始数据库均核实。既有11个退出容器、旧PG和原有卷均未启动或清理。

- wave_id：`3d368d02-ee6a-40cc-92e5-e3d9d3b62e09`。
- Smoke第一臂run_id：`0791f91c-59e5-47c3-8ab5-1d24b9dcd324`。
- 第一臂初始实时准入失败：UNCONFIRMED / F02_INITIAL_ADMISSION_FAILED；wave.blocked.json已封闭整波，lease已撤销。
- 消费1/9准入尝试；业务根任务0、业务库0、有效性能样本0。Smoke/Small/Medium均0/3；中位数、输出等价、发布和TOP5均NOT_MEASURED。
- App退出确认：Exit 1、PID 0、未OOM；监督进程退出2。PG和控制库/卷保留，未尝试DROP。没有第二次测量或新增第二臂。
- 8小时wave.json实际已启动并原样保留；至封闭约221秒。该时钟不重置，剩余预算不构成补跑授权。已观察VHDX逻辑/实际分配增长32MiB，未见预算突破；完整运行资源约束未验证。

初始异常仅保留ValueError及通用原因，原始精确拒绝点UNKNOWN。后续只读host_preflight曾抛出“VHDX identity changed during observation”；旧sample将size/mtime与device/inode整体比较，活动VHDX可能被误拒。另一单次带stat记录的只读采样未复现，稳定物理ID已记录；不能将此直接归因为最初拒绝。没有强制写盘、重跑臂或修改代码来制造复现。

另外，RESUME时--begin-wave写入wave.json后预检输出仍wave_started=false；实际旧波次状态由未改写的wave.json和blocked文件确定。当时只记录问题，未改源码；本次CPD-FIX-01接续实施限定整改。

负责人已通过CPD-FIX-01明确批准以下工程整改；不因此授权恢复旧波次或建立新波次。

## CPD-FIX-01限定整改

1. measure_host保持只读文件句柄，以device/inode、物理卷及Docker配置路径独立复核稳定身份；正常mtime/逻辑大小增长不等于替换。三次身份边界夹持两次实际分配读取，Windows句柄不共享删除；容量取已观测最大值、余量取最小值，缩减/矛盾/未知指标失败关闭。两个时钟保留原五秒窗口，有限采样不重试；原单臂/整波增长和剩余磁盘/内存阈值不变。旧R6及测试原样保留。
2. 初始准入以固定阶段及白名单错误码记录error_class、failure_stage、error_code、run_id、arm_index及UNCONFIRMED/RETAINED；包含资源清单、容器边界、PG身份、宿主/VHDX、容器采样、ResourceGuard、claim/观察器构造/首份证据/lease。未知异常不发布消息、凭据或任意类名。失败保护分别尝试撤销lease、封闭波次及保存回执，某项存储异常不跳过其余措施，写入不确定明确标记；主/备用封闭标记均阻止后续臂。
3. 普通预检不创建波次；--begin-wave确认持久化后报告true，写入不确定报告UNCONFIRMED且保留路径。后续回执失败不会否认已创建波次或重建时钟；已有/封闭波次拒绝覆盖。

确定性回归覆盖T01–T19要求：固定e303f91参考函数RED **28 failed/2 passed**，包含mtime/size整体比较误拒、分配读取身份缺口及初始保护遗漏；当前FACTOR-02模块 **150 passed**。旧R6/历史/治理扩大闭包 **748 passed/1 failed**，唯一失败为既有Windows CRLF与Git LF精确表示比较；20项LF合同独立核对通过、原文件与HEAD规范化内容相同，不改原断言，Linux CI仍独立验收。新提交完整工程CI/PG17/Ruff以同SHA Actions和执行回执为准，未提前填PASS；不安装宿主依赖或新建验证容器。

首次实际准入失败的精确原因仍 **UNCONFIRMED**，不能用离线复现的设计缺陷回填原始因果。此次新增Docker资源0、业务根任务0、有效样本0；原1次准入尝试、0业务执行、原8小时预算及原始证据不变，旧波次仍封闭，**新波次尚未授权**。当前没有实际性能基线、中位数或TOP5。

唯一原证据目录保留，原始资料LOCAL_ONLY；主回执提供本机位置。关键原始文件：resume-host-preflight-20261201.json、wave.json、claim-1.json、supervisor-1.json、wave.blocked.json、arm-1.failure.json、resume-live-failure-readonly-proof.json、resume-stopped-checkpoint.json。前轮preflight.json SHA256仍为`ff627767fe6c4b2fcd96b497125c191b31661bf5da1f8d51ec910f8a1c1ce4e0`，仅代表前轮引擎不可达，不代表本次失败。

## 已实现的专用工具边界

- `scripts/business_recalc_measure.py --factor-02`：显式模式；六旗全部false，
  evaluate_signals=false，拒绝附加EXPLAIN、profile、candidate diagnostics及混合模式。
  根计时从create开始到execute完整finally之后冻结；独立核验、摘要与清理在根之外。
- `scripts/factor02_measurement.py`：按线程/上下文区分业务、任务控制、心跳、初始化和核验SQL，
  失败尝试照计；可信CTE/编译DML分类。顶层互斥区间和inclusive细项分开，
  execute/fetch/行交付/DataFrame时间不得相加，服务器纯执行和线缆字节标NOT_MEASURED。
- 同helper复用原verified_test_url；CREATE前持久化独占UUID意图，创建后记录OID/owner/物理身份。
  执行进程从不DROP；失败、未知提交、未知退出保留。监督失联请求现有取消，
  330秒及硬截止以内有限退出；强退只标UNCONFIRMED，不能声称回滚或CANCELLED。
- `scripts/factor02_supervisor.py`：只观察精确本轮容器/镜像ID，拒绝外部网络、越界挂载、
  特权/共享PID、错误限制或运行命令；宿主物理卷/VHDX身份及实际分配不可缺失。
  初始准入失败也撤销lease并封闭波次；失败后不DROP/重试。成功清理还需私有执行域退出、
  不可变安全配置、独立PG物理/数据库/连接/事务/发布证明共同成立，且在硬预算内。
- M5有baseline/input-reuse/raw-preflight/cpu明确映射，本轮拒绝执行非baseline。
  原--optimized、biz03-once、business_sql_snapshot及R6准入保持原协议。

## 验证与覆盖限制

e303f91开发阶段本机定向闭包217 passed，覆盖测量故障、旧终态SQL合同、PG目标守卫、W04A历史/当前治理和终态预算；本次CPD-FIX-01结果见上节。
曾发生lint及新增unit/integration同名收集失败，均正常补正；unit改名为test_factor02_measurement_offline.py，
原用例/断言全部保留，不改pytest导入模式或安全插件。最终CI只取同SHA实际结果，不继承部分成功。
实际Docker配置VHDX、整波起始文件/卷身份与后续采样绑定；备用目录在物理卷身份准入前不宣称独立。
PG卷须本地默认驱动、无外部挂载选项；早期连接失败也保存异常类别，不输出连接文本、不重试拒绝写入。
SQL表归属按已编译语句弱引用缓存，100次SQL事件只作1次元数据重算，事件/失败仍逐次统计。
数据库准备/迁移、独立终态/摘要和清理耗时分开；admin/迁移SQL未观测而非0。
根超时即使恰在退出采样间隙完成也拒绝；保存写完主报告后的App内存/CPU峰值，退出后独立读取PG峰值、
DB大小及宿主/VHDX/文件系统，再核对新鲜度和硬预算，失败保留不DROP；仅接受私有cgroup。
取消期间仍持续采样并更新lease，任何新资源异常立即有限停止；普通取消最多330秒，含10秒采样及45秒身份/停止预留。
监督失联后10秒内执行者自行退出为UNCONFIRMED，不等待无可信观测的330秒；退出观测失败也进入有限停止。
容器准备由外部操作，执行者未测其耗时，显式标记NOT_MEASURED。
内存阈值使用私有cgroup的memory.current，峰值和非杀进程OOM也检查；Docker CLI缓存扣减后的展示值单列，
不充当cgroup总占用。[Docker官方口径](https://docs.docker.com/reference/cli/docker/container/stats/)
此前旧biz03扩展集合243 passed/9 failed，9项因Windows没有Linux进程/信号接口；未改断言。
扩大治理/工作流合同集合为333 passed/1 failed；该旧精确字节用例将Windows CRLF与Git LF直接比较，
并非本轮修改其源文件。保留原文件/断言，Linux CI须独立确认，不能把本机失败记为PASS。
本机缺既有业务运行依赖与Ruff，完整Linux/隔离PG17/Ruff交正式既有CI；未安装宿主依赖。
新增小型PG17集成回归使用既有CI的独立fixture，不属于实际九臂，不提供性能样本。
本轮最终CI结果在主要回执和实际Actions核验；尚未产生结果时不预填PASS。

数据协议仍constant-price-frozen-audit-v2，CORE_WITH_THEME_UNAVAILABLE；weekday合成日历，
250交易日预热/430自然日支持。无非空题材、覆盖既有A重算、真实交易所日历、信号后验或WAN验收。
观测开销≤3%未验证，正式整链至少30%改善合同保持PERFORMANCE_OPEN。

## 恢复与剩余准入

先核对保留的本轮PG、已退出App、控制库、独占回执及既有wave/blocked时钟。现有波次已经封闭，不应重启App、补跑或清除blocked记录。
Docker、镜像、隔离loopback网络、PG17物理身份及容器边界已在本轮核验；后续先独立审阅上述最小整改建议，
本次限定整改取得必要工程CI并交独立审阅后，再明确恢复与预算许可。App只读工作树不得含.env，运行命令仍须由专用监督精确校验。
只读host preflight通过仍只是HOST_READY_CONTAINER_ADMISSION_PENDING；不自动授予负载准入。

每波9臂/9App/1PG/最多2同时容器，串行1UUID数据库与1根任务，失败即停止且不补跑。
Smoke→Small→Medium各3臂；10/50/150股，23/23/64请求日，6650/33250/105900 Raw行，13/13/15月块。
App2CPU/4GiB、PG2CPU/3GiB、无额外swap；PG512MiB buffers/4MiB work_mem/20连接。
DB上限512MiB/1GiB/2GiB；VHDX逻辑和实际分配单臂1/2/4GiB、整波8GiB。
宿主启动20/30/40GiB，运行停止10/15/20GiB；根900/1800/3600秒，臂1800/2700/4500秒，
整波8小时（含验证/退出，不能重置）；证据≤256MiB。其他RAM、文件系统、OOM、
5秒采样/10秒新鲜度、30秒DB/90秒心跳门禁均保持任务书原值。
缓存标seed-warmed / OS cache uncontrolled；不清缓存、不提前改业务算法或开优化比较。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false。
下一步仍FACTOR-02 CP-D，完成CPD-FIX-01工程验证后停止并独立审阅；后续CP-E至CP-H须重新明确恢复/新波次/预算许可，不自动启动FACTOR-03。
