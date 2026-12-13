---
title: Configure VoWiFi Egress Nodes
description: Set up UDP-capable outbound proxy nodes for overseas SIM VoWiFi and configure egress modes per country or per SIM.
sidebar:
  order: 2
---

When **your host and SIM are in the same country**, you do not need a proxy node—nSIM connects directly through your host network by default. When **using a SIM outside its home country**, VoWiFi needs a proxy node that **exits in the SIM's home country and supports UDP forwarding**, because VoWiFi runs over IPsec (UDP ports 500 and 4500). Lack of UDP support is the most common reason VoWiFi fails to connect.

You configure this under **Proxy › Outbound Proxies**, which only carries nSIM's own VoWiFi traffic—not inbound proxies for external apps (see [Two Kinds of Proxy](/en/concepts/two-kinds-of-proxy/)). For background on carrier IP checks, see [Why VoWiFi Cares Where You Connect From](/en/concepts/vowifi-egress/).

## Pick an Integration Method

nSIM supports SOCKS5 as well as Shadowsocks, VMess, VLESS, Trojan, Hysteria / Hysteria2, TUIC, and AnyTLS. **HTTP, WireGuard, ShadowsocksR, Snell, and Mieru are not supported.** Pick the option that best fits your setup:

- **Option 1: Import a subscription URL (recommended for most setups)**
  If you have a proxy provider or self-hosted subscription, follow [Import a Node Subscription](/en/guides/proxy/import-subscription/). nSIM downloads the proxy kernel automatically when needed, refreshes nodes on schedule, and matches each SIM to nodes exiting in its home country.
- **Option 2: Reuse a local or soft-router SOCKS5 port (no kernel required)**
  If your host or soft router already runs Clash / mihomo with a SOCKS5 inbound port that has UDP forwarding enabled and exits in the target country, paste it directly as a `socks5://` node (for example, `socks5://nsim.example.com:7891#us-router` or with credentials `socks5://user:pass@nsim.example.com:7891#us-router`). Pure SOCKS5 nodes **do not require the proxy kernel**, and you avoid maintaining two subscriptions.
- **Option 3: Paste individual node links manually**
  Use the steps below to paste share links or configuration snippets directly.

## Import Nodes by Pasting Links

1. Go to **Proxy › Outbound Proxies** and click **Add Nodes** under **Nodes**.
2. Set **Node source** to **Node Links**.
3. Paste your share links (one per line), or paste Clash, sing-box, or Surge node configuration snippets.
4. Keep **Enable After Import** checked and click **Import**. nSIM probes each node's actual exit country in the background and groups nodes accordingly (grouping is based purely on detected egress rather than node names or flag emojis; nodes whose exit cannot be detected are placed under **Egress Not Detected** and will not be used).
5. Once imported, open the target country under **Nodes** and click **Check** to verify connectivity and latency.

:::note
If any pasted nodes use a protocol other than SOCKS5 and the proxy kernel is not installed yet, nSIM reports that those nodes require the proxy kernel and were not imported, and immediately starts downloading the kernel in the background. **Manually pasted nodes are not re-imported automatically once the kernel finishes installing—return and click Import again** (only subscription imports add skipped nodes automatically).
:::

## Choose an Egress

Check available nodes, SIMs in use, and lowest latency by country. Use source and test time to distinguish identically named nodes. Filter SIMs and check the details on the right. A connection in progress still needs to register. SIMs that don’t use VoWiFi need no nodes.

For a carrier restriction, check eligibility first. For an automatic retry, check the next attempt time. Adjust the route only if there’s no usable exit.

Without any custom rules, nSIM automatically selects the healthiest node in each overseas SIM's home-country group and keeps the connection steady. For most setups, adding your nodes is all you need.

When the host and SIM are in the same country, the **Auto** mode displays **Auto · Local direct** and connects straight out over the host network. If you still want that SIM to route through a proxy node, change its egress mode to **Nodes in a chosen country** and select its home country from the list.

