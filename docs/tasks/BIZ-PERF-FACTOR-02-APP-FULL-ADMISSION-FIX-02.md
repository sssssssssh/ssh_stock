# BIZ-PERF-FACTOR-02-APP-FULL-ADMISSION-FIX-02

## 身份与范围

唯一主任务BIZ-PERF-FACTOR-02；master；基线24b8bdc76b9c1bc02b02ecfaa89b0c917a4bb6e0；冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87。负责人批准完整调用链分析、安全异常最小整改、真实准入缺陷修复、有限独立合成诊断、工程验证、治理及Git提交推送；不批准第四次正式Wave或FACTOR-03。

## 事实及根因边界

第三次正式Wave已消费封闭。委托部署成功，原20+18安全测试通过；历史超时未准确复现，10秒限制未扩大。PG/初始ResourceGuard及ADMITTED通过；App约39.95秒后ValueError退出1，后续exec_cgroup_cat收到CONTAINER_NOT_RUNNING，不能倒置因果。根任务0、正式样本0/9，App是否接受Lease未知；原批准、资源、日志和证据保留。

当前确认的独立缺陷是business_recalc_measure.main重复Git检查没有固定core.autocrlf=true。规范化verify_checkout之后仍可能因CRLF误判dirty；实际Git夹具RED/GREEN验证已修复且真实内容及untracked仍拒绝。历史原始错误码/位置未保存，因此历史根因UNCONFIRMED，不宣称Docker根因已还原。

## 最小整改与保护

measurement保留现有失败schema，在真实入口、身份/凭据、Lease、PG/数据库/迁移、种数、配置及root-start边界增加固定安全阶段和最后已完成阶段；识别同源码__main__代码对象。可信最内层来源加固定码白名单，不接受任意F02前缀或不可信回调伪造码；不输出原始异常/traceback/locals/SQL/凭据/本机路径。初始失败阶段保持，cleanup不覆盖；原排他证据、失败关闭及事务未确认语义不变。

原v1–v12和ASTv1/v2保持；[v13](../acceptance/factor02_measurement_sources_v13.json)与[v3](../acceptance/factor02_safety_ast_contract_v3.json)固定24b8bdc76基准，逐项列明6历史修改+6新增函数，原181节点保持，8模块193函数全覆盖。既有测试先严格验证当前v3，再执行原v2历史比较，所有当前函数修改负例继续有效。静态execution_authorized=false，APPROVED_WAVE_ID/APPROVED_SCOPE_PATH/APPROVED_POLICY_SHA256关闭None，三次旧Wave均拒绝。

## 独立真实验证边界

累计资源授权上限1PG、3App、1新独占卷、同时2容器；共享7200秒，从首次创建开始，退出预留330秒；原Smoke1800秒/root900秒/DB512MiB/VHDX各1GiB，总VHDX各4GiB/证据128MiB。固定镜像、安全权限、10股票/23交易日/6650Raw/250预热/430自然日/13块、六开关false及原业务口径保持，不访问用户或生产数据。

当前没有严格隔离的诊断运行身份及Lease入口。直接调用正式Supervisor或手工构造正式形状记录会越界，故本轮真实PG/App/Smoke为NOT_RUN，DIAGNOSTIC_AUTHORIZATION_HOLD，未创建资源、未开始7200秒预算。外置DIAGNOSTIC_EXECUTION_AUTHORIZATION.json提供最小方案，仅提议待审，不激活新运行机制。不得以Mock测试或ADMITTED签发证明真实接受，不用旧正式Wave或新第四次Wave试错。

后续方案获审后，必须逐项真实验证PG/执行身份/Git/凭据/ResourceGuard/诊断Lease及App接受/数据库schema/种数/root-start；最多一次成功完整Smoke取得Job SUCCESS、Publication PUBLISHED、事务CONFIRMED、输出正确性、合成DB清理及退出。单次诊断不计入正式0/9，不证明三次重复等价。

## 验证、提交及停止

保留原187定向和239FACTOR-02离线节点及原8973全仓去重节点；新增诊断、规范化、__main__、秘密/伪造码及旧Wave拒绝测试。语法、路径/敏感信息扫描、v13/v3与历史保护、治理/冻结/链接、diff检查必须通过。完整pytest和Ruff通过既有新SHA工程CI验收，不安装宿主依赖、不新增检查容器、不修改CI/覆盖率/skip/xfail。

必要验证后一次正常精确暂存/提交推送master；新SHA四条Main/A4-1/A4-2/Publication实际结果由外置回执绑定，当前提交时FINAL_SHA_CI_PENDING_AT_COMMIT。真实链路未完成时不得给FULL_ADMISSION_FIX_REVIEW_READY，即使工程全绿仍保持DIAGNOSTIC_AUTHORIZATION_HOLD。

治理同步PROJECT_STATUS、PROJECT_ROADMAP、DECISION_LOG、任务README；外置证据目录BIZ_PERF_FACTOR_02_APP_FULL_ADMISSION_FIX_02保存调用链、候选、根因、诊断测试、授权方案、RED/GREEN、真实验证未运行状态、来源保护、工程CI及最终回执/哈希清单。完成后停止交ChatGPT独立审阅。

PERFORMANCE_BASELINE=NOT_MEASURED；正式样本0/9；S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN。

## 提交前实际验证

提交前实际验证：455项FACTOR-02定向及699项治理/历史冻结/R6合同通过，0失败/错误/跳过，保留1条原有record_property警告。另一次业务测试收集因宿主缺loguru中断，原日志保留，不安装依赖；业务回归、完整pytest与Ruff使用最终SHA正常CI验收，当前均不预填通过。
