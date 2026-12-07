# BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-03
# 第三次正式合成性能基线实验任务书

## 一、任务背景

ChatGPT 已完成对 `BIZ-PERF-FACTOR-02-APP-STARTUP-CI-FIX-01` 的独立审阅。

最终结论：

`APP_STARTUP_FIX_INDEPENDENT_REVIEW_PASS`

当前不存在需要继续整改的已知阻塞性工程缺陷。

本轮直接恢复正式性能基线实验，不再主动开展准备性工具开发。

### 1.1 当前工程基线

- 项目：ssh_stock
- 分支：master
- 当前已审阅 SHA：`91acc701273c9cb6b32bd078263ca7a2857ba8ea`
- 冻结业务 SHA：`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`
- 执行模型：GPT-6.1-sol / High
- 禁止使用 ASTRA。

### 1.2 已通过工程验收

| 验收项目 | 结果 |
|---|---|
| Main CI | SUCCESS |
| A4-1 | SUCCESS |
| A4-2 | SUCCESS |
| Publication V1.3 | SUCCESS |
| 完整 pytest | 8966 passed |
| 失败及错误 | 0 |
| 原有 skipped | 1 |
| 覆盖率 | 90.04% |
| 定向 unittest | 181 passed |
| 治理测试 | 81 passed |
| 安全保护模块 | 8个 |
| 安全保护函数 | 187个 |
| v11源码完整性 | PASS |
| Main CI步骤 | 63/63 SUCCESS |
| Git工作区 | CLEAN |
| ChatGPT独立审阅 | PASS |

上述结果已经独立核验，不需要重新运行当前 SHA 的 CI。

### 1.3 前两次正式实验结果

第一次正式 Wave：

`f129cd9d-a474-42b8-9f35-1e25a6052583`

失败于 PG17 启动准入阶段。

第二次正式 Wave：

`d12a4e4f-974b-4ba8-8eb1-abb64bc1f743`

失败于 App 启动阶段，后续资源采样发现 App 已提前退出。

两个 Wave 均已消费并封闭。

不得恢复、补轮、重新授权或再次调用上述 Wave。

### 1.4 已完成的关键整改

- PG17 真实服务就绪检查。
- App Git 检出检查超时问题。
- Windows/Linux 换行符导致的工作区误判。
- Git 检查共享30秒预算。
- 安全异常错误码及源码位置报告。
- 跨平台历史安全合同哈希绑定。
- 聊天授权及 Codex 委托部署机制。

其中 App 修复已经通过真实隔离 Docker 定向验证：

- Git 完整检出校验12.15秒通过。
- 实际进入 Lease 等待阶段。
- 无 Lease 时正确拒绝业务执行。
- 完整工程 CI 通过。

仍需通过本次正式实验验证完整 executor_identity、PG身份、真实 collect、ResourceGuard 及 ADMITTED Lease。

---

## 二、本轮总体目标

完成第三次正式合成性能实验：

| 阶段 | 目标 |
|---|---|
| CP-C | 新Wave激活及正式授权 |
| CP-D | 真实完整运行准入 |
| CP-E | Smoke 3轮 |
| CP-F | Small 3轮 |
| CP-G | Medium 3轮 |
| CP-H | 真实性能统计及瓶颈分析 |

最终目标：

`VALID_PERFORMANCE_SAMPLES = 9/9`

`PERFORMANCE_BASELINE = MEASURED`

`OVERALL_RESULT = BASELINE_REVIEW_READY`

本轮不开展 FACTOR-03 业务性能优化。

不将正式实验用于无依据的试错。

---

## 三、执行总体安排

本轮分为两个连续阶段，使用同一份任务书。

### 阶段A：新Wave激活及工程验收

完成：

1. 生成新的唯一 Wave ID。
2. 接续正式执行源码身份。
3. 保持全部历史合同及安全保护。
4. 更新必要治理文档。
5. 提交并推送。
6. 完成最终激活 SHA 对应的四条 CI。
7. 提交 ChatGPT 独立审阅。

阶段A完成后，输出：

`WAVE03_ACTIVATION_REVIEW_READY`

此时不得生成具有8小时截止时间的最终授权候选，不得部署批准，不得启动正式 Launcher。

### 阶段B：正式授权及连续性能实验

ChatGPT 完成阶段A独立审阅，负责人通过聊天明确批准新的 Wave ID、最终 SHA 及本任务书固定执行范围后：

