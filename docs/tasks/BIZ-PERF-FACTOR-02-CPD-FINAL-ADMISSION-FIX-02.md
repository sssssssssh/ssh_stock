# BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-02
# CI回归修复、正式执行器补齐及性能波次启动准备任务书

## 一、任务目标

接续CPD-FINAL-ADMISSION-FIX-01独立审阅结论：

PARTIAL_WITH_CI_HOLD。

本轮集中完成以下四项任务：

1. 修复本次Main CI中两个已定位的监督器回归测试失败。
2. 补齐正式业务根任务创建前的最后一次Lease身份校验。
3. 实现正式FACTOR-02性能波次最小宿主启动器，完成从资源预检到安全退出的完整离线编排验证。
4. 完成固定镜像来源核验及正式镜像运行策略批准准备。

所有整改集中完成、集中提交、统一进行完整工程CI。

禁止再次将上述内容拆分为多个通用工具开发项目。

最终目标是为下一轮直接执行CP-D至CP-H正式性能波次做好准备。

本轮仍然属于开发及离线验收阶段，不授权启动真实性能实验。

## 二、当前工程基线

项目：ssh_stock

仓库：sssssssssh/ssh_stock

本地目录：

`${REPOSITORY_ROOT}`

分支：master

执行模型：GPT-6.1-sol / High，禁止使用ASTRA。

当前正式SHA：

`6a31756d1509767272011e5bc2ae2580fdfda563`

上一通过完整CI的SHA：

`25e01c806f591f2e84bb5b96a39466128b6724ab`

冻结业务SHA：

`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`

### 2.1 当前CI结果

| 工作流 | Run ID | Attempt | 结果 |
|---|---:|---:|---|
| Main CI | 47362915554 | 1 | FAILURE |
| A4-1 | 47362915570 | 1 | SUCCESS |
| A4-2 | 47362915564 | 1 | SUCCESS |
| Publication V1.3 | 47362915568 | 1 | SUCCESS |

完整pytest：

- 8837 passed。
- 2 failed。
- 0 errors。
- 1原有skipped。
- 覆盖率90.04%。
- 新正式运行合同22/22。
- CP-D离线检查器32/32。
- FACTOR-02原离线测试237/239。
- Worker测试40/40。
- PG17稳定性测试4/4。

安全JUnit SHA256：

`d3c26c8d93d2cfa8a21c43a92f078c6cfadd0a8add7e50f9bedac00a671efdb8`

### 2.2 当前正式准入状态

- EARLY_LEASE_BINDING = PASS_OFFLINE_WITH_GAP。
- FORMAL_IMAGE_POLICY = HOLD。
- FORMAL_LAUNCHER = PARTIAL。
- ENGINEERING_CI = HOLD。
- FULL_COLLECT_VERIFIED = NO。
- READY_FOR_OWNER_AUTH = NO。
- PERFORMANCE_BASELINE = NOT_MEASURED。
- VALID_PERFORMANCE_SAMPLES = 0/9。
- FACTOR-03 = NOT_STARTED。

## 三、开工前检查

完整阅读：

- AGENTS.md。
- PROJECT_CHARTER.md。
- PROJECT_STATUS.md。
- PROJECT_ROADMAP.md。
- PROJECT_RULES.md。
- DECISION_LOG.md。
- docs/tasks/README.md。
- FACTOR-02正式性能基线合同。
- CPD-FINAL-ADMISSION-FIX-01任务书及执行回执。
- factor02_measurement_sources_v2.json。

上一轮原始证据目录：

`${PREVIOUS_TASK_EVIDENCE_ROOT}/`

重点读取：

- receipt/EXECUTION_RECEIPT.md。
- receipt/EXECUTION_RECEIPT.json。
- receipt/SHA256_MANIFEST.json。
- FINAL_DIFF.patch。
- ci/verified-failure-evidence.json。
- ci/verified-results.json。
- red-entry.json。
- green-entry-exact-inputs.json。
- launcher-retrieval-status.json。
- images-safe.json。
- protected-ast.json。

重新核对：

1. 本地HEAD、origin/master、GitHub master一致。
2. 工作区及暂存区干净。
3. 上一轮39份证据清单的实际SHA256。
4. B阶段174份证据及CP-D上一阶段54份证据。
5. 历史失败波次及原stash、backup ref。
6. 冻结业务源码。
7. 当前正式测量器身份。
8. 当前Docker历史资源清单。

历史资源参考：10个停止容器、11个数据卷。

以实际查询为准。

发现未授权差异时，停止相关修改，不得擅自清理、覆盖或重置。

## 四、任务A：修复两个CI失败测试

### 4.1 已确认失败节点

文件：

`tests/unit/test_factor02_measurement_offline.py`

