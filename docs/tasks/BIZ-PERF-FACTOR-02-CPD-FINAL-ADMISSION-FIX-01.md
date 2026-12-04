# BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-01
# 正式镜像运行合同及Lease身份绑定专项整改任务书

## 一、任务目标

接续CPD-FINAL-ADMISSION-01独立审阅结论REVIEW_PASS_WITH_HOLD。

本轮必须解决两个已经确认的正式准入阻塞：

1. 正式Lease读取器未在首次数据库连接前精确绑定Harness、App、PG及镜像身份。
2. 正式监督器缺少独立于调用方配置的权威镜像运行白名单。

同时完成独立备用物理卷接续方案、工程回归及治理更新。

本轮不再开发新的通用诊断平台，不重复执行B阶段D0—D4，不修改因子计算算法。

完成后交ChatGPT独立审阅，满足条件后再申请新正式性能波次授权。

## 二、当前工程基线

项目：ssh_stock

仓库：sssssssssh/ssh_stock

本地路径：`S:\work\project\ssh_stock`

分支：master

执行模型：GPT-6.1-sol / High，禁止使用ASTRA。

当前正式SHA：

`25e01c806f591f2e84bb5b96a39466128b6724ab`

上一轮检查器开发SHA：

`2cd2e688eb88173749623ab781c595a14faa7824`

冻结业务SHA：

`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`

### 2.1 最新工程验收

| 工作流 | Run ID | Attempt | 结果 |
|---|---:|---:|---|
| Main CI | 47314664311 | 1 | SUCCESS |
| A4-1 | 47314664305 | 1 | SUCCESS |
| A4-2 | 47314664304 | 1 | SUCCESS |
| Publication V1.3 | 47314664234 | 1 | SUCCESS |

完整pytest：

- 8817 passed。
- 0 failed。
- 1原有skipped。
- 覆盖率90.04%。
- FACTOR-02离线测试239/239。
- 新CP-D离线检查器32/32。
- Worker测试40/40。
- PG17稳定性测试4/4。

最终安全JUnit SHA256：

`141366929192931288dedfa54781910de6a399a4ed93ad4674885071fa5aafaa`

上述结果属于25e01c8，不得直接归属本轮新SHA。

### 2.2 当前正式准入状态

- ENGINEERING_CI = PASS。
- GOVERNANCE_PUBLICATION = PASS。
- WORKTREE = CLEAN。
- B_STAGE = PASS。
- FALLBACK_CANDIDATE = PASS。
- OFFLINE_CHECKER = ACCEPTED。
- DATABASE_STATIC_REVIEW = PASS。
- FORMAL_IMAGE_POLICY = HOLD。
- EARLY_LEASE_BINDING = HOLD。
- FULL_COLLECT_VERIFIED = NO。
- READY_FOR_OWNER_AUTH = NO。
- PERFORMANCE_BASELINE = NOT_MEASURED。
- VALID_PERFORMANCE_SAMPLES = 0/9。

当前历史资源为10个停止容器、11个数据卷。

以上仅为历史参考，开工前必须重新核验。

## 三、开工前检查及执行范围

完整阅读：

- AGENTS.md。
- PROJECT_CHARTER.md。
- PROJECT_ROADMAP.md。
- PROJECT_STATUS.md。
- PROJECT_RULES.md。
- DECISION_LOG.md。
- docs/tasks/README.md。
- FACTOR-02性能基线合同。
- 上一阶段七份CP-D正式审查报告。
- RSS-COMPAT-01及B阶段实际证据。

上一阶段报告目录：

`docs/acceptance/BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_01/`

