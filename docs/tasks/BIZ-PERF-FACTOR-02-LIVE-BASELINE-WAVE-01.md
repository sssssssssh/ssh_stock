# BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01

## 当前实施登记（2026-12-05）

唯一主任务BIZ-PERF-FACTOR-02；当前CP-B / SOURCE_ACTIVATED / CI_PENDING。
负责人已明确接受第4.2节镜像来源与正式Windows运行域限制，批准第4.5节三个常量及v7接续；
另批一次1CPU/2GiB、180秒含60秒退出、network=none、UID/GID10001、RO/CapDropALL/NNP的Ruff容器。
实际Ruff0.16.4全目录无缓存PASS，7.204秒，两类VHDX增长0，容器停止保留；120项标准库测试通过。
当前v7仅OFFLINE_INTEGRITY_ONLY；v1-v6原manifest及原Git身份保持。
新增来源篡改及缺失独立scope拒绝检查，默认关闭负例显式None隔离，原安全断言保持。
本轮最终SHA完整CI及独立审阅尚未取得；不得将57abe299的8903/1/90.04%归于新提交。
新Wave未启动，Launcher调用未消费，业务根0、样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。
批准文件未部署；须严格遵守第5.5节独立审阅及负责人独立部署顺序，Codex不自行批准信任根。
原始证据LOCAL_ONLY。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4无执行权、
PERFORMANCE_OPEN保持；不进入FACTOR-03。以下任务书原文的“当前None”描述下发时基线，
本节仅登记后续明确批准和实际实施，不改写当时状态或放宽任何运行要求。

---

## 负责人任务书原文（实施范围与正式验收要求）

# BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01
# 正式因子计算性能基线测量任务书

## 一、任务目标

接续CI-EXECUTION-RECOVERY-01最终独立审阅结论：

CHATGPT_REVIEW = REVIEW_PASS。

当前工程准备阶段已通过验收。

本轮正式开展隔离合成数据因子计算性能基线实验。

核心目标：

1. 完成正式镜像策略及新Wave授权接续。
2. 完成最终执行SHA完整工程验收。
3. 实际验证Windows宿主、Docker、PG17及业务执行环境。
4. 完成真实CP-D运行准入。
5. 完成Smoke、Small、Medium各三次有效性能测量。
6. 获取业务阶段、SQL、事务、资源消耗及发布链路真实性能数据。
7. 输出TOP5实际性能瓶颈。
8. 为FACTOR-03业务代码性能优化提供可靠依据。

不再主动开展新的性能辅助工具、准入框架、诊断框架或通用资源管理工具开发。

本轮只测量，不实施因子计算算法优化。

执行模型：GPT-6.1-sol / High，禁止使用ASTRA。

## 二、当前正式工程基线

项目：ssh_stock。

仓库：sssssssssh/ssh_stock。

仓库可见性：Public。

分支：master。

本地目录：

`S:\work\project\ssh_stock`

当前工程验收SHA：

`57abe299342345a65585ea91ef7cd9b48f712969`

冻结业务SHA：

`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`

### 2.1 已通过的四条CI

| 工作流 | Run ID | Attempt | 结果 |
|---|---:|---:|---|
| Main CI | 47485263149 | 2 | SUCCESS |
| A4-1 | 47485263175 | 2 | SUCCESS |
| A4-2 | 47485263314 | 2 | SUCCESS |
| Publication V1.3 | 47485263150 | 2 | SUCCESS |

完整pytest：

- 8903 passed。
- 0 failed。
- 0 errors。
- 1原有skipped。
- 覆盖率90.04%。
- 耗时2791.82秒。
- Main test全部63个步骤通过。
- 最终聚合Job 145715406967通过。

安全JUnit SHA256：

`4fafabc725dd235fc221d457567df28fa3c7c87d7e9c0821201410bee9343c03`

ChatGPT已独立核验：

- 原8892个测试节点全部保留。
- 新增12个测试节点全部通过。
- 8904个唯一测试节点。
- 原测试结果无变化。
- 本轮70份证据SHA256全部匹配。
- HEAD、origin/master、GitHub master一致。
- 冻结backend/config/migrations不变。
- 工作区CLEAN。

### 2.2 已关闭的准备性整改

以下不再重复开发：

- Worker稳定性整改。
- PG17稳定性整改。
- RSS兼容性整改。
- Docker基础诊断。
- 独立备用物理卷验证。
- Lease身份绑定。
- 根任务启动保护。
- Wave及arm截止时间保护。
- 正式启动器。
- 历史证据目录所有权。
- Launcher及Supervisor备用持久化。
- 最终回执真实性。
- 批准路径绑定。
- Ruff预检。
- GitHub Actions执行恢复。

历史偶发故障的精确原因仍有未确认项，不因当前CI通过而追溯性宣称全部根因已修复。

## 三、执行前必读资料

完整阅读：

- AGENTS.md。
- PROJECT_CHARTER.md。
- PROJECT_STATUS.md。
- PROJECT_ROADMAP.md。
- PROJECT_RULES.md。
- DECISION_LOG.md。
- docs/tasks/README.md。
- docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md。
- docs/acceptance/factor02_measurement_sources_v6.json。
- FIX-05任务书及回执。
- 正式启动器及运行合同。

