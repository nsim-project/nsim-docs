---
title: Configure Call Forwarding and Call Waiting
description: Read and change carrier-side call forwarding, call waiting, caller ID restriction, and call barring settings stored for your SIM.
sidebar:
  order: 6
---

Supplementary services — call forwarding, call waiting, caller ID restriction, and call barring — are stored on the carrier's network. Changes saved in nSIM stay active even if you move the SIM into another phone. Whether these settings can be read or modified, and which options appear, depends on what your carrier supports.

## Before You Begin

- **For VoWiFi or a card reader, wait for VoWiFi to connect first**: many carriers only allow access to their supplementary services server through the carrier IPSec tunnel; direct requests from your host's internet connection often time out or are rejected. Once VoWiFi is connected, nSIM queries and writes over the VoWiFi tunnel automatically.
- **For a cellular modem when the carrier-side channel is unreachable**: turn off **Airplane Mode** so the SIM registers on the cellular network, then use the modem's circuit-switched fallback section at the bottom of the page.

:::caution
Saved changes **take effect on the carrier side immediately**. With **Forward Always** or **Bar All Incoming** enabled, all incoming calls are forwarded or rejected directly by the network — nSIM will not ring, will not log a missed call, and will not display any alert. Forwarding calls to another number may incur carrier charges.
:::

## Read Current Settings

1. On the **Devices** page, select the device, open the **SIM** tab, and click **Advanced** at the bottom.
2. Under **SIM Services**, click **Read** on the **Supplementary Services** row. Reading requires SIM authentication and takes a few seconds, so it is not triggered automatically.

Once loaded, the page displays current forwarding, caller ID, call waiting, and barring states. Click **Reload** later whenever you want to fetch the latest state.

If the page shows "The carrier has no supplementary services configuration for this SIM yet", unchecked items reflect an empty initial state rather than features explicitly disabled on the carrier side.

## Configure Call Forwarding and Call Waiting

Check the current SIM and destination number before making changes. After a SIM switch, wait for the SIM to be ready and read the settings again. If submission stalls during synchronization, check the actual settings before retrying.

- **Call forwarding**: find the rule you want under **Forward Always**, **Forward When Busy**, **Forward When Unanswered**, or **Forward When Unreachable** (options unsupported by your carrier are hidden), check **Enable**, and enter the target number (for example, `<recipient-number>`). **Forward When Unanswered** also accepts **Wait (Seconds)** — leave it empty or set `0` to use the network default.
- **Call waiting**: under **Caller ID & Waiting**, check or uncheck **Call Waiting**. When enabled, a second incoming call pops up a **Call Waiting** banner while the caller hears a waiting tone; when disabled, new callers hear a busy tone immediately.
- **Other options on this page**:
  - **Caller ID Restriction (CLIR)**: hides your number on outgoing calls. **Caller ID (CLIP)** beside it is read-only.
  - **Call Barring**: blocks all outgoing calls, outgoing international calls, all incoming calls, and similar rules depending on carrier support.

Click **Save to Carrier**, review the change summary in the confirmation dialog, and click **Write** to apply. Before saving, click **Discard Changes** to revert edits.

## If Settings Cannot Be Read

If the identity is unavailable, check the [external terminal identity](/en/guides/devices/terminal-identity/) and the current SIM.

If the page shows **Carrier-Side Channel Unavailable** along with a reason:

1. For VoWiFi or a card reader, verify that VoWiFi is connected (many carriers block direct public-internet access to their supplementary services server).
2. If your carrier does not expose the IP-based channel, supported cellular modems display a **Set via Modem (Circuit-Switched)** section below. This uses the legacy cellular channel, requires turning off **Airplane Mode** so the SIM registers on the cellular network, and usually supports fewer options than the IP-based channel.
3. If neither path works, configure forwarding through carrier support or your carrier's official app.