1. 新鲜现场核验。
2. 生成正式授权候选。
3. Codex 代为部署正式授权。
4. 验证实际批准文件。
5. 唯一一次正式 Launcher 执行。
6. 连续完成 CP-D 至 CP-H。

不再逐轮询问负责人。

负责人无需亲自操作 PowerShell。

除真实安全阻塞外，不人为拆分额外的准备性任务。

---

## 四、任务依据及历史保护

首先读取：

- AGENTS.md
- PROJECT_RULES.md
- PROJECT_STATUS.md
- PROJECT_ROADMAP.md
- DECISION_LOG.md
- docs/tasks/README.md
- docs/tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02.md
- docs/tasks/BIZ-PERF-FACTOR-02-APP-STARTUP-FIX-01.md
- docs/tasks/BIZ-PERF-FACTOR-02-APP-STARTUP-CI-FIX-01.md
- docs/acceptance/factor02_measurement_sources_v11.json
- docs/acceptance/factor02_safety_ast_contract.json
- docs/acceptance/factor02_safety_ast_contract_v2.json

读取上一轮仓库外最终回执：

`BIZ_PERF_FACTOR_02_APP_STARTUP_CI_FIX_01/FINAL_RECEIPT.md`

本任务为原 FACTOR-02 性能实验合同的接续。

原业务口径、安全限制、资源限制、时间预算及退出机制继续有效。

如本任务书未重复列出某项原有约束，不代表取消该约束。

历史文件及旧实验材料必须完整保留。

---

## 五、阶段A：第三次正式Wave激活

### 5.1 基线核验

只读确认：

- HEAD = origin/master = GitHub master。
- 当前 SHA 为 `91acc701273c9cb6b32bd078263ca7a2857ba8ea`。
- 工作区 CLEAN。
- 冻结业务源码未变化。
- v11七项源码哈希匹配。
- 原AST合同及v2合同完整。
- 8模块187安全函数保护通过。
- 两个旧正式Wave已消费并封闭。

当前授权入口应为：

```python
APPROVED_WAVE_ID = None
APPROVED_SCOPE_PATH = None
APPROVED_POLICY_SHA256 = None
```

不得恢复旧 Wave。

### 5.2 分配新Wave

生成一个全新的 UUIDv4，作为第三次正式 Wave 的唯一身份。

核验该 UUID：

- 未被任何历史 Wave 使用。
- 无正式批准文件。
- 无正式运行目录。
- 无主备证据目录。
- 无私有执行目录。
- 无已存在的同身份容器及数据卷。

新 UUID 必须纳入本轮治理决策及最终激活回执。

不得使用旧 UUID 或历史授权候选。

### 5.3 正式源码最小激活

只允许进行新 Wave 必需的身份常量接续。

涉及：

- APPROVED_WAVE_ID。
- APPROVED_SCOPE_PATH。
- APPROVED_POLICY_SHA256。
- 原合同要求的其他必要固定身份绑定。

正式批准路径必须继续通过当前仓库位置动态推导。

保持：

```python
REPO_ROOT = Path(__file__).absolute().parents[1]

APPROVAL_ROOT = (
    REPO_ROOT.parent
    / (REPO_ROOT.name + ".codex_tmp")
    / "factor02_approvals"
)
```

根据新 Wave ID 推导唯一批准文件路径。

禁止：

- 新增机器专属绝对路径。
- 新增环境变量授权入口。
- 新增CLI授权覆盖。
- 增加绕过正式批准的模式。
- 恢复旧授权文件。
- 修改安全函数以适配新Wave。

正式固定策略继续沿用：

`14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`

必须实际核验策略内容与哈希一致。

若当前正式代码要求接续其他镜像策略绑定，严格复用已审阅的同一策略，不得变更策略内容。

### 5.4 源码完整性合同接续

因正式身份常量变化，必须形成新的源码完整性版本。

建议：

`docs/acceptance/factor02_measurement_sources_v12.json`

要求：

1. 历史v1–v11全部保持原字节。
2. 原 AST v1及当前已审阅v2保持原字节。
3. 当前v11源码身份作为固定历史基准保存。
4. v12仅接续本次实际激活所需源码哈希。
5. 全部187个安全保护函数AST保持不变。
6. 仅允许已经声明的模块级身份及来源常量变化。
7. 保留全部历史合法函数变更记录。
8. 所有安全合同继续通过。
9. 静态完整性合同保持 `execution_authorized=false`。