当前正式源码：

- scripts/factor02_wave_launcher.py。
- scripts/factor02_runtime_contract.py。
- scripts/factor02_supervisor.py。
- scripts/factor02_measurement.py。
- scripts/business_recalc_measure.py。
- scripts/business_sql_snapshot.py。

上一轮最终证据：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_CI_EXECUTION_RECOVERY_01\`

重点读取：

- receipt/EXECUTION_RECEIPT.md。
- receipt/EXECUTION_RECEIPT.json。
- receipt/SHA256_MANIFEST.json。
- LIVE_BASELINE_APPLICATION.md。
- GOVERNANCE_UPDATE_PROPOSAL.md。
- CI_EXECUTION_RECOVERY_REPORT.md。
- verification/main-junit-verification.json。
- verification/engineering-matrix.json。
- verification/completion-protection.json。
- ci/excluded-artifacts.json。

本轮以现有正式运行合同为准。

任务书中的历史资源数据仅作为核验参考，不代替新鲜现场证据。

## 四、CP-A：正式镜像策略及波次批准

### 4.1 固定候选镜像

App镜像：

`sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696`

PG17镜像：

`sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536`

候选策略SHA256：

`14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`

固定平台：

linux/amd64。

实际PG版本历史核验为17.12。

实际App Python版本历史核验为3.12.14。

必须重新读取实际固定镜像身份，不使用可漂移的latest标签。

禁止：

- Docker pull。
- Docker build。
- Docker tag。
- Docker commit。
- 替换固定镜像。
- 修改现有候选策略内容。

### 4.2 镜像风险边界

当前固定镜像的本地身份、实际诊断及部分运行合同已经核验。

但仍存在以下未完全核验内容：

- 完整历史构建来源。
- 完整依赖供应链来源。
- Registry manifest对应关系。
- 正式业务App实际Windows挂载权限。
- 正式Windows运行域完整collect。

不能将固定本地Image ID等同于完整供应链认证。

负责人必须明确接受上述限定风险。

本次镜像使用范围仅为：

FACTOR02_SYNTHETIC_BASELINE_9。

不允许使用真实股票数据、生产数据库、真实凭据或其他项目数据。

### 4.3 公开仓库安全检查

当前仓库已为Public。

上一轮发现辅助CI工件：

Artifact ID 15935962641。

该工件存在凭据样式匹配，尚未确认真实凭据泄露。

在正式激活前进行一次限定范围核验：

1. 查明匹配内容是否来自明确的合成测试夹具。
2. 不输出匹配原文、真实凭据或签名下载URL。
3. 不将未经脱敏的原始工件重新上传或提交。
4. 如确认是真实凭据，立即停止并通知负责人进行撤销、轮换及工件处置。
5. 如果无法确认，记录UNCONFIRMED并提交负责人决定，不盲目认定安全。

同时检查本轮拟提交Diff中不存在：

- TuShare Token。
- 云端数据库凭据。
- 真实.env内容。
- 独立批准记录完整内容。
- 私有合成凭据。
- 真实主机物理磁盘唯一标识。

本项为限定风险检查，不扩展为新的通用安全扫描工程。

### 4.4 唯一新Wave

拟正式Wave ID：

`f129cd9d-a474-42b8-9f35-1e25a6052583`

该ID此前仅分配用于申请，尚未正式创建、消费或批准。

本轮不得恢复旧失败Wave。

不得使用旧Wave剩余预算。

本Wave仅允许执行一次正式Launcher调用。

任何准入失败、运行失败或中途终止，不得自动重新启动同Wave。

### 4.5 三个正式批准入口

当前源码：

```python
APPROVED_POLICY_SHA256 = None
APPROVED_WAVE_ID = None
APPROVED_SCOPE_PATH = None
```

取得负责人明确策略激活授权后，按正式合同激活：

```python
APPROVED_POLICY_SHA256 = (
    "14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c"
)

APPROVED_WAVE_ID = (
    "f129cd9d-a474-42b8-9f35-1e25a6052583"
)

