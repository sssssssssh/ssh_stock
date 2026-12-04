# CP-D FINAL ADMISSION FIX-01：正式身份合同整改

## 结论与边界

基准25e01c806f591f2e84bb5b96a39466128b6724ab；冻结业务基准
4f78d02035c55c33bba5f46cbf16a154c1b2ff87。
EARLY_LEASE_BINDING=PASS_OFFLINE，IMAGE_POLICY_IMPLEMENTATION=PASS_OFFLINE；
OWNER_POLICY_APPROVAL=PENDING_REVIEW，FORMAL_PERFORMANCE_ADMISSION=HOLD。
原正式外部创建脚本未在已知波次目录找到，已向负责人请求原路径；不能宣称完整启动器已接续。
本轮提供可测试的最小参数生成、post-create身份封存适配及以下正式接续步骤。

本轮新SHA CI=PENDING_AT_COMMIT。实际最终SHA、四条工作流的Run/Attempt、
JUnit及工程步骤由仓库外最终执行回执记录，不以旧SHA结果代替，不为追填自身SHA重复提交。
上一正式SHA四条attempt1成功、8817 passed/0 failed/1原有skip、90.04%是历史工程事实。
没有Docker create/run/start/build/pull/commit/tag，没有正式collect或业务执行。

## 正式调用顺序与信任来源

1. 宿主侧先检查明确批准的固定策略、真实Git/源码、新鲜宿主资源、独立备用物理卷、
   新波次授权和原预算；未批准时参数适配器立即以F02_IMAGE_POLICY_HOLD拒绝。
2. 后续获准波次创建PG及独占卷，保持物理PG17/marker/system_identifier/控制库核验。
3. 准备独立身份目录，以专用RO目录挂载创建App但不启动，获取真实完整App ID。
   不能用名称、截断ID、主机名或Lease内容推断完整ID；不挂载Docker socket。
4. `finalize_created_identity`只接受State=created、Running=false及精确App ID；
   `seal_created_identity`核验实际容器配置后，以exclusive/0444写入、fsync及读回身份。
   旧文件或不完整文件均拒绝覆盖，不重新分配时钟。不把凭据保存到身份文件。
5. 启动前独立复核源/身份RO挂载和无可写别名，App只能写受限证据与/tmp。
   只读挂载不能防御任意恶意宿主管理员；这是宿主控制域下的错配防护。
6. App的真实main先加载身份并核验实际HEAD、干净checkout、冻结backend/config/migrations、
   控制实例预期环境，再等待原10秒内Lease。任何失败均先于verified_test_url及业务导入。
7. 监督器`LiveObservation.inspected`独立检查策略、实际容器、身份文件/挂载及配置摘要；
   后续复用原完整collect和ResourceGuard。只有这些全部成功才能构造ADMITTED。
8. Lease绑定Wave/Run/Business/Harness、完整App/PG ID、双镜像、策略摘要、执行配置摘要、
   marker/system_identifier和固定hard_deadline_epoch。读取器不再接受缺失expected的旧接口。
9. 原watchdog、建库前二次读取及业务根前读取均复用同一不可变TrustedIdentity；
   Lease续期只更新观测时间，不能替换身份或延长原硬截止。原10秒新鲜度、10秒等待、
   取消和有限退出合同保持；丢失后恢复的Lease也不清除已触发的退出期限。
10. 通过Lease后才连接控制实例、创建独立业务DB，记录Owner/OID，执行原Alembic迁移，
    current=heads=0058_data_publication后才yield业务会话。迁移失败不能到达根任务。
    不在首次ADMITTED之前要求尚未创建的业务DB OID或迁移结果，无循环准入。

正式main、wait、watchdog、owned_database、CREATE前及根任务前的调用均已修改；
历史非FACTOR-02模式继续原路径。离线比较器仍不签发Lease、不替代正式实现。

## 镜像政策与来源证据

| 项目 | APP | PG17 |
|---|---|---|
| 本地不可变Image ID | sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696 | sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536 |
| 本轮只读平台观察 | linux/amd64 | linux/amd64 |
| 默认User | 缺省 | 缺省，官方入口初始化另核验 |
| 默认WorkingDir | /workspace | 缺省 |
| 默认Entrypoint | 缺省 | docker-entrypoint.sh |
| 默认Cmd | sleep infinity，不能作为正式业务命令 | postgres |
| 默认Healthcheck | 缺省，不伪造健康PASS | 缺省，不替代真实PG就绪检查 |
| 正式资源 | 2CPU/4GiB，无额外swap | 2CPU/3GiB，无额外swap |
| 正式网络 | 共享本轮精确PG ID的命名空间 | none，无宿主端口 |
| 正式用户/隔离 | 必须10001:10001，RO root、CapDrop ALL、no-new-privileges、私有PID/cgroup | 独占数据卷，官方入口，原物理身份和配置检查 |

`docker image inspect`还返回本地RepoDigests元数据，名称分别为ssh-stock-factor-recovery-app与postgres；
本轮没有访问Registry，不声称本地Image ID等于已验证远端manifest digest。
原R4 Docker独立审阅记录CPython3.12.14及带哈希lock的安装，但没有把该历史容器/构建完整
绑定本轮候选Image ID；R5/R6使用记录及B采集成功也不证明完整构建链。
因此候选镜像构建来源，以及Python/psycopg/SQLAlchemy/pandas/numpy/alembic/pytest全部
实际依赖版本的当前Image绑定证据仍NOT_VERIFIED。没有启动镜像去重新取版本或安装依赖。
仓库Dockerfile的/app/appuser不能冒充当前/workspace镜像的构建证明。