必须证明：

源码激活仅允许本次唯一新 Wave 进入后续正式批准验证，不代表已经取得实际执行许可。

不允许以修复测试为理由重新计算或替换历史函数保护摘要。

如果需要修改安全函数本身，停止并提交审阅，不扩大本次激活范围。

### 5.5 保留原启动整改

必须确认上一轮修复原样保持：

- Git共享30秒有限预算。
- core.autocrlf固定口径。
- 330秒安全退出预留。
- HEAD及完整dirty检查。
- 冻结业务diff检查。
- .env拒绝机制。
- 安全异常报告。
- 真实PG就绪机制。
- 真实Lease及ResourceGuard。
- 原事务和Publication规则。

不得修改实际业务算法、数据库迁移、依赖、Docker配置或CI工作流。

---

## 六、阶段A：工程验证及提交

### 6.1 定向验证

至少覆盖：

- 新Wave唯一身份。
- 新批准路径正确性。
- 未部署批准文件时拒绝执行。
- 旧Wave拒绝。
- 错误Wave拒绝。
- 错误SHA拒绝。
- 错误策略拒绝。
- 旧授权凭证拒绝。
- 过期授权拒绝。
- 原App启动整改。
- 跨平台安全合同。
- 187个函数AST保护。
- v1–v12源码完整性。
- 原有Lease撤销及退出逻辑。

保持现有181项定向测试及全部历史测试。

如需修改与当前关闭状态相关的测试，必须保留原负向保护语义，并新增新激活状态对应的正式拒绝测试。

### 6.2 静态检查

执行：

- git diff --check。
- Python语法检查。
- Ruff。
- 修改文件范围检查。
- 历史合同保护。
- 源码哈希检查。
- AST保护差异检查。
- 新增机器路径扫描。

### 6.3 GitHub Actions

提交并推送激活代码后，执行正常的最终 SHA 工程CI。

必须确认四条工作流：

- Main CI。
- A4-1。
- A4-2。
- Publication V1.3。

验收要求：

- 四条CI均对应同一最终激活SHA。
- 四条全部SUCCESS。
- 完整pytest零失败、零错误。
- 原8967个去重测试节点无无故删除。
- 无新增skipped或xfail。
- 覆盖率满足原项目门槛。
- Main全部必要工程步骤通过。

不要重新运行基线 `91acc701...` 的CI。

不要反复提交仅用于填写CI结果的文档。

如CI失败，获取实际失败节点并停止，不盲目重跑。

### 6.4 阶段A交付

提交：

```text
ACTIVATION_RECEIPT.md
ACTIVATION_RECEIPT.json
SOURCE_PROTECTION_VERIFICATION.json
FINAL_DIFF.patch
TARGETED_TEST_RESULTS.json
CI_FINAL_VERIFICATION.json
SHA256_MANIFEST.json
```

必须明确：

- 新Wave ID。
- 最终激活SHA。
- 固定策略。
- v12源码身份。
- 实际批准文件目标路径。
- 全部修改文件。
- 187函数AST不变。
- 四条CI结果。
- 当前授权尚未部署。
- 正式Launcher调用次数0。

阶段A最终状态：

```text
ACTIVATION = PASS
ENGINEERING_CI = 4/4_SUCCESS
FORMAL_APPROVAL_DEPLOYED = NO
FORMAL_LAUNCHER_CALLS = 0
WAVE_CONSUMED = NO
OVERALL_RESULT = WAVE03_ACTIVATION_REVIEW_READY
```

停止并提交 ChatGPT 独立审阅。

此时不要生成正式8小时授权候选，避免沟通期间过期。

---

## 七、阶段B：新鲜现场核验

阶段A通过独立审阅，负责人明确批准具体新Wave及最终激活SHA后，直接进入本阶段。

### 7.1 Docker现场

必须确认：

- Docker Engine实际运行。
- Docker context正确。
- APP及PG17固定镜像存在。
- 镜像实际ID符合已审阅策略。
- 镜像架构linux/amd64。
- 无其他活动正式实验。
- 新Wave不存在容器、数据卷或已消费记录。

固定 APP 镜像：

`sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696`

固定 PG 镜像：

`sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536`

不得下载、构建、升级或替换正式镜像。

上次审阅时 Docker Engine未运行。

