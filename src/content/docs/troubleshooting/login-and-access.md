---
title: 打不开界面或登录不了
description: 浏览器打不开 nSIM、容器一直 unhealthy、主密钥或存储告警、登录被拒、账号被锁、忘了密码或丢了两步验证时的排查方法。
sidebar:
  order: 1
---

网页打不开、容器启动异常或登录遇到问题时，按下面的现象直接排查。下文命令都在运行 nSIM 的主机上执行，路径以 `/opt/nsim` 为例。

## 浏览器打不开管理界面

按排查成本从低到高检查：

- **服务还没起来，或正在启动初始化**：在主机上看最后几行日志：

  ```bash
  docker compose logs --tail 50         # 二进制部署：journalctl -u nsim -n 50
  ```

  刚启动时要枚举模组并建立 VoWiFi 连接，模组多时需要 1–2 分钟，日志里没有报错就稍等再刷新；如果看到明显报错，按报错内容继续往下对照。
- **主机本机能开，局域网其他设备打不开**：先在主机上执行 `curl -fsS http://127.0.0.1:7575/ready` 验证服务正常。如果本机返回 `ok`，再依次检查：
  1. 主机防火墙是否放行了管理界面端口（默认 TCP `7575`）。
  2. `config/config.yaml` 里的 `server.port` 是否写成了 `"127.0.0.1:7575"`。只监听回环地址时，其他设备必须经反向代理访问，见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)。
- **改过端口，但新端口连不上**：Docker 部署使用的是 host 网络，端口只认 `config/config.yaml` 里的 `server.port`，在 `docker-compose.yml` 里写的 `ports:` 不会生效。改完配置后重启容器，再用新端口访问。

## 登录后页面空白或反复加载

先看主机是否已就绪，再确认浏览器能联网。若某个页面资源返回 404，恢复连接后刷新页面，仍失败再清反向代理里的旧静态缓存。离线时不要连续刷新。

## 启动慢或容器一直显示 unhealthy

Docker 镜像自带健康检查，会读取容器里的 `/app/config/config.yaml`，按其中的 `server.port` 定期探测 `/ready`（Docker 不会因为 `unhealthy` 自动重启容器）。

- **就绪检查还在等待**。看 `/ready` 或 `/api/ready` 的正文。启动时 HTTP 503 和 `not_ready` 表示尚未就绪，交接时 HTTP 200 和 `maintenance` 仍在维护。等 `status` 为 `ok` 再操作。其他请求返回 503 时按 `Retry-After` 等待。
- **还在初始化或整理数据库**：启动前 2 分钟内健康检查失败不会计数；如果接了多台模组、或刚升级完正在整理数据库，启动会比平时慢一些，先看 `docker compose logs --tail 50`，确认没有报错就稍等恢复。
- **磁盘空间满、数据目录不可写或降级打开了新版本数据库**：查看 `docker compose logs --tail 100` 里的具体报错，检查宿主机磁盘剩余空间和 `data/` 目录权限。如果是回退到了旧版本打不开新库，需要用升级前的备份恢复，见[升级与回退](/guides/deploy/upgrade/)。
- **配置文件没有挂进容器**：运行 `docker inspect --format '{{json .State.Health}}' nsim`，在 `Log` 里查看最近几次健康检查的失败输出。如果提示读不到 `/app/config/config.yaml`，按[用 Docker 安装](/guides/deploy/install-docker/)核对 `./config:/app/config` 挂载后重建容器。

## 界面提示「主密钥」缺失或权限异常

管理界面或「设置 › 数据与备份」出现「主密钥」告警时，身份验证器登录、通知与 AI 凭据读取以及入站代理会暂时不可用。

