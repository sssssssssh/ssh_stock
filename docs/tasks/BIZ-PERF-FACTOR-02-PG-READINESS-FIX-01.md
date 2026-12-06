# BIZ-PERF-FACTOR-02-PG-READINESS-FIX-01

## 身份、范围及授权

唯一主任务BIZ-PERF-FACTOR-02；基准555bfeab244326e70d2e33d9976be4c2e6ac6733，冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87，master操作。负责人批准限定整改、必要治理归档、一次集中提交推送及新SHA四条CI；执行模型GPT-6.1-sol / High，禁止ASTRA。

仅修改PG17正式服务就绪、Launcher安全异常诊断、必要原测试、v8来源及治理文档。不改backend/config/migrations、公式、数据口径、依赖、CI、安全插件、CANDIDATE_POLICY和原资源/业务阈值。不安装宿主依赖，不启动或删除历史容器/卷，不增加镜像/网络，不进入FACTOR-03。

## 原失败与保全

原Wave f129cd9d-a474-42b8-9f35-1e25a6052583仅一次正式调用，CP-C PASS/CP-D FAIL，PG1/卷1/App0、业务0、样本0/9，失败及封闭主证据确认、PG退出确认。原37份执行报告及7份Wave文件哈希保持，原14停止容器/12卷、stash、backup ref、pytest缓存及只读批准文件保持，不重启、修改、覆盖或复用。

原日志确认临时服务、控制库暂不存在、临时关闭与最终服务就绪；PG_STARTUP_RACE=STRONGLY_SUPPORTED，原唯一异常语句及每条exec对应关系仍UNCONFIRMED。实际固定entrypoint是区分依据，新离线或真实结果不能改写原故障。

## 实现合同

1. 关闭APPROVED_POLICY_SHA256、APPROVED_WAVE_ID、APPROVED_SCOPE_PATH为None，保留原策略、批准、Wave及v1-v7身份。v8只绑定实际当前源码，OFFLINE_INTEGRITY_ONLY、execution_authorized=false，准备基准不冒充最终提交SHA。
2. Host.ready结合精确拥有容器完整ID/镜像/运行及挂载身份、PID 1正式postgres可执行文件、容器内127.0.0.1:5432 TCP与实际控制SQL。仅Socket、日志、单次pg_isready、Running或固定sleep都不能单独判定就绪。
3. 原SQL校验PG17、marker、system_identifier、shared_buffers512MiB、work_mem4MiB、max_connections20、autovacuum on；数据库集合严格为template0/template1/postgres/factor02_control_test。凭据不进入argv/新增环境或日志，不改认证。
4. 只在min(就绪开始+60秒, 原绝对Wave截止-330秒)内等待，单Docker最长5秒。仅明确初始化/正式TCP未就绪WAIT允许有限继续；未知状态、Docker失败、身份或SQL异常立即拒绝，不重试、不重启或替换PG。保留取消、授权期限、原arm/root/退出预算。
5. Launcher复用原safe_failure/safe_docker_diagnostic、固定stage/operation/target枚举及ContextVars；覆盖准备、预检、预留、PG创建/启动/就绪/查询/配置/数据库集、arm/App、监督和最终退出/回执。保留首个错误，退出错误另记；合法Docker诊断仅输出分类、计数、时间和哈希，不记录原异常/argv/stdout/stderr/inspect/密码/SQL绑定或物理盘唯一标识。
6. 单调时钟记录Wave开始、首次失败与有限退出结束，时钟不可信UNCONFIRMED，不使用mtime冒充正式耗时；新增上下文在正常/异常路径恢复，原输出Guard、结果写入器及主备持久化保持。

## 验证及资源上限

先用旧实际函数取得两项RED：临时Unix Socket服务过早控制查询；Launcher丢失已有安全诊断。再覆盖正式就绪、所有身份/配置/数据库错误、超时/退出预留、取消、未知异常、真实Launcher调用实际Host.ready、主错误/退出错误、上下文与原失败关闭。原8906唯一pytest节点保留、1原有skip保持，不删测试或加skip/xfail。

负责人批准一次真实PG17冷启动：固定PG镜像40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536，新PG1/独占卷1、App0、2CPU/3GiB、无额外swap、network none、无端口，总600秒含至少330秒退出预留，两类VHDX增长各不超过512MiB、证据不超过16MiB。新诊断UUID不是正式Wave，使用新合成密码及一致PG命令，直接调用实际Host.ready，不调用正式Launcher、不签发Lease。只一次，成功/失败均停止保留，不创建替代容器。

必要独立Ruff资源另已批准一次：固定App镜像449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696、1CPU/2GiB、无额外swap、180秒含至少60秒退出、VHDX两类各不超过256MiB、证据不超过16MiB；network none、UID/GID10001、只读根/指定源码、CapDropALL/NNP，无PG/卷/镜像/网络新增，结束停止保留。执行与CI相同Ruff版本，全目录无缓存。

标准库unittest只使用仓库外S盘本轮专属临时目录，不写原pytest缓存；不运行宿主第三方pytest/Ruff。全部pytest、迁移、Compose、Worker/原子发布、前端/浏览器与聚合由新SHA Main/A4-1/A4-2/Publication四CI实际验收。任何必要CI失败即停，不自动重跑。

## 实际交付及停止

本轮实际两项RED、135项标准库GREEN；真实Host.ready 4.140秒、冷启动总体6.906秒PASS，实际通过不早于最终服务，PG退出0/无OOM/无重启并保留。独立Ruff0.16.4 PASS，66.953秒，VHDX增长0，容器停止保留。这些不代表完整CP-D或业务性能通过，新提交CI仍PENDING_AT_COMMIT。

仓库外S盘本轮目录保存根因/时间线、设计、RED/GREEN、安全诊断、冷启动与资源退出、历史保全、最终Diff、精确SHA CI及执行回执和SHA256索引；不使用C盘或原D盘备用证据位置，不提交私有原始材料。

全部通过仅可PG_READINESS_FIX_REVIEW_READY，停止交ChatGPT独立审阅；未通过为PARTIAL_WITH_HOLD，边界违规为EXECUTION_BOUNDARY_FAIL。正式授权CLOSED，本轮正式Launcher0、Lease NO、业务0、样本0/9、NOT_MEASURED；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。下一正式Wave须独立审阅后另行明确批准。