上一阶段原始证据目录：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_01\`

本轮先核对：

1. 本地HEAD、origin/master、GitHub master。
2. Git工作区及暂存区。
3. 原stash及backup ref。
4. 原B阶段174份证据清单。
5. 上一阶段54份证据清单。
6. 冻结业务源码。
7. 当前正式测量器源码。
8. 当前Docker及历史资源清单。

### 3.1 本轮允许修改的正式源码

针对已确认的缺陷，允许最小修改：

- scripts/factor02_measurement.py。
- scripts/factor02_supervisor.py。
- scripts/business_recalc_measure.py。
- scripts/factor02_cpd_admission.py中与新正式合同直接有关的兼容部分。
- 直接相关的FACTOR-02单元及集成测试。
- 必要的正式镜像策略及启动身份合同。
- 项目治理文档。

上述授权仅针对FACTOR-02测量与安全准入实现，不属于正式因子计算业务逻辑修改授权。

### 3.2 必须保持不变的范围

- backend正式业务计算源码。
- 因子公式及计算口径。
- config正式业务配置。
- migrations迁移源码。
- 历史业务基准SHA。
- 依赖版本。
- 原R6及历史实验合同。
- 原始历史manifest。
- RSS解析及采样语义。
- ResourceGuard全部资源阈值。
- 原有性能测量范围。
- 原CI安全及发布门禁。

如实际需要超出上述范围，停止并提供最小变更申请。

不得顺带开展业务性能优化。

## 四、第一阶段：正式执行链路RED证据复核

当前缺陷涉及：

`scripts/factor02_measurement.py::verify_lease`

`scripts/factor02_measurement.py::wait_for_supervisor`

`scripts/factor02_measurement.py::Evidence.watch_supervisor`

`scripts/factor02_measurement.py::owned_database`

`scripts/business_recalc_measure.py::main`

`scripts/factor02_supervisor.py::LiveObservation.inspected`

`scripts/factor02_supervisor.py::monitor_arm`

### 4.1 已确认的原始问题

现有verify_lease()能够精确检查：

- Run ID。
- ADMITTED状态。
- Lease新鲜度。
- 冻结业务SHA。

但仅检查以下身份格式：

- Harness SHA。
- App容器ID。
- PG容器ID。

未在最早Lease验证路径精确绑定：

- App镜像身份。
- PG镜像身份。
- 独立可信的预期执行身份。

上一阶段已经通过三个离线夹具证明：格式正确但实际错误的Harness、App、PG身份能够通过旧读取器。

复用：

`red-legacy-binding.json`

不得重新将该缺陷描述成未经验证的假设。

### 4.2 实际数据库连接顺序

当前正式入口调用顺序：

main()
→ configure()
→ wait_for_supervisor()
→ Evidence.watch_supervisor()
→ verified_test_url()
→ 首次实际数据库连接
→ Git及源码身份检查
→ owned_database()
→ 后续Harness精确比较。

当前问题不只是CREATE DATABASE之前有没有检查。

而是第一次verified_test_url()连接数据库之前，尚未完成全部可信执行身份绑定。

本轮必须建立实际入口级RED测试，证明旧实现对错误身份不能保证数据库连接次数为0。

不得只测试新增辅助检查器。

禁止使用真实数据库完成RED实验。

使用数据库连接、引擎构造、业务导入和执行入口的测试替身验证调用顺序。

历史结论保持：

- READER_BINDING_GAP = CONFIRMED。
- UNAUTHORIZED_RUNTIME_EXECUTION_OBSERVED = NO。
- HISTORICAL_FAILURE_ROOT_CAUSE = UNCONFIRMED。

不得将本缺陷直接归因于以前的实际Docker失败。

## 五、第二阶段：可信预期执行身份设计

这是本轮核心设计。

不能通过从待验证Lease中读取预期身份，再与Lease自身进行比较来实现校验。

必须建立独立于Lease的预期身份来源。

### 5.1 必需身份字段

至少包括：

- Wave ID。
- Run ID。
- Business SHA。
- Harness SHA。
- App完整容器ID。
- PG完整容器ID。
- App固定镜像ID。
- PG固定镜像ID。
- 本轮镜像策略身份。
- 本轮执行配置身份。

必要时绑定：

- 数据库控制实例marker。
- PostgreSQL system_identifier。
- 执行命令身份。
- 预期网络隔离身份。

不得在身份文件中保存数据库密码、连接字符串或其他凭据。

### 5.2 建议实现方式

优先复用现有启动器、只读挂载和安全配置机制。

如现有机制不足，可以采用以下最小方案：

1. 在宿主生成唯一的正式执行配置。
2. 使用明确的固定镜像、权限及运行参数创建App容器，但暂不启动。
3. 获取真实App、PG完整容器ID。
4. 使用宿主独立记录的身份生成执行身份文件。
5. 将身份文件通过专用只读挂载提供给App。
6. 监督器独立核对容器身份、挂载来源、文件内容及执行配置。
7. 启动App。
8. 正式App加载独立预期身份并等待Lease。
9. 监督器完成原有完整collect和ResourceGuard检查后，按原合同签发Lease。
10. App使用独立预期身份校验Lease。

这是设计方案，本轮不实际执行Docker create或start。

### 5.3 解决App容器ID的生成顺序

App完整容器ID只有创建后才能取得。

不得为了提前获得ID而：

- 使用容器名称代替完整ID。
- 使用截断ID代替完整ID。
- 使用从Lease中读取的ID作为可信预期。
- 给App挂载Docker socket。
- 给予App Docker宿主控制权限。
- 使用未核验的主机名推断完整容器身份。

如采用独立只读目录挂载方案：

- 容器创建前确定挂载目录。
- App创建后、启动前生成正式身份文件。
- 身份文件必须存在于只读挂载中。
- App不得通过其他可写挂载修改同一文件。
- 宿主监督器独立验证文件及挂载身份。
- 拒绝符号链接、路径逃逸及不符合合同的重解析点。
- 禁止身份文件被同一运行中的App覆盖。
- 缺失或不一致时Fail-Closed。

不要将只读挂载描述为能够防御任意恶意宿主管理员。

本轮目标是防止配置错配、跨运行身份替换、错误Lease及执行器自证身份，而不是重新设计整个宿主信任体系。

### 5.4 真实启动器接续

必须检查当前正式性能波次实际使用的外部启动器及资源创建脚本。

如原启动器位于仓库外：

- 保留原始版本。
- 生成最小适配副本。
- 保存差异、SHA256及使用说明。
- 不覆盖历史启动器。
- 将必要的非敏感启动合同写入正式仓库。
- 不允许后续真实波次临时拼接未经测试的命令。

必须验证App启动参数与监督器的正式命令校验规则一致。

避免出现App增加了身份参数或挂载，而监督器仍然要求旧配置的情况。

## 六、第三阶段：修复正式Lease读取器

本轮必须修复实际生产测量入口，而不是只修改factor02_cpd_admission.py。

### 6.1 首次Lease验证

正式FACTOR-02入口必须在第一次数据库连接之前完成：

- 独立预期身份读取。
- Harness实际Git身份核验。
- 冻结业务身份核验。
- 工作区安全检查。
- Lease Run ID精确比较。
- Wave身份精确比较。
- Harness SHA精确比较。
- App完整ID精确比较。
- PG完整ID精确比较。
- App镜像精确比较。
- PG镜像精确比较。
- 镜像运行策略身份核验。
- ADMITTED状态核验。
- Lease新鲜度核验。
- 硬截止时间核验。

任何失败必须保证：

- verified_test_url调用次数为0。
- DB连接次数为0。
- CREATE DATABASE次数为0。
- 业务模块导入或执行未越过原准入边界。
- Worker业务dispatch次数为0。
- 正式业务根任务为0。

### 6.2 全生命周期校验

检查并整改所有正式verify_lease()调用点。

包括：

1. 首次wait_for_supervisor()。
2. Evidence.watch_supervisor()初始化。
3. Watchdog每次续期读取。
4. owned_database()。
5. CREATE DATABASE前。
6. 业务根任务开始前。
7. 其他直接依赖Lease的实际执行路径。

不能只修复第一次读取，而让后续路径重新使用只校验格式的旧接口。

整个运行生命周期必须复用同一份可信预期身份。

不得因为Lease更新而自动替换预期身份。

### 6.3 硬截止时间

必须防止后续Lease续期：

- 延长原硬截止时间。
- 改变原运行身份。
- 替换App/PG容器身份。
- 改变原镜像。
- 改变Harness版本。
- 改变Wave或Run ID。

保留现有10秒新鲜度、10秒初始等待、Watchdog退出、任务取消及失败保留合同。

不得通过延长初始等待时间解决身份文件加载问题。

### 6.4 兼容性保护

原非FACTOR-02测量模式必须保持行为不变。

历史BIZ03、R6及其他测量路径不能因为本轮修改而被重新定义。

如果需要兼容旧的测试接口：

- 可以在离线测试层适配。
- 可以在明确非正式执行路径提供受限兼容。
- 正式FACTOR-02入口不得允许省略可信身份后自动退回旧弱校验。

不得保留一个可用于绕开正式身份绑定的默认参数。

## 七、第四阶段：正式镜像权威白名单

当前固定候选镜像：

APP：

`sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696`

PG17：

`sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536`

当前这两个ID属于已观测、已通过B阶段诊断的候选镜像。

不能因为候选镜像此前能够运行，就自动将其认定为已经完成权威正式批准。

### 7.1 复用历史构建证据

优先查找已有：

- R4离线软件包验证证据。
- R5镜像构建及身份记录。
- R6固定镜像使用记录。
- FACTOR-02历史镜像身份。
- 原构建工具链记录。
- 镜像依赖及版本清单。
- Python、psycopg、SQLAlchemy、pandas、numpy、alembic及pytest实际历史证据。
- PG17实际版本及启动证据。
- 现有镜像只读inspect信息。

必须区分：

- 本地不可变Image ID。
- Registry RepoDigest。
- 镜像构建来源。
- 镜像依赖实际版本。
- 历史构建记录是否能够绑定当前镜像。

不得把本地Image ID直接描述成已经核验的Registry manifest digest。

若历史证据不能证明某项依赖或构建来源，则记录NOT_VERIFIED。

不伪造证据。

### 7.2 App正式运行合同

根据现有正式监督器及历史验证，制定精确的App策略：

- 固定Image ID。
- Linux/amd64。
- UID/GID 10001:10001。
- 只读根文件系统。
- CapDrop ALL。
- no-new-privileges。
- 私有PID及cgroup。
- 2核、4GiB内存。
- 不增加Swap。
- 无宿主端口映射。
- 无Docker socket。
- 无真实.env。
- 共享当前独占PG网络命名空间。
- 工作目录/workspace。
- 现有明确的Python模块启动命令。
- 专用只读源码挂载。
- 专用只读执行身份文件或目录。
- 受限证据写入路径。
- 必要临时目录及权限。

当前App镜像默认User、Entrypoint、Healthcheck存在缺省。

必须明确区分：

- 镜像默认配置。
- 容器启动时的实际覆盖配置。

不得因为镜像默认User缺失，就允许实际容器以root运行。

不得因为默认Healthcheck缺失就虚构健康检查通过。

应定义实际执行者、进程存活、资源采集及Lease保护等就绪要求。

### 7.3 PG17正式运行合同

保持原B阶段及正式波次要求：

- 固定PG17 Image ID。
- Linux/amd64。
- 2核、3GiB内存。
- 不增加Swap。
- 独占数据卷。
- Network=none。
- 无宿主端口映射。
- shared_buffers=512MiB。
- work_mem=4MiB。
- max_connections=20。
- autovacuum开启。
- 真实PG17物理身份检查。
- marker及system_identifier精确检查。
- 控制数据库白名单。
- 独立合成数据库用途。

PG镜像允许使用经审查的官方入口初始化行为。

但不得仅凭容器处于Running状态认定PG已经可以安全使用。

必须保留真实PG就绪及物理实例核验。

### 7.4 正式白名单的权威性

白名单必须独立于运行调用方的普通配置。

禁止：

- 从当前Docker inspect结果自动生成批准白名单。
- 配置中填写任意镜像ID即可通过。
- 从待验证Lease反向生成允许镜像。
- 允许通配符、latest或可变标签。
- 将候选镜像身份自动升级成已批准状态。
- 提供隐藏的环境变量开关绕过白名单。

建议形成一个小型、版本受控的正式策略文件或常量，复用现有正式监督器。

允许Codex实现候选策略及正式校验路径，并使用明确的离线测试策略验证。

最终正式策略批准必须等待ChatGPT审阅和负责人授权。

没有正式批准时，实际业务启动路径继续HOLD。

### 7.5 白名单实际集成

不能只让离线检查器知道白名单。

必须明确：

- 正式启动器如何消费策略。
- 正式监督器如何核验策略。
- 正式App如何核验策略身份。
- 预期身份和Lease如何绑定相同镜像策略。
- 镜像替换如何被拒绝。
- 运行时配置不符合策略如何被拒绝。

原则上在创建正式资源之前检查策略，在签发Lease前重新检查实际容器。

本轮不实际签发Lease。

## 八、第五阶段：正式collect及数据库准入顺序核对

上一阶段新检查器只是离线比较器。

本轮不得将其扩展成另一套正式运行框架。

必须复用：

- LiveObservation.collect()。
- ResourceGuard。
- 原正式监督器。
- 原正式数据库所有权控制。
- 原正式执行者。
- 原任务取消及终态检查。

### 8.1 避免循环准入

必须区分三个检查阶段。

第一阶段：启动前静态准入。

包括：

- 已批准镜像策略。
- Git和正式源码身份。
- 新鲜资源预检。
- 独立备用物理卷。
- 执行身份及资源所有权。
- 授权和预算。

第二阶段：初始运行准入。

包括：

- 已创建的独立App、PG及数据卷。
- PG控制实例身份。
- 正式完整collect。
- ResourceGuard首次检查。
- 正式ADMITTED Lease。

第三阶段：业务数据库创建后的验证。

包括：

- 本轮独立业务数据库。
- OID及Owner。
- marker及system_identifier。
- Alembic current/heads。
- 专用合成数据。
- 业务根任务及输出。

不得要求正式业务数据库OID、迁移结果必须在第一次ADMITTED Lease之前已经存在。

原业务数据库是通过安全准入后才创建的。

不得为满足错误的检查顺序而提前创建业务数据库或绕开原Lease。

### 8.2 数据库保护

当前迁移链静态结果：

- 58个revision。
- 唯一head：0058_data_publication。

保持原正式迁移身份合同。

首次数据库连接前完成Lease及执行身份校验。

连接后仍然保留：

- PG17真实版本校验。
- loopback限制。
- marker及system_identifier。
- 独占实例和数据卷。
- 数据库命名限制。
- Owner及OID检查。
- 迁移current及heads。
- 失败保留与原有清理门禁。

不得连接云端stock_db或生产数据库。

## 九、第六阶段：D盘独立备用物理卷接续

上一阶段已经验证：

- S盘和C盘属于同一物理NVMe磁盘。
- D盘属于另一独立SATA物理磁盘。
- D盘核验时可用空间为2112909459456 bytes。
- 实际65-byte写入及读回成功。
- 原测试文件已按精确身份删除。

本轮不重新开展物理磁盘专项诊断。

需要形成正式备用卷接续配置。

建议后续正式波次使用：

主证据：

`S:\work\project\ssh_stock.codex_tmp\<NEW_WAVE_ID>\`

独立备用证据：

`D:\ssh_stock_factor02_fallback\<NEW_WAVE_ID>\`

上述D盘路径为待批准运行方案，不是本轮自动写入授权。

本轮仅允许：

- 只读重新检查物理磁盘映射。
- 核对空间门槛。
- 核对正式监督器备用卷配置方式。
- 完成启动配置和离线回归。
- 记录后续实际目录创建所需授权。

保持：

- 主证据空间至少8GiB。
- 独立备用卷空间至少1GiB。
- VHDX空间门槛不变。
- 真实物理磁盘独立性。
- 运行期间身份保持。
- 原失败证据持久化规则。

不允许把D盘变成默认主证据存储。

不允许因备用卷不可用而自动降级到C盘。

## 十、第七阶段：新增及回归测试

本轮测试必须针对实际正式源码，而不是仅测试离线辅助检查器。

### 10.1 首次数据库连接前拒绝测试

分别覆盖：

1. 缺失独立预期身份。
2. 身份文件格式错误。
3. 身份文件路径非法。
4. 身份文件可疑链接或挂载配置。
5. Run ID不一致。
6. Wave ID不一致。
7. Business SHA不一致。
8. Harness SHA不一致。
9. 实际Git HEAD不一致。
10. App完整ID不一致。
11. PG完整ID不一致。
12. App镜像不一致。
13. PG镜像不一致。
14. 镜像策略身份不一致。
15. Lease缺失。
16. Lease REVOKED。
17. Lease过期。
18. Lease未来时间。
19. Lease硬截止时间无效。
20. 缺少正式镜像批准。

每个相关负例必须证明：

- 首次实际DB连接调用次数为0。
- CREATE DATABASE调用次数为0。
- 正式业务执行调用次数为0。
- 不产生正式业务根任务。

### 10.2 防止后续Lease身份替换

覆盖初次Lease通过，但续期时出现：

- Harness变化。
- App ID变化。
- PG ID变化。
- 镜像变化。
- Run或Wave变化。
- 镜像策略变化。
- 硬截止时间被延长。
- Lease撤销。
- Lease停止更新。

必须验证原Watchdog拒绝、取消及有限退出行为仍然成立。

不接受只记录警告后继续执行。

### 10.3 镜像策略及启动器测试

覆盖：

- 无正式白名单。
- 未授权Image ID。
- 正确镜像但运行用户错误。
- 正确镜像但启动命令错误。
- 工作目录错误。
- 挂载可写性错误。
- Docker socket挂载。
- 网络隔离错误。
- 额外资源或Swap。
- 伪造策略摘要。
- 启动器与监督器命令合同不一致。
- 身份文件在App创建后、启动前正确生成的离线顺序。
- 容器实际ID与独立身份记录不一致。

### 10.4 准入阶段顺序

证明：

- 静态条件不满足时不能启动资源。
- 初始collect失败时不能签发Lease。
- 正式Lease未通过时不能连接数据库。
- 正式业务数据库不需要在Lease之前预先存在。
- 实际迁移失败时不能执行业务根任务。
- 不会出现准入条件循环依赖。

### 10.5 保留原工程回归

必须保留：

- FACTOR-02原239项离线测试。
- CP-D原32项检查器测试。
- 原FACTOR-02 PG17 instrumentation测试。
- Worker原40项测试。
- PG17稳定性原4项测试。
- R6及历史合同测试。
- 原RSS解析及采样测试。
- ResourceGuard资源预算测试。
- 原取消及异常退出测试。

允许因正式接口变化对测试夹具进行最小适配。

但不得删除、弱化原有安全断言。

### 10.6 RED/GREEN要求

必须取得正式入口级RED/GREEN证据。

至少证明：

旧正式实现对三个格式正确但错误的身份不能完成精确绑定。

新正式实现对相同输入全部拒绝，并且在首次DB连接前停止。

新增检查器的通过结果不能替代正式实现的GREEN证据。

本轮所有ADMITTED样本仅作为明确隔离的离线测试夹具。

不得写入实际运行Lease路径，不得交给真实监督器或业务执行器。

## 十一、执行环境及资源限制

本轮属于源码整改及离线测试任务。

禁止新增本地Docker资源。

禁止：

- Docker create/run/start。
- Docker pull/build/commit/tag。
- 新建PG数据库或数据卷。
- 启动历史容器。
- 调用正式业务执行器。
- 签发真实ADMITTED Lease。
- 执行正式collect。
- 安装Windows宿主软件。
- 修改Docker或WSL配置。
- 运行Windows宿主pytest或Ruff。
- 删除历史容器、卷、镜像及证据。

允许：

- Git。
- Docker只读查询。
- Python标准库辅助检查。
- 明确属于标准库的离线unittest。
- GitHub Actions既有正式工程测试。

所有本地辅助操作不得改变历史仓库缓存。

保持：

PYTHONDONTWRITEBYTECODE=1。

Python文件及JSON读取显式使用UTF-8。

不得在异常输出中打印真实凭据、原始SQL、原始Docker inspect或签名工件URL。

证据统一保存至：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_FIX_01\`

S盘不可用时停止。

不自动切换C盘或D盘。

## 十二、源码身份及历史冻结合同管理

当前三份正式源码SHA256：

factor02_measurement.py：

`c3c0e620825c8cdd0e0ab822687f89b6be65044e97166adf05eb2d60b61319e2`

factor02_supervisor.py：

`298df42f93556eb60b725974598728e02196f9cd8c3a1b6e6749d7d57a1ba645`

business_recalc_measure.py：

`bc09e383722c7a9b3b3909c711964468153774fb54bcefeb24b0498aa3a36fa7`

本轮允许因已确认的正式准入缺陷修改上述源码。

因此必须：

1. 保留修改前全部源码身份。
2. 记录修改后新的SHA256。
3. 记录实际最小Diff。
4. 确认冻结业务源码仍与4f78d020一致。
5. 确认RSS正式函数及资源阈值未改变。
6. 确认历史证据仍绑定原旧SHA。
7. 如当前离线检查器引用旧源码pin，仅通过新版本合同完成明确接续。
8. 保留历史合同对旧实现的验证能力。

不得批量替换历史manifest中的SHA。

不得为消除历史身份测试失败，直接删除旧pin或放宽所有版本身份要求。

新旧正式测量器必须具有清楚的版本边界。

## 十三、Git及完整CI验收

优先将必要源码、测试和治理更新集中在一个有实际价值的提交中。

减少无意义文档补交导致的重复全量CI。

正常提交并推送master。

不得强推。

所有新SHA必须实际通过：

- Main CI。
- A4-1。
- A4-2。
- Publication V1.3。

核对：

- 全量pytest。
- 正式Lease入口测试。
- 镜像策略测试。
- FACTOR-02回归。
- Worker回归。
- PG17回归。
- Ruff。
- Compose构建。
- 数据库迁移。
- 原子发布。
- 前端及浏览器。
- 最终工程聚合门禁。

不允许：

- 自动重跑失败CI。
- 修改CI工作流来隐藏失败。
- 删除测试。
- 增加skip或xfail掩盖问题。
- 降低覆盖率要求。
- 将未执行的实验Job描述为PASS。

任一必需CI失败，保存实际证据并停止。

不得顺带开始另一个CI稳定性专项。

## 十四、治理文档及接续计划

新增正式任务：

`docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-01.md`

更新：

- PROJECT_STATUS.md。
- DECISION_LOG.md。
- docs/tasks/README.md。
- docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md。

保留此前七份CP-D审查报告的历史状态。

新增或追加必要的准入整改结论。

确保从仓库直接取得：

- 当前唯一主任务。
- 最新正式源码SHA。
- 已修复的实际身份绑定缺陷。
- 候选镜像政策。
- 正式镜像批准状态。
- 独立备用物理卷状态。
- 尚未完成的真实运行条件。
- 下一阶段正式波次接续方案。

同时准备下一阶段原8小时正式测量波次执行清单。

保持原计划：

| 阶段 | 股票数 | 请求交易日 | Raw行数 | 次数 |
|---|---:|---:|---:|---:|
| Smoke | 10 | 23 | 6650 | 3 |
| Small | 50 | 23 | 33250 | 3 |
| Medium | 150 | 64 | 105900 | 3 |

不改变原数据规模、预热区间、业务参数及输出验证。

正式波次仍须新授权：

- 新独立Wave ID。
- 一个新PG17。
- 最多九个串行App。
- 每轮独立Run ID。
- 原8小时总体上限。
- 原各规模独立时间及资源预算。
- 原失败封闭和证据保留规则。

本轮仅准备执行清单，不创建波次，不消费旧授权。

## 十五、最终交付物

要求集中形成以下可审阅成果，不额外开发通用平台：

1. 正式Lease身份绑定修改及完整Diff。
2. 正式镜像运行策略及来源证据。
3. 启动器最小适配方案。
4. 首次数据库连接前RED/GREEN证据。
5. Lease全生命周期安全测试。
6. 正式collect与数据库创建顺序证明。
7. D盘备用卷接续方案。
8. 新SHA完整CI结果。
9. 冻结业务及历史证据保全记录。
10. 下一正式性能波次执行清单。

最终回执：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_CPD_FINAL_ADMISSION_FIX_01\receipt\EXECUTION_RECEIPT.md`