- **能找回原来的 `master.key`**（最常见于 Docker 之前只挂载了 `nsim.db` 单文件、重建容器后主密钥丢失，但手里有加密备份包）：加密备份包里包含 `data/secrets/master.key`。先用 [age](https://age-encryption.org) 解包取出原密钥，放回宿主机的 `data/secrets/`，收紧权限后重启 nSIM：

  ```bash
  age -d nsim-backup-xxxx.tar.gz.age | tar -xzf - data/secrets/master.key
  chmod 600 data/secrets/master.key
  docker compose restart                # 二进制部署：systemctl restart nsim
  ```

  如果想整包还原，也可以在界面按[从备份恢复](/guides/deploy/backup-restore/#从备份恢复)操作。
- **权限过宽或属主不对**（常见于把 `data/` 放在 exFAT、SMB 等不支持 POSIX 权限位的文件系统上）：按「设置 › 数据与备份」里「主密钥」给出的原因修正属主与 `0600` 权限，或把 `data/` 迁移到本地 ext4 / xfs / btrfs 磁盘后重启。
- **确实找不回原密钥**：只能停服离线重置。

  :::caution
  离线重置会清除数据库里无法解密的密文凭据和身份验证器绑定（短信、通话记录与卡策略不受影响）。重启后需要重新绑定身份验证器，并补填通知、AI、出站节点与代理凭据。操作前建议先复制一份 `data/` 目录留底。
  :::

  ```bash
  # Docker 部署
  cd /opt/nsim
  docker compose stop
  docker compose run --rm --entrypoint /app/nsim nsim -reset-secrets
  docker compose start

  # 二进制部署
  systemctl stop nsim
  cd /opt/nsim && ./nsim -reset-secrets
  systemctl start nsim
  ```

  按终端提示输入确认词 `reset-secrets` 即可完成重置。

## 界面提示「存储位置」告警

在「设置 › 数据与备份」看到「存储位置」告警时，按对应提示处理：

- **「数据目录未挂载到宿主机」**：

  :::danger
  如果容器已经运行过并存有短信和配置，**千万不要直接把空目录 `./data:/app/data` 挂上去重建容器**——宿主机空目录会直接遮盖容器层里已有的数据，导致现有记录、配置和主密钥全部丢失。
  :::

  必须先把容器内现有数据完整拷到宿主机，再按[用 Docker 安装](/guides/deploy/install-docker/)补上 `./data:/app/data` 挂载并重建容器：

  ```bash
  mkdir -p /opt/nsim/data
  docker cp nsim:/app/data/. /opt/nsim/data/
  ```

  确认 `/opt/nsim/data/` 里已有 `nsim.db` 和 `secrets/master.key` 后，再修改 `docker-compose.yml` 并执行 `docker compose up -d --force-recreate`。
- **「主密钥与数据库不在同一挂载点」**：通常是因为 compose 里只单独挂载了 `nsim.db` 文件。同样先用 `docker cp nsim:/app/data/secrets /opt/nsim/data/` 把容器里的主密钥目录拷出来，确认 `nsim.db` 与 `secrets/master.key` 同在宿主机 `./data/` 下，再改成挂载整个 `./data:/app/data` 重建容器。
- **「数据目录位于网络文件系统」**：把 `data/` 迁到本地磁盘。SQLite 数据库放在 NFS 或 SMB 上容易损坏；定时备份目录 `backup.dir` 仍可以单独指向网络盘。

## 打开后直接进入引导，没有登录框

当 `config/config.yaml` 里没有设置 `web.password`，或密码仍是未初始化的默认占位值时，nSIM 会进入首次使用引导。

- **全新安装**：按[完成首次使用引导](/guides/deploy/first-login/#创建管理员)设置管理员账号和密码即可。
- **之前登录过、现在突然进入引导**：多半是配置文件里的 `web.password` 被清空，或容器重建时没挂上原来的 `config/config.yaml`。先在主机上核对配置文件和挂载路径。

## 创建管理员时报错，提示配置文件不可写

nSIM 创建管理员时需要把密码写入 `config/config.yaml`，如果容器把配置目录挂成了只读（`:ro`）或只挂载了单个文件，就会写入失败。二选一处理：

- **让配置目录可写（推荐）**：Docker 部署按[用 Docker 安装](/guides/deploy/install-docker/)核对 `./config:/app/config`，去掉 `:ro` 且不要只挂单文件，重建容器后再打开网页创建管理员。
- **直接在配置文件里写好密码**：在 `config/config.yaml` 的 `web` 段填好 `password`（至少 8 位，不能是 `admin`，也不能与用户名相同），保存并重启 nSIM，之后直接用这个密码登录，不再经过创建管理员这一步。

## 提示「用户名或密码错误」

- **不要把配置文件里的哈希当密码填**：在网页改过密码后，`config/config.yaml` 里的 `web.password` 会变成一串 `$2a$` 或 `$2b$` 开头的加密哈希，不再是明文。把它直接复制进登录框一定会报错。
- **核对用户名并避免反复试错**：连续失败 5 次会触发账号锁定。确认记不起密码时，不要继续猜，直接按下面的[忘记密码](#忘记密码)重设。

## 提示「登录尝试过于频繁，请稍后再试」

这条提示来自两道保护机制，按你的情况对应排查：

- **连续输错触发账号锁定**（第 5 次失败起锁 1 分钟，之后每次翻倍，最长 30 分钟；锁定期间输入正确密码也会被拒，重启不解锁；最后一次失败后 24 小时无新失败自动清零）：
  - 有另一台设备仍处于登录状态时，在那边打开「设置 › 账号与安全」，在「登录中的设备」的「登录失败」一行点「解除锁定」。
  - 没有其他已登录设备时，耐心等锁定到期再试；锁定期间继续尝试会让下一次锁定时长翻倍。
- **同一来源短时间请求过多**（同一 IP 2 分钟内尝试超过 10 次，重启清零），或反代没配可信代理：如果通过 Nginx / Caddy 等反向代理访问，却没配置 `server.trusted_proxies`，所有访客在 nSIM 眼里都共用代理 IP，很容易互相连坐触发限流。按[配置可信反向代理](/guides/deploy/https-reverse-proxy/#配置可信反向代理)把代理 IP（例如 `127.0.0.1` 或局域网反代地址 `192.168.1.10`）写进 `server.trusted_proxies` 后重启。
- **自己没输错过，却频繁被锁**：先排查是不是有旧浏览器标签页、手机 App 或脚本在持续用旧密码重连；如果确认没有，检查是否把 nSIM 直接暴露在了公网上。注意：**仅套一层公网 HTTPS 反向代理只能防止链路窃听，挡不住公网密码爆破**。如无必要请改回内网或 Tailscale 等 VPN 访问；确需公网暴露时，务必使用强密码、开启两步验证，并在反向代理侧加来源限制或登录限流。

## 忘记密码

nSIM 只有一个管理员账号，没有邮箱找回功能，可以直接在主机上修改 `config/config.yaml` 重设：

1. 编辑 `/opt/nsim/config/config.yaml`，把 `web.password` 改成一个新的明文密码（至少 8 位，不能是 `admin`，也不能与 `username` 相同）：

   ```yaml
   web:
     username: admin
     password: "换成你自己的新密码"
   ```

2. 重启 nSIM：

   ```bash
   docker compose restart                # 二进制部署：systemctl restart nsim
   ```

3. 打开管理界面，用刚设置的新密码登录。登录后建议到「设置 › 账号与安全」再改一次密码，让 nSIM 自动以加密哈希形式写回配置文件。

:::tip
如果想同时改用户名或重走首次引导，也可以删掉 `web.password` 这一行再重启，网页会回到首次引导页让你重新设置（所有旧浏览器会话会随之失效，API Key 与身份验证器绑定保留；若服务暴露在公网，重启后请尽快完成设置）。如果还绑定了身份验证器且一起丢了，先按下一节解绑。
:::

## 身份验证器丢了

按你手头还留着的东西从简到繁处理：

- **还留着恢复码**：在登录验证码一栏直接输入一个恢复码（每个限用一次），进去后到「设置 › 账号与安全」重新绑定身份验证器，见[开启两步验证](/guides/system/two-factor/)。
- **同时开了通知渠道验证码**：在验证码页点「改用通知渠道验证码」完成登录。
- **恢复码和备用渠道都没有**：在主机上停服后，备份数据库并删掉 `user_totp` 表里的绑定记录：

  ```bash
  cd /opt/nsim
  docker compose stop                   # 二进制部署：systemctl stop nsim
  cp data/nsim.db data/nsim.db.bak
  sqlite3 data/nsim.db "DELETE FROM user_totp;"
  docker compose start                  # 二进制部署：systemctl start nsim
  ```

  如果 NAS 宿主机没有预装 `sqlite3`，可以先安装（如 Debian / Ubuntu 执行 `apt install sqlite3`），或用系统自带的 Python 代替上面那条 `sqlite3` 命令：

  ```bash
  python3 -c 'import sqlite3; c=sqlite3.connect("data/nsim.db"); c.execute("DELETE FROM user_totp"); c.commit()'
  ```

  启动后只用密码即可登录，进去后按需重新绑定。

## 收不到登录验证码

开启了通知渠道验证码、但那个通知渠道当前不通（例如 Token 过期或连不上对应服务）时，会收不到登录验证码。

在主机上编辑 `config/config.yaml`，把 `web.two_factor.enabled` 改成 `false`（如果配置里原本没有 `two_factor` 这一段，在 `web:` 下面直接补上即可）：

```yaml
web:
  two_factor:
    enabled: false
```

保存后重启 nSIM，用密码登录界面，先到「通知」里修好该渠道并确认测试能收到，再重新开启通知渠道验证码。

## 经反向代理打开后，界面不自动更新

页面能打开，但设备状态、新短信和日志都不会实时刷新，来电也不会自动弹出。

先确认服务已就绪，恢复网络后等事件流重连。直连正常而反代下持续不刷新时，检查长连接（SSE）的响应缓冲和读超时。关闭缓冲并调大读超时，见[配置 HTTPS 入口](/guides/deploy/https-reverse-proxy/#配置-https-入口)。
