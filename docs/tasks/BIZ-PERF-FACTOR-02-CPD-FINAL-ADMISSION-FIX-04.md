# BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-04

## 目标与范围

当前唯一主任务BIZ-PERF-FACTOR-02，CP-D，基准3b69b5e08a986d3afe93e4896fbe3c6bcbf1894c。
仅修复B023、历史目录写入边界、独立备用持久化和真实Ruff/完整工程CI。不是性能实验。
冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87；仅master，不改业务、依赖、CI、旧manifest或阈值。

## 目录生命周期及异常保护

先完成独立批准、Git/镜像、五路径、父目录/重解析点、VHDX及物理磁盘新鲜身份核验。
三个根任一已存在，任何mkdir/写入之前拒绝。每目录成功排他创建后记录规范路径、device/inode，
未知创建不登记；主、备、私有和私有子目录分别核验，不收养历史标记，Host每次调用清空旧状态。
写前/写后身份检查覆盖失败、blocked、complete、reserved、proof、claim、sample、Lease/pending、
identity及合成凭据。部分失败只写本次已拥有且仍有效的目录；未知/替换目录保留、不删除或重试。

主/备用独立验证；主不可访问、写失败、替换或读回失败时，备用需本次所有权、批准路径、
无链接、稳定身份、新鲜独立物理磁盘和截止预算全部通过。备用结果固定UNCONFIRMED并带固定分类。
不升级COMPLETE，不重置Wave/arm截止、330秒退出、10秒共享采样/Lease等待或5秒命令上限。
不重复arm、成功清理或已确认停止。授权开关全部None，不运行collect/业务根或新波次。

## 验证矩阵

- 真实旧Ruff B023 RED、新代码同版本全目录无缓存GREEN，两个drift场景均实际运行。
- 历史主/备/私有、完成/失败/空目录、首写前拒绝、部分创建、未知mkdir、替换/重解析及重入。
- 实际Launcher/Host历史RED/GREEN：未拥有目录写入0，历史哈希不变，资源创建0。
- 主访问/写入/读回/身份异常，备用有效/未拥有/同盘/替换/失败，双通道异常及超时。
- 原启动器、运行合同、CPD、FACTOR-02、R6、历史冻结、Lease、绝对截止及回执合同保持。
- 提交前顺序：语法、真实Ruff、定向标准库回归、原合同、diff、冻结身份，集中提交推送。
- 最终同SHA Main/A4-1/A4-2/Publication全部工程CI；任一必需失败保留证据后停止，不重跑。

## Ruff资源边界与交付

负责人另批一次1CPU/2GiB、network=none、UID/GID10001、只读根及源码、CapDropALL、
no-new-privileges的固定App Ruff容器，不挂载真实.env、socket，不产生新卷/镜像/网络/PG。
总180秒含至少60秒退出预留，两类VHDX增长各不超过256MiB，证据不超过16MiB；结束停止保留。
不得安装宿主依赖或在宿主运行第三方Ruff/pytest。原资源、361份证据、Git备份及缓存保全。

新增本任务文档，更新状态、任务入口、基线和追加重要决策；v5只作OFFLINE_INTEGRITY_ONLY，
v1-v4原manifest及历史blob保持。源码、RED/GREEN、Ruff、回归、完整CI、保全及申请草案集中
保存在本轮仓库外受控证据目录，生成MD/JSON回执及SHA256清单，不提交原始证据。

## 下一步及停止条件

原拟申请Wave f129cd9d-a474-42b8-9f35-1e25a6052583仅是未创建、未消费的申请标识。
原8小时、1PG/1卷/最多9串行App、Smoke10/23/6650×3、Small50/23/33250×3、
Medium150/64/105900×3、250交易日预热/430自然日/13-13-15块及原false参数全部不变。
不创建拟申请目录/批准文件，不激活策略、Wave或旧授权。通过工程及独审后才申请
BIZ-PERF-FACTOR-02-LIVE-BASELINE-WAVE-01。

仅全部必要整改、真实Ruff、四条同SHA CI及保全通过后REVIEW_READY；否则PARTIAL_WITH_HOLD。
S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、
PERFORMANCE_OPEN；性能NOT_MEASURED、业务根0、样本0/9、FACTOR-03 NOT_STARTED。