若本次仍未运行，明确报告负责人需要启动Docker，不得反复进行无效检测或擅自重启Docker。

### 7.2 宿主资源

保持原门槛：

| 项目 | 最低要求 |
|---|---:|
| Windows可用内存 | 10GiB |
| Docker内存容量 | 9GiB |
| Docker CPU | 4核 |
| 主证据卷剩余空间 | 8GiB |
| 备用证据卷剩余空间 | 1GiB |
| Medium启动所需磁盘空间 | 40GiB |

继续核验：

- Docker VHDX实际文件身份。
- VHDX逻辑及实际分配大小。
- 主备物理磁盘独立性。
- 文件及目录路径安全。
- 重解析点及符号链接风险。
- 固定解释器路径、版本及身份。

不得使用历史资源采样代替当前现场。

不得擅自关闭用户应用、调整Docker配置、清理磁盘或安装宿主依赖。

### 7.3 历史资源保护

根据已有回执，预期历史资源为：

- 原历史及失败实验容器19个。
- App启动诊断容器2个。
- 合计21个容器。
- 历史数据卷14个。

该数字仅作为待核验历史基准，不作为实时事实。

以实际Docker现场和历史ID清单核验为准。

不得删除、重启或复用历史容器及数据卷。

全部原始证据、历史批准、stash及backup refs必须保持。

禁止执行 docker system prune。

---

## 八、阶段B：聊天委托授权

### 8.1 授权原则

沿用已实际验证成功的授权方式：

```text
authorization_source = OWNER_CHAT
deployment_executor = CODEX_DELEGATED
owner_authorization = EXPLICIT
manual_owner_terminal_input = false
```

负责人通过聊天批准：

- 新Wave ID。
- 最终激活SHA。
- 本任务书固定实验范围。
- 资源预算。
- 时间预算。
- Codex代部署授权。
- 连续执行CP-D至CP-H。

Codex记录实际授权原文、来源及接收时间。

不要求负责人亲自执行终端命令。

不得自行批准超出上述范围的事项。

### 8.2 正式候选生成

负责人明确批准且新鲜现场核验通过后，才生成最终正式候选。

包括：

- OWNER_SCOPE_PROPOSAL.json。
- OWNER_DEPLOY_SCOPE.py。
- OWNER_DEPLOY_COMMAND.txt。
- APPROVAL_PLAN.json。
- OWNER_DELEGATION_DECISION.md。
- OWNER_DELEGATION_RECEIPT.json。
- 最终现场核验报告。
- SHA256清单。

候选必须绑定：

- 本次新Wave ID。
- 最终激活SHA。
- 冻结业务SHA。
- 固定策略SHA256。
- 固定镜像。
- 实际执行目录。
- 主备证据目录。
- VHDX及物理磁盘身份。
- 固定时间和资源范围。

### 8.3 复用部署工具

直接复用 Wave-02 已实际验证成功的委托部署逻辑。

保留原执行函数及全部安全行为：

- 排他创建。
- 文件完整写入。
- fsync。
- 只读属性。
- 原子发布。
- 禁止覆盖。
- 正式authorize双重校验。
- 文件身份校验。
- 链接及重解析点拒绝。
- 时间不足时HOLD。
- 失败证据保留。

只允许接续必要的固定身份绑定：

- 新Wave ID。
- 新最终SHA。
- 实际批准路径。
- 候选摘要。
- scope摘要。
- expires_epoch。

不修改原已审阅部署函数。

不得重新开发授权框架或通用辅助工具。

### 8.4 时间门禁

正式Wave总预算：

28800秒，即8小时。

正式批准部署前：

剩余时间不少于28320秒。

正式Launcher调用前：

剩余时间不少于28200秒。

保留原120秒批准发布及交接预留。

候选生成后，Codex根据负责人明确委托立即完成部署及APPROVE确认。

无需再次等待负责人手动操作。

不得：

- 自动续期。
- 重置时间预算。
- 提前生成即将过期的候选。
- 将旧候选重新绑定到新SHA。
- 在部署失败时覆盖原批准文件。

### 8.5 实际批准验证

必须确认：

- 正式批准文件存在。
- 文件只读。
- owner_approved=true。
- scope摘要正确。
- 最终SHA正确。
- 新Wave ID正确。
- 固定策略正确。
- 实际authorize通过。
- 剩余时间满足门槛。
- 当前Wave仍未消费。
- 现场资源仍然符合要求。

