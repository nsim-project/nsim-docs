---
title: Signal Present but No Mobile Data
description: Troubleshoot missing mobile data on an online modem, registration denials, endless network searches, and private-network SIMs reconnecting every 30 minutes.
sidebar:
  order: 3
---

When diagnosing data connections, check the status banner and **Details** on the device's **Status** tab alongside **Network & Calls** on the **SIM** tab. See [Device Status and Indicators](/en/reference/device-status/) and [SIM Policy](/en/reference/card-policy/) for full state descriptions.

## Newly Inserted SIM Has No Network

To keep overseas SIMs intended for VoWiFi from registering locally and racking up roaming charges the moment they are inserted, nSIM enables **Airplane Mode** by default for every new SIM.

To let the SIM connect to cellular data, open the **SIM** tab, turn off **Airplane Mode** under **Network & Calls**, and turn on **Mobile Data**. See [Enable or Disable Mobile Data on a SIM](/en/guides/devices/card-data/) for steps and billing notes.

## SIM Using VoWiFi Has No Mobile Data

This is expected. VoWiFi runs only while the cellular radio is off, so a single SIM cannot use VoWiFi and cellular mobile data at the same time; see [Three Ways to Make Calls](/en/concepts/call-types/).

## Registered, but Banner Says Voice and SMS Only

Check the most common causes in order:

- **Mobile Data switch is off** (the banner tag shows **Mobile Data off**): open the **SIM** tab and enable **Mobile Data**. If the switch group shows "Not applied: …", clear the blocking condition first (for example, confirm **Airplane Mode** is off).
- **Region not set, so IP type was not matched automatically**: open **SIM › Advanced** and check the subtitle under **IP Type**. If it says "No region selected; current settings kept", open **Settings › Managed Devices** and select your **Region**.
- **Roaming network assigns only IPv4 or only IPv6**:

  :::caution
  Changing **IP Type** tears down and rebuilds the data connection immediately, interrupting proxy and internet traffic on this SIM for about 10–20 seconds.
  :::

  If the visited network supports only one IP family, switch **IP Type** under **SIM › Advanced** to **IPv4 Only** or **IPv6 Only** and test each.

- **Wrong APN preventing data dial-up**: under **SIM › Advanced**, open **APN**, enter the carrier's APN, and click **Save**. APN changes take effect the next time Mobile Data starts—return to the **SIM** tab and toggle **Mobile Data** off and back on. Check the active APN, IP protocol, and assigned address under **Data Connection** on **Status › Details**.
- **Plan does not include data in the current region**: confirm the plan has a data allowance and that international data roaming is enabled with the carrier.

:::tip[Rotate IP button disabled?]
**Rotate IP** requires an active mobile data connection. Wait until the banner reads **Data connected** with **Mobile Data on** before clicking it.
:::

## Banner Shows Registration Denied

The network explicitly rejected this SIM's registration request. Check from lowest effort to highest:

1. **Restore automatic network selection**: click **Network Selection** next to the banner on the **Status** tab to open **Carrier Network Selection**. If the modem was manually locked to a carrier, click **Restore Automatic Selection**.
2. **Verify SIM status and roaming**: confirm the account is active with sufficient balance and that the plan permits roaming in your current region.
3. **Cross-check in a regular phone**: if everything above looks right, test the SIM in an ordinary phone to rule out a damaged card or carrier-side block.

## Stuck on Searching for Network or Not Registered

- **Manually locked to an out-of-range carrier**: once locked manually, the modem will not switch back even if signal drops completely. Open **Carrier Network Selection** and click **Restore Automatic Selection**. To see nearby networks, click **Scan for Networks** (takes 1–3 minutes).
- **Loose antenna or weak signal**: tighten the modem's antenna connectors or move the modem closer to a window with fewer obstructions.

## Data Connected, but Inbound Proxy Rejects Connections

On dual stack, test with the address family that actually works. After switching SIMs, wait for the new connection and disregard public IP checks from the previous line. Recovery may wait for active proxy transfers to finish before redialing.

When mobile data is up yet an inbound proxy refuses new connections, the usual cause is a depleted data limit. Check current-cycle usage under **Data Limit** on the **SIM** tab (or **Traffic and Quotas** in the proxy instance details); see [View Data Usage and Set Data Limits](/en/guides/devices/traffic-quota/). For other proxy failures, see [Proxy Won't Connect or Wrong Egress](/en/troubleshooting/proxy/).

## Private-Network or Zero-Rated SIM Reconnects Every 30 Minutes

nSIM periodically probes each SIM's public egress IP. If probes fail continuously, nSIM assumes the data session is wedged and redials automatically (up to once every 30 minutes per device). Private-APN, IoT, and walled-garden SIMs cannot reach the public internet and can trigger false redials.

Edit `config/config.yaml`, add `disable_public_ip_redial: true` under that modem's `devices` entry, and restart nSIM:

```yaml
devices:
  - id: ec25-1234
    modem_imei: "<hardware-imei>"
    disable_public_ip_redial: true
```

The **Public IPv4** / **Public IPv6** fields on the device page will stay empty, and nSIM will stop redialing the connection on failed probes.