APPROVED_SCOPE_PATH = (
    "S:/work/project/ssh_stock.codex_tmp/"
    "factor02_approvals/"
    "f129cd9d-a474-42b8-9f35-1e25a6052583.json"
)
```

实际变量位置以当前源码为准。

只允许进行上述必要激活及相应源码身份接续。

禁止修改CANDIDATE_POLICY内容来制造新的策略摘要。

不得通过CLI参数、环境变量、Mock、临时补丁或运行时monkey patch绕过三个正式批准入口。

静态CP-D sidecar仍保持离线检查职责，不能将静态条件匹配当成正式运行授权。

## 五、CP-B：最终执行SHA及治理归档

### 5.1 最小修改范围

优先仅修改：

- scripts/factor02_runtime_contract.py。
- scripts/factor02_wave_launcher.py。
- scripts/factor02_cpd_admission.py中的必要来源身份接续。
- 新版本源码身份合同。
- 正式任务及治理文档。

保留v1至v6全部历史manifest及源码身份。

如激活导致固定来源变化，建立新版本v7源码合同。

不修改：

- backend业务计算源码。
- config正式业务配置。
- migrations。
- 因子公式。
- 数据口径。
- 依赖版本。
- CI工作流。
- ci_status_summary.py。
- 原Lease安全规则。
- ResourceGuard全部阈值。
- 原性能规模及预算。

### 5.2 治理文档统一更新

本轮统一归档CI-EXECUTION-RECOVERY-01已经通过的结果。

更新：

- PROJECT_STATUS.md。
- PROJECT_ROADMAP.md中的必要当前状态指针。
- DECISION_LOG.md。
- docs/tasks/README.md。
- docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md。

新增：

`docs/tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01.md`

保持唯一主任务：

BIZ-PERF-FACTOR-02。

记录：

- 57abe299四条CI全部通过。
- 完整pytest8903 passed。
- 覆盖率90.04%。
- ChatGPT独立审阅通过。
- 正式策略激活及负责人批准范围。
- 固定镜像来源限制。
- 新Wave一次性授权。
- 当前性能结果仍NOT_MEASURED。

不改写历史失败记录。

不提前填写新执行SHA尚未取得的CI结果。

### 5.3 实际Ruff预检

激活修改后仍须实际运行正式CI对应Ruff检查：

```bash
python -m ruff check --no-cache backend tests migrations scripts .github/actions
```

当前版本历史验证为0.16.4。

优先复用合法隔离检查环境。

如需新建检查容器，使用本轮单独批准的最小Ruff资源，不计入正式Wave九个App名额，但必须单独记录。

不得在宿主执行第三方Ruff或pytest。

### 5.4 集中提交及工程CI

建议提交说明：

`chore(factor02): activate reviewed synthetic baseline wave`

集中一次提交及推送。

不得强推。

新正式执行SHA必须重新通过：

- Main CI。
- A4-1。
- A4-2。
- Publication V1.3。

必须确认：

- 四条工作流绑定同一新执行SHA。
- 完整pytest实际通过。
- 原8903项通过范围全部保留。
- 原1项合法skip不变。
- Ruff通过。
- 数据库迁移通过。
- Compose构建通过。
- Worker及原子发布通过。
- 前端及浏览器通过。
- 最终聚合Job通过。

不能使用57abe299的旧CI结果代替激活后的执行SHA验收。

如果激活导致原默认关闭负例需要适配，只允许使用现有测试隔离方式显式验证关闭条件；不得删除、弱化真实拒绝断言。

任何必需CI失败，停止于CP-B，不部署正式批准记录、不创建正式实验资源。

### 5.5 独立批准记录部署顺序

必须严格遵循：

1. 负责人批准有限策略激活。
2. 完成正式源码激活。
3. 提交并取得最终执行SHA。
4. 最终执行SHA四条CI通过。
5. 完成独立审阅。
6. 进行新鲜现场身份核验。
7. 向负责人提供最终Wave批准范围、执行SHA及明确授权截止时间。
8. 由负责人独立批准并部署只读批准记录。
9. 启动唯一正式Wave。

不得在最终SHA产生前部署正式批准记录。

不得让Codex根据自身候选执行记录自行生成、自行批准并自行部署信任根。

负责人批准和正式Launcher执行必须保持独立信任边界。

## 六、CP-C：正式现场准备

### 6.1 五个固定路径

源码目录：

`S:\work\project\ssh_stock`

主证据目录：

`S:\work\project\ssh_stock.codex_tmp\f129cd9d-a474-42b8-9f35-1e25a6052583\`

备用证据目录：

`D:\ssh_stock_factor02_fallback\f129cd9d-a474-42b8-9f35-1e25a6052583\`

私有身份目录：

`S:\work\project\ssh_stock.codex_tmp\factor02_private\f129cd9d-a474-42b8-9f35-1e25a6052583\`

Docker VHDX：

`S:\software\DockerData\DockerDesktopWSL\disk\docker_data.vhdx`

任何路径不一致，停止。

不自动回退C盘。

D盘仅允许作为明确批准的本Wave独立备用证据路径，不扩大为通用任务临时目录。

### 6.2 独立批准记录

固定位置：

`S:\work\project\ssh_stock.codex_tmp\factor02_approvals\f129cd9d-a474-42b8-9f35-1e25a6052583.json`

现有批准记录合同：

`factor02.approved-scope.v1`

必须满足：

- owner_approved=true。
- scope_sha256与正式scope摘要一致。
- 批准记录为独立部署的只读文件。
- 目录及文件不存在链接、junction或重解析点逃逸。
- 读取期间身份稳定。

scope必须精确绑定：

- wave_id。
- policy_sha256。
- business_sha。
- harness_sha。
- budget_seconds。
- resources。
- scope。
- expires_epoch。
- vhdx_identity。
- physical_disks。
- evidence。
- fallback。
- private。
- source。
- vhdx。

执行记录合同：

`factor02.wave-authorization.v1`

执行记录与独立批准记录分别存放，不提交Git。

执行记录中的scope_sha256必须对应独立批准范围，而不是通过修改待执行记录自行获得授权。

摘要使用现有runtime.digest()计算口径。

### 6.3 到期时间

现有authorize()要求：

```python
0 < expires_epoch - time.time() <= 8 * 3600
```

因此必须在最终执行SHA通过、现场准备完成之后，再由负责人明确选定正式运行授权起止时间。

最大授权窗口为8小时。

实际Wave截止取：

- Wave开始时间加8小时。
- 独立批准记录expires_epoch。

两者较早值。

不得提前数小时创建批准记录，再擅自刷新到期时间。

不得在实验过程中延长授权、暂停计时或重置预算。

### 6.4 目录所有权

仅在负责人明确批准后准备必要的上级目录。

本Wave三个最终目标目录必须在启动前不存在，由Launcher实际排他创建。

不得提前创建：

- 本Wave主证据最终目录。
- 本Wave备用证据最终目录。
- 本Wave私有身份最终目录。

发现已有目录，立即拒绝，不删除、不收养、不覆盖。

### 6.5 物理磁盘验证

重新核验：

- VHDX实际路径。
- VHDX卷GUID。
- device。
- inode。
- 逻辑大小。
- 实际分配大小。
- S盘物理磁盘身份。
- D盘物理磁盘身份。
- 主备卷物理独立性。
- 可用磁盘空间。

历史已经证明S盘与D盘位于不同物理磁盘，但必须取得本次新鲜证据。

不得仅根据盘符不同判定物理独立。

### 6.6 宿主及Docker预检

至少满足：

| 项目 | 最低门槛 |
|---|---:|
| 宿主可用内存 | 10GiB |
| Docker内存容量 | 9GiB |
| Docker CPU容量 | 4核 |
| 主证据卷可用空间 | 8GiB |
| 备用证据卷可用空间 | 1GiB |

同时保持原VHDX分规模启动空间门槛：

- Smoke：20GiB。
- Small：30GiB。
- Medium：40GiB。

运行停止空间门槛：

- Smoke：10GiB。
- Small：15GiB。
- Medium：20GiB。

以现有正式ResourceGuard实际严格条件为准。

核验Docker Engine可用、Linux容器模式、cgroup及全部固定镜像身份。

禁止为达到预检门槛而擅自清理、重启或修改Docker Desktop和WSL配置。

## 七、正式资源合同

本轮唯一允许的正式性能实验资源：

| 项目 | 上限 |
|---|---:|
| 新PG17容器 | 1 |
| 新独占PG数据卷 | 1 |
| 新App容器 | 最多9个 |
| 同时运行容器 | 最多2个 |
| 新镜像 | 0 |
| 新网络 | 0 |
| 公开端口 | 0 |
| 额外Swap | 0 |
| Wave总预算 | 8小时 |

### 7.1 App容器

保持固定策略：

- CPU：2核。
- 内存：4GiB。
- UID/GID：10001:10001。
- 只读根文件系统。
- CapDrop ALL。
- no-new-privileges。
- private PID。
- private cgroup。
- `/workspace`只读挂载。
- `/run/factor02-identity`只读挂载。
- 合成凭据只读挂载。
- `/evidence`受控读写。
- `/tmp`受限tmpfs。
- Network共享本Wave精确拥有的PG容器。

禁止挂载：

- Docker socket。
- 真实.env。
- 云端数据库凭据。
- 宿主其他项目。
- 用户个人文件。
- 真实生产数据。

### 7.2 PG17容器

- CPU：2核。
- 内存：3GiB。
- Network=none。
- 无公开端口。
- 新独占数据卷。
- shared_buffers=512MiB。
- work_mem=4MiB。
- max_connections=20。
- autovacuum=on。

使用本Wave新生成的合成凭据。

凭据不进入argv、普通日志、Git或公开CI工件。

不得连接现有stock_db或生产数据库。

### 7.3 历史资源保护

开工前实际核验原资源。

参考历史状态：

- 12个停止容器。
- 11个数据卷。

如本轮合法Ruff预检另建容器，应单独计数。

不得启动、清理、删除或复用历史实验容器及数据卷。

保留原stash、backup ref、pytest缓存及历史证据。

## 八、唯一正式Launcher调用

使用当前已经通过工程验收的正式入口：

`scripts/factor02_wave_launcher.py`

正式执行方式：

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"

py -3 -m scripts.factor02_wave_launcher --execute "<绝对路径的正式执行记录>"
```

