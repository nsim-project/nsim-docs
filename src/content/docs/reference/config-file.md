---
title: 配置文件
description: config.yaml 的常用配置速查、各配置段与默认值、命令行参数及 Docker 环境变量。
sidebar:
  order: 1
---

`config.yaml` 只保存启动前就需要确定的配置，其余日常设置（卡策略、通知渠道、代理实例与节点、自动化等）均存在数据库里，在网页界面修改即可。

## 常用配置速查

多数家庭或内网自托管用户只需要关注下面几项：

| 配置项 | 作用 | 示例 |
| --- | --- | --- |
| `server.port` | 监听地址与端口，默认 `7575`（监听全部网卡）；同机反代时可改为回环地址 | `"127.0.0.1:7575"` |
| `server.trusted_proxies` | 可信反向代理 IP / CIDR 列表，让审计日志与限流识别真实来源 IP | `["127.0.0.1", "::1"]` |
| `web.password` | 管理员登录密码；留空时首次打开网页按引导设置，也可直接预设明文密码 | 留空或写明文 |
| `backup.dir` | 定时备份的存放目录，默认 `data/backups`；建议指到另一块盘或网络存储 | `"/mnt/nas/nsim-backups"` |
| `upstream_proxy.allow_private_subscription` | 是否允许拉取本机或局域网内的代理订阅转换服务，默认 `false` | `true` |
| `sip_gateway.listen` | Linphone 等 SIP 客户端接入时监听的局域网或 VPN 地址列表 | `["192.168.1.10"]` |

## 位置、生效与权限

| 项 | 说明 |
| --- | --- |
| 路径 | Docker 部署为 compose 目录下的 `config/config.yaml`（容器内 `/app/config/config.yaml`）；二进制部署由 `-c` 指定，默认工作目录下的 `config/config.yaml`。可在「设置 › 关于」查看当前「配置路径」。 |
| 格式与生效 | YAML 格式，未写的键取默认值。手工编辑后需重启 nSIM 生效（界面支持热改的项除外）。 |
| 写错的键 | 拼错或无法识别的配置键会在启动时逐条打印完整路径告警到 stderr 与 `logs/app.log`，不阻塞启动。 |
| 权限 | 文件包含密码与备份口令，建议仅对运行 nSIM 的用户开放读写权限（如 `600`），同时确保 nSIM 进程对文件及其所在目录可写（创建管理员、改密、接管设备和配置 SIP 网关时会写回）。 |

## 配置文件与界面的覆盖关系

以下几项由配置文件提供初始值。**在界面保存默认内置机型前，请先备份需要保留的自定义机型信息。**

| 配置项 | 界面入口 | 修改后 |
| --- | --- | --- |
| `web.password`、`web.two_factor` | 首次引导、「设置 › 账号与安全」 | 写回配置文件（密码以加密哈希保存） |
| `devices`、`readers`、`ignored_*` | 「设置 › 设备接管」、设备详情的「模组」或「读卡器」页签、选网 | 写回配置文件 |
| `vowifi.device_profile` | 「设置 › 设备接管 › 默认对外机型」 | 保存内置机型会写回配置文件，并清空原有的 `manufacturer`、`model`、`android_version`、`build` 四项自定义信息 |
| `sip_gateway` | 「设置 › 语音 › Linphone 接听」 | 立即热生效并写回配置文件 |
| `backup`（`dir` 除外） | 「设置 › 数据与备份 › 定时备份」 | 立即热生效并存入数据库，不再读取配置文件中的对应键；备份目录 `dir` 仍以配置文件为准 |
| `github_mirror` | 「设置 › GitHub 下载加速」 | 存入数据库，之后不再读取配置文件中的该段 |

下列设置只保存在数据库或浏览器中，配置文件没有对应键。

- 卡策略（见[卡策略](/reference/card-policy/)）、所在地区与访问地址、外观与界面语言。
- 通知渠道、入站与出站代理、节点订阅、短信转发、拦截与模板、短信翻译偏好与推送语言。
- 软件更新日常策略、自动化脚本、数据保留期限、API Key、身份验证器、EVS 开关与许可同意记录。

