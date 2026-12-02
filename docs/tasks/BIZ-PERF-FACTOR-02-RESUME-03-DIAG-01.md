<a id="resume-03-diag-02-current"></a>

# FACTOR-02 RESUME-03-DIAG-02 当前工程接续（2026-12-02）

唯一任务：**BIZ-PERF-FACTOR-02**。当前子任务 **RESUME-03-DIAG-02**，检查点 **CP-D / DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW / WAVE_CLOSED**。本轮为独立代码审阅指出的两个小范围问题整改，不开展性能实验。

DIAG-01已完成工程验证，状态由DIAGNOSTICS_IMPLEMENTED_PENDING_CI接续为 **DIAGNOSTICS_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**。正式基准 `223f9c4394fd5ecd517d8b33dbb7ab9c0866395b`：完整pytest **8715 passed、0 failed、1原有skipped**，覆盖率 **90.04%**，FACTOR-02 **179 passed**；四条同SHA首次SUCCESS：[Main 46807580924](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580924)、[A4-1 46807580937](https://github.com/sssssssssh/ssh_stock/actions/runs/46807580937)、[Publication 46807581023](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581023)、[A4-2 46807581068](https://github.com/sssssssssh/ssh_stock/actions/runs/46807581068)。这些结果仅属于223f9c4，不归属本次DIAG-02新提交，也不代表原始性能故障已修复或最终独立验收通过。

本轮只修改监督器的Docker分类规则及现有离线测试：移除无Daemon上下文的connection refused和error during connect匹配，只保留明确提及Docker daemon的两个拒绝短语；PostgreSQL、内部服务及来源不明的连接错误归OTHER。F02_DOCKER_UNAVAILABLE语义、成功输出、共享截止、失败关闭及资源门槛不变。分类仍是安全辅助标签，不构成历史根因确认。

新增8项分类正反例和1项真实清理异常分支测试。RED为4 failed/5 passed（179项原测试未选入RED）；修复后FACTOR-02 **188 passed**，原179项定义/参数/断言完整保留。新清理测试先通过真实ResourceGuard初始门禁，再用Mock观察出口在记录第一次资源采样失败后注入EXIT_REQUIRES_VERIFICATION；真实monitor_arm撤销lease并调用observer.cleanup，第二次模拟Docker失败由真实清理异常分支处理。验证两次诊断顺序、UNCONFIRMED/RETAINED、lease.json为REVOKED、supervisor-1.json与wave.blocked.json结果一致及无敏感原文。此分支注入不代表生产观察循环可在失败后恢复成功，原失败粘滞逻辑未改。

本次实际改动为监督器、离线测试及五份治理文档；旧R6、backend、ResourceGuard、阈值、预算、manifest、工作流及安全插件不改。相关合同、Ruff、安全/范围检查及本次新SHA四条CI以实际执行回执为准；提交时不预填新SHA成功，不为追填自身SHA重复提交。最终独立审阅仍PENDING，任一必需CI失败即停止、不自动重跑。

波次0de53cb4-d078-4346-843d-221413e2d179及更早波次保持CLOSED，预算不重置，App/运行PG/独占卷及失败证据、stash/backup ref保留；本轮不exec、不创建/启动/停止/删除Docker资源，不重新执行历史失败命令。证据与测试临时材料仅在指定S盘仓库外目录，仍LOCAL_ONLY；不安装依赖或修改物理机/系统环境配置。宿主缺少Ruff执行器时明确NOT_RUN，采用既有Actions的同SHA全仓Ruff验收。

ROOT_CAUSE=UNCONFIRMED；PERFORMANCE_BASELINE=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_SAMPLES=0/9。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。完成本轮提交及一次必要CI后停止，交ChatGPT独立审阅；任何新性能波次须重新取得负责人明确授权，不进入FACTOR-03。

## 本轮允许范围与验收

按负责人DIAG-02任务书，只改scripts/factor02_supervisor.py、tests/unit/test_factor02_measurement_offline.py及PROJECT_STATUS.md、docs/tasks/README.md、本文件、DECISION_LOG.md、docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md。本地采用现有依赖和Mock，不运行真实Docker/PG17；测试进程的临时目录设置仅对该次进程有效，不改系统环境变量。正常提交推送master，新SHA既有Main/A4-1/Publication/A4-2首次执行，逐项核对工程步骤及聚合门禁；失败保留证据并停止，不重跑、不手动触发性能工作流。

本轮S盘执行回执记录修改逐项说明、RED/GREEN、完整测试/Ruff/脱敏与范围检查、实际新SHA、四条Run ID、三处同步和资源/证据保护结果，最终审阅PENDING_INDEPENDENT_REVIEW。以下DIAG-01原任务正文保留提交时语境，其CI待验证措辞由上方223f9c4实际结果接续。

---

## DIAG-01原任务及执行边界（历史正文保留）

# BIZ-PERF-FACTOR-02-RESUME-03-DIAG-01

## 授权与边界

负责人于2026-12-02明确授权本次Docker资源采样历史失败诊断与安全证据补强。
唯一主任务BIZ-PERF-FACTOR-02，CP-D；master起点a12182aa2f04fffe4ba9a7a101231e9caf342afb，
业务冻结4f78d02035c55c33bba5f46cbf16a154c1b2ff87，原测量工程1f75b68088040cdb3477d0d786725c9d4e634307。
不是性能实验，不进入FACTOR-03。

仅允许version/info/context/ps/inspect/logs/events/volume inspect/image inspect只读Docker诊断。
不得exec保留容器、重试原失败采样命令、启动/停止容器、新建资源、写数据库、读取宿主事件/日志、
安装依赖、改Docker/WSL配置或清理资源。原波次0de53cb4-d078-4346-843d-221413e2d179已封闭；
保留原始预算、失败App、运行PG及独占卷。任何后续性能波次重新申请负责人明确批准。

## 历史证据结论

窗口2026-12-02 01:28:30–01:30:00 UTC；首臂632355e4-c2e3-4f9d-b833-69cdd066ee04，
CONTAINER_RESOURCES / ValueError / F02_DOCKER_UNAVAILABLE；lease撤销、波次封闭确认。
只读历史事件显示App/PG cgroup命令Exit0，App随后退出1；PG仍运行。
原始stderr缺失，事件历史完整性未知，daemon事件为空不能证明daemon当时正常；
源码顺序及当前状态不能冒充首次因果证据。ROOT_CAUSE_UNCONFIRMED，具体失败命令UNKNOWN。

## 最小实现与验证

仅scripts/factor02_supervisor.py及现有tests/unit/test_factor02_measurement_offline.py：
失败记录固定failure_stage、docker_operation、target_role、return_code、elapsed_ms、timeout_ms、
stdout_bytes、stderr_bytes、stderr_sha256、stderr_class。操作枚举为stats、exec_cgroup_cat、
top_rss、exec_df、exec_psql、inspect、ps、info、other；角色APP/PG/BOTH，daemon级操作记BOTH。
分类白名单包含DAEMON_UNAVAILABLE、CONTAINER_NOT_FOUND、CONTAINER_NOT_RUNNING、
PERMISSION_DENIED、RUNTIME_EXEC_ERROR、RESOURCE_EXHAUSTED、INVALID_REQUEST、OTHER、
TIMEOUT、CLIENT_UNAVAILABLE；仅对有界stderr片段匹配，原文不持久化。
无实际返回码或未捕获输出使用null；空字节串与未捕获分开。完整stderr仅用于字节数/SHA256，
不保存原始命令、参数、凭据或异常文本。分类为辅助标签，不宣称确定根因。

成功命令保持原解码结果；失败不自动重试、不延长共享截止，不修改门槛或测量逻辑。
原非零退出仍ValueError/F02_DOCKER_UNAVAILABLE，超时/客户端错误保留安全异常类别。
按监督调用隔离诊断上下文，初始和后续失败持久化，二次错误不覆盖首次记录。
诊断自身失败仍抛出原失败并撤销lease/封闭波次/保留资源，不能签发ADMITTED。

离线RED 25 failed/1 passed；最终FACTOR-02模块179 passed，其中原150项完整保留，新增29项。
全部新增测试使用mock/临时目录，不调用真实Docker；包括非零退出、超时、客户端/daemon、
容器缺失/停止、权限、固定字段/安全脱敏、成功返回、共享截止、二次失败及初始保护。
旧R6、历史冻结和治理合同按原断言验证；无现成可用测试容器，不新建资源或安装宿主依赖。
完整工程、真实PG17、Ruff由本次正常push对应既有GitHub Actions验证。

## 证据与交接

本轮材料仅在指定S盘仓库外目录ssh_stock.codex_tmp/BIZ_PERF_FACTOR_02_RESUME_03_DIAG_01，
目录受保护且Git忽略；不写C盘临时目录或D盘，不提交原始诊断日志。保存原证据索引、
只读诊断摘要、安全分类、前后Diff、RED/GREEN与合同结果、脱敏检查、CI及最终回执，仍LOCAL_ONLY。

四份治理文件同步本轮真实结果，历史记录保留；本提交CI在写文档时PENDING，
最终SHA/Run ID/完整CI由执行回执记录，不以旧a12182a结果代替，不为自填SHA重复提交。
完成定向测试/静态及安全检查后精确提交、推送master，同SHA既有CI失败则停止不重跑。

业务根0、有效样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED；S3/S4 BLOCKED、
W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。
完成后交ChatGPT独立审阅，最终结论只能ROOT_CAUSE_CONFIRMED或ROOT_CAUSE_UNCONFIRMED。