失败节点一：

`test_later_docker_failures_survive_secondary_cleanup_failure`

实际CI异常：KeyError。

失败节点二：

`test_exit_verification_cleanup_failure_preserves_both_docker_diagnostics`

实际CI异常：AssertionError。

### 4.2 ChatGPT独立审阅发现

新版监督器在首次资源检查通过后执行：

```python
lease = dict(observer.execution_expected.values(), state="ADMITTED")
```

但上述两个旧测试仍使用没有execution_expected字段的SimpleNamespace模拟对象。

结果是初始准入阶段提前失败，未到达两个测试真正需要验证的后续Docker失败诊断及清理失败路径。

ChatGPT已使用实际正式监督器完成独立内存模拟：

| 场景 | observe_loop调用次数 |
|---|---:|
| 原夹具 | 0 |
| 补充execution_expected及有效硬截止后 | 1 |

上述结果确认了共同触发机制。

但ChatGPT没有执行完整原pytest测试，因此Codex仍须对原失败节点完成正式RED/GREEN回归，确认精确失败位置及是否存在其他问题。

### 4.3 修复要求

优先只修改两个失败测试及其直接相关夹具。

构造符合新版合同的真实TrustedIdentity离线夹具：

- Wave ID。
- Run ID。
- Business SHA。
- Harness SHA。
- App完整ID。
- PG完整ID。
- App及PG固定镜像身份。
- policy_sha256。
- execution_config_sha256。
- marker。
- system_identifier。
- 有效hard_deadline_epoch。

夹具中的时间必须符合当前模拟时钟和原共享预算。

不得仅补一个空对象使测试进入后续路径。

必须保留原测试的全部断言，包括：

- 两次Docker失败诊断均被保留。
- 原失败先于清理失败。
- 原错误信息不被第二个错误覆盖。
- 正确Docker操作分类。
- 正确目标容器角色。
- 正确返回码及stderr SHA256。
- 输出脱敏。
- Lease先撤销。
- 波次正确封闭。
- 失败资源保留。
- 不允许重新进入失败波次。

不得修改正式监督器以兼容缺失可信身份的旧夹具。

不得删除身份校验。

不得添加生产路径的宽松默认值。

### 4.4 RED/GREEN验证

要求：

- 原失败用例修复前能够复现对应失败。
- 修复后两个原失败用例全部通过。
- 实际执行observe_loop。
- 实际进入目标Docker失败分支。
- 实际进入目标清理失败分支。
- 原有断言完整保留。

如果修复后仍存在失败，基于真实错误继续最小整改。

不得只调整最终断言值以迎合当前错误输出。

## 五、任务B：补齐正式业务根任务前Lease校验

### 5.1 已有整改保留

上一轮已经实现：

- 独立可信身份文件。
- 首次数据库连接前精确身份验证。
- 实际Git HEAD核验。
- 冻结业务SHA核验。
- Wave及Run身份绑定。
- App、PG及镜像身份绑定。
- Watchdog续期身份绑定。
- 固定硬截止时间。

这些设计继续保留，不推翻重做。

### 5.2 本次发现的剩余缺口

文件：

`scripts/business_recalc_measure.py`

上一轮代码在合成数据预检之后调用verify_lease，但距离实际create_recalculation_job仍有其他代码路径。

因此不能只依赖此前一次校验及后台Watchdog来保证根任务创建时Lease仍有效。

需要在实际根任务创建及业务调度的关键边界补齐直接校验。

### 5.3 最小整改要求

在FACTOR-02模式下：

1. 进入正式根任务执行阶段之前，重新调用正式verify_lease。
2. 在打开根任务相关数据库会话、创建根任务之前，确保同一可信身份仍然有效。
3. 审查任务领取和dispatch边界；必要时补充最小直接校验。
4. 所有校验继续使用args.execution_expected。
5. 不从最新Lease重新生成预期身份。
6. 不修改原业务计算代码。
7. 不放宽原事务、取消及失败保留机制。

如果根任务已创建、但Lease在后续dispatch之前失效，必须进入原有安全失败、取消或保留路径。

不能留下未记录、未经监督的根任务。

不得声称单次读取能够消除任意并发竞争窗口，应明确现有同步校验与持续监督的保护范围。

### 5.4 负例测试

至少覆盖：

- 最初Lease有效，根任务前已撤销。
- 最初Lease有效，根任务前已过期。
- 最初Lease有效，Harness被替换。
- App或PG身份被替换。
- 镜像及策略身份被替换。
- hard_deadline_epoch被延长。
- 根任务前Lease文件消失。
- 已创建根任务但尚未dispatch时Lease失效。

验证：