## 数据与日志目录

路径均相对于工作目录（Docker 内为 `/app`），不可修改。`data/` 必须位于本地 POSIX 文件系统（ext4、xfs、btrfs 等），不能放在 NFS、SMB 或 exFAT 上。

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
| `port` | 管理界面监听端口或地址。写 `7575` / `":7575"` 监听全部网卡，写 `"127.0.0.1:7575"` 仅监听本机。 | `7575` | Docker 健康检查自动读取此项，改端口无需另配。 |
| `trusted_proxies` | 允许采信 `X-Forwarded-For` 与 `X-Real-IP` 的反向代理 IP / CIDR 列表，如 `["127.0.0.1", "::1"]`。 | `[]` | 经 nginx、Caddy、Tailscale Serve 等反代访问时建议填写，见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)。 |
| `debug` | 开启调试级日志。 | `false` | 排查问题时临时打开。 |
| `debug_domains` | 启动时即开启的协议栈调试域，逗号分隔，`all` 为全开。 | 空 | 仅在排查启动阶段问题时填写，运行中可在「诊断 › 日志」开关；排查完请清空。 |

## web

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `username` | 管理员用户名。 | `admin` | 按需修改。 |
| `password` | 管理员登录密码，可写明文；经引导或界面修改后会写回加密哈希。 | 空 | 留空时首次打开网页按引导设置；如需无人值守部署，可在首次启动前直接预设明文密码。忘记密码时删除该行或改为新明文并重启。 |
| `two_factor.enabled` | 启用通知渠道登录验证码。 | `false` | 建议直接在「设置 › 账号与安全」配置。 |
| `two_factor.channel` | 发送登录验证码的渠道名（如 `telegram`、`bark`、`email`）。 | 空 | 需先在「通知」页配好对应渠道。 |
| `two_factor.code_ttl_seconds` | 验证码有效期（秒）。 | `300` | 一般不改。 |
| `two_factor.max_attempts` | 单次登录最多尝试次数。 | `5` | 一般不改。 |

当 `password` 为空或为默认密码 `admin` 时，nSIM 视为尚未初始化管理员：打开网页会直接进入首次使用引导（见[完成首次使用引导](/guides/deploy/first-login/)）。删除 `password` 一行并重启可回到该状态，此时所有浏览器会话失效，但 API Key 与身份验证器绑定保留，详见[打不开界面或登录不了](/troubleshooting/login-and-access/)。

## devices

已接管的蜂窝模组列表，通常直接在「设置 › 设备接管」接管后由系统自动写入。配置里只记录身份与策略，不写 `/dev` 路径——每次启动都会按 IMEI 重新识别设备路径。

**保存时切换设备后端、连接代理或生效的 eSIM 通道，可能短暂断网、断话。** 正在运行或启动的设备会重新连接，离线设备下次启动时应用。更改硬件 IMEI 或代理端口后留意重启提示。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | 设备 ID，短信和通话记录按此关联。 | 型号 + IMEI 后四位 | 创建后不要修改。 |
| `name` | 界面显示名称。 | 空 | 可随时修改。 |
| `modem_imei` | 模组 IMEI，用于运行时定位硬件。 | 无 | 手工填写时必填。 |
| `terminal_profile` | 本机对外机型。 | 空 | 空时跟随全局，填内置机型标识可单独覆盖。 |
| `terminal_imei` | 自有备用 IMEI。 | 空 | 只用于对外协议，不影响本地定位。 |
| `device_backend` | 控制面：`at`、`qmi` 或 `mbim`。 | `at` | 建议在界面切换；`qmi` / `mbim` 必须与模组实际驱动匹配。 |
| `disable_public_ip_redial` | 关闭公网探测连续失败后的自动重拨自愈。 | `false` | **专网或定向流量卡请设为 `true`**，避免因无法访问公网被每半小时重拨一次。 |
| `operator_selection_mode` | 选网方式：`automatic` 或 `manual`。 | `automatic` | 建议在设备状态页修改。 |
| `operator_selection_plmn` | 手动选网时的 PLMN 代码（如 `"46001"`）。 | 空 | 仅 `manual` 时生效。 |
| `operator_selection_rat` | 手动选网限定的制式：`gsm`、`wcdma`、`lte` 或 `nr5g`。 | 空（不限） | 仅 `manual` 时生效。 |

