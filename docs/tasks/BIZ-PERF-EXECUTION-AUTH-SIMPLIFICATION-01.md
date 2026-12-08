# 本轮实际交付快照

修改前SHA：fc164e1f08028498d76fade256b2f128888b3af5。当前提交由本文件Git历史及GitHub master确定，不把父SHA当作最终源码。

- 当前Owner凭证流程退役，Smoke/Baseline复用原Launcher与业务链路；技术门禁保留。v14来源及9模块201安全函数ASTv4接续，历史v13/ASTv1–v3不改。
- 475项定向、699项治理/历史/R6通过；完整pytest/Ruff和四条CI在最终提交后执行，提交时PENDING，不冒用基准9001 passed。
- 真实Smoke新PG1/App1/卷1，10股票/6650 Raw，业务根实际启动1次。PG17 JSON OID类型导致误取消已实际只读确认，两处bigint修复及RED/GREEN回归通过；Job CANCELLED、Publication未产生、事务UNCONFIRMED，修复后完整Smoke未重跑。
- 失败Wave b5be8145-fa8f-4dd8-9f1d-ec3a99c777d7封闭、Lease撤销、退出确认，资源和原始证据保留。不复用封闭Wave，不创建第二PG。
- 当前结论HANDOFF_READY_SMOKE_HOLD；新电脑固定镜像分发来源未验证，因此只验收干净检出的开发上下文/恢复说明，不冒充跨电脑Docker实际恢复成功。
- 正式性能NOT_MEASURED、0/9、PERFORMANCE_OPEN；不自动Baseline或FACTOR-03。下一步独立审阅最终源码和同SHA CI，再明确安排修复后Smoke。

以下为负责人原任务书。

# BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01
# 执行架构简化与项目跨电脑交接完善任务书

## 一、任务目标

本次任务包含两个主要目标：

### 目标一：简化项目执行架构

ssh_stock 是负责人单人开发项目。

项目负责人直接下达开发、测试和正式实验任务，Codex 负责执行，ChatGPT 负责独立审阅。

不再采用多人协作项目中的复杂负责人审批机制。

本次需要：

1. 取消重复的Owner Approval授权机制。
2. 取消每次执行前生成授权文件、审批文件及部署凭证的流程。
3. 简化Smoke与正式性能实验的执行入口。
4. 保留必要的技术安全保护。
5. 让程序完成自动预检后直接执行。
6. 修复现有异常报告遗留问题。
7. 最终使用Docker完成一次真实Smoke因子计算。

### 目标二：完善项目跨电脑交接能力

确保项目代码和重要开发进度全部记录在GitHub。

以后无论使用哪台电脑、哪一个Codex或Agent，只需要：

1. Clone GitHub仓库。
2. 阅读项目核心文档。
3. 根据文档恢复运行环境。
4. 找到当前未完成任务。
5. 直接继续开发。

不依赖过去的ChatGPT聊天记录，也不依赖原电脑上的Codex临时文件。

### 核心原则

**负责人下达指令，Codex直接执行，程序自动预检，遇到问题定位原因并修复，ChatGPT独立审阅。**

不再把单人开发项目设计成需要多人审批的自动化平台。

---

## 二、固定工程基线

项目：ssh_stock

分支：master

当前基线SHA：

`fc164e1f08028498d76fade256b2f128888b3af5`

上一轮代码基线：

`24b8bdc76b9c1bc02b02ecfaa89b0c917a4bb6e0`

冻结业务SHA：

`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`

当前源码完整性版本：

`factor02.measurement-sources.v13`

执行模型：

GPT-6.1-sol / High。

禁止使用ASTRA。

### 已有工程成果

| 项目 | 已有结果 |
|---|---:|
| 完整pytest | 9001 passed |
| 失败及错误 | 0 |
| 原有skipped | 1 |
| 覆盖率 | 90.04% |
| FACTOR-02定向测试 | 455 PASS |
| 安全保护函数 | 193 |
| GitHub Actions | 4/4 SUCCESS |
| Main CI | 63/63 SUCCESS |
| v13源码完整性 | PASS |

以上是上一轮回执及审阅确认的基线，执行前必须重新核对，不得直接假定当前环境没有变化。

---

# 第一部分：执行架构简化

## 三、全面梳理现有授权架构

首先只读检查现有代码和治理文档。

