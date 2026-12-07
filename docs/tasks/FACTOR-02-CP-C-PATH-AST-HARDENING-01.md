# FACTOR-02-CP-C-PATH-AST-HARDENING-01

## 身份与范围

唯一主任务BIZ-PERF-FACTOR-02；master；基线f5b8974fba0f3f2b1e6a2dbe1a8c6cd099434a78。负责人批准路径治理、安全AST覆盖、回归及工程交付；不启动性能实验。Wave d12a4e4f-974b-4ba8-8eb1-abb64bc1f743、策略及冻结业务身份不变。

## 问题与实现

1. 正式批准路径含单机工作区，改为Path(__file__).absolute().parents[1]定位仓库，独立批准目录由仓库父目录、仓库名加.codex_tmp、factor02_approvals及固定Wave文件名构成。无新增路径管理框架、环境或CLI覆盖；原read_record、authorize及Host/Launcher函数不变。
2. 原测试实际仅覆盖4模块，原SOURCE_AND_TEST_PROTECTION声明8模块/186函数。新增[正式AST清单](../acceptance/factor02_safety_ast_contract.json)，清单和实际测试集合必须完全相等；历史ae162902固定Git函数AST及节点数构成预期。每个模块的全部函数（含方法/嵌套函数）和非白名单模块语句均比较。逐函数修改186项、每模块遗漏/新增及非授权常量均有拒绝负例。
3. 必要当前身份以[v10](../acceptance/factor02_measurement_sources_v10.json)接续；v1–v9原manifest/原Git对象保持，v9绑定f5b8974f。准入模块只改固定身份常量，函数不改；静态execution_authorized=false。历史保护证据不得覆盖。

## 白名单与修改范围

白名单见AST合同，限runtime策略激活绑定、launcher固定Wave/批准路径及两个仓库派生路径常量、admission版本/历史v8/v9映射及当前源码摘要映射。任何函数变化仍拒绝。允许改动：launcher、admission必要身份常量、launcher单元测试、两个新增验收合同、本任务、PROJECT_STATUS、DECISION_LOG及任务README。

本轮修改文档仅用仓库相对路径或角色描述；扫描全部Git跟踪文件和最终Diff，区分既有历史路径、合成路径夹具与本次新增机器路径。不修改历史证据字节或冻结身份，不隐藏已有历史扫描发现。跨工作区批准文件定位测试不代表放宽原现场资源/布局约束。

## 验证与交付

- 原路径实现3项RED；旧AST测试对模拟准入函数变更仍通过的缺口证据保留。
- 146项定向标准库unittest PASS，0失败/错误/跳过；原138项不减少，新增8项。
- Python语法、git diff --check、AST一致性、路径扫描及治理/冻结合同均为必要检查；全目录Ruff与完整pytest使用既有GitHub工程CI，不安装宿主依赖或新增容器。
- 基线四条CI SUCCESS、8923 passed/0 failed/1原有skipped、90.04%不归于本次新源码。新提交CI=PENDING_AT_COMMIT；本轮最终SHA、四条工作流、原始日志/JUnit、覆盖率及聚合结论由外置执行回执绑定，避免追填自身SHA循环提交。失败不重跑制造绿色。
- 精确暂存并正常提交/推送master；不修改CI工作流、依赖、业务算法、数据库模型或迁移。保留所有历史资源/证据/Git引用。

## 授权与停止条件

本轮未创建正式批准、未输入APPROVE、未执行旧部署命令、未调用正式Launcher、未创建性能容器/卷、未连接用户数据库、未启动任何性能实验。旧候选过期且保持，不续期或复用。

S3/S4 BLOCKED；W05 HOLD_REAL_EXECUTION；C2 NOT_ADMITTED；R1 V4 execution_authorized=false；PERFORMANCE_OPEN；性能基线NOT_MEASURED。完成代码、必要测试和同SHA完整CI后停止，交ChatGPT独立审阅；不自动进入CP-C新授权或CP-D，不进入FACTOR-03。
