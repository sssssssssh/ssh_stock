# BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02
# 第二次正式因子计算性能基线实验任务书

## 一、任务目标

接续PG-READINESS-FIX-01最终独立审阅结论：

CHATGPT_REVIEW = PG_READINESS_FIX_REVIEW_PASS。

本轮正式开展第二次隔离合成数据因子计算性能基线实验。

核心目标：

1. 完成唯一新Wave及正式镜像策略激活。
2. 完成最终执行SHA完整工程验收。
3. 完成新鲜现场资源及正式运行授权核验。
4. 实际通过CP-D完整运行准入。
5. 完成Smoke、Small、Medium各三次有效性能测量。
6. 获取实际业务耗时、SQL、事务及资源消耗数据。
7. 输出真实性能TOP5瓶颈。
8. 为FACTOR-03业务代码优化提供可靠依据。

不再主动开展准备性工具开发。

不重复开展PG17冷启动专项诊断。

不修改因子计算业务算法。

执行模型：GPT-6.1-sol / High，禁止使用ASTRA。

## 二、当前正式工程基线

项目：ssh_stock。

仓库：sssssssssh/ssh_stock。

分支：master。

仓库可见性：Public。

本地目录：

`S:\work\project\ssh_stock`

当前工程基线SHA：

`ae162902d000099a2ff34a02099462f31fd13825`

冻结业务SHA：

`4f78d02035c55c33bba5f46cbf16a154c1b2ff87`

### 2.1 已通过的工程CI

| 工作流 | Run ID | Attempt | 结果 |
|---|---:|---:|---|
| Main CI | 47655729704 | 1 | SUCCESS |
| A4-1 | 47655729648 | 1 | SUCCESS |
| A4-2 | 47655729608 | 1 | SUCCESS |
| Publication V1.3 | 47655729617 | 1 | SUCCESS |

全量pytest：

- 8920 passed。
- 0 failed。
- 0 errors。
- 1原有skipped。
- 覆盖率90.04%。
- 耗时3163.84秒。
- Main test全部63项步骤通过。
- 最终聚合Job 146121904911通过。

安全JUnit SHA256：

`a6e5b7ce104314b71be3b680d8d86326694a67147b3f2e4f341f65718416c869`

ChatGPT已独立核验：

- 原8906个唯一测试节点全部保留。
- 新增15项测试全部通过。
- 当前8921个唯一测试节点。
- 原测试结果无变化。
- 本轮125份索引证据SHA256全部匹配。
- v8固定源码合同通过。
- 冻结业务源码不变。
- 原失败Wave的7份证据全部保持。

### 2.2 已通过的PG17实际冷启动验证

真实诊断PG容器：

`a0027453b1b2b5ce68343fad637007489d37fababd7a3205cd43ea4ef93dd7e3`

实际结果：

- Host.ready()耗时4.140秒。
- 诊断总体耗时6.906秒。
- 实际观察WAIT、WAIT、READY。
- 正式PID 1及内部TCP验证通过。
- 控制数据库实际SQL验证通过。
- 数据库身份及配置验证通过。
- 数据库允许集合验证通过。
- PG退出码0。
- 无OOM。
- 无重启。
- 两类VHDX观测增长均为0。

当前最终源码Host.ready()与真实冷启动时使用的函数AST一致。

不得重新开展相同PG17专项诊断。

### 2.3 当前状态

```text
PG_READINESS_FIX = PASS
LAUNCHER_DIAGNOSTIC_FIX = PASS
REAL_PG_COLD_START = PASS
ENGINEERING_CI = PASS

FORMAL_WAVE_AUTHORIZATION = CLOSED
SOURCE_REWORK_REQUIRED = NO
READY_FOR_NEW_WAVE_AUTHORIZATION = YES

FULL_COLLECT_VERIFIED = NO
REAL_ADMITTED_LEASE_ISSUED = NO
VALID_PERFORMANCE_SAMPLES = 0/9
PERFORMANCE_BASELINE = NOT_MEASURED
```

历史PG启动竞争具有强证据支持，但原失败唯一精确根因仍UNCONFIRMED。

不得将本轮新成功追溯为原历史故障唯一根因已经确认。

## 三、必读资料

完整阅读：

- AGENTS.md。
- PROJECT_CHARTER.md。
- PROJECT_STATUS.md。
- PROJECT_ROADMAP.md。
- PROJECT_RULES.md。
- DECISION_LOG.md。
- docs/tasks/README.md。
- docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md。
- docs/acceptance/factor02_measurement_sources_v8.json。
- docs/tasks/BIZ-PERF-FACTOR-02-PG-READINESS-FIX-01.md。
- docs/tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01.md。

正式运行源码：

- scripts/factor02_wave_launcher.py。
- scripts/factor02_runtime_contract.py。
- scripts/factor02_supervisor.py。
- scripts/factor02_cpd_admission.py。
- scripts/factor02_measurement.py。
- scripts/business_recalc_measure.py。
- scripts/business_sql_snapshot.py。