## 十六、最终回执字段

### Git及工程

- BASE_SHA。
- FINAL_SHA。
- MODIFIED_FILES。
- FROZEN_BUSINESS_UNCHANGED。
- RSS_SEMANTICS_UNCHANGED。
- RESOURCE_THRESHOLDS_UNCHANGED。
- HISTORICAL_PINS_PRESERVED。
- MAIN_CI。
- A4_1_CI。
- A4_2_CI。
- PUBLICATION_CI。
- FULL_PYTEST。
- COVERAGE。
- FINAL_AGGREGATE_GATE。
- WORKTREE。
- LOCAL_REMOTE_SYNC。

### 正式Lease整改

- LEGACY_BINDING_GAP。
- TRUSTED_IDENTITY_SOURCE。
- APP_ID_BOOTSTRAP。
- PRE_DB_IDENTITY_VALIDATION。
- HARNESS_BINDING。
- APP_BINDING。
- PG_BINDING。
- IMAGE_BINDING。
- LEASE_RENEWAL_BINDING。
- HARD_DEADLINE_PROTECTED。
- RED_RESULT。
- GREEN_RESULT。
- INVALID_IDENTITY_DB_CONNECTION_CALLS。
- INVALID_IDENTITY_BUSINESS_ENTRY_CALLS。