所有条件通过后：

`OWNER_DELEGATED_DEPLOYMENT_PASS`

立即执行唯一一次正式Launcher。

---

## 九、第三次正式实验资源合同

### 9.1 总体资源预算

| 资源 | 授权上限 |
|---|---:|
| 新PG17容器 | 1个 |
| 新独占PG数据卷 | 1个 |
| 串行App容器 | 9个 |
| 同时运行实验容器 | 2个 |
| 新镜像 | 0 |
| 新网络 | 0 |
| 公开端口 | 0 |
| 额外Swap | 0 |
| 正式Launcher调用 | 1次 |
| Wave总时间 | 28800秒 |
| VHDX逻辑增长 | 8GiB |
| VHDX实际增长 | 8GiB |
| 证据总预算 | 256MiB |

### 9.2 App容器

- CPU：2核。
- 内存：4GiB。
- UID/GID：10001:10001。
- 只读根文件系统。
- CapDrop ALL。
- no-new-privileges。
- private PID。
- private cgroup。
- 工作区只读挂载。
- 执行身份只读挂载。
- 合成凭据只读挂载。
- 受控证据目录读写。
- 有限tmpfs。
- 仅共享本Wave独占PG网络。

保留所有原正式安全参数。

### 9.3 PG17容器

- CPU：2核。
- 内存：3GiB。
- Network=none。
- 无公开端口。
- 全新独占数据卷。
- shared_buffers=512MiB。
- work_mem=4MiB。
- max_connections=20。
- autovacuum=on。
- listen_addresses=127.0.0.1。

使用全新合成数据库及凭据。

禁止访问：

- 用户现有stock_db。
- 云端PostgreSQL。
- 生产数据库。
- TuShare。
- 其他真实数据服务。

本轮只验证合成数据下的真实业务计算链路。

---

## 十、CP-D：完整真实运行准入

CP-D作为首轮Smoke的正式准入阶段执行。

不得创建额外诊断容器。

### 10.1 PG17真实服务就绪

必须使用正式已经修复的 Host.ready()。

验证：

- 固定PG镜像。
- 实际容器身份。
- 正式PID 1。
- TCP服务。
- SQL服务。
- PostgreSQL 17版本。
- marker。
- system_identifier。
- 数据库配置及身份。

保持：

- PG就绪最多60秒。
- 单Docker命令最多5秒。
- 原绝对截止时间。
- 330秒退出预留。

不得退回只使用pg_isready的旧准入方式。

### 10.2 App启动验证

必须实际确认：

- App容器正常运行。
- 原Git检出检查通过。
- 固定30秒共享Git预算生效。
- core.autocrlf口径正确。
- 原App启动ValueError未再次发生。
- 实际运行身份及权限正确。
- 数据库及凭据身份正确。
- 原证据目录及挂载检查通过。

记录现有机制能够提供的安全错误码、阶段及源码位置。

如果App再次异常退出，优先定位App自身的第一失败证据，不将后续Docker采样错误误认作根因。

不得输出敏感异常原文、数据库连接串或凭据。

### 10.3 完整collect

实际验证：

- App及PG身份。
- CPU、内存、磁盘。
- 网络及挂载隔离。
- 真实数据库身份。
- Alembic迁移及schema。
- 业务执行者身份。
- 合成输入。
- 输出位置。
- ResourceGuard全部必要条件。

保持原监控合同：

- 单Docker命令最多5秒。
- 共享采样截止10秒。
- 常规资源采样间隔5秒。
- 观测新鲜度上限10秒。
- 数据库观察30秒合同。
- 心跳90秒合同。
- 330秒退出预留。

不新增高频监控工具。

### 10.4 ADMITTED Lease

只有真实完整collect及ResourceGuard全部通过后，才允许正式监督器签发ADMITTED Lease。

必须保存实际Lease证据。

禁止：

- Mock替代。
- 手工签发。
- 历史Lease复用。
- 跳过真实准入。
- 在未获得有效Lease前执行业务根任务。

CP-D全部通过后，直接执行首轮Smoke。

---

## 十一、CP-E至CP-G：九轮真实性能测量

### 11.1 固定实验规模