上一轮证据目录：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_PG_READINESS_FIX_01\`

重点读取：

- receipt/EXECUTION_RECEIPT.md。
- receipt/EXECUTION_RECEIPT.json。
- SHA256_MANIFEST.json。
- REAL_PG_COLD_START_RECEIPT.json。
- PG_STARTUP_TIMELINE.json。
- FIXED_IMAGE_ENTRYPOINT_VERIFICATION.json。
- READINESS_DESIGN.md。
- RED_REPRODUCTION.json。
- GREEN_VERIFICATION.json。
- SAFE_DIAGNOSTIC_VERIFICATION.json。
- CI_VERIFICATION.json。
- MAIN_JUNIT_VERIFICATION.json。
- RESOURCE_AND_EXIT_VERIFICATION.json。
- FINAL_PROTECTION_VERIFICATION.json。

本轮任务证据目录：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_LIVE_BASELINE_WAVE_02\`

正式运行原始证据仍保存在新Wave独立批准路径。

禁止覆盖上一轮证据。

## 四、CP-A：新正式Wave及策略激活

### 4.1 原失败Wave保护

原失败Wave：

`f129cd9d-a474-42b8-9f35-1e25a6052583`

该Wave已经消费且封闭。

原PG容器：

`f6201a016a5792a5c68ce802404878e3826e9b6914361f3a533b4728a3130894`

原数据卷：

`factor02-f129cd9da47442b89f351e25a6052583`

必须保留：

- 原正式批准文件。
- 原主证据目录。
- 原D盘备用证据目录。
- 原私有身份目录。
- 原失败容器及数据卷。
- 原失败回执及SHA256。
- 原授权期限及消费事实。

禁止重新激活旧Wave。

禁止使用旧Wave剩余预算。

禁止重新批准原Wave。

禁止修改、覆盖或删除原失败证据。

### 4.2 固定镜像策略

App固定镜像：

`sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696`

PG17固定镜像：

`sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536`

固定策略SHA256：

`14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`

固定平台：

linux/amd64。

实际PG版本历史核验为17.12。

保持原限定镜像来源风险：

- 完整历史构建来源未完全核验。
- 完整依赖供应链未完全核验。
- Registry manifest未完整核验。
- Windows正式App挂载及完整collect仍待实测。

本轮继续限定于合成性能实验。

不授予生产、真实数据或其他项目使用权限。

禁止：

- Docker pull。
- Docker build。
- Docker tag。
- Docker commit。
- 修改固定镜像策略内容。
- 替换镜像。

### 4.3 分配唯一新Wave

使用标准UUID v4生成一个全新Wave ID。

必须确认：

- 与全部历史Wave不同。
- 不存在相关历史容器。
- 不存在相关历史数据卷。
- 不存在相关正式批准文件。
- 不存在对应三个正式运行目录。
- 尚未创建、消费或执行。

将新UUID一次性写入本轮申请及治理证据。

不得在后续阶段随意更换UUID。

本轮新Wave最多允许一次正式Launcher调用。

如果失败，不允许自动创建第三个正式Wave作为补偿。

### 4.4 正式策略激活

当前三个正式源码入口均为None：

```python
APPROVED_POLICY_SHA256 = None
APPROVED_WAVE_ID = None
APPROVED_SCOPE_PATH = None
```

取得本任务书附带的策略激活授权后，进行最小修改：

```python
APPROVED_POLICY_SHA256 = (
    "14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c"
)

APPROVED_WAVE_ID = "<本轮唯一新UUID>"

