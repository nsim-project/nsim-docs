---
title: SIM Policy
description: How the four SIM policy switches take effect, per-ICCID storage rules, and IP Type and APN configuration.
sidebar:
  order: 3
---

SIM policy controls whether a SIM turns on the cellular radio, brings up mobile data, and which calling path it uses. You will find it under the **Network & Calls** section on a device's **SIM** tab (**Calls** on a card reader). For step-by-step setup, see [Enable or Disable Mobile Data](/en/guides/devices/card-data/).

## Storage Rules

| Aspect | Rule |
| --- | --- |
| Saved per SIM | Policies are stored by ICCID, not tied to a modem. Moving a SIM to another modem carries its policy over; inserting a different SIM applies that SIM's own policy |
| Multi-profile eSIM | Each eSIM profile has its own ICCID and policy. You can configure inactive profiles ahead of time so their settings take effect as soon as you switch |
| Defaults for new SIMs | **Airplane Mode** is on, **VoWiFi** and **Mobile Data** are off (no cellular registration and no cellular data by default); **VoLTE** is on by default and takes effect once **Airplane Mode** is turned off |
| SIM error or hot removal | If a SIM cannot be read, was just swapped before its policy is confirmed, or is pulled out while running, nSIM turns the radio off immediately and restores the policy once a SIM is recognized again |
| When device is offline | All switches are read-only and cannot be changed |

SIM policies follow the SIM. The [external profile and backup IMEI](/en/guides/devices/terminal-identity/) stay with the managed device. The same SIM can use a different profile in another modem.

## The Four Switches

Each switch saves its state independently — toggling one never alters the saved value of another. **Airplane Mode** is the master cellular radio switch: VoWiFi takes effect only when **Airplane Mode** is on, whereas **Mobile Data** and **VoLTE** take effect only when **Airplane Mode** is off.

| Switch | Active When | Effect When Active |
| --- | --- | --- |
| **Airplane Mode** | Always | On: turns off the cellular radio (no network registration); Off: turns on the radio and registers on a cellular network |
| **VoWiFi** | **Airplane Mode** is on | Connects to the carrier's ePDG over the host network for voice and SMS |
| **Mobile Data** | **Airplane Mode** is off | Establishes a cellular data connection, which can back an inbound proxy |
| **VoLTE** | **Airplane Mode** is off | Places calls and sends SMS over the 4G cellular network |

You can toggle and save an inactive switch in advance — its saved state takes effect immediately when you flip **Airplane Mode**. Because VoWiFi only runs while the radio is off, a single SIM cannot use VoWiFi and mobile data at the same time; see [Three Ways to Make Calls](/en/concepts/call-types/) for why. Switching the radio takes a few seconds, during which the switch group is locked; if a switch fails, nSIM keeps the previous state and reports the reason.

Common switch combinations:

| Switch Combination | Cellular Radio | Available Capabilities | Billing Notes |
| --- | --- | --- | --- |
| **Airplane Mode** on, **VoWiFi** off | Off | Standby — neither cellular nor VoWiFi active | None |
| **Airplane Mode** on, **VoWiFi** on | Off | Voice and SMS over the host internet connection | No cellular usage; voice and SMS billed under carrier plan rules |
| **Airplane Mode** off, **Mobile Data** off | On | Registered on cellular network for voice and SMS | No cellular data used; abroad counts as roaming |
| **Airplane Mode** off, **Mobile Data** on | On | Registered with active data connection (usable as an inbound proxy egress) | Uses cellular data; abroad counts as roaming data |

## VoWiFi Egress and Mobile Data Network

- **VoWiFi Egress** (in **Network & Calls**): Selects the outbound path used when establishing VoWiFi for this SIM. See [Configure Egress Nodes for VoWiFi](/en/guides/proxy/vowifi-egress-nodes/).
- **IP Type** (under **SIM › Advanced › Mobile Data Network**): Choose **Automatic** (default), **Dual Stack**, **IPv4 Only**, or **IPv6 Only**. Picking a fixed IP type rebuilds the device's data connection immediately, which takes about 10–20 seconds. **Automatic** picks based on carrier parameters and roaming status (defaulting to dual stack for unlisted carriers). Roaming is determined by comparing the SIM's home country against **Settings › Managed Devices › Region**, or against the connected network's country when no region is set.
- **APN** (under **SIM › Advanced › Mobile Data Network**): Defaults to **Automatic**. When left empty, nSIM detects the APN automatically and displays the active value as **Automatic · Now `<apn>`** once read. Saving a custom APN applies the next time **Mobile Data** is enabled; clearing and saving restores automatic detection.

## SIMs in Card Readers

After enabling VoWiFi, the SIM may still be waiting for an exit or registration. If the carrier restricts the SIM, confirm the restriction has been lifted before reconnecting it.

USB smart card readers have no cellular radio, so their SIM policy exposes only the **VoWiFi** switch, located on the reader's **Status** tab and under **Calls** on the **SIM** tab.
