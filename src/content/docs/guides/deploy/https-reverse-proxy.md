---
title: 放到 HTTPS 反向代理后面
description: 用 Tailscale Serve 或 nginx 给 nSIM 配一个 HTTPS 地址，并配置可信代理，让浏览器开放麦克风、摄像头和推送通知。
sidebar:
  order: 5
---

import { Tabs, TabItem } from '@astrojs/starlight/components';

浏览器只在 HTTPS 地址或 `localhost` 下开放麦克风、摄像头和推送通知。用 `http://192.0.2.10:7575` 这类局域网地址打开 nSIM 时，管理功能都能用，但网页通话、浏览器推送和 eSIM 扫码用不了，页面会提示「当前连接未使用 HTTPS」。按这一页给 nSIM 配一个 HTTPS 入口。

:::caution
管理界面能读取全部短信，也能用你的卡发短信、打电话。不要把 7575 端口直接暴露到公网。要在外面访问时，优先用 Tailscale、WireGuard 这类 VPN 连回家里的网络。必须经公网访问时，放在 HTTPS 反向代理后面，并[开启两步验证](/guides/system/two-factor/)。
:::

## 开始之前

- 选定一种 HTTPS 入口：
  - Tailscale Serve（推荐）：主机与手机、电脑都在同一个 tailnet 里，且开启了 HTTPS 证书。既提供 HTTPS，又让网页通话的语音能直接连到主机。
  - nginx 反向代理：有指向代理主机的域名与 TLS 证书（下文用 `nsim.example.com` 代替），代理主机能访问 nSIM 的 7575 端口。

## 配置可信反向代理

反向代理与 nSIM 在同一台主机上时，先在配置文件里让 nSIM 只监听本机回环，并信任本机代理传来的客户端地址：

1. 编辑 `config/config.yaml` 的 `server` 段：

   ```yaml
   server:
     port: "127.0.0.1:7575"
     trusted_proxies:
       - "127.0.0.1"
       - "::1"
   ```

   代理跑在另一台内网主机上时，把 `port` 保持 `7575`，并把那台代理主机的内网 IP 或网段写进 `trusted_proxies`（例如 `192.0.2.20`）。

2. 重启 nSIM 使配置生效。

不配置 `trusted_proxies` 时，nSIM 会忽略代理传来的 `X-Forwarded-For` 和 `X-Real-IP`，把所有访问者都记成代理自己的 IP。审计日志看不到真实来源，公网扫描器触发按 IP 限流时还会连累你无法登录。

## 配置 HTTPS 入口

<Tabs>
<TabItem label="Tailscale Serve">

1. 在运行 nSIM 的主机上执行：

   ```bash
   tailscale serve --bg 7575
   ```

2. 查看分配的 HTTPS 地址：

   ```bash
   tailscale serve status
   ```

   之后用 `https://<机器名>.<tailnet>.ts.net` 打开管理界面。撤掉时执行 `tailscale serve reset`。

</TabItem>
<TabItem label="nginx">

1. 在 nginx 里新增一个站点：

   ```nginx
   server {
       listen 443 ssl;
       server_name nsim.example.com;
       # ssl_certificate 与 ssl_certificate_key 按你的证书填写

       location / {
           proxy_pass http://127.0.0.1:7575;
           proxy_http_version 1.1;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
           proxy_buffering off;          # 实时推送用长连接，不能缓冲
           proxy_read_timeout 1h;        # 长连接不能被代理超时掐断
           client_max_body_size 512m;    # 上传备份包恢复时需要
       }
   }
   ```

   nSIM 只能挂在域名的根路径上，不支持 `/nsim/` 这样的子路径。

2. 检查配置并重新加载：

   ```bash
   nginx -t && systemctl reload nginx
   ```

</TabItem>
</Tabs>

## 完成后

1. 在浏览器里打开配好的 `https://` 地址并登录。页面不再出现非 HTTPS 提示。
2. 打开「诊断」页查看日志。新日志会持续出现，不需要手动刷新页面。
3. 可选：打开「设置 › 设备接管」，把「访问地址」改成这个 `https://` 地址，让通知里的链接直接打开它。

状态一直不动、来电不弹出时，多半是代理缓冲了长连接，检查 `proxy_buffering off` 那一行。

## 外网网页通话的边界

网页通话的声音走 WebRTC，不经过 HTTP 反向代理，nSIM 也不内置公网 STUN 或 TURN 中继。浏览器必须能直接连通 nSIM 主机的 UDP 端口，网页通话才有声音：

- 在局域网里，或经 Tailscale、WireGuard 连回家时，网页通话正常。
- 只经公网域名从 4G/5G 移动网络打开网页拨号时，电话可能接通并计费，但双方听不到声音。要在移动网络下可靠通话，打开 Tailscale 后访问，或者改用[用 Linphone 接电话](/guides/calls/linphone/)。

## 接下来

- [在浏览器里打电话](/guides/calls/call-in-browser/)
- [接收通知](/guides/system/notifications/)