重点检查：

- scripts/factor02_wave_launcher.py
- scripts/factor02_supervisor.py
- scripts/factor02_runtime_contract.py
- scripts/factor02_measurement.py
- scripts/factor02_cpd_admission.py
- scripts/business_recalc_measure.py
- scripts/business_sql_snapshot.py

以及所有包含以下内容的模块：

- owner_approved
- APPROVE
- approval
- authorization
- delegation
- Wave
- Lease

建立完整调用链：

负责人执行指令 → 执行入口 → 授权检查 → Wave → Supervisor → Lease → ResourceGuard → App → PG17 → 业务根任务 → Publication。

逐项识别：

1. 负责人授权验证。
2. 运行锁及并发保护。
3. 实际执行身份验证。
4. 源码完整性验证。
5. 数据库身份验证。
6. 资源限制及监督。
7. 历史执行防重复机制。
8. 重复或不必要的校验。

输出：

- EXECUTION_AUTH_ARCHITECTURE_AUDIT.md
- EXECUTION_AUTH_DEPENDENCY_MATRIX.json

不得直接批量删除包含authorization字样的代码。

## 四、取消重复负责人授权机制

### 4.1 取消内容

取消活动执行链路中仅用于重复证明负责人已批准的机制：

- Owner Approval文件。
- owner_approved二次验证。
- APPROVE文件生成。
- 授权凭证发布。
- OWNER_DEPLOY_SCOPE委托授权部署流程。
- 每次实验重新生成负责人签名或批准凭证。
- 已经明确下达任务后再次要求负责人批准的流程。

不得保留隐藏的Owner Approval依赖，导致Smoke或正式实验仍然无法运行。

### 4.2 保留内容

以下属于技术安全保护，必须保留：

- Wave唯一运行身份。
- Lease运行锁及心跳。
- ResourceGuard。
- Git SHA检查。
- Policy SHA检查。
- 数据库身份检查。
- App执行身份。
- CPU及内存限制。
- 超时退出。
- 并发执行保护。
- 失败状态及证据记录。

### 4.3 负责人指令原则

明确采用：

`OWNER_COMMAND = EXECUTION_INTENT`

负责人通过任务书或明确执行指令要求Codex执行。

Codex直接根据指令开展工作。

本地程序不需要读取或验证ChatGPT聊天记录，也不需要伪造聊天凭证。

负责人指令负责决定执行意图，程序负责检查运行条件。

涉及生产数据库、删除历史数据、对外部署等不可逆操作时，仍需按照具体风险设置独立操作确认。

---

## 五、重新定义Wave、Lease和执行身份

### 5.1 Wave

Wave仅承担实验唯一身份和追溯职责：

- 唯一运行批次ID。
- 关联测试计划。
- 关联多轮执行样本。
- 保存执行记录。
- 防止历史运行重复消费。
- 关联性能报告。

不再承担负责人审批功能。

如现有结构使用wave_id，可以保留字段名，避免无必要的数据迁移。

### 5.2 Lease

Lease重新定义为运行锁和运行状态管理：

- 标记当前运行进程。
- 防止同一任务重复运行。
- 记录进程身份。
- 记录心跳。
- 记录运行期限。
- 检查任务是否仍在执行。
- 识别进程异常退出。
- 防止重复提交业务任务。

取消Lease作为负责人批准凭证的职责。

### 5.3 执行身份

保留实际执行身份及源码身份检查。

开发中的Smoke允许未提交工作区执行，但必须准确记录：

- Git HEAD SHA。
- 暂存Diff。
- 未暂存Diff。
- 未跟踪文件。
- 实际源码指纹。
- Policy SHA。
- run_id。
- campaign_id。
- 数据库身份。
- App容器身份。

不得因正常CRLF换行符差异错误拒绝执行。

正式性能基线仍然要求使用已提交、可追溯的固定SHA。

---

## 六、统一Smoke和正式实验执行入口

不再开发两套完全独立的业务执行框架。

两者共用：

- PG17启动逻辑。
- App运行逻辑。
- 数据库身份检查。
- ResourceGuard。
- 运行锁及心跳。
- 业务执行代码。
- 事务及Publication逻辑。
- 安全退出逻辑。

区别仅在测试计划、执行规模和验收要求。

### 6.1 Smoke模式

用于日常开发验证：

