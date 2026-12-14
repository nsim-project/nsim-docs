---
title: Enable VoLTE
description: Place HD voice calls and send SMS over a local 4G cellular network when your SIM has coverage.
sidebar:
  order: 2
---

When a SIM can receive its carrier's 4G signal locally, you can enable VoLTE to place HD voice calls and send or receive SMS directly over the cellular network. For how it compares to VoWiFi, see [Three Ways to Make Calls](/en/concepts/call-types/).

## Before You Begin

- A Linux host with a 4G modem that supports VoLTE (currently Qualcomm QMI-based modems such as the Quectel EC20; see [Supported Modems and Hosts](/en/reference/supported-modems/)). Windows hosts, card readers, and MBIM or AT-only modems do not support host-side VoLTE.
- Local 4G coverage from the SIM's carrier (or a roaming partner) is available, and VoLTE is provisioned on the SIM. Whether VoLTE works while roaming depends on the home carrier's policy.

:::caution
Enabling VoLTE requires turning off **Airplane Mode** so the SIM can register on the cellular network:
- If this SIM is currently connected over VoWiFi, turning off Airplane Mode immediately stops VoWiFi (the switch state stays as configured).
- Registering an overseas SIM on a local tower may trigger roaming and incur charges. Read [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/) before proceeding.
:::

## Steps to Enable

1. On the **Devices** page, select the modem and open the **Status** tab.
2. Under the **SIM** section, confirm that **VoLTE** is turned on (enabled by default for new SIMs).
3. Turn off **Airplane Mode**. The modem starts searching for a network and registering VoLTE.
4. Wait for all five stages in **VoLTE Call Readiness** (**SIM**, **Cellular**, **Bearer**, **Register**, **Voice**) to turn green.

Enabling VoLTE **does not require** turning on **Mobile Data** — **Mobile Data** stays off after you disable Airplane Mode, so background data will not leak. If you also want internet access through this SIM, enable it separately as described in [Enable or Disable Mobile Data for a SIM](/en/guides/devices/card-data/).

Once all five stages turn green, **Voice** and **SMS** show **Available**. Wait until the final **Voice** stage turns green before dialing (**Register** alone is not enough). Select this SIM on the **Voice** page and the dial button will show **Call via VoLTE**. Next, see [Make Calls in Your Browser](/en/guides/calls/call-in-browser/).

Host-side VoLTE also needs an IMS session. After you change the [external terminal identity](/en/guides/devices/terminal-identity/), an active session picks it up on the next reconnection.

Switch settings are saved per SIM and follow the card if you move it to another device. If a stage gets stuck, see [VoLTE Will Not Turn On](/en/troubleshooting/calls/#volte-will-not-turn-on).
