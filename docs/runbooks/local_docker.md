# 空间本地 Docker 操作手册

这套部署使用全新的本地 PostgreSQL 17。没有导入云端数据。所有命令都在项目根目录的 Windows PowerShell 中执行，先打开 Docker Desktop 并等待引擎就绪。

## 第一次打开

1. 打开 [空间](http://127.0.0.1:5173/)，用户名为 `admin`。网页只监听本机。
2. 在本地查看 `.env.local` 的 `BOOTSTRAP_ADMIN_PASSWORD`。也可以运行下方命令，仅把初始密码复制到剪贴板。命令成功时没有屏幕输出。
3. 登录后在“修改密码”页输入当前密码，设置至少 8 个字符的新密码，保存后重新登录。以后用新密码。修改环境文件不能重置已存在的账号。

```powershell
((Get-Content -LiteralPath .env.local | Where-Object { $_ -like 'BOOTSTRAP_ADMIN_PASSWORD=*' }) -split '=', 2)[1] | Set-Clipboard
```

不要发送环境文件、密码、Cookie、Token 或完整的 Compose 配置输出。使用完密码后清理剪贴板。

## 从空库开始拉数据

1. 在“数据”页展开“拉取数据与任务”，点击“同步基础信息”，等任务成功并检查交易日历覆盖范围。
2. 设置日期，点击“拉取原始数据”。先用少量交易日确认接口可用，再按日期分段补齐历史行情。每次等上一项结束再继续。
3. 补算会往前读取约 250 个交易日的预热数据。若目标是 2026 年 1 月，可先从 2024 年 12 月起分段拉取至 2026 年 1 月底，具体以交易日历和质量检查结果为准。休市日需要日历记录，不要求有个股行情。
4. 覆盖完整后，在补算区域选择目标区间，点击“开始补算”。先试一个小区间，观察 Docker Desktop 中 Worker 的内存和任务进度。预热数据仍会占用内存。
5. 遇到 `TRADE_CALENDAR_UNVERIFIED` 先检查基础信息和日历。遇到 `raw prerequisites failed` 按提示补齐缺失的原始数据。不要连续提交相同的任务。

## 日常启停

Docker Desktop 的 Containers 页中，项目名为 `ssh_stock_local`。网页、后端、计算进程和数据库分别是 `frontend`、`backend`、`worker` 和 `postgres`。`migration` 负责建表和升级，显示 `Exited (0)` 表示正常完成。`scheduler` 初次部署暂未启用。

平时启动已有镜像，无需拉代码或重新构建。下面的命令也会检查并执行必要的表结构升级。

```powershell
docker compose --env-file .env.local -f docker-compose.local.yml up -d --no-build --wait
docker compose --env-file .env.local -f docker-compose.local.yml --profile scheduled ps -a
Invoke-RestMethod http://127.0.0.1:9034/health
```

关机、休眠、更新或停止前，先在页面确认没有正在运行或等待执行的任务。如果启用了调度，先停止调度并等待当前任务完成。暂停网页或关闭浏览器不会停止计算。

```powershell
docker compose --env-file .env.local -f docker-compose.local.yml --profile scheduled stop
```

## 可选的自动调度

调度器启动时会立即检查缺失任务并可能提交补数据或基础信息同步。首次手工初始化完成、确认希望自动执行后再启动。以下命令只启动调度器，要求数据库、后端和 Worker 已正常运行。

```powershell
docker compose --env-file .env.local -f docker-compose.local.yml --profile scheduled up -d --no-deps --no-build scheduler
```

启用后，整套启动和更新时也要在 `up` 前加 `--profile scheduled`。省略这个参数不会停止已运行的调度器。单独关闭自动调度用下面的命令。

```powershell
docker compose --env-file .env.local -f docker-compose.local.yml --profile scheduled stop scheduler
```

## 更新代码和修改配置

原来的 `docker-compose.yml` 仍用于外部数据库部署。本地始终指定 `.env.local` 和 `docker-compose.local.yml`。请勿直接运行不带文件参数的 `docker compose up`。

更新前备份重要数据，保留本地配置和手册。先看 `git status`，若拉取有冲突就停止，不要重置或清理工作区。以下命令适用于手动调度模式。

```powershell
git status --short --branch
git pull --ff-only origin master
if ($LASTEXITCODE -ne 0) { throw 'Git 更新失败，请先检查工作区' }
docker compose --env-file .env.local -f docker-compose.local.yml config --quiet
if ($LASTEXITCODE -ne 0) { throw '本地配置检查失败' }
docker compose --env-file .env.local -f docker-compose.local.yml build backend frontend
if ($LASTEXITCODE -ne 0) { throw '镜像构建失败，先保留正在运行的服务' }
docker compose --env-file .env.local -f docker-compose.local.yml up -d --no-build --wait
```

后端、Worker、调度器和表结构升级共用同一镜像。网络正常时也可以用下面一条命令代替上面的构建和启动两步。

```powershell
docker compose --env-file .env.local -f docker-compose.local.yml up -d --build --wait
```

若仅更换 Tushare Token 或地址，编辑 `.env.local` 后执行日常启动命令让 Compose 重新应用配置。已启用调度时带上调度参数。仅点击 Restart 不会重新读取新配置。不要把云端数据库连接填进来，也不要单独修改已有数据库的 `POSTGRES_PASSWORD`。

## 数据位置和备份

- Docker Desktop 的 Volumes 页里，`ssh_stock_local_pgdata` 是唯一的业务数据库卷，挂载至 PostgreSQL 的 `/var/lib/postgresql/data`。数据库仅供 Compose 内部访问。本机 Docker 数据磁盘位于 S 盘。
- 普通停止、重启、重新构建镜像可以保留该卷。不要删除此卷，不要执行 `down -v`、批量清卷或 Docker 恢复出厂设置。不要直接修改 Docker 的虚拟磁盘文件。
- 数据卷不能代替备份。以下可选操作会在项目的 `data/backups` 中创建一个独立文件。该目录已被 Git 忽略。文件包含私有业务数据和账号信息，请妥善保存。重要数据还应另存一份到可信的独立存储。

```powershell
New-Item -ItemType Directory -Path .\data\backups -Force | Out-Null
$file = 'stock-local-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.dump'
docker compose --env-file .env.local -f docker-compose.local.yml exec -T postgres pg_dump -U stock_local -d stock_db_local -Fc -f "/tmp/$file"
if ($LASTEXITCODE -ne 0) { throw '导出失败' }
docker compose --env-file .env.local -f docker-compose.local.yml exec -T postgres pg_restore -l "/tmp/$file" | Out-Null
if ($LASTEXITCODE -ne 0) { throw '备份目录检查失败' }
docker compose --env-file .env.local -f docker-compose.local.yml cp "postgres:/tmp/$file" ".\data\backups\$file"
if ($LASTEXITCODE -ne 0) { throw '备份复制失败' }
$remote = docker compose --env-file .env.local -f docker-compose.local.yml exec -T postgres sha256sum "/tmp/$file"
if ($LASTEXITCODE -ne 0 -or ($remote -split ' ')[0] -ne (Get-FileHash ".\data\backups\$file").Hash) { throw '文件校验失败' }
docker compose --env-file .env.local -f docker-compose.local.yml exec -T postgres rm -- "/tmp/$file"
Get-Item ".\data\backups\$file" | Select-Object Name,Length
```

上述检查验证归档目录和传输完整性。需要验证能否恢复时，请另建隔离数据库试恢复，避免覆盖当前库。

## 查看日志和故障诊断

```powershell
docker compose --env-file .env.local -f docker-compose.local.yml --profile scheduled ps -a
docker compose --env-file .env.local -f docker-compose.local.yml logs --tail 50 migration
docker compose --env-file .env.local -f docker-compose.local.yml logs --tail 50 backend worker
docker stats --no-stream
```

任务心跳超时且持续显示“取消中”时，记录任务 ID、最后心跳和 Worker 启动时间。参见[失联任务诊断与人工对账](data_job_manual_reconcile.md)。不要直接修改任务状态或清空数据库。

## 本次部署记录

初次部署基于代码 `9d23e1f`。Docker Hub 下载超时，后端使用本机缓存的 Python 3.12.14 及已安装的依赖，通过运行时锁文件和 `pip check` 校验。前端使用 Node 22 在容器内编译，使用锁文件验证依赖，并用经 Debian 签名索引校验的 Nginx 包提供页面。现有镜像可直接启动。后续标准重建需要能访问镜像源和软件包源。若再次超时，保留现有本地镜像和数据卷，先排查网络。