- 一次真实业务执行。
- 独立Docker PG17。
- 真实App。
- 真实合成数据。
- 真实因子计算。
- 真实Job状态。
- 真实事务。
- 真实Publication。
- 安全退出。

不需要正式Owner Approval。

不计入正式性能样本。

### 6.2 正式性能模式

继续使用统一业务执行引擎。

正式测试计划：

| 规模 | 股票数量 | 交易日 | 轮次 |
|---|---:|---:|---:|
| Smoke | 10 | 23 | 3 |
| Small | 50 | 23 | 3 |
| Medium | 150 | 64 | 3 |

总计9轮。

不再要求Owner Approval凭证。

但必须完成固定SHA、工作区、策略、数据库身份、资源、并发、预算和输出等价性检查。

### 6.3 CLI入口

根据现有代码实际情况设计清晰入口。

建议：

```bash
python -m scripts.factor02_runner smoke
```

```bash
python -m scripts.factor02_runner baseline
```

以上仅为目标形式，先检查现有CLI，不要重复实现业务逻辑。

不得增加允许任意关闭安全门禁的参数。

---

## 七、自动预检及安全保护

负责人下达任务后，程序直接执行技术预检。

必须检查：

| 检查 | 要求 |
|---|---|
| Docker | 正常 |
| 固定镜像 | 摘要匹配 |
| App权限 | 符合合同 |
| PG17 | 独立测试实例 |
| 数据库身份 | 正确 |
| Git身份 | 正确记录 |
| Policy SHA | 匹配 |
| 资源预算 | 满足要求 |
| 运行锁 | 无冲突 |
| 执行期限 | 充足 |
| 历史执行 | 不重复消费 |
| 生产数据库 | 禁止访问 |

预检失败时：

- 返回准确失败阶段。
- 返回固定错误码。
- 提供安全脱敏诊断。
- 保留失败现场。
- 不启动业务。

不能将普通技术错误转换为Owner Authorization Hold。

### 必须保留的安全要求

- Docker固定镜像。
- App UID/GID10001。
- 只读根文件系统。
- CapDrop ALL。
- no-new-privileges。
- PG17独立数据卷。
- 不公开数据库端口。
- 不访问云端stock_db。
- 不访问真实TuShare。
- 不写入生产数据。
- CPU及内存限制。
- VHDX增长限制。
- 单轮及全局超时。
- ResourceGuard。
- 并发保护。
- 安全退出。

历史三个已消费Wave继续封闭：

`f129cd9d-a474-42b8-9f35-1e25a6052583`

`d12a4e4f-974b-4ba8-8eb1-abb64bc1f743`

`16e42bfe-b412-4e0b-b6fc-501fefcb8606`

不得重新执行、复用或覆盖。

原审批文件和历史凭证可以作为历史记录保留，不再作为新执行的前置条件。

---

## 八、统一安全异常报告

上一轮审阅发现：

`scripts/business_recalc_measure.py:629-635`

存在根据ValueError文本正则直接接受F02错误码的问题。

本轮必须统一使用可信异常来源和固定错误码白名单。

至少验证：

- ValueError("F02_FAKE_SUCCESS")
- ValueError("F02_DATABASE_COMMITTED")
- 普通ValueError。
- 含敏感信息的异常。
- 未知第三方异常。
- 格式正确但来源不可信的错误码。

要求：

1. 复用现有安全异常报告函数。
2. 不接受任意异常字符串。
3. 未知异常安全降级。
4. 不输出原始异常全文。
5. 不泄露traceback、SQL参数和环境变量。
6. 保留原失败退出语义。
7. 保留事务未确认状态。

---

# 第二部分：真实Smoke业务验证

## 九、Docker资源限制

使用现有固定镜像：

APP：

`sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696`

PG：

`sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536`

| 资源 | 上限 |
|---|---:|
| PG17容器 | 1 |
| App容器 | 3 |
| 独占数据卷 | 1 |
| 同时运行容器 | 2 |
| 新镜像 | 0 |
| 新网络 | 0 |
| Docker总运行预算 | 7200秒 |
| VHDX逻辑增长 | 4GiB |
| VHDX实际增长 | 4GiB |
| 证据总量 | 128MiB |

最多3个App容器：

- App-1：必要时进行真实失败定位。
- App-2：修复后真实Smoke。
- App-3：必要的限定复验。