- 根任务前失效时create_recalculation_job调用次数为0。
- dispatch前失效时正式业务dispatch调用次数为0。
- 已产生的数据库状态按原合同处理。
- 不产生虚假成功或性能样本。
- 不修改历史Lease。

新增测试必须覆盖真实正式入口或其实际调用边界。

不能只测试独立辅助检查器。

## 六、任务C：完成正式性能波次启动器

这是本轮最重要的剩余开发内容。

上一轮已经实现：

`scripts/factor02_runtime_contract.py`

其中包含：

- 固定候选镜像策略。
- app_create_arguments()。
- identity_from_config()。
- finalize_created_identity()。
- seal_created_identity()。
- verify_runtime()。
- executor_identity()。

但这些函数只是正式启动链路中的部分组件。

原完整外部启动器未找到，因此不能继续依赖一个路径未知、内容未知的历史脚本。

### 6.1 本轮开发原则

允许实现一个小型、版本受控的FACTOR-02专用宿主启动器。

建议路径：

`scripts/factor02_wave_launcher.py`

最终命名以仓库现有组织方式为准。

如果现有仓库中已经存在满足要求的正式启动器，则优先最小适配，不重复开发。

启动器只负责本轮确定的正式性能波次。

禁止扩展成：

- 通用Docker管理平台。
- 通用任务编排系统。
- 新的性能测量框架。
- 新的资源监督器。
- 新的授权管理平台。
- 新的证据数据库。

必须复用原正式监督器和ResourceGuard。

### 6.2 正式启动顺序

完整流程必须能够实现：

```text
读取已批准的执行合同
→ Git及源码身份核验
→ 镜像策略核验
→ 新鲜宿主资源预检
→ 独立物理备用卷核验
→ 检查一次性波次授权
→ 建立新Wave及绝对截止时间
→ 创建独占PG卷
→ 创建并启动独立PG17
→ PG物理身份及控制库就绪核验
→ 创建未启动App
→ 获取App完整容器ID
→ 生成独立可信身份
→ 封存只读identity.json
→ 再次核验实际容器及运行配置
→ 启动App及正式监督器
→ 完整collect及ResourceGuard检查
→ 正式Lease准入
→ 正式业务执行
→ 监督、取消及退出核验
→ 结果和安全清理门禁
→ 当前arm完成后进入下一arm
→ 全部arm完成后封闭Wave
```

本轮只进行代码实现和离线编排测试。

禁止实际运行以上流程。

### 6.3 新波次权限及预算

正式运行模式必须在任何资源创建之前验证：

- 明确的负责人运行授权。
- 已批准的镜像策略。
- 当前正式Harness SHA。
- 冻结业务SHA。
- 一次性新Wave ID。
- 当前执行范围。
- 固定资源预算。
- 独立主证据及备用证据目录。
- 新鲜资源准入证据。

本轮没有新的实际性能波次授权。

因此正式启动器在真实执行模式下必须继续拒绝启动。

禁止利用CLI布尔参数、环境变量或调用方自行填写的普通配置作为唯一授权依据。

应采用项目已有授权机制和独立身份记录，不新增复杂权限体系。

### 6.4 PG17创建及初始化合同

必须补齐完整PG17启动参数及安全配置。

使用固定PG17镜像：

`sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536`

保持：

- 2核。
- 3GiB内存。
- 不增加Swap。
- Network=none。
- 无宿主端口映射。
- 独占数据卷。
- 不使用历史数据卷。
- shared_buffers=512MiB。
- work_mem=4MiB。
- max_connections=20。
- autovacuum开启。
- PG17物理身份。
- UUID marker。
- system_identifier。
- 专用控制数据库factor02_control_test。
- 原正式数据库白名单。

明确PG初始化、专用角色、必要凭据注入及就绪探测。

凭据只能用于本轮独立合成数据库。

禁止连接真实stock_db。

禁止将连接字符串和密码写入证据、Git或公开日志。

必须检查PG实际命令、入口、挂载及所有权，而不是只生成一个固定镜像启动命令。

### 6.5 App启动合同

使用固定App镜像：

`sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696`

继续复用已有app_create_arguments和可信身份封存函数。

保持：

- UID/GID 10001:10001。
- 2核、4GiB内存。
- 只读根文件系统。
- CapDrop ALL。
- no-new-privileges。
- 私有PID及cgroup。
- 无Docker socket。
- 无真实.env。
- 无宿主端口。
- 不增加Swap。
- /workspace只读源码。
- 专用只读identity目录。
- 受限证据写入目录。
- 有界tmpfs。
- 共享当前独占PG网络命名空间。

必须补齐并检查正式业务运行所需的：