### 镜像策略

- IMAGE_PROVENANCE。
- APP_IMAGE_POLICY。
- PG_IMAGE_POLICY。
- LAUNCH_CONFIGURATION_POLICY。
- AUTHORITATIVE_ALLOWLIST_IMPLEMENTED。
- POLICY_INTEGRATED_IN_LAUNCHER。
- POLICY_INTEGRATED_IN_SUPERVISOR。
- POLICY_BOUND_TO_EXECUTOR。
- OWNER_POLICY_APPROVAL。
- REMAINING_IMAGE_EVIDENCE_GAPS。

### 正式准入及资源

- ADMISSION_SEQUENCE_VALID。
- CIRCULAR_ADMISSION_DEPENDENCY。
- FALLBACK_CANDIDATE。
- FALLBACK_RUNTIME_CONFIG。
- FULL_COLLECT_VERIFIED。
- REAL_ADMITTED_LEASE_ISSUED。
- LIVE_EXECUTOR_VERIFIED。
- BUSINESS_ROOT_RUNS。
- VALID_PERFORMANCE_SAMPLES。
- NEW_DOCKER_RESOURCES。
- ORIGINAL_RESOURCES_PRESERVED。
- ORIGINAL_EVIDENCE_PRESERVED。
- HOST_CONFIGURATION_CHANGED。
- SECURITY_OUTPUT_DEVIATIONS。

