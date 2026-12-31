---
title: Make Calls in Your Browser
description: Pick a SIM in the nSIM web UI to dial and answer calls using your computer's or phone's microphone and speaker.
sidebar:
  order: 3
---

Select a SIM on the **Voice** page to dial directly using your browser's microphone and speaker. When a call comes in, an incoming-call banner pops up at the top of every open nSIM tab.

## Before You Begin

- VoWiFi or VoLTE is ready on the SIM. See [Enable VoWiFi](/en/guides/calls/enable-vowifi/) or [Enable VoLTE](/en/guides/calls/enable-volte/). Native modem calls also work with cellular registration, voice service and a compatible audio device.
- **Open nSIM over `https://` or `localhost` on the host machine**: browsers only grant microphone access in secure contexts; opening nSIM via `http://` with a LAN IP cannot place calls. See [Put nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/).
- **Direct network reachability between your browser and the nSIM host** (same LAN, or connected over a VPN such as Tailscale or WireGuard): browser call audio travels directly over WebRTC. If you only reach nSIM through a public reverse proxy, the UI loads and incoming calls appear, but neither side will hear audio after answering.

## Placing a Call

Calls may incur charges. nSIM does not provide emergency calling. Only recognized emergency numbers are blocked. Use a regular phone in an emergency.

1. Open **Voice › Dialer**. Under **Calling From**, check the carrier icon, carrier name, and the SIM’s number. With multiple devices, open the SIM picker to search by device name, carrier, or number. On phones, you can also tap **Call** on the bottom communication bar in device details to preselect that SIM. You cannot change devices during a call.
2. Enter the number. Hold **0** for `+`. Service codes are checked before dialing. For balance inquiries, see [USSD](/en/guides/devices/ussd/).
3. Click the dial button (it indicates the active path, such as **Call via VoWiFi**, **Call via VoLTE**, or **Call** for modem native voice). On your first call, click **Allow** when the browser asks for microphone access.

The four major mainland Chinese carriers appear in the interface language based on the SIM’s home network and carrier name. Check the device status for roaming.

If a microphone is unavailable, the call may start in listen-only mode. Keypad tones still work. Denying microphone access does not activate this mode.

![Dialer page showing Calling From, number input, keypad, dial button, Recents, and Voicemail](../../../guides/calls/images/call-in-browser/pc-voice.webp)

If the button shows **Unable to Call**, the reason appears right underneath; check [Call Button Shows Unable to Call](/en/troubleshooting/calls/#call-button-shows-unable-to-call) to resolve it.

While an outgoing **Call via VoWiFi** or **Call via VoLTE** is ringing, nSIM plays a local ringback tone and automatically switches to the carrier's audio stream as soon as early media audio arrives (IMS `183`) (such as custom ringback tones or carrier announcements; hearing early carrier audio does not mean the UI has entered an answered state). If an outgoing modem native **Call** fails to connect and the modem reports a failure reason, nSIM displays the redacted reason.

Keypad tones are enabled by default. To silence them, turn off **Keypad Tones** under **Settings › Voice** (or **More › Voice Settings** at the top right of the **Voice** page). This setting applies to the current browser only.

## In-Call Controls

Once connected, the dialer switches to the in-call panel showing call duration, call path, audio codec, and the other party's number.

![In-call panel showing duration, VoLTE, AMR-WB 16 kHz, caller number, and Mute, Hold, End, and Transfer buttons](../../../guides/calls/images/call-in-browser/in-call.png)

- **Hold and resume**: click **Hold** to pause the call, then **Resume** to continue. Some carrier networks respond slowly and may take over ten seconds (the button shows **Holding…** meanwhile).
- **IVR / keypad menus**: use the dialpad directly when asked to press a digit (for example, "press 1 for support"); on mobile, tap **Keypad** first.
- **Second incoming call**: a **Call Waiting** banner appears at the top. Click **Hold & Answer** to hold the active call and answer the new one, then click **Switch** to toggle between them; clicking **Decline** leaves the current call undisturbed.

Whether **Hold** and keypad tones work on modem native calls depends on modem hardware. Call transfer, multiparty conferencing, and other carrier-dependent features are covered in [Advanced Calling Features](/en/reference/advanced-call-features/).

## Calling from a Mobile Browser

You can also dial and answer directly from **Voice** in a mobile browser, where active calls expand to full screen. However, a web page cannot ring persistently on the lock screen, and mobile operating systems suspend browser audio and microphone access when you lock the screen or switch apps. For reliable incoming calls on a phone, see [Answer Calls on Your Phone](/en/guides/calls/answer-on-phone/) or [Answer Calls with Linphone](/en/guides/calls/linphone/).
