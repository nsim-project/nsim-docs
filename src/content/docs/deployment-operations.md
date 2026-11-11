---
title: 访问、升级与备份
---

本篇是「部署与上手」的第三篇。安装见 [安装](/deployment/)，配置文件与首次登录见 [配置与第一次登录](/deployment-first-run/)。

## 从外面访问：HTTPS、反向代理与主屏幕图标

:::caution
管理界面能读取全部短信、用你的卡发短信和打电话。**不要把 7575 端口直接暴露到公网。** 需要在外面访问时，优先用 VPN 组网（例如 Tailscale、WireGuard）连回家里的网络；必须经公网访问时，至少放在 HTTPS 反向代理后面，并开启二次认证。
:::

### 为什么需要 HTTPS

浏览器只在「安全环境」里开放以下能力。安全环境指 `https://` 地址，或者 `localhost` / `127.0.0.1`。用 `http://192.0.2.10:7575` 这类局域网地址访问时：

| 功能 | 普通 http 局域网地址 | https 或 localhost |
| --- | --- | --- |
| 管理界面、短信、设置等 | 可用 | 可用 |
| 网页通话（需要麦克风） | 不可用，会提示「浏览器需在 HTTPS 或 localhost 下才能访问麦克风」 | 可用 |
| 浏览器推送通知 | 不可用 | 可用 |

所以想在浏览器里打电话或收推送，就要给 nSIM 配一个 HTTPS 入口。

### 放在反向代理后面

以 nginx 为例（证书部分按你的实际情况写）：

```nginx
server {
    listen 443 ssl;
    server_name nsim.example.com;
    # ssl_certificate / ssl_certificate_key ...

    location / {
        proxy_pass http://127.0.0.1:7575;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_buffering off;          # 实时推送用长连接（SSE），不能缓冲
        proxy_read_timeout 1h;        # 长连接不要被代理超时掐断
        client_max_body_size 512m;    # 上传备份包恢复时需要
    }
}
```

注意事项：

- **必须挂在域名根路径上**（`https://nsim.example.com/`），不支持挂在子路径（如 `/nsim/`）下。
- 界面的实时更新（设备状态、来电、新短信、日志）都通过长连接推送。代理如果缓冲响应或过早断开连接，界面会表现为「不刷新」「来电不弹出」。
- 反向代理和 nSIM 在同一台机器上时，可以把 `server.port` 写成 `"127.0.0.1:7575"`，避免绕过代理直接访问。
- nSIM 不读取代理传来的 `X-Forwarded-For`。放在反向代理后面时，所有请求在 nSIM 看来都来自代理的地址：审计日志里记录的是代理地址，按来源地址的登录限制也会把所有访问者算作同一个来源。
- **网页通话的音频不经过反向代理。** 音频由浏览器直接连到 nSIM 主机的地址（主机的局域网地址或 VPN 地址），nSIM 不使用任何 STUN/TURN 中继。所以只有浏览器能直接连到主机（同一局域网，或经 VPN 组网）时网页通话才能接通；从公网经反向代理打开的页面可以管理短信和设备，但通话会没有声音或接不通。主机防火墙要允许这类 UDP 连接。

### 加到手机主屏幕

nSIM 的网页可以像 App 一样加到手机主屏幕。各平台能做到的不同：

| 平台 | 怎么加 | 能做到什么 |
| --- | --- | --- |
| iOS / iPadOS（Safari） | Safari 打开 nSIM → 分享 → 「添加到主屏幕」 | 独立窗口打开；iOS 16.4 起可以收浏览器推送（**只有从主屏幕图标打开时**才能订阅推送）；图标上显示未读短信数；iOS 18.4 起通话中屏幕不自动锁定 |
| Android（Chrome） | Chrome 菜单 → 「添加到主屏幕」或「安装应用」 | 推送通知可用，验证码短信的通知上有「复制验证码」按钮；图标上**没有**未读数角标 |
| 鸿蒙 NEXT（华为浏览器） | 浏览器菜单 → 「添加至桌面」 | 只是普通快捷方式：不是独立窗口，**收不到任何浏览器推送**。要在鸿蒙手机上收通知，请用 Telegram、飞书、QQ、PushPlus、邮件或 Webhook 等通知渠道 |

所有平台都做不到原生 App 那样的来电：没有全屏来电界面和持续响铃；iOS 上主屏幕应用锁屏或退到后台后，通话与麦克风会被系统挂起。

推送和麦克风都需要 HTTPS（见上文），所以要先配好 HTTPS 入口，再从 HTTPS 地址把网页加到主屏幕。

### 浏览器推送

前提：

1. 通过 HTTPS 地址（或 localhost）访问。
2. iOS 上必须从主屏幕图标打开；鸿蒙 NEXT 不支持。
3. 在「设置 › 通知 › 浏览器推送」里打开，并在浏览器弹出的权限请求里允许通知。

具体设置见 [设置](/settings/)。

## 升级与回退

nSIM 没有在线自动更新。升级就是换一个新的二进制或镜像，然后重启。

### 升级前

