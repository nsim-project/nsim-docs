---
title: 支持的模组与主机
description: 按四条硬件能力轴列出读卡器与多厂商模组的兼容分级、用 nsim probe 零隐私探测硬件，以及对主机系统与架构的要求。
sidebar:
  order: 2
---

nSIM 支持 USB 智能卡读卡器与多厂商 4G / LTE-A / 5G 蜂窝模组（AT、QMI、MBIM 三种控制面），运行在 Linux 主机上。选型时先看你要跑哪条业务，再对照下表和分级。

接上硬件后以界面为准：在「设备」页打开模组，看「模组」页签里的「型号能力」，或在主机上先跑一次 `nsim probe`。

## 支持分级

| 分级 | 含义 |
| --- | --- |
| 官方真机验证 | 已在真实硬件和真实运营商现网上逐项跑通。 |
| 社区实测 | 社区通过 `nsim probe` 零隐私报告与现网实测反馈，按能力记录可用项与限制。 |
| 通用实验 | 基于标准 3GPP AT、QMI、MBIM 协议或公开规格书适配，尚未经真机逐项实测。 |

界面「型号能力」里还按单项标出「已验证」「规格书」「未验证」「不支持」。非移远或未知型号的模组会自动跳过移远专属设置（如 USB 声卡开关、定位灯、模组彩信），只在运行时检测到确凿证据后开放。

## 四轴硬件能力矩阵

| 硬件形态 | 分级 | 典型硬件 | eSIM 管理 | VoWiFi | 入站代理上网 | 主机侧 VoLTE | 模组原生语音与声卡 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| USB 智能卡读卡器 | 官方真机验证 | SCR Prime、常规 USB CCID / PC/SC 读卡器、多槽卡池 | 支持（实测边界见成熟度页） | 支持（无射频、永不漫游） | 不适用 | 不适用 | 不适用 |
| 纯 AT 串口 + 网卡模组 | 通用实验 | 移远 EC200 / EC600、芯讯通 A7670、合宙 Air780E 等 | 取决于固件是否支持标准 AT 通道 | 通用实验 | 受限支持（绑定已就绪系统网卡，无受管换 IP） | 不支持 | 未验证 |
| 通用 MBIM 模组（USB / PCIe MHI） | 通用实验 | Sierra EM7430 / EM7455 / EM7565 / EM9191、Dell DW5821e / DW5930e、广和通 L850-GL / FM350-GL、Telit LN920 | 支持 | 受限支持（不关闭蜂窝射频） | 支持 | 不支持 | 不支持或受限 |
| 高通 QMI + QMAP 模组 | 官方真机验证（EC20）/ 通用实验（其他） | 移远 EC20（官方真机验证）、EC25 / EG25 / EM20 / RM500Q / RM520N；芯讯通 SIM7600G-H / SIM8200；Sierra QMI 模式 | 支持 | 支持（自动切入飞行模式关闭射频） | 支持 | EC20 已验证；其余 QMI + QMAP 模组为通用实验 | 移远 EC2x / EG2x 规格书或已验证；其余视固件与声卡而定 |

选型前要清楚下面几条边界：

- MBIM 模组跑 VoWiFi 不关闭蜂窝射频：境外卡有在当地漫游的风险。要严格关射频只走 VoWiFi，选 USB 读卡器或高通 QMI 模组。
- 主机侧 VoLTE 需要高通 QMI + QMAP：MBIM 模组（无论 USB 还是 PCIe MHI）和纯 AT 模组不支持主机侧 VoLTE。
- 笔记本拆机卡的 FCC 锁：部分 OEM 拆机模组（如 Dell DW5821e / DW5930e、Sierra EM7455 / EM7565）出厂带射频锁，要先在宿主机侧用厂商或系统机制完成解锁。
- 视频通话、RCS、实时文字与 EVS：均由 nSIM 主机侧协议栈处理，与模组自带能力无关，目前均为实验性功能，见[功能成熟度](/concepts/maturity/)。

## 用 `nsim probe` 探测硬件

买到新模组、排查驱动绑定或向社区反馈硬件兼容性时，可以直接运行内置的只读探测子命令 `nsim probe`。它不需要配置文件、不启动服务，也不打开数据库：

```bash
# 被动只读扫描（推荐首跑）：不打开任何 /dev 串口或控制口，可在 nSIM 运行中安全执行
/opt/nsim/nsim probe

# Docker 容器内运行
docker exec nsim /app/nsim probe

# 输出零隐私 JSON 报告或保存到文件
/opt/nsim/nsim probe --json
/opt/nsim/nsim probe --out probe-report.json

# 可选只读主动探测：读取模组固件版本与标准能力列表，绝不发写命令或查询卡号
/opt/nsim/nsim probe --active --out probe-report.json
```

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `--active` | 关闭 | 启用只读白名单主动探测（标准固件与服务查询，不下发写命令或移远专属命令）。建议先停用占用设备的服务，或经 `qmi-proxy` / `mbim-proxy` 共享访问。 |
| `--json` | 关闭 | 在标准输出打印格式化零隐私 JSON 报告。 |
| `--out <文件>` | 空 | 将零隐私 JSON 报告写入指定文件。 |
| `--timeout <时长>` | `3s` | 单次主动探测的超时时间（仅 `--active` 生效）。 |

`nsim probe` 采用双层隐私保护：采集时绝不读取 USB 序列号、IMEI、IMSI、ICCID、EID、号码、ATR、主机名、IP 或 MAC；输出前还会统一清洗自由文本字段里的意外敏感串并替换为常量占位符，报告可直接公开分享。

## 常见蜂窝模组型号

nSIM 按固件版本前缀、型号名与 USB VID/PID 综合识别型号。

