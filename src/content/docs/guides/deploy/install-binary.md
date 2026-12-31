---
title: 用二进制文件安装
description: 不用 Docker，直接在 Linux 主机上运行 nSIM 程序，并交给 systemd 管理。
sidebar:
  order: 2
---

直接在 Linux 上运行 nSIM，用 systemd 托管，适合需要切换 QMI 接口模式或配置 QMAP 多路数据的模组。选部署方式前先看[各部署方式功能总对照表](/reference/platform-support/#各部署方式功能总对照表)。Windows 用户见[在 Windows 上安装](/guides/deploy/install-windows/)，macOS 用户见[在 macOS 上安装与运行](/guides/deploy/try-on-mac/)。

## 开始之前

- 一台使用 systemd 的 Linux 主机，可用内存建议 512 MiB 及以上，支持的 CPU 架构见[支持的模组与主机](/reference/supported-modems/)。
- `/opt/nsim/data` 位于本地 POSIX 文件系统（如 ext4、xfs、btrfs），支持 `0600` 文件权限位；不支持 NFS、SMB 或 exFAT。
- 只用读卡器可跳过。停用 `ModemManager` 可能中断主机通过其他模组建立的网络连接。若有依赖，请用 udev 规则只排除交给 nSIM 的模组。确认没有其他设备依赖它后才执行以下命令。

  ```bash
  systemctl disable --now ModemManager
  ```

  如果提示服务不存在，说明系统原本没装 `ModemManager`，跳过即可。
- 可以先安装再接硬件。接好后用 `/opt/nsim/nsim probe` 检查模组或读卡器。
- 从 [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) 下载对应主机架构的程序文件和 `SHA256SUMS`（文件名形如 `nsim_<版本>_linux_amd64`）。

以下命令需要 root 权限，普通用户可先执行 `sudo -i` 切换，或在每条命令前加 `sudo`。

## 校验并放置程序和目录

把程序和同版 `SHA256SUMS` 放在同一目录，在该目录下把 `bin` 换成对应版本和架构的实际文件名。下面的命令只会安装校验通过的目标文件。已有安装请改走[升级流程](/guides/deploy/upgrade/)，避免覆盖现有程序。

```bash
bin='nsim_实际版本_linux_amd64' && test -f "$bin" &&
awk -v f="$bin" '$2 == f || $2 == "*" f {print}' SHA256SUMS | sha256sum -c - &&
install -d -m 0755 /opt/nsim &&
install -d -m 0700 /opt/nsim/config /opt/nsim/data /opt/nsim/logs &&
install -m 0755 "$bin" /opt/nsim/nsim
```

## 写配置文件

新建 `/opt/nsim/config/config.yaml` 并收紧权限：

```yaml
server:
  port: 6746
```

```bash
chmod 600 /opt/nsim/config/config.yaml
```

密码不用手写，启动后第一次打开网页时会引导你创建管理员账号，并自动把密码哈希写回这个文件。如果主机处在多人共用的网络里，或需要无人值守自动化部署，也可以在首次启动前直接写入 `web.username` 和 `web.password`（见[配置文件](/reference/config-file/#web)）。其余配置项均有默认值，需要时再查[配置文件](/reference/config-file/)。

## 安装 qmi-proxy

使用 QMI 模组时推荐安装 `qmi-proxy`，让多个功能共用模组的 QMI 控制口。如果只用纯 AT 模组或 USB 读卡器，可以跳过这一步。自动模式下若没有可用的代理程序，可尝试独占控制口直连，eSIM 功能可能受限。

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
| `TimeoutStopSec=20`、`KillMode=mixed` | systemd 最多等 20 秒，给程序约 12 秒的收尾工作留出余量。 |
| `LimitNOFILE=65536` | 多张卡同时跑代理时，系统默认的 1024 文件句柄数不够用。 |

`TZ` 是示例额外设置的时区，可按主机所在地调整。部分请求不读取环境代理，不能靠 `HTTP_PROXY` 或 `HTTPS_PROXY` 设置按卡出口。

## 启动并访问

```bash
systemctl daemon-reload
systemctl enable --now nsim
```

等待 10–30 秒后，在浏览器里打开 `http://<主机 IP>:6746`（例如 `http://192.168.1.10:6746`），即可进入首次使用引导。如果预先配置了密码，看到的会是登录页。

如果页面打不开，可以按下面几条排查：

- 运行 `systemctl status nsim`，确认服务处于 `active (running)`。
- 用 `journalctl -u nsim -f` 查看实时日志（同样的内容也会按天写入 `/opt/nsim/logs/app.log`）。
- 在主机上执行 `curl -fsS http://127.0.0.1:6746/ready`，返回 `"status":"ok"` 表示已就绪（刚启动几十秒内返回 503 属正常过程）。维护时也可能返回 HTTP 200，请看 `status`。
- 想确认主机有没有正确识别模组或读卡器，可以运行 `/opt/nsim/nsim probe`（只读检测硬件，输出已自动隐藏号码、卡号等隐私信息，分享前请再核对）。

使用 USB 读卡器时，标准 CCID 读卡器由 nSIM 直接访问；需要 PC/SC 驱动的型号在宿主机安装 `pcscd` 和 `libccid` 即可，见[用 USB 读卡器管理卡](/guides/devices/card-reader/)。

用 systemd 托管且通过环境检查后，可在「设置 › 关于 › 软件更新」启用空闲自动安装。直接从终端启动时不会空闲自动安装，能否在网页手动安装取决于目录权限和运行环境。详见[升级与回退](/guides/deploy/upgrade/)。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [从插上模组到收发第一条短信](/start/first-sms/)
- [放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)，以便在浏览器里打电话、收推送、扫码添加 eSIM