执行记录必须通过全部原授权核验。

不得：

- 直接调用业务测量器绕过Launcher。
- 手动创建正式数据库模拟准入。
- 手动签发ADMITTED Lease。
- 关闭ResourceGuard。
- 修改计时器。
- 运行替代脚本模拟正式执行。
- 在生产环境进行验证。

本轮只允许一次正式Launcher执行。

如果Codex、终端或远程连接中断，先通过只读方式核验实际Launcher进程、容器和Wave状态。

不能因为界面中断就认定实际任务停止，更不能重新启动Wave。

如果执行状态无法确认，按原失联及人工接管合同处理，不自动补跑。

## 九、CP-D：真实运行准入

CP-D是本次正式Wave的一部分。

不单独创建新的诊断容器。

首个Smoke App完成正式身份核验及准入，通过后直接进入实际业务测量。

### 9.1 D0：宿主及资源身份

验证：

- 当前实际执行SHA。
- Git工作区状态。
- 固定策略摘要。
- 独立批准记录。
- Wave身份。
- 五个路径。
- VHDX实际身份。
- 独立物理备用卷。
- 可用资源。

### 9.2 D1：真实容器及PG身份

验证：

- App完整Container ID。
- PG完整Container ID。
- 固定Image ID。
- 平台及运行配置。
- 容器资源限制。
- 实际UID/GID。
- 实际挂载及权限。
- PG17实际就绪。
- 唯一数据库marker。
- PostgreSQL system_identifier。
- 唯一PG数据卷身份。
- 当前数据库集合。