To override default routing, rules apply in three tiers—**SIM > Country > Default**—where higher tiers override lower ones. Per-SIM rules stay tied to the SIM even if you move it to another device or switch back to an eSIM profile later.

### Change Egress for a SIM or Country

- **Single SIM**: Select the SIM under **Proxy › Outbound Proxies**, choose a policy under **Egress Mode** (options starting with **Follow country** revert to the country-level rule). If you choose **Nodes in another country** or **Specific node**, select the target country or node below, then click **Save**.
- **Entire country**: Click the country under **Country Egress Modes** (or click **Egress Mode for ...** inside a SIM's detail view), choose an egress mode, and click **Save**.

![Single-SIM egress settings showing current egress and VoWiFi established under Status, Egress Mode set to Nodes in another country, with the Via Country picker and Save button below](../../../guides/proxy/images/vowifi-egress-nodes/egress-card-route.png)

If you manually set an overseas SIM to **Direct**, nSIM connects to the carrier using your host's local IP. Many overseas carriers reject connections from outside their home country, so use **Direct** only when you know that carrier allows it.

### Apply the New Egress

Changing an egress rule does not interrupt an active VoWiFi session—affected SIMs remain on their previous egress and display **Reconnect required**. Reconnecting briefly interrupts calls and SMS on that SIM (if the newly selected egress is currently unavailable, nSIM refuses to reconnect and leaves the existing session intact):

- **Reconnect one SIM**: Open the SIM and click **Reconnect** under **Status**.
- **Reconnect all SIMs for a country**: Open the country's egress details and click **Reconnect N SIMs** under **SIMs (N)**.

nSIM checks the new route before reconnecting. If the check fails, see whether the original connection is still registered before disconnecting a working line.

If a SIM was waiting because no node was available earlier, importing a working node or updating its egress wakes it up and establishes VoWiFi automatically without needing a manual reconnect.

![Outbound Proxies showing country egress rules and the SIM list, with each SIM's VoWiFi status, host device, and active node](../../../guides/proxy/images/vowifi-egress-nodes/egress-country-group.png)

Under **Proxy › Outbound Proxies**, you can view every SIM's VoWiFi state and active egress at a glance (such as **Auto · node "Lyon · France Local"** or **Auto · Local direct**). Clicking the **VoWiFi Egress** row on a device, card reader, or eSIM page also jumps straight here. If a SIM stays on **VoWiFi not established**, see [VoWiFi Not Established Because No Egress Is Available](/en/troubleshooting/proxy/#vowifi-not-established-because-no-egress-is-available).

## Egress Modes Explained

| **Egress Mode** | Behavior |
| --- | --- |
| **Follow country (...)** | Shown on single SIMs only; inherits the country-level setting instead of overriding per SIM |
| **Auto (nodes in ...)** | Uses the SIM's home-country node group and automatically picks the healthiest node |
| **Auto (local direct)** | Default when the SIM's home country matches **Region**; connects directly from the host |
| **Nodes in another country** | Uses another country's node group (labeled **Nodes in a chosen country** on local-direct SIMs, allowing you to pick the home country) |
| **Specific node** | Pins traffic to one chosen node (the node must have a detected exit country) |
| **Direct** | Forces direct connections through the host network regardless of **Region** |

When a target country has no available nodes or all nodes go down, nSIM stays waiting—it will never fall back silently to direct connections, borrow nodes from another country, or power on the cellular radio. It checks node health periodically in the background and brings VoWiFi up automatically once a node recovers.

## Supported Node Protocols

| Protocol | Proxy kernel required? |
| --- | --- |
| SOCKS5 (`socks5://`, `socks://`), server must enable UDP forwarding | No |
| Shadowsocks, VMess, VLESS, Trojan, Hysteria, Hysteria2, TUIC, AnyTLS | Yes (downloaded automatically—see [Install the Proxy Kernel](/en/guides/proxy/install-proxy-kernel/)) |
| HTTP, ShadowsocksR, WireGuard, Snell, Mieru | Not supported |
