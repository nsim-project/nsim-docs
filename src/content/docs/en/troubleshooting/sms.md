---
title: SMS Not Sending or Receiving
description: Troubleshoot sent messages staying on one checkmark, Not Delivered errors, messages never arriving at the recipient, and missing incoming SMS.
sidebar:
  order: 5
---

Match your symptom below when sending or receiving SMS fails. For regular sending, bulk SMS, and scheduling, see [Send, Bulk-Send, and Schedule SMS](/en/guides/sms/send-sms/). If the message already appears in the web UI and only the push notification is missing, go straight to [SMS Arrives Without a Push Notification](/en/troubleshooting/mobile-and-notifications/#sms-arrives-without-a-push-notification).

## Sent SMS Stays on a Single Checkmark

This is not an error—**do not rush to resend**. The recipient has likely already received the message, and resending delivers a duplicate and charges you twice. Check with the recipient directly if you need to confirm delivery.

Hover over the checkmark to see why:

- **Sent over cellular**: when a modem sends SMS over the cellular network, carriers do not return a delivery receipt, so it stays on one checkmark ("Sent over the cellular network. The carrier returns no delivery receipt, so delivery can’t be confirmed.").
- **Sent over VoWiFi or VoLTE**: some carriers never return delivery receipts, or the receipt is still in transit ("Submitted, waiting for the network to acknowledge. It may already be delivered; check before resending.").
- **Two faded checkmarks**: a long message was split into multiple segments, and only some segments have been acknowledged so far. Do not resend the whole message.

## Message Shows Not Delivered

If the SIM restricts outgoing SMS to VoWiFi, sending cannot fall back to cellular. Otherwise nSIM picks the sending route automatically in order: **VoWiFi → VoLTE → Cellular**. Click **Not Delivered › View Reason** next to the failed message, note **Sent Via** and **Error Details**, then check below:

- **Recent SIM change, reconnection, or partial submission.** Each send is tied to the original SIM and session. The original failure record remains. Check which segments were submitted before retrying and avoid resending on a new SIM.
- **SIM is in Airplane Mode and VoWiFi is not ready**: with the radio off and VoWiFi disconnected, no route is available. To send over VoWiFi, repair the tunnel first (see [VoWiFi Will Not Connect](/en/troubleshooting/calls/#vowifi-will-not-connect)). To send over cellular, open the **SIM** tab, turn off **Airplane Mode**, and wait for the modem to register before trying again.
- **Local network is 4G-only (2G/3G shut down) and neither VoLTE nor VoWiFi is ready**: sending SMS over the legacy cellular path requires falling back to 2G/3G. Where 2G/3G has been retired, sending waits tens of seconds and times out. Enable [VoLTE](/en/guides/calls/enable-volte/) or [VoWiFi](/en/guides/calls/enable-vowifi/) first.
- **No balance, plan excludes SMS, or roaming blocked**: **Error Details** usually contains a network rejection code. Confirm your balance and SMS permissions with the carrier.
- **Recipient number exceeds 20 digits**: nSIM rejects numbers longer than 20 digits immediately. Check for extra pasted characters or prefixes and retry.

After confirming that nothing was submitted and the original SIM is available, click **Not Delivered › Resend**. This option is unavailable once the original SIM is removed.

## Shows Sent, but the Recipient Never Got It

- **Number was normalized or formatted unexpectedly**: if "Will be sent to …" appeared under the input field while composing, nSIM rewrote the number (for instance, converting an `00` international prefix to `+` or stripping an extra `+86` from a Chinese service short code) and sent to the displayed number. Verify formatting in [Number Formats](/en/guides/sms/send-sms/#number-formats).
- **Country code added to a non-Chinese local short code**: nSIM strips extra country codes automatically for Chinese service numbers (such as `10086` or `95588`), but not for short codes in other countries. With a country code attached, the carrier may accept the message yet never deliver it—send to the raw short code instead.
- **Cross-border SMS filtered by the recipient's carrier**: international SMS is frequently dropped silently by anti-spam or anti-fraud gateways on the receiving carrier (sometimes even after returning a delivery receipt). The only workaround is sending from a SIM issued in the recipient's country.

## Not Receiving Incoming SMS

If the storage warning is visible, check the [SIM and modem slots](#hardware-sms-storage-nearly-full) first.

Work down the most likely causes in order:

1. **New SIM defaults to Airplane Mode while VoWiFi is not connected (most common)**: in Airplane Mode, SMS can arrive only over VoWiFi. Confirm all five stages of **VoWiFi Call Readiness** are green on the device's **Status** tab (otherwise see [VoWiFi Will Not Connect](/en/troubleshooting/calls/#vowifi-will-not-connect)). Turning off Airplane Mode interrupts VoWiFi and may incur roaming charges. If cellular service is appropriate, turn off **Airplane Mode** on the **SIM** tab.
2. **Device is offline, unregistered, or in an area without 2G/3G and without VoLTE**: check the **Devices** page to confirm the device is online and the SIM is recognized and registered (see [Modem Not Appearing or SIM Not Detected](/en/troubleshooting/modems-and-sim/)). Where 2G/3G has been shut down, receiving cellular SMS also requires [VoLTE](/en/guides/calls/enable-volte/).
3. **Caught by an SMS blocking rule**: on the **SMS** page, open **⋯ › Blocking › Blocked Messages** (or go to **Settings › SMS › SMS Blocking**). If the message is there, click **Restore to Inbox** and adjust your rules; see [Block Spam SMS](/en/guides/sms/block-sms/).
4. **Zero balance, suspended account, or roaming restricted**: some overseas SIMs require an active balance or international roaming enabled even to receive SMS. Check account status with your carrier.
5. **`sms.suppress_binary` was changed manually (advanced)**: this option defaults to `false`. If you set it to `true` in `config/config.yaml`, some ordinary messages can be misclassified as SIM binary messages and silently dropped. Restarting interrupts calls and proxies. Wait until idle, set it back to `false` and restart nSIM.
6. **Just enabled or left VoWiFi.** Wait for cellular reception mode to recover, confirm the inserted SIM, and check both the inbox and blocked messages. A long message missing segments may need another scan.
7. **Direct delivery cannot be buffered.** Check **Settings › Data & Backup** for master key warnings. nSIM encrypts buffered messages per SIM. If the key is missing, [restore the original key](/en/troubleshooting/login-and-access/) before proceeding. Don’t overwrite it with a new one.

## Hardware SMS Storage Nearly Full

The device status and SMS list show this warning at 80% usage and clear it below 70%. A full SIM (`SM`) or modem (`ME`) can refuse incoming cellular SMS. Deleting web conversations only removes database records.

1. Restore the modem connection and check whether the slots clear after nSIM saves the messages. Confirm important messages are in the inbox and [back them up](/en/guides/deploy/backup-restore/).
2. **Redetecting or removing a SIM interrupts calls, data and proxies.** Wait until idle before redetecting the SIM. If old messages remain on the SIM, check roaming settings before inserting it in a phone. Save any messages missing from nSIM separately before clearing them from the SIM.