镜像未定义HEALTHCHECK不能自动判定就绪。

必须实际完成现有数据库控制及就绪探针。

### 9.3 D2：真实完整collect

必须执行正式LiveObservation完整collect。

实际覆盖：

- 容器身份。
- Docker stats及RSS。
- PID/cgroup资源。
- 宿主RAM。
- VHDX逻辑及实际分配。
- PG控制身份。
- 数据库实际身份。
- 业务执行者证据。
- 实际迁移及schema合同。
- 任务输入身份。
- 完整资源门禁。
- 实际输出路径。
- 主备持久化可用性。

此前B阶段113项诊断及CI测试不能代替本次正式完整collect。

任何必要字段不可验证，停止准入。

### 9.4 D3：观察及截止时间

保持：

- 单Docker采样命令上限5秒。
- 共享采样截止10秒。
- 常规资源采样间隔5秒。
- 观测新鲜度上限10秒。
- 数据库观测原30秒合同。
- 任务心跳原90秒合同。
- 有限退出原330秒合同。
- 原观测开销目标不超过3%。

实际记录观察开销。

未测量时填写NOT_MEASURED。

不使用离线诊断耗时代替正式运行开销。

### 9.5 D4：真实Lease及业务根准入

只有实际身份、完整collect和ResourceGuard全部通过后，才允许正式监督器签发ADMITTED Lease。

必须精确绑定：

- Wave ID。
- Run ID。
- 业务SHA。
- Harness SHA。
- App ID。
- PG ID。
- App及PG镜像。
- 策略摘要。
- 执行配置摘要。
- marker。
- system_identifier。
- 硬截止时间。

执行者必须实际核验Lease。

缺失、陈旧、撤销、身份不匹配或过期Lease全部Fail-Closed。

业务根任务启动前必须取得真实ADMITTED。

不能将诊断Lease、Mock Lease或静态检查通过当成正式准入。

CP-D通过后，按原Wave预算直接进入CP-E。

不需要逐轮重新申请批准。

## 十、CP-E至CP-G：九轮正式性能测量

### 10.1 固定实验规模

| 阶段 | 股票数 | 请求交易日 | Raw输入行数 | 执行次数 |
|---|---:|---:|---:|---:|
| Smoke | 10 | 23 | 6650 | 3 |
| Small | 50 | 23 | 33250 | 3 |
| Medium | 150 | 64 | 105900 | 3 |

总计：

9个正式arm。

全部串行执行。

保持：

- 250交易日预热。
- 430自然日支撑范围。
- 13/13/15计算块。
- 原冻结合成价格规则。
- 原六项false参数。
- evaluate_signals=false。
- 原core theme能力限制。
- 原任务输出及发布规则。

不得为了完成实验而缩小输入规模。

### 10.2 固定时间预算

| 阶段 | 单arm上限 | 业务根任务上限 |
|---|---:|---:|
| Smoke | 1800秒 | 900秒 |
| Small | 2700秒 | 1800秒 |
| Medium | 4500秒 | 3600秒 |

每个arm使用原始绝对开始时间及截止时间。

容器创建、启动、准入、测量、清理及退出均计入相应预算。

Wave总体8小时，包括必要的运行检查及最终退出。

九个arm最大预算合计27000秒，即7.5小时；实际启动开销及剩余时间可能使最后arm无法满足准入预算。

因此必须在每个arm开始前验证剩余时间，不得因为还差最后一轮而延长Wave。

### 10.3 数据增长约束

单arm数据库增长上限：

- Smoke：512MiB。
- Small：1GiB。
- Medium：2GiB。

单arm VHDX逻辑及实际增长上限分别为：

- Smoke：1GiB。
- Small：2GiB。
- Medium：4GiB。

Wave总体VHDX增长上限：逻辑及实际分别8GiB。

总体证据预算：256MiB。

运行时资源条件及全部安全限制继续使用原ResourceGuard，不调整阈值。

### 10.4 每轮有效样本判定

必须同时满足：