APPROVED_SCOPE_PATH = (
    "S:/work/project/ssh_stock.codex_tmp/"
    "factor02_approvals/<本轮唯一新UUID>.json"
)
```

实际提交源码必须使用真实UUID，不使用占位符。

三个源码常量激活不等于已经获得独立正式运行授权。

静态CP-D sidecar保持离线检查职责。

APPROVED_IMAGE_ALLOWLIST继续保持None。

### 4.5 保留本轮已修复能力

以下正式行为不得变化：

- PG正式PID 1进程验证。
- 内部127.0.0.1 TCP就绪验证。
- 控制数据库实际SQL身份查询。
- PG就绪最长60秒。
- 单Docker命令最长5秒。
- 原Wave绝对截止。
- 原330秒退出预留。
- Launcher具体安全异常分类。
- Docker脱敏诊断。
- 原主备持久化安全规则。
- 原Lease安全规则。
- 原ResourceGuard阈值。

本轮不再修改这些已经完成真实验证的函数。

## 五、CP-B：最终执行SHA及完整工程验收

### 5.1 最小源码范围

仅允许：

- 三个正式授权常量激活。
- 必要的v9固定源码身份接续。
- 历史激活及关闭状态测试适配。
- 正式治理及任务文档更新。

优先保持所有正式可执行安全函数AST与ae162902一致。

建立：

`docs/acceptance/factor02_measurement_sources_v9.json`

保留v1至v8历史身份合同及原真实Git对象。

不得修改：

- backend业务算法。
- config业务配置。
- migrations。
- 因子公式。
- 依赖版本。
- CI工作流。
- ci_status_summary.py。
- 原测量数据口径。
- ResourceGuard原阈值。
- 已修复PG就绪逻辑及异常诊断行为。

### 5.2 治理归档

统一更新：

- PROJECT_STATUS.md。
- DECISION_LOG.md。
- PROJECT_ROADMAP.md必要当前状态指针。
- docs/tasks/README.md。
- docs/acceptance/BIZ_PERF_FACTOR_02_BASELINE.md。

新增：

`docs/tasks/BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-02.md`

归档：

- 原正式Wave失败及封闭事实。
- PG_READINESS_FIX_REVIEW_PASS。
- 真实PG冷启动4.140秒就绪结果。
- ae162902四条CI成功。
- 8920项测试通过。
- v8及新v9来源合同。
- 新Wave一次性授权范围。
- 当前真实性能仍NOT_MEASURED。

保持唯一主任务：

BIZ-PERF-FACTOR-02。

不改写历史失败记录。

### 5.3 Ruff预检

必要时使用本轮明确授权的一个隔离Ruff检查容器。

执行：

```bash
python -m ruff check --no-cache backend tests migrations scripts .github/actions
```

不安装或运行宿主第三方pytest/Ruff。

不创建额外PG诊断容器。

### 5.4 集中提交

建议提交说明：

`chore(factor02): activate second reviewed synthetic baseline wave`

集中一次提交及推送master。

不得强推。

不得为补录CI状态反复制造文档提交。

### 5.5 最终执行SHA工程验收

激活后新SHA必须实际通过：

- Main CI。
- A4-1。
- A4-2。
- Publication V1.3。

必须确认：

- 四条CI绑定同一新执行SHA。
- 完整pytest通过。
- 原8921个唯一测试节点全部保留。
- 原8920项通过测试结果不变。
- 原1项合法skip不变。
- 新增测试全部通过。
- Ruff通过。
- 数据库迁移通过。
- Compose构建通过。
- Worker及原子发布通过。
- 前端及浏览器通过。
- 最终聚合Job通过。

不得复用ae162902的旧CI冒充激活后新SHA结果。

不得降低原验收标准。

任何必要CI失败，停止于CP-B，不部署正式运行批准文件。

### 5.6 独立审阅检查点

新SHA四条CI通过后，将以下结果交ChatGPT独立审阅：

- 最终执行SHA。
- 实际Diff。
- 新Wave ID。
- v9固定源码合同。
- 完整JUnit。
- 四条CI实际结果。
- 原测试保留情况。
- 可执行安全函数AST一致性。
- 新Wave尚未消费证明。

独立审阅通过后直接继续本任务。

不另行设计新的开发任务。

不再修改正式源码或重新提交。

## 六、CP-C：现场核验及正式批准

### 6.1 新鲜Git及镜像核验

实际确认：

- HEAD = origin/master = GitHub master = 最终执行SHA。
- 工作区及暂存区CLEAN。
- v9固定来源通过。
- 冻结业务源码保持。
- 两个完整Image ID一致。
- Linux/amd64。
- Docker Engine可用。
- 新Wave尚未消费。

任何不一致，停止。

不得自动reset、clean、覆盖或同步本地文件。

### 6.2 正式路径

令W为本轮唯一新UUID。

源码：

`S:\work\project\ssh_stock`

主证据：

`S:\work\project\ssh_stock.codex_tmp\<W>\`

备用证据：

`D:\ssh_stock_factor02_fallback\<W>\`

私有身份：

`S:\work\project\ssh_stock.codex_tmp\factor02_private\<W>\`

Docker VHDX：

`S:\software\DockerData\DockerDesktopWSL\disk\docker_data.vhdx`

正式批准文件：

`S:\work\project\ssh_stock.codex_tmp\factor02_approvals\<W>.json`

必须使用实际UUID。

不自动回退C盘。

D盘仅作为本Wave指定独立备用证据位置。

### 6.3 路径所有权

仅准备必要的指定上级目录。

三个最终Wave目录必须在启动前不存在，由正式Launcher排他创建。

发现已有最终目录：

- 不删除。
- 不覆盖。
- 不收养。
- 不更换UUID规避。
- 立即报告。

检查所有必要路径不存在链接、junction或重解析点逃逸。

### 6.4 固定Python解释器

上一轮已经确认Windows不同Python解释器可能产生不同的st_dev表示。

因此本轮必须：

- 在现场预检、VHDX身份核验、scope生成、scope摘要计算及正式Launcher中使用同一明确的Python解释器。
- 记录解释器绝对路径及版本。
- 不混用py -3.11、py -3.12与未经确认的py -3默认解释器。
- 使用实际解释器重新获取VHDX device/inode。
- 使用正式源码既有runtime.digest()计算口径。

不得通过放宽身份比较解决解释器差异。

### 6.5 物理磁盘核验

使用现有正式源码实际口径：

- VHDX卷GUID。
- device。
- inode。
- 逻辑大小。
- 实际分配大小。
- S盘物理身份。
- D盘物理身份。
- 主备物理磁盘独立性。
- 实际剩余空间。

不得使用历史采样替代。

不得仅根据盘符不同判定物理独立。

### 6.6 宿主资源预检

| 项目 | 最低门槛 |
|---|---:|
| 宿主可用内存 | 10GiB |
| Docker内存容量 | 9GiB |
| Docker CPU | 4核 |
| 主证据卷空间 | 8GiB |
| 备用证据卷空间 | 1GiB |

VHDX所在卷原分规模启动空间门槛：

- Smoke：20GiB。
- Small：30GiB。
- Medium：40GiB。

运行停止空间门槛：

- Smoke：10GiB。
- Small：15GiB。
- Medium：20GiB。

建议正式Wave开始前预先满足Medium的40GiB空间要求。

正式执行仍以现有严格ResourceGuard为准。

如宿主内存不足，只报告负责人需要释放的资源。

禁止擅自关闭用户应用、修改Docker配置或重启Docker Desktop及WSL。

### 6.7 历史资源保护

上一轮资源参考：

- 16个停止容器。
- 13个数据卷。

其中包含原正式失败PG、真实PG诊断容器及历次Ruff容器。

以本轮实际清单为准。

如本轮合法Ruff另建容器，单独记录。

禁止启动、删除、清理、替换或复用历史实验资源。

保持原stash、backup ref、pytest缓存及历史证据。

## 七、正式批准流程优化

本节重点解决上一轮批准等待导致时间窗口缩短的问题。

### 7.1 先准备，再确定截止时间

必须先完成：

- 最终执行SHA独立审阅。
- 新鲜资源核验。
- 固定解释器核验。
- 所有必要上级目录准备。
- 新Wave未消费检查。
- scope候选字段准备。

全部满足后，再向负责人申请正式8小时运行授权。

不得在CI运行期间提前开始正式批准计时。

不得提前数小时生成即将过期的正式scope。

### 7.2 scope合同

保持现有：

`factor02.approved-scope.v1`

正式scope必须精确包含：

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

固定资源内容：

```json
{
  "budget_seconds": 28800,
  "resources": {
    "pg": 1,
    "volumes": 1,
    "serial_apps": 9,
    "concurrent_containers": 2,
    "new_networks": 0,
    "new_images": 0
  },
  "scope": "FACTOR02_SYNTHETIC_BASELINE_9"
}
```

其他字段全部根据实际现场及最终执行SHA填写。

### 7.3 独立批准要求

Codex提供：

- 实际完整scope。
- scope SHA256。
- 新Wave ID。
- 最终执行SHA。
- 固定批准文件路径。
- 北京时间及UTC截止时间。
- expires_epoch。
- 可直接执行的一次性部署命令。

负责人核对后，独立创建只读批准记录。

建议提供一个可直接复制执行的PowerShell命令，或仓库外最小部署命令文件。

该部署步骤不得包含正式Launcher启动操作。

必须验证：

- 正确候选记录。
- 实际scope摘要。
- 固定期限。
- 固定批准文件路径。
- 排他创建。
- 只读属性。
- 读回哈希。
- 无重解析点。

禁止覆盖已有正式批准文件。

禁止Codex自行确认、自行生成并自行批准信任根。

如果负责人明确要求Codex代部署，必须先取得对具体scope摘要、确切期限及代部署行为的单独授权，并记录其不等同于负责人独立部署；在ChatGPT审阅接受该信任边界变更之前不得启动正式Wave。

优先保持负责人独立部署方式，不再临时改变信任边界。

### 7.4 正式授权时间

原合同：

```python
0 < expires_epoch - time.time() <= 8 * 3600
```

建议在全部准备完成后，确定距当前时间不超过8小时的明确截止时间。

在正式Launcher调用前，新增本轮操作性检查：

实际剩余授权窗口至少7小时50分钟，即28200秒。

原因：

九个arm最大预算合计27000秒，即7.5小时；仍需要保留PG启动和其他波次运行开销。

这不是修改ResourceGuard或正式源码时间预算。

只是避免再次在只剩约111分钟时启动正式九臂实验。

如果剩余窗口不足：

- 不启动Launcher。
- 不创建正式资源。
- 不自行刷新批准文件。
- 向负责人报告并停止。
- 已部署记录不得擅自覆盖。
- 后续根据是否部署、是否消费及实际合同决定新的授权处理方式。

### 7.5 批准后直接连续执行

正式批准文件实际部署并通过核验后，立即执行新鲜现场检查。

所有条件满足，直接启动唯一正式Launcher。

之后CP-D至CP-H连续执行，不逐轮暂停申请批准。

## 八、正式实验资源合同

| 资源 | 本Wave上限 |
|---|---:|
| 新PG17容器 | 1 |
| 新独占PG数据卷 | 1 |
| 新App容器 | 最多9个 |
| 同时运行容器 | 最多2个 |
| 新镜像 | 0 |
| 新网络 | 0 |
| 宿主公开端口 | 0 |
| 额外Swap | 0 |
| Wave总体时间 | 8小时 |

### 8.1 App容器

保持固定策略：

- CPU：2核。
- 内存：4GiB。
- UID/GID：10001:10001。
- 只读根文件系统。
- CapDrop ALL。
- no-new-privileges。
- private PID。
- private cgroup。
- /workspace只读挂载。
- /run/factor02-identity只读挂载。
- 合成凭据只读挂载。
- /evidence受控读写。
- /tmp受限tmpfs。
- Network共享本Wave精确拥有的PG容器。

禁止挂载：

- Docker socket。
- 真实.env。
- 生产数据库凭据。
- 用户个人文件。
- 其他项目数据。

### 8.2 PG17容器

保持：

- CPU：2核。
- 内存：3GiB。
- Network=none。
- 无宿主公开端口。
- 新独占数据卷。
- shared_buffers=512MiB。
- work_mem=4MiB。
- max_connections=20。
- autovacuum=on。
- listen_addresses=127.0.0.1。

使用本Wave全新合成凭据。

不得连接现有stock_db、云端PostgreSQL或生产数据库。

不得调用TuShare拉取真实数据。

## 九、唯一正式Launcher调用

当前正式入口：

`scripts/factor02_wave_launcher.py`

使用CP-C中已经核验的同一Python解释器。

正式执行记录采用：

`factor02.wave-authorization.v1`

执行记录必须与负责人独立批准scope严格一致。

执行示意：

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"

& "<已核验Python解释器绝对路径>" `
  -m scripts.factor02_wave_launcher `
  --execute "<正式执行记录绝对路径>"
```

