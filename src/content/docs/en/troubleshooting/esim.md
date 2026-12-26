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
- **Transferring a number.** The transfer option may disappear for a regular SIM. Check pending requests with the carrier before retrying. Avoid deleting profiles or resetting the chip. See [Transfer Your Number to an eSIM](/en/guides/devices/esim-transfer/).

## Profile Download Fails

**If the outcome is unclear, don’t rescan the activation code yet.** Refresh profiles and notifications and check whether the SIM changed. Reselect the target if the chip changed. Check available space before considering any deletion. Keep your active number intact. Continue only after confirming the profile wasn’t installed.

1. **Host cannot reach the overseas SM-DP+ server (most common on networks with restricted international access, such as mainland China broadband)**:
   - **Cause**: eSIM downloads connect to the carrier's SM-DP+ server directly over the **host's own network**—they do **not** use the VoWiFi outbound proxy nodes configured inside nSIM. Direct connections from mainland China broadband to many overseas SM-DP+ domains frequently hit timeouts, connection resets, DNS poisoning, or TLS handshake failures.
   - **How to check**: extract the server hostname from your activation code (`LPA:1$<SM-DP+ address>$…`) and test reachability from the nSIM host:

     ```bash
     curl -Iv https://<SM-DP+ address>
     ```

     A completed TLS handshake and any HTTP response (even `404` or `405`) means the server is reachable. Timeouts, resets, or certificate errors mean the network path is blocked.
   - **How to fix**: route the nSIM host's international traffic through a router-level transparent proxy or VPN, confirm `curl` succeeds, then retry the download in the web UI. Do **not** set `HTTP_PROXY` or `HTTPS_PROXY` environment variables on the nSIM container or process—those interfere with nSIM's own node routing and downloads (see [Kernel Downloads, Subscription Refreshes, and Node Checks All Fail](/en/troubleshooting/proxy/#kernel-downloads-subscription-refreshes-and-node-checks-all-fail)).
2. **Incomplete or already-used activation code, or missing confirmation code**:
   - If nSIM reports that no default SM-DP+ address is set, paste the full `LPA:1$…` activation code into **SM-DP+ Address** so the form parses and fills the fields automatically.
   - If the carrier also issued a confirmation code, enter it in **Confirmation Code** (or fill it in on the **Confirm Installation** preview screen).
   - Most activation codes are single-use. If an earlier download failed partway through or the code was already redeemed on a phone, ask the carrier to reissue it.
3. **Card is held by another smart card tool or busy with another write**:
   - While a download is running, the same card rejects other eSIM write operations; wait for the active operation to finish.
   - With a USB reader, close other smart card tools on the host. See [Exclusive Access and Releasing to Other Apps](/en/guides/devices/card-reader/#exclusive-access-and-releasing-to-other-apps).
4. **Insufficient free space, Confirm Installation timed out, or slow card write**:
   - If the preview screen warns that free space may not be enough, delete unused profiles first to free memory.
   - The preview screen runs a countdown timer; if it expires, the download cancels automatically and you can start it again.
   - During installation, nSIM automatically sizes APDU write chunks for the active transport or reader (handling eligible `SW=6700` length rejections via a single 120-byte retry before fetching the package or splitting it into 120-byte chunks in memory afterward without re-requesting the package from SM-DP+). Large profiles on USB card readers can take up to a minute to finish writing flash—do not close the window or unplug the reader, and always refresh profiles and **SM-DP+ Notifications** before reusing an activation code if an error occurs.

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
- **Connection timeout or DNS failure.** Check host connectivity using step 1 under [Profile Download Fails](#profile-download-fails). Confirm that the matching notification remains unsent, then click **Resend** under **eSIM › SM-DP+ Notifications › Stored on Card**.
- **Carrier returns a permanent `404` / `400` rejection, or the notification has no SM-DP+ address**: open the entry to inspect the failure reason and **Raw Error**.

  :::caution
  Confirm the carrier no longer needs this receipt before removing it: once you click **Remove from Card**, this host will no longer attempt delivery. If no other device sent the notification either, the carrier will not know the profile was deleted, and some carriers will block re-downloading the same profile.
  :::

  If the carrier server permanently rejects it (`4xx`), the server is decommissioned, or the notification has no address, resending will not succeed—once confirmed, click **Remove from Card**.

## Carrier eSIM Transfer (ODSA) Missing Server or Rejected

- **No Carrier Candidates listed**: If the dialog reports that local carrier config lacks dedicated ODSA entries, click **Check Carrier Config Update** to check for signed updates on demand. If no preset URL is available afterward, or if the distribution service is rate-limited or has not published that network yet, enter the carrier’s HTTPS Entitlement server URL manually.
- **Carrier reports server busy, incompatible device, or declines eligibility**: When a carrier server returns `429` or `503` with a valid `Retry-After` header, nSIM automatically waits and retries up to twice (at most 30 seconds per wait). For device compatibility errors, check **ODSA Terminal Identity** in the dialog: when your global or device profile is Apple/iOS, ODSA automatically uses a standard Android profile by default without affecting VoWiFi, VoLTE, or eSIM download TAC; to try another model for that request, expand **Advanced Protocol & Terminal Options** and change **Terminal Profile Preset**. Target selection supports external device EIDs, distinct-EID chips on the same host, and online empty/no-IMSI eUICC card readers, though some carriers still restrict ODSA to specific plans or devices.
- **Dialog shows SIM card changed on this device**: nSIM detected a SIM change or instability and cleared the previous SIM’s URLs, form fields, and session state automatically. Wait for the SIM to stabilize, click **Rediscover**, and verify the source and target cards before continuing.
