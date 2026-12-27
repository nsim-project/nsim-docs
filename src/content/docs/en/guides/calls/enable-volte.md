---
title: Enable VoLTE
description: Place HD voice calls and send SMS over a local 4G cellular network when your SIM has coverage.
sidebar:
  order: 2
---

When a SIM can receive its carrier's 4G signal locally, you can enable VoLTE to place HD voice calls and send or receive SMS directly over the cellular network. For how it compares to VoWiFi, see [Three Ways to Make Calls](/en/concepts/call-types/).

## Before You Begin

- Host-side VoLTE requires a compatible Qualcomm QMI modem with QMAP support for multiple data channels—verified on Linux with `qmi_wwan`, and available experimentally via userspace USB QMI/QMAP on driverless Linux hosts/containers, Windows (with WinUSB bound), and macOS. Traditional Windows WWAN (`wmbclass`), card readers, MBIM, and AT-only modems cannot provide it. Under Linux Docker's default `usb.transport_mode: auto`, a read-only `/sys` can still block QMAP setup on modems bound to host kernel drivers; prefer [native Linux](/en/reference/platform-support/) in that case. Host-side VoLTE registration was verified on Apple Silicon with a Quectel EC20. Other Mac and modem combinations still need testing.
- Local 4G coverage from the SIM's carrier (or a roaming partner) is available, and VoLTE is provisioned on the SIM. Whether VoLTE works while roaming depends on the home carrier's policy.

:::caution
Turning off **Airplane Mode** immediately stops VoWiFi, may interrupt calls and restores the saved **Mobile Data** setting. For calls only, check that **Mobile Data** is off first.
Registering an overseas SIM on a local network can also incur [roaming charges](/en/guides/devices/prevent-roaming-charges/).
:::

## Steps to Enable

1. On the **Devices** page, select the modem and open the **Status** tab.
2. Under the **SIM** section, confirm that **VoLTE** is turned on (enabled by default for new SIMs).
3. Turn off **Airplane Mode**. The modem starts searching for a network and registering VoLTE.
4. Wait for all five stages in **VoLTE Call Readiness** (**SIM**, **Cellular**, **Bearer**, **Register**, **Voice**) to turn green.

VoLTE works without [Mobile Data](/en/guides/devices/card-data/). After registration, check **Voice** and **SMS** separately for **Available**. Test calls may incur charges. Check your plan before [calling from the browser](/en/guides/calls/call-in-browser/).

Host-side VoLTE also needs an IMS session. After you change the [external terminal identity](/en/guides/devices/terminal-identity/), an active session picks it up on the next reconnection.

Switch settings are saved per SIM and follow the card if you move it to another device. If a stage gets stuck, see [VoLTE Will Not Turn On](/en/troubleshooting/calls/#volte-will-not-turn-on).
