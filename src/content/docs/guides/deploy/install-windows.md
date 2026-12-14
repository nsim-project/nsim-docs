---
title: 在 Windows 上安装
description: 在 Windows 上直接运行纯 Go 单文件版 nSIM，使用系统托盘或 Windows 服务托管，并了解安装目录权限与功能差异。
sidebar:
  order: 3
---

nSIM 提供 Windows 原生单文件程序，覆盖 `windows/amd64`、`windows/arm64` 和 `windows/386` 三种架构。程序基于纯 Go（`CGO_ENABLED=0`）构建，不依赖外部运行库，也不弹出黑色命令行窗口，双击即可在右下角系统托盘运行。

## 开始之前

- Windows 10 / 11 或 Windows Server（`amd64`、`arm64` 或 `386`），可用内存建议 512 MiB 及以上。
- 安装目录与数据目录必须位于本地 **NTFS** 分区（支持持久 NTFS ACL），不支持 FAT32、exFAT 或 SMB 网络共享，也不要使用符号链接或目录联接。
- 从 [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) 下载对应架构的程序文件与同版 `SHA256SUMS`（文件名形如 `nsim_<版本>_windows_amd64.exe`）。

## 推荐安装目录

桌面托盘模式下，推荐将程序放在当前用户的私有目录：

```text
%LOCALAPPDATA%\nSIM\nsim.exe
```

这个目录默认仅授予当前用户、`SYSTEM` 和 `Administrators` 写入权限，满足应用内自动更新的安全校验要求。

:::caution[不要放在 C:\nSIM 或公共目录]
`C:\nSIM`、`C:\Users\Public` 等目录默认继承 `Users`、`Authenticated Users` 或 `Everyone` 的写权限。为防止其他低权限账号替换可执行文件，nSIM 在这类目录中会拒绝应用内自动更新（界面提示「程序目录对低权限用户可写，已拒绝应用内在线更新」，原因码 `unsafe_install_directory`）。

如果放在只读的 `C:\Program Files\nSIM` 并以普通桌面用户运行，nSIM 仍可启动（数据会自动写到 `%LOCALAPPDATA%\nSIM`），但无法执行应用内自更新。
:::

## 校验并放置程序

将下载的 `.exe` 与同版 `SHA256SUMS` 放在同一目录，在 PowerShell 中核对 SHA-256 摘要，确认一致后再复制到 `%LOCALAPPDATA%\nSIM\nsim.exe`（下面以 `amd64` 为例，请替换为实际版本号与架构）：

```powershell
$bin = 'nsim_v0.0.3_windows_amd64.exe'
$actual = (Get-FileHash -Algorithm SHA256 $bin).Hash.ToLower()
$expected = (Select-String -Path .\SHA256SUMS -Pattern "(^|\s)\*?$([regex]::Escape($bin))$").Line.Split()[0].ToLower()
if (-not $expected -or $actual -ne $expected) { throw "SHA-256 校验失败" }

$dir = Join-Path $env:LOCALAPPDATA 'nSIM'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Copy-Item $bin (Join-Path $dir 'nsim.exe') -Force
```

## 启动与系统托盘

双击 `%LOCALAPPDATA%\nSIM\nsim.exe` 即可启动：

- **首次运行自举**：若目录下尚无 `config\config.yaml`、数据库或主密钥，nSIM 会自动生成仅监听本机的最小配置（`server.port: "127.0.0.1:7575"`），并在启动就绪后自动打开浏览器访问 `http://127.0.0.1:7575` 进入首次使用引导。浏览器将 `127.0.0.1` 视为安全环境，本机可直接进行网页通话。
- **单实例唤起**：再次双击或运行 `nsim.exe` 不会重复拉起第二个进程，而是直接唤起正在运行的实例并打开网页管理界面。
- **工作目录规则**：不带 `-c` 时，若当前目录没有 `config\config.yaml`，程序会自动以 `nsim.exe` 所在目录作为工作目录，配置、数据库（`data\nsim.db`）、主密钥（`data\secrets\master.key`）和日志（`logs\`）都保存在同一目录，便于整体迁移。

点击任务栏右下角的 nSIM 托盘图标可随时打开管理界面；右键图标会显示以下菜单：

| 菜单项 | 说明 |
| --- | --- |
| 「打开 Web UI」 | 默认项，用系统默认浏览器打开当前实例的网页管理界面。 |
| 状态行（灰显） | 显示当前版本与运行或更新状态（如 `nSIM v0.0.3 · 运行中`、正在下载或发现新版本）。 |
| 「开机自启」 | 开关当前用户的登录自启，写入或移除 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` 下的 `nSIM` 项。若你整体移动了安装目录且旧路径已不存在，下次启动会自动修正注册表路径。 |
| 「自动更新」 | 与网页端「设置 › 关于 › 软件更新」中的自动安装开关双向同步。在完成首次引导并同意许可条款前，或安装目录权限不满足要求时，此项会置灰并注明原因。 |
| 「检查更新」 | 立即向更新源检查是否有新版本。 |
| 「打开数据目录」 | 在文件资源管理器中打开当前 `data` 目录。 |
| 「打开日志目录」 | 在文件资源管理器中打开当前 `logs` 目录。 |
| 「退出 nSIM」 | 优雅停止所有设备会话、保存数据库并退出进程。Windows 注销或关机时同样会触发优雅停机。 |

