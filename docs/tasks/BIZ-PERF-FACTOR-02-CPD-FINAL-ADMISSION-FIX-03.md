# BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-03
# 正式启动器最终安全整改及完整CI验收任务书

## 一、任务目标

接续CPD-FINAL-ADMISSION-FIX-02独立审阅结论：

PARTIAL_WITH_HOLD。

本轮仅完成以下四项整改：

1. 修复两处Ruff E501行宽错误。
2. 修复正式启动器失败退出时丢失硬截止时间的问题，并统一单arm绝对时间预算。
3. 修复最终证据持久化返回UNCONFIRMED时，启动器仍返回COMPLETE的问题。
4. 修复正式授权未精确绑定主证据、备用证据及私有身份目录的问题。

完成上述整改后，集中提交一次，执行完整工程CI，提交ChatGPT独立审阅。

本轮不重新开发启动器，不开发新的准入检查器，不重新进行RSS、Worker、PG17或Docker专项诊断。

本轮不启动真实业务性能实验。

## 二、当前工程基线

项目：ssh_stock

仓库：sssssssssh/ssh_stock

本地目录：

`${REPOSITORY_ROOT}`

分支：master。

执行模型：GPT-6.1-sol / High，禁止使用ASTRA。

当前正式SHA：

`2a19d9567b1a06e9232a2d849c586e65ad80100c`

父提交：

`6a31756d1509767272011e5bc2ae2580fdfda563`

最近一次完整工程CI通过的SHA：

`25e01c806f591f2e84bb5b96a39466128b6724ab`

冻结业务SHA：

`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`

### 2.1 最新工程结果

| 工作流 | Run ID | Attempt | 结果 |
|---|---:|---:|---|
| Main CI | 47383960680 | 1 | FAILURE |
| A4-1 | 47383960682 | 1 | FAILURE |
| A4-2 | 47383960731 | 1 | FAILURE |
| Publication V1.3 | 47383960877 | 1 | FAILURE |

完整pytest：

- 8858 passed。
- 0 failed。
- 0 errors。
- 1原有skipped。
- 覆盖率90.04%。
- 耗时2796.16秒。

原始安全JUnit SHA256：

`963b8fb0c903afe3cac89d4a5f01139dccdb9f19c14c0f83e1bd4e1e1254dc6a`

专项测试：

| 测试范围 | 结果 |
|---|---:|
| 原FACTOR-02测量离线测试 | 239/239 |
| 正式运行合同 | 22/22 |
| CP-D准入检查器 | 32/32 |
| 新增启动器及根任务边界 | 19/19 |
| Worker测试 | 40/40 |
| PG17稳定性测试 | 4/4 |
| 上一轮两个历史失败测试 | 2/2 |

四条CI失败均由新增运行合同测试夹具的两处Ruff E501引起。

Main CI后续Compose、原子发布、前端及浏览器等检查未执行，不能沿用旧SHA结果。

### 2.2 当前正式准入状态

- EARLY_LEASE_BINDING = PASS_OFFLINE。
- ROOT_LEASE_PROTECTION = PASS_OFFLINE。
- ORIGINAL_FAILED_TESTS = PASS。
- LAUNCHER_IMPLEMENTATION = PARTIAL。
- FAILURE_EXIT_DEADLINE = FAIL。
- FINAL_RECEIPT_STATUS = FAIL。
- AUTHORIZED_PATH_BINDING = FAIL。
- ENGINEERING_CI = HOLD。
- IMAGE_POLICY_APPROVAL = PENDING。
- FORMAL_PERFORMANCE_ADMISSION = HOLD。
- PERFORMANCE_BASELINE = NOT_MEASURED。
- VALID_PERFORMANCE_SAMPLES = 0/9。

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
- FIX-02任务书及执行回执。
- factor02_measurement_sources_v3.json。

上一轮原始证据目录：

`${FIX02_EVIDENCE_ROOT}/`

重点读取：

- receipt/EXECUTION_RECEIPT.md。
- receipt/EXECUTION_RECEIPT.json。
- receipt/SHA256_MANIFEST.json。
- FINAL_DIFF.patch。
- ci/ruff-failure.json。
- ci/verified-results.json。
- ci/auxiliary-results.json。
- policy-summary.json。
- LIVE_BASELINE_APPLICATION.md。
- source-identities-v3.json。
- final-protection.json。

