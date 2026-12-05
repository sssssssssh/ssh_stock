# BIZ-PERF-FACTOR-02-CPD-FINAL-ADMISSION-FIX-05

## 范围及基线

主任务BIZ-PERF-FACTOR-02，CP-D；基准83dd3a588bc0953f45db52de5919989be77b159b。
仅修复Supervisor备用持久化接续、相关RED/GREEN与真实Ruff，并一次提交推送/四条完整CI。
冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87；不重做启动器、目录所有权、Lease/RSS/Worker/PG17或预算。

## 已确认缺陷与最小实现

默认write_new的OUTPUT_GUARD会抛ValueError，persist_result只捕获OSError，备用未执行；
Host.write_output既有路径可保存UNCONFIRMED。用实际函数形成本轮RED，不声称已发生真实证据丢失。
选择本次Launcher上下文显式结果写入器，复用Host.write_output，不让任意业务ValueError盲目降级。
已知OUTPUT_UNOWNED/IDENTITY/DEADLINE/WRITE/READBACK及实际存储调用链错误采用有限统一映射；
未知错误继续失败关闭。备用仍须本次排他所有权、批准路径、device/inode、无链接、独立物理盘、可写及原截止。
备用成功只UNCONFIRMED，不升级COMPLETE；完整单轮诊断/Run/Wave身份不丢失。
wave_closure与receipt_persistence分别说明主封闭和备用保存；两个ContextVar正常/异常恢复，不跨Wave继承。
独立Supervisor原合同及Lease/pending/replace不放宽，不自动获得正式目录所有权。

## 验证与资源

实际Supervisor/Host/Launcher覆盖主身份/访问/写入/读回错误、无所有权/替换备用、双失败/逾期、
未知ValueError、正常主写、原Launcher备用及上下文恢复。原239/22/32/52/40/4/1测试范围不减，
B023/E501、R6、历史冻结、授权路径、绝对时间及最终回执合同保持；只新增本缺陷直接回归。
本地只用标准库unittest，临时文件限本轮S盘test-temp，宿主不装依赖、不运行pytest/Ruff。

Ruff0.16.4与当前锁定CI一致，全目录无缓存检查backend/tests/migrations/scripts/.github/actions。
旧容器全部保留且不启动，旧授权已消费；无可用快速环境时负责人条件式批准1个新固定App检查容器：
1CPU/2GiB、network=none、UID/GID10001、只读根/源码、CapDropALL/NNP、无真实.env/socket/额外swap。
180秒总预算、正常工作≤120秒、至少60秒退出预留；两类VHDX增长≤256MiB，证据≤16MiB。
无PG/卷/镜像/网络新增，不创建替代或重置预算，结束停止保留；不进行任何业务/数据库计算。

## 工程交付与停止

保留原v1-v5 manifest，必要时v6固定接续，仅OFFLINE_INTEGRITY_ONLY，不授运行权。
更新状态/决策/任务入口/性能基线和本任务书，原历史文本保留；当前CI只写提交时实际状态，不追填自身SHA另造提交。
新SHA正常触发Main/A4-1/A4-2/Publication，实际验证完整工程及最终聚合，不以test成功替代Main成功。
不重跑83dd3a5、不修改工作流/ci_status_summary.py。若仅聚合再次无步骤无日志失败，保存Job/Attempt/路由/SHA，
申请仅失败聚合Job的最小重跑；未经负责人批准不执行，不重跑完整CI或开展新CI诊断工程。

原11停止容器/11卷、原406份证据及波次文件、stash/backup、pytest缓存保留。
拟Wave f129cd9d-a474-42b8-9f35-1e25a6052583不创建、不消费、不批准；原8小时、1PG/1卷/9串行App、
Smoke10/23/6650×3、Small50/23/33250×3、Medium150/64/105900×3、250交易日预热/430自然日、
13/13/15块及原false参数不变，只接续既有申请，不建新申请工具或正式目录/批准文件。
三个批准开关均None；S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4执行false、
PERFORMANCE_OPEN，性能NOT_MEASURED，根0、样本0/9、FACTOR-03 NOT_STARTED。
必要整改与四条同SHA CI及聚合全部成功才REVIEW_READY；否则PARTIAL_WITH_HOLD，停止交ChatGPT独立审阅。
