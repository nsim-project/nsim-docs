---
title: Prevent Roaming Charges
description: Safe SIM insertion order for overseas SIMs, keeping the radio off for VoWiFi-only use, and what different hardware can and cannot prevent.
sidebar:
  order: 3
---

When an overseas SIM sits inside a local cellular modem, turning on the radio can let it register on a local carrier automatically, triggering roaming registration or daily roaming passes. nSIM does not have a separate "block roaming" toggle—**the core safeguard is keeping Airplane Mode enabled at all times** so the SIM handles calls and SMS strictly over VoWiFi.

## What This Cannot Prevent

Changing the external profile leaves the cellular radio settings unchanged. Neither the roaming icon nor VoWiFi registration rules out roaming charges.

Before inserting an overseas SIM, check whether your hardware has either of these hard limitations:

- **Generic MBIM modems do not turn off the cellular radio while running VoWiFi**: Running VoWiFi with an overseas SIM in an MBIM modem still carries a risk of registering on a local roaming network. To keep the radio strictly off for VoWiFi-only use, use a [USB card reader](/en/guides/devices/card-reader/) or a Qualcomm QMI modem instead.
- **Non-Quectel modems or firmware without Boot in Airplane Mode keep the radio on for several seconds on every boot**: After power-on, the modem boots before nSIM can attach and shut down the radio. That window is long enough for an overseas SIM to register on a roaming network, trigger charges, or receive welcome-to-roaming texts.

:::tip
If your overseas SIM only needs VoWiFi for SMS and calls and does not need mobile data, use a [USB card reader](/en/guides/devices/card-reader/). It has no cellular radio, so it cannot register on a roaming network.
:::

## Safe First-Time Insertion Order (Quectel Qualcomm Modems)

A brand-new modem ships with its radio enabled at power-on. If you insert an overseas SIM right away and power on the modem to manage it, those initial boot seconds are enough to trigger roaming registration. Write **Boot in Airplane Mode** to the modem and reboot it before inserting the overseas SIM:

1. **Leave the overseas SIM out first**: Plug in the Quectel Qualcomm modem with an empty SIM slot (or a local SIM you do not mind registering) and add it under **Settings › Managed Devices** (see [Manage a Modem](/en/guides/devices/adopt-modem/)).
2. **Wait for automatic configuration, then restart the modem**: About one minute after the device comes online, nSIM automatically writes **Boot in Airplane Mode** to supported Quectel modems. Check the **Devices** page to confirm there is no **Modem Settings Check** warning for **Boot in Airplane Mode** on this device, then open the device details and select **⋯** › **Restart Modem** so the setting takes effect.
3. **Insert the overseas SIM**: After the modem restarts and comes back online, insert the overseas SIM. When nSIM detects a new SIM for the first time, it enables **Airplane Mode** by default so the radio never turns on.

:::caution
Stopping management does not revert the **Boot in Airplane Mode** firmware setting. If you later move this modem into a router, laptop, or another program for normal cellular use, revert it first by following [Stop the Modem from Booting in Airplane Mode](/en/guides/deploy/uninstall/#stop-the-modem-from-booting-in-airplane-mode).
:::

## Verify the SIM Stays in Airplane Mode

1. Open the device's **SIM** tab and find the **Network & Calls** section.
2. Confirm **Airplane Mode** is enabled; turn on **VoWiFi** when you need SMS and calls.

When the **Status** tab banner shows **Airplane Mode** or **Airplane Mode · Connected via VoWiFi**, the cellular radio is off. **Mobile Data** and **VoLTE** do not take effect while Airplane Mode is on—see [SIM Policy](/en/reference/card-policy/) for how the switches interact.

## Built-In Safeguards in nSIM

On Qualcomm QMI modems that support **Boot in Airplane Mode**, nSIM adds several background safeguards:

- **Airplane Mode by default for new SIMs**: nSIM never turns on the radio automatically the first time it sees a SIM.
- **Radio off whenever state is uncertain**: If the SIM cannot be read, was recently swapped, or its SIM policy has not loaded yet, nSIM shuts the radio off first.
- **Periodic radio-state checks**: While a SIM's policy is set to Airplane Mode, nSIM periodically checks the radio state; even if you manually enable the radio with an AT command, nSIM turns it back off shortly afterward.
- **Immediate radio shutdown on hot removal**: Removing a SIM while running stops applying its policy and immediately turns off the radio (the saved SIM policy is preserved). Once another SIM is inserted, nSIM applies that new SIM's own policy.
- **Boot-in-Airplane-Mode check**: If **Boot in Airplane Mode** persists in the **Modem Settings Check** banner at the top of the **Devices** page, the modem firmware likely does not support or cannot read that setting—see [Device Status and Indicators](/en/reference/device-status/#modem-settings-check).
