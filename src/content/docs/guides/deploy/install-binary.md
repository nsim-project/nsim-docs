---
title: 用二进制文件安装
description: 不用 Docker，直接在 Linux 主机上运行 nSIM 程序，并交给 systemd 管理。
sidebar:
  order: 2
---

不想用 Docker 时，可以直接在 Linux 主机上运行 nSIM 二进制文件，并用 systemd 负责开机自启与异常重启。

## 开始之前

- 一台使用 systemd 的 Linux 主机，可用内存建议 512 MiB 及以上，支持的 CPU 架构见[支持的模组与主机](/reference/supported-modems/)。
- `/opt/nsim/data` 位于本地 POSIX 文件系统（如 ext4、xfs、btrfs），支持 `0600` 文件权限位；不支持 NFS、SMB 或 exFAT。
- 停用宿主机上的 `ModemManager`，避免它抢占模组串口与控制口：

  ```bash
  systemctl disable --now ModemManager
  ```

  如果提示服务不存在，说明系统原本没装 `ModemManager`，跳过即可。
- 至少一台模组或 USB 读卡器已经接到主机。插好模组后可用 `ls /dev/ttyUSB* /dev/ttyACM* /dev/cdc-wdm* 2>/dev/null` 确认设备节点存在。
- 从 [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) 下载对应主机架构的程序文件和 `SHA256SUMS`（文件名形如 `nsim_<版本>_linux_amd64`）。

以下命令需要 root 权限，普通用户可先执行 `sudo -i` 切换，或在每条命令前加 `sudo`。

## 校验并放置程序和目录

把程序和校验文件放在同一目录。把下面的 `<版本>` 和架构换成发布页的实际值，先单独运行第一条命令。确认**目标程序那一行**校验通过后再继续，缺少文件时 `--ignore-missing` 会跳过那一项。

```bash
sha256sum -c --ignore-missing SHA256SUMS
install -d -m 0755 /opt/nsim
install -d -m 0700 /opt/nsim/config /opt/nsim/data /opt/nsim/logs
install -m 0755 'nsim_<版本>_linux_amd64' /opt/nsim/nsim
```

## 写配置文件

新建 `/opt/nsim/config/config.yaml` 并收紧权限：

```yaml
server:
  port: 7575
```

```bash
chmod 600 /opt/nsim/config/config.yaml
```

密码不用手写，启动后第一次打开网页时会引导你创建管理员账号，并自动把加密后的密码写回这个文件。如果主机处在多人共用的网络里，或需要无人值守自动化部署，也可以在首次启动前直接写入 `web.username` 和 `web.password`（见[配置文件](/reference/config-file/#web)）。其余配置项均有默认值，需要时再查[配置文件](/reference/config-file/)。

## 安装 qmi-proxy

使用 QMI 模组或 eSIM 时推荐安装 `qmi-proxy`，让多个功能共用模组的 QMI 控制口；如果只用纯 AT 模组或 USB 读卡器，可以跳过这一步。未安装时，nSIM 会退回直连模式并在日志中告警，eSIM 通道可能不可用。

1. 在 Debian 或 Ubuntu 上安装（其他发行版请用对应包管理器安装 `libqmi`）：

   ```bash
   apt install libqmi-proxy libqmi-utils
   ```

2. 确认可执行文件位于默认路径：

   ```bash
   ls -l /usr/libexec/qmi-proxy
   ```

   如果发行版把它装在了别的路径，可以在设备配置里通过 `qmi_proxy_executable` 指定（见[配置文件](/reference/config-file/#devices)）。

## 安装 systemd 服务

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

其中几项关键配置建议保持原样：

| 设置 | 原因 |
| --- | --- |
| `WorkingDirectory` | 数据库固定保存在工作目录下的 `data/nsim.db`，主密钥在 `data/secrets/master.key`，日志在 `logs/`；换工作目录等于换了一个空数据库。 |
| `User=root` | 代理绑定模组网卡、配置网卡路由、重置 USB 端口及直连 USB 读卡器都需要 root 权限。 |
| `TimeoutStopSec=20`、`KillMode=mixed` | 退出时 nSIM 需要给每台模组释放连接（最长约 12 秒）；被提前强杀会导致模组残留未释放连接，积多后只能重启模组。 |
| `LimitNOFILE=65536` | 多张卡同时跑代理时，系统默认的 1024 文件句柄数不够用。 |

`TZ` 请改成你所在的时区。不要在服务里加 `HTTP_PROXY` 或 `HTTPS_PROXY`，否则会把 nSIM 按卡选路的出站请求统一劫持到同一个代理。

## 启动并访问

```bash
systemctl daemon-reload
systemctl enable --now nsim
```

等待 10–30 秒后，在浏览器里打开 `http://<主机 IP>:7575`（例如 `http://192.168.1.10:7575`），即可进入首次使用引导。如果预先配置了密码，看到的会是登录页。

如果页面打不开，可以按下面几条排查：

- 运行 `systemctl status nsim`，确认服务处于 `active (running)`。
- 用 `journalctl -u nsim -f` 查看实时日志（同样的内容也会按天写入 `/opt/nsim/logs/app.log`）。
- 在主机上执行 `curl -fsS http://127.0.0.1:7575/ready`，返回 `"status":"ok"` 表示已就绪（刚启动几十秒内返回 503 属正常过程）。
- 想确认主机有没有正确识别模组或读卡器，可以运行 `/opt/nsim/nsim probe`（只读检测硬件，输出已自动隐藏号码、卡号等隐私信息，方便直接贴出来求助）。

使用 USB 读卡器时，标准 CCID 读卡器由 nSIM 直接访问；需要 PC/SC 驱动的型号在宿主机安装 `pcscd` 和 `libccid` 即可，见[用 USB 读卡器管理卡](/guides/devices/card-reader/)。

后续请按[手动升级](/guides/deploy/upgrade/#手动升级)替换程序。应用内更新需要程序目录可写、可执行，还需要内置两层验签公钥。当前正式版未配置这两组公钥，无法在线检查或安装。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [从插上模组到收发第一条短信](/start/first-sms/)
- [放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)，以便在浏览器里打电话、收推送、扫码添加 eSIM
