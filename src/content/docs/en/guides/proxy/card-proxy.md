---
title: Route Other Apps Through a SIM
description: Create a SOCKS5 or HTTP inbound proxy instance for a SIM so browsers or scripts on your LAN go online through that SIM's mobile data.
sidebar:
  order: 1
---

Creating a SOCKS5 or HTTP proxy instance for a SIM lets browsers, scripts, or other devices on your LAN send traffic out through that SIM's mobile data connection, appearing online with that SIM's IP address. The instance follows the device. After a SIM swap, check the new plan before resuming use.

This uses **Proxy › Inbound Proxies** (for external apps connecting in to reach the internet), which is separate from **Outbound Proxies** used as upstream exits for VoWiFi—see [Two Kinds of Proxy](/en/concepts/two-kinds-of-proxy/). Inbound proxies do **not** require the proxy kernel.

## Before You Begin

- The SIM has **Mobile Data** enabled and an active data connection—see [Enable or Disable Mobile Data for a SIM](/en/guides/devices/card-data/).
- If other machines on your LAN will connect to this proxy, make sure your host firewall allows the listen port you choose.

:::caution[Data counts toward this SIM's plan]
All traffic sent through a proxy instance consumes that SIM's mobile data allowance, which can be expensive on overseas or roaming SIMs. Consider setting a data limit on the SIM or proxy instance first—see [View Data Usage and Set Limits](/en/guides/devices/traffic-quota/).
:::

## Create a Proxy Instance

1. Open **Proxy › Inbound Proxies** and click **Add Instance**.
2. Fill in the general fields:
   - **Instance ID** (pre-filled; you can rename it to something memorable like `us-exit`, though it cannot be changed after saving) and an optional **Name**.
   - **SIM for Internet Access**: Choose the SIM whose mobile data you want to share.
   - **Protocol**: Choose **SOCKS5** or **HTTP**. When unsure, pick **SOCKS5**, which supports both TCP and UDP as well as remote DNS resolution.
   - **Listen Address** and **Listen Port** allow LAN access by default. Choose a loopback address for local use only. If a conflict appears, check the port and listening range indicated by the field hints.
3. **Record the password before saving**: **Require Authentication** is checked by default with username `nsim` and a randomly generated password. Click **Copy Password** (or set your own credentials) first, as the password is no longer shown in plaintext afterward.
4. Click **Save**. The instance appears in the list with status **Running**.

![Add Proxy Instance form showing Instance ID, SIM for Internet Access, Protocol, Listen Address, and Listen Port under General, with Require Authentication checked under Authentication](../../../guides/proxy/images/card-proxy/new-instance-form.png)

Authentication is enabled by default. You can disable it only for a loopback listener on the same host. SOCKS5 and HTTP send credentials in clear text. Use them only on your LAN or VPN and keep proxy ports off the public internet.

After saving, you can copy the read-only instance ID for client configuration. A lock icon indicates authentication is enabled.

## Configure Your Client

Assuming the nSIM host is at `nsim.example.com`, listening on port `10800`, with credentials `user01` / `secret`:

| Protocol | Client configuration |
| --- | --- |
| SOCKS5 | Server `nsim.example.com`, port `10800`, with username and password; enable remote DNS ("resolve hostnames through proxy") when available |
| HTTP | Proxy URL `http://user01:secret@nsim.example.com:10800` |

Enabling remote DNS over SOCKS5 sends domain lookups through the SIM's mobile network as well, so CDNs route based on the SIM's exit location and your local ISP DNS never sees the queried hostnames.

## Verify the Exit IP

1. On the **Devices** page, open the device and note its **Public IPv4** or **Public IPv6** under **Network**.
2. From another machine on your LAN, test the exit with `curl`:

   ```bash
   # SOCKS5 instance (socks5h resolves hostnames through the proxy)
   curl --proxy socks5h://user01:secret@nsim.example.com:10800 https://cloudflare.com/cdn-cgi/trace

   # HTTP instance
   curl --proxy http://user01:secret@nsim.example.com:10800 https://cloudflare.com/cdn-cgi/trace
   ```

3. Verify that `ip=` in the output matches the public IP from step 1 and `loc=` matches the SIM's exit country or region.

Compare IPv4 with IPv4 and IPv6 with IPv6 when checking or rotating the public address. Results from different address families cannot confirm a successful rotation.

If the reported IP does not match, see [Proxy Check Shows an IP Not Belonging to This SIM](/en/troubleshooting/proxy/#proxy-check-shows-an-ip-not-belonging-to-this-sim).

## Notes and Next Steps

| Topic | Details |
| --- | --- |
| Protocol differences | SOCKS5 supports TCP and UDP; HTTP supports TCP only (HTTPS uses CONNECT tunneling) |
| IPv6-only SIMs | **Public IPv4** shows `--` on the device page, and traffic through the instance can only reach IPv6-capable hosts |
| Docker deployments | Because nSIM runs with `host` networking, proxy ports bind directly on the host with no extra port mappings needed |
| Stopping or editing an instance | Stopping or restarting an instance, or saving changes to its listen address, port, or credentials, **immediately drops active connections** |

- **Inspect destinations, link diagnostics, and rate limits**: Open the instance details and **Traffic and Quotas** to inspect destination logs, configure max concurrent connections, bandwidth limits, and data quotas, or check live link diagnostics: A log row can group multiple connections. Check counts under **Destinations by Traffic**.
  - **Fake-IP DNS Hijack Detected** (also shown on the list row as **Blocked N Fake-IP target (198.18.0.0/15)** / **Blocked N Fake-IP targets (198.18.0.0/15)**, counted since the instance started) warns when an upstream router or client sends synthetic `198.18.0.0/15` Fake-IP destinations instead of real hostnames or public IPs.
  - **Effective MTU** (shown when reported; warns when below IPv6 minimum `1280 B`) displays the SIM's negotiated cellular MTU, with automatic TCP MSS clamping on userspace cellular links.
  - **Rejecting new connections: `<reason>`** appears on the list row when an exhausted instance quota—or an exhausted SIM data limit with **Stop New Proxy Connections When Used Up** enabled—refuses new connections while leaving active transfers open.
- **Outbound target and UDP limits**: By default, inbound proxies block connections targeting localhost or private networks (automatically allowing the SIM's carrier-assigned private DNS on port `53`) as well as SMTP ports (`25` / `465` / `587`), and cap each SOCKS5 instance at `128` concurrent UDP associations (`60`-second idle timeout). Restarting interrupts active calls and proxies. If a private APN needs internal access or different limits, wait until idle, update [`inbound_proxy`](/en/reference/config-file/#inbound_proxy) in `config.yaml`, and restart nSIM.
- **Change the exit IP**. Redialing interrupts active connections and the carrier may assign the same address. When idle, choose **Rotate IP** or schedule it through [Automation](/en/guides/system/automation/).
