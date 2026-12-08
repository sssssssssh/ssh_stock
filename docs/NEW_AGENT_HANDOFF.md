# 新Agent接续空间项目

按顺序阅读：AGENTS.md → README.md → PROJECT_CHARTER.md → PROJECT_RULES.md → PROJECT_STATUS.md → PROJECT_ROADMAP.md → DECISION_LOG.md → docs/tasks/README.md → 当前任务书。历史状态段落只解释当时事实；从STATUS顶部与任务索引顶部确认唯一执行入口。

1. 在原工作区执行 `git status --short --branch`，比较HEAD、origin/master和GitHub master。保护已有改动，仅在master操作，不reset/clean/force push。
2. 项目“空间”服务A股数据质量、PIT、因子、市场/行业/趋势机会、研究与模拟组合以及只读智能分析。现有模块复用，业务算法/策略/事务边界按PRD、设计和PROJECT_RULES。
3. 最近已验收工程基准efaa2ca91495838c7e36bf2f98176bdcb700140a：9021 passed、0 failed、0 errors、1原有skip、90.04%，四条CI成功。本轮新提交的真实SHA及CI从Git与Actions核对，不能沿用父SHA结果。
4. 当前任务 **BIZ-PERF-FACTOR-02-SMOKE-RETEST-01**，主线仍BIZ-PERF-FACTOR-02。当前结果与下一步以[STATUS](../PROJECT_STATUS.md#factor02-smoke-retest-current)及[任务书](tasks/BIZ-PERF-FACTOR-02-SMOKE-RETEST-01.md)为准，不需要旧聊天/临时证据。
5. 已解决重复Git检查CRLF、异常文本信任及PG17 JSON OID类型问题。当前真实Smoke第二次完成SUCCESS/PUBLISHED、事务和输出核验、安全退出；第一次业务成功但监督采样与正常退出竞争失败，该失败保留。最小修复只将有确认退出的App采样竞争交原终态检查，PG/身份/资源失败仍拒绝。v15/AST v5接续，历史v1–v14和AST v1–v4保留。历史原App ValueError准确语句仍UNCONFIRMED。
6. 技术运行入口见[环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)。负责人明确任务即执行意图，不要求Owner Approval或APPROVE文件；仍必须通过源码/策略/数据库/容器身份、锁、Lease、资源和超时保护。失败先定位，不自动补跑。
7. 尚未完成正式性能基线：NOT_MEASURED、正式0/9、PERFORMANCE_OPEN。下一步先本轮ChatGPT独立审阅，再由负责人明确安排正式九轮测量；不要自动进入FACTOR-03、恢复旧Wave或访问真实数据。
8. 新电脑不需要历史容器或临时文件；固定镜像完整来源/Registry分发仍是环境恢复缺口，未实际恢复时明确DOCUMENTATION_ONLY。生产库、TuShare和产品部署不是合成Smoke的权限。

安全状态保持 S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false。当前工作区或CI与文档不符时记录实际差异，不重写历史。