| Arm | 规模 | 股票数 | 请求交易日 | Raw输入行数 |
|---:|---|---:|---:|---:|
| 1 | Smoke | 10 | 23 | 6650 |
| 2 | Smoke | 10 | 23 | 6650 |
| 3 | Smoke | 10 | 23 | 6650 |
| 4 | Small | 50 | 23 | 33250 |
| 5 | Small | 50 | 23 | 33250 |
| 6 | Small | 50 | 23 | 33250 |
| 7 | Medium | 150 | 64 | 105900 |
| 8 | Medium | 150 | 64 | 105900 |
| 9 | Medium | 150 | 64 | 105900 |

全部串行执行。

保留：

- 250交易日预热。
- 430自然日支撑范围。
- 原13/13/15计算块。
- 原冻结合成数据生成规则。
- 原六项false参数。
- evaluate_signals=false。
- 原core theme限制。
- 原事务及Publication规则。

不得缩小实验规模或变更业务口径。

### 11.2 时间预算

| 规模 | 单轮上限 | 业务根任务上限 |
|---|---:|---:|
| Smoke | 1800秒 | 900秒 |
| Small | 2700秒 | 1800秒 |
| Medium | 4500秒 | 3600秒 |

九轮单臂最大预算合计27000秒。

Wave整体不得超过28800秒。

容器创建、启动、准入、业务计算、清理及退出均计入正式预算。

不得暂停、延长或重置预算。

### 11.3 数据增长预算

| 规模 | 数据库增长 | VHDX逻辑及实际增长 |
|---|---:|---:|
| Smoke | 512MiB | 各1GiB |
| Small | 1GiB | 各2GiB |
| Medium | 2GiB | 各4GiB |

整个Wave累计VHDX逻辑及实际增长分别不得超过8GiB。

### 11.4 有效样本要求

单轮必须同时满足：

- 真实准入通过。
- ADMITTED Lease有效。
- 业务根任务真实完成。
- Job=SUCCESS。
- Publication=PUBLISHED。
- 事务提交确认。
- 输入身份匹配。
- 性能证据完整。
- 资源监督证据完整。
- 无预算突破。
- 独占业务数据库清理确认。
- App安全退出。
- 主证据持久化及读回确认。

同规模全部完成后，还必须进行输出等价验证。

不能仅根据容器退出码0认定有效样本。

不能将未确认的备用证据计为有效样本。

### 11.5 连续执行

Smoke三轮通过后，直接进入Small。

Small三轮通过后，直接进入Medium。

不需要负责人逐轮批准。

任一必要门禁失败：

- 停止后续轮次。
- 保留已取得的实际有效样本。
- 保留全部失败证据。
- 撤销Lease。
- 安全退出。
- 封闭已消费Wave。

禁止：

- 补轮。
- 重试正式Launcher。
- 更换Wave后自动重跑。
- 修改代码后继续本次正式实验。
- 启动额外诊断容器。

---

## 十二、性能测量重点

本次核心目标是为后续业务性能优化提供真实依据。

优先复用现有性能采集能力。

重点记录实际可取得的：

| 阶段 | 指标 |
|---|---|
| 原始数据读取 | 行数、耗时、吞吐量 |
| 预热窗口准备 | 历史数据量及耗时 |
| 因子计算 | 计算耗时、各阶段耗时 |
| 候选准备 | 候选数量及处理耗时 |
| 候选检查 | SQL次数及累计耗时 |
| 候选写入 | 批次数量、写入耗时 |
| 数据库事务 | 事务耗时及提交情况 |
| Publication | 实际发布耗时 |
| CPU | 实际CPU消耗 |
| 内存 | 峰值及增长 |
| 磁盘 | 数据库和VHDX增长 |
| 监督机制 | 实际准入及监控开销 |

特别验证历史性能假设：

每500行候选批次重复查询已存在和已发布记录，是否为当前实际主要性能瓶颈。

必须由本轮真实证据支持。

没有采集到的指标标记NOT_MEASURED。

不为了获得某项暂时缺失指标，在正式运行中临时修改代码或增加监控工具。

---

## 十三、实际进度及连接中断处理

必须维护可查询的正式执行状态。

至少包含：

```text
CURRENT_CP
WAVE_ID
CURRENT_ARM
CURRENT_SCALE
COMPLETED_ARMS
VALID_SAMPLES
BUSINESS_ROOT_RUNS
WAVE_ELAPSED
REMAINING_BUDGET
CURRENT_RESOURCE_STATUS
LAST_ARM_RESULT
SAFE_EXIT_STATUS
```

进度必须来自实际运行证据。