如果App-2成功，不再创建App-3。

不得为了用完预算而创建容器。

## 十、真实Smoke测试要求

沿用原Smoke业务口径：

- 股票数量10。
- 请求交易日23。
- Raw行数6650。
- 250交易日预热。
- 430自然日支撑范围。
- 原13计算块。
- 原六项false参数。
- evaluate_signals=false。
- 原合成数据生成规则。
- 原事务及Publication规则。

不得Mock业务计算。

不得使用简单SQL代替真实业务。

单轮预算：

- 1800秒。
- 业务根任务900秒。
- 数据库增长512MiB。
- VHDX逻辑及实际增长各1GiB。
- 退出预留330秒。

必须取得：

```text
PG17_READY = PASS
APP_READY = PASS
RESOURCE_GUARD = PASS
DATABASE_IDENTITY = PASS
BUSINESS_ROOT_STARTED = YES
JOB = SUCCESS
PUBLICATION = PUBLISHED
TRANSACTION_COMMIT = CONFIRMED
OUTPUT_CORRECTNESS = PASS
SAFE_EXIT = CONFIRMED
```

失败后必须定位真实原因。

不无限重试。

Smoke不计入正式9轮性能样本。

---

# 第三部分：项目文档和跨电脑交接

## 十一、交接目标

本项目今后以GitHub仓库作为唯一可信的代码及开发进度交接入口。

新电脑、新Agent不应依赖：

- 历史ChatGPT聊天。
- 原电脑Codex临时目录。
- 原电脑Docker容器。
- 未提交的个人记录。

只需要Clone仓库、阅读文档、恢复环境即可继续开发。

### 11.1 核心文档职责

| 文档 | 负责内容 |
|---|---|
| AGENTS.md | 新Agent必须遵守的开发指南 |
| PROJECT_CHARTER.md | 项目长期目标 |
| PROJECT_RULES.md | 技术及业务约束 |
| PROJECT_STATUS.md | 当前唯一权威进度 |
| PROJECT_ROADMAP.md | 后续开发路线 |
| DECISION_LOG.md | 重要历史决策及原因 |
| README.md | 项目说明和启动入口 |
| docs/tasks/README.md | 任务索引及当前任务入口 |

不得让多个文档对当前状态作出互相矛盾的描述。

### 11.2 更新AGENTS.md

必须明确：

1. 本项目采用单人开发模式。
2. 负责人下达指令即为执行意图。
3. 不再要求Owner Approval凭证。
4. 不再要求APPROVE文件。
5. Codex直接执行明确下达的任务。
6. ChatGPT负责独立审阅。
7. Docker优先，不在Windows物理机安装额外依赖。
8. 保留数据库隔离、SHA、Lease、ResourceGuard和超时保护。
9. Smoke与Baseline使用统一业务执行引擎。
10. 执行失败必须定位真实原因。
11. 不得把普通技术错误转换为授权失败。

### 11.3 更新PROJECT_STATUS.md

这是最重要的交接文件。

必须在顶部记录：

- 当前最新SHA。
- 当前分支。
- Git工作区状态。
- 当前开发阶段。
- 已完成工作。
- 最近一次测试结果。
- 当前已知缺陷。
- 尚未完成事项。
- 当前阻塞原因。
- 下一步具体任务。
- 正式性能样本数量。
- 当前是否允许进入下一阶段。

必须让新Agent无需阅读全部历史记录即可理解当前项目。

### 11.4 更新PROJECT_ROADMAP.md

记录：

- 当前阶段。
- 下一阶段。
- 后续阶段。
- 每个阶段的目标。
- 阶段完成条件。
- 不能提前进入的阶段。

### 11.5 更新DECISION_LOG.md

只记录真正影响项目方向的决策。

至少包括：

- 单人开发模式。
- 取消重复Owner Approval。
- Wave仅作为运行身份。
- Lease仅作为运行锁及心跳。
- 保留ResourceGuard。
- 保留源码及数据库身份检查。
- Smoke与正式实验统一执行引擎。
- Docker优先策略。
- Codex执行、ChatGPT审阅的协作模式。

每项决策记录：

- 决策内容。
- 决策原因。
- 影响范围。
- 当前是否有效。
- 如被后续决策替代，记录替代关系。

### 11.6 更新docs/tasks/README.md

必须明确：

