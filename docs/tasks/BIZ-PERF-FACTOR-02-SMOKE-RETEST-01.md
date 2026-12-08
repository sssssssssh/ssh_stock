# BIZ-PERF-FACTOR-02-SMOKE-RETEST-01

## 目标与边界

主任务BIZ-PERF-FACTOR-02。负责人任务即执行意图，使用既有 `python -B -m scripts.factor02_runner smoke --vhdx <实际配置> --fallback <独立物理盘父目录>`；不创建Owner/APPROVE凭证，不运行旧部署脚本。工程基准efaa2ca91495838c7e36bf2f98176bdcb700140a，冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87。

本轮验证此前OID bigint修复、完整真实因子链、Job/Publication/事务/输出和安全退出，取得单次Smoke实测数据。普通工程缺陷可定位、最小修复、RED/GREEN及新身份复测；不得改金融口径、PIT、数据库结构或降低安全阈值。不建设新监督/授权框架，不访问TuShare、生产或用户数据库，不执行正式九轮Baseline，不进入FACTOR-03。

固定App `sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696`；PG17 `sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536`。策略14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c保持。镜像完整构建链/Registry来源仍NOT_VERIFIED，仅本机隔离合成用途，不虚构跨电脑可拉取来源。

## 预算与输入

- 累计7200秒从首次创建前保守计时，不因复测重置；最多3个PG、3个App、3个独占卷及3次完整Smoke，同时最多2容器；成功即停止，不使用剩余额度。
- App 2CPU/4GiB、PG 2CPU/3GiB、无额外swap/新镜像/网络/宿主端口；App UID/GID10001、只读源码与根、CapDrop ALL、NNP保持。
- 单轮1800秒、根任务900秒、退出预留330秒；数据库512MiB、VHDX单轮逻辑/实际各1GiB、累计各4GiB、证据128MiB。宿主启动可用内存10GiB及原ResourceGuard运行门槛保持。
- 10股票、23请求交易日、6650 Raw行、250交易日预热、430自然日历史支撑、13计算块、六优化开关false、evaluate_signals=false。主题按原夹具CORE_WITH_THEME_UNAVAILABLE，不改范围。
- 所有历史Wave、25个原容器、16个原卷、备份、stash/ref和旧失败证据保护；失败Wave不恢复，前次完全退出后才新建下一次资源。

## 实际运行结果（2026-12-08）

| 尝试 | Wave / run | 结果 |
| --- | --- | --- |
| 1 | 530bd1de-c9e3-48a2-9123-02534264c9af / c884c8a0-f40a-42a2-a52d-b7e35e3a9c21 | efaa2ca洁净源码；业务SUCCESS/PUBLISHED、事务确认、输出身份检查通过，根83.437秒；正常App退出与资源exec竞争，整轮UNCONFIRMED、RETAINED、封闭，退出CONFIRMED |
| 2 | 17ae7113-da17-4987-9e2d-9c8e136e1c59 / 0c82fd4f-ca47-44f8-a74d-a7e04209dd66 | efaa2ca HEAD加已封存本轮未提交修复；监督器COMPLETE、SUCCESS/PUBLISHED、事务/输出/物理身份/OID PASS、安全退出CONFIRMED |

第二次实际源码以其execution-plan/Lease中的规范化源码指纹绑定，不能描述为原efaa2ca字节无变化。本轮之后的最终提交身份从Git HEAD及同SHA CI核对，新增v15/AST v5固定绑定同一修复源码；本轮文档和测试后续维护不改变已经封存的运行身份。

两次均越过原OID比较位置，实际不同OID仍拒绝。第二次独立PG查询确认同名/同OID/owner/marker/system_identifier、Job SUCCESS、Publication PUBLISHED、无其他会话及prepared transaction，双次退出观测后原生命周期合同清理仅本轮成功合成库并确认不存在；容器和数据卷仍保留。失败第一库保留。无真实数据库访问。

输出：stock_factor_daily、stock_state_daily、stock_opportunity_daily、stock_trade_status_daily各230行，market_daily和sector_factor_daily各23行，data_quality_daily138行；其他按原夹具为0。候选source mismatch=0、独立RR不可见性检查true、输出表摘要齐全。未把程序退出0单独作为成功证明。

## 真实缺陷与最小修复

原`observe_loop`在循环开始检查退出，但App可在随后`collect`内inspect之后、cgroup/RSS/df执行前正常退出。实际第一轮App退出0、完整报告COMPLETE，Docker资源exec报CONTAINER_NOT_RUNNING，监督器将其视为运行故障并封闭；这是终态采样竞争，非业务或OID故障。

