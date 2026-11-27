# A4-CI 工作流盘点

## 2026-11-05 BIZ-PERF-03-B 独立手动入口（环境适配，未运行）

负责人批准精确登记第七个 `biz-perf-03-b-once.yml`：仅workflow_dispatch、单evidence Job、
ubuntu-24.04 x64、7分钟、独立biz-perf-03-b-once Environment与唯一allowed_run_id，
共享ssh-stock-a4-expensive非取消mutex。原六份Workflow/命令/策略/正式Gate不变，未知第八个拒绝。
此入口不是CI-OPT-02分片、不提供W02/生产/性能资格；创建设置和真实dispatch尚未授权。
协议与手动审批/隔离/清理/回滚见 [独立操作说明](BIZ_PERF_03_B_actions_runbook.md)。
以下条目保留各历史阶段时间，不以历史“五个/六个”字样代替上述精确登记。

## A42341 增量：精确白名单，不增加测量入口

基线f5c0fe4，仅a4233-observer-contracts.yml追加三个路径监听和三步：新三文件unit、always去敏计数、
always独立a42341-contract-SHA-run-attempt上传。12分钟、read PG资源、旧A4233/109项步骤和清理完全保留。
旧test_a4234_ci_governance仅增加三步常量投影，原三步断言保留；新合同逐字段比较完整基线+精确增量，
并固定白名单canonical SHA a0b73b261ca730fa9d056d3230a4c75373c2735068ca3f244e610db6ce0517dc。
原完整ci.yml及其余四workflow逐字节不变，无dispatch/schedule/workflow_run、高成本profile或新Environment。
新artifact只存单位计数、完整/不完整mock样本与固定失败收据；模拟接受不提供真实校准/性能/发布资格。

## A4234 增量（仅低成本阻塞准备合同）

在5215145基线上仅追加a4233-observer-contracts.yml的a4234脚本/测试/文档paths，
同一12分钟contracts job新增纯unit、always去敏计数与独立a4234-contract-SHA-run-attempt上传。
原有步骤/PG17微型合同/资源级别/清理/upload保持；未新增workflow或dispatch/schedule/workflow_run。
其余五条workflow（包括完整ci.yml）逐字节冻结；覆盖率70%、正式Gate、one-shot/policy不变。
新收据COMPLETE_CONTRACT只证明本次纯unit，内部准备状态仍BLOCKED_NEEDS_SPEC_OR_CAPABILITY；
全批8次预热不足以准备四进程×两模板，W03–W05停止，不运行预热/lookup/校准或新的正式数据集。

## 当前触发：A4-CI-1.1

审阅基线 `d123bdad4c2c04105d068fceb8f33ecb58e33d30`，master，初始工作区干净。
重新核对全部五条工作流；只改变 CI authorize、CI publication-release-gate、
A4-2 a42-acceptance-gate 三个 if。下文 W00 是 1.0 改造前的历史事实，不是当前触发定义。

| workflow | push / PR 的自动任务 | 手动入口 / 正式 Gate |
|---|---|---|
| ci.yml | workflow-contracts、dependency-audit、test、lookup-diagnosis；原 UI 专属分支条件不变 | none 仅 L0，无 authorize；capacity/a4231 才进入原授权；release 仅 always + dispatch + capacity + boolean确认true |
| ab-read-a4-baseline.yml | contracts；昂贵 Job 和 authorize 跳过 | authorize -> isolated-baseline，原确认/身份/协议/资源校验不变，无新增 Gate |
| ab-read-a4-2.yml | contract-and-safety；authorize/laboratory/正式 Gate 跳过 | 原授权/安全 -> laboratory；Gate 仅 always + dispatch + boolean确认true |
| publication-v13.yml | contracts；昂贵 Job 和 authorize 跳过 | authorize -> candidate-performance，原所有保护不变，无新增 Gate |
| a4232-statistics-tail-diagnostic.yml | 仅原路径命中时 contracts；authorize/attribution 跳过 | 原一次性授权/协议不变，已消费 token 仍拒绝 |

CI 的 none 不调用 suite guard、不生成替代授权凭据，四项 L0 无新增 needs 或 if。
capacity确认false 不执行测量或正式 Gate；a4231 无论如何不顺带运行 capacity/容量 release。
A4-2确认false 的 authorize 仍由原 guard 拒绝，laboratory/Gate 不运行。
两个 Gate 只选择是否请求正式验收；对应确认true 时不以 readiness/授权成功/实验成功为调度条件，
上游失败、跳过、取消和凭证缺失仍调用原脚本并失败关闭。需求与矩阵详见治理文档。

