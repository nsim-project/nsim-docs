---
title: 安装
---

这一章讲怎么把 nSIM 装到一台机器上、写好配置、第一次登录，以及之后怎么从外面访问、升级、备份和卸载。分成三篇：

- 本篇：安装
  - [开始之前](#开始之前)
  - [用 Docker 安装](#用-docker-安装)
  - [用单个二进制 + systemd 安装](#用单个二进制--systemd-安装)
  - [在 Mac 上试用（OrbStack）](#在-mac-上试用orbstack)
- [配置与第一次登录](/deployment-first-run/)
  - [配置文件](/deployment-first-run/#配置文件)
  - [第一次登录](/deployment-first-run/#第一次登录)（含强制改密、首次使用引导、登录失败锁定）
- [访问与维护](/deployment-operations/)
  - [从外面访问：HTTPS、反向代理与主屏幕图标](/deployment-operations/#从外面访问https反向代理与主屏幕图标)
  - [升级与回退](/deployment-operations/#升级与回退)
  - [备份与恢复](/deployment-operations/#备份与恢复)
  - [卸载](/deployment-operations/#卸载)

想先看看界面长什么样，可以打开在线体验版 `https://preview.nsim.cc`：它在浏览器里模拟后端，用的是演示数据，不连接任何真实模组。

## 开始之前

### 需要的硬件

- **4G/5G 模组**：nSIM 面向高通平台的移远（Quectel）模组，通过 USB 连到主机。各型号的把握程度不同：

  | 型号 | 现状 |
  | --- | --- |
  | EC20 | 已在真机上逐项验证（拨号、VoLTE、USB 声卡、eSIM 下载与切换、彩信等） |
  | EC25、EC21、EG25、EG21、EG9x、EM05 | 与 EC20 同系列，功能依据该系列的官方手册判断，未在真机上逐项验证 |
  | EG06、EM12、EM20 等 LTE-A 数据模组；RM500Q、RM520N 等 5G 模组 | 只依据公开规格书，没有真机验证；语音、VoLTE 在规格书里是可选项，取决于出货固件 |
  | EC200、EC600、EG800 等非高通平台模组 | 只能用 AT 控制，各项功能都未验证 |

  模组接上后，界面「设备」页会显示这台模组每项功能是「已验证」「规格书声明支持」还是「尚未验证」，以那里为准。

- **SIM 卡**：插在模组卡座里的实体卡，或模组里的 eSIM（eUICC，可以下载多个运营商 profile 的嵌入式卡）。
- **USB 连接**：模组直插主机或经 USB hub 连接都可以。多台模组时建议用有独立供电的 hub。
- **可选：USB 智能卡读卡器**。插在读卡器里的卡也能被 nSIM 管理（例如在读卡器上管理 eSIM）。读卡器的型号要求与用法见 [设备与 SIM 卡](/devices-and-sim/)。

### 需要的主机

- **操作系统：Linux。** nSIM 只在 Linux 上运行；Mac 上要借 OrbStack 的 Linux 虚拟机，见 [在 Mac 上试用](#在-mac-上试用orbstack)。
- **CPU 架构：** amd64（x86_64）、arm64（aarch64）、armv7（32 位 ARM）。armv7 版本里没有飞书通知渠道。
- **内核驱动：** 模组插上后，系统要能识别出它的串口和控制口。常见发行版自带这些驱动：`option`（AT 串口，出现为 `/dev/ttyUSB*`）、`qmi_wwan` 或 `cdc_mbim`（数据网卡与控制口，控制口出现为 `/dev/cdc-wdm*`）。插上模组后可以这样确认：

  ```bash
  ls /dev/ttyUSB* /dev/cdc-wdm*
  ip link | grep -E 'wwan|qmimux'
  ```

  看不到 `/dev/ttyUSB*` 时，nSIM 也认不到这台模组，先解决驱动问题。
- **端口：** 管理界面默认监听 TCP `7575`。之后你创建的代理实例、打开的 SIP 网关会各自占用端口，在各自的设置里决定。

## 用 Docker 安装

适合大多数人。下面这份 compose 是精简版，每个选项后面说明了为什么需要。

镜像地址：`<发布地址待定>`。镜像提供哪些 CPU 架构以发布页为准。

### 1. 准备目录

```bash
mkdir -p /opt/nsim && cd /opt/nsim
mkdir -p config data logs
```

### 2. 写配置文件

新建 `config/config.yaml`，最少写这几行（完整说明见 [配置文件](/deployment-first-run/#配置文件)）：

```yaml
server:
  port: 7575

web:
  username: admin
  password: 换成你自己的长口令

# Docker 里需要这一项，原因见下面 compose 的 /sys/devices 那一行
usb_recovery:
  sysfs_write_root: /hostsys
```

```bash
chmod 600 config/config.yaml
```

:::caution
口令一定要在第一次启动前就改掉。如果不写 `web` 段，账号是出厂的 `admin` / `admin`，从服务启动到你第一次登录之间，能访问这台机器的任何人都可以抢先登录并把口令设成他的。
:::

### 3. 写 docker-compose.yml

```yaml
services:
  nsim:
    image: <发布地址待定>
    container_name: nsim
    restart: unless-stopped
    network_mode: host
    device_cgroup_rules:
      - 'c 188:* rwm'   # ttyUSB：模组的 AT 串口
      - 'c 180:* rwm'   # cdc-wdm：模组的 QMI / MBIM 控制口
      - 'c 189:* rwm'   # USB 设备：读卡器
    volumes:
      - ./config:/app/config
      - ./data:/app/data
      - ./logs:/app/logs
      - /dev:/dev
      - /run/pcscd:/run/pcscd
      - /sys/devices:/hostsys/devices
    logging:
      driver: json-file
      options:
        max-size: "20m"
        max-file: "3"
    environment:
      - TZ=Asia/Shanghai          # 改成你所在的时区
      - NSIM_PCSC_MODE=auto
```

各项为什么要这样写：

| 选项 | 原因 |
| --- | --- |
| `network_mode: host` | 代理要把出站流量绑定到具体的模组网卡上，容器必须直接看到主机的网卡。用了 host 网络就**不能写 `ports:`**（写了也被忽略）；要换端口改配置文件里的 `server.port` |
| `device_cgroup_rules` | 容器默认不许打开模组的字符设备，文件看得见但打不开。放行这三类设备就够了，**不需要 `privileged: true`** |
| `/dev:/dev` | 必须是目录挂载，不能写成 `devices:` 列表。模组重启、切换 eSIM profile 之后会重新枚举，串口编号常常变化；只有挂载整个 `/dev`，容器才能看到之后新出现的节点。否则模组一重启就永久丢失，直到重启容器 |
| `./config`、`./data`、`./logs` | 配置、数据库和日志。**挂载的是目录，不要只挂单个 `config.yaml` 文件**：在界面里改密码、添加设备时，nSIM 会先写临时文件再替换配置文件，单文件挂载下这一步会失败 |
| `/run/pcscd` | 主机上已经跑着 PC/SC 服务（`pcscd`）时，让容器复用它来访问读卡器。没有读卡器可以留着，不影响 |
| `/sys/devices:/hostsys/devices` | 模组所在的 USB 端口卡死时，nSIM 会尝试把端口关掉再打开来自救，这需要写 sysfs。Docker 默认把 `/sys` 挂成只读，所以把它另挂一份，并在配置里写 `usb_recovery.sysfs_write_root: /hostsys` |
| `logging` | Docker 默认的日志驱动不轮转，容器输出会一直增长直到写满磁盘 |
| `TZ` | 日志与界面里时间的时区 |
| `NSIM_PCSC_MODE` | 读卡器驱动的选择：`auto`（默认，有主机 PC/SC 就用主机的，否则用镜像里自带的）、`system`（只用主机的）、`bundled`（只用镜像自带的）。详见 [设备与 SIM 卡](/devices-and-sim/) |

不要在 `environment` 里设 `HTTP_PROXY` / `HTTPS_PROXY`：它们会让 nSIM 自身的全部出站请求走同一个代理，与 nSIM 自己的出口选择冲突。

### 4. 启动并确认

```bash
docker compose up -d
docker compose logs -f          # 看启动日志，Ctrl+C 退出
curl -fsS http://127.0.0.1:7575/ready
```

- `/ready` 返回 200 表示已经就绪：数据库可用、启动流程走完、数据目录可写。返回 503 时，响应里的 `checks` 会写明哪一项没过。
- 镜像自带健康检查，`docker ps` 里会显示 `healthy` 或 `unhealthy`。启动后的 120 秒内不计失败，因为枚举模组、建立 VoWiFi 隧道需要时间。如果改了 `server.port`，镜像里的健康检查仍然访问 7575，会一直显示 `unhealthy`。
- Docker 不会因为 `unhealthy` 自动重启容器；`restart: unless-stopped` 只在进程退出时拉起。

然后用浏览器打开 `http://<主机地址>:7575`，继续看 [第一次登录](/deployment-first-run/#第一次登录)。

## 用单个二进制 + systemd 安装

不想用 Docker 时，直接运行二进制，交给 systemd 管理（开机自启、崩溃后自动拉起）。

二进制下载：`<发布地址待定>`。按主机的 CPU 架构选 `linux_amd64`、`linux_arm64` 或 `linux_armv7`。

### 1. 放置程序与目录

```bash
sudo install -d -m 0755 /opt/nsim
sudo install -d -m 0700 /opt/nsim/config /opt/nsim/data /opt/nsim/logs
sudo install -m 0755 nsim_<版本>_linux_amd64 /opt/nsim/nsim
```

### 2. 写配置

照 [Docker 那一步](#2-写配置文件) 写 `/opt/nsim/config/config.yaml`，但**不要**写 `usb_recovery.sysfs_write_root`（裸机直接写 `/sys`）。

```bash
sudo chmod 600 /opt/nsim/config/config.yaml
```

### 3. 安装 qmi-proxy

nSIM 用 libqmi 里的 `qmi-proxy` 让多个功能共用模组的控制口；管理 eSIM 时尤其需要。缺了它不会报错，只会悄悄降级，eSIM 相关操作可能失败。

```bash
sudo apt install libqmi-proxy libqmi-utils     # Debian / Ubuntu
ls -l /usr/libexec/qmi-proxy                   # 确认存在
```

如果发行版把它装在别的路径，在设备配置里写 `qmi_proxy_executable`（见 [配置文件](/deployment-first-run/#配置文件)）。

### 4. 安装 systemd 单元

新建 `/etc/systemd/system/nsim.service`：

```ini
[Unit]
Description=nSIM
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
WorkingDirectory=/opt/nsim
ExecStart=/opt/nsim/nsim -c /opt/nsim/config/config.yaml
User=root
Group=root
Restart=always
RestartSec=5
KillSignal=SIGTERM
TimeoutStopSec=20
KillMode=mixed
LimitNOFILE=65536
StandardOutput=journal
StandardError=journal
SyslogIdentifier=nsim
Environment=TZ=Asia/Shanghai

[Install]
WantedBy=multi-user.target
```

几个不能随手改的地方：

- `WorkingDirectory`：数据库固定在工作目录下的 `data/nsim.db`，日志在 `logs/`。换了工作目录就等于换了一个空数据库。
- `User=root`：按网卡绑定代理出站、配置模组网卡、写 sysfs 都需要 root 权限。
- `TimeoutStopSec=20` 不要调小，`KillMode=mixed` 不要改：nSIM 退出时要先通知每台模组释放占用的资源（最长约 12 秒），被提前强杀的话，模组上会残留无法释放的连接，次数多了只能重启模组。
- `LimitNOFILE=65536`：多张卡同时跑代理时，默认的 1024 个文件句柄不够。
- `TZ` 改成你所在的时区。

启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now nsim
curl -fsS http://127.0.0.1:7575/ready
systemctl status nsim
```

### 命令行参数

| 参数 | 作用 |
| --- | --- |
| `-c <路径>` | 配置文件路径，默认 `config/config.yaml`（相对于工作目录） |
| `-backend-only` | 只提供 API，不提供网页界面 |

只想临时试跑时，可以在部署目录里直接运行 `./nsim -c config/config.yaml`。但不要用 `nohup` / `setsid` 这类方式长期运行：主机重启或进程崩溃后没有人把它拉起来。

### 日志

| 位置 | 内容 | 轮转 |
| --- | --- | --- |
| `journalctl -u nsim` | 程序的标准输出 | 由 journald 自己的容量上限管理 |
| `/opt/nsim/logs/app.log`（指向当天的 `app-YYYY-MM-DD.log`） | 应用日志 | nSIM 自己按天轮转，默认保留 30 天（`log.max_age_days`） |

两份内容相同。只想留一份时，在配置里写 `log.stdout: false`。如果你坚持把标准输出重定向到一个文件，那个文件没有人轮转，需要自己配 logrotate（用 `copytruncate` 方式，且重定向要用 `>>`），或者干脆写 `log.stdout: false`。不要让 logrotate 去处理 `logs/app-*.log`，它们由 nSIM 自己轮转。

### 读卡器

符合条件的 USB CCID 读卡器 nSIM 可以直接访问；其他型号需要主机上的 `pcscd`（例如 Debian / Ubuntu 的 `pcscd` 与 `libccid` 包）。具体怎么判断、怎么选见 [设备与 SIM 卡](/devices-and-sim/)。

## 在 Mac 上试用（OrbStack）

模组插在 Mac 上时，可以用 [OrbStack](https://orbstack.dev) 把模组透传进它的 Linux 虚拟机，再用 Docker 方式运行 nSIM。适合试用和开发，长期运行仍建议用 Linux 主机。

前提与限制：

- 需要 **OrbStack 2.2.3 或更新版本**，高通模组的 USB 透传从这一版开始可用。目前只在 OrbStack 上验证过，其他 Mac 上的 Docker 方案没有试过。
- AT 串口、QMI、MBIM、模组网卡、eSIM、热插拔在 OrbStack 上都工作正常。
- 透传有一个已知问题：模组重启后（切换 eSIM profile、修改模组设置之后都会重启），OrbStack 仍显示设备已连接，实际上 Linux 里的设备已经消失。nSIM 能自己修复这件事（把设备断开再重新透传），前提是容器里挂载了 `/opt/orbstack-guest`，见下面第 3 步。
- 用模组自身拨打的「原生通话」需要模组提供 USB 声卡；在 OrbStack 上能否出现声卡尚未验证。走 VoWiFi 的通话不受影响。

步骤：

1. 安装 OrbStack 并启动。
2. 把模组透传进虚拟机：

   ```bash
   orb usb list                 # 找到模组，厂商 ID 是 2c7c（移远）或 05c6（高通）
   orb usb attach <设备 ID>      # 每台模组执行一次
   ```

3. 照 [用 Docker 安装](#用-docker-安装) 准备目录、配置和 `docker-compose.yml`，并在 `volumes` 里**多加一行**：

   ```yaml
         - /opt/orbstack-guest:/opt/orbstack-guest:ro
   ```

   这一行只用于 OrbStack，Linux 主机上不要加。

4. `docker compose up -d`，然后在 Mac 的浏览器里打开 `http://127.0.0.1:7575`。OrbStack 会把虚拟机的端口映射到 Mac 本机，不需要额外设置。用 `127.0.0.1` 访问时浏览器认为这是安全环境，网页通话可以直接用麦克风。

