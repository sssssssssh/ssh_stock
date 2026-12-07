# BIZ-PERF-FACTOR-02-APP-STARTUP-CI-FIX-01

## 身份、授权与范围

2026-12-08；唯一主任务BIZ-PERF-FACTOR-02；master；基线5bb4505a4e85ac4e80c7dec82c7f79558570ad95；冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87。负责人明确批准本次最小跨平台合同整改、测试/治理、Git提交推送及既有四条工程CI。只改当前v2历史绑定字段、test_factor02_wave_launcher.py、PROJECT_STATUS/ROADMAP/DECISION_LOG/任务入口和本任务归档。

上一轮实际171项定向、15项安全负例、81项治理通过；完整pytest8955 passed/1 failed/0 errors/1原有skipped、覆盖率90.04%，Main47797290011失败、三条辅助CI成功。启动修复真实RED/GREEN已通过，但不代表完整正式CP-D、PG身份或ADMITTED通过。原正式异常traceback不可恢复的局限保留。

## 根因与限定修复

v2的historical_contract_sha256错误绑定Windows工作区58个CRLF的原字节：b5fcfd7618a9c0a7326f48e222b02faa6c43e21d5ebb67d33f555f4d0f79576d。固定历史提交88716b013fd17f3cfd25524bbb11da1d24e67d6a中docs/acceptance/factor02_safety_ast_contract.json的Git对象为LF，正确SHA256为d6cb9d0a950a6ec5d87b13ac270fcbdea2480d77f44246955d0524a7e1ddc3f0。当前HEAD对象与固定历史对象相同，工作区CRLF转LF后与其原字节完全相同，旧合同未被篡改。

v2仅修正该字段。现有SafetyAstContractTests内复用最小测试辅助方法：固定提交/路径用git show读取，固定5秒超时；历史对象哈希必须匹配v2固定值，当前HEAD历史合同原字节必须相同，工作区只允许CRLF转LF后完整字节相同。Git非零/超时/缺失和所有内容不一致均失败，不捕获吞错、不动态更新预期值、不仅比较JSON或忽略空白。

## 验证与保护

RED确定性复现旧哈希Windows通过/Linux拒绝；GREEN覆盖LF、CRLF，及历史对象错误/缺失、HEAD修改、工作区内容变更、增删空白/BOM/NUL/异常CR、Git非零/超时、v2哈希被替换等拒绝。真实历史文件不用于写入负例。原171项标准库定向及全部原测试保留，新跨平台用例必须通过。Python语法、diff检查、路径扫描、历史合同/源码/AST保护、治理及链接检查后正常提交master；全目录Ruff、完整pytest及后置compose/build/Worker/前端/浏览器与聚合由新SHA正常CI验收，不新增本地容器/依赖。

v1–v11源码合同、原ASTv1及正式执行源码原字节不变。v2除历史绑定字段外全部内容相同：8模块187函数、5合法修改+1新增、181历史不变节点及其摘要不改。无需v12。原Git共享30秒预算、autocrlf、330秒退出预留、安全报告和关闭状态保持。

提交时FINAL_SHA_CI_PENDING_AT_COMMIT，真实最终SHA、定向计数、完整pytest/覆盖率、四条工作流及原8957去重节点保留由外部回执绑定，不为追填自身SHA重复提交。任一CI失败获取节点和安全证据，说明关联后停止，不重跑。

## 安全与停止

新增本地App/PG/卷/镜像/网络上限均0，不启动/停止/重启Docker，不要求负责人开启Engine；不可访问仅记DOCKER_LIVE_VERIFICATION_UNAVAILABLE，不推断现有资源为0。全部历史资源/凭证/证据及Git备份保留，无用户数据库访问、无正式Launcher或批准部署。

两个原Wave已消费封闭；APPROVED_WAVE_ID、APPROVED_SCOPE_PATH、APPROVED_POLICY_SHA256保持None。不分配新Wave，不执行CP-D至CP-H或FACTOR-03。PERFORMANCE_BASELINE=NOT_MEASURED、0/9；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。

外置证据目录BIZ_PERF_FACTOR_02_APP_STARTUP_CI_FIX_01保存根因/RED-GREEN/历史及来源保护/正式diff/定向与完整测试/CI/最终回执及SHA256清单，不提交原始证据。四条同SHACI成功且逐项条件满足后仅标APP_STARTUP_FIX_REVIEW_READY，交ChatGPT独立审阅；之后才另行规划第三次正式合成Wave及新鲜现场/聊天委托授权，不自动启动。