<details>
<summary>底层通道与排障参数（一般不改）</summary>

| 键 | 作用 | 默认值 |
| --- | --- | --- |
| `esim_transport` | 可留空或填 `at`、`qmi`、`mbim`，显式指定的 `device_backend` 优先 | `at` |
| `qmi_transport` | QMI 控制口模式：`auto`（优先 `qmi-proxy`，不可用再直连）、`proxy`（仅经 proxy）或 `direct`（直连；直连下 eSIM 通道不可用） | `auto` |
| `qmi_use_proxy` | 在 `device_backend: at` 下是否仍经 `qmi-proxy` 打开 QMI 控制口（AT 后端同时管理 eSIM 时建议开启） | `false` |
| `qmi_proxy_path`、`qmi_proxy_executable` | `qmi-proxy` 套接字名与程序路径（发行版安装位置不同时修改） | 空（`/usr/libexec/qmi-proxy`） |
| `mbim_transport` | MBIM 控制口模式：`auto`、`proxy` 或 `direct` | `auto` |
| `data_plane_mode` | 数据通路：`native` 或 `qmap`（主机侧 VoLTE 需 `qmap`，网卡名会由 `wwan*` 变为 `qmimux*`，系统按卡策略自动切换） | `native` |
| `at_sidecar` | QMI / MBIM 模式下额外开启 AT 旁路，供通话音频和厂商命令使用 | `true` |
| `esim_switch.*` | 切换 eSIM 时的底层附加选项（`use_refresh_true`、`event_gated_converge`、`radio_cycle`、`reinit_window_ms`、`nas_attach_timeout_ms`） | 全部关闭 / `0` |
| `proxy_port` | 保留的代理端口展示字段；实际代理实例的端口、鉴权与流量额度均在「代理」页管理并存入数据库，不读取此项 | `0` |
| `baud_rate`、`data_bits`、`stop_bits`、`parity` | 仅保存参数，实际串口固定为 115200/8N1 | `115200` / `8` / `1` / `N` |

</details>

## readers

已接管的 USB 读卡器设备，通常在「设置 › 设备接管」添加，无需手写。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | 读卡器设备 ID，由卡号派生。 | `rd-` + 卡号尾部 | 创建后不要修改。 |
| `name` | 界面显示名称。 | 空 | 可随时修改。 |
| `card` | 卡的身份标识：eSIM 填 EID，普通 SIM 填 ICCID。 | 无 | 身份绑定在卡上，换插到其他读卡器仍视为同一设备。 |
| `terminal_profile` | 读卡器对外机型。 | 空 | 可单独选择内置机型，空时跟随全局。 |
| `imei` | 自有备用 IMEI。 | 空 | 不替代 `card`，注意与模组的 `terminal_imei` 区分。 |

## ignored_modems 与 ignored_readers

在「设置 › 设备接管」点「忽略」后写入，系统不会接管也不会再去打开这些硬件（已接管的硬件不能同时被忽略）。

- `ignored_modems`：模组 IMEI 列表（按前 14 位比对），适合留给宿主机其他程序使用的模组。
- `ignored_readers`：读卡器名称列表（与界面一致），适合忽略 YubiKey 等非 SIM 读卡器。

## vowifi

VoWiFi 开关由每张卡的[卡策略](/reference/card-policy/)控制，这里只放机型与外置编解码路径。

**在界面保存全局内置机型会清空下面四项自定义信息。** 如需保留，先备份。单设备指定机型优先，其次是全局完整自定义信息，再看全局内置机型。

