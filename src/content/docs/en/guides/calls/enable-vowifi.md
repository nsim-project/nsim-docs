---
title: Enable VoWiFi
description: Connect a SIM to its carrier over the internet for calls and SMS without local cellular coverage.
sidebar:
  order: 1
---

VoWiFi carries calls and SMS over the internet when your carrier has no local coverage. For a comparison with VoLTE, see [Three Ways to Make Calls](/en/concepts/call-types/).

## Before You Begin

- Your carrier provides VoWiFi and has already enabled it on this SIM (nSIM cannot provision VoWiFi on the carrier side). nSIM blocks VoWiFi for SIMs with a mainland China home network (MCC 460). Changing the exit cannot lift this restriction. Use [VoLTE](/en/guides/calls/enable-volte/) on a compatible modem.
- Prepare the right network egress for this SIM:
  - **Host and voice service in the same country** (for example, a UK host and UK SIM). Automatic mode connects directly. Check **Region** under **Settings › Managed Devices**.
  - **Cross-border SIM**. Automatic mode uses nodes in the voice service’s home country. If the carrier allows direct connections or another region, [choose the route separately](/en/guides/proxy/vowifi-egress-nodes/).

For how egress rules and automatic waiting work, see [Why VoWiFi Cares Where You Connect From](/en/concepts/vowifi-egress/).

:::caution
Turning on **Airplane Mode** interrupts cellular calls, mobile data and proxies using this SIM. VoWiFi over AT alone is experimental. Firmware must support SIM authentication in **Airplane Mode**.

Generic MBIM modems on Linux may remain registered during VoWiFi. Windows manages its own WWAN adapters and may auto-connect. For an overseas SIM, check [What This Cannot Prevent](/en/guides/devices/prevent-roaming-charges/#what-this-cannot-prevent) first.
:::

## Steps to Enable

1. On the **Devices** page, select the device and open the **Status** tab.
2. Under the **SIM** section, turn on **Airplane Mode** (skip this step for a card reader, which has no cellular radio).
3. Turn on **VoWiFi**. Readers do not require **Airplane Mode**.
4. Wait for all five stages in **VoWiFi Call Readiness** (**SIM**, **Access**, **Tunnel**, **IMS**, **Register**) to turn green in sequence.

After registration, check voice and SMS availability separately. Test calls and texts may incur charges. Check your plan before [calling from the browser](/en/guides/calls/call-in-browser/) or sending a message.

Switch settings are saved per SIM and follow the card if you move it to another device.

## If a Stage Gets Stuck

Start with the first stage that hasn’t turned green.

- **SIM or terminal identity unavailable.** On a reader, make sure nSIM manages the current SIM and a profile is active. Check the profile and backup IMEI under [External Terminal Identity](/en/guides/devices/terminal-identity/).
- **Carrier restriction.** Ask the carrier whether this SIM qualifies for VoWiFi. Reconnect once the restriction is lifted. If a retry is pending, wait for it to finish first.
- **Access** shows **No egress** and the banner shows **VoWiFi Not Established**: no usable node is available for the SIM's home country, or all matching nodes are currently down. Click **Set Egress** in the banner to import or switch nodes; once a node recovers, nSIM reconnects automatically without a manual restart. If this happens when your host and SIM are in the same country, verify **Region** under **Settings › Managed Devices**.
- Stuck at **Tunnel**, **IMS**, or **Register**: see [VoWiFi Will Not Connect](/en/troubleshooting/calls/#vowifi-will-not-connect).
