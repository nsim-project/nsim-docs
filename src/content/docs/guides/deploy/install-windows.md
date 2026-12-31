---
title: 在 Windows 上安装
description: 在 Windows 桌面或服务中运行 nSIM，检查模组、安装目录和更新权限。
sidebar:
  order: 3
---

Windows 原生版可在系统托盘运行，也可装成服务。常用 USB 读卡器可直接用系统 PC/SC；蜂窝模组可使用 AT 串口与 WWAN 网卡，受支持模组缺少驱动时也可经 WinUSB 驱动引导接入（实验性）。和其他部署方式的完整能力对比见[各部署方式功能总对照表](/reference/platform-support/#各部署方式功能总对照表)。

## 开始之前

- Windows 10 / 11 或 Windows Server 2016 及以上，提供 `amd64`、`arm64`、`386` 版本。请下载与宿主机 CPU 架构匹配的原生版本（64 位 Windows 上应选原生 `amd64` 或 `arm64`，运行 32 位兼容模式 WOW64 或跨架构仿真无法执行 WinUSB 驱动绑定）。建议预留 512 MiB 内存。Windows Server 上的 WWAN 蜂窝数据不保证可用。 `386` 版为实验性版本，不支持飞书。
- 安装目录与数据目录必须位于本地 **NTFS** 分区（支持持久 NTFS ACL），不支持 FAT32、exFAT 或 SMB 网络共享，也不要使用符号链接或目录联接。
- 从 [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) 下载对应架构的程序文件与同版 `SHA256SUMS`（文件名形如 `nsim_<版本>_windows_amd64.exe`）。

:::caution
插境外卡前先在 Windows「设置 › 网络和 Internet › 手机网络」关闭自动连接和数据漫游。`WwanSvc` 在 nSIM 启动前、停止后或电脑唤醒期间可能自动联网；Windows 漫游防护**仅在 nSIM 运行期间对已唯一绑定的受管 WWAN 网卡生效**（不适用于经 WinUSB 用户态 USB 接入的模组路径），**不能承诺零漫游资费**。普通账号无权调高蜂窝网卡跃点数（路由保护会降级并提示），按卡代理仍可绑定网卡；管理员或服务把跃点数调到 `5000` 也只会降低优先级，Wi-Fi 或有线网络断开时电脑仍可能消耗这张卡的流量。另有默认关闭的管理员实验项 `windows_guard.experimental_disable_default_routes`（详见[配置文件](/reference/config-file/#windows_guard)）。目前已在 Windows 11 ARM64 实机验证冷启动、自更新自检、`nsim.exe probe` 与移远 EC25 USB 声卡探测，但 WinUSB 驱动引导、蜂窝 WWAN / MBIM 数据运行态、漫游防护与实验路由选项尚未在物理 Windows x64 / ARM64 真机上完成全面长跑实测，详见[防止漫游产生费用](/guides/devices/prevent-roaming-charges/)。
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

右键托盘图标可打开网页、数据或日志目录。托盘菜单支持简体中文和英文。勾选「登录时启动」后，nSIM 会随当前用户登录而启动。「自动更新」与网页「设置 › 关于 › 软件更新」同步。退出会断开通话和代理，等空闲后再选「退出 nSIM」。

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

:::caution
接管已识别的移远高通模组且 AT 通道可用时，Windows（包括传统 AT 串口与 WWAN 网卡模式以及用户态 USB QMI 模式）都会尝试写入持久的「开机即飞行」固件设置；经用户态 USB QMI 接入时还会尝试关闭模组内置 IMS/VoLTE（传统 AT 串口与 WWAN 网卡模式会保留模组原有内置 IMS/VoLTE 设置，不自动关闭也不自动恢复，但不代表其他固件设置不变）。上述固件写入成功后需重启模组才生效，**停止接管不会自动还原**。保留既有内置 IMS 状态并不保证模组原生通话一定能拨通，实际能否通话还取决于模组当前固件、运营商语音支持以及 WASAPI 音频设备匹配；Windows 上建议优先用读卡器走 VoWiFi。
:::

- **只有系统移动宽带接口**。没有 COM 口时，设备也可能显示为 `mbn`。可查看信号和驻网状态，部分详情不可用，也不能直接发送 AT 命令。正常工作的网卡无需改绑 WinUSB。
- **传统 COM + WWAN 模式**：漫游状态下，已唯一绑定的受管 WWAN 网卡默认拦截蜂窝数据（不影响语音、短信、AT 控制与已保存的普通「移动数据」偏好）。放行可能产生高额漫游费，确需漫游上网时核对资费后，在设备页点「临时允许使用漫游数据」并确认（仅本次运行对当前卡有效）；点「撤销临时授权」会立即断开漫游数据。未唯一匹配网卡时不会盲断未知系统网卡。串口被占用时请先退出占用它的程序。移动数据、换 IP 和按卡代理需要唯一匹配的 WWAN 网卡。
- **模组原生语音与探测**：模组原生通话需要 WASAPI 匹配模组的录音和播放设备（可先运行 `nsim.exe probe` 核对已识别的 USB 声卡与同模组复合设备归属，输出不含隐私信息）。自 v0.1.1 起，nSIM 会为模组自动匹配对应的 WASAPI 音频设备，通话中音频设备失效时最多尝试重连 3 次，匹配不清时不会借用电脑默认麦克风或扬声器。纯 AT 模组的 VoWiFi 仍属实验性，取决于固件能否在飞行模式下完成 SIM 鉴权。
- **外接读卡器冷复位与多进程协调（实验性）**：部分读取失败后，nSIM 可对已核实且由 nSIM 独占的外接单槽 PC/SC 读卡器尝试一次卡片冷复位（不会给 USB 端口断电）。托盘与 Windows 服务共用本机目录协调设备使用（首次由管理员或 SYSTEM 准备），设备忙时会阻止改绑驱动，权限不足时仍可查看只读诊断；意外退出后下次启动会核对卡、网卡和设置，仅撤销确由 nSIM 修改且未被改动的路由设置。
- **休眠唤醒**：电脑从休眠唤醒后，nSIM 会立即扫描到期的保号等定时自动化任务，并重新核对设备状态。
- 更多差异见[平台支持与功能限制](/reference/platform-support/)。

### 为缺少驱动的模组绑定 WinUSB 驱动（可选，实验性）

受支持的蜂窝模组插上 Windows 后，如果部分数据或控制接口缺少驱动（设备管理器显示 `Code 28`），可以通过 WinUSB 驱动引导绑定 Windows 自带的已签名 `winusb.inf`，免额外厂商驱动接入用户态 QMI / MBIM / AT。自 v0.1.1 起，兼容的 USB QMI/QMAP 模组经 WinUSB 接入后支持多路蜂窝数据连接，可分别为蜂窝彩信和实验性主机侧 VoLTE 建立独立连接（仅靠系统 WWAN 网卡不支持）。

操作前请先确认以下边界：

- 必须使用与宿主机 CPU 架构匹配的原生程序；64 位 Windows 上运行 32 位版本会提示「当前为 32 位兼容模式（WOW64）」并拒绝绑定。
- 引导采用严格白名单，跳过复合父设备 `usbccgp` 和 USB 音频接口（如 `MI_05`）以保持系统声卡可用，并默认保留已正常工作的系统移动宽带驱动 `wmbclass.sys`（「保留 wmbclass」）不覆盖。
- 通过 WinUSB 接入的模组走用户态网络栈，不经过宿主机 WWAN 网卡，因此不适用上述受管 WWAN 漫游拦截；通过用户态 USB QMI 接入已识别的移远高通模组且 AT 通道可用时，同样会尝试写入「开机即飞行」并关闭模组内置 IMS/VoLTE（写入成功后需重启模组才能生效，停止接管不会还原）。

绑定步骤：

1. 打开「设置 › 设备接管」，在「Windows WinUSB 驱动引导」分组核对待绑定的 `Code 28` 接口。
2. 点击「绑定系统 WinUSB 驱动」。以普通托盘运行时会弹出 Windows 管理员（UAC）确认窗口，批准后完成绑定并自动触发设备列表重扫（若取消确认，可随时重试）。
3. 多数情况绑定后即可在列表中看到模组；如果界面提示「需要重启系统生效」，先等通话和代理空闲，再重启电脑并接管；如果提示「驱动已绑定，重扫未完成」，点击「重新扫描」刷新设备列表。

也可在对应架构的管理员终端直接执行独立驱动绑定命令（不会与运行中的主进程冲突，但独立命令行执行不会自动触发运行中服务的设备重扫，绑定后需在网页点「重新扫描」或重启 nSIM）：

```powershell
.\nsim.exe -bind-winusb -instance-id "USB\VID_xxxx&PID_yyyy&MI_zz\..."
```

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [用 USB 读卡器管理卡](/guides/devices/card-reader/) 或 [接管一台模组](/guides/devices/adopt-modem/)
- [升级与回退](/guides/deploy/upgrade/)，了解 Windows 应用内自动更新与回退保护机制