三条未修改的工作流、所有 L0 步骤、两个 Gate 的非 if 字段、昂贵测量命令/规模/21分片/1002组
和6对照/max-parallel4/预算、工件路径及所有清理步骤均与 1.0 基线相同。
无新增 schedule/workflow_run/repository_dispatch/pull_request_target 或其他隐式事件链。
正式 Gate skipped 是未请求认证，不是性能 PASS；L0 绿色不等于发布许可。
Environment 管理员保护仍为 NOT_VERIFIED_LIVE，不用本轮合同替代现场审批验证。

## W00 历史基线（A4-CI-1.0 改造前）

2026-10-23，master HEAD / origin/master 均为
`c076fa49fdd82ea07f5939f4ec6c190b1b19785b`，工作区干净。
已完整读取 `.github/workflows/` 全部 **5** 个文件及 `a421-pg` composite action。
以下是修改前清单，不根据旧运行状态猜测，也不授权执行任何性能命令。
没有 workflow_run、schedule、repository_dispatch、workflow_call 或 pull_request_target 触发链。

## 全量触发与依赖

| 文件 / workflow | 原事件 | 主要依赖 / 并发 | 风险 |
|---|---|---|---|
| ci.yml / CI | 所有 push、PR | audit/test/lookup 独立；capacity needs lookup；release needs test/capacity/lookup/audit，always | 高：lookup 120m/无上限 PG；提交消息可启动一次性实验 |
| ab-read-a4-baseline.yml / A4-1 read baseline diagnosis | master push、全部 PR、dispatch（无输入） | 单 isolated-baseline job，120m，无 concurrency | 高：同 job 先安全回归，再自动阶梯测量 |
| ab-read-a4-2.yml / A4-2 isolated read experiments | master push、全部 PR、dispatch（无输入） | contract-and-safety -> laboratory；两者 -> always gate | 高：21 分片，max-parallel 4，fail-fast false |
| publication-v13.yml / Publication V1.3 | master push、全部 PR、dispatch（无输入） | 单 candidate-performance job，330m，PG service 在步骤前创建 | 高：多规模/多重复/范围/键负载全部自动测量 |
| a4232-statistics-tail-diagnostic.yml | master 路径 push、路径 PR | contracts 15m -> attribution 30m；后者要求 push/master/attempt1/提交消息标记 | 高：普通提交标记即能激活实验；contracts 也使用 capacity PG |

