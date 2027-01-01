---
title: eSIM Download or Switching Fails
description: Troubleshoot a missing eSIM tab, SM-DP+ download failures, missing network after switching profiles, profiles that will not delete, and stuck SM-DP+ notifications.
sidebar:
  order: 4
---

When an eSIM chip or removable eSIM card (eUICC) runs into detection, download, switching, or deletion errors, match your symptom below. For normal day-to-day steps, see [Download, Switch, and Delete eSIM Profiles](/en/guides/devices/esim/).

## No eSIM Tab

- **No SIM in the slot or the SIM is not ready**: without a recognized card, neither the **SIM** nor **eSIM** tab appears, or the page shows **No Usable SIM Card**. Confirm the card is seated properly and detected; see [Modem Not Appearing or SIM Not Detected](/en/troubleshooting/modems-and-sim/).
- **Detected as a regular SIM**: nSIM checks the card type on first access. Open the **SIM** tab and check **SIM Type** under **Current SIM**. If it says **Regular SIM** (or the **eSIM** tab says **This SIM Doesn’t Support eSIM**) even though you know it is an eSIM card, click **Check Again**. Once recognized, nSIM displays "eSIM chip detected. eSIM management is now available."
- **Shows Unable to Read eSIM Chip**: the card may have recently powered up or be busy (for example, handling VoWiFi authentication). Wait a few seconds and click **Reload**.
- **Transferring a number.** For a regular SIM, open **SIM › Carrier eSIM Transfer**. Check pending requests with the carrier before retrying. Avoid deleting profiles or resetting the chip. See [Transfer Your Number to an eSIM](/en/guides/devices/esim-transfer/).

## Profile Download Fails

After switching devices or losing the connection, return to the original device. **If the outcome is unclear, don’t rescan the activation code yet.** For regular manual downloads, nSIM automatically shrinks the write segment size if the card rejects a larger segment (`SW=6700`) before commit; ODSA transfer orders never auto-restart on `SW=6700` and stay open for reconciliation instead. Refresh profiles and notifications and check whether the SIM changed. Reselect the target if the chip changed. Check available space before considering any deletion. Keep your active number intact. Continue only after confirming the profile wasn’t installed.

1. **Activation code.** Paste the complete `LPA:1$…` value into **SM-DP+ Address**. Add a **Confirmation Code** if required. Check that the code is still valid before retrying.
2. **Busy card.** Wait for any write to finish. Close other smart card tools using the reader.
3. **Insufficient space.** Deletion is irreversible. Keep existing profiles until the carrier confirms reissue options. Ask whether you can use a larger eUICC.
4. **Network access.** SM-DP+ downloads and SM-DS searches try up to three available proxy nodes before using a direct host connection if no node can connect. The SIM’s VoWiFi egress setting is separate. Test the host path with only the server name from the carrier. Keep the full activation code out of the terminal.

   ```bash
   host='smdp.example.org'
   curl -Iv --connect-timeout 10 "https://$host/"
   ```

   An HTTP response, even a 404 at the root path, indicates reachability. For timeouts check DNS and routing. For certificate errors check the hostname and host clock.

## No Network and VoWiFi Does Not Start After Switching

A profile without a saved policy defaults to **Airplane Mode** on, with **Mobile Data** and **VoWiFi** off. Generic Linux MBIM modems may still register.

Disabling **Airplane Mode** stops VoWiFi and restores the saved **Mobile Data** policy. Check [roaming risks](/en/guides/devices/prevent-roaming-charges/) before using an overseas SIM.

Open the **SIM** tab and turn off **Airplane Mode** or turn on **VoWiFi** under **Network & Calls** as needed; see [Enable or Disable Mobile Data on a SIM](/en/guides/devices/card-data/) and [Enable VoWiFi](/en/guides/calls/enable-vowifi/). Before switching next time, you can also open an inactive profile and preset its policy under **Network & Calls**.

## Clicking Enable Reports That Switching Did Not Finish

Check the **Enabled** badge after refreshing. On modems that report SIM readiness events, nSIM waits up to a default 12-second event window (and attempts to power the SIM slot back up when supported if the slot stays powered down), though some cards or readers still need longer for a reset to settle and may hide a successful switch at first. If the original profile is still active, check carrier restrictions and wait for the device to go idle. Retrying interrupts calls and data and may trigger roaming on the new SIM. Confirm the original SIM and profile before retrying.