必须替换为实际路径。

本轮仅允许一次正式Launcher调用。

调用前保留实际执行意图、进程身份及Wave未消费证据。

禁止：

- 手动调用业务测量器绕过Launcher。
- 手动创建正式业务数据库模拟准入。
- 手动签发ADMITTED Lease。
- 关闭ResourceGuard。
- 修改计时器。
- 修改安全阈值。
- Mock正式运行。
- 使用替代运行脚本。
- 自动重复Launcher调用。

如果远程连接、Codex界面或终端连接中断：

先只读检查实际Launcher进程、容器及Wave状态。

不能因为工具连接中断就认定实际任务停止。

不得重新启动。

## 十、CP-D：真实完整运行准入

CP-D直接作为本Wave首个Smoke的准入过程。

不再单独创建诊断容器。

### 10.1 D0：宿主及正式授权

实际验证：

- 最终执行SHA。
- 独立批准记录。
- scope摘要。
- 当前有效期限。
- Wave身份。
- 固定镜像策略。
- 固定解释器。
- 五个正式路径。
- VHDX身份。
- 主备物理磁盘独立性。
- 实际资源门槛。

### 10.2 D1：PG17正式服务就绪

必须使用PG-READINESS-FIX-01修复后的实际Host.ready()。

验证：

- PG完整Container ID。
- 固定Image ID。
- 实际运行配置及挂载。
- 实际PG正式PID 1进程。
- 容器内部TCP服务。
- 控制数据库真实SQL查询。
- PG17版本。
- marker。
- system_identifier。
- 原数据库配置。
- 原数据库允许集合。

