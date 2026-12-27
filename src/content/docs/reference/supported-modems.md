---
title: 支持的模组与主机
description: USB 读卡器与多厂商蜂窝模组的选型建议与能力对比、用 nsim probe 脱敏探测硬件，以及主机与 CPU 架构要求。
sidebar:
  order: 2
---

选读卡器还是蜂窝模组，先看你是否需要驻网。不同系统可用的驱动和功能见[平台支持与功能限制](/reference/platform-support/)。

- **只用 VoWiFi 收短信和打电话**，优先选 USB 读卡器。读卡器没有蜂窝射频，通话和短信仍可能按套餐收费。
- **需要移动数据、代理或主机侧 VoLTE**，可选移远 EC20。主机侧 VoLTE 在 Linux 原生搭配支持 QMAP 多路数据的兼容高通 QMI 模组上已验证；无内核驱动的 Linux 容器、绑定 WinUSB 后的 Windows 与原生 macOS 也可经用户态 USB QMI 路径使用（实验性）。
- **笔记本拆机 M.2 MBIM 模组**不支持主机侧 VoLTE，部分型号需先解除 FCC 锁。

接上硬件后以界面「设备 › 模组 › 型号能力」或主机运行的 `nsim probe` 结果为准。

## 支持分级

| 分级 | 含义 |
| --- | --- |
| 官方真机验证 | 已在真实硬件和真实运营商现网上逐项跑通。 |
| 社区实测 | 通过社区提交的 `nsim probe` 脱敏报告与现网反馈，按能力记录可用项与限制。 |
| 通用实验 | 基于标准 3GPP AT、QMI、MBIM 协议或规格书适配，尚未逐项真机实测。 |

型号能力会分别注明已验证、规格书、未验证或不支持。协议或规格书列出能力不代表已经在真实网络上跑通。

## 硬件形态与能力对比

下表按 Linux 下的连接方式列出。Windows 使用系统移动宽带接口时，即使没有 COM 口也可识别为 `mbn`，部分详情不可用。受支持的模组还可经 Windows WinUSB 或 macOS IOKit 接入。

| 硬件形态与典型型号 | 分级 | eSIM 管理 | VoWiFi | 移动数据 / 入站代理 | VoLTE 与模组语音 |
| --- | --- | --- | --- | --- | --- |
| **USB 智能卡读卡器**（SCR Prime、常见 USB CCID / PC/SC 读卡器、多槽卡池） | 官方真机验证（VoWiFi）/ 实验性（eSIM） | 支持（实验性） | 支持（无射频、需已开通服务） | 不适用 | 不适用 |
| **高通 QMI + QMAP 模组**（移远 EC20 / EC25 / EG25 / EM20 / RM500Q / RM520N、芯讯通 SIM7600G-H / SIM8200、Sierra QMI 模式） | 官方真机验证（EC20）/ 通用实验（其余） | 支持 | 在「飞行模式」下使用 | 支持 | EC20 主机侧 VoLTE 与原生语音均已验证，其余为通用实验 |
| **通用 MBIM 模组**（Sierra EM7430 / EM7455 / EM7565 / EM9191、Dell DW5821e / DW5930e、广和通 L850-GL / FM350-GL、Telit LN920） | 通用实验 | 支持 | 受限（**不关闭蜂窝射频**） | 支持 | 不支持主机侧 VoLTE；原生语音不支持或受限 |
| **纯 AT 串口 + 网卡模组**（移远 EC200 / EC600、芯讯通 A7670、合宙 Air780E 等） | 通用实验 | 视固件支持 | 通用实验 | 仅下方 EC200U 组合可由 nSIM 拨号 | 不支持主机侧 VoLTE；原生语音未验证 |

选型前需要注意的几条硬边界：

- **Linux AT 联网**仅支持移远 EC200U，USB 标识为 `2c7c:6005`，固件为 `EC200UCNAAR02A05M08`。必须能唯一匹配系统网卡，驱动为 `cdc_ether`、`rndis_host` 或 `cdc_ncm`，仅支持 IPv4。其他型号能发 AT 命令也不代表能由 nSIM 拨号。
- Linux 通用 MBIM 模组使用 VoWiFi 时仍可能驻网。境外卡优先选读卡器，使用模组前先核对[插卡顺序](/guides/devices/prevent-roaming-charges/)。
- **主机侧 VoLTE 需兼容的高通 QMI + QMAP**：Linux 原生内核驱动已验证；无内核驱动的 Linux 容器、绑定 WinUSB 后的 Windows 与原生 macOS 经用户态 USB QMI 支持（实验性）。Windows 传统 COM + WWAN、MBIM（无论 USB 还是 PCIe MHI）和纯 AT 模组不支持主机侧 VoLTE。
- **视频通话、RCS、实时文字与 EVS**：由 nSIM 主机侧协议栈实现，与模组自带能力无关，目前均属实验性功能，见[功能成熟度](/concepts/maturity/)。

## 用 `nsim probe` 探测硬件

