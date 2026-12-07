# BIZ-PERF-FACTOR-02-APP-STARTUP-FIX-01

## 身份与边界

唯一主任务BIZ-PERF-FACTOR-02；master；基线88716b013fd17f3cfd25524bbb11da1d24e67d6a；冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87。负责人明确批准只读根因定位、最小修复、安全失败报告、有限诊断、治理登记及普通Git提交推送/四条工程CI。旧正式Wave已消费封闭，不恢复或补轮；不激活新正式Wave、不启动Launcher、业务性能实验或FACTOR-03。

## 实际根因与RED/GREEN

正式旧回执只有ValueError/F02_STARTUP_OR_EXECUTOR_FAILURE，未保存底层码和位置；不得声称可恢复其历史traceback。相同固定App镜像、UID10001、只读工作区下，启动前参数/.env/身份挂载通过，实际verify_checkout中的git status在5.04秒超时，对应原5.57秒退出且早于Lease/数据库。有限超时候选保留全检查后返回F02_DIRTY_CHECKOUT；原宿主Git系统配置core.autocrlf=true未进入Linux容器，实际1540个路径被误判修改。未修改源文件的诊断工作区按Git对象规范化后字节一致。

修复固定core.autocrlf=true，三条Git命令共享30秒有限启动预算，存在实际臂截止时至少保留330秒退出；超时固定F02_CHECKOUT_TIMEOUT/不足退出预算F02_CHECKOUT_BUDGET，其他身份拒绝保持。无重试、不延长Wave/业务预算、Docker采样超时或资源阈值不变。GREEN实际检出检查12.15秒通过，随后真实Lease等待10.09秒并因无Lease失败关闭，DB/业务0。只证明启动前检出和等待边界，不宣称完整executor_identity、PG身份、ADMITTED或正式CP-D通过。

## 最小安全报告

measurement新增executor_failure_details，record_executor_failure在原v1失败schema既有字段基础上追加固定阶段、相对模块、函数和源码行。具体码须同时满足显式白名单和真实注册函数/子函数代码对象来源；任意前缀、伪造已知码、异常链、密码/连接串/Token/本机路径均不能导出原文。未知类名通用化，不输出traceback/locals；排他写入、记录失败返回false、FAILED/UNCONFIRMED/RETAINED及业务安全行为保持。消费者保留既有error_class/error_code读取口径，原stdout通用码兼容，具体诊断读取结构化失败文件。

## 来源与保护接续

历史v1–v10及原factor02_safety_ast_contract.json原字节不改。[v11](../acceptance/factor02_measurement_sources_v11.json)固定当前来源，v10继续校验88716b0历史Git对象。[v2保护](../acceptance/factor02_safety_ast_contract_v2.json)仅列明5个改动函数节点和1个新增函数，181个其余旧节点与原基准完全相同；原186历史身份仍核验，当前8模块187函数均有违规修改负例，禁止整个模块豁免。当前源码三个授权入口关闭，execution_authorized=false，不建立新正式运行许可。

## 资源与验证

本任务累计最多2诊断App、1PG、1新卷、同时2容器；共享3600秒/退出预留330秒，证据64MiB、VHDX两类各2GiB，无新镜像/网络/端口/swap。实际2App、0PG、0卷，原19容器/14卷与凭证/历史证据不动；最终GREEN复验使用本任务第二个容器，未启动历史资源。有限Linux测试可在该容器原预算内执行，结束停止保留；不因普通验证额外创建容器。

171项标准库定向unittest通过，新增25项启动/安全负例，原146项保持。必要验证还包括Measurement/Supervisor/Runtime/Launcher/Admission定向回归、旧R6、W04A冻结与治理/链接、全目录Ruff、语法、路径扫描、git diff --check。新SHA完整pytest及Main/A4-1/A4-2/Publication由工程CI验收，结果真实绑定外置回执，失败不盲目重跑，不改覆盖率/skip/xfail或CI规则。

## 停止与交付

同步PROJECT_STATUS、PROJECT_ROADMAP、DECISION_LOG、任务README；将OWNER_CHAT/CODEX_DELEGATED/manual_owner_terminal_input=false及真实委托部署决定正式追加。证据使用仓库同级独立临时目录，含根因/RED/GREEN/安全报告/资源/来源保护/测试/CI/最终回执及SHA256清单，不提交原始证据或秘密。

最终只可依事实给ROOT_CAUSE_FIX_REVIEW_READY、DIAGNOSTIC_HOLD、FIX_VALIDATION_FAIL或EXECUTION_BOUNDARY_FAIL。完成后停交ChatGPT独立审阅。PERFORMANCE_BASELINE=NOT_MEASURED、有效样本0/9、S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false保持。

## 准入适配与本地环境局限

实际Linux回归定位repository_facts内同型Git状态采样5秒超时；同样固定core.autocrlf=true并令所有Git查询共享30秒，保留原字段/输出限制/异常拒绝、不重试，新v2逐项列明repository_facts及其git子函数，未扩大整个模块豁免。安全码还要求最内层实际抛出代码对象可信，不能借可信调用者包装不可信回调伪造已知码。

首次扩大回归1041 passed/1 failed确认该适配问题；修复后的第二次运行受原64MiB /tmp累积临时测试材料ENOSPC影响，保留全部日志/JUnit，不标本地PASS、不扩大tmpfs或弱化测试，完整回归使用正常GitHub工程CI。原环境资源上限未改变。
