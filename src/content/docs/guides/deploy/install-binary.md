---
title: 用二进制文件安装
description: 不用 Docker，直接在 Linux 主机上运行 nSIM 程序，并交给 systemd 管理。
sidebar:
  order: 2
---

不想用 Docker 时，按这一页把 nSIM 程序直接装到 Linux 主机上。systemd 负责开机自启，以及崩溃后重新拉起。

## 开始之前

- 一台使用 systemd 的 Linux 主机，可用内存建议 512 MiB 及以上，CPU 架构见[支持的模组与主机](/reference/supported-modems/)。
- `/opt/nsim/data` 位于本地 POSIX 文件系统（如 ext4、xfs、btrfs），支持 `0600` 文件权限位；不支持 NFS、SMB 或 exFAT。
- 主机已停用 `ModemManager`，避免它抢占模组串口与控制口：

  ```bash
  systemctl disable --now ModemManager
  ```

- 至少一台模组或 USB 读卡器已经接到主机。模组可执行 `ls /dev/ttyUSB* /dev/ttyACM* /dev/cdc-wdm* 2>/dev/null` 确认设备节点存在。
- 从 [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) 下载与主机架构对应的程序和校验文件 `SHA256SUMS`，文件名形如 `nsim_<版本>_linux_amd64`。

下面的命令都以 root 身份执行。

## 校验并放置程序和目录

```bash
sha256sum -c --ignore-missing SHA256SUMS
install -d -m 0755 /opt/nsim
install -d -m 0700 /opt/nsim/config /opt/nsim/data /opt/nsim/logs
install -m 0755 nsim_<版本>_linux_amd64 /opt/nsim/nsim
```

可选：启动服务前，可以先跑一次只读零隐私硬件探测，确认驱动与控制面形态：

```bash
/opt/nsim/nsim probe
```

## 写配置文件

新建 `/opt/nsim/config/config.yaml`：

```yaml
server:
  port: 7575
```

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
chmod 600 /opt/nsim/config/config.yaml
```

其余配置项都有默认值，见[配置文件](/reference/config-file/)。

## 安装 qmi-proxy

nSIM 借 libqmi 里的 `qmi-proxy`，让多个功能共用模组的 QMI 控制口。管理 eSIM 时尤其需要它。缺了它时，nSIM 会退回直连并在日志里告警，eSIM 通道可能不可用。

1. 在 Debian 或 Ubuntu 上安装：

   ```bash
   apt install libqmi-proxy libqmi-utils
   ```

2. 确认程序在默认位置：

   ```bash
   ls -l /usr/libexec/qmi-proxy
   ```

   发行版把它装在别处时，在设备配置里写 `qmi_proxy_executable`，见[配置文件](/reference/config-file/#devices)。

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

这几行不要随手改：

| 设置 | 为什么 |
| --- | --- |
| `WorkingDirectory` | 数据库固定在工作目录下的 `data/nsim.db`，主密钥在 `data/secrets/master.key`，日志在 `logs/`。换了工作目录，就等于换了一个空数据库。 |
| `User=root` | 把代理绑到模组网卡、配置模组网卡、重置 USB 端口与直连 USB 读卡器都需要 root。 |
| `TimeoutStopSec=20`、`KillMode=mixed` | nSIM 退出时要先让每台模组释放连接，最长约 12 秒。被提前强行结束，模组上会留下释放不掉的连接，积多了只能重启模组。 |
| `LimitNOFILE=65536` | 多张卡同时跑代理时，默认的 1024 个文件句柄不够用。 |

`TZ` 改成你所在的时区。不要加 `HTTP_PROXY` 或 `HTTPS_PROXY` 环境变量：它们会把 nSIM 的出站请求统一劫持到同一个代理。

## 启动

```bash
systemctl daemon-reload
systemctl enable --now nsim
```

## 完成后

1. 在主机上执行：

   ```bash
   curl -fsS http://127.0.0.1:7575/ready
   ```

   返回 `"status":"ok"` 就是已就绪。启动后的一两分钟里返回 503 是正常的，稍等再试。
2. 执行 `systemctl status nsim`，状态应为 `active (running)`。
3. 在另一台电脑的浏览器里打开 `http://<主机地址>:7575`，能看到首次使用引导。预先写了口令的，看到的是登录页。

程序输出用 `journalctl -u nsim -f` 查看；同样的内容也按天写进 `/opt/nsim/logs/app.log`。没写口令时，日志会提示尽快打开网页完成首次设置。

要用 USB 读卡器管理卡的，符合标准的 CCID 读卡器由 nSIM 直接访问；需要 PC/SC 驱动的型号在宿主机安装 `pcscd` 和 `libccid`，见[用 USB 读卡器管理卡](/guides/devices/card-reader/)。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [从插上模组到收发第一条短信](/start/first-sms/)
- [放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)，以便在浏览器里打电话、收推送、扫码添加 eSIM
