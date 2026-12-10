# 新Agent接续空间项目

按 AGENTS.md 规定顺序读取治理与业务文档，从 [STATUS](../PROJECT_STATUS.md#factor04-cpu-optimization-01-current) 和 [任务索引](tasks/README.md#factor04-cpu-optimization-01-current) 顶部交叉确认唯一任务；历史状态不授予执行权。跨电脑接续只需拉取 GitHub `master` 并阅读 `README.md`、`PROJECT_STATUS.md`、`PROJECT_ROADMAP.md`、`DECISION_LOG.md` 与本文档，无需历史聊天或原电脑临时目录。

1. **分支与保护边界**：只在 `master` 工作；先核对 `HEAD`、`origin/master`、GitHub `master` 与工作区状态，保护已有改动、`stash`/backup ref 及历史 Docker 资源，严禁 `reset`/`clean`/`force push` 或批量清理历史容器/卷。
2. **已完成阶段与当前状态（`FACTOR04_CPU_OPTIMIZATION_REVIEW_READY`）**：
   - **FACTOR-02**（9/9 正式基线 Wave `181fb70d`）：已获 ChatGPT 独立验收通过（`FACTOR02_BASELINE_INDEPENDENT_REVIEW_PASS`）；Smoke `84.080s` / Small `112.902s` / Medium `233.793s`。
   - **FACTOR-03**（重复源码检查优化 Wave `e07b67ff`）：12/12 配对达标，Small `110.773s → 46.571s`（`-57.96%`）、Medium `225.002s → 152.603s`（`-32.18%`），默认开关 `source_verify_optimization_enabled=False`。
   - **FACTOR-04（本轮最新）**：子任务 [BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01](tasks/BIZ-PERF-FACTOR-04-CPU-OPTIMIZATION-01.md) 已完成全部遗留整改、CI 与 12 轮单变量配对实测，现停止等待 ChatGPT 独立审阅，切勿擅自开启生产开关或启动 FACTOR-05。
3. **代码、遗留整改与工程质量基线**：
   - 候选代码执行 SHA：**`23dcf985b1054ed1d402710d4c6905d2df45d3d2`**（相比冻结业务 `4f78d020` 仅 3 个 `backend/` 文件有改动：`config.py`、`calculation_policy.py`、`factors/service.py`；`engine.py`、`data_publication.py`、`config/`、`migrations/` 零改动；生产默认优化开关全部 `False`）。
   - 补齐 FACTOR-03 三项遗留问题：（a）**B1 源码并发安全边界**（`O_DIRECTORY|O_NOFOLLOW` `dir_fd` + 读后目录项/inode 复核 + `st_ctime_ns`/读后 `lstat`，7 场景 RED→GREEN 8/8 PASS）；（b）**B2 ExecutionPolicy 开关持久化**（向后兼容 `v1`/`v2` 元数据，无 DB 迁移，防重启 OFF↔ON 互串，RED→GREEN 8/8 PASS）；（c）**B3 首次 Main CI (`48333405236` #1) 原始取证**（确认系无关历史测试 `test_perf03_lnx_offline_supervisor.py:693` 0.5s 子进程超时受 Runner CPU 抖动影响，未放宽断言/超时）；另修复 App 正常退出瞬间并发 `docker exec` 收到 `SIGKILL 137` 的监督器时序竞态。
   - 合同接续至 `v21` / `AST v11`（9 模块 208 函数，0 删除）/ `r1 v6`，全部历史合同原字节不变。
   - 四条 GitHub Actions CI 全部 **`attempt 1 SUCCESS`**：Main `48473730351`（**`9216 passed, 1 skipped, 0 failed, 0 errors`**，覆盖率 **`90.01%`**，Ruff 全绿，`test 63/63`）、A4-1 `48473730394`、A4-2 `48473730410`、Publication `48473730423`。
4. **12/12 正式单变量 OFF/ON 配对结果（Wave `099b90ad-d09f-444b-87d9-4728cea79f41`，`factor04-compare`，固定 `source_verify_optimization_enabled=true`，仅切换 `factor_cpu_optimization_enabled`，耗时 `1941.546s`，VHDX `+0.500 GiB`，证据 `6.91 MiB`）**：
   - **Small（3 OFF + 3 ON）**：端到端中位 **`47.587s → 31.971s`（-32.81%）**（较 F02 累计 **-71.68%**）；`engine.factors.compute` **`20.061s → 4.503s`（-77.55%, 4.46×）**；App 进程 CPU `-42.80%`；App 内存峰值 `227.31 → 228.96 MiB`（`+0.73%`）。
   - **Medium（3 OFF + 3 ON）**：端到端中位 **`154.401s → 106.687s`（-30.90%）**（较 F02 累计 **-54.37%**）；`engine.factors.compute` **`69.075s → 14.746s`（-78.65%, 4.68×）**；App 进程 CPU `-42.79%`；App 内存峰值 `371.06 → 370.93 MiB`（`-0.04%`，零增长）；PG 内存峰值 `1218.54 == 1218.54 MiB`。
   - **等价与安全**：12/12 `SUCCESS / PUBLISHED / CONFIRMED`，OFF vs ON 及跨 Wave 对比 FACTOR-03 `e07b67ff` 与 FACTOR-02 `181fb70d` 全部 10 张业务表摘要、业务 SQL 次数（`5,998 / 8,900`）与读写行数 **100% 字节一致**；12/12 排空/删库/Lease 撤销全确认、0 `.pending`、0 OOM。详见 [FACTOR-04 验收记录](acceptance/BIZ_PERF_FACTOR_04_CPU_OPTIMIZATION.md#factor04-cpu-optimization-01-result)。
5. **优化后新 TOP5 瓶颈、次生发现与下一阶段 FACTOR-05 方向（当前未启动）**：
   - `engine.factors.compute` 已降至 #3（`14.746s / 13.82%`）；Medium ON（`106.687s`）新瓶颈为：**#1 `trend.total`（`20.421s / 19.14%`）**、**#2 `opportunity.total`（`18.052s`）& 跨阶段 `candidate.lookup/store`（`16.678s + 7.039s`，lookup 放大 12.14× 且在 FACTOR-04 ON 突发压力下回弹 `+7.28s`）**、#3 `engine.factors.compute`（`14.746s`）、#4 `read.factors.*`（`14.021s`，对应既有开关 `factor_input_reuse_enabled`）、#5 剩余源码校验/交易状态（`9.370s / 7.680s`）。
   - 建议独立审阅批复后在 **FACTOR-05** 优先单变量实测 `factor_input_reuse_enabled`，并对 `candidate.lookup` 突发争用/超线性放大与 `trend.total` 做隔离剖析与定向优化。
6. **技术环境与资源现场**：
   - 后端 Python 3.12 + PostgreSQL 17（Docker 隔离实验，严禁在 Windows 物理机安装新业务依赖）；前端 Vue 3 + TypeScript + Vite；测试与验证优先使用 Docker 与 GitHub Actions。
   - 当前 Docker 现场：运行中容器 0，总保留 96 容器 / 26 卷（历史资源零删除，`factor02-active.lock` 已释放）。统一入口为 `python -B -m scripts.factor02_runner smoke|baseline|factor03-compare|factor04-compare`（详见 [环境恢复](DEVELOPMENT_ENVIRONMENT_SETUP.md)），无 Owner Approval/APPROVE，固定策略 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c` 与全部运行安全边界不变。
   - 剩余未确认项：固定性能镜像跨电脑完整构建链/Registry 来源及另一台电脑真实 Docker 恢复仍 `NOT_VERIFIED`；生产库、TuShare、百万行级实测与对外部署均未获权。

`FACTOR04_CPU_OPTIMIZATION_REVIEW_READY`、`PERFORMANCE_OPEN`、`FACTOR-05=NOT_STARTED`；`S3/S4 BLOCKED`、`W05 HOLD_REAL_EXECUTION`、`C2 NOT_ADMITTED`、`R1 V4/V5/V6 execution_authorized=false`。