ChatGPT已独立核验FIX-02全部37份证据文件SHA256，全部匹配。

重新检查：

1. 本地HEAD、origin/master、GitHub master一致。
2. 工作区及暂存区状态。
3. 冻结业务源码与原身份。
4. 原v1/v2/v3源码合同。
5. 历史失败波次封闭状态。
6. 原stash及backup ref。
7. 原Docker容器及数据卷。
8. 原pytest缓存及历史证据保全。

历史Docker参考状态为10个停止容器、11个数据卷。

以实际查询为准。

如存在未授权改动，不得自行清理、覆盖或重置。

## 四、任务A：修复Ruff E501

### 4.1 已确认错误

文件：

`tests/unit/test_factor02_runtime_contract.py`

| 行号 | 实际长度 | 限制 |
|---|---:|---:|
| 218 | 113 | 100 |
| 225 | 104 | 100 |

涉及测试夹具中的App环境列表及PG Config构造。

### 4.2 修改要求

只进行必要的表达式拆行、括号调整及缩进整理。

必须保持：

- 测试输入不变。
- 测试语义不变。
- 测试断言不变。
- 模拟环境不变。
- 原22项运行合同测试保持。

禁止：

- 增加noqa。
- 修改Ruff规则。
- 放宽100列限制。
- 删除测试。
- 添加不必要的skip或xfail。
- 修改CI工作流来隐藏错误。

本轮新增或修改的所有Python文件都必须完成提交前格式检查，不能只检查上述两行。

由于宿主禁止运行第三方Ruff，可使用Python标准库进行行宽及语法预检，实际完整Ruff由GitHub Actions完成。

必要时通过AST比较证明这两处修复不改变测试语义。

## 五、任务B：修复失败退出及绝对截止时间

优先级：P1。

### 5.1 已确认缺陷

文件：

`scripts/factor02_wave_launcher.py`

当前Launcher.run()在异常发生后，先在内部finally中执行：

```python
supervisor.DOCKER_DEADLINE.reset(token)
```

随后才进入外层except执行安全退出。

因此失败退出阶段可能已经失去原Wave绝对截止时间。

ChatGPT独立使用真实Launcher源码进行内存模拟：

| 检查项目 | 实际结果 |
|---|---|
| Wave开始时刻 | 1000 |
| 原Wave绝对截止时刻 | 29800 |
| 模拟PG启动失败 | 已触发 |
| 进入Host.stop时DOCKER_DEADLINE | None |

结论：

FAILURE_EXIT_DEADLINE_GAP = CONFIRMED。

这不是已发生真实8小时超时的证据，而是正式执行路径存在可复现的预算保护缺口。

### 5.2 修改要求

原Wave硬截止时间必须覆盖：

- PG卷创建。
- PG创建。
- PG启动。
- PG就绪。
- App创建。
- 身份封存。
- App启动。
- 完整collect。
- 业务执行。
- Lease撤销。
- 任务取消。
- 容器停止。
- 数据库清理及确认。
- 最终证据持久化。

失败处理不得因为ContextVar恢复而获得新的独立完整预算。

所有资源操作继续使用原绝对截止时间。

推荐采用现有DOCKER_DEADLINE机制，在整个已启动Wave生命周期，包括异常处理及退出结束后，再恢复原上下文。

也可以采用等价的最小结构调整，但必须通过测试证明实际语义。

### 5.3 安全退出预算

有效退出截止时间不得晚于：

- 原Wave绝对截止时间。
- 当前arm适用的绝对截止时间。
- 原取消及停止预算允许的截止时间。

正常工作必须预留原合同要求的安全退出时间。

不能先耗尽全部预算，再重新追加330秒执行退出。

在预算已经耗尽但资源仍未确认停止的极端情况下：

- 不继续正常计算。
- 尝试在原授权边界内执行仍允许的安全保护。
- 不擅自延长预算。
- 不虚构安全退出成功。
- 明确记录EXIT_UNCONFIRMED或资源时限失败。
- 保留实际资源及证据，要求人工接管。

