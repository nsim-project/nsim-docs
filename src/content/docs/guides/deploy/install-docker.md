---
title: 用 Docker 安装
description: 在 Linux 主机或 NAS 上用 Docker Compose 运行 nSIM，并打开管理界面完成初始化。
sidebar:
  order: 1
---

大多数人会在 Linux 主机或家用 NAS 上用 Docker Compose 运行 nSIM。不想用 Docker 的话，可以看[用二进制文件安装](/guides/deploy/install-binary/)；使用 Windows 电脑看[在 Windows 上安装](/guides/deploy/install-windows/)；模组插在 Mac 上则看[在 Mac 上试用](/guides/deploy/try-on-mac/)。

## 开始之前

- 一台 Linux 主机，可用内存建议 512 MiB 及以上，支持的 CPU 架构见[支持的模组与主机](/reference/supported-modems/)。
- 已安装 Docker 与 Compose 插件（支持 `docker compose` 命令）。
- 只用读卡器可以跳过。若主机靠其他模组联网，停用 `ModemManager` 可能使主机断网，请只为交给 nSIM 的模组配置忽略规则。确认没有其他设备依赖它后才执行以下命令。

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
```

示例显式填写了镜像、时区和 PC/SC 模式的默认值。环境代理不能替代按卡出口，部分请求会忽略环境代理。详见[配置说明](#配置说明)。

## 写配置文件

新建 `/opt/nsim/config/config.yaml`：

```yaml
server:
  port: 7575

usb_recovery:
  sysfs_write_root: /hostsys
```

将配置文件权限收紧：

```bash
chmod 600 config/config.yaml
```

- `server.port` 是管理界面端口，和其他服务不冲突就保持 7575；改了端口后，容器内置的健康检查会自动跟随新端口。
- `usb_recovery.sysfs_write_root` 让 nSIM 通过上面挂载的 `/hostsys` 在 USB 端口卡死时执行自愈。

密码不用手写，启动后第一次打开网页时会引导你创建管理员账号，并自动把密码哈希写回这个文件。如果主机处在多人共用的网络里，或需要无人值守自动化部署，也可以在首次启动前直接写入 `web.username` 和 `web.password`（见[配置文件](/reference/config-file/#web)）。其余配置项均有默认值，需要时再查[配置文件](/reference/config-file/)。

## 启动并访问

```bash
docker compose up -d
```

等待 10–30 秒后，在浏览器里打开 `http://<主机 IP>:7575`（例如 `http://192.168.1.10:7575`），即可进入首次使用引导。如果预先配置了密码，看到的会是登录页。

如果页面打不开，可以按下面几条排查：

- 看容器日志，确认没有报错或反复重启（按 Ctrl+C 退出查看，不影响容器继续运行）：

  ```bash
  docker compose logs -f
  ```

- 看健康状态：运行 `docker ps`，启动就绪后 `nsim` 的状态会变为 `healthy`。也可以在主机上执行 `curl -fsS http://127.0.0.1:7575/ready`，返回 `"status":"ok"` 表示服务已就绪（刚启动几十秒内返回 503 属正常启动过程）。维护状态也可能返回 HTTP 200，请核对 `status`。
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
| `device_cgroup_rules` | 仅放行模组串口、控制口、USB 读卡器与 USB 声卡这五类字符设备，同样无需 `privileged: true`。 |
| `/dev:/dev` | 模组重启或热插拔后设备节点编号常会变化，挂载整个 `/dev` 才能让容器自动发现新节点，不要改成单个 `devices:` 列表。 |
| `./config`、`./data`、`./logs` | 分别保存配置、数据库与主密钥、运行日志。`./config` 不要加 `:ro`，创建管理员和修改密码都需要写回配置文件。 |
| `/run/pcscd` | 用于复用宿主机 PC/SC 服务。原生 USB CCID 与 PC/SC 可并存，后者可使用系统服务或镜像内置服务。 |
| `/sys/devices:/hostsys/devices` | 容器内默认 `/sys` 为只读，另挂一份可写路径供 USB 端口卡死自愈使用。 |
| `logging` | 限制容器标准输出日志体积，避免长期运行写满磁盘。 |
| `TZ`、`NSIM_PCSC_MODE` | `TZ` 默认 `Asia/Shanghai`。`NSIM_PCSC_MODE=auto` 在宿主机有 PC/SC 时复用它，否则按需启动内置驱动。 |

如果 USB 读卡器空闲后失联，且容器不能更改设备的电源管理属性，可在宿主机检查[读卡器自动挂起](/troubleshooting/modems-and-sim/#usb-读卡器无响应或消失)。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [从插上模组到收发第一条短信](/start/first-sms/)
- [放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)，以便在浏览器里打电话、收推送、扫码添加 eSIM
