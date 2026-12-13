---
title: Install the Proxy Kernel
description: Manually download, update, or remove the sing-box proxy kernel required by non-SOCKS5 VoWiFi egress nodes.
sidebar:
  order: 4
---

**In most cases, you do not need to install the proxy kernel manually.**

The proxy kernel is open-source `sing-box`, used solely to run non-SOCKS5 VoWiFi egress nodes under **Proxy › Outbound Proxies** (such as Shadowsocks, VMess, VLESS, Trojan, and Hysteria2). Whenever an imported node or subscription needs it, nSIM downloads and installs the kernel automatically. If you only reuse a soft router's SOCKS5 port or only use **Inbound Proxies** (per-SIM proxy instances), you do not need the kernel at all.

Use the steps below when you need to pre-install the kernel, retry after an automatic download fails, update it, or remove it.

## Download the Kernel Manually

1. Open **Settings › Proxy Kernel**.
2. Under **Proxy Kernel**, click **Download Kernel** and wait for **Status** to change to **Installed**.

nSIM tries download routes in order—existing proxy nodes → **GitHub Mirrors** → **Direct to GitHub**—and verifies file integrity before installing. If downloads are slow or fail, benchmark and select a faster mirror under [Speed Up GitHub Downloads](/en/guides/proxy/github-mirror/), then return here and click **Download Again**.

![Settings › Proxy Kernel showing Proxy Kernel status as Installed along with Version, Platform, Verification Source, Download Route, and Installed timestamp](../../../guides/proxy/images/install-proxy-kernel/kernel-status.png)

Watch download progress, then check the version, verification source, and installation time. This updates only the proxy kernel. [Upgrade nSIM](/en/guides/deploy/upgrade/) separately.

Once installed, **Other Protocols** under **Node Protocols** changes to **Available**:

- **Subscription nodes**: Nodes previously skipped because the kernel was missing are added automatically.
- **Manually pasted nodes**: Not added automatically—return to **Proxy › Outbound Proxies › Nodes**, click **Add Nodes**, and paste them again.

## Update the Kernel

Under **Settings › Proxy Kernel**, click **Check for Updates**; if an update is available, click the **Update to ...** button that appears. nSIM only installs updates within the currently supported version series; major kernel upgrades ship with nSIM [upgrades](/en/guides/deploy/upgrade/).

## Delete the Kernel

:::caution[Deleting the kernel interrupts VoWiFi and disables auto-download]
Deleting the kernel immediately disables all non-SOCKS5 nodes that depend on it and disconnects any VoWiFi sessions routed through them (pure SOCKS5 nodes are unaffected). It also disables automatic kernel downloads until you click **Download Kernel** manually again.
:::

Once you have confirmed the impact, click **Delete Kernel** under **Settings › Proxy Kernel** and confirm.

For verification and installation directory details, see [Proxy Kernel](/en/reference/settings/#proxy-kernel). To check which protocols require the kernel, see [Supported Node Protocols](/en/guides/proxy/vowifi-egress-nodes/#supported-node-protocols).