备用值须为通过 Luhn 校验的 15 位非全零数字。留空时按机型 TAC 和当前卡身份生成。没有可用 TAC 时需另选机型或提供备用值，非法值不会回落到硬件 IMEI。会话重连后生效，见[设置对外终端身份](/guides/devices/terminal-identity/)。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `device_profile.profile` | 全局内置机型标识，共 34 款。 | `iphone18promax` | 配置文件中名称未知时记告警并使用默认机型。 |
| `device_profile.manufacturer` / `model` / `android_version` / `build` | 自定义机型信息。 | 空 | 四项必须同时填写才生效，否则使用内置机型。 |
| `evs_codec_path` | 外置 EVS 语音组件 `evs-codec` 的本地文件路径（覆盖自动下载，同时作用于 VoWiFi 与主机侧 VoLTE）。 | 空（自动下载） | 离线环境或自备组件时填写，仍需在「设置 › 语音 › EVS 编解码」开启开关，见[开启 EVS 语音编码](/guides/calls/enable-evs/)。 |

## sms

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `suppress_binary` | 丢弃发往 SIM 卡本身的二进制控制短信。 | `false` | 默认关闭，避免误判导致普通短信漏收。 |

## esim

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `qmi_transport_mode` | QMI 后端读写 eSIM 的底层模式：`shared_mux`（复用主连接）或 `legacy_separate`（使用独立 `qmi-proxy` 连接）。 | `shared_mux` | 仅在 QMI eSIM 切换遇到兼容性问题时应急切回 `legacy_separate`，改后需重启。 |

## usb_recovery 与 recovery

模组无响应或掉出 USB 总线时，nSIM 会按阶梯自动尝试「重建连接 → 自动重启模组 → 单设备 USB 复位 → 单端口断开再接通」，只作用于故障设备本身，不复位整个 hub。本机实际可用的恢复能力可在「设置 › 关于 › 主机环境与自愈能力」查看。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `usb_recovery.disabled` | 关闭 USB 端口断开再接通自愈。 | `false` | 一般保持开启。 |
| `usb_recovery.sysfs_write_root` | 写 sysfs 时的替代根目录。 | 空（直接写 `/sys`） | Docker 部署写 `/hostsys`（配合挂载 `/sys/devices:/hostsys/devices`），二进制部署留空。 |
| `recovery.disabled` | 关闭全部硬件级恢复动作（软重启、USB 复位、端口断开再接通）；重建连接与告警不受影响。 | `false` | 不希望自动执行任何硬件复位时设为 `true`。 |
| `recovery.profile` | 重连等待档位：`auto`（仅一台模组时取积极档）、`standard`、`aggressive`。 | `auto` | 单模组希望使用常规节奏时可改 `standard`。 |
| `recovery.soft_reboot.unknown_model` | 未收录型号的软重启策略：`alert`（只告警）或 `at_cfun`（发重启指令）。 | `alert` | 确认未知型号可安全软重启时可改为 `at_cfun`。 |

<details>
<summary>自愈节奏与配额微调（一般不改）</summary>

| 键 | 作用 | 默认值 |
| --- | --- | --- |
| `recovery.probe_failure_threshold` | 连续探活失败几次（每分钟一次）开始重建连接 | `3` |
| `recovery.stable_clear_minutes` | 稳定健康多久后清零本轮故障计数（分钟） | `10` |
| `recovery.max_ineffective` | 同一恢复手段连续无效几次后不再使用 | `2` |
| `recovery.max_defer_minutes` | 设备正忙（通话、切 eSIM、收发短信、有活跃代理）或总线不安静时的最长延后时间（分钟） | `30` |
| `recovery.bus_quiet_seconds` | 执行硬件动作前要求最近无 USB 插拔的静默秒数 | `15` |
| `recovery.unknown_max_minutes` / `suppress_max_minutes` / `notify_min_interval_minutes` | 身份/扫描异常告警时长、探活抑制上限、同类「需要处理」通知最小间隔（分钟） | `10` / `10` / `60` |
| `recovery.autosuspend_guard_disabled` / `speed_alert_disabled` | 关闭自动停用模组 USB 挂起 / 关闭外置 hub 降速告警 | `false` / `false` |
| `recovery.rebuild.{max,window_minutes,verify_seconds}` | 重建连接的配额、时间窗与验证期 | `3` / `30` / `180` |
| `recovery.soft_reboot.{disabled,max,window_hours,verify_seconds}` | 自动重启模组的开关、配额、时间窗与验证期 | `false` / `2` / `6` / `300` |
| `recovery.usb_reset.{disabled,max,window_hours,verify_seconds}` | 单设备 USB 复位的开关、配额、时间窗与验证期 | `false` / `2` / `6` / `180` |
| `recovery.port_toggle.{disabled,missing_grace_seconds,max_per_episode,cooldown_seconds,verify_seconds}` | 单端口断开再接通的开关、失踪宽限、每轮上限、冷却与验证期（需 Linux 6.0+ 且 `/sys` 可写） | `false` / `180` / `3` / `300` / `120` |

