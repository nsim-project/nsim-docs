---
title: How nSIM Identifies Devices and SIMs
description: Devices are tracked by IMEI and SIMs by ICCID; which settings follow the SIM vs. the device, why new SIMs start in Airplane Mode, and how roaming detection works.
sidebar:
  order: 1
---

In nSIM, a **device** (the modem or card reader plugged into your host) and a **SIM** (the physical SIM or eSIM profile inside it) each have their own identity. Knowing how these two layers separate makes it predictable which settings stay put and which follow along when you swap SIMs, replug USB hardware, or switch eSIM profiles.

## Devices Are Identified by IMEI, Not Interface Names

After a Linux reboot, hot-plug, or USB re-enumeration, kernel interface and serial port names often shift — yesterday's `wwan0` can become `wwan3`, and `ttyUSB2` can become `ttyUSB4`.

nSIM ignores those shifting OS names and identifies each modem by its factory-burned **IMEI**. When you replug a modem, nSIM recognizes the same hardware by IMEI and keeps its name, SMS conversations, and call log intact. In the UI, each device has two identifiers:

- **Device ID**: generated from the model and IMEI when first managed and fixed afterward; SMS messages and call logs are tied to it.
- **Name**: a friendly label for you, editable at any time.

A SIM inside a USB card reader also appears as a device, but card readers have no IMEI, so its Device ID is derived from the **card** instead (EID for an eSIM card, ICCID for a regular SIM). Moving the same card to a different USB card reader keeps it as the same device in nSIM. Card readers have no cellular radio and handle calls and SMS exclusively over VoWiFi.

## External Profiles and Local Device Identity

Changing a modem’s [external terminal identity](/en/guides/devices/terminal-identity/) leaves its hardware IMEI as its local identifier. nSIM recognizes a reader by the managed SIM, even if you move it to another USB port. Either device can have its own profile or backup IMEI.

Without a backup IMEI, the external IMEI depends on both the profile and the current SIM. Swapping SIMs can change that number, while keep-alive automations stay with the original SIM.

## Why New Hardware Must Be Managed Manually

Scanning reads hardware identifiers for **Settings › Managed Devices**. Firmware settings written when managing a modem, such as **Boot in Airplane Mode**, persist after management ends.

Managing a device lets nSIM open its control ports, toggle its cellular radio per SIM policy, and write required configuration. Because a host may also run `ModemManager`, OS dialers, or hold non-SIM smart cards like a YubiKey, explicit opt-in prevents nSIM from grabbing hardware in use by another program.

**Settings › Managed Devices** splits hardware into three sections:

- **Managed Devices**: modems and card readers currently managed by nSIM (offline ones remain listed here).
- **Other Devices**: modems and card readers detected on the host that are not yet managed.
- **Ignored Devices**: hardware you clicked **Ignore** on (modems are ignored by IMEI, card readers by name), so nSIM will not touch it again. Security keys such as YubiKeys are best marked **Ignore**.

## What Follows the SIM vs. What Follows the Device

Every SIM is identified by its **ICCID**. Each eSIM profile has its own ICCID, so nSIM treats every profile as a separate SIM.

| Follows the SIM (by ICCID) | Follows the Device (by modem / card reader) |
| --- | --- |
| SIM policy (**Airplane Mode**, **Mobile Data**, **VoWiFi** / **VoLTE** toggles) | Device name |
| VoWiFi egress rules | Modem connection method (AT / QMI / MBIM) |
| Per-SIM data limits | **Advanced Calling** switches |
| Pre-configured policy for inactive eSIM profiles | Low-level settings written to the modem (such as boot in Airplane Mode and USB audio) |

This split matches everyday SIM usage:

- Move a SIM from Modem A to Modem B, and its SIM policy and VoWiFi egress rule move with it automatically.
- Put a different SIM into the same modem, or switch to another eSIM profile, and the new card's own policy applies right away.
- Configure a policy on an inactive eSIM profile ahead of time, and it takes effect the instant you enable that profile.

## New SIMs Start in Airplane Mode

A new SIM or profile without a saved policy defaults to **Airplane Mode**. A SIM moved to another modem can immediately resume its saved radio and mobile data settings once recognized.

A modem may register before nSIM takes control at boot. Generic Linux MBIM modems can remain registered during VoWiFi and Windows may auto-connect. Readers have no cellular radio. Calls and SMS still follow the carrier’s rates. See [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/).

## Roaming Detection and Region

nSIM compares the **SIM's home country** against the host's **Region** (set under **Settings › Managed Devices**) to decide whether the SIM is roaming. If **Region** is not set, nSIM falls back to the country of the cellular network the SIM is registered on.

This affects two behaviors:

- **Mobile data IP type**: many carriers use IPv4/IPv6 dual stack at home but accept only IPv4 while roaming (forcing dual stack can cause data connections to fail). Once roaming is detected, nSIM picks the matching IP type from carrier settings automatically.
- **VoWiFi local direct**: when the SIM's home country matches the host's **Region**, VoWiFi connects directly over the host's network instead of routing through a proxy node — see [Local Direct](/en/concepts/vowifi-egress/#local-direct).

## Control Plane

Linux communicates over AT, QMI, or MBIM using matching kernel drivers (or userspace USB when no kernel driver is bound). On native Windows, nSIM supports either an AT serial port paired with a Windows WWAN adapter or userspace USB (AT / QMI / MBIM) via the inbox WinUSB driver; on native macOS, it uses userspace USB. See [Platform Support and Limitations](/en/reference/platform-support/).

## Related Pages

- [Manage a Modem](/en/guides/devices/adopt-modem/)
- [SIM Policy](/en/reference/card-policy/)
- [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/)
- [Manage SIMs with a USB Card Reader](/en/guides/devices/card-reader/)
- [Supported Modems and Hosts](/en/reference/supported-modems/)
