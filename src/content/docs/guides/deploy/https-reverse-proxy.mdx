---
title: 放到 HTTPS 反向代理后面
description: 用 Tailscale Serve 或反向代理给 nSIM 配一个 HTTPS 地址，让浏览器开放麦克风、摄像头和推送通知。
sidebar:
  order: 5
---

import { Tabs, TabItem } from '@astrojs/starlight/components';

浏览器只在 HTTPS 地址或 `localhost` 下开放麦克风、摄像头和推送通知。用 `http://192.168.1.10:7575` 这类局域网地址打开 nSIM 时，短信和设备管理都能正常使用，但网页通话、浏览器推送和 eSIM 扫码无法启用，页面会提示「当前连接未使用 HTTPS」。

如果你只在家里或外出经 VPN 访问，最省事的方式是用 Tailscale Serve，无需修改 nSIM 配置也不会影响局域网直连；如果你要用自有域名访问，则放在反向代理后面。如果打算把管理界面暴露到公网，不要直接开放 7575 端口，请经由 HTTPS 反向代理访问并[开启两步验证](/guides/system/two-factor/)。

## 配置 HTTPS 入口

<Tabs>
<TabItem label="Tailscale Serve（推荐）">

前提：nSIM 主机与手机、电脑都在同一个 tailnet 里，且在 Tailscale 控制台开启了 HTTPS 证书。这种方式直接保留局域网直连，同时网页通话的语音能直连到主机。

1. 在运行 nSIM 的主机上执行：

   ```bash
   tailscale serve --bg 7575
   ```

2. 查看分配的 HTTPS 地址：

   ```bash
   tailscale serve status
   ```

之后用 `https://<机器名>.<tailnet>.ts.net` 打开管理界面即可，无需改动 `config.yaml`。要撤掉时执行 `tailscale serve reset`。

如果你希望审计日志记录每台接入设备的真实 tailnet IP，可以再按下方[配置可信反向代理](#配置可信反向代理)把 `127.0.0.1` 和 `::1` 加入 `trusted_proxies`（保持 `port: 7575` 不变即可）。

</TabItem>
<TabItem label="nginx 与其他反代">

前提：已有指向代理主机的域名与 TLS 证书（下文用 `nsim.example.com` 代替），代理主机能访问 nSIM 的 7575 端口。

无论你使用 nginx、Nginx Proxy Manager、Lucky、Caddy 还是群晖自带反向代理，都需要满足以下三点：

- **挂在域名根路径 `/`**，nSIM 不支持 `/nsim/` 这类子路径。
- **关闭响应缓冲并启用 HTTP/1.1**，否则实时日志、状态刷新和来电弹窗会被代理缓冲卡住。
- **调大读超时与上传体积上限**（建议读超时设 `1h`、上传上限设 `512m` 以便上传备份包恢复），并透传 `Host`、`X-Real-IP`、`X-Forwarded-For`、`X-Forwarded-Proto`。

以 nginx 为例，新增一个站点配置（代理跑在另一台内网主机时，把 `127.0.0.1:7575` 换成 nSIM 主机的局域网地址如 `192.168.1.10:7575`）：

```nginx
server {
    listen 443 ssl;
    server_name nsim.example.com;
    # ssl_certificate 与 ssl_certificate_key 按你的证书路径填写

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

检查配置并重新加载：

```bash
nginx -t && systemctl reload nginx
```

使用公网或独立反向代理时，接着完成下一节[配置可信反向代理](#配置可信反向代理)。

</TabItem>
</Tabs>

## 配置可信反向代理

经反向代理访问时，默认情况下 nSIM 会忽略代理传来的 `X-Forwarded-For` 和 `X-Real-IP`，把所有访问者都记成代理自己的 IP。在 `config/config.yaml` 的 `server` 段把代理地址加入 `trusted_proxies`，审计日志和登录按 IP 限流才能识别真实来源 IP：

- 代理与 nSIM 在同一台主机上：

  ```yaml
  server:
    port: 7575
    trusted_proxies:
      - "127.0.0.1"
      - "::1"
  ```

- 代理跑在另一台内网主机上时，把那台代理主机的内网 IP 或网段写进 `trusted_proxies`（例如 `"192.168.1.20"`）。

如果你只打算经本机公网反向代理访问、不想让局域网或外部直接连 7575 端口，可以把 `port` 收紧为 `"127.0.0.1:7575"`。

:::caution
将 `port` 改为 `"127.0.0.1:7575"` 并重启后，通过局域网 IP（如 `http://192.168.1.10:7575`）直接访问会立即失效，只能经由反向代理访问。需要保留局域网直连或仅用 Tailscale 时，请保持 `port: 7575`。
:::

改完配置文件后重启 nSIM 使设置生效。

## 验证生效

1. 在浏览器里打开配好的 `https://` 地址并登录，页面不再出现「当前连接未使用 HTTPS」提示。
2. 打开「诊断」页查看日志，新日志会自动持续滚出而不需要刷新。如果状态一直不动或来电不弹出，多半是反代开启了响应缓冲，检查缓冲关闭配置。
3. 建议在「设置 › 设备接管」里把「访问地址」改成这个 `https://` 地址，让通知里的跳转链接直接用 HTTPS 打开。

## 外网网页通话的边界

网页通话的声音走 WebRTC，不经过 HTTP 反向代理，nSIM 也不内置公网 STUN 或 TURN 中继。浏览器必须能直接连通 nSIM 主机的 UDP 端口，网页通话才会有声音：

- 在局域网内，或经 Tailscale、WireGuard 连回家时，网页通话正常。
- 仅经公网域名从 4G / 5G 移动网络打开网页拨号时，电话可能接通并计费，但双方听不到声音。在移动网络下需要可靠通话时，先连上 Tailscale 再打开网页，或改用[用 Linphone 接电话](/guides/calls/linphone/)。

## 接下来

- [在浏览器里打电话](/guides/calls/call-in-browser/)
- [接收通知](/guides/system/notifications/)