远程连接、Codex界面、ChatGPT会话或终端连接中断时：

1. 不直接认定原任务停止。
2. 恢复连接后只读检查原Launcher。
3. 检查原容器、进程及运行证据。
4. 如果原任务仍运行，不启动第二个任务。
5. 如果原任务已结束，读取正式退出结果。
6. 如果状态未知，保持HOLD，不重复消费授权。

不得因为连接中断产生重复实验。

---

## 十四、CP-H：真实性能基线分析

### 14.1 三组性能统计

分别形成Smoke、Small、Medium的正式统计。

包括：

- 有效样本数。
- 最小耗时。
- 最大耗时。
- 中位耗时。
- 数据读取耗时。
- 因子计算耗时。
- 候选检查及写入耗时。
- SQL执行次数及累计耗时。
- 事务及Publication耗时。
- Raw行吞吐量。
- CPU和内存。
- 数据库及磁盘增长。
- 实际监督开销。

业务耗时与容器创建、准入、清理耗时分开统计。

不足三个有效样本的规模，不形成完整正式中位数基线。

### 14.2 性能瓶颈TOP5

形成：

| 排名 | 瓶颈阶段 | 实际耗时 | 耗时占比 | 实测证据 | 根因级别 | 优化建议 |
|---|---|---|---|---|---|---|

根因级别：

- CONFIRMED。
- SUSPECTED。
- UNCONFIRMED。
- NOT_MEASURED。

不足五项可确认瓶颈时，只报告实际能够确认的数量。

不得编造数据。

不得重复累计嵌套耗时。

### 14.3 FACTOR-03建议

针对真实瓶颈分别给出：

1. 问题描述。
2. 实际测量证据。
3. 对应业务文件及函数。
4. 建议修改方向。
5. 预计收益及估算依据。
6. 数据正确性风险。
7. 事务及发布风险。
8. 输出等价性要求。
9. 后续性能对比验证计划。

本轮只提出建议，不实施业务优化。

---

## 十五、治理文档及证据归档

阶段A需要更新：

- PROJECT_STATUS.md。
- PROJECT_ROADMAP.md。
- DECISION_LOG.md。
- docs/tasks/README.md。
- 新增第三次正式Wave任务归档文档。

阶段B正式执行期间保持最终激活SHA不变。

不得为记录实验进度临时修改仓库。

实验进度、授权及原始测量结果保存于仓库外独立证据目录：

`BIZ_PERF_FACTOR_02_LIVE_BASELINE_WAVE_03`

最终形成治理更新建议，在独立审阅通过后纳入后续必要提交。

不得将敏感授权文件、数据库凭据、真实物理磁盘身份提交至Git仓库。

保留原有全部历史证据。

---

## 十六、最终交付物

至少包括：

```text
ACTIVATION_RECEIPT.md
ACTIVATION_RECEIPT.json
CI_FINAL_VERIFICATION.json

OWNER_DELEGATION_RECEIPT.json
APPROVAL_PLAN.json
CP_C_PREFLIGHT_REPORT.md
CP_D_ADMISSION_RECEIPT.json

EXECUTION_RECEIPT.md
EXECUTION_RECEIPT.json

BASELINE_SUMMARY.json
BASELINE_SUMMARY.csv
OUTPUT_EQUIVALENCE_REPORT.json
PERFORMANCE_TOP5.md
NEXT_FACTOR03_PROPOSAL.md

DOCKER_RESOURCE_RECEIPT.json
HISTORICAL_PROTECTION_REPORT.json
GOVERNANCE_UPDATE_PROPOSAL.md
SHA256_MANIFEST.json
```

允许复用现有等效证据格式。

不为了输出上述文件额外开发通用工具。

最终回执必须明确：

- 实际正式Launcher调用次数。
- 实际业务根任务次数。
- 每轮实验状态。
- 有效性能样本数量。
- 实际性能数据。
- 资源消耗。
- 输出等价性。
- 安全退出。
- 历史资源保护。
- 下一阶段具体优化建议。

---

## 十七、最终验收分级

### A. BASELINE_REVIEW_READY

必须满足：

