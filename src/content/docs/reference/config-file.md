---
title: 配置文件
description: config.yaml 的全部配置段、每个键的作用与默认值、命令行参数与环境变量，以及哪些设置在界面里改。
sidebar:
  order: 1
---

配置文件 `config.yaml` 只放启动之前就要知道的设置。大部分日常设置存在数据库里，在界面上改，见下文[不在配置文件里的设置](#不在配置文件里的设置)。

## 位置与生效

| 项 | 说明 |
| --- | --- |
| 路径 | Docker 部署是 compose 目录下的 `config/config.yaml`，容器里为 `/app/config/config.yaml`。二进制部署由 `-c` 参数指定，默认是工作目录下的 `config/config.yaml`。界面「设置 › 关于」的「配置路径」显示当前用的是哪个文件。 |
| 格式 | YAML。没写的键取默认值。 |
| 生效 | 改完要重启 nSIM（界面可热改的项除外）。 |
| 写错的键 | 拼错或已退役的配置键（不论在顶层还是嵌套字段），启动时会逐条打印完整路径告警到标准错误与 `logs/app.log`，只告警、不阻塞启动。 |
| 权限 | 文件里有口令，权限设为 `600`。文件和它所在的目录都要对 nSIM 可写，首次使用引导创建管理员、界面改口令、接管设备和配置 SIP 网关时会写回这个文件。 |

## 界面改过就以界面为准的项

下面这些由配置文件给初值，之后可以在界面里改。

| 配置项 | 在界面里哪里改 | 改后 |
| --- | --- | --- |
| `web.password` | 首次使用引导的创建管理员一步；「设置 › 账号与安全」 | 以加密形式写回配置文件 |
| `web.two_factor` | 「设置 › 账号与安全」的「通知渠道验证码」 | 写回配置文件 |
| `devices`、`readers`、`ignored_modems`、`ignored_readers` | 「设置 › 设备接管」 | 写回配置文件 |
| `devices` 里的选网、控制面后端 | 设备的「运营商网络选择」、设备的「模组」页签 | 写回配置文件 |
| `sip_gateway` | 「设置 › 语音 › Linphone 接听」 | 立即热生效并写回配置文件 |
| `backup`（`dir` 除外） | 「设置 › 数据与备份 › 定时备份」 | 立即热生效并存进数据库，不修改配置文件；此后配置文件里的开关、间隔、保留份数与口令不再生效，备份目录 `dir` 仍以配置文件为准 |
| `github_mirror` | 「设置 › GitHub 下载加速」 | 存进数据库，此后配置文件里的这一段不再生效 |

## 不在配置文件里的设置

下面这些只存在数据库里，在界面上改，配置文件里没有对应的键：

- 卡策略，见[卡策略](/reference/card-policy/)。新卡默认是飞行模式。
- 所在地区与访问地址，在「设置 › 设备接管」里改。
- 界面语言、外观与号码遮罩，存在各自的浏览器里，在「设置 › 外观」里改。
- 通知渠道、入站代理实例、出站代理节点与订阅。
- 短信转发和拦截规则、短信模板、自动化脚本。
- 数据保留期限、API Key、身份验证器、EVS 编解码开关与同意记录、许可条款同意记录。

## 数据与日志的位置

没有配置项能改这些位置。它们都相对于工作目录，Docker 里工作目录是 `/app`。`data/` 必须位于本地 POSIX 文件系统，不能放在 NFS、SMB 或 exFAT 上。

| 路径 | 内容 |
| --- | --- |
| `data/nsim.db` | 数据库：设备、卡策略、短信、通话记录等全部数据 |
| `data/secrets/master.key` | 库内加密凭据的主密钥（权限 `0600`）。丢了它，库内已加密的凭据无法恢复 |
| `data/backups/` | 定时自动备份的默认位置 |
| `data/mms/`、`data/vvm/` | 彩信附件与可视语音信箱数据 |
| `data/sing-box/`、`data/evs-codec/` | 自动下载的代理内核与外置 EVS 语音组件缓存（不在备份内，磁盘不能挂成 `noexec`） |
| `data/carrierconfig/`、`data/operator-icons/` | 验签缓存的运营商配置与按需同步的运营商标志（不在备份内） |
| `logs/app.log` | 当天的应用日志，指向 `logs/app-<日期>.log` |
| `logs/flight/` | 飞行记录器自动与手动保存的本机现场文件（未脱敏，配额内滚动清理） |

## server

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `port` | 管理界面监听的端口。写 `7575` 或 `":7575"` 都表示所有网卡；写 `"127.0.0.1:7575"` 表示只在本机监听。 | `7575` | 端口冲突时；放在同机的反向代理后面时改成只在本机监听。Docker 镜像的健康检查读的就是这一项，改端口后不用另改。 |
| `trusted_proxies` | 允许采信 `X-Forwarded-For` 与 `X-Real-IP` 的反向代理 IP 或 CIDR 列表，如 `["127.0.0.1", "::1"]`。 | 空列表（不信任任何代理） | 经 nginx、Caddy、Tailscale Serve 等反向代理访问时必填，否则审计日志与登录限流看不到真实来源 IP，见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)。 |
| `debug` | 输出调试级日志。 | `false` | 排查问题时临时打开。 |
| `debug_domains` | 启动时就打开的调试域，逗号分隔，`all` 为全开。 | 空 | 只在排查启动阶段的问题时用。运行中可在「诊断」页的日志里开关调试域。日志量会大增，排查完清空。 |