</details>

## log

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `format` | 日志编码：`text` 或 `json`。 | `text` | 接入日志采集系统时可改 `json`。 |
| `stdout` | 是否同时输出到标准输出。 | `true` | 二进制部署不想在 journald 和 `logs/` 各存一份时可改 `false`。 |
| `max_age_days` | `logs/app-*.log` 保留天数（内置按天轮转，勿再用 logrotate）。 | `30` | 按需调整。 |
| `access_log` | 记录每条 HTTP 访问日志（关闭时仍记录出错请求）。 | `false` | 排查接口访问时临时打开。 |

## backup

定时自动备份。推荐直接在「设置 › 数据与备份 › 定时备份」配置并热生效；界面保存后除 `dir` 外均以数据库为准。详见[备份与恢复](/guides/deploy/backup-restore/)。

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
| `allow_private_subscription` | 允许「从订阅地址导入」拉取本机或局域网地址（`127.0.0.1`、私有网段、`100.64.0.0/10` 等）。不影响订阅内节点或 DNS 指向局域网。 | `false` | 默认禁止拉取本机或局域网订阅地址（防 SSRF）；如在本机或局域网自建订阅转换服务，设为 `true`（仅支持配置文件修改）。 |

## sip_gateway

供 Linphone 等 SIP 客户端接入，推荐直接在「设置 › 语音 › Linphone 接听」热启停和配置，详见[用 Linphone 接电话](/guides/calls/linphone/)。账号密钥与推送凭据存在数据库里。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `enabled` | 开启 SIP 网关。 | `false` | 使用 SIP 客户端接听时开启。 |
| `listen` | 监听 IP 列表（如局域网地址与 VPN 地址），不接受 `0.0.0.0` 或 `::`。 | `[]` | 开启时必填。 |
| `sip_port` | SIP 信令端口（UDP/TCP 共用）。 | `5060` | 端口冲突时修改。 |
| `rtp_port_min`、`rtp_port_max` | 语音媒体端口范围。 | `31000`、`31999` | 端口冲突或防火墙放行需要时修改。 |
| `advertise_host` | 写入 SIP 客户端配置的服务器地址。 | 空（取 `listen` 第一项） | 客户端需经其他地址或域名连入时填写。 |

## yellow_pages

来电与短信的机构名称目录，查号全部在本机完成，下载不上传任何号码。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `directory_enabled` | 自动下载并定期更新号码目录（关闭后已下载缓存仍可用）。 | `true` | 离线或不想联网更新时关闭。 |
| `directory_urls` | 自定义下载地址列表，按顺序尝试。 | 空（内置地址） | 使用自建镜像时填写。 |
| `refresh_hours` | 更新周期（小时）。 | `168` | 一般不改。 |

## github_mirror

下载代理内核与黄页目录时使用的 GitHub 公共加速前缀。在「设置 › GitHub 下载加速」保存后以界面为准，详见[加速从 GitHub 下载](/guides/proxy/github-mirror/)。

| 键 | 作用 | 默认值 |
| --- | --- | --- |
| `enabled` | 开启下载加速（关闭则仅直连 GitHub） | `true` |
| `prefixes` | 加速前缀列表，如 `https://example.com/` | 空（内置列表） |

## carrier_config

按需下载运营商参数与标志（仅携带公开网络代码或图标哈希，不上传卡号或号码），已下载内容自动缓存供离线使用。

