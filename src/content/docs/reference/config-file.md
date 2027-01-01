---
title: 配置文件
description: config.yaml 的常用配置速查、各配置段与默认值、命令行参数及 Docker 环境变量。
sidebar:
  order: 1
---

`config.yaml` 只保存启动前就需要确定的配置，其余日常设置（卡策略、通知渠道、代理实例与节点、自动化等）均存在数据库里，在网页界面修改即可。

## 常用配置速查

若要预设明文密码，先限制配置文件的读写权限，分享配置前请删去密码和密钥。

多数家庭或内网自托管用户只需要关注下面几项：

| 配置项 | 作用 | 示例 |
| --- | --- | --- |
| `server.port` | 监听地址与端口，默认 `6746`（监听全部网卡）；同机反代时可改为回环地址 | `"127.0.0.1:6746"` |
| `server.trusted_proxies` | 可信反向代理 IP / CIDR 列表，让审计日志与限流识别真实来源 IP | `["127.0.0.1", "::1"]` |
| `web.password` | 管理员登录密码；留空时首次打开网页按引导设置，也可直接预设明文密码 | 留空或写明文 |
| `backup.dir` | 定时备份的存放目录，默认 `data/backups`；建议指到另一块盘或网络存储 | `"/mnt/nas/nsim-backups"` |
| `upstream_proxy.allow_private_subscription` | 是否允许拉取本机或局域网内的代理订阅转换服务，默认 `false` | `true` |
| `sip_gateway.listen` | Linphone 等 SIP 客户端接入时监听的局域网或 VPN 地址列表 | `["192.168.1.10"]` |

## 位置、生效与权限

| 项 | 说明 |
| --- | --- |
| 路径 | Docker 部署为 compose 目录下的 `config/config.yaml`（容器内 `/app/config/config.yaml`）；二进制部署由 `-c` 指定，默认工作目录下的 `config/config.yaml`。可在「设置 › 关于」查看当前「配置路径」。 |
| 格式与生效 | YAML 格式，未写的键取默认值。重启会中断通话与代理。手工编辑后需重启 nSIM 生效（界面支持热改的项除外）。 |
| 写错的键 | 拼错或无法识别的配置键会在启动时逐条打印完整路径告警到 stderr 与 `logs/app.log`，不阻塞启动。 |
| 权限 | 文件包含密码与备份口令，建议仅对运行 nSIM 的用户开放读写权限（如 `600`），同时确保 nSIM 进程对文件及其所在目录可写（创建管理员、改密、接管设备和配置 SIP 网关时会写回）。 |

## 配置文件与界面的覆盖关系

以下几项由配置文件提供初始值。**在界面保存默认内置机型前，请先备份需要保留的自定义机型信息。**

| 配置项 | 界面入口 | 修改后 |
| --- | --- | --- |
| `web.password`、`web.two_factor` | 首次引导、「设置 › 账号与安全」 | 写回配置文件（保存密码哈希） |
| `devices`、`readers`、`ignored_*` | 「设置 › 设备接管」、设备详情的「模组」或「读卡器」页签、选网 | 写回配置文件 |
| `vowifi.device_profile` | 「设置 › 设备接管 › 默认对外机型」 | 保存内置机型会写回配置文件，并清空原有的 `manufacturer`、`model`、`android_version`、`build` 四项自定义信息 |
| 单设备终端设置 | 「对外终端身份」 | 单设备内置机型优先，未单设时跟随全局。下次重连或新会话采用 |
| `sip_gateway` | 「设置 › 语音 › Linphone 接听」 | 立即热生效并写回配置文件 |
| `backup`（`dir` 除外） | 「设置 › 数据与备份 › 备份计划与加密口令」 | 立即热生效并存入数据库，不再读取配置文件中的对应键；备份目录 `dir` 仍以配置文件为准 |
| `github_mirror` | 「设置 › GitHub 下载加速」 | 存入数据库，之后不再读取配置文件中的该段 |

下列设置只保存在数据库或浏览器中，配置文件没有对应键。