## web

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `username` | 管理界面的用户名。 | `admin` | 按需。 |
| `password` | 管理界面的口令，可写明文。在引导里创建管理员或在界面改过口令后，这里是加密后的哈希。 | 无。示例配置里写的是 `password: ""`（留空） | 留空时，第一次打开网页在引导里设置。要避免装好到建好管理员之间被人抢先，就在第一次启动前写好。忘了口令时，删掉这一行或改成新的明文，再重启。 |
| `two_factor.enabled` | 登录时经通知渠道发一次性验证码。 | `false` | 在界面里开即可。 |
| `two_factor.channel` | 发验证码用的通知渠道名，如 `telegram`、`bark`、`email`。 | 空 | 同上。渠道要先在「通知」里配好。 |
| `two_factor.code_ttl_seconds` | 验证码有效期，秒。 | `300` | 一般不改。 |
| `two_factor.max_attempts` | 一次登录最多能试几次验证码。 | `5` | 一般不改。 |

`password` 为空，或是出厂口令 `admin`、旧示例占位 `change-me` 时，nSIM 视为还没创建管理员：

- 打开网页直接进入首次使用引导，在里面创建管理员，见[完成首次使用引导](/guides/deploy/first-login/)。
- 登录接口返回 409 `setup_required`。
- 启动日志提示尽快打开网页完成首次设置。

