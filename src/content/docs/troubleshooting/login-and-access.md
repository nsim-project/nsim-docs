---
title: 打不开界面或登录不了
description: 浏览器打不开 nSIM、登录被拒、账号被锁、忘了口令或丢了两步验证时怎么处理。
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
| `database` | `failing` | 数据库打不开。看日志里的报错，常见原因是磁盘满了。 |
| `data_dir` | `failing` | 数据目录不可写。检查磁盘空间，以及 `data` 目录的权限和挂载。 |

## 容器一直显示 unhealthy

镜像自带的健康检查会读容器里的 `/app/config/config.yaml`，按其中的 `server.port` 访问 `/ready`。改了端口不影响它。Docker 不会因为 unhealthy 重启容器。

可能的原因：

- `/ready` 没有返回 `ok`，见上一节。
- 配置文件没有挂载到容器里的 `/app/config/`，健康检查读不到它。

怎么处理：

1. 在主机上执行 `docker inspect --format '{{json .State.Health}}' nsim`。`Log` 里写着最近几次检查失败的原因。
2. 原因是读取配置失败时，按[用 Docker 安装](/guides/deploy/install-docker/)核对 `./config:/app/config` 这一行挂载。

## 提示「用户名或密码错误」

可能的原因：用户名或口令和配置文件里的不一致。在界面改过口令后，配置文件里的 `password` 会变成一串加密后的哈希，不再是明文。

怎么处理：不要反复尝试，从第 5 次失败起账号会被锁定。确实忘了口令时，按[忘记口令](#忘记口令)重设。

## 提示「登录尝试过于频繁，请稍后再试」

可能的原因：

- 账号被锁定。从第 5 次失败起锁定，先锁 1 分钟，之后每次翻倍，最长 30 分钟。锁定期间输入正确的口令也会被拒，重启 nSIM 也不会解锁。哪些算失败、何时清零，见[登录失败锁定](/reference/settings/#登录失败锁定)。
- 同一个来源地址 2 分钟内尝试登录超过 10 次。这道限流重启 nSIM 后清零。

怎么处理：

1. 有另一台设备还登录着时，在那台设备上打开「设置 › 账号与安全」。在「登录中的设备」里的「登录失败」一行，点「解除锁定」。
2. 没有的话，等锁定到期，期间不要再试。锁定后再输错，下一次锁定时间会翻倍。最后一次失败后 24 小时内没有新的失败，失败次数清零。

自己没输错过却总被锁定，说明有人在试你的口令。不要把 nSIM 直接暴露在公网，见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/)。

## 登录后只能改口令，别的都用不了

原因：用出厂口令 `admin` 或示例配置里的 `change-me` 登录了。这时 nSIM 只允许改口令。

怎么处理：在「设置新密码」页设一个新口令，见[第一次登录与初始设置](/guides/deploy/first-login/#改掉出厂口令)。

## 忘记口令

nSIM 只有一个账号，没有「找回密码」。口令在主机上的配置文件里重设：

1. 编辑配置文件，把 `web` 段的 `password` 改成新的明文口令。
2. 重启 nSIM：`docker compose restart` 或 `systemctl restart nsim`。
3. 用新口令登录。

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
3. 在「通知与转发 › 渠道」里修好那个渠道，测试能收到后，再重新开启验证码。

## 经反向代理打开后，界面不自动更新

现象：页面能打开，但设备状态、新短信、日志都不自动出现，来电不弹出。

原因：反向代理缓冲了实时推送用的长连接，或者过早断开了它。

怎么处理：在代理配置里关闭缓冲、加长读超时。nginx 的写法见[放到 HTTPS 反向代理后面](/guides/deploy/https-reverse-proxy/#配置-nginx)。