- 卡策略（见[卡策略](/reference/card-policy/)）、所在地区与访问地址、外观与界面语言。
- 通知渠道、入站代理实例与出站代理选路、节点订阅、短信转发、拦截与模板、短信翻译偏好与推送语言（站点级安全与资源边界见下方的 [`upstream_proxy`](#upstream_proxy) 与 [`inbound_proxy`](#inbound_proxy)）。
- 软件更新日常策略、自动化脚本、数据保留期限、API Key、身份验证器、EVS 开关与许可同意记录。

## 数据与日志目录

以下列出相对工作目录的默认路径，Docker 内工作目录为 `/app`。Linux 上 `data/` 必须位于本地 POSIX 文件系统（ext4、xfs、btrfs 等），Windows 上必须位于本地 NTFS 分区，macOS 上必须位于本地 APFS / POSIX 分区，均不能放在 FAT32、exFAT、NFS 或 SMB 上。

macOS 目录规则：显式传入 `-c` 时沿用调用方工作目录；独立程序在非根目录且已有 `config/config.yaml` 或当前目录可写时沿用当前目录；从 `.app` 应用包、系统启动路径 `/` 或只读目录启动时，默认保存在 `~/Library/Application Support/nSIM`。

| 路径 | 内容 |
| --- | --- |
| `data/nsim.db` | 主数据库（设备、卡策略、短信、通话记录等） |
| `data/secrets/master.key` | 加密库内凭据的主密钥（权限 `0600`），丢失后库内已加密凭据无法恢复 |
| `data/backups/` | 定时自动备份的默认目录 |
| `data/mms/`、`data/vvm/` | 彩信附件与可视化语音信箱数据 |
| `data/sing-box/`、`data/evs-codec/` | 自动下载的代理内核与 EVS 语音组件（不进备份；磁盘不可挂成 `noexec`） |
| `data/carrierconfig/`、`data/operator-icons/` | 缓存的运营商配置与按需同步的运营商标志（不进备份） |
| `logs/app.log` | 当天运行日志，指向 `logs/app-<日期>.log` |
| `logs/flight/` | 异常时自动保存或手动留档的本机现场日志（未脱敏，自动滚动清理） |

## server

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `port` | 管理界面监听端口或地址。写 `6746` / `":6746"` 监听全部网卡，写 `"127.0.0.1:6746"` 仅监听本机。 | `6746` | Docker 健康检查自动读取此项，改端口无需另配。 |
| `trusted_proxies` | 允许采信 `X-Forwarded-For` 与 `X-Real-IP` 的反向代理 IP / CIDR 列表，如 `["127.0.0.1", "::1"]`。 | `[]` | 经 nginx、Caddy、Tailscale Serve 等反代访问时建议填写，见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)。 |
| `mcp_trusted_origins` | 允许接入 MCP 服务的浏览器可信来源列表（完整协议、主机与非默认端口，如 `["https://console.example.com"]`）。 | `[]` | 默认仅放行本机回环来源或无 `Origin` 头的客户端；经 HTTPS 反向代理访问时填写浏览器使用的外部来源。 |
| `debug` | 开启调试级日志。 | `false` | 排查问题时临时打开。 |
| `debug_domains` | 启动时即开启的协议栈调试域，逗号分隔，`all` 全开、`off` 关闭。 | 空 | 仅在排查启动阶段问题时填写，运行中可在「诊断 › 日志」开关。排查完请清空。 |

## web

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `username` | 管理员用户名。 | `admin` | 界面最多 64 个字符。 |
| `password` | 登录密码。界面保存密码哈希，哈希不能用于登录。 | 空 | 界面要求至少 8 个字符、最多 72 字节，不能全为空白、用默认密码或与用户名相同。 |
| `two_factor.enabled` | 启用通知渠道登录验证码。 | `false` | 建议直接在「设置 › 账号与安全」配置。 |
| `two_factor.channel` | 发送登录验证码的渠道名（如 `telegram`、`bark`、`email`）。 | 空 | 需先在「通知」页配好对应渠道。 |
| `two_factor.code_ttl_seconds` | 验证码有效期（秒）。 | `300` | 界面可选 30–1800 秒，非正数取默认。 |
| `two_factor.max_attempts` | 单次通知验证的尝试上限，与账号锁定分别计算。 | `5` | 界面可选 1–10，非正数取默认。 |

密码为空或为默认值 `admin` 时会进入[创建管理员流程](/guides/deploy/first-login/)。清空密码不会解绑身份验证器。忘记密码请看[登录排查](/troubleshooting/login-and-access/)。

## devices

接管时可能写入固件，停止接管不会自动还原。`devices` 默认是空列表，接管后记录模组身份和策略。启动时按 IMEI 查找设备，不需要填写 `/dev` 路径。