删掉这一行再重启，就回到这个状态，所有浏览器上的登录随之失效，API Key 和身份验证器保留。见[忘记口令](/troubleshooting/login-and-access/#忘记口令)。

## devices

已接管的模组，一台一项。一般不手写：在「设置 › 设备接管」里接管后，nSIM 自己写进来。手写时只写身份，不写任何 `/dev` 路径。nSIM 每次都按 IMEI 重新查找设备，因为模组重启后设备文件常换编号。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `id` | 设备 ID，短信、通话记录都按它关联。 | 型号加 IMEI 后四位 | 创建后不要改。 |
| `name` | 界面上显示的名字。 | 空 | 随意。 |
| `modem_imei` | 模组的 IMEI，nSIM 靠它认出这台模组。 | 无 | 手写时必填。 |
| `device_backend` | 控制模组的方式：`at`、`qmi` 或 `mbim`。 | `at` | 在界面里切换。`qmi`、`mbim` 要与模组实际加载的驱动一致，否则设备起不来。 |
| `esim_transport` | 读写 eSIM 的通道：`at`、`qmi` 或 `mbim`。 | `at` | 一般不改。 |
| `mbim_transport` | MBIM 控制口的打开方式：`auto`、`proxy` 或 `direct`。 | `auto` | 一般不改。 |
| `qmi_transport` | QMI 控制口的打开方式：`auto`（先实测 `qmi-proxy`，连续拉不起来再退回直连）、`proxy`（只经 `qmi-proxy`）或 `direct`（直连）。 | `auto` | 强制复用宿主 proxy 或明确不用 proxy 时。直连下 eSIM 独立通道不可用。 |
| `qmi_use_proxy` | 非 QMI 后端（`device_backend: at`）下是否仍经 `qmi-proxy` 打开 QMI 控制口。 | `false` | 用 AT 后端同时管理 eSIM 时建议打开。`device_backend: qmi` 时默认就走 proxy。 |
| `qmi_proxy_path`、`qmi_proxy_executable` | `qmi-proxy` 的套接字名与程序路径。 | 空，即 `/usr/libexec/qmi-proxy` | 发行版把 `qmi-proxy` 装在别处时。 |
| `disable_public_ip_redial` | 关闭公网探测连续失败后的自动断开重拨自愈。 | `false` | **专网或定向流量卡设为 `true`**，否则无法访问公网会被每半小时重拨一次。 |
| `data_plane_mode` | 数据通路：`native` 或 `qmap`。`qmap` 能多承载一条连接，模组网卡名会从 `wwan` 开头变成 `qmimux` 开头。 | `native` | 不手写。卡策略需要主机侧 VoLTE 时，QMI 设备会自动改成 `qmap`。 |
| `at_sidecar` | 用 QMI 或 MBIM 控制时，另开一条 AT 通道，用于通话音频等。 | `true` | 出问题时可写 `false` 关闭。 |
| `operator_selection_mode` | 选网方式：`automatic` 或 `manual`。 | `automatic` | 在界面里改。 |
| `operator_selection_plmn` | 手动选网时的网络代码（MCC+MNC），如 `46001`。 | 空 | 在界面里改。 |
| `operator_selection_rat` | 手动选网时限定的制式：`gsm`、`wcdma`、`lte` 或 `nr5g`。 | 空，不限 | 在界面里改。 |
| `esim_switch.*` | 切换 eSIM 时的几项附加动作，全部默认关闭。 | 关闭 | 一般不改。 |
| `proxy_port` | 旧字段，设备列表里显示的代理端口。代理实例实际在「代理 › 入站代理」管理。 | `0` | 不用。 |
| `baud_rate`、`data_bits`、`stop_bits`、`parity` | 串口参数。AT 通道实际固定按 115200、8、1、N 打开。 | `115200`、`8`、`1`、`N` | 不用。 |

## readers

已接管的 USB 读卡器，一个一项。一般不手写，在「设置 › 设备接管」里接管。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `id` | 读卡器设备 ID，由卡的身份生成。 | `rd-` 加卡号尾部 | 创建后不要改。 |
| `name` | 界面上显示的名字。 | 空 | 随意。 |
| `card` | 卡的身份：eSIM 填 EID，普通 SIM 填 ICCID。卡换到另一个读卡器，仍是同一台设备。 | 无 | 手写时必填。 |

## ignored_modems 与 ignored_readers

忽略的硬件。一般不手写，在「设置 › 设备接管」里点「忽略」写进来。被忽略的硬件 nSIM 不接管，认出之后也不再打开。已接管的硬件不能同时被忽略。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `ignored_modems` | 模组的 IMEI 列表。按前 14 位比较，校验位不参与。 | 空列表 | 某块模组归别的程序或另一个 nSIM 用时。 |
| `ignored_readers` | 读卡器名列表，与界面上读卡器那一行的名字一致。 | 空列表 | YubiKey 这类不是给 SIM 用的读卡器。 |

## vowifi

VoWiFi 是否开启不在这里，由每张卡的卡策略决定。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `device_profile.profile` | VoWiFi 注册时对运营商声称的手机机型，取内置机型名。可选的名字列在示例配置文件里。不认识的名字按 `galaxya55` 处理，启动日志里有一条告警。 | `galaxya55` | 一般不改。 |
| `device_profile.manufacturer`、`model`、`android_version`、`build` | 自定义机型。四项同时填写才生效，否则仍用内置机型。 | 空 | 运营商只接受特定机型时。 |
| `evs_codec_path` | 外置 EVS 语音组件 `evs-codec` 的手动路径覆盖（对 VoWiFi 与主机侧 VoLTE 都生效）。填写后只用该文件、不自动下载；仍要在「设置 › 语音 › EVS 编解码」打开开关才生效。 | 空（走自动下载） | 离线环境或使用自备组件时，见[开启 EVS 语音编码](/guides/calls/enable-evs/)。 |

## sms

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `suppress_binary` | 丢弃看起来是发给 SIM 卡本身的二进制短信。判断错一次，那条短信就收不到也不提醒。 | `false` | 一般不改。 |

## usb_recovery

模组所在的 USB 端口卡死、模组掉出总线时，nSIM 会重置端口让它回来。动作节奏与次数在下面的 `recovery.port_toggle` 里配。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `disabled` | 关闭 USB 端口断开再接通自愈。 | `false`，即开启 | 一般不改。 |
| `sysfs_write_root` | 写 sysfs 时用的替代根目录。 | 空，直接写 `/sys` | Docker 部署写 `/hostsys`，配合 compose 里挂载的 `/sys/devices:/hostsys/devices`。二进制部署留空。 |

## recovery

一台模组不健康时，nSIM 按阶梯逐级恢复。模组在总线上但不应答时，依次执行「观察 → 重建连接 → 自动重启模组 → USB 复位 → 需要处理」。不在总线上时，依次执行「等待 → 端口断开再接通 → 需要处理」。所有动作只作用于这一台设备，不复位整个 hub。不写或填 0 取默认值。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `disabled` | 关掉全部硬件级动作（软重启、USB 复位、端口断开再接通）。重建连接与「需要处理」告警不受影响。 | `false` | 不希望自动执行任何硬件复位时。 |
| `profile` | 重连等待档位：`auto`（只有一台模组时取积极档）、`standard`、`aggressive`。 | `auto` | 单模组不想用积极等待档时改 `standard`。 |
| `probe_failure_threshold` | 连续几次探活失败（每分钟一次）开始重建连接。 | `3` | 一般不改。 |
| `stable_clear_minutes` | 稳定健康多久清零本轮故障计数（分钟）。 | `10` | 一般不改。 |
| `max_ineffective` | 同一手段连续无效几次后不再使用。 | `2` | 一般不改。 |
| `max_defer_minutes` | 设备正忙（通话、切 eSIM、收发短信、有代理连接）或总线不安静时最多延后多久（分钟），超时转「需要处理」。 | `30` | 一般不改。 |
| `bus_quiet_seconds` | 动手前要求最近多久没有 USB 插拔事件（秒）。 | `15` | 一般不改。 |
| `unknown_max_minutes`、`suppress_max_minutes`、`notify_min_interval_minutes` | 扫描/身份异常告警时间、探活抑制上限、两次「需要处理」通知最小间隔（分钟）。 | `10`、`10`、`60` | 一般不改。 |
| `autosuspend_guard_disabled` | 关闭枚举后自动停用模组 USB 自动挂起。 | `false` | 改用宿主机 udev 规则管理电源时。 |
| `speed_alert_disabled` | 关闭外置上行 USB hub 降速告警。 | `false` | 明确不需要告警时。 |
| `rebuild.max`、`window_minutes`、`verify_seconds` | 重建连接的配额、时间窗与验证期。 | `3`、`30`、`180` | 一般不改。 |
| `soft_reboot.disabled`、`max`、`window_hours`、`verify_seconds`、`unknown_model` | 自动重启模组的开关、配额、时间窗、验证期与未知型号策略（`alert` 只告警或 `at_cfun` 发重启指令）。 | `false`、`2`、`6`、`300`、`alert` | 不希望自动重启模组或允许未知型号重启时。 |
| `usb_reset.disabled`、`max`、`window_hours`、`verify_seconds` | 单设备 USB 复位的开关、配额、时间窗与验证期。 | `false`、`2`、`6`、`180` | 一般不改。 |
| `port_toggle.disabled`、`missing_grace_seconds`、`max_per_episode`、`cooldown_seconds`、`verify_seconds` | 单端口断开再接通的开关、失踪宽限、每轮上限、冷却与验证期。 | `false`、`180`、`3`、`300`、`120` | 需要 Linux 6.0 及以上内核和可写 `/sys`。 |

本机实际支持哪些自动恢复手段，在「设置 › 关于 › 主机环境与自愈能力」查看。

## log

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `format` | 日志格式：`text` 或 `json`。 | `text` | 交给日志采集系统时用 `json`。 |
| `stdout` | 是否同时输出到标准输出。 | `true` | 二进制部署时 journald 和 `logs/` 里各有一份。只想留一份时写 `false`，journald 里仍保留崩溃和启动早期的输出。 |
| `max_age_days` | `logs/app-*.log` 保留的天数。nSIM 自己按天轮转，不要再用 logrotate 处理这些文件。 | `30` | 按需。 |
| `access_log` | 每个 HTTP 请求记一条访问日志。关着时仍记录出错的请求。 | `false` | 排查访问问题时临时打开。 |

## backup

定时自动备份。推荐直接在「设置 › 数据与备份 › 定时备份」配置并热生效；在界面保存后会存进数据库，不修改配置文件，配置文件里的开关、间隔、保留份数与口令不再生效，备份目录 `dir` 仍以配置文件为准。用法见[备份与恢复](/guides/deploy/backup-restore/#开启定时自动备份)。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `enabled` | 开启定时自动备份。 | `false` | 建议开启。 |
| `interval_hours` | 两次备份的间隔，小时。启动后先等一个间隔再做第一份。 | `24` | 按需。 |
| `keep` | 保留最近几份，多出的删最旧的。 | `7` | 按需。 |
| `dir` | 备份存放的目录。 | `data/backups` | 指到另一块盘或网络存储，才防得住硬盘损坏。 |
| `passphrase` | 定时备份的加密口令（age 格式）。**开启定时备份时必填**：留空时不写任何包，定时备份处于「已暂停」，并记入审计日志与设备告警通知。口令丢了备份打不开。 | 空 | 开启定时备份前必须填写。 |

## upstream_proxy

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `allow_private_subscription` | 允许「从订阅地址导入」抓取指向本机或内网（`127.0.0.1`、局域网、`100.64.0.0/10` 等）的订阅地址。只限制抓取订阅地址，订阅里的节点地址与 DNS 上游指向局域网照常使用。 | `false` | 只在自建订阅转换服务跑在本机或局域网时打开。打开后，持 `proxy:write` 的 API Key 可以借 nSIM 访问内网地址。这一项只能在配置文件里改。 |

## sip_gateway

让 Linphone 等 SIP 客户端接入 nSIM。推荐直接在「设置 › 语音 › Linphone 接听」热启停和修改网络参数，用法见[用 Linphone 接电话](/guides/calls/linphone/)。账号密钥与推送唤醒存在数据库里，不在这里。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `enabled` | 开启 SIP 网关。 | `false` | 要用 SIP 客户端时。 |
| `listen` | 监听的 IP 地址列表，如局域网地址和 VPN 地址各一个。不接受 `0.0.0.0` 或 `::`。 | 空 | 开启时必填。 |
| `sip_port` | 信令端口，UDP 和 TCP 共用。 | `5060` | 端口冲突时。 |
| `rtp_port_min`、`rtp_port_max` | 通话声音用的端口范围。 | `31000`、`31999` | 端口冲突或防火墙规则需要时。 |
| `advertise_host` | 写进 SIP 客户端配置的服务器地址。 | 空，取 `listen` 的第一个 | SIP 客户端要用别的地址连过来时。 |

## yellow_pages

来电和短信旁显示机构名称用的号码目录。查号在本机完成，下载请求里不带任何号码。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `directory_enabled` | 下载并定期更新号码目录。关闭后已下载的照常使用。 | `true` | 不想让 nSIM 访问外网下载时。 |
| `directory_urls` | 下载地址，按顺序尝试。 | 空，用内置地址 | 用自建镜像时。 |
| `refresh_hours` | 更新周期，小时。 | `168` | 一般不改。 |

## github_mirror

从 GitHub 下载文件（代理内核与黄页目录）时先经公共加速代理。在「设置 › GitHub 下载加速」里保存过之后，以界面为准，这一段不再生效。用法见[加速从 GitHub 下载](/guides/proxy/github-mirror/)。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `enabled` | 开启加速。关闭时只直连 GitHub。 | `true` | 在界面里改。 |
| `prefixes` | 加速代理的前缀列表，按顺序尝试，形如 `https://example.com/`。 | 空，用内置列表 | 内置的都失效时。 |

## carrier_config

nSIM 按需从网上下载已签名的运营商参数与运营商标志，用于 VoWiFi、VoLTE 与界面显示。请求里只带公开的网络代码或图标内容哈希，不上传卡号、IMSI 或号码。已下载的会缓存，离线时继续使用。

| 键 | 作用 | 默认值 | 何时需要改 |
| --- | --- | --- | --- |
| `urls` | 下载地址，按顺序尝试。 | 空，即 `https://carrier.nsim.cc/` | 用自建镜像时。 |
| `refresh_hours` | 检查已使用网络更新的周期，小时。 | `168`（7 天） | 一般不改。 |
| `runtime` | `new` 使用已验证的下载参数；`legacy` 不读下载的参数，只用内置缺省值。 | `new` | 只在下载的参数导致问题、需要应急回退时改成 `legacy`。 |

## 命令行参数与子命令

| 命令或参数 | 作用 | 默认值 |
| --- | --- | --- |
| `-c <路径>` | 配置文件路径，相对路径按工作目录算。 | `config/config.yaml` |
| `-backend-only` | 只提供接口，不提供网页界面。 | 关闭 |
| `-healthcheck` | 按 `-c` 指定的配置文件里的 `server.port` 访问一次 `/ready`，就绪时以 0 退出。Docker 镜像的健康检查用它。 | 关闭 |
| `-reset-secrets` | 停服后离线重置丢失的主密钥并清除库内无法解密的密文凭据（需手动输入确认词），见[主密钥缺失或权限异常](/troubleshooting/login-and-access/#界面提示主密钥缺失或权限异常)。 | 关闭 |
| `probe [--active] [--json] [--out <文件>] [--timeout <时长>]` | 只读零隐私硬件探测子命令，不需要配置文件和数据库即可扫描模组、读卡器和驱动状态，见[支持的模组与主机](/reference/supported-modems/#用-nsim-probe-探测硬件)。 | 被动只读模式 |

## Docker 环境变量

| 变量 | 作用 | 默认值 |
| --- | --- | --- |
| `TZ` | 日志使用的时区。 | UTC |
| `NSIM_PCSC_MODE` | 读卡器驱动从哪里来：`auto` 有主机的 PC/SC 服务就用主机的，否则用镜像自带的；`system` 只用主机的；`bundled` 只用镜像自带的。 | `auto` |

不要设置 `HTTP_PROXY`、`HTTPS_PROXY`。它们会把 nSIM 的全部出站请求塞进同一个代理，与 nSIM 按卡和用途选路冲突。
