---
title: Device Status and Indicators
description: How the Devices page classifies issues, status lights, device recovery, radio indicators, device tabs, control planes, and Modem Settings Check.
sidebar:
  order: 4
---

The **Devices** page shows the live runtime state of every managed modem and card reader. For the per-SIM switches, see [SIM Policy](/en/reference/card-policy/).

## Device List and the Issues Filter

The device list refreshes every 15 seconds, while the currently selected device updates in real time. You can search by device name, ID, ICCID, IMEI, network interface name, or phone number, and click **Rescan USB Devices** to refresh immediately after plugging or unplugging hardware.

The **Issues** counter and filter at the top count only **devices that need your attention**. A device is counted when any of the following is true:

- **Modems**: Control plane disconnected, modem identity verification failed, device recovery is in **Needs attention**, VoLTE is in **VoLTE Needs Attention**, or the radio state is **VoWiFi Establishing**, **VoWiFi Not Established**, **VoWiFi Needs Attention**, **SIM Locked**, **Searching**, **Registration Denied**, or **Not Registered**.
- **Card readers** with VoWiFi enabled but unregistered may count while connecting, waiting to retry, missing an exit, or restricted by the carrier. VoWiFi explicitly off, an empty eUICC, or successful registration usually excludes the reader. Failure to restore the original profile after a temporary switch counts separately.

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

When a modem stops responding, drops offline, or fails to read its SIM, nSIM escalates automatically through **Rebuild connection → Automatic Modem Restart → USB Reset → USB Port Reconnect**. Progress appears as three badges on the list row and in the **Device Recovery** section on the **Status** tab:

| Badge | Meaning |
| --- | --- |
| **Recovering** | Running the current recovery step automatically, showing the attempt count and next scheduled step |
| **Waiting** | Ready for the next step, but the device is busy (active call, eSIM or slot switch, SMS send/receive, or active proxy traffic) or another device is recovering; continues once idle |
| **Needs attention** | Automatic retries are exhausted, the same step failed repeatedly, or the host lacks permissions; check **What to Do** in that section for next steps |

After fixing any cable or power issue, click **Restart Recovery** to reset the attempt counter and retry immediately. If recovery keeps failing, click **Diagnostic Bundle** to gather troubleshooting data.

## Radio Indicators

Signal bars show cellular strength and the status light shows device connectivity. Check registration separately for calling. Readers have no cellular signal. Network details let you copy one item or a whole snapshot. Mask SIM numbers, terminal identifiers, and addresses before sharing.

Radio indicators sit beside the phone number and signal bars. Hover over the signal bars to read the exact dBm value:

![Device list showing a modem with Control Recovering and Not Registered on row 1, an empty SIM slot on row 2, and rows with VoLTE, VoWiFi, and Radio Off indicators, with the Issues counter at 1](../../reference/images/device-status/list-states.png)

| Indicator | Meaning |
| --- | --- |
| Radio technology (e.g., `4G`) | Registered on a cellular network with that technology; hidden when not registered |
| `R` | Roaming |
| `HD` | VoLTE ready |
| Wi-Fi phone icon | VoWiFi ready; voice and SMS go over the host network |
| Wi-Fi phone icon + **Establishing** | Still connecting. Wait for registration and check actual radio status separately on MBIM devices |
| Wi-Fi phone icon + **Not established** | Check the reason. If the exit is missing, wait for a valid route |
| Wi-Fi phone icon + **Needs attention** | After a network rejection, check the retry time. For a carrier restriction, confirm service eligibility first |
| Airplane icon | SIM policy is in Airplane Mode (radio off by design, not a fault) |
| SIM icon | Empty slot, or the SIM is locked by a PIN or PUK |
| **Searching** / **Registration Denied** / **Not Registered** | Radio is on, but not registered (**Registration Denied** commonly means a suspended SIM, unpaid balance, or roaming blocked) |

## Header Actions and Device Tabs

Header actions that interrupt active connections:

- **Rotate IP**: Requires an active mobile data connection; disconnects and redials mobile data to obtain a new public IP, briefly dropping proxy connections using this device.
- **Locate Device**: Blinks or changes the modem's onboard LED so you can identify it among multiple boards; reverts automatically after a while or when you click **Stop Locating** (shown only for models with a supported locator LED).
- **Restart Modem**: Takes the device offline for several to tens of seconds, interrupting active calls, VoWiFi, and proxies before recovering per SIM policy.

Conditional device tabs:

- **SIM**: Shown when a SIM is present in the slot.
- **eSIM**: Shown when a SIM is present and not identified as a regular SIM.
- **AT Terminal**: Requires [Developer Options](/en/reference/settings/#developer-options); explains why if no AT port is available.
- **Card readers**: Show only **Status**, **SIM**, **eSIM** (eSIM cards only), **Card Reader**, and **USSD Terminal** (hidden when an eSIM card has no enabled profile).

## Status Tab

The top banner reflects the device's current state, with pills showing active SIM policy settings (see [The Four Switches](/en/reference/card-policy/#the-four-switches)):

| Banner State | Meaning |
| --- | --- |
| Carrier name + radio tech & data state | Registered on cellular (**Data connected** or **Voice and SMS only**) |
| **VoWiFi · Connected** / **VoWiFi · Connecting** | Radio off; VoWiFi is connected or establishing |
| **VoWiFi Not Established** | Egress or target node is unavailable; click **Set Egress** in the banner to adjust |
| **VoWiFi Needs Attention** / **VoLTE Needs Attention** | Carrier rejected authentication or registration, with the reason code, advice, and next automatic retry time |
| **Airplane Mode** | Both cellular radio and VoWiFi are off; click **Go to SIM Settings** to change |
| **No SIM** / **SIM Locked** / **Unable to Read SIM** | Slot is empty, requires a PIN/PUK (nSIM cannot enter a PIN — remove the SIM PIN lock in a phone), or failed to read (click **Redetect SIM** under **SIM Card**) |
| **Verifying Modem Identity** / **Modem Identity Not Verified** | Control plane just connected and is checking the IMEI, or failed to read it; write operations are rejected until verified |
| **Searching for Network** / **Registration Denied** / **Not Registered** | Radio is on, but not registered |

Two key entries live inside the status section:

- **Details** (**Network Details**): Shows serving network, serving cell, data interface, and IMS registration details — check here first when diagnosing data or calling issues.
- **Network Selection** (shown when the radio is on): Scan for available carriers and manually lock to one, or click **Restore Automatic Selection**. Locking to a non-home network puts the SIM in roaming, and if that network drops signal the modem will not switch back automatically.

## Modem Tab

Even with hardware capabilities collapsed, you can see the current mode and missing capabilities. Check [External Terminal Identity](/en/guides/devices/terminal-identity/) for the profile and IMEI presented to the carrier.

The **Modem** tab summarizes hardware details and low-level capabilities:

- **Detected Hardware**: Read-only view of IMEI, firmware version, device path, network interface, AT port, and control device. Paths are matched automatically by IMEI at startup and may change after a modem restart.
- **Control Plane** and **Capability Matrix**: Shows the active primary control plane and which channel provides each capability. Enable Developer Options to inspect the full capability matrix and switch control planes.
- **Model Capabilities**: Lists the verification tier or unsupported reason for each capability on this modem model.
- **SIM Slots**: Shown only when the modem is confirmed to have two or more physical slots (see below).
- **Advanced Calling**: Per-device toggles for experimental features such as conferencing, video calls, and real-time text; see [Advanced Calling Features](/en/reference/advanced-call-features/).
- **Stop Managing**: Releases the modem from nSIM management; see [Stop Managing a Modem](/en/guides/devices/adopt-modem/#stop-managing-a-modem).

### Control Plane

The control plane is the protocol channel nSIM uses to talk to a modem:

| Control Plane | Characteristics |
| --- | --- |
| AT | Traditional serial protocol; broad compatibility, serial and slower |
| QMI | Qualcomm native binary protocol; supports host-side VoLTE and reading IMS registration status |
| MBIM | Standard USB / PCIe protocol; call audio and vendor commands are handled via the AT side channel |

When running QMI or MBIM, nSIM also opens the modem's AT serial port as an **AT side channel** for call audio and vendor commands. nSIM picks the right control plane automatically based on the modem driver when you manage it, so you rarely need to change it. To switch, enable Developer Options first:

- When driver requirements are met, click **Switch** and confirm. Switching interrupts only that device for a few seconds. When requirements are not met (for example, QMI vs. MBIM driver mode mismatch), click **View Reason**.
- Control plane switching is blocked while an eSIM profile or SIM slot switch is in progress.
- If the current control plane fails to start (device not running), the UI lets you skip prerequisite checks and switch directly so you can recover.

### SIM Slots

On dual-slot modems, this section shows which slots contain SIMs and lets you click **Switch**. Switching disables the active slot, interrupts active calls and data, and restores service according to the new SIM's policy. Some firmware requires a restart to apply the switch (the UI notes **Takes effect after the modem restarts**). Dual-slot switching has not yet been verified on physical hardware and behavior may vary.

## Modem Settings Check

Supported Quectel Qualcomm modems have several firmware-stored settings that require a restart to take effect. When a modem's actual values differ from the recommended baseline, a **Modem Settings Check** card appears on the **Devices** page (hidden when everything matches):

![Modem Settings Check card showing a device whose SIM Hot-Swap Detection differs from the recommended setting, with Write Configuration and Write & Restart buttons](../../reference/images/device-status/config-drift.png)

| Setting | Purpose |
| --- | --- |
| **Boot in Airplane Mode** | Keeps the radio off at power-on until nSIM applies the SIM policy; see [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/) |
| **USB Audio** (UAC) | Enables the modem's USB audio channel for modem native calls |
| **SIM Hot-Swap Detection** | Lets the modem detect SIM insertion and removal while running |

Mismatched items are split into two groups: **Behavior Changes After Restart** (working now, will change on the next restart — handle these first) and **Differs from Recommended** (non-urgent). Action buttons:

- **Write Configuration**: Writes to firmware without interrupting active connections; takes effect after the next restart.
- **Write & Restart**: Writes and restarts the modem immediately (offline for about 10–20 seconds; calls and VoWiFi drop and reconnect).
- **Restart to Verify**: Dedicated to **SIM Hot-Swap Detection**. Writes the setting and restarts automatically to verify the SIM is still recognized; if not, it tries the opposite polarity and reverts to off if both fail (up to 3 restarts, offline 15–60 seconds each). Do not change this setting manually with AT commands — inverting the polarity prevents SIM detection at boot; see [SIM Inserted but Shows No SIM or Unable to Read SIM](/en/troubleshooting/modems-and-sim/#sim-inserted-but-shows-no-sim-or-unable-to-read-sim).