### 最终判断

- OVERALL_RESULT。
- EARLY_LEASE_BINDING。
- FORMAL_IMAGE_POLICY。
- READY_FOR_OWNER_AUTH。
- FORMAL_PERFORMANCE_ADMISSION。
- REMAINING_BLOCKERS。
- NEXT_TASK。

不能确认的字段填写UNCONFIRMED。

未实际运行的字段填写NOT_MEASURED。

不得用离线测试结果冒充真实运行结果。

## 十七、最终验收分级

### A. REVIEW_READY

满足：

- 正式Lease入口缺陷已修复。
- 首次DB连接前全部身份精确绑定。
- 全生命周期绑定完成。
- 正式镜像策略及接续路径完成。
- 镜像来源证据充分或明确列出待批准边界。
- 启动器与监督器配置合同一致。
- 资源及安全阈值保持。
- 原冻结业务保持。
- 全部必需CI成功。
- 项目治理完成。

记录：

EARLY_LEASE_BINDING=PASS_OFFLINE

IMAGE_POLICY_IMPLEMENTATION=PASS_OFFLINE

OWNER_POLICY_APPROVAL=PENDING_REVIEW

FULL_COLLECT_VERIFIED=NO

FORMAL_PERFORMANCE_ADMISSION=HOLD

等待ChatGPT独立审阅及负责人授权。

