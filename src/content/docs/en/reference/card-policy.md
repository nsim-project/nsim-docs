---
title: SIM Policy
description: How the four SIM policy switches take effect, per-ICCID storage rules, and IP Type and APN configuration.
sidebar:
  order: 3
---

SIM policy controls whether a SIM turns on the cellular radio, brings up mobile data, and which calling path it uses. You will find it under the **Network & Calls** section on a device's **SIM** tab (**Calls** on a card reader). For step-by-step setup, see [Enable or Disable Mobile Data](/en/guides/devices/card-data/).

## Storage Rules

A modem may register before nSIM takes control. On supported firmware, **Boot in Airplane Mode** takes effect after a restart and persists after management ends. Generic Linux MBIM modems can stay registered during VoWiFi. Windows may connect independently. For overseas SIMs see [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/).

**Check saved switches first.** Turning off **Airplane Mode** stops VoWiFi and restores **Mobile Data** and **VoLTE**, which may trigger immediate charges. Turning it on interrupts cellular calls, data and proxies using the SIM. The tables assume a modem with radio control.

| Aspect | Rule |
| --- | --- |
| Saved per SIM | Policies are stored by ICCID, not tied to a modem. Moving a SIM to another modem carries its policy over; inserting a different SIM applies that SIM's own policy |
| Multi-profile eSIM | Each eSIM profile has its own ICCID and policy. You can configure inactive profiles ahead of time so their settings take effect as soon as you switch |
| New SIM defaults | **Airplane Mode** and **VoLTE** on, **VoWiFi** and **Mobile Data** off. VoLTE only takes effect outside **Airplane Mode** |
| SIM error or removal | nSIM tries to turn the radio off while the SIM or its policy is unknown and reapplies the policy after identification |
| Offline device | The **SIM** panel is read-only. Check the inactive profile’s details for whether its policy can be saved |

SIM policies follow the SIM. The [external profile and backup IMEI](/en/guides/devices/terminal-identity/) stay with the managed device. The same SIM can use a different profile in another modem.

## The Four Switches

Each switch saves its state independently — toggling one never alters the saved value of another. **Airplane Mode** is the master cellular radio switch: VoWiFi takes effect only when **Airplane Mode** is on, whereas **Mobile Data** and **VoLTE** take effect only when **Airplane Mode** is off.

| Switch | Active When | Effect When Active |
| --- | --- | --- |
| **Airplane Mode** | Depends on modem support | Tries to turn the radio off when enabled. Generic Linux MBIM modems may keep it on during VoWiFi. Disabling it allows network registration |
| **VoWiFi** | **Airplane Mode** is on | Connects to the carrier's ePDG over the host network for voice and SMS |
| **Mobile Data** | **Airplane Mode** is off | Establishes a cellular data connection, which can back an inbound proxy |
| **VoLTE** | **Airplane Mode** is off | Host voice and SMS require compatible Qualcomm QMI hardware with QMAP. Linux kernel support is verified. Apple Silicon with an EC20 has been tested for registration. See [platform support](/en/reference/platform-support/) |

You can save inactive switches in advance. Their saved settings apply immediately when you change **Airplane Mode**. The controls lock for a few seconds during switching. If the change fails, the original state remains. See [Three Ways to Make Calls](/en/concepts/call-types/).

Common switch combinations:

| Switch Combination | Cellular Radio | Available Capabilities | Billing Notes |
| --- | --- | --- | --- |
| **Airplane Mode** on, **VoWiFi** off | Off | Standby | Fixed plan fees may still apply |
| **Airplane Mode** on, **VoWiFi** on | Off, possibly on with generic Linux MBIM | Calls and SMS over the host network | MBIM may still allow roaming. Calls and SMS follow plan rates |
| **Airplane Mode** off, **Mobile Data** off | On | Cellular registration for calls and SMS | nSIM does not start ordinary mobile data. Registration abroad may incur roaming fees |
| **Airplane Mode** off, **Mobile Data** on | On | Registered with active data connection (usable as an inbound proxy egress) | Uses cellular data; abroad counts as roaming data (blocked by default while roaming on uniquely bound managed Windows WWAN adapters until explicitly allowed on the device page). This block does not apply to WinUSB |

## VoWiFi Egress and Mobile Data Network

Changing the IP type can rebuild the connection and interrupt proxies using this SIM.

- **VoWiFi Egress** (in **Network & Calls**): Selects the outbound path used when establishing VoWiFi for this SIM. See [Configure Egress Nodes for VoWiFi](/en/guides/proxy/vowifi-egress-nodes/).
- **IP Type** (under **SIM › Advanced › Mobile Data Network**): Choose **Automatic** (default), **Dual Stack**, **IPv4 Only**, or **IPv6 Only**. Picking a fixed IP type rebuilds the device's data connection immediately, which takes about 10–20 seconds. **Automatic** picks based on carrier parameters and roaming status (defaulting to dual stack for unlisted carriers). Roaming is determined by comparing the SIM's home country against **Settings › Managed Devices › Region**, or against the connected network's country when no region is set.
- **APN** (under **SIM › Advanced › Mobile Data Network**): Defaults to **Automatic**. When left empty, nSIM detects the APN automatically and displays the active value as **Automatic · Now `<apn>`** once read. Saving a custom APN applies the next time **Mobile Data** is enabled; clearing and saving restores automatic detection.

## SIMs in Card Readers

After enabling VoWiFi, the SIM may still be waiting for an exit or registration. If the carrier restricts the SIM, confirm the restriction has been lifted before reconnecting it.

USB smart card readers have no cellular radio, so their SIM policy exposes only the **VoWiFi** switch, located on the reader's **Status** tab and under **Calls** on the **SIM** tab.