保持：

- 正式就绪等待最多60秒。
- 单Docker命令最多5秒。
- 原绝对Wave截止。
- 330秒退出预留。

只允许在明确WAIT状态继续有限探测。

未知异常、Docker异常、PG身份不匹配或配置异常立即拒绝。

不得重新使用旧pg_isready单次成功即准入的逻辑。

### 10.3 D2：真实App及完整collect

验证：

- App完整Container ID。
- 固定镜像身份。
- 实际UID/GID。
- App只读根及挂载权限。
- App与PG网络共享身份。
- PID/cgroup资源。
- Docker stats及RSS。
- 宿主RAM。
- VHDX逻辑及实际分配。
- PG控制身份。
- 实际业务数据库身份。
- 迁移及schema合同。
- 业务执行者证据。
- 输入数据身份。
- 实际输出路径。
- ResourceGuard全部必要条件。

必须执行真实正式LiveObservation完整collect。

不能使用以下证据代替：

- 旧B阶段诊断。
- PG真实冷启动验证。
- GitHub CI。
- 静态CP-D sidecar。
- Mock执行。

任何必要字段不可验证，停止准入。

### 10.4 D3：观察及资源门禁

保持：

- 单Docker采样命令上限5秒。
- 共享采样截止10秒。
- 常规资源采样间隔5秒。
- 观测新鲜度上限10秒。
- 数据库观察原30秒合同。
- 任务心跳原90秒合同。
- 有限退出原330秒合同。
- 监督开销目标不超过3%。

实际记录可取得的观察开销。

不能使用旧诊断耗时代替。

### 10.5 D4：真实ADMITTED Lease

只有真实collect及ResourceGuard全部通过后，才允许正式监督器签发ADMITTED。

Lease必须精确绑定：

- Wave ID。
- Run ID。
- 冻结业务SHA。
- 实际Harness SHA。
- App ID。
- PG ID。
- 固定镜像身份。
- 策略摘要。
- 执行配置摘要。
- marker。
- system_identifier。
- 硬截止时间。

执行者必须实际验证Lease。

任何缺失、陈旧、撤销、身份不匹配或过期Lease全部Fail-Closed。

未取得真实ADMITTED，不允许启动业务根任务。

CP-D通过后直接进入CP-E。

## 十一、CP-E至CP-G：九轮正式性能测量

### 11.1 固定实验规模

| arm | 规模 | 股票数量 | 请求交易日 | Raw输入行数 |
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

共9个正式arm，全部串行。

保持原：

- 250交易日预热。
- 430自然日支撑范围。
- 13/13/15计算块。
- 冻结合成价格规则。
- 六项false参数。
- evaluate_signals=false。
- 原core theme能力限制。
- 原任务输出及发布规则。

不得缩小规模。

不得改变数据口径。

### 11.2 时间预算

| 规模 | 单arm上限 | 业务根任务上限 |
|---|---:|---:|
| Smoke | 1800秒 | 900秒 |
| Small | 2700秒 | 1800秒 |
| Medium | 4500秒 | 3600秒 |