1. **备份**（见 [备份与恢复](#备份与恢复)）。这是回退的唯一可靠途径。
2. 在「设置 › 关于」里记下当前版本。

### 升级步骤

Docker：

```bash
cd /opt/nsim
# 把 docker-compose.yml 里的 image 改成新版本（或继续用 latest）
docker compose pull
docker compose up -d
```

二进制 + systemd：

```bash
sudo install -m 0755 nsim_<新版本>_linux_amd64 /opt/nsim/nsim.new
sudo mv -f /opt/nsim/nsim.new /opt/nsim/nsim     # 先放临时名再改名：正在运行的文件不能直接覆盖
sudo systemctl restart nsim
```

升级后确认：`curl -fsS http://127.0.0.1:7575/ready` 返回 200（或 `docker ps` 显示 `healthy`），「设置 › 关于」里是新版本。`/ready` 要等启动流程全部走完才会返回 200，这期间网页可能已经能打开，但代理等功能还没准备好。

重启期间服务会短暂中断，进行中的通话会断开，VoWiFi 注册之后自动重新建立。

### 数据库迁移与回退

- 新版本第一次启动时会自动升级数据库结构，不需要手动操作。
- 迁移只向前、不向后。旧版本不认识新版本加的结构，也不会撤销它们。**不要直接拿旧版本程序去跑已经被新版本升级过的数据库**，结果不可预期。
- 要回退到旧版本：先停掉 nSIM，用**升级前**的备份恢复数据库和配置，再换回旧版本程序启动。

## 备份与恢复

### 该备份什么

| 路径（相对部署目录） | 内容 | 重要性 |
| --- | --- | --- |
| `config/config.yaml` | 配置、登录口令 | 必须 |
| `data/nsim.db`（以及同目录的 `nsim.db-wal`、`nsim.db-shm`） | 全部数据：设备、卡策略、短信、通话记录、通知渠道、代理、自动化等 | 必须，唯一不可再生的东西 |
| `data/mms/` | 取回的彩信图片等附件 | 建议 |
| `data/vvm/` | 可视语音信箱 | 建议 |
| `data/recordings/` | 通话录音 | 按需 |
| `data/sing-box/`、`data/carrierconfig/`、`data/yellowpages/` | 代理内核、运营商参数、黄页目录的下载缓存 | 不需要，丢了会自动重新下载 |
| `logs/` | 日志 | 不需要 |

:::caution
备份文件里有登录口令、全部短信和二次认证密钥，拿到它就等于拿到整个账号。拷离这台机器时要加密。
:::

### 方式一：用 nSIM 自己的备份（推荐）

- **手动备份与恢复**：在「设置 › 数据与备份」里操作，可以设备份口令加密。步骤见 [设置](/settings/)。
- **定时自动备份**：在配置文件里打开：

  ```yaml
  backup:
    enabled: true
    interval_hours: 24
    keep: 7                          # 保留最近几份
    dir: /mnt/other-disk/nsim-backups  # 留空则放在 data/backups
    passphrase: "一个长口令"          # 非空即加密；口令丢了备份就打不开
  ```

  备份和数据库在同一块盘上时，防不住硬盘损坏。把 `dir` 指到另一块盘或网络存储，或定期把这个目录同步走。

这种备份包含：数据库的一致性快照、配置文件、彩信附件；设了口令时还包含可视语音信箱。**不包含**通话录音、SIP 网关的登记状态和各种下载缓存。

加密的备份包是标准的 [age](https://age-encryption.org) 格式，没有 nSIM 也能用 `age -d` 解开。

### 方式二：停机后整目录复制

想把录音等也一起备份，或者要整机迁移时：

```bash
sudo systemctl stop nsim          # Docker：docker compose stop
sudo tar czf nsim-full-backup.tar.gz -C /opt/nsim config data
sudo systemctl start nsim         # Docker：docker compose start
```

**必须先停掉 nSIM 再复制。** 运行中直接拷贝 `nsim.db`，数据库主文件和 `-wal` 文件不是同一时刻的状态，拷出来的库可能无法使用。

恢复时同样先停掉 nSIM，把 `config/` 和 `data/` 整个换回去（不要只换 `nsim.db` 而留下旧的 `nsim.db-wal` / `nsim.db-shm`），再启动。

:::caution
恢复备份会用备份时的状态覆盖当前的全部数据（包括卡策略），备份之后收到的短信、做过的修改都会丢失。恢复后 nSIM 会按备份里的卡策略重新控制每台模组。
:::

## 卸载

### 1. 停止并删除服务

Docker：

```bash
cd /opt/nsim
docker compose down
docker image rm <发布地址待定>     # 删除镜像
```

二进制 + systemd：

```bash
sudo systemctl disable --now nsim
sudo rm /etc/systemd/system/nsim.service
sudo systemctl daemon-reload
```

### 2. 删除数据

确认不再需要之后（建议先留一份备份）：

```bash
sudo rm -rf /opt/nsim
```

### 3. 模组与 SIM 卡上留下的设置

nSIM 运行期间会给模组写入几项推荐设置，它们保存在模组里，卸载 nSIM 不会还原：

- **开机即飞行**：模组每次开机射频默认关闭，由 nSIM 按卡策略再打开。卸载后模组开机会一直处于飞行模式。要在别的设备或软件里正常使用这台模组，先停掉 nSIM，用任意串口工具向模组的 AT 口发送 `AT+QCFG="airplane",0`，再重启模组。
- USB 声卡、SIM 热插拔检测：一般不影响其他用途。

另外，卡策略为「飞行」或「仅 VoWiFi」的卡，在部分模组上 nSIM 会把本地运营商写进卡里的禁止网络表，让它在本地搜不到网（这就是 `roaming_guard` 的作用）。卡策略改回允许驻网时，nSIM 会把这几格还原。如果打算把这样的卡拿去别的手机正常使用，最好在卸载前先在 nSIM 里把它的卡策略改成允许上网，等写回完成后再拔卡。

:::caution
把卡策略从飞行改成允许上网会打开射频，卡会立即尝试驻网；卡在国外的话会产生漫游。改之前确认这张卡在当地可以驻网。
:::