- PYTHONPATH。
- Git实际身份读取权限。
- UID10001证据目录写权限。
- 测试数据库连接配置。
- PG marker。
- PG system_identifier。
- 合成数据模式。
- 六项原FACTOR-02参数开关。
- 正式启动命令及源码绑定。

不得改变正式业务参数。

Windows Docker Desktop的宿主路径与Docker inspect中的实际Source表示可能不同。

必须明确并测试宿主路径规范化、实际挂载身份比较和可写别名拒绝逻辑。

不得仅凭模拟Linux路径成功，就宣称Windows实际挂载兼容已经验证。

### 6.6 App ID生成顺序

继续使用上一轮确定的顺序：

create → 获得完整ID → 封存身份 → inspect → start。

禁止：

- 用容器名代替完整ID。
- 先启动App再生成可信身份。
- 让App修改身份文件。
- 从Lease反向读取预期身份。
- 挂载Docker socket获取身份。
- 通过放宽身份校验解决启动顺序问题。

### 6.7 连续九轮的Lease生命周期

必须特别核查上一轮Lease对下一轮的影响。

当前正式监督器使用lease.json，App的wait_for_supervisor在文件存在时会立即验证。

若上一arm保留REVOKED Lease，下一arm可能在取得新Lease之前读到旧文件并提前失败。

这是当前源码显示的潜在接续风险，尚未经过真实多arm运行确认。

本轮必须通过完整离线编排测试检查：

- 每轮独立Run ID。
- 上一轮Lease撤销及历史证据保留。
- 下一轮Lease不会被上一轮身份污染。
- 下一轮不会接受上一个Run的Lease。
- 不覆盖、删除历史失败证据。
- 不重开已封闭波次。
- 不以延长10秒等待作为规避方式。

如确有冲突，采用最小明确的逐arm Lease生命周期或独立路径适配方案，同时保持原Wave级证据和资源监督合同。

不得为了接续下一轮而直接忽略REVOKED或错误Run ID。

### 6.8 首次准入时序

上一轮诊断采样实际耗时：

- 首次4.171秒。
- 第二轮3.672秒。
- 第三轮3.625秒。

但正式业务App尚未实际运行。

启动器必须核对：

- App实际启动时间。
- 正式监督器启动顺序。
- 初始Lease等待10秒。
- 单Docker命令5秒上限。
- 完整采样共享10秒截止。
- 每轮固定硬截止时间。
- PG物理身份核验时间。

特别检查新身份读取及Git验证是否计入合理时序。

禁止重置原预算、自动重试App或延长原Lease等待合同。

若正式时序仍不能得到实际保证，明确留给新波次CP-D首轮真实验收。

离线测试不能冒充真实性能运行通过。

## 七、任务D：正式镜像策略及来源核验

当前候选镜像已经在B阶段完成真实诊断。

本轮不重新构建、下载或替换镜像。

### 7.1 优先核查现有证据

检查：

- R4原离线安装证据。
- R5镜像构建及身份记录。
- R6固定镜像记录。
- FACTOR-02历史镜像使用记录。
- B阶段镜像实际身份。
- 原依赖清单及版本证据。
- 本地Image ID。
- 可取得的本地RepoDigest。
- 镜像架构、配置及镜像历史的安全摘要。

只允许必要的只读Docker查询。

不得启动新容器获取依赖版本。

不得把本地RepoDigest记录描述为已经独立验证远端Registry manifest。

### 7.2 必须区分三种结果

第一类：已经实际验证。

例如固定镜像ID、Linux/amd64、历史B阶段真实运行表现。

第二类：历史证据可以可信绑定。

例如能够通过原构建记录、固定镜像身份和软件包清单证明的依赖来源。

第三类：无法恢复或独立验证。

例如缺失的完整构建链、远端manifest证据或无法绑定到当前镜像的依赖记录。

不能为得到PASS而推测第三类证据。

### 7.3 最终候选策略

在现有factor02_runtime_contract.py基础上完成正式候选策略。

重点补齐：

- 精确固定Image ID。
- 实际运行用户。
- App及PG完整启动配置。
- 必要环境配置及安全注入方式。
- 挂载和网络。
- PG就绪合同。
- 无Healthcheck时的实际替代就绪证明。
- 资源限制。
- 策略身份摘要。
- 运行授权适用范围。
- 镜像来源证据限制。

必须检查策略中的所有强制条件是否真正被启动器或正式监督器验证。

不能只在策略字典中声明某个条件，但实际执行路径完全不检查。

### 7.4 正式批准边界

当前：

```python
APPROVED_POLICY_SHA256 = None
```

继续保持。

Codex无权自动将候选策略升级为正式批准。

禁止：

- 在CI或正式运行模式下自动批准当前镜像。
- 增加隐藏环境变量绕过。
- 通过普通运行配置替换权威批准摘要。
- 依据当前inspect结果自动生成批准策略。