### 移远 4G 与 LTE-A / 5G

| 型号系列 | 包括 | 制式 | 模组语音 | 主机侧 VoLTE | USB 声卡 | eSIM 管理 | 定位灯 | 彩信 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EC20 | EC20 各地区版本 | 4G | 已验证 | 已验证 | 已验证 | 已验证 | 已验证 | 已验证 |
| EC25 | EC25 各地区版本 | 4G | 规格书 | 规格书 | 规格书 | 规格书 | 规格书 | 规格书 |
| EC21 / EG25 / EG21 / EG9x | EC21、EG25、EG21、EG91、EG95 | 4G | 规格书 | 规格书 | 规格书 | 规格书 | 未验证 | 规格书 |
| EM05 | EM05（M.2） | 4G | 未验证 | 未验证 | 未验证 | 规格书 | 未验证 | 规格书 |
| EG06 / EM12 / EM20 | EG06、EM06、EM12、EG12、EM120R、EM160R、EM20、EG20 | 4G LTE-A | 未验证 | 视固件与 QMAP | 未验证 | 规格书 | 未验证 | 未验证 |
| RM500Q / RM520N | RM500Q / RM502Q / RM505Q / RM510Q / RG500Q / RG502Q；RM520N / RM521F / RM530N / RG520N / RG530F | 5G | 未验证 | 视固件与 QMAP | 未验证 | 规格书 | 未验证 | 未验证 |
| EC200 / EC600 / EG800 | 非高通平台（纯 AT） | 4G Cat 1 | 未验证 | 不支持 | 未验证 | 视固件 | 不支持 | 不支持 |

### 其他厂商通用模组（通用实验）

| 厂商与型号 | 控制面 | 主机侧 VoLTE | eSIM 管理 | 备注 |
| --- | --- | --- | --- | --- |
| Sierra Wireless EM7430 / EM7455 / EM7565 / EM9191 | USB MBIM / QMI | MBIM 不支持；QMI 待实测 | 支持 | 自动跳过移远专属命令；部分拆机卡需先解锁 FCC |
| 芯讯通 SIM7600G-H / SIM8200 | QMI / AT | QMI 通用实验 | 支持 | 无标准 USB 声卡；自动跳过移远专属命令 |
| Dell / Foxconn DW5821e / DW5930e；广和通 L850-GL / FM150 / FM350-GL；Telit LN920 | USB / PCIe MHI MBIM | 不支持 | 支持 | MBIM VoWiFi 不关射频；部分拆机卡需先解锁 FCC |
| 芯讯通 A7670、合宙 Air780E 等 | 纯 AT + 系统网卡 | 不支持 | 视固件 | 仅支持标准 3GPP AT 与系统网卡绑定 |

不在表里的型号显示为「未知型号」，只执行标准协议命令，不发厂商私有命令。

## USB 智能卡读卡器

- 符合标准 USB CCID 描述符且支持自动参数与 APDU 交换的读卡器，由 nSIM 直接经 `/dev/bus/usb/` 访问，无需额外驱动，支持多接口、多卡槽与挂死自动复位。
- 需要 TPDU、字符级交换或厂商差异适配的型号走 PC/SC：Docker 镜像内置新版 `pcsc-lite` 与 `libccid`；裸机部署安装宿主机 `pcscd` 和 `libccid`。详情见[用 USB 读卡器管理卡](/guides/devices/card-reader/)。

## 主机与 CPU 架构

| 项 | 要求 |
| --- | --- |
| 操作系统 | Linux（内核建议 5.10 及以上；USB 端口断开再接通自愈需要内核 6.0 及以上且 `/sys` 可写）。Mac 上借 OrbStack 2.2.3 及以上运行，见[在 Mac 上试用](/guides/deploy/try-on-mac/)。 |
| 内存 | 建议 512 MiB 及以上可用内存。不建议运行在 256 MiB 及以下内存的设备上。 |
| 存储 | 数据目录 `data/` 必须位于本地 POSIX 文件系统（ext4、xfs、btrfs 等，支持 `0600` 权限位；不支持 NFS、SMB、exFAT）。建议预留至少 1 GiB 可用空间。 |
| 连接方式 | 模组和读卡器经 USB 或 PCIe MHI 接入主机。多台 USB 模组使用带独立供电的 hub。 |
| 内核驱动 | `option` / `cdc_acm` 提供 AT 串口；`qmi_wwan` 或 `cdc_mbim` / MHI 提供控制口与数据网卡；`snd_usb_audio` 提供原生语音声卡。 |
| 端口 | 管理界面默认 TCP 7575。入站代理实例、SIP 网关另占端口，在各自设置里决定。 |
| 裸机依赖 | 使用 QMI 控制面时安装 libqmi 的 `qmi-proxy`，见[用二进制文件安装](/guides/deploy/install-binary/#安装-qmi-proxy)。Docker 镜像已自带。 |

### Linux CPU 架构支持分级

| 分级 | 架构 | 已知限制 |
| --- | --- | --- |
| 推荐（Tier-1） | `amd64`（x86_64）、`arm64`（aarch64） | 完整功能与多架构容器镜像 |
| 社区实验（Tier-2） | `armv7`、`armv6`、`386` | 32 位平台不含飞书通知渠道；飞行记录器内存预算为 16 MiB |
| 社区实验（Tier-2） | `riscv64` | 未接真模组实测 |
| 社区实验（Tier-2） | `ppc64le` | 模组原生声卡通话不可用，VoWiFi 通话不受影响 |
| 社区实验（Tier-2） | `loong64` | 仅提供二进制，无容器镜像，未实机运行验证 |

不支持大端架构以及 `mips`、`mipsle`、`mips64`、`s390x`。
