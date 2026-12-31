---
title: 用 Docker 安装
description: 在 Linux 主机或 NAS 上用 Docker Compose 运行 nSIM，并打开管理界面完成初始化。
sidebar:
  order: 1
---

在 Linux 主机或 NAS 上用 Docker Compose 运行 nSIM 时，升级和回退都靠[更换镜像](/guides/deploy/upgrade/)，不支持应用内安装更新和回退。选部署方式前先看[各部署方式功能总对照表](/reference/platform-support/#各部署方式功能总对照表)。Windows 上优先用[原生程序](/guides/deploy/install-windows/)，Mac 见[在 macOS 上安装与运行](/guides/deploy/try-on-mac/)。

Docker 默认只读的 `/sys` 会影响已绑定内核驱动模组的 QMAP 配置与 QMI 接口模式切换（`auto` 模式下不会因 `/sys` 只读自动切到用户态 USB），需要成熟内核驱动路径时优先[直接安装 Linux 版](/guides/deploy/install-binary/)。如果宿主机（如部分 NAS）缺少 `qmi_wwan` 内核驱动、模组处于未绑定驱动状态，默认 `usb.transport_mode: auto` 现可通过用户态 USB 接入受支持模组（实验性），详见[平台支持与功能限制](/reference/platform-support/)与[配置文件](/reference/config-file/#usb)。

## 开始之前

- 一台 Linux 主机，可用内存建议 512 MiB 及以上，支持的 CPU 架构见[支持的模组与主机](/reference/supported-modems/)。
- 已安装 Docker 与 Compose 插件（支持 `docker compose` 命令）。
- 只用读卡器可跳过。停用 `ModemManager` 可能中断主机通过其他模组建立的网络连接。若有依赖，请用 udev 规则只排除交给 nSIM 的模组。确认没有其他设备依赖它后才执行以下命令。

  ```bash
  systemctl disable --now ModemManager
  ```

  服务不存在时可跳过。
- 可以先装后插。蜂窝模组接好后，可用下面的命令查看串口和控制口。

  ```bash
  ls /dev/ttyUSB* /dev/ttyACM* /dev/cdc-wdm* 2>/dev/null
  ```

  无输出时先看[模组排查](/troubleshooting/modems-and-sim/)。读卡器不用这份串口列表判断，启动后用下面的 `probe` 探测。

以下命令需要 root 权限，普通用户可先执行 `sudo -i` 切换，或在每条命令前加 `sudo`。

## 准备目录

数据目录要允许执行程序。启用 `noexec` 会让下载的 `sing-box` 和 `evs-codec` 无法启动。

```bash
mkdir -p /opt/nsim/config /opt/nsim/data /opt/nsim/logs
cd /opt/nsim
```

:::caution
`/opt/nsim/data` 必须位于本地磁盘（如 ext4、xfs、btrfs），不要放在 NFS、SMB 或 exFAT 上，并且必须把整个 `./data` 目录挂载到容器的 `/app/data`（不要只挂 `nsim.db` 单文件）。目录里除了数据库，还保存着用于加密身份验证器、通知渠道和代理凭据的主密钥 `data/secrets/master.key`；一旦丢失或权限位无法保留，已保存的凭据将全部无法读取。
:::

## 写 compose 文件

保留完整的 `/app/data` 挂载，数据库和 `secrets/master.key` 必须一起持久化。锁定版本时，镜像标签使用不带 `v` 的版本号。以后按[手动升级](/guides/deploy/upgrade/#手动升级)更换镜像。

新建 `/opt/nsim/docker-compose.yml`：

```yaml
services:
  nsim:
    image: ghcr.io/nsim-project/nsim:latest
    container_name: nsim
    restart: unless-stopped
    network_mode: host
    cap_add:
      - NET_ADMIN
    device_cgroup_rules:
      - 'c 188:* rwm'   # AT 串口，/dev/ttyUSB*
      - 'c 166:* rwm'   # ACM AT 串口，/dev/ttyACM*
      - 'c 180:* rwm'   # QMI / MBIM 控制口，/dev/cdc-wdm*
      - 'c 189:* rwm'   # USB 读卡器与 USB 复位，/dev/bus/usb/*
      - 'c 116:* rwm'   # USB 声卡（ALSA），/dev/snd/*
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
      - TZ=Asia/Shanghai
      - NSIM_PCSC_MODE=auto
    ulimits:
      nofile:
        soft: 65536
        hard: 65536
```

示例显式填写了镜像、时区和 PC/SC 模式的默认值。环境代理不能替代按卡出口，部分请求会忽略环境代理。详见[配置说明](#配置说明)。

## 写配置文件

新建 `/opt/nsim/config/config.yaml`：

```yaml
server:
  port: 6746

usb_recovery:
  sysfs_write_root: /hostsys
```

将配置文件权限收紧：

```bash
chmod 600 config/config.yaml
```

- `server.port` 是管理界面端口，和其他服务不冲突就保持 6746；改了端口后，容器内置的健康检查会自动跟随新端口。
- 将 `usb_recovery.sysfs_write_root` 设为 `/hostsys`，配合示例已有的挂载，供 USB 端口恢复和调整自动休眠使用。这不会开放 QMI 所需的 `/sys/class/net` 写权限。宿主机 udev 规则只能处理自动休眠。

密码不用手写，启动后第一次打开网页时会引导你创建管理员账号，并自动把密码哈希写回这个文件。如果主机处在多人共用的网络里，或需要无人值守自动化部署，也可以在首次启动前直接写入 `web.username` 和 `web.password`（见[配置文件](/reference/config-file/#web)）。其余配置项均有默认值，需要时再查[配置文件](/reference/config-file/)。

## 启动并访问

```bash
docker compose up -d
```

等待 10–30 秒后，在浏览器里打开 `http://<主机 IP>:6746`（例如 `http://192.168.1.10:6746`），即可进入首次使用引导。如果预先配置了密码，看到的会是登录页。

如果页面打不开，可以按下面几条排查：

- 看容器日志，确认没有报错或反复重启（按 Ctrl+C 退出查看，不影响容器继续运行）：

  ```bash
  docker compose logs -f
  ```

- 看健康状态：运行 `docker ps`，启动就绪后 `nsim` 的状态会变为 `healthy`。也可以在主机上执行 `curl -fsS http://127.0.0.1:6746/ready`，返回 `"status":"ok"` 表示服务已就绪（刚启动几十秒内返回 503 属正常启动过程）。维护状态也可能返回 HTTP 200，请核对 `status`。
- 想确认容器是否正确识别了模组或读卡器，可以运行只读硬件探测命令（输出已自动隐藏号码、卡号等隐私信息，分享前仍请核对）：

  ```bash
  docker exec nsim /app/nsim probe
  ```

仍有问题请看[打不开界面或登录不了](/troubleshooting/login-and-access/)。

## 配置说明

下面列出 `docker-compose.yml` 中各项配置的原因，日常使用保持默认即可：

| 选项 | 作用 |
| --- | --- |
| `network_mode: host` | 代理需要把流量绑定到具体的模组网卡上，容器必须直接看到宿主机网卡。此模式下 `ports:` 不生效，改端口请修改 `config.yaml` 中的 `server.port`。 |
| `cap_add: [NET_ADMIN]` | 用于给模组网卡配置 IP、路由与 MTU，以及监听内核 USB 热插拔事件，无需开启 `privileged: true`。 |
| `device_cgroup_rules` | 五条规则覆盖常见 USB 串口、控制口、读卡器和声卡。PCIe MHI 设备可能还需额外授权。 |
| `/dev:/dev` | 模组重启或热插拔后设备节点编号常会变化，挂载整个 `/dev` 才能让容器自动发现新节点，不要改成单个 `devices:` 列表。 |
| `./config`、`./data`、`./logs` | 分别保存配置、数据库与主密钥、运行日志。`./config` 不要加 `:ro`，创建管理员和修改密码都需要写回配置文件。 |
| `/run/pcscd` | 用于复用宿主机 PC/SC 服务。原生 USB CCID 与 PC/SC 可并存，后者可使用系统服务或镜像内置服务。 |
| `/sys/devices:/hostsys/devices` | 容器内默认 `/sys` 为只读，另挂一份可写路径供 USB 端口卡死自愈使用。 |
| `logging` | 限制容器标准输出日志体积，避免长期运行写满磁盘。 |
| `ulimits` | 将容器可打开的文件描述符上限提高到 `65536`，避免多卡或高并发代理连接触及默认的 `1024` 限制。 |
| `TZ`、`NSIM_PCSC_MODE` | `TZ` 默认 `Asia/Shanghai`。`NSIM_PCSC_MODE=auto` 在宿主机有 PC/SC 时复用它，否则按需启动内置驱动。 |

使用主机网络时，容器可能连到宿主机的 `qmi-proxy`。重启它可能中断其他模组的连接。若该进程卡住，请等空闲后在宿主机上重启它。

如果给容器配置了内存上限（cgroup 限额 ≥ 64 MiB），nSIM 启动会自动按上限的 75% 设定 Go 内存软上限（未设有限容器限额时按宿主机可用物理内存的 70% 设定；如已显式设置 `GOMEMLIMIT` 环境变量，则以你的设置为准），降低内存抖动触发容器被杀的风险。

如果 USB 读卡器空闲后失联，且容器不能更改设备的电源管理属性，可在宿主机检查[读卡器自动挂起](/troubleshooting/modems-and-sim/#usb-读卡器无响应或消失)。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [从插上模组到收发第一条短信](/start/first-sms/)
- [放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)，以便在浏览器里打电话、收推送、扫码添加 eSIM
