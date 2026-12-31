---
title: Signal Present but No Mobile Data
description: Troubleshoot missing mobile data on an online modem, registration denials, endless network searches, and private-network SIMs reconnecting every 30 minutes.
sidebar:
  order: 3
---

When diagnosing data connections, check the status banner and **Details** on the device's **Status** tab alongside **Network & Calls** on the **SIM** tab. See [Device Status and Indicators](/en/reference/device-status/) and [SIM Policy](/en/reference/card-policy/) for full state descriptions.

## Newly Inserted SIM Has No Network

Check that the modem and plan support data here. Readers have no cellular data. New SIMs default to **Airplane Mode**, but may register before nSIM takes control. On generic Linux MBIM modems the switch alone cannot confirm radio state.

Turning off **Airplane Mode** stops VoWiFi and restores the saved **Mobile Data** setting. Data and roaming charges may start immediately. If registration is acceptable, turn off **Airplane Mode** under **SIM › Network & Calls** and enable [mobile data](/en/guides/devices/card-data/) if needed.

## SIM Using VoWiFi Has No Mobile Data

On modems with radio control, [VoWiFi and mobile data normally use different modes](/en/concepts/call-types/). Use another modem for data if you need to keep a call connected.

## Registered, but Banner Says Voice and SMS Only

- **Mobile Data is off.** Check plan rates before enabling **Mobile Data** on the **SIM** tab.
- **Roaming data blocked by default on Windows.** On a uniquely bound managed Windows WWAN adapter, nSIM blocks cellular data while roaming even when **Mobile Data** is enabled. Allowing roaming data may incur high charges; after checking carrier rates, click **Temporarily Allow Data Roaming** on the device page and confirm (applies only to the current SIM and session). Clicking **Revoke Temporary Access** disconnects roaming data immediately while keeping saved **Mobile Data** preferences.
- **AT commands work on Linux but data fails.** Check the [EC200U firmware, USB ID and adapter driver](/en/reference/supported-modems/). Changing IP type interrupts data. Wait until idle before trying **IPv4 Only**.
- **No COM port on Windows.** A uniquely matched Mobile Broadband interface may still appear as `mbn`. Keep a working system driver.
- **Windows detects only a COM port.** In WWAN mode, check that `WwanSvc` is running and a WWAN adapter uniquely matches this modem (a COM port alone cannot provide WWAN data; when no adapter is uniquely bound, nSIM will not blindly disconnect unknown system interfaces and shows a notice, while Windows may still connect independently). If the modem's USB interfaces instead report Code 28 in Device Manager, open **Settings › Managed Devices › Windows WinUSB Driver Setup** and select **Bind Inbox WinUSB Driver** to use experimental userspace USB data (note that WinUSB userspace USB follows nSIM's **SIM Policy** directly without Windows WWAN Guard).
- **QMI mode change fails in Linux Docker.** Under the default `usb.transport_mode: auto`, modems already bound to host Linux kernel drivers stay on the kernel path, where a read-only `/sys` can block ordinary data and proxies (the USB recovery mount does not resolve this; prefer [native Linux](/en/reference/platform-support/)). Modems without a bound host kernel driver (or explicitly configured with `usb.transport_mode: userspace`, which detaches the host kernel driver and interrupts active connections) use userspace USB over `/dev/bus/usb` instead.
- **Region not set, so IP type was not matched automatically**: open **SIM › Advanced** and check the subtitle under **IP Type**. If it says "No region selected; current settings kept", open **Settings › Managed Devices** and select your **Region**.
- **Roaming network assigns only IPv4 or only IPv6**:

  :::caution
Changing **IP Type** or cycling **Mobile Data** rebuilds the connection and interrupts internet access and proxies. Wait until idle.
  :::

  If the visited network supports only one IP family, switch **IP Type** under **SIM › Advanced** to **IPv4 Only** or **IPv6 Only** and test each.

- **Wrong APN preventing data dial-up**: under **SIM › Advanced**, open **APN**, enter the carrier's APN, and click **Save**. APN changes take effect the next time Mobile Data starts—return to the **SIM** tab and toggle **Mobile Data** off and back on. Check the active APN, IP protocol, and assigned address under **Data Connection** on **Status › Details**.
- **Network permanently rejected data dial**: if **Connection Stability** (**Mobile Data** track) or device status shows **Network permanently rejected data dial**, the carrier permanently refused the data session and nSIM paused automatic redialing. Verify your data allowance, roaming permissions, and APN, then toggle **Mobile Data** off and back on under the **SIM** tab.
- **Plan does not include data in the current region**: confirm the plan has a data allowance and that international data roaming is enabled with the carrier.

Rotating the IP disconnects active data and proxies. Confirm the data connection is up and wait until idle before using **Rotate IP**.

## Banner Shows Registration Denied

Switching networks can interrupt service and incur roaming fees. Check the account, plan and permitted carriers before changing selection.

1. **Restore automatic network selection**: click **Network Selection** next to the banner on the **Status** tab to open **Carrier Network Selection**. If the modem was manually locked to a carrier, click **Restore Automatic Selection**.
2. **Verify SIM status and roaming**: confirm the account is active with sufficient balance and that the plan permits roaming in your current region.
3. **Cross-check in a regular phone**: if everything above looks right, test the SIM in an ordinary phone to rule out a damaged card or carrier-side block.

## Stuck on Searching for Network or Not Registered

- **Locked to a missing network.** Changing networks may interrupt service and incur roaming charges. If the selected carrier is out of range, open **Carrier Network Selection** and click **Restore Automatic Selection**.
- **Loose antenna or weak signal**: tighten the modem's antenna connectors or move the modem closer to a window with fewer obstructions.

## Data Connected, but Inbound Proxy Rejects Connections

On dual stack, test with the address family that actually works. After switching SIMs, wait for the new connection and disregard public IP checks from the previous line. Recovery may wait for active proxy transfers to finish before redialing.

When mobile data is up yet an inbound proxy refuses new connections, the usual cause is a depleted data limit. Check current-cycle usage under **Data Limit** on the **SIM** tab (or **Traffic and Quotas** in the proxy instance details); see [View Data Usage and Set Data Limits](/en/guides/devices/traffic-quota/). For other proxy failures, see [Proxy Won't Connect or Wrong Egress](/en/troubleshooting/proxy/).

## Private-Network or Zero-Rated SIM Reconnects Every 30 Minutes

On a restricted SIM, 8 consecutive failed public IP checks may trigger redialing. Such redials are at least 30 minutes apart.

Restarting interrupts calls and proxies. Once you confirm the restriction, add the following line alongside `id` in the affected modem’s `devices` entry in `config/config.yaml`. Restart when idle.

```yaml
disable_public_ip_redial: true
```

This only disables redial after failed public IP checks. Public IPv4 or IPv6 results may still appear.