- 当前正在执行的任务。
- 最近完成的任务。
- 最近失败或阻塞的任务。
- 下一项任务。
- 对应任务书文件。

避免新Agent重复执行已经完成的任务。

### 11.7 更新任务书

本任务书归档为：

`docs/tasks/BIZ-PERF-EXECUTION-AUTH-SIMPLIFICATION-01.md`

任务完成后，在文档中记录最终实际结果、SHA和CI状态。

---

## 十二、历史证据轻量化管理

本项目不需要建设庞大的历史证据档案系统。

原则：

**保留结论，不强制保留所有原始过程。**

### 必须记录

- 已完成任务。
- 代码提交SHA。
- CI结果及链接。
- 测试通过、失败数量。
- 发现的问题及根因。
- 修复方式。
- 尚未解决的问题。
- 关键技术决策。
- 当前开发状态。
- 下一步计划。

### 重要证据可以保留

例如：

- 正式性能实验失败的关键原因。
- 影响业务正确性的历史问题。
- 关键数据库或事务问题。
- 重要安全缺陷。
- 重要性能实验结论。

### 不要求全部归档

以下内容不要求全部进入GitHub：

- 每次Docker完整日志。
- 重复测试报告。
- 普通报错截图。
- 大量重复JSON。
- 每次执行的临时输出。
- 没有后续参考价值的中间文件。

已解决的普通问题，只需在项目进度或决策记录中留下简要结论。

### 归档原则

重要测试报告和结论可以放在：

`docs/acceptance/`

但不得将以下内容提交到GitHub：

- 数据库密码。
- Token。
- 私有凭据。
- 完整数据库转储。
- 敏感环境变量。
- 包含个人隐私的数据。
- 无必要的大体积日志。

.codex_tmp继续作为临时工作目录，不要求整体推送。

---

## 十三、跨电脑环境恢复说明

检查并完善现有环境恢复文档。

重点核对：

- Docker安装及启动。
- PG17容器配置。
- App容器配置。
- 固定镜像摘要。
- Docker Compose配置。
- Python依赖锁定。
- 环境变量模板。
- 数据库初始化。
- Alembic版本。
- Git配置。
- 测试运行命令。
- CI运行方式。

新增或完善：

`docs/DEVELOPMENT_ENVIRONMENT_SETUP.md`

`docs/NEW_AGENT_HANDOFF.md`

### DEVELOPMENT_ENVIRONMENT_SETUP.md

让新电脑能够：

1. 安装Docker Desktop。
2. Clone仓库。
3. 准备环境变量。
4. 拉取或复用固定镜像。
5. 创建独立PG17测试环境。
6. 初始化数据库。
7. 启动App。
8. 运行基础测试。
9. 执行Smoke。

不要求恢复原电脑全部23个容器及15个数据卷。

不要求复制原电脑所有历史Docker资源。

### NEW_AGENT_HANDOFF.md

明确新Agent首次接手时的阅读顺序：

1. AGENTS.md
2. README.md
3. PROJECT_CHARTER.md
4. PROJECT_RULES.md
5. PROJECT_STATUS.md
6. PROJECT_ROADMAP.md
7. DECISION_LOG.md
8. docs/tasks/README.md
9. 当前任务书

新Agent阅读后必须能够回答：

- 项目要解决什么问题？
- 当前代码是什么版本？
- 最近完成了哪些工作？
- 哪些问题已经解决？
- 哪些问题尚未解决？
- 当前任务是什么？
- 下一步应该执行什么？
- 如何运行Docker及PG17？
- 如何进行测试？

### 跨电脑交接验收

尽可能使用新建的干净Git Worktree进行验证，不必额外购买或启用一台电脑。

要求：

- 从GitHub最新master检出。
- 仅使用仓库已提交文档。
- 不读取历史ChatGPT对话。
- 不读取原电脑Codex临时目录。
- 不依赖原电脑Docker容器。
- 验证新Agent能否正确识别项目状态及下一步任务。
- 验证环境恢复说明是否足够。

如果实际无法创建完整新环境，必须明确说明哪些内容仅完成文档核验，不能声称已完成真实跨电脑运行验证。

---

# 第四部分：测试及工程验收

## 十四、测试要求

### 14.1 授权简化测试

至少验证：