```text
ENGINEERING_CI = 4/4_SUCCESS
INDEPENDENT_ACTIVATION_REVIEW = PASS

OWNER_DELEGATED_DEPLOYMENT = PASS

CP_C = PASS
CP_D = PASS
CP_E = PASS
CP_F = PASS
CP_G = PASS
CP_H = COMPLETE

SMOKE_VALID_SAMPLES = 3/3
SMALL_VALID_SAMPLES = 3/3
MEDIUM_VALID_SAMPLES = 3/3
VALID_PERFORMANCE_SAMPLES = 9/9

OUTPUT_EQUIVALENCE = PASS
RESOURCE_BUDGET_BREACH = NO
PRIMARY_EVIDENCE = CONFIRMED
SAFE_EXIT = CONFIRMED

FORMAL_LAUNCHER_CALLS = 1
PERFORMANCE_BASELINE = MEASURED
READY_FOR_FACTOR03_REVIEW = YES

OVERALL_RESULT = BASELINE_REVIEW_READY
```

### B. PARTIAL_BASELINE

已取得部分真实有效样本，但不足9/9。

保留实际性能数据及失败证据。

不自动补轮或创建新Wave。

### C. ADMISSION_HOLD

未完成真实CP-D准入。

必须提供：

- 第一失败阶段。
- 具体安全错误码。
- 可取得的源码位置。
- 实际触发条件。
- 原始安全证据。
- Lease及Wave状态。
- 资源及退出状态。

不得将连带异常直接认定为根因。

### D. OWNER_AUTHORIZATION_HOLD

正式批准未部署、已过期或现场条件不满足。

不得创建正式运行资源。

### E. ENGINEERING_CI_HOLD

阶段A最终激活SHA工程CI未通过。

不得生成正式批准或调用Launcher。

### F. EXECUTION_BOUNDARY_FAIL

发生授权越界、资源突破、历史资源破坏或敏感信息泄露。

立即停止并保留现场。

---

## 十八、负责人授权及停止条件

负责人批准本任务书阶段A：

- 新Wave身份生成。
- 最小正式源码身份激活。
- v12源码合同接续。
- 必要测试和治理文档更新。
- Git提交及推送。
- 既有四条工程CI。

阶段A完成后，提交ChatGPT独立审阅。

阶段B必须在独立审阅通过，并取得负责人对具体新Wave、最终激活SHA及固定实验范围的明确聊天批准后开始。

负责人允许Codex在阶段B按照明确委托完成正式授权部署及APPROVE确认，不需要负责人亲自操作PowerShell。

正式授权通过后，连续完成CP-D至CP-H。

本轮完成后停止并提交ChatGPT独立审阅。

不得自动进入FACTOR-03。

继续保持：

```text
S3/S4 = BLOCKED
W05 = HOLD_REAL_EXECUTION
C2 = NOT_ADMITTED
R1 V4 execution_authorized = false
PERFORMANCE_OPEN
```

即使本轮9/9全部成功，也仅代表隔离合成性能基线完成。

不代表百万级数据性能验收通过。

不代表业务性能已经提升30%。

后续正式性能目标仍为：

百万级输入、1/3/12个月规模、优化前后各至少三次配对测量、整链中位数性能提升至少30%，并保持业务输出等价。

**本轮核心原则：在已完成的工程整改基础上，实际执行因子计算，取得真实性能数据，结束长期准备性工程阶段。**
## 阶段A实际接续记录（2026-12-08）

新Wave 16e42bfe-b412-4e0b-b6fc-501fefcb8606。基线91acc701三处Git一致且CLEAN；策略内容匹配，v11七项哈希匹配，两旧Wave blocked标记保持。当前仅最小常量激活及v12、必要测试适配；安全函数不改。Docker清单返回失败，实时资源身份待阶段B新鲜核验，未启停或创建资源。阶段A最终CI和独立审阅PENDING_AT_COMMIT；实际结果见仓库外ACTIVATION_RECEIPT，不将旧SHA结果归于新提交。未生成正式期限/批准/运行目录，Launcher0、业务0、样本0/9。

提交前验证：187项标准库定向通过（原181保留、新增6）；FACTOR-02离线pytest 239通过；治理/历史冻结81通过，保留原警告及全部负例。8模块187函数与91acc701 AST逐项相同，1723份非修改tracked文件及425份上轮证据原字节匹配，路径/语法/diff检查通过。宿主无Ruff且Docker当前不可访问，不安装依赖或创建检查容器；Ruff与完整pytest由本次新SHA既有CI完成，当前仍PENDING。初次治理误用无conftest入口及unittest收集pytest函数为0的结果保留，已按原fixture/安全插件和正确pytest入口验证，不修改测试规避。