九轮最大arm预算合计27000秒。

Wave总体最多28800秒。

PG准备及所有实际运行开销计入Wave。

每个arm保持唯一绝对开始时间及截止时间。

创建、启动、准入、测量、清理及退出均计入相应预算。

保持原330秒退出预留。

不得暂停、延长或重置任何预算。

### 11.3 数据增长预算

单arm数据库增长上限：

- Smoke：512MiB。
- Small：1GiB。
- Medium：2GiB。

单arm VHDX逻辑及实际增长上限分别为：

- Smoke：1GiB。
- Small：2GiB。
- Medium：4GiB。

Wave总体VHDX逻辑及实际增长分别不超过8GiB。

总体证据预算256MiB。

全部原ResourceGuard限制保持。

### 11.4 单轮有效样本判定

必须同时满足：

- 正式准入通过。
- 有效Lease。
- 实际业务根任务完成。
- Job状态SUCCESS。
- Publication状态PUBLISHED。
- 事务提交已确认。
- 输入数据身份匹配。
- 同规模输出等价。
- 原业务及监督证据完整。
- 未发生资源预算突破。
- 当前独占业务数据库安全清理确认。
- App安全退出确认。
- 主证据持久化及读回确认。

不能仅根据进程退出码0计为有效样本。

备用卷UNCONFIRMED记录不能计为有效样本。

### 11.5 同规模输出一致性

保持现有正式比较逻辑：

- dataset_sha256。
- raw_snapshot。
- raw_daily_rows。
- windows。
- tables。
- root_row_counts。

三轮输出等价才能形成该规模完整正式基线。

任何结果不一致，立即停止后续arm。

### 11.6 波次继续条件

Smoke三轮通过后，继续Small。

Small三轮通过后，继续Medium。

无需逐轮批准。

任一arm失败：

- 保留已完成有效样本。
- 停止后续未执行arm。
- 按原合同撤销Lease。
- 安全退出。
- 保留失败证据。
- 不补轮。
- 不增加容器数量。
- 不重启Wave。
- 不自动创建替代Wave。

## 十二、实际失败诊断要求

本轮必须使用上一轮已经修复的安全异常诊断。

发生失败时，至少保留：

- failure_stage。
- error_class。
- error_code。
- docker_operation（实际可取得时）。
- target_role。
- return_code。
- elapsed_ms。
- timeout_ms。
- stdout_bytes。
- stderr_bytes。
- stderr_sha256。
- stderr_class。
- first_failure。
- termination。
- exit_failure（如有）。
- exit。
- wave_closure。

保留首个主要失败，不得被后续退出异常覆盖。

如果尚未形成正式Wave起始记录，相关耗时按真实状态标记UNCONFIRMED。

不得使用文件mtime冒充精确运行耗时。

禁止输出原始异常文本、完整Docker argv、数据库密码、SQL绑定参数及其他敏感内容。

发生新的准入失败后：

优先根据具体安全错误阶段定位实际问题。

不自动开始新的通用辅助工具开发。

不未经独立审阅就修改正式源码。

## 十三、运行进度汇报

依据原正式Launcher及Supervisor实际证据，提供可查询的运行进度。

每轮完成后整理：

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

如果没有新回执，不能编造当前进度。

不新增高频监督器。

不为了显示实时进度而增加额外大量Docker探针，避免干扰测量。

Codex连接中断后，先只读核验实际进程状态。

## 十四、真实性能指标

只整理现有正式测量合同实际支持的指标。

不新增性能采集框架。

### 14.1 整体耗时

至少分析实际可取得的：

- Wave总耗时。
- arm总耗时。
- PG启动耗时。
- App启动耗时。
- CP-D准入耗时。
- 数据准备耗时。
- 业务根任务wall time。
- 因子计算耗时。
- 候选处理耗时。
- 发布耗时。
- 清理及退出耗时。

区分基础设施耗时和业务实际计算耗时。

未测量字段填写NOT_MEASURED。

### 14.2 业务阶段

重点分析：

- 原始数据读取。
- 历史窗口准备。
- 数据预处理。
- 因子计算。
- 候选筛选。
- 已有候选检查。
- 候选批次写入。
- 信号及发布处理。
- 事务提交。

上述仅为分析方向，不能假设现有采集器已经单独测量全部阶段。

### 14.3 SQL及事务

整理实际可取得的：

- SQL执行次数。
- SELECT及写入次数。
- SQL累计时间。
- SQL类别。
- 批次数量。
- 批次大小。
- 重复查询次数。
- 数据库等待情况。
- 事务数量。
- 提交及回滚状态。
- 实际处理数据量。

重点验证历史假设：

每500行候选批次中的“已存在/已发布”检查是否造成主要性能瓶颈。

没有本轮实测支持，不得直接将该假设列为CONFIRMED。

### 14.4 资源消耗

整理：

- App CPU。
- PG CPU。
- App RSS。
- App cgroup内存。
- PG内存。
- 宿主可用内存。
- VHDX逻辑增长。
- VHDX实际分配增长。
- 数据库增长。
- OOM。
- 容器重启次数。
- 证据大小。
- 监督开销。

严格区分：

- 瞬时采样值。
- 采样最大值。
- 真实峰值。
- 累计值。

不得混用memory.current和memory.peak。

