---
title: Proxy Won't Connect or Wrong Egress
description: Troubleshoot unreachable inbound proxy instances, wrong egress IPs, missing VoWiFi egress nodes, failed proxy kernel downloads, subscription refresh errors, and simultaneous multi-SIM VoWiFi drops.
sidebar:
  order: 7
---

The first five sections cover **Inbound Proxies** (proxy instances used by other devices or apps); the rest cover **Outbound Proxies** (egress nodes used by VoWiFi). For how the two differ, see [Two Kinds of Proxy](/en/concepts/two-kinds-of-proxy/).

## Client Cannot Connect to a Proxy Instance

Open **Proxy › Inbound Proxies**, select the instance, check **Runtime › Status**, then open **Traffic and Quotas** and enable **Failed Only**—this is the fastest way to see whether requests reach nSIM and where they fail:

- **Status shows a startup error**: most commonly the listen port is already used by another program on the host. Pick another port and click **Save**.
- **Status shows Mobile Data disabled or Data connection not established**: for the first, open the SIM's **SIM** tab and turn on **Mobile Data** (see [Enable or Disable Mobile Data on a SIM](/en/guides/devices/card-data/)). For the second, the SIM is still connecting or has weak signal; if it does not recover, see [Signal Present but No Mobile Data](/en/troubleshooting/data-connection/).
- **Status is Running, yet Failed Only shows no connection records at all**: requests are not reaching nSIM. Check whether **Listen Address** is set to `127.0.0.1` (to allow other LAN hosts, change it to `0.0.0.0` and enable **Require Authentication**), and make sure the host firewall allows that port.
- **Failed Only shows authentication failures**: verify the client's username and password match the instance settings.
- **Failed Only shows private target, SMTP port, or UDP association limit rejections**: inbound proxies block localhost and private network destinations (except the SIM's carrier-assigned private DNS on port `53`) and standard SMTP ports (`25` / `465` / `587`) by default, and cap each SOCKS5 instance at `128` concurrent UDP associations. Restarting interrupts calls and proxies. If your APN requires internal access or different limits, wait until idle, update [`inbound_proxy`](/en/reference/config-file/#inbound_proxy) in `config.yaml`, and restart nSIM.

## Proxy Instance Shows Rejecting New Connections

If transfers continue, check whether you’ve reached the quota. Blocking new connections leaves existing transfers on the line and may delay recovery redials.

A nonempty `quota_blocked` explains which quota is blocking new connections. The instance stays **Running** and existing connections remain open, while all new connections are refused (an exhausted instance quota always rejects new connections; an exhausted SIM limit rejects them when **Stop New Proxy Connections When Used Up** is enabled).

- **Restore access immediately**: open **Traffic and Quotas** in the instance details—or **Data Limit** on the **SIM** tab—and raise or delete the limit (see [View Data Usage and Set Data Limits](/en/guides/devices/traffic-quota/)).
- **Avoid overage charges**: leave the limit as is; access resumes automatically when the next billing cycle starts.

## Proxy Instance Shows Fake-IP DNS Hijack Detected

When a proxy instance row displays **Blocked N Fake-IP target (198.18.0.0/15)** / **Blocked N Fake-IP targets (198.18.0.0/15)** (`fake_ip_rejected`, counted since the instance started) and its details show **Fake-IP DNS Hijack Detected**, an upstream proxy client or transparent router (such as Clash or Mihomo in Fake-IP mode) resolved a domain into a synthetic `198.18.0.0/15` (RFC 2544) address before sending the connection to nSIM. Fake-IP addresses exist only inside that local client's mapping table and cannot traverse a real cellular network.

- **Send hostnames to nSIM instead of Fake-IPs**: configure your client to use remote DNS over the proxy (for example, `socks5h://` or SOCKS5 "resolve hostnames through proxy", or HTTP `CONNECT` with domain names).
- **Bypass Fake-IP on the client or router**: disable Fake-IP mode (switch to real-IP / redir-host DNS) for traffic routed to nSIM, or add a bypass rule so connections targeting the nSIM proxy do not use Fake-IP DNS responses.

## Pages Stall After Connecting or Effective MTU Warns Below 1280 B

If small requests (such as IP checks) succeed through an inbound proxy while large HTTPS pages or TLS handshakes stall, open the proxy instance details and check **Effective MTU** (`effective_mtu`, shown when known; also visible under **Status › Details › Data Connection › MTU** on the device page).

- **Path MTU mismatch**: userspace cellular links clamp TCP MSS automatically based on the negotiated MTU. If an extra VPN or tunnel sits between your client and nSIM, lower the client tunnel's MTU/MSS so packets do not fragment and drop.
- **Effective MTU warns below `1280 B`**: IPv6 requires a minimum link MTU of `1280` bytes, so a carrier session negotiated below `1280 B` can break IPv6 traffic.

  :::caution
  Changing **IP Type** immediately rebuilds the SIM's mobile data connection (about 10–20 seconds) and interrupts active proxy connections on that SIM. Wait until the line is idle before changing it.
  :::

  When idle, open **SIM › Advanced › Mobile Data Network** on the device page, test **IPv4 Only** under **IP Type**, or verify the carrier **APN** settings.

## Proxy Check Shows an IP Not Belonging to This SIM

Compare addresses within the same family. Only a new public address within that family confirms rotation. An IPv4 result and an IPv6 result cannot be compared directly.

1. **Test directly with `curl` to rule out client-side bypass** (many apps and terminals ignore system proxy settings; replace `nsim.example.com`, credentials, and port with your own):

   ```bash
   # SOCKS5 instance (socks5h resolves DNS through the proxy)
   curl --proxy socks5h://user01:secret@nsim.example.com:10800 https://cloudflare.com/cdn-cgi/trace

   # HTTP instance
   curl --proxy http://user01:secret@nsim.example.com:10800 https://cloudflare.com/cdn-cgi/trace
   ```

   Compare `ip=` in the output with **Public IPv4 / Public IPv6** under **Network** on the device page (see [Route Other Apps Through a SIM](/en/guides/proxy/card-proxy/)). If `curl` returns the SIM's IP, your client is bypassing the proxy or routing around it via split rules.
2. **Connected to the wrong instance port**: under **Proxy › Inbound Proxies**, check which SIM is listed under **Online through …** for that port.
3. **SIM has IPv6-only egress**: when **Public IPv4** on the device page reads `--`, visiting an IPv4-only IP check site falls back to your local default route. Test with an IPv6-capable check endpoint instead.

## VoWiFi Not Established Because No Egress Is Available

Check the reason for this SIM first. Confirm eligibility for carrier restrictions, or wait for the next retry after a temporary registration failure. Neither case calls for adding nodes first.

Under **Proxy › Outbound Proxies**, nSIM never falls back to a direct connection when no usable egress exists; the exact reason appears under the SIM (if the host is physically in the SIM's home country, no node is needed and egress defaults to **Auto · Local direct**):

| Reason | Fix |
| --- | --- |
| "No available nodes in `<country>`" | Import usable nodes in that country, or switch to **Nodes in another country**. If your host is physically in that country, set **Region** correctly under **Settings › Managed Devices**. |
| "Nodes in `<country>` are unavailable, waiting for recovery" or "Pinned node “X” is unavailable, waiting for recovery" | nSIM rechecks automatically every 5 minutes and establishes VoWiFi once a node recovers. To restore immediately, click **Change Node**, **Change Egress**, or import new nodes. |
| "Pinned node “X” is unavailable" | The pinned node was deleted, disabled, or its exit country has not been detected yet. Click **Change Node**, **Reset to Auto**, or **Use Country Setting**. |
| "Nodes in `<country>` require the proxy kernel" or "Pinned node requires the proxy kernel" | Non-SOCKS5 nodes require the proxy kernel. Click **Proxy Kernel** to download and install it. |
| "Unable to identify home country" | The home country has not been identified yet. Wait a moment and refresh, or click **Set Egress for This SIM** to choose an egress manually. |

Once you add nodes, install the kernel, or change the egress, nSIM immediately brings VoWiFi up with no restart required. For setup instructions, see [Configure VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/).

## Node Check Shows Unavailable

Open **Proxy › Outbound Proxies › Nodes**, select the node, and check **Status** and **Last Failure**:

- **UDP forwarding not enabled**: VoWiFi relies on UDP. For SOCKS5 nodes, UDP forwarding (`UDP ASSOCIATE`) must be enabled on the proxy server.
- **Shows Needs Kernel or Unsupported**: for **Needs Kernel**, [install the proxy kernel](/en/guides/proxy/install-proxy-kernel/). **Unsupported** means the proxy kernel does not support that node's protocol or parameters—use a different node.
- **Node itself is unreachable, expired, or subscription DNS failed**: check that the upstream proxy service is alive. If the node came from a subscription using custom DoH, verify the **Node Domain Resolution** servers in the subscription details are reachable.

After fixing the issue, click **Check** under **Connectivity** in the node details to confirm recovery.

## Proxy Kernel Download Fails

Check **Last Download Failure** under **Settings › Proxy Kernel**:

- **Direct GitHub access blocked or all mirrors failing (most common)**: run a **Speed Test** under **Settings › GitHub Mirrors** (see [Speed Up GitHub Downloads](/en/guides/proxy/github-mirror/)), move a working mirror to the top and save, or enter a working mirror prefix manually. Alternatively, import one working SOCKS5 node first—downloads prefer available nodes. Then return to **Settings › Proxy Kernel** and click **Download Again**.
- **Kernel was deleted manually earlier**: deleting the kernel disables automatic downloads. Click **Download Kernel** under **Settings › Proxy Kernel** to restore it.
- **Partition holding `data/` is mounted `noexec`, preventing the downloaded kernel from executing**:
  - **How to check**: run `findmnt -T /opt/nsim/data` (or `mount | grep noexec`) on the host and look for `noexec` in `OPTIONS` (some NAS shared folders and separate mounts add it by default).
  - **How to fix**: remove `noexec` from that mount (edit `/etc/fstab` to drop `noexec`, then run `mount -o remount,exec <mount-point>`), or move `/opt/nsim/data` to a regular local partition (such as an `ext4`, `xfs`, or `btrfs` path on the system disk), update your Docker volume path, restart, and click **Download Again**.

## Subscription Fails to Load or Refresh

Distinguish nodes with the same name by source and test time. A failed refresh may still show earlier health results. Confirm a successful refresh before checking whether a pinned node was removed.

A failed refresh never wipes existing nodes. Open the subscription and check **Status › Last Refresh Failed**:

- **Returns `403`**: some providers require enabling subscription access or regenerating the URL in their web portal first. Once updated, click **Refresh Now**.
- **Auto Refresh shows "Paused · N consecutive failures"**: fix the subscription URL or network, then click **Refresh Now**; one successful refresh resumes automatic updates.
- **Warns that too many nodes (more than half) would be removed**: this safeguard prevents accidental mass deletion. If your provider genuinely trimmed the node list, click **Refresh Now**, then click **Refresh Anyway** in the confirmation dialog.
- **Warns that the subscription URL points to localhost or a private LAN address**: if you run a local subscription converter (such as Sub-Store) on localhost or your LAN (for example, `nsim.example.com`), allow private subscription URLs in `config/config.yaml` and restart nSIM (see [Subscription Limits and Formats](/en/guides/proxy/import-subscription/#subscription-limits-and-formats)):

  ```yaml
  upstream_proxy:
    allow_private_subscription: true
  ```

## VoWiFi Disconnects on Multiple SIMs at Once

SIMs sharing an exit establish tunnels in batches. Others may queue while one connects. Watch registration progress before reconnecting every SIM again.

Check from highest probability to lowest:

1. **Shared outbound node jitter, provider outage, or home ISP drop (most common)**: multiple SIMs often share the same nodes or home internet link. Check **Proxy › Outbound Proxies › Nodes** to see if nodes went **Unstable** or **Unavailable** in bulk, check whether your home connection recently redialed, or switch to a node with lower jitter.
2. **Unstable UDP forwarding, MTU fragmentation loss, or double-proxying on a side router**: VoWiFi tunnels use UDP. Severe UDP packet loss, MTU-induced fragmentation drops, or a soft/side router wrapping nSIM's outbound node traffic inside another proxy layer can cause multiple SIMs to time out keepalives together. Use a node with reliable native UDP support and bypass nSIM's node traffic on any side router to avoid nested proxies.
3. **Proxy kernel restarting unexpectedly**: open **Settings › Proxy Kernel** and check **Runtime Status** for "Restarted automatically N times" or **Last Error**. If errors appear, inspect misconfigured nodes or update the kernel.
4. **Additional check—a LAN device periodically advertising changing IPv6 prefixes (RA)**: if your nodes, broadband, and kernel all look healthy yet every VoWiFi tunnel using the proxy kernel drops together on a fixed cadence (for example, every few dozen minutes), a LAN device (such as certain smart speakers, routers, or containers) may be broadcasting changing IPv6 router advertisements, adding or removing host IPv6 addresses and causing the proxy kernel to reset all connections.
   - **How to check**: run `ip -6 monitor addr` on the host and watch whether IPv6 address changes coincide with the simultaneous drops.
   - **How to fix**: locate and disable the rogue announcer on your LAN, or reject that prefix on the host's network interface (for example, under `systemd-networkd`, add `PrefixDenyList=<unexpected-prefix>` in the interface's `[IPv6AcceptRA]` section; on NetworkManager or a router OS, filter that RA prefix on the interface).

## Kernel Downloads, Subscription Refreshes, and Node Checks All Fail

This is usually caused by `HTTP_PROXY` or `HTTPS_PROXY` environment variables set in nSIM's runtime environment (commonly in Docker Compose `environment`, a systemd unit file, or shell config).

nSIM chooses per-purpose and per-SIM routing—selecting outbound nodes, GitHub mirrors, or direct connections independently. Global proxy environment variables hijack part of those requests onto a single proxy and break them. Remove `HTTP_PROXY` and `HTTPS_PROXY` and restart nSIM; when you need proxy access, import outbound nodes or configure [GitHub Mirrors](/en/guides/proxy/github-mirror/) in the web UI instead.