- 真实CP-D准入有效。
- 当前Lease持续有效。
- 任务实际完成。
- Job状态SUCCESS。
- Publication状态PUBLISHED。
- 事务提交已确认。
- 输入数据身份匹配。
- 同规模输出等价。
- 原始业务及监督证据完整。
- 未发生资源预算突破。
- 当前独占业务数据库安全清理确认。
- 当前App退出状态符合原合同。
- 主证据持久化及读回确认。

备用卷UNCONFIRMED记录不能计为有效样本。

不能仅根据任务退出码0认定有效。

### 10.5 同规模输出一致性

每组三次独立测量必须比较：

- dataset_sha256。
- raw_snapshot。
- raw_daily_rows。
- windows。
- tables。
- root_row_counts。

保持现有正式等价性校验。

任何同规模结果不一致，立即停止，不将其作为有效性能样本。

### 10.6 波次继续条件

Smoke三轮通过后，继续Small。

Small三轮通过后，继续Medium。

任一arm失败：

- 停止尚未执行的后续arm。
- 按原合同撤销Lease。
- 执行有限取消及退出。
- 保留失败证据。
- 保留失败现场。
- 不自动增加容器数量。
- 不补轮。
- 不自动创建替代Wave。
- 不重置时间预算。

## 十一、每轮必须收集的真实性能指标

以现有测量器、监督器和SQL快照已经支持的实际指标为准。

不为了补齐报告而临时修改生产算法或开发新的采集框架。

### 11.1 整体耗时

至少记录：

- Wave总耗时。
- arm总耗时。
- 容器创建及启动耗时。
- 正式准入耗时。
- 数据准备耗时。
- 业务根任务wall time。
- 因子计算耗时。
- 候选处理耗时。
- 发布耗时。
- 清理及退出耗时。

区分基础设施耗时和业务实际计算耗时。

不得把容器安装、预热构造或等待时间混入业务算法性能结论而不加说明。

### 11.2 业务阶段

按现有正式计量阶段实际输出，重点分析：

- 原始数据读取。
- 历史窗口准备。
- 数据预处理。
- 因子计算。
- 候选筛选。
- 已有候选检查。
- 候选批次写入。
- 信号及发布处理。
- 事务提交。

上述名称仅为重点分析方向。

实际未被测量器单独采集的阶段标记NOT_MEASURED。

不得凭历史经验编造具体耗时。

### 11.3 SQL及事务

记录现有测量合同实际提供的：

- SQL执行次数。
- SELECT及写入次数。
- SQL累计执行时间。
- SQL类别。
- 批次大小。
- 批次数量。
- 重复查询。
- 数据库等待情况。
- 事务数量。
- 提交及回滚状态。
- 实际处理数据量。

重点观察此前怀疑的每500行候选批次中“已存在/已发布”查询瓶颈。

但该历史判断只是待验证假设。

只有本轮真实性能数据支持时，才列入已确认瓶颈。

### 11.4 CPU、内存及磁盘

记录：

- App CPU。
- PG CPU。
- App RSS。
- App cgroup内存。
- PG实际内存。
- 内存峰值。
- 宿主可用内存。
- VHDX逻辑增长。
- VHDX实际分配增长。
- 数据库增长。
- 主备证据大小。
- OOM状态。
- 容器重启次数。
- 监督开销。

区分累计值、采样瞬时值及峰值，不混用memory.current和memory.peak。

无法确认峰值时，不用采样最大值冒充真实峰值。

## 十二、CP-H：真实性能瓶颈分析

### 12.1 九轮结果汇总

对三个规模分别计算：

- 三次实际业务wall time。
- 最小值。
- 中位数。
- 最大值。
- 波动范围。
- Raw行数吞吐量。
- 实际根任务输入输出行数。
- SQL次数中位数。
- SQL耗时中位数。
- 各业务阶段耗时。
- 资源消耗及增长。

只有该规模三次有效样本齐备，才形成该规模完整正式中位数。

不足三次时，可以展示单次实际观察，但不得冒充正式完整基线。

### 12.2 TOP5性能瓶颈

按真实性能证据输出：

| 排名 | 瓶颈阶段 | 实际耗时 | 耗时占比 | 资源/SQL证据 | 根因判断 | 优化建议 |
|---|---|---:|---:|---|---|---|

至少区分：

- CONFIRMED：真实数据充分支持。
- SUSPECTED：有迹象但证据不足。
- NOT_MEASURED：未测量。
- UNCONFIRMED：无法确定。

如果只有三个瓶颈有充分证据，就报告三个。

不得为了凑齐TOP5而编造剩余瓶颈。

对于嵌套计时、并行计时及重复SQL时间，不重复加总造成虚假耗时占比。

### 12.3 规模增长分析

比较：

- Smoke至Small。
- Small至Medium。
- Raw输入增长倍数。
- 业务根任务耗时增长倍数。
- SQL数量增长倍数。
- 数据库增长倍数。
- 候选处理量及实际写入量增长。

判断性能是否可能受限于：

