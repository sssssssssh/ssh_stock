# 空间：开发环境恢复

本说明以已提交仓库为接续入口。先核对[当前状态](../PROJECT_STATUS.md#factor02-baseline-01-current)和[任务索引](tasks/README.md)，不照抄历史实验的批准、Wave或资源名称。

## 1. 获取代码与基础环境

安装并正常启动 Docker Desktop Linux 引擎，使用已有 Git 与 Python 3.12（当前宿主验证解释器为3.12.7）。不要求在 Windows 安装项目 Python 包；项目依赖通过已有测试镜像或 GitHub Actions 执行。进入自己选择的父目录：

```powershell
git clone https://github.com/sssssssssh/ssh_stock.git
Set-Location ssh_stock
git status --short --branch
git rev-parse HEAD
git ls-remote origin refs/heads/master
docker version
docker context show
docker info --format '{{.OSType}} {{.MemTotal}} {{.NCPU}}'
```

普通开发依赖以 `requirements.lock` 为准，前端以 `frontend/package-lock.json` 为准；CI安装/测试命令见 `.github/workflows/ci.yml`。普通 Dockerfile 可以构建产品服务，但它不是以下历史固定测量镜像的可复现来源，不保证相同镜像ID。

## 2. 固定测量镜像与已知恢复缺口

| 角色 | 固定本地镜像ID |
| --- | --- |
| App | sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696 |
| PG17 | sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536 |

策略摘要 `14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c`。
使用 `docker image inspect` 核对以上ID、linux/amd64。ID是本地内容身份，不是已验证的Registry可拉取地址。镜像完整构建链和Registry分发尚未验证；新电脑缺少镜像时停止运行，取得可信分发来源并核验，不能自行替换摘要或声称已经恢复。当前仓库足以恢复开发上下文，尚不能仅靠Clone证明固定镜像真实恢复成功。

FACTOR-02宿主采样目前支持 Windows Docker Desktop、实际配置VHDX及两个独立物理磁盘。Linux/macOS可阅读、开发和运行其适用的离线测试；当前正式宿主采样不承诺跨操作系统运行。

## 3. 独立合成Smoke

先明确任务范围。Smoke次数、累计资源与截止以[当前任务](tasks/README.md)为准，成功后停止；以后执行仍需负责人明确下达任务，但无需Owner Approval、APPROVE或部署凭证。程序不读取聊天。不要启动任何历史容器。

门槛：宿主可用内存至少10GiB，Docker至少9GiB和4逻辑CPU；App 2CPU/4GiB、PG17 2CPU/3GiB且无额外swap。主证据与VHDX所在物理盘必须与备用目录的物理盘独立，磁盘/内存下限由现有ResourceGuard强制检查。

在本机设置两个路径变量，只保存在当前终端，使用实际Docker配置的VHDX与独立物理磁盘上的备用父目录。路径不能是网络、符号链接、junction或共享生产目录：

```powershell
# 先用 Read-Host 填入当前电脑真实路径，不把本机路径写回源码。
$factor02Vhdx = Read-Host 'Docker实际配置VHDX完整路径'
$factor02Fallback = Read-Host '独立物理磁盘上的专用备用父目录'
python -B -m scripts.factor02_runner smoke --vhdx "$factor02Vhdx" --fallback "$factor02Fallback"
```

入口自动预检、分配新UUID、排他建立运行目录与锁，仅创建一个独立PG17、一个新卷和一次App，共用现有业务引擎。App UID/GID10001、只读根/源码、CapDrop ALL、NNP，无宿主端口；PG network=none，App共享精确PG网络命名空间，不访问外网。密码只生成到新私有目录并只读挂载，不在参数、文档或日志中输出。

程序验证最终PG服务/marker/system_identifier后，以已有迁移将新合成数据库升级到 `0058_data_publication`，种入10股票/6650 Raw行，250交易日预热/430自然日支撑，运行真实13块因子链、Job及Publication。不要手动在用户数据库运行种数、清库或降级。成功要求SUCCESS/PUBLISHED、事务确认、输出核验和退出证明；Smoke永远不计正式性能样本。

单臂1800秒、根任务900秒、退出预留330秒、数据库增长512MiB、VHDX单臂两类各1GiB；具体Smoke累计资源上限以独立任务书为准；不得将历史7200秒额度用于新的执行。失败不自动补跑，保留新资源和安全报告。`factor02-active.lock`存在时先查原PID、Wave及退出证据，不删除锁来绕过活动或未知任务。

正式 `baseline` 子命令使用同一引擎，要求洁净固定提交、当前v15静态源码合同和原九轮计划；最近基线已执行一次并封闭：有效7/9，见当前状态；本说明不授权新一次调用。所有历史已消费Wave永不恢复。

## 4. 工程测试与普通产品部署

优先使用已有合法测试环境或正常推送后的四条GitHub Actions，不因本说明自动创建额外资源。已具备依赖且指向独立标记PG17的测试环境：

```powershell
python -B -m unittest tests.unit.test_factor02_runner
python -m pytest
python -m ruff check backend tests migrations scripts
git diff --check
```

完整测试含真实PG17集成；`TEST_DATABASE_URL`、`V14_TEST_INSTANCE`和`V14_TEST_SYSTEM_IDENTIFIER`必须匹配明确自有测试实例，具体fixture见 `scripts/v14_test_database.py`。不要将云端stock_db或普通用户业务库当作测试目标。CI保留70%覆盖率门槛和原安全插件。

普通产品服务的 `.env.example` 仅作配置模板；私有 `.env`不提交、不打印。根Compose使用外部PG17，不会替你创建隔离测试库；它包含migration、backend、worker、scheduler、frontend，`up`会启动任务执行者，只能在明确允许的产品环境执行。迁移依次运行 `python -m alembic upgrade head`、`python -m alembic current`、`python -m alembic heads`，且current/heads一致；迁移不会拉TuShare或计算因子。FACTOR-02测量源码挂载禁止含真实 `.env`。

## 5. 验收边界

干净检出能读取文档/找到任务不等于新电脑已经实际运行。CI、Docker镜像构建、真实Smoke、正式性能和生产许可分别判断。不要复制原电脑23个容器、15个卷或临时目录来伪造恢复。保留必要结论在GitHub，原始安全日志可本地保存。


## 6. 当前部分基线与恢复边界

测试SHA7cbe1c8b、Wave03879378-f654-40dd-aaac-faa1ad5033ae有效7/9；Smoke/Small各3次，Medium只有1次。第8臂Lease pending残留/撤销UNCONFIRMED，容器已停且Wave封闭，不运行旧命令来补Medium，不删除锁/Lease材料绕过故障。当前先独立审阅后另行工程整改，正式九轮未完整通过。开发可从Git恢复源码和必要结论，不要求复制旧资源；本次后续文档提交不能冒充实际测量SHA。完整固定镜像供应链/跨电脑运行仍未验收。