不能仅为了维持时间统计而将仍在运行的资源标记为已安全退出。

### 5.4 单arm绝对截止时间统一

检查以下代码之间的时间关系：

- Launcher.run()。
- Host.arm_preflight()。
- Host.create()。
- Host.bind()。
- Host.start()。
- Host.monitor()。
- supervisor.monitor()。
- supervisor.monitor_arm()。
- ResourceGuard。
- observe_loop()。
- LiveObservation.cleanup()。

上一轮启动器在App创建前计算hard_deadline_epoch，但监督器进入monitor时又根据当前时间和duration计算截止时间。

本轮必须消除不同阶段对同一个arm重新开始计时的问题。

每个arm必须拥有一份唯一的：

- arm_started_monotonic。
- arm_deadline_monotonic。
- hard_deadline_epoch。

由宿主在该arm开始时确定，并在后续所有执行阶段复用。

应保证创建、封存、启动、监督、计算及退出均计入该arm预算。

严禁通过重新进入monitor获得额外1800/2700/4500秒。

原限制不变：

| 规模 | 根任务时限 | arm时限 |
|---|---:|---:|
| Smoke | 900秒 | 1800秒 |
| Small | 1800秒 | 2700秒 |
| Medium | 3600秒 | 4500秒 |

Wave总体上限仍为8小时。

原10秒Lease等待、10秒采样共享截止及5秒单Docker采样命令上限不变。

### 5.5 测试要求

必须针对实际Launcher及监督器调用边界完成RED/GREEN。

至少覆盖：

1. PG创建失败。
2. PG启动失败。
3. PG就绪失败。
4. App创建失败。
5. 身份封存失败。
6. App启动失败。
7. monitor失败。
8. Lease撤销失败。
9. 安全退出失败。
10. Wave接近硬截止。
11. arm接近硬截止。
12. 创建阶段已消耗部分arm时间。
13. 清理阶段预算不足。
14. 最终正常退出接近Wave截止。
15. 宿主时钟异常。

验证：

- 失败退出时原截止时间仍存在。
- 新截止时间不会晚于原批准时间。
- 单arm时间不被重置。
- 资源操作不会获得额外完整预算。
- 不自动重试。
- 不创建替代资源。
- 无法确认退出时不会返回成功。

使用可控模拟时钟和标准库Mock。

不得实际创建Docker资源来验证本轮问题。

## 六、任务C：修复最终证据状态误判

优先级：P1。

### 6.1 已确认缺陷

文件：

`scripts/factor02_wave_launcher.py`

当前正常完成路径存在：

```python
host.persist("wave.complete.json", completion)
return dict(status="COMPLETE", arms=results)
```

然而现有supervisor.persist_result()在主证据写入失败时，可能写入备用证据并返回：

```python
{
    "status": "UNCONFIRMED",
    "primary_output_failed": True
}
```

Launcher未检查返回结果，直接报告COMPLETE。

ChatGPT独立使用真实Launcher进行九轮纯内存编排模拟：

- 九轮模拟执行完成。
- 最终persist返回UNCONFIRMED。
- Launcher最终仍返回COMPLETE。

结论：

FINAL_RECEIPT_FALSE_SUCCESS = CONFIRMED。

### 6.2 修改要求

最终Wave COMPLETE必须同时满足：

- 九轮均为有效COMPLETE。
- 每轮正式监督器结果完整。
- 每轮结果验证通过。
- 每轮成功清理符合原合同。
- 最终App及PG退出已确认。
- 主证据完整持久化。
- 最终状态记录成功。
- 最终回执与实际持久化状态一致。

对于host.persist()返回值，必须进行明确校验。

如果最终主证据写入失败，即使备用卷记录成功，仍按原persist_result合同保留UNCONFIRMED，不得自动升级为COMPLETE。

禁止：

- 忽略持久化返回状态。
- 将备用失败回执重写为成功。
- 删除已存在的结果文件后重试。
- 在主证据失败后制造新的成功记录。
- 重跑已经执行的arm。
- 虚构资源或数据库清理结果。

### 6.3 失败封闭要求

如果九轮都已经成功，但最终Wave证据持久化失败：

