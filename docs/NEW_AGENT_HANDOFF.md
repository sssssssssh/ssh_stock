# 新Agent接续空间项目

按AGENTS.md规定顺序读取治理与业务文档，从[STATUS](../PROJECT_STATUS.md#factor02-baseline-01-current)和[任务索引](tasks/README.md#factor02-baseline-01-current)顶部交叉确认唯一任务；历史状态不授予执行权。

1. 只在master；先核对HEAD、origin/master、GitHub master和工作区，保护已有改动、stash/backup ref及历史资源，不reset/clean/force push。
2. 当前主线BIZ-PERF-FACTOR-02，子任务[BIZ-PERF-FACTOR-02-BASELINE-01](tasks/BIZ-PERF-FACTOR-02-BASELINE-01.md)已经停止等待独立审阅。实际测试SHA7cbe1c8bfb5dd3e7ff8128cb3e22227a06a15d59，完整工程9039/0/1、90.04%、四条CI SUCCESS只属于该SHA；后续文档版本不是测试版本。
3. 正式有效7/9：Smoke3/3中位87.792秒、Small3/3中位119.479秒、Medium1/3单次250.858秒，无Medium三轮中位。7轮SUCCESS/PUBLISHED、事务/输出/独立退出通过，完整两个规模输出一致；详见[验收记录](acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-01-result)。
4. Wave03879378-f654-40dd-aaac-faa1ad5033ae第8臂FileExistsError / F02_APP_MONITOR_FAILED；lease-8.pending遗留，正式Lease仍ADMITTED、撤销UNCONFIRMED。首次残留原因未确认。App8退出137/OOM=false，PG停止、Wave封闭；没有第8臂业务，第9臂未创建。禁止删除pending、续租、重试、恢复或补轮。
5. 本轮未修改源码/测试/配置/迁移，仍v15/ASTv5；旧合同和冻结业务4f78d020保持。此前正常App退出竞争/OID修复的实际成功不被本次Lease故障回退；各次失败保留独立身份，历史App异常根因不追溯确认。
6. Small因子首次读取前约66秒已定位到区间，源码身份扫描/Git等专属成本未测，勿直接认定数据库或Python根因。先独立审阅并另立最小工程整改，再明确测量安排；FACTOR-03只是候选，不自动实施。
7. 技术运行入口见[环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)，无Owner Approval/APPROVE；技术Lease、锁、资源与身份保护不能解除。历史容器/卷/证据保留，新电脑不用复制它们来恢复开发上下文。
8. 固定镜像构建链/Registry来源及另一台电脑真实Docker恢复仍NOT_VERIFIED，不假造分发地址。生产库、TuShare、百万行和部署均未因此获权。

PARTIAL_BASELINE、PERFORMANCE_OPEN；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false。本轮完整结果和下一步均已保存在正式文档，新会话无需旧聊天才能理解状态。
