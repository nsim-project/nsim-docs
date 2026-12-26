---
title: Prevent Roaming Charges
description: Safe SIM insertion order for overseas SIMs, keeping the radio off for VoWiFi-only use, and what different hardware can and cannot prevent.
sidebar:
  order: 3
---

An overseas SIM in a modem may register on a local network at power-on and trigger a daily roaming pass. For VoWiFi only, confirm that your carrier has enabled it before choosing hardware.

## What This Cannot Prevent

Changing the external profile leaves the cellular radio settings unchanged. Neither the roaming icon nor VoWiFi registration rules out roaming charges.

- Generic Linux MBIM modems may register on cellular networks during VoWiFi use. Firmware without **Boot in Airplane Mode** may also register before nSIM takes control.
- Windows `WwanSvc` can connect before nSIM starts, after it stops, or after wake. Windows roaming protection applies only while nSIM is running on **uniquely bound managed Windows WWAN adapters** (it does not apply to modems connected over WinUSB userspace USB or macOS userspace USB, which follow nSIM's **SIM Policy** directly), **cannot guarantee zero roaming charges**, and has not yet been verified on physical Windows hardware. Before inserting a SIM, turn off automatic connection and data roaming in Windows **Settings › Network & internet › Cellular**. Windows can also reclaim the modem if WSL2 loses USB passthrough.
- Standard users cannot raise the cellular adapter metric (route protection degrades visibly). Even if an Administrator or service sets it to `5000`, that only lowers priority rather than providing hard isolation, so the PC may still use SIM data if Wi-Fi or Ethernet drops. For the opt-in Administrator option `windows_guard.experimental_disable_default_routes`, see [Config File](/en/reference/config-file/#windows_guard) and [Platform Support and Limitations](/en/reference/platform-support/).

:::tip
For VoWiFi calls and SMS, prefer a [USB card reader](/en/guides/devices/card-reader/). It has no cellular radio. Your carrier may still charge for calls and SMS.
:::

## Safe First-Time Insertion Order (Quectel Qualcomm Modems)

:::caution
When you add a recognized Qualcomm-based Quectel modem with an available AT channel, nSIM tries to write **Boot in Airplane Mode** on supported firmware. On Linux—and on Windows and macOS connected via userspace USB QMI—it also tries to disable built-in IMS/VoLTE (traditional Windows AT serial and WWAN adapter mode leaves existing built-in IMS/VoLTE state untouched and does not automatically restore it). Successful writes take effect on restart and [persist after you stop managing the modem](/en/guides/deploy/uninstall/#stop-the-modem-from-booting-in-airplane-mode). Restarting interrupts calls and data on the modem.
:::

1. **Leave the SIM slot empty.** [Add the modem](/en/guides/devices/adopt-modem/) under **Settings › Managed Devices**.
2. In [Modem Settings Check](/en/reference/device-status/#modem-settings-check), confirm **Boot in Airplane Mode** is written and verified. Then select **⋯ › Restart Modem** in device details.
3. **Check both the modem and the SIM before insertion.** Confirm the radio was off at power-on after the restart. Check that the SIM is new to nSIM or its saved policy has **Airplane Mode** on. Even a SIM new to this modem can carry a policy from another device. If the saved switch is off, nSIM can turn the radio on and trigger charges immediately.
4. Only after both checks pass, insert the SIM according to the hardware instructions. If either check is uncertain or the saved switch is off, use a [USB card reader](/en/guides/devices/card-reader/) instead.

## Verify the SIM Stays in Airplane Mode

Turning on **Airplane Mode** interrupts cellular calls, data and proxies using this SIM.

1. Open the device's **SIM** tab and find the **Network & Calls** section.
2. Confirm **Airplane Mode** is enabled; turn on **VoWiFi** when you need SMS and calls.

On modems that support radio control, look for **Airplane Mode** or **Airplane Mode · Connected via VoWiFi** on the **Status** tab. This reflects the current state only. The modem may have registered during boot. See [SIM Policy](/en/reference/card-policy/).

## Built-In Safeguards in nSIM

New SIMs default to **Airplane Mode**. On compatible modems nSIM checks the radio against the SIM policy and reapplies the corresponding policy when the SIM changes. These checks start only after nSIM takes control.

On Windows, for uniquely bound managed WWAN adapters, nSIM blocks roaming cellular data and unauthorized system auto-connects by default (unbound adapters are never blindly disconnected, and WinUSB userspace USB modems follow **SIM Policy** directly rather than Windows WWAN Guard), and toggling **Mobile Data** does not count as roaming consent. If you need roaming data on a managed WWAN adapter after checking carrier rates, explicitly confirm **Allow Roaming Data** on the device page (session-only for the current SIM; roaming charges may apply; clears immediately on restart, SIM or eSIM change/removal, turning off **Mobile Data**, or enabling **Airplane Mode**), or click **Revoke Roaming Data** anytime to disconnect. **Saving VoWiFi preference alone does not guarantee revoking** active roaming authorization—revoke explicitly or turn off **Mobile Data** to stop roaming data immediately.