### B. HOLD

任何实际入口整改、镜像来源、身份来源、启动器或CI仍不满足合同：

- 保留已通过结果。
- 列出具体缺口。
- 不新增通用辅助检查器。
- 不重复B阶段。
- 不擅自启动正式资源。

### C. 执行边界失败

发现未经授权的运行、资源创建、历史证据变更或安全保护失效：

EXECUTION_BOUNDARY_FAIL

保留实际证据，停止。

## 十八、全局停止条件

本轮结束时必须保持：

- S3/S4 = BLOCKED。
- W05 = HOLD_REAL_EXECUTION。
- C2 = NOT_ADMITTED。
- R1 V4 execution_authorized = false。
- PERFORMANCE_OPEN。
- PERFORMANCE_BASELINE = NOT_MEASURED。
- BUSINESS_ROOT_RUNS = 0。
- VALID_PERFORMANCE_SAMPLES = 0/9。
- FACTOR-03 = NOT_STARTED。

本轮不启动真实业务测量，不签发实际ADMITTED Lease，不创建新的Docker资源。

完成源码整改、离线回归、正式策略准备、工程CI及治理归档后停止，提交ChatGPT独立审阅。

本轮最终目标是消除已确认的正式准入实现缺陷，为下一次授权后的真实业务性能波次做好准备。

不再扩大任务范围，不再重复已验收工作。