## 十五、CP-H：真实性能瓶颈分析

### 15.1 三组性能基线

对每个完整规模计算：

| 指标 | Smoke | Small | Medium |
|---|---|---|---|
| 有效样本数 | 实测 | 实测 | 实测 |
| 最小wall time | 实测 | 实测 | 实测 |
| 中位wall time | 实测 | 实测 | 实测 |
| 最大wall time | 实测 | 实测 | 实测 |
| Raw行吞吐量 | 实测 | 实测 | 实测 |
| SQL次数中位数 | 实测 | 实测 | 实测 |
| SQL耗时中位数 | 实测 | 实测 | 实测 |
| 数据库增长 | 实测 | 实测 | 实测 |
| CPU及内存消耗 | 实测 | 实测 | 实测 |

不足三次有效样本的规模，不形成正式完整中位数。

可以保留单轮或部分样本观察。

不得冒充完整9/9。

### 15.2 TOP5实际性能瓶颈

输出：

| 排名 | 瓶颈阶段 | 实际耗时 | 耗时占比 | 实际证据 | 根因 | 优化建议 |
|---|---|---:|---:|---|---|---|

根因分级：

- CONFIRMED。
- SUSPECTED。
- UNCONFIRMED。
- NOT_MEASURED。

不足五项真实性能瓶颈时，报告实际可确认数量。

不得编造剩余项目。

避免嵌套计时、并行计时及SQL累计时间重复加总。

### 15.3 规模增长分析

比较：

- Smoke到Small。
- Small到Medium。
- Raw行数增长倍数。
- 业务wall time增长倍数。
- SQL数量增长倍数。
- 候选数量及写入量增长。
- 数据库及磁盘增长。

结合证据判断是否受限于：

- Python计算。
- SQL重复查询。
- 数据库批量写入。
- 事务。
- 数据库等待。
- 内存。
- 磁盘I/O。
- 发布流程。

不得将小规模合成结果直接外推为百万行正式性能结论。

### 15.4 FACTOR-03优化方案

每项建议必须包含：

1. 实际瓶颈。
2. 真实性能证据。
3. 对应代码文件及函数。
4. 建议优化方向。
5. 业务影响范围。
6. 输出等价性风险。
7. 事务及发布风险。
8. 预计收益及其依据。
9. 后续验证方案。

预计收益必须明确为估计，不当成已取得性能改善。

本轮只提出优化方案，不实施因子计算业务代码修改。

## 十六、安全停止及历史资源保护

出现以下任一情况，立即停止后续业务：

- 正式准入失败。
- Lease异常。
- 实际身份不匹配。
- Docker失联。
- PG17异常。
- OOM。
- 业务根任务超时。
- Wave剩余预算不足。
- 磁盘空间不足。
- VHDX增长超限。
- 主备证据无法确认。
- 输出不一致。
- 事务或发布未确认。
- 用户取消。
- 资源归属未知。

只允许停止本Wave已经确认独占拥有的资源。

未知创建结果不得盲目清理。

不得：

- 删除历史容器。
- 删除历史数据卷。
- 删除失败证据。
- docker system prune。
- 自动重启Docker Desktop。
- 自动重启WSL。
- 自动增加系统资源。
- 连接生产数据库进行补偿验证。

退出无法确认时标记UNCONFIRMED，并提出人工接管需求。

禁止声称未知资源已经安全退出。

## 十七、公开仓库及证据管理

本轮只允许在策略激活阶段集中提交。

最终执行SHA独立审阅完成后，直到本Wave结束不得：

- 修改正式源码。
- 修改正式业务配置。
- 新增Git提交。
- 推送代码。
- 重跑已成功CI。

不将原始运行证据上传公开GitHub。

禁止公开：

- 正式批准文件。
- 私有执行记录。
- 合成数据库凭据。
- 真实数据库配置。
- 完整环境变量。
- 完整Docker inspect。
- 原始SQL绑定值。
- 物理磁盘唯一标识。

运行结果先保存在仓库外。

生成治理更新建议，待ChatGPT独立审阅后，与下一次必要开发提交统一归档。

不得为了回填实验结果，在实验期间改变正式执行SHA。

## 十八、最终交付物

集中交付：

1. 新Wave正式策略激活记录。
2. 最终执行SHA及实际Diff。
3. v9源码身份合同。
4. 同SHA四条完整CI结果。
5. CP-C现场核验报告。
6. 独立批准范围及部署证明。
7. 真实CP-D准入报告。
8. 九轮原始性能回执。
9. 九轮实际资源监督证据。
10. 输入输出一致性报告。
11. 三组真实性能统计。
12. TOP5瓶颈分析。
13. FACTOR-03优化建议。
14. 安全退出及历史资源保全。
15. 治理更新建议。
16. 最终证据SHA256清单。

建议最终汇总：

- EXECUTION_RECEIPT.md。
- EXECUTION_RECEIPT.json。
- BASELINE_SUMMARY.json。
- BASELINE_SUMMARY.csv。
- PERFORMANCE_TOP5.md。
- NEXT_FACTOR03_PROPOSAL.md。
- GOVERNANCE_UPDATE_PROPOSAL.md。
- SHA256_MANIFEST.json。

上述属于报告整理，不新增正式测量工具。

最终汇总回执：

