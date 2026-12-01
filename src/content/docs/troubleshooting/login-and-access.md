---
title: 打不开界面或登录不了
description: 浏览器打不开 nSIM、主密钥或存储告警、建不了管理员、登录被拒、账号被锁、忘了口令或丢了两步验证时怎么处理。
sidebar:
  order: 1
---

按现象查找。命令都在运行 nSIM 的主机上执行，路径以 `/opt/nsim` 为例。

## 浏览器打不开管理界面

先在主机上执行：

```bash
curl -fsS http://127.0.0.1:7575/ready
```

可能的原因与处理：

- 命令没有任何响应：nSIM 没在运行。用 `docker compose logs --tail 50` 或 `journalctl -u nsim -n 50` 看最后几行的报错。
- 返回 503：nSIM 在运行，但还没就绪。见[`/ready` 一直返回 503](#ready-一直返回-503)。
- 主机上返回 `ok`，别的电脑打不开：主机防火墙没放行端口，默认是 TCP 7575。
- 改过端口：Docker 部署用的是 host 网络，端口只认配置文件里的 `server.port`。compose 里写的 `ports:` 不起作用。
- `server.port` 写成了 `"127.0.0.1:7575"`：这时只能从主机本机访问。别的电脑要经反向代理，见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)。

## `/ready` 一直返回 503

响应里的 `checks` 写着每一项的状态，不是 `ok` 的那项就是原因。

| 项 | 值 | 原因与处理 |
| --- | --- | --- |
| `startup` | `in_progress` | 还在启动，要枚举模组、建立 VoWiFi 连接。模组多时要一两分钟，稍等再试。 |
| `shutdown` | `in_progress` | 正在退出或重启，等它重新起来。 |
| `database` | `failing` | 数据库打不开。看日志里的报错，常见原因是磁盘满了或使用了过旧版本打开新库。 |
| `data_dir` | `failing` | 数据目录不可写。检查磁盘空间，以及 `data` 目录的权限和挂载。 |

升级后首次启动整理数据库期间，`/ready` 会返回 HTTP 200 且 `"status":"maintenance"`，等整理完自动恢复为 `ok`，不是故障。

## 容器一直显示 unhealthy

镜像自带的健康检查会读容器里的 `/app/config/config.yaml`，按其中的 `server.port` 访问 `/ready`。改了端口不影响它。Docker 不会因为 unhealthy 重启容器。

可能的原因：

- `/ready` 没有返回 `ok`，见上一节。
- 配置文件没有挂载到容器里的 `/app/config/`，健康检查读不到它。

怎么处理：

1. 在主机上执行 `docker inspect --format '{{json .State.Health}}' nsim`。`Log` 里写着最近几次检查失败的原因。
2. 原因是读取配置失败时，按[用 Docker 安装](/guides/deploy/install-docker/)核对 `./config:/app/config` 这一行挂载。

## 界面提示「主密钥」缺失或权限异常

现象：界面或「设置 › 数据与备份」出现「主密钥」提示，身份验证器登录报错、通知与 AI 凭据读不出，入站代理无法启动。

可能的原因：

- `data/secrets/master.key` 丢失（常见于 Docker 只挂载了 `nsim.db` 单个文件，重建容器后主密钥丢失）。
- `data/secrets/master.key` 权限过宽或属主不对，且所在文件系统（如 exFAT、SMB）不支持 POSIX 权限位。

怎么处理：

- 能找回原密钥：把原来的 `master.key`（加密备份包里包含 `data/secrets/master.key`）放回 `data/secrets/`，设为 `0600` 权限后重启 nSIM。
- 权限或属主问题：按「设置 › 数据与备份」里「主密钥」给出的原因修正属主与权限，或把 `data/` 迁到本地 ext4 / xfs / btrfs 磁盘后重启。
- 确实找不回原密钥：停止服务，在工作目录运行离线重置命令（先复制一份 `data/` 留底）：

  ```bash
  # 二进制部署
  systemctl stop nsim
  cd /opt/nsim && ./nsim -reset-secrets
  systemctl start nsim

  # Docker 部署
  cd /opt/nsim
  docker compose stop
  docker compose run --rm --entrypoint /app/nsim nsim -reset-secrets
  docker compose start
  ```

  按提示输入确认词 `reset-secrets`。这会清除库里无法解密的密文凭据和身份验证器绑定，不影响短信、通话记录与卡策略；启动后重新绑定身份验证器并补填通知、AI、节点与代理凭据。

## 界面提示「存储位置」告警

在「设置 › 数据与备份」出现「存储位置」告警时，按提示处理：

| 提示 | 怎么处理 |
| --- | --- |
| 「数据目录未挂载到宿主机」 | 按[用 Docker 安装](/guides/deploy/install-docker/)把整个 `./data:/app/data` 挂载出来，不要留在容器层里 |
| 「主密钥与数据库不在同一挂载点」 | 改成挂载整个 `/app/data` 目录，不要只单独挂载 `nsim.db` |
| 「数据目录位于网络文件系统」 | 把 `data/` 迁到本地磁盘；SQLite 在 NFS、SMB 上可能损坏（定时备份目录 `backup.dir` 仍可指向网络盘） |

## 打开后直接进入引导，没有登录框

原因：配置文件里没有 `web.password`，或者它还是出厂口令 `admin`、旧示例里的 `change-me`。nSIM 把这当作还没创建管理员。