- 保留已实际完成的九轮记录。
- Wave整体状态保持UNCONFIRMED。
- 不将九轮实际结果伪造为0。
- 不将Wave整体标记为COMPLETE。
- 不重新启动波次。
- 不重复删除已经确认清理的数据库。
- 不重复停止已经完成安全退出的资源。
- 保存备用失败回执及必要状态说明。

应同时检查失败回执及wave.blocked.json的持久化确认逻辑。

不得把“调用了persist”直接等同于“确认写入成功”。

### 6.4 测试要求

至少覆盖：

| 场景 | 预期 |
|---|---|
| 主证据持久化成功 | COMPLETE |
| 主证据失败、备用证据成功 | UNCONFIRMED |
| 主备证据全部失败 | UNCONFIRMED |
| persist返回异常状态 | 拒绝成功 |
| persist返回不符合合同的数据 | 拒绝成功 |
| 最终安全退出失败 | 拒绝成功 |
| 第九轮结果读取失败 | 拒绝成功 |

必须断言：

- CLI退出码与最终状态一致。
- 不产生虚假成功回执。
- 历史证据完整保留。
- 已完成arm不被重复执行。
- 不重复执行安全退出或数据库清理。

取得实际Launcher的RED/GREEN证据。

## 七、任务D：正式授权路径精确绑定

优先级：P1。

### 7.1 已确认缺陷

文件：

`scripts/factor02_wave_launcher.py`

函数：

`authorize(record)`

当前正式授权能够校验：

- Wave ID。
- 镜像策略。
- 冻结业务SHA。
- Harness SHA格式。
- 资源预算。
- 资源数量。
- 授权有效期。
- 路径形式及部分路径重叠。

但没有独立批准记录精确约束主证据、备用证据及私有身份目录。

ChatGPT模拟合法Wave和候选策略批准后，传入未经批准的C盘主证据路径。

实际结果：

UNAPPROVED_C_DRIVE_PATH_ACCEPTED = TRUE。

当前真实批准开关仍关闭，因此没有实际发生未经授权的C盘写入。

### 7.2 正式目录合同

下一轮正式性能波次原则上使用：

主证据：