1. 无Owner Approval文件仍然可以正常执行。
2. 不再要求owner_approved字段。
3. 不再要求凭证发布。
4. Smoke入口正常。
5. Baseline入口正常。
6. Wave仅承担运行身份。
7. Lease仅承担运行锁及心跳。
8. ResourceGuard保持有效。
9. SHA身份校验保持有效。
10. 错误数据库身份拒绝。
11. 重复任务拒绝。
12. 活动任务冲突拒绝。
13. 历史Wave不能恢复。
14. 生产数据库访问拒绝。
15. 资源超限拒绝。
16. 超时安全退出。
17. 安全异常报告统一。
18. 敏感信息不泄露。

### 14.2 交接文档测试

至少验证：

1. 核心文档全部存在。
2. 文档内容不存在明显冲突。
3. PROJECT_STATUS记录真实最新SHA。
4. 当前任务与docs/tasks索引一致。
5. ROADMAP与STATUS一致。
6. DECISION_LOG记录新执行规则。
7. AGENTS不再要求旧Owner Approval。
8. 环境恢复文档命令有效。
9. 新Agent阅读顺序正确。
10. 新Agent能识别下一步任务。

### 14.3 完整工程测试

必须完成：

- Ruff。
- Python语法检查。
- Diff检查。
- AST保护合同。
- v13及后续源码完整性检查。
- 定向测试。
- 完整pytest。
- 原覆盖率门槛。
- 治理测试。
- 安全负例。

原有9001个通过节点必须全部保留，不得无故退化。

不得为了简化授权而削弱数据库、资源和事务安全测试。

### 14.4 GitHub Actions

完成修改及本地验证后：

1. 审核完整Diff。
2. 精确暂存修改。
3. 提交代码。
4. 推送master。
5. 运行正常CI。
6. 确认最终SHA对应的四条工作流全部成功。

不得修改CI安全机制来掩盖失败。

---

## 十五、资源及历史保护

本轮继续使用现有Docker环境。

不在Windows物理机安装额外依赖。

Smoke资源限制：

| 资源 | 上限 |
|---|---:|
| PG17容器 | 1 |
| App容器 | 3 |
| 独占数据卷 | 1 |
| 同时运行容器 | 2 |
| Docker预算 | 7200秒 |
| VHDX逻辑增长 | 4GiB |
| VHDX实际增长 | 4GiB |
| 证据大小 | 128MiB |

如果本轮先进行架构修改及文档更新，再启动Smoke，必须按实际执行预算安排。

不允许把Smoke资源预算用于无关测试。

必须保留历史23个容器、15个数据卷及三个已消费Wave。

不得执行Docker system prune。

完成后停止新增容器，但保留必要的失败及成功结果。

---

## 十六、Git提交和项目交接验收

最终提交前必须检查：

- Git工作区。
- 修改文件列表。
- Git Diff。
- 敏感信息扫描。
- 文档一致性。
- 测试结果。
- CI状态。

必须提交：

- 执行架构修改。
- 项目核心文档。
- 环境恢复说明。
- 新Agent交接说明。
- 本轮任务书及最终结果。

不要提交临时日志、私有凭据及无必要的中间文件。

最终提供：

- 原SHA。
- 最终SHA。
- Commit链接。
- GitHub master同步结果。
- 修改文件清单。
- 完整测试结果。
- 四条CI链接。
- Smoke实际结果。
- 跨电脑交接核验结果。

---

## 十七、最终验收标准

### A. 执行架构

```text
OWNER_APPROVAL_REQUIRED = FALSE
APPROVAL_FILE_REQUIRED = FALSE
APPROVAL_DEPLOYMENT_REQUIRED = FALSE

WAVE_IDENTITY = PASS
LEASE_RUNTIME_LOCK = PASS
RESOURCE_GUARD = PASS
SOURCE_IDENTITY = PASS
DATABASE_ISOLATION = PASS
CONCURRENCY_PROTECTION = PASS
TIME_BUDGET = PASS
HISTORICAL_PROTECTION = PASS
```

### B. 真实Smoke

```text
PG17_READY = PASS
APP_READY = PASS
DATABASE_IDENTITY = PASS
RESOURCE_GUARD = PASS

BUSINESS_ROOT_STARTED = YES
JOB = SUCCESS
PUBLICATION = PUBLISHED
TRANSACTION_COMMIT = CONFIRMED
OUTPUT_CORRECTNESS = PASS

SAFE_EXIT = CONFIRMED
VALID_PERFORMANCE_SAMPLES = 0/9
```