允许测试在隔离mock环境中显式模拟批准，但不得影响真实运行模式。

完成后输出：

- 最终候选策略SHA256。
- 两个固定镜像ID。
- 真实可核验来源。
- 无法核验的来源缺口。
- 明确的使用限制。
- 建议批准范围。

建议批准范围仅限：

FACTOR-02隔离Docker PG17合成数据性能基线实验。

不授予生产、真实数据、其他镜像或其他项目使用权限。

如果镜像完整来源仍无法恢复，应形成明确的负责人风险决策申请，而不是继续无限制开发来源检查工具。

## 八、D盘独立备用卷正式接续

此前已经验证：

- C/S属于同一物理NVMe磁盘。
- D属于另一独立SATA物理磁盘。
- D盘核验时可用空间约1.92TiB。
- 原65-byte写入读回通过。

本轮正式启动器需要消费已经验证的独立备用卷方案。

建议后续正式路径：

主证据：

`${APPROVED_PRIMARY_PARENT}/<NEW_WAVE_ID>/`

备用证据：

`${APPROVED_FALLBACK_PARENT}/<NEW_WAVE_ID>/`

本轮不创建实际D盘Wave目录。

正式执行前必须重新核验：

- 两个目录实际物理磁盘身份。
- VHDX实际所在磁盘。
- 备用卷物理独立性。
- 主证据空间至少8GiB。
- 备用证据空间至少1GiB。
- 真实可写性。
- 实际运行目录所有权。
- 原备用持久化路径能够接续。

运行期间保留原身份变化和磁盘空间保护。

禁止以不同盘符直接替代物理独立性证明。

禁止自动回退C盘。

## 九、正式九轮性能波次合同

本轮启动器只针对已有FACTOR-02基线合同开发。

不得修改规模或预算。

### 9.1 执行规模

| 阶段 | 股票数 | 请求交易日 | Raw行数 | 次数 |
|---|---:|---:|---:|---:|
| CP-E Smoke | 10 | 23 | 6650 | 3 |
| CP-F Small | 50 | 23 | 33250 | 3 |
| CP-G Medium | 150 | 64 | 105900 | 3 |

保持：

- 250个交易日预热。
- 原430自然日支撑范围。
- 原13/13/15计算块合同。
- 原合成数据生成方式。
- 原冻结常量价格审计规则。
- evaluate_signals=false。
- 原六项参数开关。
- 原输出验证及原子发布规则。

### 9.2 时间及资源预算

| 项目 | Smoke | Small | Medium |
|---|---:|---:|---:|
| 单业务根任务时限 | 900秒 | 1800秒 | 3600秒 |
| 单arm时限 | 1800秒 | 2700秒 | 4500秒 |
| 数据库增长上限 | 512MiB | 1GiB | 2GiB |
| VHDX增长上限 | 1GiB | 2GiB | 4GiB |
| 启动磁盘空间 | 20GiB | 30GiB | 40GiB |
| 运行磁盘空间 | 10GiB | 15GiB | 20GiB |

总体：

- Wave最大8小时。
- 一个新独占PG17。
- 一个新PG数据卷。
- 最多九个串行App。
- 同时最多两个运行容器。
- 不新增镜像。
- 不新增网络。
- VHDX波次增长上限8GiB。
- 原证据容量上限256MiB。
- App RSS小于2.75GiB。
- 原App连续内存高水位规则。
- 原PG内存限制。
- 原宿主启动及运行内存门槛。
- 原90秒Heartbeat合同。
- 原330秒取消及强制停止上限。

以原正式源码及已批准性能合同为最终权威。

不得因为编排实现方便而复制一套宽松阈值。

### 9.3 逐轮准入

Smoke第1轮完成CP-D真实完整准入。

每轮成功后必须核实：

- 正式业务根任务真实执行。
- 输出结果有效。
- 原子发布成功。
- 终态可信。
- 资源监督完整。
- App正常退出。
- 数据库清理满足原精确所有权门禁。
- 当前arm最终状态COMPLETE。
- 当前arm的专用业务数据库已确认不存在。

只有前一轮满足正式合同，才允许下一轮。

任何实际失败：

- 停止正常后续工作。
- 撤销Lease。
- 封闭Wave。
- 按原监督规则安全停止本轮授权资源。
- 保留失败数据库、容器和证据。
- 不重置时间。
- 不创建替代App。
- 不补轮。

不得通过删除失败样本获取九轮完整结果。

### 9.4 成功与失败清理边界

保持原cleanup_permitted及正式所有权验证合同。

