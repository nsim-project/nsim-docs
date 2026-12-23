---
title: Two Kinds of Proxy
description: Inbound proxies let your apps access the internet through a SIM, while outbound proxies let nSIM reach carriers through your nodes — opposite directions and completely independent.
sidebar:
  order: 4
---

nSIM has two features with "proxy" in their name. Traffic flows in opposite directions and the two features are completely independent — mixing them up is the most common setup mistake.

## At a Glance

- **Inbound Proxies (proxy instances)**: Your app → nSIM → a SIM's cellular network → the internet. nSIM acts as the proxy server.
- **Outbound Proxies (VoWiFi egress nodes)**: nSIM → your proxy node → your carrier. nSIM acts as the proxy client.

| | Inbound Proxies (Proxy Instances) | Outbound Proxies (VoWiFi Egress Nodes) |
| --- | --- | --- |
| Who uses it | Your other apps (browsers, scripts, tools) | nSIM itself |
| Traffic direction | Enters from your app, exits via the SIM's mobile network | Leaves nSIM, goes through your node to the carrier |
| What it solves | Lets apps use a SIM's cellular IP to access the internet | Lets VoWiFi connect to the carrier from the SIM's home country |
| SIM state | **Mobile Data** on and connected | VoWiFi uses the host network. Generic Linux MBIM modems may stay registered |
| Whose data it uses | That SIM's mobile data plan | Your proxy node's bandwidth |
| Where to manage it | **Proxy › Inbound Proxies** | **Proxy › Outbound Proxies** (including **Nodes**) and **Settings › Proxy Kernel** |

If you only want apps to reach the internet through a SIM card, configure **Inbound Proxies** alone. You only need nodes under **Outbound Proxies** when running VoWiFi on overseas SIMs. You can use neither, either one, or both on different SIMs at the same time.

## Inbound Proxies

Each proxy instance is a SOCKS5 or HTTP listener on the nSIM host strictly bound to one modem's mobile data interface. When your app connects to that port, all traffic leaves over that SIM's cellular network and presents that SIM's mobile IP.

DNS queries also go out over the same SIM: nSIM queries the carrier's assigned DNS for that SIM first, falling back to public DNS routed through the same cellular interface. This keeps lookups from leaking over your home broadband and ensures geo-routed websites pick edge servers matching the SIM's exit location. When using SOCKS5, enable remote DNS resolution in your client (such as `socks5h://`).

Inbound proxies are built into nSIM and do not require the proxy kernel. Traffic counts against that SIM's data plan; you can set a per-SIM data limit to automatically block new connections once the limit is reached.

Existing transfers can keep the line busy. Automatic recovery may wait for active connections to close before redialing. See [Proxy Troubleshooting](/en/troubleshooting/proxy/).

## Outbound Proxies

When VoWiFi connects to a carrier over the internet, many carriers expect the connection to come from the SIM's home country. Nodes under **Outbound Proxies** are proxy servers you rent or self-host (imported via share links or subscription URLs) specifically so nSIM can reach carriers from the target country. For routing rules and local-direct behavior, see [Why VoWiFi Cares Where You Connect From](/en/concepts/vowifi-egress/).

Because VoWiFi tunnels run over UDP, nodes must support UDP forwarding — TCP-only HTTP proxies cannot be used as nodes. nSIM connects to SOCKS5 nodes directly; protocols such as Shadowsocks, VMess, VLESS, Trojan, and Hysteria2 run through the separate `sing-box` proxy kernel, which nSIM downloads automatically when needed. The proxy kernel is used only for outbound proxy nodes, never for inbound proxies.

## What Neither Proxy Is

- **Not a system proxy for nSIM itself**: Do not set `HTTP_PROXY` or `HTTPS_PROXY` in nSIM's environment or container config. nSIM picks the appropriate route for each kind of request on its own; setting global proxy variables disrupts routing and causes confusing failures during kernel downloads or subscription refreshes. If your host has trouble reaching overseas services directly, configure each destination in the UI: use **Settings › GitHub Mirrors** for GitHub downloads, and set **Custom API URL** or **HTTP Proxy** under **Network** in your Telegram notification channel.
- **Not GitHub Mirrors**: **Settings › GitHub Mirrors** is a separate setting used only to speed up downloads of the proxy kernel and the Yellow Pages business directory.

## Related Pages

- [Route Apps Through a SIM Card](/en/guides/proxy/card-proxy/)
- [Set Up VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/)
- [Import a Node Subscription](/en/guides/proxy/import-subscription/)
- [Install the Proxy Kernel](/en/guides/proxy/install-proxy-kernel/)
- [Speed Up GitHub Downloads](/en/guides/proxy/github-mirror/)
