---
title: Make Your First VoWiFi Call
description: Enable VoWiFi on a SIM in Airplane Mode and place and answer a test call in your browser.
sidebar:
  order: 2
---

VoWiFi connects your SIM card back to your carrier over the internet while its cellular radio stays off (in Airplane Mode), so you can make calls and send or receive SMS without local cell service. This walkthrough uses a local SIM with VoWiFi support and takes about 15 minutes.

:::tip
Standard consumer SIMs from China's three major carriers generally do not support standard VoWiFi. If you are using an overseas SIM (such as Hong Kong or US), **keep Airplane Mode on**, configure an egress node for that country via [Set Up VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/), and then jump directly to [Step 3: Enable VoWiFi](#step-3-enable-vowifi) on this page.
:::

## Before You Begin

- A managed modem with a SIM card whose carrier plan has VoWiFi enabled. For local direct connections, make sure the **Region** chosen during first-time setup matches the SIM's home country.
- nSIM opened over `https://`, or locally on the nSIM host via `localhost` / `127.0.0.1`. Browsers allow microphone access only in secure contexts — see [Put nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/).
- A microphone and speakers (or headset) connected to your computer.

## Step 1: Confirm Carrier Parameters Support VoWiFi

Open **Devices**, select your device, switch to the **SIM** tab, open **Advanced**, and check the **Carrier Parameters** section header:

- **VoWiFi allowed** means a compatible carrier configuration is available — go back to the **SIM** tab and continue.
- **VoWiFi blocked** or a message saying no preset matches means this SIM cannot enable VoWiFi through the default setup; try another SIM that supports VoWiFi.

## Step 2: Check VoWiFi Egress

For a carrier restriction, check the SIM’s eligibility. If the identity is unavailable, check [External Terminal Identity](/en/guides/devices/terminal-identity/) before changing nodes.

VoWiFi connects to your carrier's gateway (ePDG). When the SIM's home country matches the host's **Region**, nSIM connects directly over the host's own network with no proxy node needed:

1. On the **SIM** tab, locate the **VoWiFi Egress** row.
2. A local SIM should show **Auto · Local direct**.

If it shows **No available nodes**, **Region** usually does not match the SIM's country. For a local SIM, update **Region** under **Settings › Managed Devices** to your host's actual country or region; for an overseas SIM, follow [Set Up VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/). For why carriers care where connections originate, see [Why VoWiFi Cares Where You Connect From](/en/concepts/vowifi-egress/).

## Step 3: Enable VoWiFi

1. Switch to the device's **Status** tab. In the **SIM** section, confirm **Airplane Mode** is on (radio off, disconnected from cell towers), then turn on **VoWiFi**.
2. Watch the **VoWiFi Call Readiness** bar underneath: the five stages — **SIM**, **Access**, **Tunnel**, **IMS**, and **Register** — turn green in order.
3. Once all five stages are green, **Voice** and **SMS** both show **Available**, and the top banner reads **VoWiFi · Connected** (with the subtitle **Airplane Mode · Connected via VoWiFi**), the SIM is ready for calls.

If the bar stalls on one stage, the first stage that has not turned green shows where setup stopped. See [Calls Won't Connect or Have No Audio](/en/troubleshooting/calls/) to diagnose it.

## Step 4: Place a Test Call

Wait until registration turns green before dialing. Check that the selection marker is next to the SIM you just configured.

Open the **Voice** page (it opens on **Dialer** by default) and choose this SIM under **Calling From**. The call button updates to **Call via VoWiFi**. Enter your mobile phone number, click **Call via VoWiFi**, and allow microphone access when your browser prompts you.

Once you answer on your phone, the interface switches to the active call panel showing call duration, **VoWiFi**, the audio codec, and the other party's number. Confirm audio works both ways, then hang up.

![Active call panel showing duration, VoWiFi, audio codec, and remote number, with Mute, Hold, and End buttons below](../../start/images/first-vowifi-call/in-call.png)

## Step 5: Answer an Incoming Call

Leave any nSIM page open in your browser and call this SIM's number from your phone. An incoming call bar appears at the top of the page showing **VoWiFi**, your SIM's number, and the caller's number; click **Answer** to open the call panel and talk.

![Incoming call banner showing VoWiFi, Incoming Call with local number, caller number, and Decline and Answer buttons](../../start/images/first-vowifi-call/incoming.png)

Your SIM is now placing and answering VoWiFi calls with its cellular radio off, and SMS also flows over VoWiFi automatically.

:::note
Do not use nSIM to dial emergency numbers such as 110, 112, or 911 — nSIM blocks emergency calls. Use a regular phone for police, fire, or medical emergencies.
:::

## Next Steps

- [Answer Calls on Your Phone](/en/guides/calls/answer-on-phone/): receive call alerts even when the desktop browser is closed.
- [Set Up VoWiFi Egress Nodes](/en/guides/proxy/vowifi-egress-nodes/): configure VoWiFi egress for overseas SIMs.
- [Three Ways to Make Calls](/en/concepts/call-types/): compare VoWiFi, VoLTE, and modem native calls.
- [Feature Maturity](/en/concepts/maturity/): see which calling features are verified on real hardware.