购入新模组、排查驱动绑定或向社区反馈兼容性时，可运行内置只读子命令 `nsim probe`。它无需配置文件、不启动服务，也不打开数据库。

主动探测会访问控制口，可能影响正在使用的设备，请先确认占用和断线影响。指定输出文件会覆盖同名文件，请使用新路径。

```bash
# 被动只读扫描（推荐首跑）：不打开任何 /dev 串口或控制口，可在 nSIM 运行中安全执行
/opt/nsim/nsim probe

# Docker 容器内运行
docker exec nsim /app/nsim probe

# 输出不含隐私信息的 JSON 报告或保存到文件
/opt/nsim/nsim probe --json
report=$(mktemp) && /opt/nsim/nsim probe --out "$report" && echo "$report"

# 可选只读主动探测：读取固件版本与标准能力列表，不发写命令、不查卡号
/opt/nsim/nsim probe --active --json
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `--active` | 关闭 | 启用只读主动探测（仅查标准固件与服务信息，不下发写命令或私有命令）。建议先停用占用串口的服务，或经 `qmi-proxy` / `mbim-proxy` 共享访问。 |
| `--json` | 关闭 | 在标准输出打印格式化后的已脱敏 JSON 报告。 |
| `--out <文件>` | 空 | 将已脱敏 JSON 报告写入指定文件。 |
| `--timeout <时长>` | `3s` | 单次主动探测的超时时间，须为正时长（仅 `--active` 生效）。 |
| `--sys-root` | `/sys` | 离线分析的 sysfs 根目录 |
| `--proc-root` | `/proc` | 离线分析的 procfs 根目录 |

探测结果已脱敏。对外分享前再检查一次，只附必要的型号、驱动和异常信息。

## 常见蜂窝模组型号

nSIM 综合固件版本前缀、型号名与 USB VID/PID 识别型号；未收录型号显示为「未知型号」，仅发送标准协议命令。

### 移远 4G 与 LTE-A / 5G

| 型号系列 | 覆盖型号 | 制式 | 主机侧 VoLTE | 模组语音 / USB 声卡 | eSIM 与其他能力 |
| --- | --- | --- | --- | --- | --- |
| EC20 | EC20 各地区版本 | 4G | 已验证 | 已验证 | eSIM、定位灯、彩信均已验证 |
| EC25 / EC21 / EG25 / EG21 / EG9x | EC25、EC21、EG25、EG21、EG91、EG95 | 4G | 规格书 | 规格书 | eSIM、彩信为规格书；EC25 定位灯为规格书 |
| EM05 | EM05（M.2） | 4G | 未验证 | 未验证 | eSIM、彩信为规格书 |
| EG06 / EM12 / EM20 | EG06、EM06、EM12、EG12、EM120R、EM160R、EM20、EG20 | 4G LTE-A | 视固件与 QMAP | 未验证 | eSIM 为规格书 |
| RM500Q / RM520N | RM500Q / RM502Q / RM505Q / RM510Q / RG500Q / RG502Q；RM520N / RM521F / RM530N / RG520N / RG530F | 5G | 视固件与 QMAP | 未验证 | eSIM 为规格书 |
| EC200 / EC600 / EG800 | 非高通平台（纯 AT） | 4G Cat 1 | 不支持 | 未验证 | 机型档案未验证，eSIM 视固件。不支持定位灯与彩信 |

### 其他厂商通用模组（通用实验）

| 厂商与型号 | 控制面 | 主机侧 VoLTE | eSIM 管理 | 备注 |
| --- | --- | --- | --- | --- |
| Sierra Wireless EM7430 / EM7455 / EM7565 / EM9191 | USB MBIM / QMI | MBIM 不支持；QMI 待实测 | 支持 | 部分拆机卡需先解锁 FCC |
| 芯讯通 SIM7600G-H / SIM8200 | QMI / AT | QMI 通用实验 | 支持 | 无标准 USB 声卡 |
| Dell / Foxconn DW5821e / DW5930e；广和通 L850-GL / FM150 / FM350-GL；Telit LN920 | USB / PCIe MHI MBIM | 不支持 | 支持 | VoWiFi 不关射频；部分拆机卡需先解锁 FCC |
| 芯讯通 A7670、合宙 Air780E 等 | 纯 AT + 系统网卡 | 不支持 | 视固件 | 仅支持标准 3GPP AT 与系统网卡绑定 |
| 大疆蜂窝模组（`2ca3:4006`）、紫光展锐（Unisoc）平台模组 | 用户态 USB / 通用协议 | 不支持 | 视固件 | 通用实验识别，不会触发移远高通专用配置写入 |

## USB 智能卡读卡器

常见 USB CCID / PC/SC 智能卡读卡器在不同平台均即插即用：Linux 上标准 CCID 读卡器由 nSIM 经 `/dev/bus/usb/` 直接访问，无需额外驱动，支持多卡槽与挂死自动复位；其他受支持型号可经 PC/SC 接入（Docker 镜像已内置 `pcsc-lite` 与 `libccid`，裸机部署安装宿主机 `pcscd` 和 `libccid` 即可）。Windows 经系统原生 PC/SC（`WinSCard`）、macOS 经系统原生 PC/SC 框架直接访问读卡器，均无需安装额外后台服务。使用步骤见[用 USB 读卡器管理卡](/guides/devices/card-reader/)。

可选的宿主机防挂起规则匹配标准 CCID 接口，厂商自定义类需另行确认。无论使用哪种硬件，[对外机型目录](/guides/devices/terminal-identity/)只决定协议身份，不代表那些手机都能接入 nSIM。

## 主机与 CPU 架构

| 项 | 要求 |
| --- | --- |
| 操作系统 | Linux 建议内核 5.10 以上，端口恢复需要可见且可写的 USB 端口控制文件。Windows 10 / 11 或 Server 2016 及以上（Server 上的蜂窝数据不保证可用）。macOS 13 及以上提供[原生实验性程序](/guides/deploy/try-on-mac/)，也可备选 OrbStack 2.2.3 及以上。 |
| 内存 | 建议 512 MiB 及以上可用内存，不建议在 256 MiB 及以下设备运行。 |
| 存储 | Linux 上 `data/` 必须位于本地 POSIX 文件系统（ext4、xfs、btrfs 等），Windows 上必须位于本地 NTFS 分区，macOS 上必须位于本地 APFS / POSIX 分区（均不支持 FAT32、exFAT、NFS、SMB），建议预留至少 1 GiB 空间。 |
| 连接与供电 | 经 USB 或 PCIe MHI 接入；多台 USB 模组请使用带独立供电的 USB hub。 |
| 系统驱动与接口 | Linux：`option` / `cdc_acm`（AT 串口）、`qmi_wwan` 或 `cdc_mbim` / MHI（控制口与网卡）、`snd_usb_audio`（原生语音声卡），未绑定驱动的受支持模组可经用户态 USB 接入。Windows：系统原生 `WinSCard`（读卡器）、WWAN / MBN、COM 串口或系统内置 WinUSB（模组）、WASAPI（模组原生语音）。macOS：系统原生 PC/SC（读卡器）、免 root 用户态 IOKit（模组）、CoreAudio（模组原生语音）。 |
| 端口与裸机依赖 | 管理界面默认 TCP 6746（Windows 与 macOS 首次自举默认绑定 `127.0.0.1:6746`）。Linux 裸机使用 QMI 推荐安装 libqmi 的 `qmi-proxy`（Docker 已自带）；Windows 与 macOS 无额外运行库依赖。 |

### Linux CPU 架构支持分级

外置 `evs-codec` 自动下载覆盖 Linux 的 `amd64`、`arm64`、`armv7`，Windows 的 `amd64`、`arm64`、`386`，以及 macOS 的 `arm64`、`amd64`（共 8 个平台）；其余 Linux 架构需自行准备兼容程序。

| 分级 | 架构 | 已知限制 |
| --- | --- | --- |
| 推荐（Tier-1） | `amd64`（x86_64）、`arm64`（aarch64） | 提供二进制文件和容器镜像 |
| 社区实验（Tier-2） | `armv7`、`armv6`、`386` | 均无飞书通知。近期诊断日志缓存上限为 ARM 16 MiB、`386` 32 MiB |
| 社区实验（Tier-2） | `riscv64` | 未接真模组实测 |
| 社区实验（Tier-2） | `ppc64le` | 模组原生声卡通话为实验性，尚未实机验证 |
| 社区实验（Tier-2） | `loong64` | 仅提供二进制文件，无容器镜像，未实机运行验证 |

不支持大端架构以及 `mips`、`mipsle`、`mips64`、`s390x`。

### Windows CPU 架构支持

请下载与宿主机 CPU 架构匹配的原生版本；在 64 位 Windows 上以 32 位兼容模式（WOW64）或跨架构仿真运行时无法执行 WinUSB 驱动绑定。

| 架构 | 说明与已知限制 |
| --- | --- |
| `windows/amd64`、`windows/arm64` | 纯 Go 静态单文件，支持系统托盘、Windows 服务、WinSCard 读卡器、WWAN / AT 模组与实验性 WinUSB 驱动引导、WASAPI 音频桥、`sing-box` 与 `evs-codec` 自动下载及应用内自动更新；不含 Linux `sysfs` / `usbfs` 硬件复位 |
| `windows/386` | 仅建议用于原生 32 位 Windows（64 位系统下以 WOW64 运行不支持 WinUSB 驱动绑定）；不含飞书通知，近期诊断日志缓存上限仍为 32 MiB |

### macOS CPU 架构支持（实验性）

| 架构 | 说明与已知限制 |
| --- | --- |
| `darwin/arm64`（Apple Silicon）、`darwin/amd64`（Intel） | macOS 13 及以上。Apple Silicon 已验证 EC20 免 root 经 IOKit 使用 QMI/QMAP 代理、主机侧 VoLTE 注册和 CoreAudio 声卡匹配，以及 SCR Prime 的 PC/SC 识别。当前发行程序未签名或公证，`.app` 需整体替换 |