`${REPOSITORY_PARENT}/ssh_stock.codex_tmp/<NEW_WAVE_ID>\`

备用证据：

`D:\ssh_stock_factor02_fallback\<NEW_WAVE_ID>\`

私有身份及合成凭据目录：

`${REPOSITORY_PARENT}/ssh_stock.codex_tmp/factor02_private\<NEW_WAVE_ID>\`

正式源码：

`${REPOSITORY_ROOT}`

Docker VHDX：

以实际只读发现并经过负责人批准的完整路径为准。

上述路径仍属于待正式批准方案。

本轮不创建实际Wave目录，不创建实际D盘目录。

### 7.3 可信授权范围设计

正式执行必须存在独立于调用方普通配置的批准范围。

至少精确绑定：

- Wave ID。
- 镜像策略SHA256。
- 冻结业务SHA。
- 正式Harness身份。
- 主证据规范化完整路径。
- 备用证据规范化完整路径。
- 私有身份目录规范化完整路径。
- 正式源码完整路径。
- VHDX实际身份及批准路径。
- Wave预算。
- 容器数量。
- 数据卷数量。
- 实验范围。
- 授权有效期。

不能仅批准Wave ID，再允许普通配置自由指定路径。

不能从待校验record自身生成预期授权范围，再与record自己比较。

建议优先使用现有版本受控的独立批准范围机制，在当前APPROVED_WAVE_ID基础上完成必要的精确范围绑定。

如果新增授权摘要，需要避免形成以下循环：

将最终提交SHA写入该提交自身，导致永远无法产生匹配的SHA。

可以采用：

- 版本受控的批准范围。
- 独立的部署身份及授权记录。
- 已批准提交的外部绑定证据。

由现有项目治理机制明确关联。

不得为了避免SHA循环而弱化正式实际HEAD校验。

不要引入新的大型权限管理系统。

### 7.4 路径及磁盘保护

所有实际写入之前必须确认：

- 路径与独立批准范围精确一致。
- 主证据位于批准S盘位置。
- 备用证据位于批准D盘位置。
- 私有目录位于批准S盘位置。
- 主证据、备用证据、私有目录、源码目录互不重叠。
- 不存在通过符号链接、junction或重解析点逃逸的情况。
- 主证据及VHDX与备用证据物理磁盘确实独立。
- 不将不同盘符直接等同于物理磁盘独立。
- 不自动回退C盘。
- 不自动创建未经批准的父目录。

必须区分授权路径核验与实际运行前的新鲜物理磁盘及可写性验证。

两者不能相互替代。

保持原主证据至少8GiB、备用证据至少1GiB以及各规模VHDX空间门槛。

### 7.5 负例测试

至少覆盖：

1. 主证据改为C盘。
2. 主证据改为S盘其他未授权目录。
3. 备用证据改为S盘。
4. 备用证据改为D盘其他未授权目录。
5. 私有身份目录改为C盘。
6. 私有目录与源码重叠。
7. 私有目录与公开证据目录重叠。
8. 源码路径被替换。
9. VHDX路径被替换。
10. 路径存在父目录跳转。
11. 路径存在可疑重解析点。
12. 仅Wave ID匹配但批准范围不匹配。
13. 授权范围摘要被替换。
14. 过期授权。
15. 同一个已消费Wave重新执行。
16. 物理磁盘身份变化。

所有不合法输入必须在首次未授权写入或资源创建前拒绝。

实际运行仍保持默认禁止。

## 八、保持已通过的Lease及业务边界

上一轮已经通过的正式Lease整改不得重新设计。

必须保留：

- 首次数据库连接前精确身份验证。
- 独立只读执行身份。
- 根任务会话打开前校验。
- create_recalculation_job前校验。
- claim_next_job前校验。
- execute_claimed_job前校验。
- 创建任务后Lease失效的取消及失败保留。
- Watchdog全生命周期身份绑定。
- 每轮独立lease-1.json至lease-9.json。
- 原Lease撤销及过期保护。
- 原数据库所有权及清理合同。

本轮如因时间预算传递需要最小调整相关接口，只允许必要的参数接续。

禁止修改因子计算业务算法。

禁止为了修复启动器而放宽Lease、ResourceGuard或数据库清理门禁。

## 九、镜像策略及正式批准状态

当前候选策略SHA256：

`14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`

固定App镜像：

`sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696`

固定PG17镜像：

`sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536`

上一轮已经完成镜像来源审查。

现有结论：

- 固定本地Image ID可验证。
- Linux/amd64可验证。
- B阶段真实诊断运行已通过。
- 完整历史构建及依赖来源未完全恢复。
- Registry manifest未验证。

本轮不重新开展历史镜像来源专项。

保留上述真实限制。

本轮仍然保持：

```python
APPROVED_POLICY_SHA256 = None
APPROVED_WAVE_ID = None
```

新增独立授权范围批准字段也必须默认关闭。

禁止擅自激活正式镜像策略或Wave。

最终在运行申请中列明：

- 当前候选策略摘要。
- 镜像来源证据限制。
- 完整固定镜像ID。
- 仅限隔离合成数据基线实验的建议批准范围。

正式批准由负责人另行决定。

## 十、允许修改范围

优先修改：

- scripts/factor02_wave_launcher.py。
- scripts/factor02_supervisor.py中与绝对时间预算直接相关的部分。
- scripts/factor02_runtime_contract.py中与授权或固定时间身份直接相关的部分。
- scripts/factor02_measurement.py中确有必要的时间身份接续。
- tests/unit/test_factor02_runtime_contract.py。
- tests/unit/test_factor02_wave_launcher.py。
- 直接相关的FACTOR-02回归测试。
- 新版本源码身份合同。
- 必要治理文档。

其他正式源码原则上保持不变。

禁止修改：

- backend业务计算源码。
- config正式业务配置。
- migrations。
- 因子公式。
- 真实业务数据口径。
- 依赖版本。
- 原RSS解析及采样语义。
- 原ResourceGuard阈值。
- 原性能规模及预算。
- 原CI安全及发布门禁。
- 历史manifest。
- 原历史证据。

如果正式保护源码发生变化，应通过新版本身份合同明确接续。

原v1/v2/v3历史源码身份继续保留，不允许批量替换旧SHA。

本轮不新增独立通用Python工具、通用检查器或新的资源监督框架。

## 十一、测试及提交前检查

本轮先取得四项整改的实际证据，再集中提交。

### 11.1 必需本地离线证据

- E501原始错误与换行修复。
- 原测试表达式AST语义保持。
- 失败退出截止时间RED/GREEN。
- 单arm预算不重置测试。
- 最终证据状态误判RED/GREEN。
- 未授权C盘路径RED/GREEN。
- 其他批准路径替换负例。
- 原正式授权默认拒绝。
- 原Lease及九轮编排回归。
- Git Diff检查。
- Python语法检查。
- 所有新增修改行的行宽预检。

使用标准库unittest及必要的内存Mock。

不得将标准库模拟测试冒充真实Docker验证。

### 11.2 保留原测试范围

至少保留：

- 原239项FACTOR-02测量离线测试。
- 原22项运行合同测试。
- 原32项CP-D检查器测试。
- 原19项启动器及根边界测试。
- 原40项Worker测试。
- 原4项PG17稳定性测试。
- 两个历史监督器失败节点。
- 原PG17 instrumentation测试。
- 原治理、依赖、迁移及安全合同测试。

允许新增直接相关负例。

不允许删除原测试或弱化原安全断言。

## 十二、执行环境及证据管理

本轮属于源码整改及离线验收。

允许：

- Git。
- Docker只读查询。
- Python标准库。
- 标准库离线unittest。
- GitHub Actions既有工程测试。

禁止：

- 创建或启动本地Docker容器。
- 创建本地Docker卷。
- 创建Docker网络。
- Docker pull/build/tag/commit。
- 创建真实PG数据库。
- 签发真实ADMITTED Lease。
- 执行正式collect。
- 执行真实因子计算。
- 修改宿主系统。
- 安装Windows依赖。
- 运行Windows宿主pytest或Ruff。
- 删除历史容器、卷、镜像及证据。

保持：

`PYTHONDONTWRITEBYTECODE=1`

所有JSON及文本读取显式UTF-8。

标准库测试临时目录显式指定到本任务S盘test-temp，避免继续使用系统C盘临时目录。

本轮证据目录：

`${TASK_EVIDENCE_ROOT}/`

S盘不可用时停止。

不自动切换C盘或D盘。

禁止输出真实密码、连接字符串、完整Docker inspect、完整环境变量、原始SQL绑定值及签名下载URL。

原始历史证据全部保留。

## 十三、Git及完整CI验收

完成四项整改并通过离线检查后，尽量一次集中提交。

建议提交说明：

`fix(factor02): preserve wave deadlines and bind final admission scope`

提交前确认：

1. 修改范围符合本任务。
2. 两处原E501已修复。
3. 所有新增Python代码完成行宽预检。
4. 原业务源码无变化。
5. RSS语义无变化。
6. ResourceGuard阈值无变化。
7. 原Lease安全边界保持。
8. 历史身份合同保持。
9. 无敏感配置进入Git。
10. git diff --check通过。

正常提交并推送master。

不得强推。

新正式SHA必须通过：

- Main CI。
- A4-1。
- A4-2。
- Publication V1.3。

必须核对同一SHA的实际结果。

Main CI要求完整执行：

- 全量pytest。
- 原两个历史失败测试。
- 原22项运行合同回归。
- 原19项启动器及根边界回归。
- 本轮新增截止时间及授权测试。
- Ruff。
- Alembic迁移。
- Compose构建。
- Worker及原子发布。
- 前端及浏览器验收。
- 最终工程聚合门禁。

如果某项工作流根据原合法路由跳过可选实验任务，应记录SKIPPED及原因。

不得将SKIPPED描述为PASS。

禁止自动重跑失败CI。

出现新的必需CI失败时，保留实际失败节点及安全证据，停止并交ChatGPT审阅。

## 十四、治理文档更新

新增：

`docs/tasks/BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-03.md`

更新：

- PROJECT_STATUS.md。
- DECISION_LOG.md。
- docs/tasks/README.md。
- docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md。

保留FIX-02的四条CI失败及原始原因。

记录：

- 两处Ruff格式问题。
- ChatGPT独立复现的三个缺陷。
- 对应最小整改。
- 实际RED/GREEN证据。
- 唯一Wave及arm时间合同。
- 最终证据成功判定。
- 正式授权范围绑定。
- 新版本源码身份。
- 当前镜像批准状态。
- 后续正式性能波次申请。

不得提前填写当前提交尚未实际取得的CI结果。

不为回填当前提交自己的SHA或CI结果制造重复CI循环。

确保仓库中有唯一明确的当前任务入口。

## 十五、下一阶段正式波次申请

本轮完成后，更新已有：

`LIVE_BASELINE_APPLICATION.md`

不要重新开发新的申请工具。

下一阶段拟执行：

`BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01`

必须明确申请：

- 当前工程通过SHA。
- 最终候选镜像策略SHA256。
- 两个固定镜像ID。
- 镜像完整来源尚未验证的限制。
- 正式授权范围。
- 新独立Wave ID。
- S盘主证据完整路径。
- D盘备用证据完整路径。
- S盘私有身份完整路径。
- 实际VHDX路径。
- 原8小时总体预算。
- 一个新独占PG17。
- 一个新PG数据卷。
- 最多九个串行App。
- 不新增镜像和网络。

正式测量合同保持：

| 阶段 | 股票数 | 请求交易日 | Raw行数 | 次数 |
|---|---:|---:|---:|---:|
| Smoke | 10 | 23 | 6650 | 3 |
| Small | 50 | 23 | 33250 | 3 |
| Medium | 150 | 64 | 105900 | 3 |

保持250交易日预热、430自然日支撑、13/13/15计算块、原六项false参数及evaluate_signals=false。

本轮不得实际激活申请。

策略及授权激活如果产生新正式源码SHA，必须完成该执行SHA的身份合同和实际工程验收后，才允许正式运行。

## 十六、最终交付物

集中交付：

1. 本轮完整源码及测试Diff。
2. 两处E501修复证据。
3. 失败退出截止时间RED/GREEN。
4. 单arm绝对时间一致性报告。
5. 最终证据状态RED/GREEN。
6. 授权路径绑定RED/GREEN。
7. 原九轮启动器及Lease回归结果。
8. 新版本源码身份合同。
9. 新SHA完整CI结果。
10. 更新后的正式波次申请。
11. 原资源、缓存及历史证据保全记录。

最终回执：

`${TASK_EVIDENCE_ROOT}/receipt\EXECUTION_RECEIPT.md`

同时生成机器可读JSON及SHA256证据清单。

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
- RUFF_E501。
- MAIN_CI。
- A4_1_CI。
- A4_2_CI。
- PUBLICATION_CI。
- FULL_PYTEST。
- COVERAGE。
- FINAL_AGGREGATE_GATE。
- WORKTREE。
- LOCAL_REMOTE_SYNC。

### B. 时间预算

- FAILURE_EXIT_DEADLINE_RED。
- FAILURE_EXIT_DEADLINE_GREEN。
- WAVE_DEADLINE_PRESERVED。
- ARM_DEADLINE_PRESERVED。
- PROVISIONING_TIME_INCLUDED。
- MONITOR_TIME_NOT_RESET。
- EXIT_RESERVE_PRESERVED。
- CLEANUP_DEADLINE_PRESERVED。
- TIMEOUT_FALSE_SUCCESS。
- RESOURCE_STOP_UNCONFIRMED_HANDLING。

### C. 最终证据

- FINAL_RECEIPT_RED。
- FINAL_RECEIPT_GREEN。
- PRIMARY_PERSISTENCE。
- FALLBACK_PERSISTENCE。
- FALSE_COMPLETE_PREVENTED。
- FINAL_EXIT_CODE_CORRECT。
- HISTORICAL_RESULT_PRESERVED。
- NO_DUPLICATE_CLEANUP。
- NO_ARM_REPLAY。

### D. 授权范围

- PATH_BINDING_RED。
- PATH_BINDING_GREEN。
- APPROVED_SCOPE_INDEPENDENT。
- PRIMARY_PATH_BOUND。
- FALLBACK_PATH_BOUND。
- PRIVATE_PATH_BOUND。
- SOURCE_PATH_BOUND。
- VHDX_PATH_BOUND。
- UNAPPROVED_C_DRIVE_REJECTED。
- REPARSE_POINT_REJECTED。
- PHYSICAL_DISK_POLICY_PRESERVED。
- AUTHORIZATION_DEFAULT_DENY。

### E. 下一阶段

- EARLY_LEASE_BINDING。
- ROOT_LEASE_PROTECTION。
- FORMAL_LAUNCHER。
- CANDIDATE_POLICY_SHA256。
- OWNER_POLICY_APPROVAL。
- WAVE_AUTHORIZATION。
- FULL_COLLECT_VERIFIED。
- REAL_ADMITTED_LEASE_ISSUED。
- LAUNCHER_RUNTIME_VERIFIED。
- BUSINESS_ROOT_RUNS。
- VALID_PERFORMANCE_SAMPLES。
- NEW_DOCKER_RESOURCES。
- ORIGINAL_RESOURCES_PRESERVED。
- ORIGINAL_EVIDENCE_PRESERVED。
- SECURITY_OUTPUT_DEVIATIONS。
- READY_FOR_OWNER_AUTH。
- REMAINING_BLOCKERS。
- OVERALL_RESULT。
- NEXT_TASK。

不能确认的结果填写UNCONFIRMED。

未实际运行的结果填写NOT_MEASURED。

## 十八、最终验收分级

### A. REVIEW_READY

必须同时满足：

- 两处E501修复。
- 四条工程CI全部SUCCESS。
- 原8858项测试范围保留。
- 本轮新增回归全部通过。
- 失败退出绝对截止时间正确。
- 单arm预算不被重置。
- 最终证据失败不会虚假报告COMPLETE。
- 正式授权路径精确绑定。
- 未授权C盘路径正确拒绝。
- 正式授权默认关闭。
- 原Lease及安全退出合同保持。
- 冻结业务不变。
- 历史证据保持。
- 下一正式波次申请完整。

记录：

```text
CI_HOLD = RELEASED
RUFF = PASS