- Python计算。
- SQL执行。
- 批次重复查询。
- 数据库写入。
- 事务。
- 数据库等待。
- 内存。
- 磁盘I/O。
- 发布流程。

以实测支持为准。

不要将三组小规模数据直接线性外推为百万行正式结果。

### 12.4 FACTOR-03建议

根据TOP5真实性能瓶颈，形成下一阶段优化建议。

每个建议至少包括：

- 涉及实际代码文件或业务函数。
- 当前真实性能证据。
- 建议优化方向。
- 预计影响范围。
- 输出等价性风险。
- 事务及发布风险。
- 后续验证方案。

本轮不实施这些代码改动。

不开始FACTOR-03。

## 十三、安全停止及资源保留

保持原所有安全机制。

任何以下情况立即停止后续业务：

- 准入失败。
- Lease异常。
- 实际身份不匹配。
- OOM。
- Docker失联。
- PG17状态异常。
- 业务根任务超时。
- Wave时间不足。
- 磁盘空间不足。
- VHDX增长超限。
- 主备证据均无法确认。
- 输出不一致。
- 事务或发布未确认。
- 用户取消。
- 无法确认资源归属。

只能停止本Wave已经确认独占拥有的资源。

未知创建结果不得盲目清理。

不得：

- 删除历史容器。
- 删除历史卷。
- 自动清理Docker空间。
- 使用docker system prune。
- 删除失败证据。
- 自动重启Docker Desktop。
- 自动重启WSL。
- 自动增加系统资源。
- 连接生产数据库补充验证。

实际安全退出以原有限退出合同为准。

退出无法确认时，标记UNCONFIRMED并请求人工接管。

## 十四、进度及证据管理

运行准备和分析证据目录：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_LIVE_BASELINE_WAVE_01\`

正式原始运行证据必须保存在批准的Wave路径。

不得将实际波次证据与静态准备证据混为一体。

每个arm结束后保留现有正式回执，至少能够核验：

- 当前CP。
- Wave ID。
- arm序号。
- Run ID。
- 当前规模。
- 已完成有效样本数。
- 当前Wave耗时。
- 剩余预算。
- 当前资源状态。
- 当前业务结果。
- 当前安全退出情况。

不要为了实时汇报增加原监督器之外的高频Docker探针。

不在公开GitHub仓库提交：

- 原始数据库内容。
- 真实凭据。
- 私有批准记录。
- 完整环境变量。
- 完整Docker inspect。
- 原始SQL绑定值。
- 原始本地资源诊断。
- 私有物理磁盘身份信息。

正式仓库仅归档脱敏验收结论、测试摘要及必要哈希。

原始证据仍LOCAL_ONLY，不宣称已经跨电脑同步。

## 十五、最终交付物

集中交付：

1. 正式镜像及策略批准记录摘要。
2. 正式激活源码Diff。
3. 最终执行SHA。
4. 同SHA四条完整CI结果。
5. 新版本源码身份合同。
6. 正式Wave批准范围摘要。
7. CP-D真实准入报告。
8. 九轮原始性能回执。
9. 九轮资源监督证据。
10. 输入输出一致性报告。
11. 三组正式性能统计。
12. TOP5性能瓶颈报告。
13. FACTOR-03优化建议。
14. 安全退出及历史资源保全报告。
15. 最终证据SHA256清单。

建议最终汇总文件：

- EXECUTION_RECEIPT.md。
- EXECUTION_RECEIPT.json。
- BASELINE_SUMMARY.json。
- BASELINE_SUMMARY.csv。
- PERFORMANCE_TOP5.md。
- NEXT_FACTOR03_PROPOSAL.md。
- SHA256_MANIFEST.json。

上述属于报告整理，不新增正式测量工具。

最终执行回执：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_LIVE_BASELINE_WAVE_01\receipt\EXECUTION_RECEIPT.md`

## 十六、最终回执字段

### A. 工程身份

- ENGINEERING_BASE_SHA。
- FINAL_EXECUTION_SHA。
- FROZEN_BUSINESS_SHA。
- FROZEN_BUSINESS_UNCHANGED。
- HISTORICAL_PINS_PRESERVED。
- IMAGE_POLICY_SHA256。
- IMAGE_POLICY_APPROVAL。
- RUFF_PREFLIGHT。
- MAIN_CI。
- A4_1_CI。
- A4_2_CI。
- PUBLICATION_CI。
- FINAL_AGGREGATE_GATE。

### B. 正式授权

- WAVE_ID。
- WAVE_AUTHORIZATION。
- OWNER_SCOPE_DEPLOYMENT。
- APPROVED_SCOPE_SHA256。
- APPROVAL_EXPIRES_EPOCH。
- WAVE_STARTED_AT。
- WAVE_DEADLINE。
- ACTUAL_WAVE_ELAPSED。
- WAVE_AUTHORIZATION_CONSUMED。
- HISTORICAL_WAVE_UNCHANGED。

### C. 真实准入

