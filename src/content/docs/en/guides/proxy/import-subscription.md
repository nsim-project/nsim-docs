---
title: Import a Node Subscription
description: Add a proxy provider or self-hosted subscription URL to nSIM so VoWiFi egress nodes and DNS settings stay up to date automatically.
sidebar:
  order: 3
---

Adding a subscription URL lets nSIM fetch and synchronize VoWiFi egress nodes and node DNS settings automatically, so you do not have to update nodes manually when your provider changes servers.

## Before You Begin

- Prepare a subscription URL whose nodes support UDP forwarding (some providers require temporarily enabling subscription links in their web portal before importing).
- Non-SOCKS5 nodes in a subscription require the proxy kernel. If it is not installed yet, nSIM downloads it automatically and adds skipped nodes afterward—see [Install the Proxy Kernel](/en/guides/proxy/install-proxy-kernel/) to pre-install it or troubleshoot download errors.
- **If the subscription comes from a local or LAN self-hosted Sub-Store or subscription converter** (such as `http://nsim.example.com:3001/...`): nSIM blocks fetching subscription URLs pointing to localhost, private LAN ranges, or shared carrier-grade NAT address space by default. Set `upstream_proxy.allow_private_subscription: true` in the [Configuration File](/en/reference/config-file/#upstream_proxy) and restart nSIM before continuing.

## Add a Subscription

1. Go to **Proxy › Outbound Proxies**, click **Add Nodes** under **Nodes**, and confirm **Node source** is set to **Subscription URL**.
2. Paste your **Subscription URL** and click **Load Subscription** to preview (nothing is imported yet). Each subscription supports up to 1,000 nodes. Select **More** for the next 50 entries in a group.
3. For automatic VoWiFi routing, prioritize the voice service’s home country. After changing **Filter by Name**, choose **Preview Again with New Rules**.
4. Under **Provider**, confirm **Auto Refresh** is enabled and optionally enter a **Name**.
5. Click **Save and Import**. nSIM probes each node's actual exit country and groups them by country—this can take a few dozen seconds for large subscriptions.

![Subscription preview form showing Subscription URL and Name, data usage, expiry, format, and Auto Refresh under Provider, and country and name filters under Filter](../../../guides/proxy/images/import-subscription/subscription-preview.png)

After import, open **Proxy › Outbound Proxies › Nodes** to view nodes grouped by detected exit country along with subscription status. Any overseas SIMs that were waiting for nodes wake up and connect VoWiFi automatically. To customize per-SIM or per-country routing, see [Configure VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/#choose-an-egress).

## Refresh and Clean Up Subscriptions

- Removing nodes or forcing a refresh can disconnect an active exit and interrupt calls and messages. Switch to a working alternative first.
- **Refresh immediately**: Click **Refresh Now** under **Status** in the subscription details. If a refresh fails, existing nodes remain untouched and the error appears under **Last Refresh Failed**—see [Subscription Fails to Load or Refresh](/en/troubleshooting/proxy/#subscription-fails-to-load-or-refresh).
- **Remove a single country or delete the entire subscription**: Note that if removing nodes leaves a country with no usable nodes, VoWiFi for SIMs from that country will disconnect or fail to establish until you add replacement nodes or switch egress.
  - Remove one country: Open any node in that country and click **Remove ... from Subscription** so future refreshes stop importing that country. To add it back later, click **Restore** under **Removed Countries** in the subscription details.
  - Delete the whole subscription: Open the subscription details and click **Delete Subscription and N Nodes**.

Retained nodes keep valid health results. For duplicate names, check the source and last test time, then retest in node details. If a successful refresh removes a pinned node, select another exit for each affected SIM.

## Subscription Limits and Formats

| Item | Details |
| --- | --- |
| Supported formats | Clash / mihomo configs (YAML / JSON), sing-box configs, base64-encoded or line-by-line share links (including Surge node lines) |
| User-Agent | Configurable under **Advanced**; defaults to `clash.meta` (controls which format the provider returns—usually left at default) |
| Node domain resolution | DNS / DoH settings bundled in Clash and Surge subscriptions are inherited automatically; switch between **Follow Subscription**, **Custom**, and **System DNS** under **Node Domain Resolution** in subscription details (DoH URLs with query parameters are not supported) |
| Refresh interval | 1–720 hours; defaults to the provider's suggested interval |
| Default exclusions | Automatically filters out informational entries such as remaining data, expiry date, and traffic notices |
| Failure safeguards | Three consecutive invalid-link failures pause auto refresh. Removing at least two nodes and more than half the current list blocks automatic refresh. Review the removal list before choosing **Refresh Anyway** |
| Private address restriction | Fetching subscription URLs on localhost, private LAN subnets, or shared carrier-grade NAT address space is blocked by default; restarting interrupts calls and proxies. When idle, enable `upstream_proxy.allow_private_subscription` in `config.yaml` and restart nSIM for self-hosted Sub-Store or LAN converters. LAN node addresses and DNS upstreams inside the subscription content itself are not restricted |