怎么处理：在引导里创建管理员，见[完成首次使用引导](/guides/deploy/first-login/#创建管理员)。以前登录过、现在却进入引导时，说明配置文件里的口令被删掉或改回了出厂值。先到主机上核对配置文件。

## 创建管理员时报错，提示配置文件不可写

原因：nSIM 要把口令写进配置文件，但写不进去。常见于 Docker 里把配置以只读方式挂载，或只挂了 `config.yaml` 一个文件。

怎么处理，二选一：

- 让配置文件和所在目录对 nSIM 可写。Docker 部署按[用 Docker 安装](/guides/deploy/install-docker/)核对 `./config:/app/config` 这一行，不要带 `:ro`。改好后重启 nSIM，再打开网页创建管理员。
- 在配置文件的 `web` 段写好 `password`，再重启 nSIM。之后用这个口令登录，网页里不会再出现创建管理员这一步。

## 提示「用户名或密码错误」

可能的原因：用户名或口令和配置文件里的不一致。在界面改过口令后，配置文件里的 `password` 会变成一串加密后的哈希，不再是明文。

怎么处理：不要反复尝试，从第 5 次失败起账号会被锁定。确实忘了口令时，按[忘记口令](#忘记口令)重设。

## 提示「登录尝试过于频繁，请稍后再试」

可能的原因：

- 账号被锁定。从第 5 次失败起锁定，先锁 1 分钟，之后每次翻倍，最长 30 分钟。锁定期间输入正确的口令也会被拒，重启 nSIM 也不会解锁。哪些算失败、何时清零，见[登录失败锁定](/reference/settings/#登录失败锁定)。
- 同一个来源地址 2 分钟内尝试登录超过 10 次。这道限流重启 nSIM 后清零。如果放在反向代理后面却没配 `server.trusted_proxies`，所有访客共用代理 IP，外部扫描也会触发你的限流。

怎么处理：

1. 有另一台设备还登录着时，在那台设备上打开「设置 › 账号与安全」。在「登录中的设备」里的「登录失败」一行，点「解除锁定」。
2. 没有的话，等锁定到期，期间不要再试。锁定后再输错，下一次锁定时间会翻倍。最后一次失败后 24 小时内没有新的失败，失败次数清零。
3. 使用了反向代理时，按[配置可信反向代理](/guides/deploy/https-reverse-proxy/#配置可信反向代理)把代理 IP 写进 `server.trusted_proxies`。

自己没输错过却总被锁定，说明有人在试你的口令。不要把 nSIM 直接暴露在公网，见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)。

## 登录后只能改口令，别的都用不了

原因：这次登录用的是出厂口令。正常情况下不会遇到：口令是出厂值时，nSIM 会进入首次使用引导，不出现登录框。

怎么处理：在「设置新密码」页依次填「当前密码」「新密码」「确认新密码」，点「保存并继续」。新密码至少 8 位，不能是出厂口令，也不能与用户名相同。

## 忘记口令

nSIM 只有一个账号，没有「找回密码」。口令在主机上的配置文件里重设：

1. 编辑配置文件，删掉 `web` 段的 `password` 那一行。
2. 重启 nSIM：`docker compose restart` 或 `systemctl restart nsim`。
3. 打开管理界面。页面进入首次使用引导，按[创建管理员](/guides/deploy/first-login/#创建管理员)设一个新口令。

重启后，所有浏览器上的登录都会失效。API Key 和身份验证器的绑定都保留。

绑定了身份验证器时，创建管理员这一步多一栏「验证码」：输入身份验证器上的 6 位验证码，或点「改用恢复码」输入一个恢复码。两样都丢了，先按[身份验证器丢了](#身份验证器丢了)删掉绑定，再刷新引导页。

也可以不删这一行，把 `password` 改成新的明文口令再重启，之后用新口令登录。新口令不能是 `admin` 或 `change-me`，否则重启后会进入引导。

:::caution
删掉口令到重新建好管理员之间，谁能访问这个端口，谁就能抢先创建管理员。重启后尽快完成这一步。
:::

## 身份验证器丢了

怎么处理：

- 有恢复码：在登录的验证码一栏输入一个恢复码，每个只能用一次。登录后重新绑定身份验证器，见[开启两步验证](/guides/system/two-factor/)。
- 同时开了通知渠道验证码：在验证码页点「改用通知渠道验证码」。
- 两样都没有：只能在主机上删掉身份验证器的绑定。主机上要有 `sqlite3` 命令。

  ```bash
  cd /opt/nsim
  docker compose stop                   # 二进制部署：systemctl stop nsim
  cp data/nsim.db data/nsim.db.bak
  sqlite3 data/nsim.db "DELETE FROM user_totp;"
  docker compose start                  # 二进制部署：systemctl start nsim
  ```

  之后登录只要输入口令。进去后重新绑定身份验证器。

## 收不到登录验证码

可能的原因：开了通知渠道验证码，但那个渠道发不出消息，例如 token 过期或网络不通。

怎么处理：

1. 编辑配置文件，把 `web.two_factor.enabled` 改成 `false`。
2. 重启 nSIM，只用口令登录。
3. 在「通知」里修好那个渠道，测试能收到后，再重新开启验证码。

## 经反向代理打开后，界面不自动更新

现象：页面能打开，但设备状态、新短信、日志都不自动出现，来电不弹出。

原因：反向代理缓冲了实时推送用的长连接，或者过早断开了它。

怎么处理：在代理配置里关闭缓冲、加长读超时。nginx 的写法见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/#配置-https-入口)。
