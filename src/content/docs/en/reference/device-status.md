---
title: Device Status and Indicators
description: How the Devices page classifies issues, status lights, device recovery, radio indicators, device tabs, control planes, and Modem Settings Check.
sidebar:
  order: 4
---

The **Devices** page shows the live runtime state of every managed modem and card reader. For the per-SIM switches, see [SIM Policy](/en/reference/card-policy/).

## Device List and the Issues Filter

The device list refreshes every 15 seconds, while the currently selected device updates in real time. You can search by device name, ID, ICCID, IMEI, network interface name, or phone number, and click **Rescan USB Devices** to refresh immediately after plugging or unplugging hardware.

On both desktop and mobile, select a device from the list, where each row shows the carrier icon, carrier name, phone number, and status summary (mainland China’s four major carriers match the active Chinese or English UI language without altering roaming or MVNO labels). Desktop and mobile use separate layouts for device details: on phones, a bottom communication bar lets you jump straight to **Send SMS** or **Call** for the active SIM, and the SIM picker supports searching by device name, carrier, or number. Open **All Devices Data Usage** above the list to compare SIMs, or open **Connection Stability** and select VoWiFi. Swipe the timeline to inspect outages.

The **Issues** counter and filter at the top count only **devices that need your attention**. A device is counted when any of the following is true:

- **Modems**: Control plane disconnected, modem identity verification failed, device recovery is in **Needs attention**, VoLTE is in **VoLTE Needs Attention**, or the radio state is **VoWiFi Establishing**, **VoWiFi Not Established**, **VoWiFi Needs Attention**, **SIM Locked**, **Searching**, **Registration Denied**, or **Not Registered**. Recovery in progress, failure to switch back to a profile and blocked QMI VoLTE setup also count.
- **Card readers** with VoWiFi enabled but unregistered may count while connecting, waiting to retry, missing an exit, or restricted by the carrier. VoWiFi explicitly off, an empty eUICC, or successful registration usually excludes the reader. Failure to restore the original profile after a temporary switch counts separately. Managed readers that are offline or initializing may also count.

On modems, Airplane Mode, an empty slot, or cellular registration with IMS still pending won’t, on their own, count as issues. The offline-only filter excludes recovering devices.

## Status Indicator and Run States

The status light on each device row and in the detail header reflects the control connection between nSIM and the modem:

| State | Indicator | Meaning |
| --- | --- | --- |
| **Online** | Solid green | Control plane is healthy |
| **Restarting**, **Reconnecting**, **Starting**, **Initializing**, **Control Recovering**, **Re-managing**, **Recovering** | Pulsing orange | Starting up or recovering automatically; usually returns to **Online** on its own |
| **Unstable**, **Control Unstable** | Solid orange | Control plane is flapping |
| **Offline** | Solid red | Managed, but currently unreachable |

## Device Recovery States

nSIM can rebuild a connection or soft-restart a modem. Linux may also allow USB reset and port recovery, depending on hardware, drivers and permissions. Windows and native macOS lack Linux `sysfs` / `usbfs` USB resets and hub port cycling. OrbStack uses reattachment, which can briefly disconnect other modems too. Check progress in the list or under **Device Recovery** on **Status**. See [platform limits](/en/reference/platform-support/).

| Badge | Meaning |
| --- | --- |
| **Recovering** | Running the current recovery step automatically, showing the attempt count and next scheduled step |
| **Waiting** | Ready for the next step, but the device is busy (active call, eSIM or slot switch, SMS send/receive, or active proxy traffic) or another device is recovering; continues once idle |
| **Needs attention** | Automatic retries are exhausted, the same step failed repeatedly, or the host lacks permissions; check **What to Do** in that section for next steps |

Recovery may restart the modem and interrupt calls and data. When idle, fix cable or power issues and click **Restart Recovery** to reset the attempt count. If it still fails, collect a **Diagnostic Bundle**.

## Radio Indicators

Signal bars show cellular strength and the status light shows device connectivity. Check registration separately for calling. Readers have no cellular signal. Network details let you copy one item or a whole snapshot. Mask SIM numbers, terminal identifiers, and addresses before sharing.

Radio indicators sit beside the phone number and signal bars. Hover over the signal bars to read the exact dBm value:

![Device list and selected modem with signal, network and SIM details](../../reference/images/device-status/pc-devices.webp)