如需让局域网内其他设备访问，在完成首次引导设好管理员密码后，编辑 `config\config.yaml` 将 `server.port` 改为 `7575`（或指定局域网监听地址），放行 Windows 防火墙对应端口，然后重启 nSIM。

## 命令行参数与 Windows 服务

### 常用命令行参数

在 PowerShell 或命令提示符中运行 `nsim.exe` 时，除通用参数（`-c`、`-backend-only`、`-healthcheck`、`-reset-secrets` 和 `probe`）外，还提供两个 Windows 专用运行参数：

| 参数 | 作用 |
| --- | --- |
| `-no-tray` | 关闭右下角系统托盘图标与菜单，适合在用户会话内无界面运行。 |
| `-console` | 附着当前父进程控制台输出日志并关闭系统托盘，适合在终端前台排查问题。 |

运行 `nsim.exe probe`、`-healthcheck`、`-reset-secrets` 或 `-h` 时，若标准输出未被重定向到文件或管道，程序也会自动附着当前终端打印输出；使用管道或重定向（如 `nsim.exe probe --json > probe.json`）时保持标准流完整。全部参数见[配置文件与命令行参数](/reference/config-file/#命令行参数与子命令)。

### 以 Windows 服务运行

nSIM 无需额外的 `-service` 启动参数：当进程由 Windows 服务控制管理器（SCM）启动时，程序会自动识别为服务模式，停用系统托盘，并响应系统的启动、停止与关机事件。

以 `LocalSystem` 运行 Windows 服务时，请将 `nsim.exe` 放在仅对 `SYSTEM` 与 `Administrators` 可写的 NTFS 目录（例如 `C:\Program Files\nSIM\`），避免把服务程序放在普通用户可写的目录导致自更新校验拒绝。在管理员 PowerShell 中创建并启动名为 `nSIM` 的服务：

```powershell
New-Item -ItemType Directory -Force -Path 'C:\Program Files\nSIM' | Out-Null
Copy-Item '.\nsim_v0.0.3_windows_amd64.exe' 'C:\Program Files\nSIM\nsim.exe' -Force

sc.exe create nSIM binPath= "`"C:\Program Files\nSIM\nsim.exe`"" start= auto DisplayName= "nSIM"
sc.exe start nSIM
```

`LocalSystem` 对默认服务名 `nSIM` 拥有查询和启停权限，支持应用内自动更新与故障自动回退。如果使用自定义低权限服务账号，且该账号缺少控制自身服务的权限，应用内更新会自动停用（原因码 `service_control_unavailable`），届时请改用手动替换升级。

## Windows 功能支持一览

Windows 版涵盖日常使用的核心能力，仅少数依赖 Linux 内核子系统的功能仍限定在 Linux：

| 功能 | Windows 支持情况 | 说明 |
| --- | --- | --- |
| VoWiFi 语音、短信、彩信、RCS 与 USSD | 支持 | 含浏览器通话、录音、AI 转写与翻译、Linphone SIP 网关 |
| USB 智能卡读卡器 | 支持 | 直接使用系统原生 PC/SC（`WinSCard`）与即插即用监听，无需另装后台服务 |
| 蜂窝模组（WWAN / MBIM 与 AT 串口） | 支持 | 经 Windows 原生 MBN 接口与 COM 串口控制，支持移动数据、按卡入站代理与流量统计 |
| 模组原生语音音频桥 | 支持 | 纯 Go WASAPI 双向音频桥，严格绑定模组音频端点，不会误用电脑默认麦克风或扬声器 |
| 外置 `sing-box` 代理内核 | 支持 | 自动下载并校验 Windows 三架构（`amd64` / `arm64` / `386`）内核 |
| 外置 `evs-codec` 语音组件 | 支持 | 支持 Windows 三架构（`v0.2.2`）按需下载，后台静默运行无黑框 |
| 加密备份、热恢复、自动化与通知 | 支持 | 完整支持网页备份恢复与定时备份；`windows/386` 与 Linux 32 位一致，不含飞书通知渠道 |
| 应用内自动更新与自动回退 | 支持 | 经事务隔离守护进程完成崩溃一致替换与 120 秒试运行回退，见[升级与回退](/guides/deploy/upgrade/) |
| 主机侧 VoLTE（用户态 QMI + QMAP） | 仅 Linux | 需 Linux 下的高通 QMI 与 QMAP 数据面，Windows 暂不支持 |
| USB 硬件复位与端口断电重通自愈 | 仅 Linux | 依赖 Linux `sysfs` / `usbfs`；Windows 仍保留重建连接与 AT 软重启 |

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [用 USB 读卡器管理卡](/guides/devices/card-reader/) 或 [接管一台模组](/guides/devices/adopt-modem/)
- [升级与回退](/guides/deploy/upgrade/)，了解 Windows 应用内自动更新与回退保护机制