| 键 | 作用 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `urls` | 自定义下载地址列表，按顺序尝试。 | 空（`https://carrier.nsim.cc/`） | 使用自建镜像时填写。 |
| `refresh_hours` | 检查更新周期（小时）。 | `168`（7 天） | 一般不改。 |
| `runtime` | `new` 使用下载与缓存的运营商参数；`legacy` 仅用内置缺省参数。 | `new` | 仅在下载参数导致异常时应急回退为 `legacy`。 |

## auto_update

当前正式版的通道和版本清单验签公钥均为空。即使允许更新，主动检查和后台下载也不可用，改清单地址无法启用。请[手动升级](/guides/deploy/upgrade/#手动升级)。

这一段控制当前部署能否自更新、从哪里检查更新以及如何启动新程序，只能在 `config.yaml` 中修改，重启后生效。网页和 API 都不能修改这些键。

日常的「自动检查更新」「自动下载更新」「空闲自动安装」「安装时段」「更新通道」和「更新完成后推送通知」保存在数据库中，在[「设置 › 关于 › 软件更新」](/reference/settings/#软件更新)调整。只想自己决定何时安装，关闭「空闲自动安装」即可。

| 键 | 默认值 | 作用 |
| --- | --- | --- |
| `disabled` | `false` | 设为 `true` 后停用手动和自动联网检查以及应用内自更新。 |
| `manifest_base_url` | 空 | 更新清单和通道信息的基准地址。留空时使用 `https://dl.nsim.cc/nsim/` 和 GitHub Releases。更换地址不会改变内置的签名验证公钥。 |
| `check_interval_hours` | `6` | 自动检查的间隔，范围 1–168 小时，实际间隔会在设定值上下浮动 10%。 |
| `soak_hours` | `48` | 新版发布后等待多少小时才允许自动安装，范围 0–336 小时。`0` 表示不等待，手动安装不受此限制。 |
| `layout` | `auto` | `auto` 自动识别程序位置，`flat` 直接替换程序文件（如 `/opt/nsim/nsim`），`symlink` 切换 `nsim-current` 符号链接。 |
| `allow_in_container` | `false` | 容器默认通过更换镜像升级。仅在 LXC 等自行管理程序的系统容器中按需设为 `true`，仍需满足自更新条件。 |
| `exec_path` | 空 | 更新后重新启动程序的路径。留空时直接运行程序或其符号链接，使用包装脚本启动时可填脚本路径。 |

## 命令行参数与子命令

| 命令或参数 | 作用 | 默认值 |
| --- | --- | --- |
| `-c <路径>` | 指定配置文件路径（相对工作目录）。 | `config/config.yaml` |
| `-backend-only` | 仅启动 API 服务，不托管网页界面。 | 关闭 |
| `-healthcheck` | 按 `-c` 所指配置中的 `server.port` 探测 `/ready`，就绪时退出码为 0（供 Docker 健康检查使用）。 | 关闭 |
| `-reset-secrets` | 停止服务后重置丢失的主密钥并清除库内无法解密的凭据（需手动输入确认词），见[打不开界面或登录不了](/troubleshooting/login-and-access/)。 | 关闭 |
| `probe [--active] [--json] [--out <文件>] [--timeout <时长>]` | 只读脱敏硬件探测子命令，无需配置文件和数据库即可扫描模组、读卡器与驱动状态，见[支持的模组与主机](/reference/supported-modems/#用-nsim-probe-探测硬件)。 | 被动只读模式 |

## Docker 环境变量

| 变量 | 作用 | 默认值 |
| --- | --- | --- |
| `TZ` | 日志与定时任务使用的时区（如 `Asia/Shanghai`）。 | `UTC` |
| `NSIM_PCSC_MODE` | 读卡器驱动来源：`auto`（优先宿主机 PC/SC，无则用镜像内置）、`system`（仅宿主机）、`bundled`（仅内置）。 | `auto` |

不要给 nSIM 容器设置 `HTTP_PROXY` 或 `HTTPS_PROXY`：它们会把所有出站流量强行汇入同一代理，与 nSIM 按卡和用途选路的机制冲突。
