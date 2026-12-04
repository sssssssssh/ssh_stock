# CPD-FINAL-ADMISSION-FIX-02：离线整改及正式波次准备

当前主任务BIZ-PERF-FACTOR-02，CP-D。基准6a31756d1509767272011e5bc2ae2580fdfda563；冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87。
新SHA的CI提交时PENDING，最终SHA/Run/步骤/结果由本轮回执绑定，不追填自身SHA循环提交。

## 回归及Lease边界

6a31756d的Main47362915554 attempt1 FAILURE：8837 passed、2 failed、1原有skipped，90.04%；辅助三条SUCCESS。两个失败节点是test_factor02_measurement_offline中的test_later_docker_failures_survive_secondary_cleanup_failure（KeyError）及test_exit_verification_cleanup_failure_preserves_both_docker_diagnostics（AssertionError）。共同原因是旧observer缺execution_expected，在初始准入提前退出，未进入目标后续路径。
标准库执行原函数体，修复前复现对应错误；真实TrustedIdentity及有效时钟截止后原函数体通过。保留诊断顺序、操作/角色/返回码/散列、脱敏、Lease撤销、失败封闭及拒绝重入等原断言；这不是Windows pytest验收。完整原pytest交最终SHA正常CI。
实际驱动根任务With边界增加会话打开前、create前、claim前及dispatch前同步Lease检查，复用args.execution_expected。已创建根遇失效通过原cancel_job API请求取消，独立记录FAILED/RETAINED，不能dispatch；Watchdog仍持续有效。同步读取不能消除任意并发撤销窗口，不宣称新fencing协议。
本地标准库单元测试73项通过（启动器/根边界19、原运行合同22、原CPD32），包括原驱动实际With子树。未运行宿主第三方pytest/Ruff；最终工程CI仍待实际结果。

## 正式启动器及使用

源码：[factor02_wave_launcher.py](../../scripts/factor02_wave_launcher.py)。

```text
python -m scripts.factor02_wave_launcher --execute <ABSOLUTE_APPROVED_WAVE_RECORD.json>
```

当前APPROVED_POLICY_SHA256=None且APPROVED_WAVE_ID=None，真实模式在任何文件或资源创建前拒绝，没有CLI/env批准开关。下一轮需受控审阅变更激活候选策略和一次性新Wave ID，为变更后的源码形成新固定身份及完整CI；授权记录实际Harness须与HEAD/origin一致，避免将提交自身SHA写进批准常量的循环依赖。
授权schema=factor02.wave-authorization.v1，绑定owner_approved、wave_id、harness_sha、business_sha、policy_sha256、scope=FACTOR02_SYNTHETIC_BASELINE_9、expires_epoch、budget_seconds=28800、resources={pg:1,volumes:1,serial_apps:9,concurrent_containers:2,new_networks:0,new_images:0}及source/vhdx/evidence/fallback/private五个绝对路径。普通配置单独不足以授权。证据主/备用目录最后一级必须为新Wave UUID，private位于证据/源码之外，专用于RO身份及合成凭据。
顺序：源码/策略/授权→独占输出及可写读回→新鲜宿主与物理磁盘准入→一次性Wave时钟→独占PG卷及PG create/start→物理PG17/marker/system_identifier/设置/库白名单就绪→每轮新Run及独立空身份目录→App create→确认完整ID→封存RO身份→实际inspect→start→原监督器完整collect/ResourceGuard→Lease→业务→终态/输出一致/退出/精确所有权清理→下一轮。未知或失败不替代、不重试、不补轮；停止并保留本轮资源及数据库，失败证据不覆盖。
每轮lease-1.json至lease-9.json；上一轮REVOKED原件保留，新轮既不读取也不接受旧Run Lease。整波wave.json原时钟不变。相同规模输入/输出比较在成功DROP前执行，下一轮要求上轮COMPLETE及CONFIRMED_OWNED_DATABASE_ABSENT。App/PG退出分别独立尝试一次，不能以前一角色异常跳过后一角色，不重试未知停止结果。

## 镜像候选及来源限制

候选策略SHA256：14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c。