| Indicator | Meaning |
| --- | --- |
| Radio technology (e.g., `4G`) | Registered on a cellular network with that technology; hidden when not registered |
| `R` | Roaming |
| `HD` | VoLTE ready |
| Wi-Fi phone icon | VoWiFi connected. Check SMS availability separately |
| Wi-Fi phone icon + **Establishing** | Still connecting. Wait for registration and check actual radio status separately on MBIM devices |
| Wi-Fi phone icon + **Not established** | Check the reason. If the exit is missing, wait for a valid route |
| Wi-Fi phone icon + **Needs attention** | After a network rejection, check the retry time. For a carrier restriction, confirm service eligibility first |
| Airplane icon | Airplane Mode is selected. Generic MBIM modems may still register on cellular networks |
| SIM icon | Empty slot, or the SIM is locked by a PIN or PUK |
| **Searching** / **Registration Denied** / **Not Registered** | Radio is on, but not registered (**Registration Denied** commonly means a suspended SIM, unpaid balance, or roaming blocked) |

## Header Actions and Device Tabs

The locator light helps identify hardware. Rotating the IP and restarting interrupt connections.

- **Rotate IP** drops proxy connections while redialing. The carrier may assign the same IP.
- **Locate Device**: Blinks or changes the modem's onboard LED so you can identify it among multiple boards; reverts automatically after a while or when you click **Stop Locating** (shown only for models with a supported locator LED).
- **Restart Modem**: Takes the device offline for several to tens of seconds, interrupting active calls, VoWiFi, and proxies before recovering per SIM policy.

Conditional device tabs:

- **SIM**: Shown when a SIM is present in the slot. Some cards offer **SIM › Advanced › SIM Services › SIM Toolkit**. Check fees before subscribing.
- **eSIM**: Shown when a SIM is present and not identified as a regular SIM.
- **AT Terminal**: Requires [Developer Options](/en/reference/settings/#developer-options); explains why if no AT port is available.
- **Card readers**: Show only **Status**, **SIM**, **eSIM** (eSIM cards only), **Card Reader**, and **USSD Terminal** (hidden when an eSIM card has no enabled profile).

## Status Tab

The top banner reflects the device's current state, with pills showing active SIM policy settings (see [The Four Switches](/en/reference/card-policy/#the-four-switches)):

| Banner State | Meaning |
| --- | --- |
| Carrier name + radio tech & data state | Registered on cellular (**Data connected**, **Voice and SMS only**, or **SMS only**) |
| **VoWiFi · Connected** / **VoWiFi · Connecting** | Radio off; VoWiFi is connected or establishing |
| **VoWiFi Not Established** | Egress or target node is unavailable; click **Set Egress** in the banner to adjust |
| **VoWiFi Needs Attention** / **VoLTE Needs Attention** | Carrier rejected authentication or registration, with the reason code, advice, and next automatic retry time |
| **Airplane Mode** | Both cellular radio and VoWiFi are off; click **Go to SIM Settings** to change |
| **No SIM** / **SIM Locked** / **Unable to Read SIM** | Check the slot and contacts first. A locked SIM retains the last known ICCID. See PIN and PUK management below. |
| **Verifying Modem Identity** / **Modem Identity Not Verified** | Control plane just connected and is checking the IMEI, or failed to read it; write operations are rejected until verified |
| **Searching for Network** / **Registration Denied** / **Not Registered** / **Emergency bearer only** / **Network status unknown** | Radio is on, but not normally registered |

Two key entries live inside the status section:

- **Network Details** shows the serving network, cell, data adapter, and negotiated **MTU** (`{mtu} B`, warning when below `1280`). Traditional Windows AT + WWAN mode cannot directly read the modem’s built-in IMS registration status.
- **Hardware SMS Storage Nearly Full** appears when a modem's hardware SMS slots (`SM` on the SIM or `ME` on the modem, shown as `SIM / ME` when unspecified) reach 80% capacity and clears once usage drops below 70%; see [SMS Not Sending or Receiving](/en/troubleshooting/sms/).
- **SIM PIN / PUK management** (modems only): **Never guess a PIN or PUK**—even when the modem does not report **Attempts Remaining**, exhausting PIN attempts requires your carrier's 8-digit PUK and **exhausting PUK attempts permanently blocks the SIM card** (**SIM Permanently Blocked**, requiring a replacement SIM from your carrier). Once you have verified the code, use **Status › Unlock SIM (PIN / PUK)** while locked, or open **SIM › Advanced › SIM Services › SIM PIN Lock › Manage** after the SIM is unlocked and its ICCID is identified to open the **SIM PIN / PUK** dialog (**Verify PIN**, **Unblock with PUK**, **Enable / Disable Lock**, **Change PIN**). Entered PIN and PUK digits are used only for that request and are scrubbed from logs and audit records.
- Locking to another network may interrupt service or incur roaming fees. Signal loss will not automatically restore selection. **Network Selection** supports scanning and manual selection, including Windows modems with the required AT commands.
- **Connection Stability** (with **All SIMs** overview) tracks 24-hour and 7-day continuity across four independent tracks: **Cellular Network**, **Mobile Data**, **VoLTE**, and **VoWiFi**. Disabled, unsupported, or unknown intervals are excluded from uptime and outage counts; brief outages caused by in-app software updates or rollbacks are labeled separately as **Software update** or **Software rollback**; if the carrier permanently rejects mobile data dialing, the **Mobile Data** track shows **Network permanently rejected data dial** and pauses automatic redialing.

## Modem Tab

Even with hardware capabilities collapsed, you can see the current mode and missing capabilities. Check [External Terminal Identity](/en/guides/devices/terminal-identity/) for the profile and IMEI presented to the carrier.

The **Modem** tab summarizes hardware details and low-level capabilities:

- **Detected Hardware**: Read-only view of IMEI, firmware version, device path, network interface, AT port, and control device. Paths are matched automatically by IMEI at startup and may change after a modem restart.
- **Control Plane** and **Capability Matrix** show connection methods and supported features. Switching control planes requires matching host drivers or userspace USB support.
- **Model Capabilities**: Lists the verification tier or unsupported reason for each capability on this modem model.
- **SIM Slots**: Shown only when the modem is confirmed to have two or more physical slots (see below).
- **Advanced Calling**: Per-device toggles for experimental features such as conferencing, video calls, and real-time text; see [Advanced Calling Features](/en/reference/advanced-call-features/).
- **Stop Managing** disconnects calls and data and leaves firmware settings in place. See [Stop Managing a Modem](/en/guides/devices/adopt-modem/#stop-managing-a-modem).

### Control Plane

On Linux, available protocols depend on bound kernel drivers or userspace USB mode. On Windows, traditional COM + WWAN mode uses AT for control and WWAN for data, whereas binding the inbox WinUSB driver enables experimental userspace USB control (AT, QMI, or MBIM); native macOS uses experimental userspace USB.

| Control Plane | Characteristics |
| --- | --- |
| AT | Traditional serial protocol; broad compatibility, serial and slower |
| QMI | Can read modem IMS registration. Host-side VoLTE also requires compatible Qualcomm hardware and QMAP data channels |
| MBIM | Standard USB / PCIe protocol; call audio and vendor commands are handled via the AT side channel |

With QMI or MBIM on Linux, nSIM also uses an available AT port by default for audio and vendor commands. Normally keep the default. Switching interrupts calls and data. Wait until idle before using **Developer Options**.

- If the driver matches, select **Switch** and confirm. Otherwise select **View Reason**.
- Control plane switching is blocked while an eSIM profile or SIM slot switch is in progress.
- If the current control plane fails to start (device not running), the UI lets you skip prerequisite checks and switch directly so you can recover.

### SIM Slots

Dual-slot switching is experimental. It disables the current slot, interrupts calls and data, and applies the new SIM’s policy, which may incur roaming charges. Check both SIMs before selecting **Switch**. Some firmware requires a restart.

## Modem Settings Check

Firmware settings persist after management ends. Restarts and verification may take the modem offline several times, interrupting calls and data. Wait until idle.

Supported Quectel Qualcomm modems have several firmware-stored settings that require a restart to take effect. When a modem's actual values differ from the recommended baseline, a **Modem Settings Check** card appears on the **Devices** page (hidden when everything matches):

| Setting | Purpose |
| --- | --- |
| **Boot in Airplane Mode** | Once written on supported firmware, the modem starts with its radio off after a restart. Saved policy applies after identification. See [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/) |
| **USB Audio** (UAC) | Enables the modem's USB audio channel for modem native calls |
| **SIM Hot-Swap Detection** | Lets the modem detect SIM insertion and removal while running |

Mismatched items are split into two groups: **Behavior Changes After Restart** (working now, will change on the next restart — handle these first) and **Differs from Recommended** (non-urgent). Action buttons:

- **Write Configuration**: Writes to firmware without interrupting active connections; takes effect after the next restart.
- **Write & Restart**: Writes and restarts the modem immediately (offline for about 10–20 seconds; calls and VoWiFi drop and reconnect).
- **Restart to Verify**: Dedicated to **SIM Hot-Swap Detection**. Writes the setting and restarts automatically to verify the SIM is still recognized; if not, it tries the opposite polarity and reverts to off if both fail (up to 3 restarts, offline 15–60 seconds each). Do not change this setting manually with AT commands — inverting the polarity prevents SIM detection at boot; see [SIM Inserted but Shows No SIM or Unable to Read SIM](/en/troubleshooting/modems-and-sim/#sim-inserted-but-shows-no-sim-or-unable-to-read-sim).
