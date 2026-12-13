---
title: Enable VoWiFi
description: Connect a SIM to your carrier's voice gateway over the internet to make calls and send SMS without local signal or roaming.
sidebar:
  order: 1
---

VoWiFi connects your SIM to its carrier voice gateway over the internet, letting you make calls and send or receive SMS without connecting to a local cellular tower. It is commonly used to run an overseas SIM at home without roaming charges, or when your carrier has no local coverage. For how it compares to VoLTE, see [Three Ways to Make Calls](/en/concepts/call-types/).

## Before You Begin

- Your carrier provides VoWiFi and has already enabled it on this SIM (nSIM cannot provision VoWiFi on the carrier side).
- Prepare the right network egress for this SIM:
  - **Host and SIM in the same country** (for example, a domestic host with a domestic SIM): nSIM connects directly over your host network with no proxy node needed. Make sure **Region** is set accurately under **Settings › Managed Devices**.
  - **Cross-border SIM** (for example, an overseas SIM in a home server): you need a proxy node that **exits in the SIM's home country and supports UDP forwarding** (VoWiFi runs over IPSec, which fails if UDP is blocked). See [Configure VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/).

For how egress rules and automatic waiting work, see [Why VoWiFi Cares Where You Connect From](/en/concepts/vowifi-egress/).

:::caution
On standard cellular modems (QMI / AT mode), VoWiFi only takes effect in **Airplane Mode**. Turning on Airplane Mode immediately disconnects Mobile Data on this SIM, and any inbound proxy instance routed through this SIM will lose internet access.

Modems using the MBIM driver do not turn off the cellular radio when VoWiFi is enabled, so an overseas SIM can still roam. See [What This Cannot Prevent](/en/guides/devices/prevent-roaming-charges/#what-this-cannot-prevent).
:::

## Steps to Enable

1. On the **Devices** page, select the device and open the **Status** tab.
2. Under the **SIM** section, turn on **Airplane Mode** (skip this step for a card reader, which has no cellular radio).
3. Turn on **VoWiFi**. Both switches are saved independently, so order does not matter; if **Airplane Mode** is still off, the UI notes "VoWiFi only takes effect in Airplane Mode".
4. Wait for all five stages in **VoWiFi Call Readiness** (**SIM**, **Access**, **Tunnel**, **IMS**, **Register**) to turn green in sequence.

Once all five stages are green, the status banner changes to **VoWiFi · Connected**, and both **Voice** and **SMS** show **Available**. Select this SIM on the **Voice** page and the dial button will show **Call via VoWiFi**. Next, see [Make Calls in Your Browser](/en/guides/calls/call-in-browser/).

Switch settings are saved per SIM and follow the card if you move it to another device.

## If a Stage Gets Stuck

Start with the first stage that hasn’t turned green.

- **SIM or terminal identity unavailable.** On a reader, make sure nSIM manages the current SIM and a profile is active. Check the profile and backup IMEI under [External Terminal Identity](/en/guides/devices/terminal-identity/).
- **Carrier restriction.** Ask the carrier whether this SIM qualifies for VoWiFi. Reconnect once the restriction is lifted. If a retry is pending, wait for it to finish first.
- **Access** shows **No egress** and the banner shows **VoWiFi Not Established**: no usable node is available for the SIM's home country, or all matching nodes are currently down. Click **Set Egress** in the banner to import or switch nodes; once a node recovers, nSIM reconnects automatically without a manual restart. If this happens when your host and SIM are in the same country, verify **Region** under **Settings › Managed Devices**.
- Stuck at **Tunnel**, **IMS**, or **Register**: see [VoWiFi Will Not Connect](/en/troubleshooting/calls/#vowifi-will-not-connect).
