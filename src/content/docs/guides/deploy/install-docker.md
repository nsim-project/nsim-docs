---
title: 用 Docker 安装
description: 在 Linux 主机上用 Docker Compose 运行 nSIM，并确认服务已经就绪。
sidebar:
  order: 1
---

这一页带你在一台 Linux 主机上用 Docker Compose 跑起 nSIM。大多数人选这种方式；不想用 Docker 的，看[用二进制文件安装](/guides/deploy/install-binary/)。

## 开始之前

- 一台 Linux 主机，可用内存建议 512 MiB 及以上，CPU 架构见[支持的模组与主机](/reference/supported-modems/)。
- 主机上装好了 Docker 和 Compose 插件，能运行 `docker compose`。
- 主机已停用 `ModemManager`（否则它会抢占模组串口和控制口）：

  ```bash
  systemctl disable --now ModemManager
  ```

  主机上另有模组需要 `ModemManager` 管理时，改用 udev 规则只排除给 nSIM 用的模组。
- 至少一台模组或 USB 读卡器已经接到主机。模组执行下面的命令，应能列出设备节点：

  ```bash
  ls /dev/ttyUSB* /dev/ttyACM* /dev/cdc-wdm* 2>/dev/null
  ```

  一个都没有时，nSIM 也认不到模组，先看[模组不出现或不识卡](/troubleshooting/modems-and-sim/)。
- 镜像地址：`ghcr.io/nsim-project/nsim:latest`（生产环境建议改为具体版本标签）。

下面的命令都以 root 身份执行。

## 准备目录

```bash
mkdir -p /opt/nsim/config /opt/nsim/data /opt/nsim/logs
cd /opt/nsim
```

之后的文件都放在 `/opt/nsim` 下。`/opt/nsim/data` 必须位于本地磁盘（如 ext4、xfs、btrfs），支持 POSIX 文件权限位；不要放在 NFS、SMB 或 exFAT 上。

## 写 compose 文件

新建 `/opt/nsim/docker-compose.yml`，内容如下：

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

每一项为什么这样写：

| 选项 | 为什么 |
| --- | --- |
| `network_mode: host` | 代理要把流量绑到具体的模组网卡上，容器必须直接看到主机网卡。不写 `ports:`，写了也不生效。 |
| `cap_add: [NET_ADMIN]` | 给模组网卡配置 IP、路由与 MTU，以及接收内核 USB 热插拔事件都需要这项权限，不需要 `privileged: true`。 |
| `device_cgroup_rules` | 容器默认打不开模组、声卡和读卡器的设备节点。放行这五类就够了，不需要 `privileged: true`。 |
| `/dev:/dev` | 模组重启后设备节点常换编号。只有挂载整个 `/dev`，容器才看得到新节点。不要改成 `devices:` 列表。 |
| `./config`、`./data`、`./logs` | 配置、数据库、主密钥与日志。`./data` 必须挂载整个目录，不能只挂 `nsim.db`：目录里还存着库内凭据的主密钥 `data/secrets/master.key`。`./config` 不能加 `:ro`，创建管理员和改口令都要写这个文件。 |
| `/run/pcscd` | 主机运行着 PC/SC 服务时复用它；没有也不影响，镜像自带读卡器驱动。 |
| `/sys/devices:/hostsys/devices` | 模组所在的 USB 端口卡死时，nSIM 会重置该端口自愈。容器里的 `/sys` 默认只读，所以另挂一份可写的。 |
| `logging` | Docker 默认不轮转容器日志，会一直增长到磁盘写满。 |
| `TZ`、`NSIM_PCSC_MODE` | `TZ` 是日志时区；`NSIM_PCSC_MODE=auto` 在有宿主 PC/SC 时复用它，否则按需启动镜像自带的驱动。 |

:::caution
必须挂载整个 `/app/data` 目录到本地磁盘，不要只挂 `nsim.db` 单个文件，也不要放到 NFS 或 SMB 上。主密钥 `data/secrets/master.key` 留在容器层里时，重建容器就会丢失，已加密的身份验证器密钥、通知渠道与代理凭据将全部无法读取。
:::

不要在 `environment` 里加 `HTTP_PROXY` 或 `HTTPS_PROXY`。nSIM 会按卡和用途自己选路，这两个变量会把它的出站请求统一劫持到同一个代理。

:::note
容器内的 `/sys` 默认只读。如果使用 QMI 模组并需要由 nSIM 动态切换 `raw_ip` 或启用 QMAP 主机侧 VoLTE，改用[用二进制文件安装](/guides/deploy/install-binary/)，或在确认安全边界后放开可写 `/sys`。
:::

## 写配置文件

新建 `/opt/nsim/config/config.yaml`，写入下面几行：

```yaml
server:
  port: 7575

usb_recovery:
  sysfs_write_root: /hostsys
```

| 键 | 作用 |
| --- | --- |
| `server.port` | 管理界面的端口。和别的服务不冲突就保持 7575。改了它，镜像的健康检查会跟着用新端口；下文命令和网址里的 `7575` 换成你的端口。 |
| `usb_recovery.sysfs_write_root` | 让 nSIM 通过 compose 里另挂的 `/hostsys` 重置 USB 端口。 |

这里没写管理界面的口令。第一次打开网页时，nSIM 会让你在引导里创建管理员，并把口令写回这个文件。

:::caution
装好到建好管理员之间，谁能访问这台主机的端口，谁就能抢先创建管理员。不想留这段空当，就在第一次启动前写好口令：

```yaml
web:
  username: admin
  password: 换成你自己的长口令
```

口令可以写明文，在界面里改过后会变成加密后的哈希。写了口令，网页里就没有创建管理员这一步。
:::

文件之后会存放口令，把权限收紧：

```bash
chmod 600 config/config.yaml
```

其余配置项都有默认值，需要时再查[配置文件](/reference/config-file/)。

## 启动

```bash
docker compose up -d
docker compose logs -f
```

日志持续输出、容器没有反复重启，就说明在正常启动。按 Ctrl+C 退出日志，容器会继续运行。

没写口令时，日志会提示尽快打开网页完成首次设置。

## 完成后

1. 在主机上执行：

   ```bash
   curl -fsS http://127.0.0.1:7575/ready
   ```

   返回 `"status":"ok"` 就是已就绪。启动后的一两分钟里会返回 503，`checks` 里的 `startup` 是 `in_progress`，稍等再试。
2. 执行 `docker ps`。就绪后不到一分钟，`nsim` 一行的状态会变成 `healthy`。
3. 在另一台电脑的浏览器里打开 `http://<主机地址>:7575`，能看到首次使用引导。预先写了口令的，看到的是登录页。

想在接管前确认容器看到的模组与读卡器能力，可以运行内置的零隐私探测命令：

```bash
docker exec nsim /app/nsim probe
```

`/ready` 一直不返回 `ok`，或别的电脑打不开管理界面，看[打不开界面或登录不了](/troubleshooting/login-and-access/)。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [从插上模组到收发第一条短信](/start/first-sms/)
- [放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)，以便在浏览器里打电话、收推送、扫码添加 eSIM