`S:\work\project\ssh_stock.codex_tmp\BIZ_PERF_FACTOR_02_LIVE_BASELINE_WAVE_02\receipt\EXECUTION_RECEIPT.md`

正式Wave原始证据仍保留于对应独立批准路径。

## 十九、最终回执字段

### A. 工程身份

- ENGINEERING_BASE_SHA。
- FINAL_EXECUTION_SHA。
- FROZEN_BUSINESS_SHA。
- FROZEN_BUSINESS_UNCHANGED。
- V9_SOURCE_INTEGRITY。
- EXECUTABLE_SAFETY_FUNCTIONS_UNCHANGED。
- PG_READINESS_FIX_PRESERVED。
- LAUNCHER_DIAGNOSTIC_FIX_PRESERVED。
- RUFF_PREFLIGHT。
- FULL_PYTEST。
- ORIGINAL_TEST_NODES_PRESERVED。
- COVERAGE。
- MAIN_CI。
- A4_1_CI。
- A4_2_CI。
- PUBLICATION_CI。
- FINAL_AGGREGATE_GATE。

### B. 正式授权

- WAVE_ID。
- IMAGE_POLICY_SHA256。
- OWNER_SCOPE_DEPLOYMENT。
- APPROVED_SCOPE_SHA256。
- APPROVAL_EXPIRES_EPOCH。
- REMAINING_AUTHORIZATION_AT_LAUNCH。
- WAVE_STARTED_AT。
- WAVE_DEADLINE。
- ACTUAL_WAVE_ELAPSED。
- WAVE_AUTHORIZATION_CONSUMED。
- FORMAL_LAUNCHER_INVOCATIONS。
- ORIGINAL_WAVE_CLOSED。

### C. 真实准入

- CP_C_PREFLIGHT。
- PYTHON_INTERPRETER_IDENTITY。
- PHYSICAL_FALLBACK_INDEPENDENCE。
- APP_IMAGE_IDENTITY。
- PG_IMAGE_IDENTITY。
- PG_FINAL_PROCESS_VERIFIED。
- PG_FINAL_TCP_VERIFIED。
- PG_READINESS_ELAPSED。
- CONTROL_DATABASE_SQL_VERIFIED。
- DATABASE_IDENTITY。
- DATABASE_ISOLATION。
- DATABASE_MIGRATION。
- EXECUTOR_EVIDENCE。
- FULL_COLLECT_VERIFIED。
- RESOURCE_GUARD。
- REAL_ADMITTED_LEASE_ISSUED。
- CP_D_RESULT。

### D. 性能结果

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
- NEW_RUFF_COUNT。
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

### F. 失败及最终结论

- FAILURE_STAGE。
- SAFE_ERROR_CODE。
- DOCKER_DIAGNOSTIC。
- FIRST_FAILURE_TIMING。
- TERMINATION_TIMING。
- WAVE_CLOSURE。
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

未实际运行的数据填写NOT_MEASURED。

不得伪造耗时、样本或性能结论。

## 二十、最终验收分级

### A. BASELINE_REVIEW_READY

必须同时满足：

- 新Wave正式授权有效。
- 最终执行SHA四条CI通过。
- CP-C实际现场核验通过。
- CP-D真实准入通过。
- Smoke 3/3。
- Small 3/3。
- Medium 3/3。
- 有效性能样本9/9。
- 每个规模三次输出一致。
- 事务及发布实际确认。
- 所有必要资源及时间预算保持。
- 正式Wave安全退出。
- 主证据完整确认。
- 真实性能分析完成。

最终记录：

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

停止并交ChatGPT独立审阅。

下一任务拟为：

BIZ-PERF-FACTOR-03。

### B. PARTIAL_BASELINE

真实取得部分样本，但没有完成9/9。

保留实际有效样本及失败证据。

不补轮。

不自动创建替代Wave。

### C. ADMISSION_HOLD

未完成真实CP-D准入。

记录新的具体失败阶段、安全错误码及Docker诊断。

不得启动业务根任务。

### D. OWNER_AUTHORIZATION_HOLD

现场资源或正式批准条件尚未满足。

不得提前创建正式运行资源。

### E. EXECUTION_BOUNDARY_FAIL

发生授权绕过、资源超限、历史证据修改或其他执行边界违规。

立即停止并保留实际证据。

## 二十一、最终停止条件

本轮不进入FACTOR-03。

保持：

- S3/S4 = BLOCKED。
- W05 = HOLD_REAL_EXECUTION。
- C2 = NOT_ADMITTED。
- R1 V4 execution_authorized=false。

本轮只允许FACTOR-02合成数据性能基线实验。

即使9/9全部完成：

- 不代表真实生产性能已经验证。
- 不代表百万行正式性能达标。
- 不代表已经实现30%提速。
- 不代表业务优化已经完成。

后续正式性能目标仍为：

百万级输入、1/3/12个月规模、原方案和优化方案各至少三次配对测量，并验证整链中位数提速至少30%。

除最终执行SHA独立审阅、负责人正式运行批准和实际安全阻塞外，不人为拆分本轮执行。

完成后停止并提交ChatGPT独立审阅。

本轮最终目标：取得真实、可信、可比较的因子计算性能基线，结束长期准备性工程，正式进入业务性能优化阶段。