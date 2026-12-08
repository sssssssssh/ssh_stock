# BIZ-PERF-FACTOR-02-BASELINE-01：正式九轮基线（部分完成）

负责人明确任务即执行意图。使用master干净固定测试SHA 7cbe1c8bfb5dd3e7ff8128cb3e22227a06a15d59、冻结业务4f78d02035c55c33bba5f46cbf16a154c1b2ff87，当前来源v15/ASTv5；不激活旧Owner常量、不执行旧批准流程。统一factor02_runner baseline仅调用一次，程序分配Wave 03879378-f654-40dd-aaac-faa1ad5033ae。本轮源码、测试、配置、模型、迁移、策略、阈值、工作流和历史manifest均未修改。

批准矩阵：Smoke10股票/23交易日/6650 Raw，Small50/23/33250，Medium150/64/105900，各3次串行，250预热交易日、430自然日支撑、13/13/15块、六开关及evaluate_signals=false。资源1PG17（2CPU/3GiB）、1独占卷、最多9串行App（2CPU/4GiB），同时最多2容器，无额外swap/网络/端口/镜像；原28800秒总体、27000秒九臂预算、330秒退出及各规模门槛保持。固定本地镜像与策略沿用现有合同，仅隔离合成使用，供应链/Registry来源仍限定风险。

## 实际结果：PARTIAL_BASELINE

| Arm | 规模 | 股票 / 请求交易日 / 实际Raw日线行 | 根任务秒 | 业务 / 发布 / 事务 |
| --- | --- | --- | ---: | --- |
| 1 | Smoke | 10 / 23 / 6650 | 87.675 | SUCCESS / PUBLISHED / CONFIRMED |
| 2 | Smoke | 10 / 23 / 6650 | 87.792 | SUCCESS / PUBLISHED / CONFIRMED |
| 3 | Smoke | 10 / 23 / 6650 | 87.978 | SUCCESS / PUBLISHED / CONFIRMED |
| 4 | Small | 50 / 23 / 33250 | 121.221 | SUCCESS / PUBLISHED / CONFIRMED |
| 5 | Small | 50 / 23 / 33250 | 119.479 | SUCCESS / PUBLISHED / CONFIRMED |
| 6 | Small | 50 / 23 / 33250 | 119.318 | SUCCESS / PUBLISHED / CONFIRMED |
| 7 | Medium | 150 / 64 / 105900 | 250.858 | SUCCESS / PUBLISHED / CONFIRMED |
| 8 | Medium | 计划150 / 64；未执行输入 | — | FAILED_BEFORE_BUSINESS |
| 9 | Medium | 计划150 / 64；未执行输入 | — | NOT_STARTED |

Smoke根耗时中位87.792秒，Small119.479秒，Medium三轮中位NOT_AVAILABLE。正式有效7/9，8次App准入/7次业务根；第9臂未启动。7轮均完整PG/App身份、资源及Lease门禁、真实Worker、SUCCESS/PUBLISHED、提交CONFIRMED、输出/独立退出/主回执确认，通过原合同后仅清理本轮成功自有合成数据库。Smoke及Small六项输入/输出摘要各三轮一致；Medium一份不能证明同规模三轮等价。

第8臂（Medium-2）在APP_MONITOR记录FileExistsError / F02_APP_MONITOR_FAILED，未进入业务。五份资源样本后留下lease-8.pending（ADMITTED），正式lease-8.json停留在上一份观测；最终撤销仍UNCONFIRMED，supervisor-8.json未形成。renew_lease使用排他pending创建，遗留pending使随后撤销碰撞；monitor_arm最终撤销位于初始准入异常保护之外、结果持久化之前。这解释了FileExistsError逃逸及缺失单臂回执。首次使pending残留的具体replace/guard异常没有保存，ROOT_CAUSE仍UNCONFIRMED；不推断为Windows共享冲突、权限或Docker故障。App日志为空。未做复现、源码修改、续租、pending删除、重试或新Wave。

App-8退出137、OOMKilled=false、PID0，PG退出0/PID0，Launcher退出CONFIRMED、Wave封闭CONFIRMED、运行锁正常释放；Lease撤销失败与容器停止确认分别记录。ADMITTED旧文件仍保留，不声称已撤销，不授予任何恢复权。无arm-8.start/db-intent/db-created/root-start/root/业务结果记录，7个业务根任务有证据，第9臂未创建。

## 有据性能结论及保护

因子总阶段中位71.981/95.359秒，Medium单次179.986秒。首次读取前中位65.505/65.996秒，Medium76.580秒；引擎4.914/22.933/79.393秒。前置区间占比较大，但专属源码校验/Git等待仍未独立测量。SQL6467/6794/10645次，execute1.997/4.189/18.778秒。完整阶段及限制见[验收记录](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#factor02-baseline-01-result)。本轮只分析，不实施业务优化。

整体资源退出1466.938秒，两类VHDX各512MiB；1PG/8App/1卷全停保留，无OOM/重启，同时最多2容器。历史29容器/18卷、1748 tracked全量原哈希、stash及backup ref、前轮132份证据保持。测量结束前工作区CLEAN，结束后仅更新治理文档；测量SHA与后续文档SHA分开记录。原始证据位于仓库同级独立临时证据目录的BIZ_PERF_FACTOR_02_BASELINE_01与本Wave目录，只提交必要安全结论，不提交原始凭据/inspect/数据库内容。

治理提交前运行必要文档/历史合同、链接/锚点/路径/敏感信息扫描及diff检查；实际文档提交和CI结果由回执绑定，不借用测试SHA结果。禁止为补齐样本重试或热修；交独立审阅后由负责人另行安排工程整改。S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、R1 V4 execution_authorized=false、PERFORMANCE_OPEN；不自动进入FACTOR-03。
