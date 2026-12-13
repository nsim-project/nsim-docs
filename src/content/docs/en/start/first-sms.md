---
title: Plug In a Modem and Send Your First SMS
description: Manage a modem, register a SIM card on the cellular network, and send and receive a test SMS.
sidebar:
  order: 1
---

After installing nSIM, the first step is to bring a modem under management, connect its SIM card to the carrier network, and send and receive a test SMS. The whole walkthrough takes about 15 minutes.

## Before You Begin

- nSIM installed via [Install with Docker](/en/guides/deploy/install-docker/) or [Install with a Binary](/en/guides/deploy/install-binary/), with [first-time setup](/en/guides/deploy/first-login/) completed.
- A supported modem — see [Supported Modems and Hosts](/en/reference/supported-modems/).
- A local SIM card with its PIN lock removed that can already send and receive SMS in a phone.

:::caution
This walkthrough turns off Airplane Mode so the SIM registers on local cell towers, and sends one reply SMS. An overseas SIM roaming locally or sending SMS can incur roaming charges. Start with a local SIM to get familiar with the workflow; if you plan to use an overseas SIM, read [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/) first or jump straight to [Make Your First VoWiFi Call](/en/start/first-vowifi-call/).
:::

## Step 1: Connect the Modem

Insert the SIM card into the modem's SIM slot, plug the modem into your nSIM host over USB, and wait 10–15 seconds for the system to detect it. Skip this step if it was already connected during installation.

## Step 2: Manage the Modem

To avoid taking over cellular hardware used for other purposes on the host, nSIM does not manage newly connected modems automatically — you confirm each one once (see [How nSIM Identifies Devices and SIMs](/en/concepts/devices-and-cards/) for details).

1. Open the **Devices** page and click **Add Device**. This takes you to **Settings › Managed Devices** and starts scanning automatically.
2. Under **Other Devices**, expand your modem (each row shows its IMEI), enter a recognizable **Name** (such as `Office`), and click **Manage**.

![Settings › Managed Devices: an unmanaged modem expanded under Other Devices with Name field and Manage button](../../start/images/first-sms/admission-candidate.png)

Once managed, the modem moves to **Managed Devices** and appears in the **Devices** list. If your modem does not show up under **Other Devices**, see [Modem Missing or SIM Not Detected](/en/troubleshooting/modems-and-sim/).

## Step 3: Confirm the SIM Card Is Detected

Return to **Devices**, select the device, and open its **Status** tab. Right after being managed, it briefly shows **Starting**, then the top banner switches to **Airplane Mode** (**Controlled by SIM settings**). When the carrier name appears in the **SIM** section below, nSIM has detected the card.

New SIM cards start in Airplane Mode (radio off, not registered) by default so cards you do not want roaming will not connect to local towers the moment you plug them in.

## Step 4: Turn Off Airplane Mode to Register

In the **SIM** section, turn off **Airplane Mode**. The toggle spins for a few seconds while the cellular radio powers on, and the top banner updates to the carrier name along with **Voice and SMS only** and **Mobile Data off**.

Because **Mobile Data** stays off by default, this SIM handles only calls and SMS and will not consume cellular data. These toggles form the card's SIM policy and are saved per SIM — if you move this card to another modem later, the same policy follows it automatically (see [SIM Policy](/en/reference/card-policy/) for each switch).

If the status stays on **Searching for Network**, **Registration Denied**, or **Not Registered**, check [Device Status and Indicators](/en/reference/device-status/).

## Step 5: Send and Receive a Test SMS

From your phone, send a short test SMS (such as `Hello`) to this SIM's number. Within a few seconds, switch to the **SMS** page in nSIM and you will see a new conversation from your phone number with an unread badge.

Open the conversation, type a reply in the box at the bottom, and click **Send**. A checkmark (`✓`) next to the sent bubble means the message has been handed off to the carrier, and your phone should receive the reply within seconds.

![A conversation showing an incoming SMS and a reply sent from nSIM with a single checkmark](../../start/images/first-sms/sms-reply.png)

You now have a managed modem sending and receiving SMS end to end.

With multiple SIMs online, check the sending SIM before replying. Find new messages under **Unread**, then switch to **All** after reading. You can send and receive your first SMS without a translation service.

## Next Steps

- [Make Your First VoWiFi Call](/en/start/first-vowifi-call/): place calls and handle SMS over the internet while the SIM stays in Airplane Mode.
- [Forward SMS to Other Channels](/en/guides/sms/forward-sms/): route specific messages to Telegram, Feishu, or email.
- [Control Mobile Data per SIM](/en/guides/devices/card-data/): enable or block cellular data on individual SIMs.
- [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/): keep overseas SIMs from registering on local towers.
- [How nSIM Identifies Devices and SIMs](/en/concepts/devices-and-cards/): see how device IDs and SIM policies follow hardware and cards.
