# FACTOR-02 当前测量基线与接续（2026-12-01）

**RESOURCE_DEFERRED / CP-D；PERFORMANCE_BASELINE=NOT_MEASURED。**
FACTOR-01 REVIEW_PASS。业务固定 `4f78d02035c55c33bba5f46cbf16a154c1b2ff87`，
本轮没有修改 backend、config、migrations、冻结源码、manifest 或工作流。
测量器身份取本文件与工具所在的实际提交；同SHA工程结果查该提交的Actions，不能借用业务基准的CI。

## 当前实测事实

Windows desktop-linux引擎不可达，独占预检结果为 `F02_DOCKER_UNAVAILABLE`。
创建容器0、创建数据库0、根任务0；没有wave.json，8小时实验波次未启动。
Smoke/Small/Medium均0/3，总0/9，耗时/中位数/范围/热点/输出等价均NOT_MEASURED。
不得将FACTOR-01静态候选或历史报告当作本轮TOP5实测根因。
PG minor、镜像、迁移、实时资源、执行域退出与成功清理尚未接线验证。

原始预检为LOCAL_ONLY，受保护的唯一证据目录保留；主要回执提供本机位置。
预检JSON SHA256：`ff627767fe6c4b2fcd96b497125c191b31661bf5da1f8d51ec910f8a1c1ce4e0`。
这不构成跨电脑原始证据恢复；本摘要及代码/测试可通过正式Git恢复。

## 已实现的专用工具边界

- `scripts/business_recalc_measure.py --factor-02`：显式模式；六旗全部false，
  evaluate_signals=false，拒绝附加EXPLAIN、profile、candidate diagnostics及混合模式。
  根计时从create开始到execute完整finally之后冻结；独立核验、摘要与清理在根之外。
- `scripts/factor02_measurement.py`：按线程/上下文区分业务、任务控制、心跳、初始化和核验SQL，
  失败尝试照计；可信CTE/编译DML分类。顶层互斥区间和inclusive细项分开，
  execute/fetch/行交付/DataFrame时间不得相加，服务器纯执行和线缆字节标NOT_MEASURED。
- 同helper复用原verified_test_url；CREATE前持久化独占UUID意图，创建后记录OID/owner/物理身份。
  执行进程从不DROP；失败、未知提交、未知退出保留。监督失联请求现有取消，
  330秒及硬截止以内有限退出；强退只标UNCONFIRMED，不能声称回滚或CANCELLED。
- `scripts/factor02_supervisor.py`：只观察精确本轮容器/镜像ID，拒绝外部网络、越界挂载、
  特权/共享PID、错误限制或运行命令；宿主物理卷/VHDX身份及实际分配不可缺失。
  初始准入失败也撤销lease并封闭波次；失败后不DROP/重试。成功清理还需私有执行域退出、
  不可变安全配置、独立PG物理/数据库/连接/事务/发布证明共同成立，且在硬预算内。
- M5有baseline/input-reuse/raw-preflight/cpu明确映射，本轮拒绝执行非baseline。
  原--optimized、biz03-once、business_sql_snapshot及R6准入保持原协议。

## 验证与覆盖限制

本机当前定向闭包217 passed，覆盖测量故障、旧终态SQL合同、PG目标守卫、W04A历史/当前治理和终态预算。
曾发生lint及新增unit/integration同名收集失败，均正常补正；unit改名为test_factor02_measurement_offline.py，
原用例/断言全部保留，不改pytest导入模式或安全插件。最终CI只取同SHA实际结果，不继承部分成功。
实际Docker配置VHDX、整波起始文件/卷身份与后续采样绑定；备用目录在物理卷身份准入前不宣称独立。
PG卷须本地默认驱动、无外部挂载选项；早期连接失败也保存异常类别，不输出连接文本、不重试拒绝写入。
SQL表归属按已编译语句弱引用缓存，100次SQL事件只作1次元数据重算，事件/失败仍逐次统计。
数据库准备/迁移、独立终态/摘要和清理耗时分开；admin/迁移SQL未观测而非0。
根超时即使恰在退出采样间隙完成也拒绝；保存写完主报告后的App内存/CPU峰值，退出后独立读取PG峰值、
DB大小及宿主/VHDX/文件系统，再核对新鲜度和硬预算，失败保留不DROP；仅接受私有cgroup。
取消期间仍持续采样并更新lease，任何新资源异常立即有限停止；普通取消最多330秒，含10秒采样及45秒身份/停止预留。
监督失联后10秒内执行者自行退出为UNCONFIRMED，不等待无可信观测的330秒；退出观测失败也进入有限停止。
容器准备由外部操作，执行者未测其耗时，显式标记NOT_MEASURED。
内存阈值使用私有cgroup的memory.current，峰值和非杀进程OOM也检查；Docker CLI缓存扣减后的展示值单列，
不充当cgroup总占用。[Docker官方口径](https://docs.docker.com/reference/cli/docker/container/stats/)
此前旧biz03扩展集合243 passed/9 failed，9项因Windows没有Linux进程/信号接口；未改断言。
扩大治理/工作流合同集合为333 passed/1 failed；该旧精确字节用例将Windows CRLF与Git LF直接比较，
并非本轮修改其源文件。保留原文件/断言，Linux CI须独立确认，不能把本机失败记为PASS。
本机缺既有业务运行依赖与Ruff，完整Linux/隔离PG17/Ruff交正式既有CI；未安装宿主依赖。
新增小型PG17集成回归使用既有CI的独立fixture，不属于实际九臂，不提供性能样本。
本轮最终CI结果在主要回执和实际Actions核验；尚未产生结果时不预填PASS。

数据协议仍constant-price-frozen-audit-v2，CORE_WITH_THEME_UNAVAILABLE；weekday合成日历，
250交易日预热/430自然日支持。无非空题材、覆盖既有A重算、真实交易所日历、信号后验或WAN验收。
观测开销≤3%未验证，正式整链至少30%改善合同保持PERFORMANCE_OPEN。

## 恢复与剩余准入

先核对原进程/容器/数据库/独占回执及波次时钟。现无波次，不应自动启动Docker或复活旧容器。
恢复现有可用引擎后，另核验已有镜像、隔离loopback网络、PG17 marker/system_identifier、
实际App/PG身份和资源配置；App只读工作树不得含.env，运行命令受专用监督精确校验。
只读host preflight通过仍只是HOST_READY_CONTAINER_ADMISSION_PENDING；不自动授予负载准入。

每波9臂/9App/1PG/最多2同时容器，串行1UUID数据库与1根任务，失败即停止且不补跑。
Smoke→Small→Medium各3臂；10/50/150股，23/23/64请求日，6650/33250/105900 Raw行，13/13/15月块。
App2CPU/4GiB、PG2CPU/3GiB、无额外swap；PG512MiB buffers/4MiB work_mem/20连接。
DB上限512MiB/1GiB/2GiB；VHDX逻辑和实际分配单臂1/2/4GiB、整波8GiB。
宿主启动20/30/40GiB，运行停止10/15/20GiB；根900/1800/3600秒，臂1800/2700/4500秒，
整波8小时（含验证/退出，不能重置）；证据≤256MiB。其他RAM、文件系统、OOM、
5秒采样/10秒新鲜度、30秒DB/90秒心跳门禁均保持任务书原值。
缓存标seed-warmed / OS cache uncontrolled；不清缓存、不提前改业务算法或开优化比较。

S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false。
下一步仍FACTOR-02 CP-D至CP-H；完成或阻塞交ChatGPT独立审阅，不自动启动FACTOR-03。