A4232 路径过滤为自身 workflow、scripts/*a4232*.py、tests/**/test_*a4232.py、
docs/acceptance/*a4_2_3_2*。其他四个 workflow 没有 paths 过滤。

## CI 每个 Job

| job | timeout / 依赖 | 资源和实际命令 | 工件 / release 关系 |
|---|---|---|---|
| dependency-audit | 15m，无依赖 | Node22 npm ci / m17_1_dependency_audit；无 PG | a421-audit-SHA-attempt；必需 |
| lookup-diagnosis | 120m，无依赖 | a421-pg resource-class=capacity（无限额主机级）；lookup 单元/小型 PG 回归；下载 artifact12429939366 并运行 publication_lookup_tail_review_a423.py 离线复核 | a421-lookup-SHA-attempt；capacity_ready 输出与 release 必需；当前不是新性能采样 |
| lookup-tail-attribution | 30m，无 needs | push/master/attempt1/[a4231-attribution-once]；capacity PG；publication_lookup_tail_attribution_a4231.py 的 128 样本 | a4231-attribution-SHA-attempt；非 release 依赖 |
| test | 未单独设置 timeout | PG17 service stock_db，加独立物理标记 v14_test；完整 pytest/cov70/Ruff/迁移/容器/前端/浏览器；小型 ab_read_benchmark_v14.py smoke；M16/M17 合同测量不作正式 L2 | core、v14-read、data-queue、M16/M17 等；原 Core 步骤与检查必须保留 |
| capacity | 300m，needs lookup，capacity_ready=true 才运行 | 三等级 [L1,L2,L3-scaled-10pct]，独立 capacity PG，软预算270m；data_publication_capacity_v12.py --confirm-synthetic --level | a421-capacity-level-SHA-attempt；release 必需，不能将 skipped 算 success |
| publication-release-gate | 30m，always，needs [test,capacity,lookup-diagnosis,dependency-audit] | 严格同 SHA/run/attempt artifact merge；ci_release_gate_v14_a4_2_1.py publication | a421-publication-release-SHA-attempt；不得弱化 |
| ui-visual-acceptance | 30m，无 needs，限 codex/ui-visual-upgrade 分支/对应 PR | Node、静态完整性、coverage/build、五宽度浏览器；无 PG | ui-visual-acceptance-SHA；非本次性能链，保留 |

## 三条原自动性能链

| job | PG / timeout | 性能命令与负载 | 工件与风险 |
|---|---|---|---|
| A4-1 isolated-baseline | 固定 a4-isolated-pg17，2 CPU/3GiB，120m | ab_read_profile_v14_a4.py：10k、100k、2570000 public；multitable/service-control/monthly，串行三组 | v14-a4-baseline-SHA；原 workflow 缺 always PG 清理，无门禁依赖 |
| A4-2 contract-and-safety | 固定 a421-pg17，read 2 CPU/3GiB，45m | matrix 静态生成，contract-only，迁移和原安全/Golden/Worker 回归 | a421-contract-SHA-attempt；可以自动保留，不能代表实验完成 |
| A4-2 laboratory | 每分片 read PG，timeout 来自 shard.timeout_minutes（最长300m） | ab_read_experiment_v14_a4_2.py --scope matrix.scope --job-id matrix.job_id；21 分片覆盖冻结1002必需组+6对照；max-parallel4 | a421-job-SHA-attempt；always status/upload/清理；普通 push/PR 原来没有 if 限制 |
| A4-2 a42-acceptance-gate | 无 PG，30m | needs contract-and-safety/laboratory，always；严格 lab merge | a421-gate-SHA-attempt；实验 skipped/缺证据应继续失败 |
| Publication candidate-performance | PG17 service publication_v13_test；未设置 CPU/memory；330m | publication_candidate_benchmark_v13.py：baseline/current，1000/100000/500000 ×3，empty/existing500000，scope500000/1000000，keys500/5000/50000；publication_v13_receipt.py | publication-v13-SHA、publication-v13-junit-SHA；前置安全检查不等于测量获准 |

原 A4-2 各分片 timeout 和所有 group 键来自 `scripts/a42_ci_contract.py`，
不是本轮可调整的性能参数。实验源、预算、规模、门槛均不修改。

## A4232 与复用 PG Action

contracts：15m，Python3.12.15，a421-pg capacity；小型四表/自然 GC/计划统计与原 A/B 合同，
只上传脱敏 a4232-contract-SHA-attempt。attribution：30m，needs contracts，
publication_tail_stability_a4232.py，冻结协议 guard；a4232-attribution-SHA-attempt。
两者均 always upload/清理；旧一次性 ID 已被历史 run39833706083 消费，不能复用。
A4231 的旧 ID 亦已由 run39820748153 消费。

a421-pg 当前默认 read，capacity 分支不设置 CPU/memory，固定名字 a421-pg17、端口55440；
purpose/stage label、marker/独立 pg_controldata system ID 与 PG17 双验证先于 DDL。
资源标签必须保留，但固定容器名和无 run/job 归属验证的 docker rm 需要治理。

## W01–W05 目标对照（不是实跑结果）

- 五条 workflow 均保留普通自动安全/合同检查；昂贵 job 必须 dispatch、确认、完整 SHA、master、attempt1 和干净 checkout。
- A4-1/Publication 拆出 contracts；A4-2 laboratory 只在授权后执行；1.1 的 Gate 事件分层见首节，严格步骤保留。
- CI lookup 缩为 read 级 PG 与固定历史离线复核；capacity 保留原 readiness 前提并额外要求明确授权。
- A4231/A4232 改为显式 dispatch + 固定一次性 ID/协议 hash；旧 ID 已消费，继续拒绝，不再由 push 标记启动。
- 高成本 workflow 共享跨 workflow 串行组，活动任务不自动取消；原 A4-2 分片内并行仍是已冻结协议的明确例外。
- 每个自建 PG 唯一名字、run/job/attempt label、always 归属校验清理；未批准 Environment 不得宣称人工审批生效。
- 原 release 脚本、阈值、1002组、全部容量等级、原始协议与历史文件字节保持；本轮不 dispatch 或重跑性能实验。

实现后的精确文件/合同测试/管理员配置与回滚见
[治理与验收](a4_ci_workflow_governance.md)。此清单保留基线事实，不覆盖旧实验 closeout。

## A4233 增补清单（不改变原五条工作流）

`a4233-observer-contracts.yml`：普通 push/PR 的独立低成本 `contracts`，12分钟上限、
read 资源 PG17、正式迁移四张空表、受限角色、最多3ticks/用例；无lookup/seed/性能矩阵。
没有 dispatch、authorize、attribution、capacity、workflow_run 或schedule，不接入正式发布。
原五条工作流、governance policy/consumed one-shot/Release Gate 字节保持73a3273基线。

## A4233.1 授权的 test/evidence 例外

前节为历史交付事实。本轮仅ci.yml test job增加迁移/observer定向检查、完整JUnit去敏及阶段化上传，
原命令/覆盖率保留；其余job含authorize/capacity/publication-release-gate逐项仍冻结。
严格合同以reviewed test job的完整摘要限定唯一例外，历史manifest/policy/one-shot不重写。
a4233-observer-contracts仍是单一12分钟contracts，补迁移与失败证据回归，不增加dispatch或lookup。
安全主CI工件a42331-safe-ci-SHA-run-attempt必需；迁移/固定错误码工件仅存在时上传；
后续容器/浏览器从未运行时跳过，运行成功仍要求必备产物，运行失败可保留部分文件。
完整状态与剩余边界见[a4233_1_ci_remediation.md](a4233_1_ci_remediation.md)。

## 2026-11-06 BIZ-PERF-04-D-LINUX-INSTALL-V1（代码交付，真实安装未运行）

精确新增第八份入口 `.github/workflows/biz-perf-04-d-linux-install.yml`，分类
`linux_install_only`；不加入 EXPENSIVE。仅 workflow_dispatch、单安装 Job、ubuntu-24.04、
CPython 3.12.14 x64、20分钟、contents:read，无Environment/services/matrix/Secrets。
独立并发组 biz-perf-04-d-linux-install，cancel-in-progress=false；Action均固定官方完整SHA。
先预检再checkout，67包批准Wheel精确文件/hash下载后，仅在新venv用离线hash参数安装。
指定两份离线合同测试，不运行数据库测试、Worker、BIZ03或性能/容量实验。
仅四份脱敏JSON、最多5MiB、保留7天；失败/取消/缺证据均不构成成功。

原七份Workflow逐字节保留，历史“七份/未知第八份”段落保留历史语境；当前精确八份清单
继续拒绝未知第九份。负责人另行允许 test_biz_perf_03_b_once.py 的精确AST投影适配；
只剥离本次登记增量后比较原历史断言，保留未知Workflow拒绝负例，不开放任意新增入口。

本轮只实现、离线测试和经负责人明确授权提交推送；不调用Actions API、不dispatch/rerun、
不配置GitHub Environment，不安装真实67包，不启动容器/数据库/业务服务。
正式04-D transitive_lock_complete仍false、target_installation仍NOT_VERIFIED；普通CI不替代
真实目标平台安装。新入口未来执行必须另行批准；本次无容量、性能、生产或04-E/F授权。

## 当前状态（截至 2026-11-27）：R6 C2 工具链元数据清单

`r6-c2-toolchain-probe.yml` / `R6 C2 unreviewed toolchain metadata probe` 独立归类为
`metadata_only_manual`，只接受手动 `workflow_dispatch`。输入 `target_sha` 必须是与
dispatch `github.sha` 完全相同的小写完整 master SHA，并显式确认 metadata-only；
没有自动 push/PR、schedule、workflow_run 或 repository_dispatch 触发。

唯一 `inventory` Job 在两个 hosted runner（`ubuntu-24.04`、`windows-2022`）上分别采集
工具链元数据；矩阵 fail-fast=false，Job 最长5分钟，并发 cancel-in-progress=false。
Workflow 与 Job 权限均仅为 `contents: read`。没有 checkout、仓库代码或本地 Action 执行，
只有有界内联 Python 元数据查询、文件摘要及两个独立的 v1/v2 元数据 artifact 上传；
上传固定官方 Action 完整 SHA、精确 receipt 路径、保留7天。v2 包含已选工具链校验和
MSVC 编译器/链接器帮助信息查询；没有源文件输入、编译、链接或 native build，
没有数据库、Worker、Tushare、pytest、Alembic、Docker 或业务计算。

观测保持 UNREVIEWED / pin_approval=NOT_GRANTED / native_build=NOT_RUN；
这不是 pin 批准，不授权 S3/S4 或 native C2 运行。普通 CI 通过也不改变这些边界。
精确已跟踪清单为原八份加本元数据入口，未知已跟踪工作流继续拒绝；本地只允许
`r6-c2-native.yml` 作为待审、未跟踪文件存在，不纳入已授权清单，也不赋予运行许可。
该文件一旦被跟踪即违反当前精确清单；GitHub CI checkout 中没有它时同样校验。
历史段落完整保留；本次仅修复离线合同和清单登记，不修改工作流，不 dispatch。
