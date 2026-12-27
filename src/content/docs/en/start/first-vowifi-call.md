---
title: Make Your First VoWiFi Call
description: Use VoWiFi with a card reader or modem to place and answer a call in your browser.
sidebar:
  order: 2
---

Use a SIM with Wi-Fi calling enabled to place and answer a browser call. nSIM blocks VoWiFi for SIMs with a mainland China home network (MCC 460). Changing the exit cannot lift this restriction. Use [VoLTE](/en/guides/calls/enable-volte/) on a compatible modem.

:::caution
An overseas SIM in a modem can incur charges at power-on. Generic Linux MBIM modems may stay registered during VoWiFi and Windows may auto-connect. Check [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/) first. If you cannot verify the radio state at boot or the saved SIM policy, use a [USB reader](/en/guides/devices/card-reader/) without a cellular radio. Plan charges still apply to calls and SMS.
:::

## Before You Begin

- nSIM recognizes the SIM in a managed reader or modem. Set **Region** to the host’s actual location. Check carrier parameters and egress for overseas SIMs too.
- nSIM opened over `https://`, or locally on the nSIM host via `localhost` / `127.0.0.1`. Browsers allow microphone access only in secure contexts — see [Put nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/).
- A microphone and speakers (or headset) connected to your computer.

## Step 1: Confirm Carrier Parameters Support VoWiFi

Open **Devices**, select your device, switch to the **SIM** tab, open **Advanced**, and check the **Carrier Parameters** section header:

- **VoWiFi allowed** means the policy permits an attempt. Confirm that your carrier has enabled the service.
- For **VoWiFi blocked**, check the home network first. If no preset matches, ask the carrier for its ePDG address and requirements.

## Step 2: Check VoWiFi Egress

For a carrier restriction, check the SIM’s eligibility. If the identity is unavailable, check [External Terminal Identity](/en/guides/devices/terminal-identity/) before changing nodes.

VoWiFi connects to your carrier's gateway (ePDG). When the SIM's home country matches the host's **Region**, nSIM connects directly over the host's own network with no proxy node needed:

1. On the **SIM** tab, locate the **VoWiFi Egress** row.
2. A local SIM should show **Auto · Local direct**.

If it shows **No available nodes**, **Region** usually does not match the SIM's country. For a local SIM, update **Region** under **Settings › Managed Devices** to your host's actual country or region; for an overseas SIM, follow [Set Up VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/). For why carriers care where connections originate, see [Why VoWiFi Cares Where You Connect From](/en/concepts/vowifi-egress/).

## Step 3: Enable VoWiFi

:::caution
Turning on **Airplane Mode** interrupts cellular calls, mobile data and proxies using this SIM. Readers have no cellular radio and skip this switch.
:::

1. On **Status**, find **SIM**. On a modem with radio control, confirm **Airplane Mode** is on. Then enable **VoWiFi**.
2. Watch the **VoWiFi Call Readiness** bar underneath: the five stages — **SIM**, **Access**, **Tunnel**, **IMS**, and **Register** — turn green in order.
3. Look for **VoWiFi · Connected**. Check **Voice** and **SMS** separately. Wait for **Voice** to show **Available** before dialing.

If the bar stalls on one stage, the first stage that has not turned green shows where setup stopped. See [Calls Won't Connect or Have No Audio](/en/troubleshooting/calls/) to diagnose it.

## Step 4: Place a Test Call

Test calls may cost money. Use your own regular phone number. nSIM does not support emergency calling. For emergencies use a phone that can reach local emergency services.

Open the **Voice** page (it opens on **Dialer** by default) and check the carrier beside its icon and the SIM number under **Calling From**. The call button updates to **Call via VoWiFi**. Enter your mobile phone number, click **Call via VoWiFi**, and allow microphone access when your browser prompts you.

Once you answer on your phone, the interface switches to the active call panel showing call duration, **VoWiFi**, the audio codec, and the other party's number. Confirm audio works both ways, then hang up.

![Active call panel showing duration, VoWiFi, audio codec, and remote number, with Mute, Hold, and End buttons below](../../start/images/first-vowifi-call/in-call.png)

## Step 5: Answer an Incoming Call

Leave any nSIM page open in your browser and call this SIM's number from your phone. An incoming call bar appears at the top of the page showing **VoWiFi**, your SIM's number, and the caller's number; click **Answer** to open the call panel and talk.

![Incoming call banner showing VoWiFi, Incoming Call with local number, caller number, and Decline and Answer buttons](../../start/images/first-vowifi-call/incoming.png)

A successful call confirms voice only. Test SMS may incur charges. Check the plan and wait for **SMS** to show **Available** before exchanging messages with another phone. See [SMS troubleshooting](/en/troubleshooting/sms/).

## Next Steps

- [Answer Calls on Your Phone](/en/guides/calls/answer-on-phone/): receive call alerts even when the desktop browser is closed.
- [Set Up VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/): configure VoWiFi egress for overseas SIMs.
- [Three Ways to Make Calls](/en/concepts/call-types/): compare VoWiFi, VoLTE, and modem native calls.
- [Feature Maturity](/en/concepts/maturity/): see which calling features are verified on real hardware.