## Cannot Delete a Profile

:::danger
Deleting a profile cannot be undone, and many activation codes work only once. Deleting a profile does not cancel your phone number or plan—the carrier may continue billing you.
:::

Switching or disabling interrupts voice, VoWiFi and data. Switching may also trigger roaming. Verify the chip and carrier restrictions before switching to another profile or disabling the only active one. Wait for the target to show as disabled before choosing **Delete Profile**.

## SM-DP+ Notifications Fail to Send

Every download, enable, disable, or delete operation makes the eUICC generate a receipt notification for nSIM to deliver to the carrier's server. Many carriers require a delete receipt before they allow you to re-download the same number on another device.

- **Pending verification.** Match the operation, chip, and notification first. Until the outcome is clear, avoid resubmitting or removing the notification from the SIM.
- **Connection timeout or DNS failure.** Check host connectivity and available nodes under [Profile Download Fails](#profile-download-fails). For 408 or 429, wait before retrying. Confirm that the matching notification remains unsent, then click **Resend** under **eSIM › SM-DP+ Notifications › Stored on Card**.
- **Carrier returns a permanent `404` / `400` rejection, or the notification has no SM-DP+ address**: open the entry to inspect the failure reason and **Raw Error**.

  :::caution
  Confirm the carrier no longer needs this receipt before removing it: once you click **Remove from Card**, this host will no longer attempt delivery. If no other device sent the notification either, the carrier will not know the profile was deleted, and some carriers will block re-downloading the same profile.
  :::

  Remove the receipt only if the carrier confirms it is no longer needed. A `4xx` response alone is insufficient.

## Carrier eSIM Transfer (ODSA) Fails or Is Interrupted

The transfer error card classifies failures by cause and provides **Technical Details**, **Copy Diagnostic Info**, and **Open Carrier Help** when the carrier supplies an HTTPS help link. Match your symptom below:

- **Lost track of an undownloaded eSIM after a disconnect, restart, SIM swap, or closing the dialog**: Orders and duplicate-prevention locks are persisted to the database before outbound submission, so disconnects, restarts, SIM swaps, and closing the dialog do not lose the order; encrypted short-term download secrets remain valid for up to 24 hours. Reopen **Carrier eSIM Transfer** and click **Resume Session** if **Unfinished Transfer Session Found** appears, or—even if the source SIM is removed or offline—open **ODSA Orders** from the **Devices** list (desktop list toolbar or the row above the list on mobile). If the source SIM changes during a cross-device transfer, nSIM keeps the order open with **The source SIM changed. You can still download to the original eUICC.** so you can still complete the download. Inside the carrier WebSheet, use **Minimize (Keep Session)** rather than **End Verification** if you plan to return.
- **Download interrupted, cancellation uncertain, or order shows Review required / Submission unconfirmed / Profile Download In Progress or Needs Reconciliation**: The request was sent or the download was submitted to the chip without finishing reconciliation. **Do not resubmit the transfer or download again.** Use the actions currently offered in **ODSA Orders** in order: run **Check Local eUICC** first to inspect profiles and installation receipts without contacting the carrier (if it reports **ICCID present without a matching receipt. Do not download again.**, do not retry); if unresolved, confirm **Check Carrier and SM-DS** (only a unique verified carrier match can restore missing credentials); if both remain inconclusive, note upfront that **previewing may consume a carrier download attempt (up to 2 probes per order, counted before auth with no refund on disconnect, and never releasing locks)** before confirming **Probe SM-DP+**. Note that **Pause Order** only hides the dialog view and **Cancel Download Attempt** in preview cancels only the current attempt—neither cancels the carrier order.
- **Target eUICC is damaged or unreadable and cannot download**: Do not retry blindly or force-close the order. Open **ODSA Orders** and click **Mark Target Chip as Faulty** to block normal downloads while preserving locks and evidence. When contacting carrier support, **note upfront that the support bundle contains full card numbers and the target EID without redemption secrets—share it only with your carrier over a trusted channel (never upload it publicly, and clear your clipboard manually after copying)** before clicking **Generate Carrier Support Bundle**. Once the carrier confirms the original order is closed and provides a reference, **note upfront that closing clears locally stored download credentials and releases the lock without canceling the carrier order**; after verifying the evidence, select **Mark Closed by Carrier**, enter the **Evidence Reference**, and confirm **Close Order / Mark Closed by Carrier**.
- **Carrier returned only an SM-DP+ address with no activation code**: Some carriers bind pending profiles directly to the chip’s EID on their server without issuing a separate activation code. The panel shows **The carrier returned only the SM-DP+ address (no activation code)** with no reveal-code button—just click **Download to Target eUICC** directly to hand off the download.
- **ODSA writes are frozen after restoring a backup or rolling back**: Backups and rollback snapshots omit short-lived redemption secrets, so replacing the database automatically freezes ODSA writes to prevent duplicate requests.
  - **Database restored. ODSA writes are frozen. Check carrier records since the snapshot even if the list is empty.**: Verify all carrier transfer activity since the snapshot first, then sign in as a full-device administrator, open **ODSA Orders**, check **I verified carrier records or independent evidence since the snapshot**, and click **Unfreeze After Review**.
  - **Key or lock checks failed. Restore the original database and matching master key. Manual unfreezing is unavailable.**: The database and master key do not match or lock verification failed—stop nSIM and restore the original database together with its matching `data/secrets/master.key`.
  - **Update checks are pending. ODSA writes are frozen.**: Wait for the software update trial check to complete; the freeze clears automatically.
- **Submission blocked for insufficient space or prompts that space is unknown**: Managed targets with less than 81,920 bytes free are blocked automatically—choose a target chip with enough free space or verify which existing profiles can safely be removed (deletion is irreversible). If the chip does not report free space, nSIM prompts before submitting—**continuing when space is unknown may result in an order that cannot install on that chip**.
- **Cannot reach the carrier server, timeout, carrier `5xx` maintenance, or rate limiting**: The card reports a temporary network or carrier gateway issue. Check host connectivity and any proxy or regional restrictions first. When the carrier returns `429` or `503` with a retry delay, wait for the cooldown countdown to finish before clicking **Retry** instead of retrying repeatedly.
- **Active session conflict or 4FF conversion intent conflict**: Another unfinished order or unverified 4FF conversion intent exists for the same source and target. Resume or reconcile the existing order in **ODSA Orders**, or click **Check Conversion Intent** for a 4FF conversion before taking any further action.
- **Installed but still inactive, showing Carrier Activation Still Required**: Some carriers require post-install activation confirmation. When the target device is idle, click **Complete Carrier Activation** (which may briefly switch to the new profile to re-authenticate and interrupt active connections on that device); if activation is still pending, click **Refresh Status** shortly.
- **No Carrier Candidates listed**: If the dialog reports that local carrier config lacks dedicated ODSA entries, click **Check Carrier Config Update** to check for signed updates on demand. If no preset URL is available afterward, or if the distribution service is rate-limited or has not published that network yet, enter the carrier’s HTTPS server URL manually.
- **Shows no trusted OIDC callback host allowlist configured**: Interactive external OIDC sign-in is disabled by default. If needed, set [`odsa.oidc_callback_allowed_hosts`](/en/reference/config-file/#odsa) in `config.yaml` and restart nSIM.
- **Carrier reports incompatible device or declines eligibility**: Check **ODSA Terminal Identity** in the dialog. When your global or device profile is Apple/iOS, ODSA uses a standard Android profile by default without affecting VoWiFi, VoLTE, or eSIM download TAC; to try another model for that request, expand **Advanced Protocol & Terminal Options** and change **Terminal Profile Preset**. Some carriers still restrict ODSA to specific plans or devices.
- **Dialog shows SIM card changed on this device**: nSIM detected a SIM change or instability and cleared the previous SIM’s draft URLs and form fields automatically. Wait for the SIM to stabilize, click **Rediscover**, and verify the source and target cards before continuing (already-submitted cross-device orders remain accessible in **ODSA Orders**).
- **Shows Source ICCID matches this card**: You cannot transfer a subscription back onto the same target chip; pick another target eUICC (or another SE with a different EID on a multi-chip device) or an external phone.
- **Transfer token expired or server URL required**: When a transfer token expires, the export tab offers **Request Again** and the redeem tab prompts you to request a new token—neither signs the administrator out. Standalone cross-device token redemption requires the HTTPS `server_url` returned by the source device when the token was issued.