- APP：sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696。
- PG：sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536。
- 实际验证：本地固定ID、linux/amd64、配置及镜像历史安全摘要；B阶段同镜像真实D1—D4证据保持。缺User/Healthcheck不当成缺省root获批或已健康。
- 历史可绑定范围：R4/04-D的CPython3.12.14和锁定安装记录只证明当时独立环境；现存记录未将完整构建链和所有依赖可信绑定到当前APP ID。R5/R6记录及本地RepoDigest不能补齐缺口。
- 未独立验证：远端Registry manifest、完整镜像构建与当前依赖来源。history仅保留层数及CreatedBy散列，不保存可能含秘密的原始构建命令。完整来源不是PASS。

PG固定2CPU/3GiB、无额外swap、none网络/无端口、独占卷、512MiB/4MiB/20连接/autovacuum、官方entrypoint与专用控制库；初始化本轮合成factor02_owner，密码经独立RO文件注入，不进入argv/证据。有限pg_isready及物理SQL核验替代缺省Healthcheck。
App固定10001:10001、2CPU/4GiB、RO root、CapDropALL/no-new-privileges/private PID+cgroup、源码/身份/凭据RO、仅证据RW与64MiB tmpfs、共享确切PG网络；固定PYTHONPATH、进程局部Git safe.directory、marker/systemID及六开关false。凭据仅在App内存转为测试URL，永不输出。实际Env/命令/挂载/权限/资源由运行合同及正式监督器复核。
Windows盘符与Docker Desktop /run/desktop/mnt/host/<drive>、/host_mnt/<drive>采用明确规范化，拒绝UNC/..及可写别名；已做离线正反例，未证明Windows真实挂载、UID10001写权限或首次10秒时序通过。App进入DB前检查证据可写性；首轮CP-D仍须真实验证。有界Git检查计入启动流程，离线毫秒数不是实测。

## 独立备用卷及下一轮申请（尚未批准）

建议下一任务BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01，正式Harness/启动器SHA由本轮最终回执提供。负责人需明确接受镜像来源缺口的风险，仅批准上述两个镜像及FACTOR-02隔离合成PG17 baseline；不批准生产、真实数据、其他镜像/项目。
新Wave、主S卷Wave目录、独立D物理盘Wave备用目录及private目录由授权记录明确；本轮不创建D目录。运行前核验VHDX/主/备用实际物理Disk UniqueId而非盘符，主至少8GiB、备用至少1GiB及真实可写/所有权，后续采样及退出继续检查物理身份。禁止C自动备用。
仅新1PG/1卷、最多9个串行App、最多同时2容器，无新镜像/网络。Smoke10股/23日/6650行×3，Small50/23/33250×3，Medium150/64/105900×3；250日预热/430自然日支撑、13/13/15块及原六参数/constant-price-frozen-audit-v2均不改。原根900/1800/3600秒、arm1800/2700/4500秒、Wave8小时及增长/内存/磁盘/Heartbeat/330秒退出预算保持，ResourceGuard代码未改。
CP-D首轮完整准入失败即停止；CP-E—G逐轮门禁并比较输入输出；CP-H汇总真实九臂基线与TOP5热点，不进入FACTOR-03。下一申请须本轮四条同SHA完整CI及ChatGPT独立审阅通过，当前没有真实资源许可。
LAUNCHER_IMPLEMENTATION=PASS_OFFLINE；LAUNCHER_RUNTIME_VERIFIED=NO；FULL_COLLECT_VERIFIED=NO；REAL_ADMITTED_LEASE_ISSUED=NO；LIVE_EXECUTOR_VERIFIED=NOT_MEASURED；BUSINESS_ROOT_RUNS=0；VALID_PERFORMANCE_SAMPLES=0/9；NEW_DOCKER_RESOURCES=0；OWNER_POLICY_APPROVAL=PENDING；FORMAL_PERFORMANCE_ADMISSION=HOLD。
当前[source v3](factor02_measurement_sources_v3.json)固定绑定本轮七份源码；[v2](factor02_measurement_sources_v2.json)及25e/6a原Git blob历史验证保留。prepared_against_commit不是最终验证源码提交，最终身份以固定散列和同SHA CI为准。
