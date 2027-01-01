---
title: Set the External Terminal Identity
description: Choose a default profile, override it or set a backup IMEI on a modem or reader, and verify the identity after reconnecting.
sidebar:
  order: 10
---

Set the global default once to use the same model across devices. For a different identity on just one modem or reader, edit that device.

## Choose a Default Profile

:::caution
If you’re using a custom profile, saving a built-in profile clears `manufacturer`, `model`, `android_version`, and `build`. Back up your [configuration file](/en/reference/config-file/) first to keep these values.
:::

Open **Settings › Managed Devices › Default Terminal Profile** and search by brand, model, model code, or TAC. The default is iPhone 18 Pro Max. The 34 built-in profiles cover 8 Apple iPhone, 18 Samsung Galaxy, and 8 Google Pixel models.

Changing **Default Terminal Profile** applies immediately to new connections on devices without a per-device override **without dropping active calls or registrations**. When active VoWiFi or host-side VoLTE sessions inherit the global default, both the setting row subtitle and the save notification show how many active sessions require reconnecting to switch.

When starting an IMS session, nSIM picks the SIP User-Agent for the active profile. Apple uses an iOS format. Google Pixel and Samsung Galaxy each have their own rules. You don’t need to enter anything manually. Passing more specific Apple identifiers through for individual carriers is currently unsupported. For experimental [Carrier eSIM Transfer](/en/guides/devices/esim-transfer/), an active Apple/iOS profile automatically falls back to a standard Android flagship profile strictly inside ODSA without affecting VoWiFi, VoLTE, or eSIM download TAC (you can still override it per request in the transfer dialog); changing the global or per-device profile also clears cached ODSA session tokens for affected SIMs.

## Override One Device

Saving in the web UI keeps only one override mode. To pin both a model and a fallback IMEI, use the configuration file or the API.

Open the **Modem** or **Card Reader** tab in device details. Under **External Terminal Identity**, choose an **Identity Mode**.

| Goal | Option |
| --- | --- |
| Remove the override and follow future global changes | **Follow Global Default Profile** |
| Keep one model on this device only | **Specify Built-in Profile**, then choose a profile and save |
| Supply your own backup value | **Enter 15-Digit Backup IMEI**. Only the IMEI field appears. Saving uses the global profile |

To pin the model as well as supply a backup IMEI, include `terminal_profile` in the [modem](/en/reference/config-file/#devices) or [reader](/en/reference/config-file/#readers) entry in `config.yaml`. With the API, choose `custom_imei` and submit both `configured_imei` and `terminal_profile`.

Use only a backup IMEI from your own device. The UI accepts spaces and hyphens. The file and API require exactly 15 digits without separators. The value must pass the Luhn check. All zeros and 16-digit IMEISV values are invalid. If you leave it blank, nSIM derives a stable value from the model’s TAC (Type Allocation Code) and the current SIM identity. It can change when you swap SIMs.

## Verify the Active Identity

Under **Current External Identity**, check **Active Profile**, **Identity Source**, and **Effective External IMEI**. These values apply to nSIM-managed VoWiFi, host-side VoLTE, and related services. Native VoLTE in modem firmware uses the hardware IMEI independently. Changing the external identity leaves the hardware IMEI and [local device associations](/en/concepts/devices-and-cards/) intact. Mask numbers before sharing screenshots.

Active sessions keep the identity they started with. **Reconnecting interrupts calls.** Let the session reconnect naturally or wait until the call ends before reconnecting.

If the identity is unavailable, check that nSIM can read the SIM, then verify the backup IMEI and profile. If a custom model lacks a usable TAC, choose a built-in profile with a TAC or supply your own valid backup IMEI. Invalid configuration never causes nSIM to substitute the hardware IMEI.