权威候选合同位于`scripts/factor02_runtime_contract.py`，独立于运行调用方配置。
策略摘要覆盖精确双镜像、平台、用户、资源、隔离、挂载及就绪要求；
APPROVED_POLICY_SHA256=None，必须后续独立审阅并通过明确源码变更批准，
没有CLI、环境变量、inspect自动生成或Lease自证的批准开关。
App启动命令生成器与监督器共享同一函数，新增execution-identity参数不会造成两边命令漂移。
默认镜像配置与实际容器覆盖分别验收；本轮不授予运行资格。

## 最小启动器接续及待补部分

已知正式波次0de53cb4目录保留原wave/claim/lease/失败证据及source；
定向搜索未找到独立正式创建脚本。B阶段现存launch_diagnostic_once.py负责1200秒诊断，
不能改造成或冒充原8小时正式启动器；原文件原哈希保持。
故没有伪造“原正式启动器副本已适配”的结论；需负责人提供原路径或确认会话内创建事实。

本轮适配入口：`app_create_arguments`、`finalize_created_identity`及`seal_created_identity`。
前者在策略/真实checkout检查后生成固定安全参数，不执行Docker；后两者只用于已获准宿主
在create之后、start之前封存独立身份。它们不创建PG、不生成业务授权、不启动进程、
不重置预算、不清理资源。容器命令、挂载和全ID绑定已有离线正反例。

完整外部编排还必须明确并审阅：合成凭据的安全注入、PYTHONPATH/进程Git安全目录、
App工作目录的可读权限和证据路径的10001写权限、PG初始化与就绪、身份封存后重新inspect、
监督进程在App原10秒等待内接通、授权/claim/lease/硬期限以及退出预留。
参数生成器自身不替代这些步骤。不得临时拼接未经测试的真实创建命令。
POLICY_INTEGRATED_IN_LAUNCHER=PARTIAL，正式端到端启动接续继续HOLD。

## RED/GREEN及历史保护

旧正式main通过真实wait/reader和RAM Lease替身，分别把正确格式的错误Harness/App/PG
放行到首次物理连接的tripwire，各1次。实际连接、CREATE、业务dispatch均0。
不是只测试辅助比较器，也没有将本缺陷归因于过去的Docker首臂失败。

新正式main负例覆盖身份各字段、实际checkout、缺失/非法/链接身份、批准缺失、
REVOKED/过期/未来/非法硬期限，首次DB tripwire/CREATE/业务导入/dispatch均0。
正例只到达DB替身并停止。watchdog逐类身份替换、期限延长、撤销及停更均触发取消和有限退出。
实际监督器配置负例覆盖镜像、root用户、命令、目录、源可写挂载、socket、网络、CPU和swap；
另覆盖只读挂载可写别名、create后封存/不可覆盖、collect失败只能REVOKED、迁移失败不yield。
22项新标准库unittest及原32项检查器通过，共54项；子测试数量不冒充pytest节点数量。
离线身份/ADMITTED夹具仅位于RAM或明确隔离的测试目录，未交给真实运行路径。

新固定来源见[factor02_measurement_sources_v2.json](factor02_measurement_sources_v2.json)。
原三份pin完整保留为HISTORICAL_PINNED_SOURCES，旧读取器测试从25e01c8真实Git blob准备，
核对原固定SHA后才隔离执行；没有动态读取当前文件生成历史信任依据。
backend/config/migrations仍与4f78d020一致；RSS解析/采样与ResourceGuard AST不变。
R1 V1/V2/V3/V4、旧R6、原工作流/安全插件/阈值及七份旧报告未改。

## 独立备用物理卷方案与下一波次清单（未执行）

本轮只读物理映射：S与C同属NVMe Disk1，D为SATA Disk0；D剩余2112909459456 bytes，
S剩余432458674176 bytes。上一阶段65-byte写入/读回证明及文件精确删除记录原样保留，
本轮未重新写盘。主证据使用新Wave专属目录，独立备用卷使用D的专属新Wave目录；
候选路径见正式任务书，必须另行批准实际目录创建。D不作为默认主证据，不能降级到C。
原监督器--fallback仍承接失败持久化；物理独立性须由授权启动器在新鲜准入及运行期间保持，
不能只用不同盘符代替物理设备核验。主证据≥8GiB、备用≥1GiB，原VHDX及全部增长门槛不变。

待新授权并完成上述外部接续后，依序：

1. 新独立Wave ID、新PG17及独占卷，App最多9个且串行；每臂独立Run ID。
2. 新鲜资源/物理卷准入、正式政策批准、精确身份封存及完整collect。
3. Smoke：10股、23请求交易日、6650 Raw行，恰好3次。
4. Small：50股、23请求交易日、33250 Raw行，恰好3次。
5. Medium：150股、64请求交易日、105900 Raw行，恰好3次。
6. 完整250交易日预热和430自然日支持、所有优化开关关闭，仅baseline。
7. 每臂立即核查输入/输出摘要、SUCCESS/PUBLISHED、资源及退出；不一致或未知立即封闭，
   不自动补跑。原8小时整波、各规模单臂/根任务预算、磁盘增长及退出预留不变。
8. 失败保留资源和主/备用证据；不得恢复旧封闭波次或挪用已消费B授权。

FULL_COLLECT_VERIFIED=NO，LIVE_EXECUTOR_VERIFIED=NOT_MEASURED；
REAL_ADMITTED_LEASE_ISSUED=NO，BUSINESS_ROOT_RUNS=0，样本0/9，新Docker资源0。
PERFORMANCE_BASELINE=NOT_MEASURED；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、
C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。
本轮完成后只交独立审阅，不开始正式测量或FACTOR-03。