**更改通信方式、连接代理或生效的 eSIM 通道可能中断通话和网络。** 在线设备重新连接，离线设备下次启动时应用。Linux 按内核驱动支持 AT、QMI 或 MBIM；无内核驱动的 Linux 容器、绑定 WinUSB 后的 Windows 与原生 macOS 也可通过用户态 USB 接入受支持模组（实验性）；Windows 传统模式使用 AT 串口，移动数据由 WWAN 网卡提供，详见[平台对照](/reference/platform-support/)。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | 设备 ID，短信和通话记录按此关联。 | 接管时生成 | 手工条目要明确填写，不直接改已有 ID。 |
| `name` | 界面显示名称。 | 空 | 可随时修改。 |
| `modem_imei` | 模组 IMEI，用于运行时定位硬件。 | 无 | 手工填写时必填。 |
| `devices[].terminal_profile` | 模组对外使用的内置终端机型。 | 空 | 留空时跟随全局，填内置机型标识可单独覆盖。 |
| `devices[].terminal_imei` | 本人设备的备用 IMEI。 | 空 | 仅用于对外协议，不影响本地识别。留空时按机型与卡身份生成，见[机型规则](#vowifi)。 |
| `device_backend` | 控制面：`at`、`qmi` 或 `mbim`。Windows 自动识别的 `mbn` 不能填在这里。 | `at` | 建议在界面切换；`qmi` / `mbim` 必须与模组实际驱动匹配。 |
| `disable_public_ip_redial` | 仅关闭公网探测连续失败后的重拨。 | `false` | 默认连续 8 轮失败才升级为重拨，两次至少隔 30 分钟。无法访问公网的专网卡可设 `true`。 |
| `operator_selection_mode` | 选网方式：`automatic` 或 `manual`。 | `automatic` | 选网可能断线或漫游，请先核对费用。 |
| `operator_selection_plmn` | 手动选网时的 PLMN 代码（如 `"46001"`）。 | 空 | 仅 `manual` 时生效，用字符串保留前导零。 |
| `operator_selection_rat` | 手动选网限定的制式：`gsm`、`wcdma`、`lte` 或 `nr5g`。 | 空（不限） | 仅 `manual` 时生效。 |

<details>
<summary>底层通道与排障参数（一般不改）</summary>

| 键 | 作用 | 默认值 |
| --- | --- | --- |
| `esim_transport` | 可留空或填 `at`、`qmi`、`mbim`，显式指定的 `device_backend` 优先 | `at` |
| `qmi_transport` | QMI 控制口模式：`auto`（优先 `qmi-proxy`，不可用再直连）、`proxy`（仅经 proxy）或 `direct`（直连；直连时无法经该 QMI 通道读写 eSIM） | `auto` |
| `qmi_use_proxy` | 在 `device_backend: at` 下是否仍经 `qmi-proxy` 打开 QMI 控制口（AT 后端同时管理 eSIM 时建议开启） | `false` |
| `qmi_proxy_path`、`qmi_proxy_executable` | `qmi-proxy` 套接字名与程序路径（发行版安装位置不同时修改） | 空，各自按默认规则查找 |
| `mbim_transport` | MBIM 控制口模式：`auto`、`proxy` 或 `direct`，未识别的值按自动处理 | `auto` |
| `data_plane_mode` | `native` 或 `qmap`。Linux 内核驱动下主机侧 VoLTE 需 `qmap`，网卡名由 `wwan*` 变为 `qmimux*`，nSIM 按卡策略自动切换。用户态 QMI 自带 QMAP | `native` |
| `usb_transport_mode` | `devices[].usb_transport_mode` 只影响这一台模组。空字符串 `""`（跟随全局 `usb.transport_mode`）、`auto`、`kernel` 或 `userspace`。**在 Linux 设为 `userspace` 会分离原有内核驱动并可能中断已有连接，建议空闲时变更** | 空 |
| `at_sidecar` | QMI / MBIM 模式下额外开启 AT 旁路，供通话音频和厂商命令使用，需有对应串口和后端支持 | `true` |
| `esim_switch.{use_refresh_true,event_gated_converge,radio_cycle}` | 切卡刷新请求、显式事件门控与额外射频循环。支持事件门控的模组在 `reinit_window_ms` 非负时默认启用有界事件等待；切卡会断线，其余开关一般无需手动开启 | 均为 `false` |
| `esim_switch.{reinit_window_ms,nas_attach_timeout_ms}` | 事件门控等待卡片就绪的窗口上限与重新附着等待毫秒数。`reinit_window_ms` 为 `0` 时默认等待 12 秒，未显式开 `event_gated_converge` 且设为负数时退回纯轮询；`nas_attach_timeout_ms` 非正数跳过附着等待 | 均为 `0` |
| `proxy_port` | 保留的代理端口展示字段；实际代理实例的端口、鉴权与流量额度均在「代理」页管理并存入数据库，不读取此项 | `0` |
| `baud_rate`、`data_bits`、`stop_bits`、`parity` | 仅保存参数，实际串口固定为 115200/8N1 | `115200` / `8` / `1` / `N` |

</details>

## readers

`readers` 默认为空列表。已接管的 USB 读卡器设备，通常在「设置 › 设备接管」添加，无需手写。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | 读卡器设备 ID，由卡号派生。 | 接管时生成 | 创建后不要修改。 |
| `name` | 界面显示名称。 | 空 | 可随时修改。 |
| `card` | 卡的身份标识：eSIM 填 EID，普通 SIM 填 ICCID。 | 无 | 身份绑定在卡上，换插到其他读卡器仍视为同一设备。 |
| `readers[].terminal_profile` | 读卡器对外使用的内置终端机型。 | 空 | 选定后覆盖全局，留空时跟随全局。 |
| `readers[].imei` | 本人设备的备用 IMEI。 | 空 | 不替代 `card`，与模组的 `terminal_imei` 规则相同。 |

## ignored_modems 与 ignored_readers

两个列表默认均为空，由「设置 › 设备接管」维护。忽略读卡器按硬件名称，接管读卡器中的设备则按卡识别。

- `ignored_modems`：模组 IMEI 列表（按前 14 位比对），适合留给宿主机其他程序使用的模组。
- `ignored_readers`：读卡器名称列表（与界面一致），适合忽略 YubiKey 等非 SIM 读卡器。

## vowifi

VoWiFi 开关由每张卡的[卡策略](/reference/card-policy/)控制，这里只放机型与外置编解码路径。

**在界面保存全局内置机型会清空下面四项自定义信息。** 如需保留，先备份。单设备指定机型优先，其次是全局完整自定义信息，再看全局内置机型。

备用 IMEI 留空时，使用有效的机型 TAC 和卡身份生成稳定值。缺少可用 TAC 时需另选机型或提供备用值。手填只用本人设备有效的 15 位十进制 IMEI，不能全零，须通过 Luhn 校验，不能用 16 位 IMEISV 代替。出错不会自动改用模组硬件号。修改不改变硬件或迁移记录。下次重连或新会话生效，见[设置对外终端身份](/guides/devices/terminal-identity/)。普通 Profile 下载框的空值含义另见 [eSIM 下载](/guides/devices/esim/)。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `device_profile.profile` | 全局内置机型标识，共 34 款（可选内置列表见 `config.example.yaml`）。 | `iphone18promax` | 填了未收录名称时回落为 `iphone18promax` 并记告警。 |
| `device_profile.{manufacturer,model,android_version,build}` | 自定义机型信息。 | 空 | 四项必须同时填写才生效，否则使用内置机型。 |
| `evs_codec_path` | 外置 EVS 语音组件 `evs-codec` 的本地文件路径（覆盖自动下载，同时作用于 VoWiFi 与主机侧 VoLTE）。 | 空（自动下载） | 离线或自备组件时填写。文件须在运行环境中可见、可执行，仍需在「设置 › 语音 › EVS 编解码」开启开关，见[开启 EVS 语音编码](/guides/calls/enable-evs/)。 |

## sms

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `suppress_binary` | 丢弃发往 SIM 卡本身的二进制控制短信。 | `false` | 默认关闭，避免误判导致普通短信漏收。 |

## esim

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `qmi_transport_mode` | QMI 后端读写 eSIM 的底层模式：`shared_mux`（复用主连接）或 `legacy_separate`（使用独立 `qmi-proxy` 连接）。 | `shared_mux` | 仅在 QMI eSIM 切换遇到兼容性问题时应急切回 `legacy_separate`，改后需重启。 |

## odsa

GSMA TS.43 运营商 eSIM 转移（ODSA）的站点级主机白名单，仅支持在 `config.yaml` 中修改，重启后生效。默认全部留空，不影响普通 EAP-AKA 转移与跨设备迁移令牌；仅在需要启用外部交互式 302 OIDC 登录或额外放行运营商 WebSheet 主机时填写。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `oidc_callback_allowed_hosts` | 允许交互式 302 OIDC 回调的可信主机列表（纯主机名或 `host:port`，不含协议、路径或通配符，`:443` 等价于默认 HTTPS 端口）。 | `[]` | 留空时默认关闭外部交互式 OIDC 登录。 |
| `websheet_trusted_hosts` | 显式信任的运营商 WebSheet 主机列表（纯主机名或 `host:port`，不含协议、路径或通配符，`:443` 等价于默认 HTTPS 端口）。 | `[]` | 留空时不额外信任签名端点之外的主机。 |

## usb

控制模组的 USB 接入方式和 Windows 下的 WinUSB 空闲挂起策略。省略本段时，传输模式与 QMAP 版本自动选择，WinUSB 沿用系统设置。修改后需重启生效。

**切换为 `userspace` 可能使 Linux 上原有的系统驱动及相关网络连接、通话或代理中断或不可用，请在设备空闲并确认风险后再修改重启。**

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `transport_mode` | 全局 USB 传输模式：`auto`、`kernel` 或 `userspace`。 | `auto` | Linux 下 `auto` 优先保留已绑定的内核驱动，仅对未绑定内核驱动的受支持模组（如无 `qmi_wwan` 的 NAS 容器或大疆 `2ca3:4006`）启用用户态 USB；容器 `/sys` 只读不会触发自动切换。Windows / macOS 按平台能力接管受支持模组并避开 USB 声卡。`kernel` 强制仅用系统内核驱动。 |
| `qmap_version` | 用户态 QMAP 协议版本：`auto`、`v1` 或 `v5`。 | `auto` | `auto` 默认用 `v1`，按需协商 `v5`。若固件拒绝 `v5`，会重试 `v1`。 |
| `winusb_auto_suspend` | `v0.1.1+`，Windows 下已接管的 WinUSB 模组是否允许空闲挂起 | `system` | `system` 沿用系统设置，`enabled` 允许挂起，`disabled` 请求禁止挂起。系统或驱动可能忽略请求。 |
| `winusb_suspend_delay_ms` | `v0.1.1+`，空闲多久后挂起（毫秒） | `0` | `0` 沿用驱动原值。仅在上项为 `enabled` 时可设为非零值。 |

## usb_recovery 与 recovery

硬件恢复可能中断通话和网络。nSIM 会尝试重建连接或软重启模组。Linux 还可按主机能力尝试 USB 复位和端口断开再接通，Windows 与 macOS 原生版不支持这两项。OrbStack 停用这两项，改用重新透传，多台模组时正常设备也可能短暂断开。可用能力见「设置 › 关于 › 主机环境与自愈能力」。

Linux Docker 示例已挂载 `/sys/devices:/hostsys/devices`。配合下表的 `/hostsys` 只解决 USB 端口恢复与自动休眠写入，不能用于 QMI 模式切换或 QMAP 配置。端口恢复需要可见、可写的端口控制文件，通常需要 Linux 6.0 或更新版本。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `usb_recovery.disabled` | 关闭 USB 端口断开再接通自愈。 | `false` | 一般保持开启。 |
| `usb_recovery.sysfs_write_root` | 写 sysfs 时的替代根目录。 | 空（直接写 `/sys`） | Docker 部署写 `/hostsys`（配合挂载 `/sys/devices:/hostsys/devices`），二进制部署留空。 |
| `recovery.disabled` | 关闭全部硬件级恢复动作（软重启、USB 复位、端口断开再接通）；重建连接与告警不受影响。 | `false` | 不希望自动执行任何硬件复位时设为 `true`。 |
| `recovery.profile` | 重连等待档位：`auto`（单模组取积极档，其余取标准档）、`standard`、`aggressive`。 | `auto` | 单模组希望使用常规节奏时可改 `standard`。 |
| `recovery.soft_reboot.unknown_model` | 未收录型号的软重启策略：`alert`（只告警）或 `at_cfun`（发重启指令）。 | `alert` | 确认未知型号可安全软重启时可改为 `at_cfun`。 |

下表是标准档基准，数值按键名单位填正数，非正数沿用策略基值。积极档将探测失败阈值、重建验证期、设备消失宽限和端口冷却分别限制在 2 次、120 秒、60 秒和 120 秒以内，重建间隔也更短，但不增加次数配额。端口重通需要写权限，且不保证物理断电。

<details>
<summary>自愈节奏与配额微调（一般不改）</summary>

| 键 | 作用 | 默认值 |
| --- | --- | --- |
| `recovery.probe_failure_threshold` | 连续探活失败几次（每分钟一次）开始重建连接 | `3` |
| `recovery.stable_clear_minutes` | 稳定健康多久后清零本轮故障计数（分钟） | `10` |
| `recovery.max_ineffective` | 同一恢复手段连续无效几次后不再使用 | `2` |
| `recovery.max_defer_minutes` | 设备正忙（通话、切 eSIM、收发短信、有活跃代理）或总线不安静时的最长延后时间（分钟） | `30` |
| `recovery.bus_quiet_seconds` | 执行硬件动作前要求最近无 USB 插拔的静默秒数 | `15` |
| `recovery.unknown_max_minutes` / `recovery.suppress_max_minutes` / `recovery.notify_min_interval_minutes` | 状态未知最长时间、探活抑制上限、同类「需要处理」通知最小间隔（分钟） | `10` / `10` / `60` |
| `recovery.autosuspend_guard_disabled` / `recovery.speed_alert_disabled` | 关闭自动停用模组 USB 挂起 / 关闭外置 hub 降速告警 | `false` / `false` |
| `recovery.rebuild.{max,window_minutes,verify_seconds}` | 重建连接的配额、时间窗与验证期 | `3` / `30` / `180` |
| `recovery.soft_reboot.{disabled,max,window_hours,verify_seconds}` | 自动重启模组的开关、配额、时间窗与验证期 | `false` / `2` / `6` / `300` |
| `recovery.usb_reset.{disabled,max,window_hours,verify_seconds}` | 单设备 USB 复位的开关、配额、时间窗与验证期 | `false` / `2` / `6` / `180` |
| `recovery.port_toggle.{disabled,missing_grace_seconds,max_per_episode,cooldown_seconds,verify_seconds}` | 单端口断开再接通的开关、失踪宽限、每轮上限、冷却与验证期 | `false` / `180` / `3` / `300` / `120` |

</details>

## log

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `format` | 日志编码：`text` 或 `json`。 | `text` | 接入日志采集系统时可改 `json`。 |
| `stdout` | 是否同时输出到标准输出。 | `true` | 二进制部署不想在 journald 和 `logs/` 各存一份时可改 `false`。 |
| `max_age_days` | `logs/app-*.log` 保留天数（内置按天轮转，勿再用 logrotate）。 | `30` | 填 0 时取 30 天。 |
| `access_log` | 记录每条 HTTP 访问日志（关闭时仍记录出错请求）。 | `false` | 排查接口访问时临时打开。 |

## backup

减少保留份数会轮删旧包。没有加密口令时暂停备份。管理接口接受 1–720 小时、1–365 份，网页提供预设选项。

定时自动备份。推荐直接在「设置 › 数据与备份 › 备份计划与加密口令」配置并热生效。界面保存后除 `dir` 外均以数据库为准。详见[备份与恢复](/guides/deploy/backup-restore/)。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `enabled` | 开启定时自动备份。 | `false` | 建议开启。 |
| `interval_hours` | 备份间隔（小时），启动后先经过一个间隔再执行首次备份。 | `24` | 按需调整。 |
| `keep` | 最多保留份数，超出自动删最旧的。 | `7` | 按需调整。 |
| `dir` | 备份保存目录。 | `data/backups` | 建议指向另一块盘或网络存储，以防硬盘故障。 |
| `passphrase` | 定时备份的加密口令（强制加密）。 | 空 | **开启定时备份时必填**，留空时处于「已暂停」且不生成备份包；口令遗失无法解密恢复。 |

## upstream_proxy

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `allow_private_subscription` | 允许「从订阅地址导入」拉取本机或局域网地址（`127.0.0.1`、私有网段、`100.64.0.0/10` 等）。不影响订阅内节点或 DNS 指向局域网。 | `false` | 默认禁止拉取本机或局域网订阅地址。如在本机或局域网自建订阅转换服务，设为 `true`（仅支持配置文件修改）。 |

## inbound_proxy

入站代理实例（监听端口、账号认证、限速、流量额度与绑定设备）在「代理 › 入站代理」管理并保存在数据库中；本段设置所有入站代理实例共用的出站目标边界与 SOCKS5 UDP 资源上限，仅支持在 `config.yaml` 中修改。重启会中断正在进行的通话与代理连接，请在空闲时修改并重启生效。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `block_private_targets` | 拒绝经入站代理访问本机（含 `localhost` 与 `*.localhost`）、私有局域网、共享运营商级 NAT / Tailscale（`100.64.0.0/10`）、云元数据（含 `169.254.169.254` 与 Azure `168.63.129.16`）、NAT64（`64:ff9b::/96`）及 6to4（`2002::/16`）地址。当前模组由运营商下发的私网 DNS（`53` 端口）自动放行。 | `true` | 专网或企业 APN 卡确实需要经蜂窝网络访问内网地址时设为 `false`。上游 Fake-IP（`198.18.0.0/15`）始终直接拒绝，不受此项控制。 |
| `block_smtp` | 拒绝经入站代理访问常用 SMTP 发信端口（`25`、`465`、`587`）。 | `true` | 默认开启，避免客户端程序经蜂窝网络外发邮件触发运营商封卡；确有需要时再设为 `false`。 |
| `max_udp_assocs` | 单个 SOCKS5 入站代理实例允许同时保持的最大 `UDP ASSOCIATE` 关联数。 | `128` | `0` 取默认值 `128`，防止大量 QUIC 或 UDP 会话占满宿主机临时端口。 |
| `udp_idle_timeout_seconds` | SOCKS5 `UDP ASSOCIATE` 关联及远端 UDP 流的空闲回收超时（秒）。 | `60` | `0` 取默认值 `60`；活跃收发期间自动续期，静默超时后释放临时端口。 |

## sip_gateway

供 Linphone 等 SIP 客户端接入，推荐直接在「设置 › 语音 › Linphone 接听」热启停和配置，详见[用 Linphone 接电话](/guides/calls/linphone/)。账号密钥与推送凭据存在数据库里。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `enabled` | 开启 SIP 网关。 | `false` | 使用 SIP 客户端接听时开启。 |
| `listen` | 监听地址列表，管理界面只接受具体的私网 IPv4、运营商共享段地址或 IPv6 ULA，拒绝通配和回环。 | `[]` | 开启时必填。 |
| `sip_port` | SIP 信令端口（UDP/TCP 共用）。 | `5060` | 端口冲突时修改。 |
| `rtp_port_min`、`rtp_port_max` | UDP 媒体端口范围，均为 0 时取默认值。 | `31000`、`31999` | 有效端口 1–65535，下限小于上限。 |
| `advertise_host` | 写入 SIP 客户端配置的服务器地址。 | 空（取 `listen` 第一项） | 客户端需经其他地址或域名连入时填写。 |

普通 Linphone 接听只需上面的设置。如需 TLS、PBX 中继、推送唤醒或可在留言时接听的留言机，将环境变量 `NSIM_SIPGW_PBX_CONFIG` 设为独立 JSON 文件的绝对路径，文件中使用 `"version": 1`。引用文件放在同一目录或其子目录内，不要用符号链接。Linux 和 macOS 建议目录权限为 `700`、文件为 `600`。迁移时单独备份这些文件。

## yellow_pages

来电与短信的机构名称目录，查号全部在本机完成，下载不上传任何号码。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `directory_enabled` | 自动下载并定期更新号码目录（关闭后已下载缓存仍可用）。 | `true` | 离线或不想联网更新时关闭。 |
| `directory_urls` | 自定义下载地址列表，按顺序尝试。 | 空（内置地址） | 使用自建镜像时填写。 |
| `refresh_hours` | 更新周期（小时）。 | `168` | 非正数取 7 天。 |

## github_mirror

下载代理内核、黄页目录和应用更新中的 GitHub 资源时使用的 GitHub 公共加速前缀。在「设置 › GitHub 下载加速」保存后以界面为准，详见[加速从 GitHub 下载](/guides/proxy/github-mirror/)。

| 键 | 作用 | 默认值 |
| --- | --- | --- |
| `enabled` | 开启下载加速（关闭只移除公共前缀，仍可能使用已配置的节点） | `true` |
| `prefixes` | 加速前缀列表，如 `https://example.com/` | 空（内置列表） |

## carrier_config

运营商图标按需联网获取，先按公开网络代码查清单，再按内容摘要下载单张图。已校验的缓存可以离线使用。只有名称没有图标时先查主机网络，无需换卡或重新接管。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `urls` | 自定义下载地址列表，按顺序尝试。 | 空（`https://carrier.nsim.cc/`） | 使用自建镜像时填写。 |
| `refresh_hours` | 检查更新周期（小时）。 | `168`（7 天） | 非正数取 7 天。 |
| `runtime` | `new` 使用下载与缓存的运营商参数。`legacy` 仅用内置缺省参数。 | `new` | 选择内置参数不等于关闭所有下载。 |

## auto_update

官方 Linux、Windows 与 macOS 正式版已内置双层 Ed25519 验签公钥（`rel-2026-01` 与 `ch-2026-01`），默认从 GitHub Releases（`nsim-project/nsim-release`）检查并校验更新。这一段控制当前部署能否自更新、从哪里检查更新以及如何启动新程序，只能在 `config.yaml` 中修改，重启后生效。网页和 API 都不能修改这些键。

日常的「自动检查更新」「自动下载更新」「空闲自动安装」「安装时段」「更新通道」和「更新完成后推送通知」保存在数据库中，在[「设置 › 关于 › 软件更新」](/reference/settings/#软件更新)调整（Windows 与 macOS 桌面端也可经托盘或菜单栏同步切换「自动更新」）。在受支持的托管环境（`systemd`、`procd`、Windows 托盘、Windows 服务或 macOS LaunchAgent）中，三项自动开关默认开启，但在完成首次引导并同意许可条款之前保持暂停等待激活；只想自己决定何时安装，随时关闭「空闲自动安装」即可。Windows 会检查安装目录的 NTFS 权限。macOS 独立程序通过权限检查后可在应用内更新，普通终端启动时需手动触发。支持[整包更新](/guides/deploy/upgrade/#macos-应用包更新)的 `.app` 需要目标版本提供匹配的整包。

| 键 | 默认值 | 作用 |
| --- | --- | --- |
| `disabled` | `false` | 设为 `true` 后停用手动和自动联网检查以及应用内自更新。 |
| `manifest_base_url` | 空 | 更新清单和通道信息的基准地址。留空时默认使用 GitHub Releases（`nsim-project/nsim-release`）。更换地址不会改变内置的签名验证公钥。 |
| `check_interval_hours` | `6` | 自动检查的间隔，小于 1 时取 6，大于 168 时取 168，实际间隔会在设定值上下浮动 10%。 |
| `soak_hours` | `48` | 新版发布后等待多少小时才允许自动安装，范围 0–336 小时。`0` 表示不等待，手动安装不受此限制。 |
| `layout` | `auto` | `auto` 自动识别程序位置，`flat` 直接替换程序文件（如 `/opt/nsim/nsim`），`symlink` 切换 `nsim-current` 符号链接。 |
| `allow_in_container` | `false` | 容器默认通过更换镜像升级。仅在 LXC 等自行管理程序的系统容器中按需设为 `true`，仍需满足自更新条件。 |
| `exec_path` | 空 | 更新后重新启动程序的路径。留空时直接运行程序或其符号链接，使用包装脚本启动时可填脚本路径。 |

## windows_guard

仅 Windows 原生版生效，Linux 与 macOS 忽略；修改后需重启 nSIM。**仅作用于已唯一绑定的受管 Windows WWAN 网卡**（经 WinUSB 用户态 USB 接入的模组不经过宿主机系统网卡，不适用本段）。默认对该单一受管 WWAN 网卡设置高跃点（`Metric=5000`）以降低宿主机走蜂窝网络的风险（非强隔离，非管理员权限会自动降级并提示），不会修改注册表、防火墙、全局 `WwanSvc` 服务或未纳管网卡。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `experimental_disable_default_routes` | 仅在管理员权限下对唯一纳管的单一 WWAN 网卡禁用默认路由，并在断链或正常关闭时恢复原值。 | `false` | 实验性选项，尚未在 Windows 真机上实测（含与按卡代理出站的兼容性）。自 `v0.1.1` 起，异常退出后下次启动会复核卡、网卡和当前设置，只撤销能确认由 nSIM 做出的改动。 |

## 命令行参数与子命令

`nsim` 默认启动服务，没有 `backup`、`restore`、`update`、`version` 子命令或版本查询标志。版本看「设置 › 关于」，[备份恢复](/guides/deploy/backup-restore/)与[升级](/guides/deploy/upgrade/)走各自的管理入口。重置凭据会清除绑定和密钥，先停机并留存完整副本。

| 命令或参数 | 作用 | 默认值 |
| --- | --- | --- |
| `-c <路径>` | 指定配置文件路径（相对工作目录）。 | `config/config.yaml` |
| `-backend-only` | 仅启动 API 服务，不托管网页界面。 | 关闭 |
| `-healthcheck` | 按 `-c` 所指配置中的 `server.port` 探测 `/ready`。收到 HTTP 200 就以 0 退出，维护中（`maintenance`）也可能返回 200。确认服务就绪要看响应里的 `status` 是否为 `ok`。 | 关闭 |
| `-reset-secrets` | 停止服务后重置丢失的主密钥并清除库内无法解密的凭据（需手动输入确认词），见[打不开界面或登录不了](/troubleshooting/login-and-access/)。 | 关闭 |
| `-no-tray` | 桌面模式专用（Windows / macOS）：关闭系统托盘图标或顶部菜单栏，在用户会话内无界面运行。 | 关闭 |
| `-console` | 桌面模式专用（Windows / macOS）：在 Windows 附着父进程控制台输出日志，并关闭系统托盘或顶部菜单栏，便于终端前台排障。 | 关闭 |
| `probe` | 紧跟程序名，无需配置和数据库，见[硬件探测](/reference/supported-modems/#用-nsim-probe-探测硬件)。主动探测会访问控制口，写出报告会覆盖同名文件。 | 被动扫描 |
| `--active`、`--json`、`--out`、`--timeout` | 探测时主动查询、输出 JSON、写入指定文件、设置正超时时长 | 关闭、关闭、空、`3s` |
| `--sys-root`、`--proc-root` | 离线分析时指定探测目录 | `/sys`、`/proc` |

在 Windows 上通过服务控制管理器（SCM）启动时，程序会自动识别为 Windows 服务模式并关闭系统托盘，无需额外传递命令行参数，见[在 Windows 上安装](/guides/deploy/install-windows/#以-windows-服务运行)。

Windows 另提供独立的驱动绑定命令 `nsim.exe -bind-winusb -instance-id "<设备实例 ID>"`，用于为受支持模组缺少驱动（`Code 28`）的子接口绑定系统自带 `winusb.inf`。该命令不会与正在运行的 nSIM 主进程竞争单实例锁：网页端在非管理员托盘模式下会自动经 UAC 提权调用它并重扫设备；在管理员终端手动执行时不会自动触发运行中服务的设备重扫，且必须使用与宿主 CPU 架构匹配的原生版本（64 位 Windows 下以 32 位 WOW64 或跨架构仿真运行会被拒绝）。**附加 `-allow-wmbclass-override` 会解除对正常托管的系统移动宽带驱动（`wmbclass`）的默认保护，可能导致该模组原有的系统联网中断，确认风险前切勿启用。**

## Docker 环境变量

| 变量 | 作用 | 默认值 |
| --- | --- | --- |
| `TZ` | 日志和定时任务的时区，未设置时随运行环境。 | Compose 默认 `Asia/Shanghai` |
| `NSIM_PCSC_MODE` | `auto` 优先现有 PC/SC 套接字，条件允许才启动内置服务。`system` 沿用系统服务，`bundled` 用内置服务，系统套接字仍存在时会拒绝启动。 | `auto` |
| `NSIM_PCSC_SOCKET` | 自定义 PC/SC 套接字路径。 | 按运行环境确定 |

Linux 容器或 systemd 服务若配置了有限的 cgroup 内存限额（64 MiB 及以上），nSIM 启动时会自动按限额的 75% 设定 Go 内存软上限；未配置有限 cgroup 限额的宿主机按可用物理内存的 70% 设定（如已显式设置 `GOMEMLIMIT` 环境变量，则原样尊重你的设置）。原生 USB CCID 与 PC/SC 可并存。部分请求明确不使用 `HTTP_PROXY` 和 `HTTPS_PROXY`。排查时分别检查主机直连、内置下载线路和各渠道自己的代理设置。
