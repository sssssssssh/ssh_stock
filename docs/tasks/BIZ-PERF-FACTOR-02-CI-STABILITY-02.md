# BIZ-PERF-FACTOR-02-CI-STABILITY-02

## 当前范围

唯一主任务BIZ-PERF-FACTOR-02，CP-D。以92ca2d25978440779d59adcf38725963c8cf26ff为开发基线，
本轮仅Worker重连测试稳定性整改与一次Docker只读连通核验；不启动性能波次或FACTOR-03。
详细实际事实以[当前状态](../../PROJECT_STATUS.md#ci-stability-02-current)、
[基线](../acceptance/BIZ_PERF_FACTOR_02_BASELINE.md#ci-stability-02-baseline)及
[决策](../../DECISION_LOG.md#dec-20261202-biz-perf-factor-02-ci-stability-02)接续。

## 实施与验收约束

1. 保留原失败Main 46886799961 attempt 1及原工件；精确历史断言UNKNOWN。
2. 定位共享sleep、缓存配置、ContextVar及心跳边界；确定性RED/GREEN分别保存，
   测试隔离缺陷与历史根因确认程度分别判断，不伪称生产修复。
3. 优先仅改test_job_worker.py，保留真实run_worker及精确loop/backoff/loop/stopped断言；
   增加退避、异常、上下文、数据库禁止访问及心跳生命周期回归，不弱化原有业务测试。
4. 本地无法完整导入应用时明确未执行，使用新SHA既有四条CI验证完整pytest、Ruff、构建、
   迁移与聚合门禁；不安装宿主依赖、不新增workflow、不重跑旧CI或失败CI。
5. Docker只读命令采用固定脱敏分类，端点不可达即停引擎检查；不改配置或重启宿主。
   恢复后仅复用原V3一次新D0记录，不改旧one-use claim。新资源须另行明确批准，
   D0、容量和授权齐备才可D1—D4，不签发正式ADMITTED lease。
6. 证据仅存负责人指定S盘仓库外本轮目录，保持LOCAL_ONLY；不提交原始日志或凭据。
7. 正常提交推送master，一次新SHA四条既有CI；任一失败保留证据并停止。

## 保护与接续

旧波次、8小时预算、原资源、历史证据、stash/backup ref不改；不exec旧容器，
不创建/启动/停止/删除资源。当前引擎不可达，旧资源完整存在性UNCONFIRMED。
S3/S4 BLOCKED、W05 HOLD_REAL_EXECUTION、C2 NOT_ADMITTED、
R1 V4 execution_authorized=false、PERFORMANCE_OPEN保持。
业务根0、有效样本0/9、PERFORMANCE_BASELINE=NOT_MEASURED。
本轮完成后停止并交ChatGPT独立审阅，新性能波次另需明确授权。