原正式合同允许在完整终态、数据库身份、发布结果及独立退出证据均成立时，对本轮新建且精确拥有的业务数据库执行批准的清理。

不得：

- 删除生产数据库。
- 删除历史数据库。
- 使用DROP FORCE。
- 对未知结果重复DROP。
- Docker prune。
- 删除历史容器和卷。
- 清理未确认归属的资源。

本轮仅实现和测试上述逻辑，不实际执行资源创建或数据库清理。

## 十、启动器离线测试要求

必须针对实际新启动器完成完整测试，而不是只输出流程说明。

### 10.1 正常编排测试

通过隔离模拟证明：

- 无授权不能创建资源。
- 未批准镜像不能创建资源。
- D0失败不能创建资源。
- 只创建一个PG和一个数据卷。
- 每轮创建一个独立App。
- create后才能得到App ID。
- identity封存先于start。
- 正式监督器和App使用相同命令合同。
- 初始完整collect先于Lease准入。
- Lease准入先于App数据库访问。
- 前一arm成功先于下一arm。
- 九轮顺序正确。
- Wave总体时钟不重置。
- 不产生第十个App。

所有测试资源均为离线模拟对象。

不得创建实际Docker资源。

### 10.2 失败路径测试

至少覆盖：

1. 授权缺失。
2. 授权绑定SHA不一致。
3. 镜像策略未批准。
4. 镜像身份不一致。
5. 备用卷不独立。
6. 宿主资源不足。
7. PG启动失败。
8. PG就绪失败。
9. PG marker或system_identifier错误。
10. App创建返回未知结果。
11. App ID不一致。
12. 身份文件封存失败。
13. 只读挂载不符合要求。
14. App启动失败。
15. 初始完整collect失败。
16. Lease缺失、过期或身份不一致。
17. 上一轮REVOKED Lease影响下一轮。
18. 业务执行失败。
19. 原子发布失败。
20. 容器退出异常。
21. 数据库清理所有权不足。
22. 证据写入失败。
23. Wave剩余预算不足。
24. 中途取消。
25. 连接中断后禁止自动恢复已失败波次。

所有负例必须验证原Fail-Closed原则。

不得在异常后自动创建替代资源。

### 10.3 模拟与真实证据区分

最终报告必须明确：

LAUNCHER_IMPLEMENTATION = PASS_OFFLINE

LAUNCHER_RUNTIME_VERIFIED = NO

FULL_COLLECT_VERIFIED = NO

REAL_ADMITTED_LEASE_ISSUED = NO

不能因为mock执行了九轮，就将实际有效性能样本写成9/9。

## 十一、允许修改范围

允许修改：

- scripts/factor02_runtime_contract.py。
- scripts/factor02_measurement.py。
- scripts/factor02_supervisor.py。
- scripts/business_recalc_measure.py。
- 必要的FACTOR-02专用启动器。
- 直接相关单元及集成测试。
- 当前版本测量器身份合同。
- 项目治理文档。

factor02_cpd_admission.py只允许必要的版本身份接续，不扩展其通用能力。

必须保持：

- backend业务源码。
- config正式业务配置。
- migrations。
- 因子公式。
- 数据口径。
- 依赖版本。
- 原RSS语义。
- ResourceGuard全部阈值。
- 历史R6及其他冻结合同。
- 历史manifest。
- 原CI安全及发布门禁。

当前v2源码合同是6a31756d的历史身份记录。

本轮若正式源码发生变化，应通过明确的新版本身份合同接续，保留v1/v2历史验证能力。

禁止批量覆盖旧pin或历史manifest。

## 十二、执行环境及证据管理

本轮不创建本地Docker资源。

允许：

- Git。
- Docker只读查询。
- Python标准库辅助检查。
- 标准库离线unittest。
- GitHub Actions既有正式测试环境。

禁止：

- Windows宿主pytest。
- Windows宿主Ruff。
- 宿主依赖安装。
- 修改Docker或WSL配置。
- Docker create/run/start。
- Docker pull/build/tag/commit。
- 创建真实PG数据库。
- 签发真实ADMITTED Lease。
- 执行正式collect。
- 启动真实性能实验。

实际pytest回归由现有GitHub Actions承担。

必要的本地标准库RED/GREEN探针必须明确标注为离线模拟，不冒充完整pytest验收。

保持：

`PYTHONDONTWRITEBYTECODE=1`

所有JSON及文本读取显式UTF-8。

证据目录：

`${TASK_EVIDENCE_ROOT}/`

S盘不可用时停止。

不自动切换C盘或D盘。

禁止输出：

- 原始数据库密码。
- 完整连接字符串。
- 完整Docker inspect。
- 原始SQL绑定值。
- CI签名下载URL。
- 完整环境变量。
- 可识别的敏感配置。

