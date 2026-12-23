---
title: 在 Windows 上安装
description: 在 Windows 桌面或服务中运行 nSIM，检查模组、安装目录和更新权限。
sidebar:
  order: 3
---

Windows 原生版可在系统托盘运行，也可装成服务。常用 USB 读卡器可直接用系统 PC/SC，蜂窝模组需要可用的 AT 串口（COM）。

## 开始之前

- Windows 10 / 11 或 Windows Server 2016 及以上，提供 `amd64`、`arm64`、`386` 版本。建议预留 512 MiB 内存。Windows Server 上的 WWAN 蜂窝数据不保证可用。
- 安装目录与数据目录必须位于本地 **NTFS** 分区（支持持久 NTFS ACL），不支持 FAT32、exFAT 或 SMB 网络共享，也不要使用符号链接或目录联接。
- 从 [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) 下载对应架构的程序文件与同版 `SHA256SUMS`（文件名形如 `nsim_<版本>_windows_amd64.exe`）。

:::caution
插境外卡前先在 Windows「设置 › 网络和 Internet › 手机网络」关闭自动连接和数据漫游。`WwanSvc` 在 nSIM 启动前、停止后或电脑唤醒期间可能自动联网；Windows 防护仅在 nSIM 运行期间对唯一绑定的受管 WWAN 网卡生效，**不能承诺零漫游资费**。普通账号无权调高蜂窝网卡跃点数（路由保护会降级并提示），按卡代理仍可绑定网卡；管理员或服务把跃点数调到 `5000` 也只会降低优先级，Wi-Fi 或有线网络断开时电脑仍可能消耗这张卡的流量。另有默认关闭的管理员实验项 `windows_guard.experimental_disable_default_routes`（详见[配置文件](/reference/config-file/#windows_guard)）。目前已在 Windows 11 ARM64 实机验证冷启动、自更新自检、`nsim.exe probe` 与移远 EC25 USB 声卡探测，但蜂窝 WWAN / MBIM 数据运行态、漫游防护与实验路由选项尚未在物理 Windows x64 蜂窝硬件上实测，详见[防止漫游产生费用](/guides/devices/prevent-roaming-charges/)。
:::

## 推荐安装目录

桌面托盘模式下，推荐将程序放在当前用户的私有目录：

```text
%LOCALAPPDATA%\nSIM\nsim.exe
```

应用内更新检查实际写权限和 NTFS 访问控制列表（ACL）。当前账号需要能写入程序目录，其他普通账号不应有写权限。

未指定 `-c` 且工作目录没有 `config\config.yaml` 时，如果程序目录只读，nSIM 仍可启动。桌面版在 `%LOCALAPPDATA%\nSIM` 保存数据，服务版用 `%ProgramData%\nSIM`，两种情况均停用应用内更新。

## 校验并放置程序

下方两种安装示例都会覆盖目标位置的同名程序。已有安装请按[升级与回退](/guides/deploy/upgrade/)操作。

将下载的 `.exe` 与同版 `SHA256SUMS` 放在同一目录，在 PowerShell 中核对 SHA-256 摘要，确认一致后再复制到 `%LOCALAPPDATA%\nSIM\nsim.exe`（下面以 `amd64` 为例，请替换为实际版本号与架构）：

```powershell
$bin = 'nsim_v<版本>_windows_amd64.exe'
$actual = (Get-FileHash -Algorithm SHA256 $bin).Hash.ToLower()
$expected = (Select-String -Path .\SHA256SUMS -Pattern "(^|\s)\*?$([regex]::Escape($bin))$").Line.Split()[0].ToLower()
if (-not $expected -or $actual -ne $expected) { throw "SHA-256 校验失败" }

$dir = Join-Path $env:LOCALAPPDATA 'nSIM'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Copy-Item $bin (Join-Path $dir 'nsim.exe') -Force
```

## 启动与系统托盘

双击 `%LOCALAPPDATA%\nSIM\nsim.exe` 即可启动：

- **首次运行自举**：若目录下尚无 `config\config.yaml`、数据库或主密钥，nSIM 会自动生成仅监听本机的最小配置（`server.port: "127.0.0.1:6746"`），并在启动就绪后自动打开浏览器访问 `http://127.0.0.1:6746` 进入首次使用引导。浏览器将 `127.0.0.1` 视为安全环境，本机可直接进行网页通话。
- **单实例唤起**：再次双击或运行 `nsim.exe` 不会重复拉起第二个进程，而是直接唤起正在运行的实例并打开网页管理界面。
- **数据位置**。按上面的推荐目录安装后，配置、数据库、主密钥和日志都在程序目录下。迁移时保留整个目录。

右键托盘图标可打开网页、数据或日志目录。托盘菜单只显示简体中文。「开机自启」在当前用户登录时启动程序。「自动更新」与网页「设置 › 关于 › 软件更新」同步。退出会断开通话和代理，等空闲后再选「退出 nSIM」。

重启会中断通话和代理。如需局域网访问，先完成引导并设置管理员密码，再把 `config\config.yaml` 中的 `server.port` 改为 `6746` 或指定局域网监听地址，放行防火墙端口，等空闲再重启 nSIM。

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
Copy-Item '.\nsim_v<版本>_windows_amd64.exe' 'C:\Program Files\nSIM\nsim.exe' -Force

sc.exe create nSIM binPath= "`"C:\Program Files\nSIM\nsim.exe`"" start= auto DisplayName= "nSIM"
sc.exe start nSIM
```

应用内更新还需要服务账号能查询、启动和停止自身服务。新版在 120 秒内未通过健康检查会自动回退，手动回退到上一版的期限为 7 天或到下次更新，以较早者为准。

## 连接模组前

Windows 不支持主机侧 VoLTE。接管模组时，nSIM 不会自动关闭模组内置的 IMS/VoLTE，而是保留模组既有固件状态，也**不会自动恢复**此前已被关闭的内置 IMS/VoLTE。保留既有状态并不保证模组原生通话一定能拨通，实际能否通话还取决于模组当前固件、运营商语音支持以及 WASAPI 音频设备匹配；Windows 上建议优先用读卡器走 VoWiFi。

- 漫游状态下，唯一绑定的受管 WWAN 网卡默认拦截蜂窝数据（不影响语音、短信、AT 控制与已保存的普通「移动数据」偏好）；确需漫游上网时须在设备页显式确认「允许本次漫游数据」（仅本次运行对当前卡有效，可能产生高额漫游费），并可随时点「撤销本次漫游放行」断开。未唯一匹配网卡时不会盲断未知系统网卡。
- 串口被占用时，请先退出占用它的程序。AT 支持扫描和手动选网。纯 AT 模组的 VoWiFi 仍属实验性，取决于固件能否在飞行模式下完成 SIM 鉴权。
- 移动数据、换 IP 和按卡代理需要唯一匹配的 WWAN 网卡。模组原生通话另需 WASAPI 匹配模组的录音和播放设备（可先运行 `nsim.exe probe` 核对已识别的 USB 声卡与同模组复合设备归属，输出不含隐私信息），匹配不清时不会借用电脑默认麦克风或扬声器。
- 更多差异见[平台支持与功能限制](/reference/platform-support/)。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [用 USB 读卡器管理卡](/guides/devices/card-reader/) 或 [接管一台模组](/guides/devices/adopt-modem/)
- [升级与回退](/guides/deploy/upgrade/)，了解 Windows 应用内自动更新与回退保护机制