### C. 项目文档

```text
CORE_DOCUMENTS = COMPLETE
PROJECT_STATUS = CURRENT
PROJECT_ROADMAP = CONSISTENT
DECISION_LOG = UPDATED
TASK_INDEX = UPDATED
ENVIRONMENT_SETUP = DOCUMENTED
NEW_AGENT_HANDOFF = DOCUMENTED
HISTORICAL_RECORDS = LIGHTWEIGHT
```

### D. 跨电脑交接

```text
GITHUB_MASTER = LATEST
GIT_WORKTREE = CLEAN
NEW_WORKTREE_CHECKOUT = PASS
NEW_AGENT_CONTEXT_RECOVERY = PASS
DOCKER_REBUILD_GUIDE = VERIFIED
HISTORICAL_CHAT_DEPENDENCY = NONE
```

### E. 工程测试

```text
TARGETED_TESTS = PASS
FULL_PYTEST = PASS
COVERAGE = PASS
RUFF = PASS
AST_PROTECTION = PASS
SOURCE_INTEGRITY = PASS
GOVERNANCE_TESTS = PASS
GITHUB_ACTIONS = 4/4_SUCCESS
```

全部通过：

`EXECUTION_ARCHITECTURE_SIMPLIFIED_AND_HANDOFF_READY`

如果架构简化、文档和交接已经完成，但真实Smoke仍失败：

`HANDOFF_READY_SMOKE_HOLD`

如果代码通过，但跨电脑环境尚未真实验证：

`DOCUMENTATION_READY_ENVIRONMENT_VERIFICATION_PENDING`

不得把文档完整误报为真实环境恢复成功。

---

## 十八、最终交付物

仓库外临时目录：

`BIZ_PERF_EXECUTION_AUTH_SIMPLIFICATION_01`

至少提供：

```text
EXECUTION_AUTH_ARCHITECTURE_AUDIT.md
EXECUTION_AUTH_DEPENDENCY_MATRIX.json

EXECUTION_ARCHITECTURE_DESIGN.md
OWNER_APPROVAL_REMOVAL_REPORT.md

WAVE_LEASE_REFACTOR_REPORT.md
SAFE_ERROR_REPORT_FIX.md

REAL_SMOKE_RECEIPT.json
REAL_SMOKE_BUSINESS_REPORT.json
REAL_SMOKE_OUTPUT_CORRECTNESS.json

PROJECT_DOCUMENTATION_REVIEW.md
PROJECT_HANDOFF_VERIFICATION.md
NEW_AGENT_CONTEXT_RECOVERY.md
ENVIRONMENT_REBUILD_VERIFICATION.md

GIT_FINAL_REPORT.md
TARGETED_TEST_RESULTS.json
FULL_PYTEST_VERIFICATION.json
CI_FINAL_VERIFICATION.json

FINAL_RECEIPT.md
FINAL_RECEIPT.json
```

无需为了满足交付物数量而产生大量重复JSON。

已有文档可以合并。

---

## 十九、最终执行要求

按照本任务书执行。

负责人已经明确下达任务，不再等待额外Owner Approval凭证。

执行顺序：

1. 核对当前Git及项目状态。
2. 审查现有执行架构。
3. 简化重复授权机制。
4. 保留必要技术安全。
5. 统一Smoke和正式实验执行入口。
6. 修复安全异常报告遗留问题。
7. 完善项目治理文档。
8. 完善跨电脑环境恢复说明。
9. 完成新Agent交接验证。
10. 完成工程测试。
11. 使用Docker执行真实Smoke。
12. 修复实际发现的业务问题。
13. 提交并推送GitHub。
14. 完成最终CI。
15. 更新最终项目进度。

如果遇到超出本任务边界的不可逆操作、生产环境风险或历史数据破坏风险，立即停止相关操作并报告。

本轮不自动执行正式9轮性能实验。

Smoke通过后，等待后续正式性能实验任务。

最终交付必须让负责人能够在另一台电脑上，仅凭GitHub仓库，就恢复项目开发背景、当前状态、技术决策和下一步任务。

**最终目标：不只是代码同步，而是真正实现换电脑、换Agent，项目仍然能够无缝继续开发。**