保留所有历史证据及原缓存状态。

## 十三、完整工程测试及Git提交

本轮尽量形成一次集中、有效的代码提交。

提交前完成：

1. 正式源码Diff检查。
2. 两个原失败测试的夹具及断言保全检查。
3. 根任务前Lease新增回归。
4. 启动器正常及失败路径测试。
5. 镜像策略测试。
6. 原运行合同22项回归。
7. 原CP-D检查器32项回归。
8. 原FACTOR-02测试保留。
9. 冻结业务源码检查。
10. RSS及ResourceGuard保护检查。
11. 新旧源码身份合同检查。
12. 敏感信息扫描。
13. git diff --check。

不在Windows宿主违规运行第三方测试工具。

正常提交并推送master。

不得强推。

新正式SHA必须验证：

- Main CI。
- A4-1。
- A4-2。
- Publication V1.3。

必须全部绑定同一个新SHA。

Main CI必须实际通过：

- 全量pytest。
- 两个原失败测试。
- 新启动器测试。
- Lease实际入口测试。
- 原FACTOR-02回归。
- Worker回归。
- PG17回归。
- Ruff。
- Compose构建。
- Alembic current及heads。
- Worker及原子发布。
- 前端及浏览器。
- 最终工程聚合门禁。

不得将SKIPPED实验Job记录成PASS。

不得自动重跑失败CI。

不得删除测试、增加不合理skip或降低覆盖率。

若出现新CI失败：

- 记录真实失败节点及安全错误证据。
- 保留当前实际提交。
- 不启动正式资源。
- 不在本轮自动扩大任务范围。
- 提交独立审阅。

## 十四、治理文档更新

新增：

`docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-02.md`

更新：

- PROJECT_STATUS.md。
- DECISION_LOG.md。
- docs/tasks/README.md。
- docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md。

保留FIX-01的原历史CI失败记录。

记录：

- 两个回归失败的精确原因。
- 对应修复及RED/GREEN。
- 根任务前Lease新增保护。
- 正式启动器路径。
- 启动器使用方法。
- 镜像候选策略及摘要。
- 正式镜像批准状态。
- 正式波次执行清单。
- D盘备用卷接续方案。
- 实际剩余阻塞。

不要将旧CI通过结果归属新SHA。

不要为追填当前提交自己的SHA和CI结果形成无意义的文档提交循环。

最终CI及工件可以通过对应执行回执明确绑定。

## 十五、下一轮真实执行申请

本轮完成后，必须准备一份简明、可以直接审阅的正式运行申请。

建议下一任务：

`BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01`

申请应包括：

- 当前正式Harness SHA。
- 冻结业务SHA。
- 候选策略SHA256。
- 两个固定镜像ID。
- 镜像来源证据及剩余限制。
- 正式启动器源码身份。
- 正式启动命令。
- 新Wave一次性授权范围。
- 一个独立PG17。
- 一个独占数据卷。
- 最多九个串行App。
- 原8小时总体预算。
- S盘主证据路径。
- D盘独立备用路径。
- Smoke、Small、Medium各三轮。
- CP-D失败即停止。
- CP-E至CP-G逐轮门禁。
- CP-H TOP5瓶颈分析。
- 不进入FACTOR-03。
- 不连接真实生产数据库。

正式策略批准仍需负责人明确确认。

若需要将APPROVED_POLICY_SHA256写入正式源码，必须形成受控版本变更，并通过新身份对应的工程验收后才能执行。

不得因为本轮启动器开发完成，就直接消费历史已经封闭的波次授权。

## 十六、最终交付物

集中交付：

1. 本轮完整源码及测试Diff。
2. 两个原CI失败节点的RED/GREEN报告。
3. 根任务前Lease实际入口测试报告。
4. 正式启动器源码。
5. 正式启动器使用及编排说明。
6. 完整正常和失败路径测试报告。
7. 镜像候选策略及来源证据摘要。
8. 新旧测量器源码身份合同。
9. 独立备用卷接续方案。
10. 新SHA完整CI结果。
11. 历史证据及冻结业务保护证明。
12. 下一轮正式波次运行申请。

最终回执保存至：

`${TASK_EVIDENCE_ROOT}/receipt/EXECUTION_RECEIPT.md`

同时生成机器可读JSON和SHA256证据清单。

## 十七、最终回执字段

### A. Git及CI