FAILURE_EXIT_DEADLINE = PASS_OFFLINE
ARM_DEADLINE_BINDING = PASS_OFFLINE
FINAL_RECEIPT_STATUS = PASS_OFFLINE
AUTHORIZED_PATH_BINDING = PASS_OFFLINE

FORMAL_LAUNCHER = PASS_OFFLINE
OWNER_POLICY_APPROVAL = PENDING
WAVE_AUTHORIZATION = PENDING

FULL_COLLECT_VERIFIED = NO
FORMAL_PERFORMANCE_ADMISSION = HOLD

READY_FOR_OWNER_AUTH = YES
```

上述READY_FOR_OWNER_AUTH仅表示具备提交正式批准申请的工程条件，不代表负责人已经批准运行。

### B. PARTIAL_WITH_HOLD

任何四项整改或工程CI未通过：

- 保留已有通过结果。
- 明确具体缺陷。
- 不扩大开发范围。
- 不启动真实性能实验。
- 停止并交ChatGPT审阅。

### C. EXECUTION_BOUNDARY_FAIL

发生未经授权的资源创建、真实业务运行、历史证据修改或安全门禁绕过：

立即停止，保留真实证据。

## 十九、最终停止条件

本轮始终保持：

- S3/S4 = BLOCKED。
- W05 = HOLD_REAL_EXECUTION。
- C2 = NOT_ADMITTED。
- R1 V4 execution_authorized = false。
- PERFORMANCE_OPEN。
- PERFORMANCE_BASELINE = NOT_MEASURED。
- BUSINESS_ROOT_RUNS = 0。
- VALID_PERFORMANCE_SAMPLES = 0/9。
- FACTOR-03 = NOT_STARTED。

本轮不启动8小时性能波次。

本轮不执行真实业务计算。

本轮不签发正式ADMITTED Lease。

本轮不新增实际Docker资源。

完成四项限定整改、集中提交、完整CI及治理归档后停止，提交ChatGPT独立审阅。

不自行开启其他准备性开发任务。

不重复此前已经通过的B阶段、RSS、PG17、Worker及Lease专项整改。

本轮的最终目标是消除正式启动器中已经独立复现的具体缺陷，使项目进入正式性能波次批准阶段。