修复仅限`collect`异常分支：已有合法采样、固定Docker失败码、APP单一目标、资源命令白名单、非零返回、CONTAINER_NOT_RUNNING、新鲜且剩余退出预算充足，并由原exact-ID/边界检查确认App已退出，才转原EXIT_REQUIRES_VERIFICATION。它不直接返回COMPLETE，不接受缺失终态证明，不重试失败命令，不伪造终态样本。不对guard/emit异常、PG/daemon/权限/丢失容器、inspect失败或超时生效。

之后保留原cleanup全部独立校验：退出0/重复状态、实际PG/OID/事务/Publication/输出身份、终态资源、精确合成库清理及退出证明。固定v15来源、AST v5覆盖9模块201函数，仅observe_loop函数改变，admission仅接续静态来源常量。历史v1–v14和AST v1–v4不改。

RED 3失败/8通过；GREEN退出与负例18通过。六模块468通过，原App启动25通过，总493项。覆盖PG/BOTH、daemon/权限/未知容器/非资源命令、初次无采样、仍运行、身份异常、过期采样、退出预算、ResourceGuard及证据写入失败拒绝。原有效用例保留，无新增skip/xfail或阈值放宽。

## 性能数据与解释

| 指标 | 成功Smoke实测 |
| --- | ---: |
| Wave持久化至最终退出回执 | 157.281秒 |
| 精确程序启动至退出、PG独立启动、App完整准入 | NOT_MEASURED |
| 建库及身份核验 / 迁移 / 种数 | 0.188 / 1.649 / 1.823秒 |
| 真实业务根任务 / 进程CPU | 83.093 / 14.407秒 |
| 因子总阶段 / 其引擎计算 | 68.064 / 4.265秒 |
| Publication总阶段 | 5.085秒 |
| trade status / market / sector | 0.283 / 0.122 / 0.113秒 |
| trend / opportunity / cross-table quality | 1.086 / 0.549 / 0.662秒 |
| candidate lookup / prepare / store | 0.235 / 0.114 / 0.570秒 |
| 已测输入读取累计 / DataFrame构造 | 1.235 / 0.346秒（与父阶段有重叠） |
| SQL调用数 / 驱动execute累计 | 6467 / 1.787秒 |
| SQL SELECT / INSERT / UPDATE / DELETE / OTHER / CONTROL | 5937 / 410 / 89 / 10 / 20 / 1 |
| App / PG观测内存峰值 | 265.37 / 259.12MiB |
| 成功库最终空间 | 31.48MiB（总大小，非净增长） |
| 两次累计VHDX逻辑 / 实际增长 | 32 / 32MiB |

以上阶段含嵌套区间，不能相加为总时间。PG服务器CPU、独占服务器执行时间和SQL是否冗余不能从驱动execute时间或调用数直接推断。因子总阶段是最大观测阶段；进程CPU和已测SQL不足以解释全部墙钟，未归因部分保持UNCONFIRMED。候选合计不足1秒，当前没有其占主导或明显内存压力的证据；不能因此推断大规模性能。

后续正式测量优先观察：因子阶段包含成本/等待、SELECT调用分布、Publication阶段、规模增长及终态监督边界。单次Smoke不计正式9轮，不能宣布30%目标或生产容量达标。

## 工程与交接

提交前699项治理/历史冻结/R6通过，Python语法、差异/新增路径/敏感信息检查通过，原475个定向节点完整保留。宿主无Ruff及完整业务测试依赖，不安装新包，不创建额外检查容器；最终Ruff、完整pytest与四条工程工作流使用正常推送后的同SHA GitHub Actions验证。提交时FINAL_SHA_CI_PENDING_AT_COMMIT，未完成时为FACTOR02_SMOKE_SUCCESS_ENGINEERING_HOLD，完整通过后回执记录FACTOR02_SMOKE_RETEST_SUCCESS；不为追填自身SHA循环提交。

[STATUS](../../PROJECT_STATUS.md#factor02-smoke-retest-current)、[ROADMAP](../../PROJECT_ROADMAP.md)、[环境恢复](../DEVELOPMENT_ENVIRONMENT_SETUP.md)、[新Agent交接](../NEW_AGENT_HANDOFF.md)是正式接续来源。原始安全报告只留仓库外任务目录，不提交凭据、转储或普通日志。正式基线NOT_MEASURED，0/9、PERFORMANCE_OPEN；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false。

完成后停止并交ChatGPT独立审阅，不自动开始九轮Baseline或FACTOR-03。