- BASE_SHA。
- FINAL_SHA。
- MODIFIED_FILES。
- FROZEN_BUSINESS_UNCHANGED。
- RSS_SEMANTICS_UNCHANGED。
- RESOURCE_THRESHOLDS_UNCHANGED。
- HISTORICAL_PINS_PRESERVED。
- ORIGINAL_FAILED_TESTS。
- ROOT_CAUSE。
- RED_RESULT。
- GREEN_RESULT。
- MAIN_CI。
- A4_1_CI。
- A4_2_CI。
- PUBLICATION_CI。
- FULL_PYTEST。
- COVERAGE。
- FINAL_AGGREGATE_GATE。
- WORKTREE。
- LOCAL_REMOTE_SYNC。

### B. 正式Lease

- PRE_DB_IDENTITY_VALIDATION。
- PRE_ROOT_LEASE_VALIDATION。
- PRE_DISPATCH_LEASE_VALIDATION。
- LEASE_RENEWAL_BINDING。
- HARD_DEADLINE_PROTECTED。
- INVALID_LEASE_ROOT_CALLS。
- INVALID_LEASE_DISPATCH_CALLS。
- PREVIOUS_ARM_LEASE_ISOLATION。
- FAILURE_CLOSURE_PRESERVED。

### C. 正式启动器

- LAUNCHER_PATH。
- LAUNCHER_SOURCE_SHA256。
- LAUNCHER_IMPLEMENTATION。
- PG_CONFIGURATION。
- APP_CONFIGURATION。
- TRUSTED_IDENTITY_BOOTSTRAP。
- WINDOWS_MOUNT_CONTRACT。
- AUTHORIZATION_GATE。
- RESOURCE_PREFLIGHT_GATE。
- WAVE_DEADLINE。
- NINE_ARM_ORDER。
- FAILURE_STOP_POLICY。
- SAFE_EXIT_POLICY。
- LAUNCHER_RUNTIME_VERIFIED。

### D. 镜像策略

- APP_IMAGE_ID。
- PG_IMAGE_ID。
- CANDIDATE_POLICY_SHA256。
- IMAGE_PROVENANCE_VERIFIED。
- IMAGE_PROVENANCE_GAPS。
- LAUNCH_POLICY_COMPLETE。
- POLICY_INTEGRATION。
- OWNER_POLICY_APPROVAL。
- POLICY_ACTIVATION_REQUIRED。

### E. 正式性能准入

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
- READY_FOR_OWNER_AUTH。
- REMAINING_BLOCKERS。
- NEXT_TASK。

不能确认的结果填写UNCONFIRMED。

未实际运行的结果填写NOT_MEASURED。

## 十八、最终验收分级

### A. REVIEW_READY

必须满足：

- 两个历史CI失败节点通过。
- 原安全诊断断言完整保留。
- 根任务前Lease保护完整。
- 正式启动器已实现。
- 九轮编排及失败路径离线测试通过。
- 正式镜像策略完整。
- 镜像来源限制已明确披露。
- 正式授权门禁默认关闭。
- 新SHA四条CI全部通过。
- 原冻结业务及历史证据保持。
- 下一轮正式波次申请已准备。

记录：

```text
CI_HOLD = RELEASED
EARLY_LEASE_BINDING = PASS_OFFLINE
FORMAL_LAUNCHER = PASS_OFFLINE
IMAGE_POLICY_IMPLEMENTATION = PASS_OFFLINE
OWNER_POLICY_APPROVAL = PENDING
FORMAL_PERFORMANCE_ADMISSION = HOLD
```

交ChatGPT独立审阅并申请负责人运行授权。

### B. PARTIAL_WITH_HOLD

若镜像来源、启动器、正式合同或CI仍不满足要求：

- 明确列出实际缺口。
- 保留已有通过结果。
- 不自动增加新的专项工具。
- 不启动真实性能实验。

### C. EXECUTION_BOUNDARY_FAIL

发生未经授权的资源创建、真实业务运行、历史证据修改或安全边界失效时，立即停止并保留实际证据。

## 十九、最终停止条件

本轮结束时必须保持：

- S3/S4 = BLOCKED。
- W05 = HOLD_REAL_EXECUTION。
- C2 = NOT_ADMITTED。
- R1 V4 execution_authorized=false。
- PERFORMANCE_OPEN。
- PERFORMANCE_BASELINE = NOT_MEASURED。
- BUSINESS_ROOT_RUNS = 0。
- VALID_PERFORMANCE_SAMPLES = 0/9。
- FACTOR-03 = NOT_STARTED。

本轮不执行正式业务计算。

本轮不启动8小时性能波次。

本轮不签发真实ADMITTED Lease。

本轮不创建实际Docker资源。

完成源码整改、正式启动器、离线测试、完整CI及治理归档后停止，提交ChatGPT独立审阅。

本任务最终目标是形成真正可执行、可监督、可停止的正式性能波次启动方案，而不是继续增加独立检查器或重复诊断任务。

在后续明确批准正式策略和运行授权后，直接接续CP-D至CP-H。