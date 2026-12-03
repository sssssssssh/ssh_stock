# BIZ-PERF-FACTOR-02-RSS-COMPAT-01

## 当前授权与状态（2026-12-03）

唯一主任务仍为BIZ-PERF-FACTOR-02，当前子任务RSS-COMPAT-01，CP-D。
正式开发基线c859321399830c628c37f118dfa41427009aee55；原测量内容基准
f4baf2adf0a6e1a1b134330d1d831463ea01dad8，业务冻结
4f78d02035c55c33bba5f46cbf16a154c1b2ff87。
本轮只修复监督器RSS命令/解析/安全诊断及对应离线测试，维护四份接续文档。
不修改业务、ResourceGuard、旧R6、manifest、阈值、工作流或依赖。

负责人明确批准A及条件式B阶段。A仅1个App、2CPU/4GiB、network none、
UID/GID10001、只读rootfs、cap-drop ALL、no-new-privileges、私有cgroup/PID、
无卷/端口/额外swap；300秒含至少90秒退出预留，最多4次top，VHDX两种增长
各小于256MiB，证据小于16MiB。B仅在A通过、正式修复新SHA四条CI成功且新鲜
资源准入通过后执行：新1App/1PG17/1独占卷，2CPU+4GiB/2CPU+3GiB，
PG网络none、App共享其网络、无端口/额外swap；1200秒含至少180秒退出预留，
VHDX两种增长各小于1GiB、证据小于64MiB。独立UUID/claim/时钟，不复用旧资源或预算，
不启动业务/8小时性能波次；退出后保留容器、卷和证据。

## A阶段实际证据

UUID c399f861-5fad-4cc7-a8d9-4f67f35a9f10。2026-12-03 07:49 UTC，
旧top -eo rss返回1/172ms，stderr65字节，SHA256
e6c2b6078fe8c0e47be00f553dd4f0ab861a8dd6571d7e1e58c5e8b08a7dcfff；
仅在内存精确匹配Docker拒绝缺少PID列的固定短语，未保存原始stderr/argv。
候选top -o pid,rss返回0/156ms，3个进程、RSS45973504 bytes。
只读/proc辅助确认1父2子、父4线程；Docker返回宿主PID，/proc使用容器PID，
主PID与inspect对应，进程数/父子树核对一致。线程未重复计数；不同采样时点RSS不要求字节相等。
RSS为当前全部容器进程驻留集KiB之和乘1024，不使用cgroup或stats代替。

A只执行2次top，无替代容器。外层总耗时5.703秒，VHDX逻辑/分配增长均0，
App Exit0/PID0/未OOM，容器保留。当前故障原因为缺少Docker进程过滤必需的PID列；
这确认本轮受控复现及RESUME-06同命令/同错误摘要，历史两次波次首因仍UNCONFIRMED。

## 正式修复与验证边界

采用唯一实测命令top -o pid,rss；严格PID/RSS表头、双列、ASCII整数、正PID、
唯一PID、非空数据及正总量校验，返回bytes。采样失败无重试/回退/旧值复用。
诊断同时识别旧/新精确命令为top_rss；仅top操作匹配已确认完整首行时标
TOP_INVALID_FORMAT，其他错误保持原白名单/OTHER。F02_DOCKER_UNAVAILABLE兼容，
解析拒绝用F02_APP_RSS，初始撤销/封闭/保留及后续停止合同不变。
2.75GiB RSS、App4GiB/PG3GiB、90%连续规则、单命令5秒、共享10秒、
原Lease10秒等待及退出rss_peak检查均未修改。

本机仅标准库确定性诊断RED 0/6通过（2断言失败、4缺少新接口错误），GREEN 6/6；
原188项离线测试定义/参数/断言完整保留。新增正式pytest回归覆盖解析、身份、
诊断脱敏、共享截止及真实collect/初始失败路径。正式pytest、Ruff及完整工程
交本次新SHA既有四条CI，不在宿主执行，不提前填写成功，不重跑旧CI。
B阶段尚未执行，D2—D4仍待当前新SHA工程门禁通过后接续。

## RESUME-06执行偏差整改

独立审阅PARTIAL_WITH_HOLD；D0/D1通过、D2部分覆盖、D3/D4未完成。
RESUME-06在宿主执行预装pytest并更新仓库忽略缓存nodeids/stepwise，
未安装新依赖、未修改生产源码；旧回执和证据保留。
本轮宿主仅Git/Docker CLI/Python标准库及必要只读资源检查。
两个原缓存大小/mtime/SHA256分别保护，不删除或重构；
正式测试仅获准Docker或Actions，关闭仓库缓存/字节码写入，临时环境变量只对相关子进程生效。
Git CLEAN与忽略缓存未变分别验收。

## 接续与停止点

证据仅指定S盘仓库外BIZ_PERF_FACTOR_02_RSS_COMPAT_01目录，LOCAL_ONLY。
B需实际stats、双cgroup、正式RSS函数、双df、PG控制、最多3轮共享10秒序列，
以及缺失Lease/REVOKED拒绝场景；任何正常采样失败立即安全退出，不补轮。
诊断App不等于业务App，FULL_COLLECT_VERIFIED=NO；独立备用物理卷
FORMAL_FALLBACK_VOLUME=NOT_VERIFIED，不用两个S盘子目录代证。

原波次封闭及原8小时预算不改。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、
C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持；
业务根0、有效样本0/9、PERFORMANCE_BASELINE NOT_MEASURED。
完成获准验证和回执后停止交ChatGPT独立审阅，不进入FACTOR-03。
