---
title: Plug In a Modem and Send Your First SMS
description: Manage a modem, register a SIM card on the cellular network, and send and receive a test SMS.
sidebar:
  order: 1
---

After installing nSIM, the first step is to bring a modem under management, connect its SIM card to the carrier network, and send and receive a test SMS. The whole walkthrough takes about 15 minutes.

## Before You Begin

- Install nSIM and complete [initial setup](/en/guides/deploy/first-login/). See the [Deployment Method vs. Feature Matrix](/en/reference/platform-support/#deployment-method-vs-feature-matrix) when choosing a host or deployment method.
- A supported modem — see [Supported Modems and Hosts](/en/reference/supported-modems/).
- A local SIM card that can already send and receive SMS in a phone (if a SIM PIN lock is enabled, keep the PIN handy so you can unlock it in nSIM).

:::caution
Use a local SIM for this cellular test. SMS may incur charges. The modem may register on power-up and a saved policy may restore mobile data. For overseas SIMs, see [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/) first. Readers have no radio, so use the [VoWiFi tutorial](/en/start/first-vowifi-call/).
:::

## Step 1: Connect the Modem

Insert the SIM card into the modem's SIM slot, plug the modem into your nSIM host over USB, and wait 10–15 seconds for the system to detect it. Skip this step if it was already connected during installation.

## Step 2: Manage the Modem

On supported modems nSIM tries to set **Boot in Airplane Mode**. When an AT channel is available on recognized Qualcomm-based Quectel models, nSIM on Linux—and on Windows and macOS connected via userspace USB QMI—also tries to disable built-in IMS/VoLTE (traditional Windows AT serial and WWAN adapter mode leaves existing built-in IMS/VoLTE state untouched and does not automatically restore it). Successful writes take effect on modem restart and persist after management ends.

1. Open the **Devices** page and click **Add Device**. This takes you to **Settings › Managed Devices** and starts scanning automatically.
2. Under **Other Devices**, expand your modem (each row shows its IMEI), enter a recognizable **Name** (such as `Office`), and click **Manage**.

![Settings › Managed Devices: an unmanaged modem expanded under Other Devices with Name field and Manage button](../../start/images/first-sms/admission-candidate.png)

Once managed, the modem moves to **Managed Devices** and appears in the **Devices** list. If your modem does not show up under **Other Devices**, see [Modem Missing or SIM Not Detected](/en/troubleshooting/modems-and-sim/).

## Step 3: Confirm the SIM Card Is Detected

On **Devices**, select the modem and open **Status**. A carrier name under **SIM** means nSIM has read the card. New SIMs default to **Airplane Mode**, but the modem may already have registered before management began.

## Step 4: Turn Off Airplane Mode to Register

Turning off **Airplane Mode** stops VoWiFi and restores the saved **Mobile Data** setting. First confirm this is a local SIM with **Mobile Data** off. Under **SIM**, turn off **Airplane Mode** and wait for the modem status to confirm network registration.

The [SIM policy](/en/reference/card-policy/) follows the card between modems.

If the status stays on **Searching for Network**, **Registration Denied**, or **Not Registered**, check [Device Status and Indicators](/en/reference/device-status/).

## Step 5: Send and Receive a Test SMS

From your phone, send a test SMS to the SIM, then check the conversation in **SMS**. Delivery time varies.

Replies may cost money. Check the sending SIM and number before clicking **Send**. Confirm delivery on the phone before retrying.

![A conversation showing an incoming SMS and a reply sent from nSIM with a single checkmark](../../start/images/first-sms/sms-reply.png)

You now have a managed modem sending and receiving SMS end to end.

With multiple SIMs online, check the sending SIM before replying. Find new messages under **Unread**, then switch to **All** after reading. You can send and receive your first SMS without a translation service.

## Next Steps

- [Make Your First VoWiFi Call](/en/start/first-vowifi-call/): place calls and handle SMS over the internet while the SIM stays in Airplane Mode.
- [Forward SMS to Other Channels](/en/guides/sms/forward-sms/): route specific messages to Telegram, Feishu, or email.
- [Control Mobile Data per SIM](/en/guides/devices/card-data/): enable or block cellular data on individual SIMs.
- [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/)
- [How nSIM Identifies Devices and SIMs](/en/concepts/devices-and-cards/): see how device IDs and SIM policies follow hardware and cards.