- HOST_PREFLIGHT。
- PHYSICAL_FALLBACK_INDEPENDENCE。
- APP_IMAGE_IDENTITY。
- PG_IMAGE_IDENTITY。
- CONTAINER_RUNTIME_IDENTITY。
- DATABASE_IDENTITY。
- DATABASE_ISOLATION。
- DATABASE_MIGRATION。
- EXECUTOR_EVIDENCE。
- FULL_COLLECT_VERIFIED。
- RESOURCE_GUARD。
- REAL_ADMITTED_LEASE_ISSUED。
- CP_D_RESULT。

### D. 测量结果

- SMOKE_VALID_SAMPLES。
- SMALL_VALID_SAMPLES。
- MEDIUM_VALID_SAMPLES。
- VALID_PERFORMANCE_SAMPLES。
- BUSINESS_ROOT_RUNS。
- SMOKE_MEDIAN_WALL_TIME。
- SMALL_MEDIAN_WALL_TIME。
- MEDIUM_MEDIAN_WALL_TIME。
- SQL_SUMMARY。
- STAGE_TIMING_SUMMARY。
- OUTPUT_EQUIVALENCE。
- PUBLICATION_CONFIRMED。
- OBSERVATION_OVERHEAD。
- PERFORMANCE_TOP5。
- PERFORMANCE_BASELINE。

### E. 资源及安全

- NEW_PG_COUNT。
- NEW_VOLUME_COUNT。
- NEW_APP_COUNT。
- MAX_CONCURRENT_CONTAINERS。
- NEW_IMAGE_COUNT。
- NEW_NETWORK_COUNT。
- VHDX_LOGICAL_GROWTH。
- VHDX_ALLOCATED_GROWTH。
- MAX_APP_RSS。
- MAX_APP_MEMORY。
- MAX_PG_MEMORY。
- EVIDENCE_SIZE。
- RESOURCE_BUDGET_BREACH。
- OWNED_DATABASE_CLEANUP。
- SAFE_EXIT。
- FINAL_PRIMARY_RECEIPT_CONFIRMED。
- ORIGINAL_RESOURCES_PRESERVED。
- ORIGINAL_EVIDENCE_PRESERVED。
- SECURITY_OUTPUT_DEVIATIONS。

### F. 最终结论

- CP_E_RESULT。
- CP_F_RESULT。
- CP_G_RESULT。
- CP_H_RESULT。
- FORMAL_BASELINE_STATUS。
- REMAINING_BLOCKERS。
- READY_FOR_FACTOR03_REVIEW。
- OVERALL_RESULT。
- NEXT_TASK。

不能确认的结果填写UNCONFIRMED。

未实际运行的结果填写NOT_MEASURED。

不得伪造耗时、样本或性能结论。

## 十七、最终验收分级

### A. BASELINE_REVIEW_READY

必须同时满足：

- 正式授权有效。
- 最终执行SHA四条CI通过。
- CP-D真实准入通过。
- Smoke 3/3。
- Small 3/3。
- Medium 3/3。
- 有效性能样本9/9。
- 每个规模三次输出一致。
- 所有必要事务及发布确认。
- 原资源和时间预算保持。
- 正式Wave安全退出。
- 主证据完整确认。
- 真实性能分析完成。

记录：

```text
CP_D = PASS
CP_E = PASS
CP_F = PASS
CP_G = PASS
CP_H = COMPLETE

VALID_PERFORMANCE_SAMPLES = 9/9
PERFORMANCE_BASELINE = MEASURED

READY_FOR_FACTOR03_REVIEW = YES
OVERALL_RESULT = BASELINE_REVIEW_READY
```

交ChatGPT独立审阅。

下一任务拟为：

BIZ-PERF-FACTOR-03。

### B. PARTIAL_BASELINE

真实取得部分样本，但没有完成9/9。

保留全部有效样本及失败证据。

不得补轮或自动开启新Wave。

不宣布完整基线验收。

### C. ADMISSION_HOLD

未完成真实CP-D准入。

记录准确失败阶段及实际证据。

不得执行业务根任务。

不自动安排新的辅助框架开发。

### D. EXECUTION_BOUNDARY_FAIL

发生资源超限、授权绕过、历史证据修改或其他执行边界违规。

立即停止。

保留实际证据并提交独立审阅。

## 十八、最终停止条件

本轮不进入FACTOR-03。

保持：

- S3/S4 = BLOCKED。
- W05 = HOLD_REAL_EXECUTION。
- C2 = NOT_ADMITTED。
- R1 V4 execution_authorized=false。

本轮仅允许FACTOR-02限定合成性能基线实验，不授予其他阶段运行权限。

即使完成9/9：

- 不代表真实生产性能已经验证。
- 不代表百万行正式性能已达标。
- 不代表已经实现30%提速。
- 不代表正式业务优化已经完成。

后续正式性能目标仍为：

百万级输入、1/3/12个月规模、原方案和优化方案各至少三次配对测量，并验证中位数整体提速至少30%。

本轮完成后停止并提交ChatGPT独立审阅。

不主动修改业务算法，不自动启动下一阶段。

本轮最终目标：取得真实、可信、可比较的因子计算性能基线，为下一阶段真正的业务代码性能优化提供证据。