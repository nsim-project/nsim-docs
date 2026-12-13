---
title: Calls Fail to Connect or Have No Audio
description: Troubleshoot Unable to Call status, VoWiFi or VoLTE failing to connect, inactive EVS, one-way or silent call audio, and incoming calls not ringing.
sidebar:
  order: 6
---

Match your symptom below when outgoing calls are blocked, VoWiFi or VoLTE fails to come up, or calls connect without audio. For how the three call modes differ, see [Three Ways to Make Calls](/en/concepts/call-types/).

## Call Button Shows Unable to Call

The dialer displays the reason directly, and hovering over the device row shows a longer explanation:

| Reason | Fix |
| --- | --- |
| Device offline | The modem is not responding. Check recovery progress on the **Devices** page; see [Modem Not Appearing or SIM Not Detected](/en/troubleshooting/modems-and-sim/). |
| No SIM card in the slot | Confirm the SIM is seated firmly (for eSIM, confirm a profile is enabled). If a SIM is inserted yet shows missing, see [Modem Not Appearing or SIM Not Detected](/en/troubleshooting/modems-and-sim/#sim-inserted-but-shows-no-sim-or-unable-to-read-sim). |
| SIM locked or unreadable | Verify the PIN or PUK before trying again. For read errors, check the contacts and current slot |
| VoWiFi off on a reader | Readers have no cellular channel. Enable VoWiFi in the SIM policy |
| Airplane Mode | **Airplane Mode** is on and **VoWiFi** is off. Enable **VoWiFi** on the **SIM** tab, or turn off **Airplane Mode** to use cellular / VoLTE. |
| VoWiFi Not Established | **VoWiFi** is enabled, but the tunnel is not up yet. See [VoWiFi Will Not Connect](#vowifi-will-not-connect). |
| Searching, Registration Denied, Not Registered, or no available network | The radio is on but not registered. Check signal, antennas, balance, and roaming permissions; see [Signal Present but No Mobile Data](/en/troubleshooting/data-connection/). |
| No audio channel detected | The modem is registered, but USB audio is not active. On the **Devices** page, expand **Modem Settings Check**; note that applying it takes the device offline briefly for about 10–20 seconds, then click **Write & Restart**. |

If the **Call** button is active but hovering over the device row mentions circuit-switched fallback or an unconfirmed circuit-switched path, VoLTE is not ready and the modem will fall back to 2G/3G voice. In regions where 2G/3G has been shut down, those calls will fail—get [VoLTE](/en/guides/calls/enable-volte/) ready first.

## Blocked from Calling an Emergency Number

To prevent accidental dials and avoid relying on an unstable modem or network path in an emergency, nSIM blocks emergency numbers worldwide. This restriction cannot be disabled—always place emergency calls from a regular phone.

## VoWiFi Will Not Connect

Open the device's **Status** tab and check both the top banner and the five stages of **VoWiFi Call Readiness** (**SIM**, **Access**, **Tunnel**, **IMS**, **Register**). **The first stage that is not green shows where setup is stuck:**

- **Carrier restriction.** Ask the carrier to confirm eligibility. Adding nodes cannot lift the restriction.
- **Identity unavailable.** Open [External Terminal Identity](/en/guides/devices/terminal-identity/) and check the active profile, backup IMEI, and whether nSIM read the SIM.
- **Banner shows VoWiFi Not Established (Egress unavailable)**: no usable outbound node is available, a pinned node failed, or the proxy kernel is missing (nSIM never falls back to a direct connection when egress is unavailable). Click **Set Egress** next to the banner, and see [VoWiFi Not Established Because No Egress Is Available](/en/troubleshooting/proxy/#vowifi-not-established-because-no-egress-is-available) for every error message. If the host is physically in the SIM's home country yet nSIM asks for a node, set the right **Region** under **Settings › Managed Devices**.
- **Stuck on SIM**: the SIM is not ready; troubleshoot under [Modem Not Appearing or SIM Not Detected](/en/troubleshooting/modems-and-sim/).
- **Stuck on Access or Tunnel**: nSIM cannot reach the carrier's VoWiFi gateway (ePDG), or SIM authentication failed. Check the node's health under **Proxy › Outbound Proxies › Nodes** and switch to a node with stable latency and working UDP forwarding (SOCKS5 nodes must have UDP forwarding enabled on the proxy server). See [Proxy Won't Connect or Wrong Egress](/en/troubleshooting/proxy/).
- **Stuck at IMS or registration.** Wait for the next scheduled retry. If rejections persist, record the reason and check whether the carrier enabled service on this SIM.

If this does not pinpoint the cause, export a diagnostic bundle from **Settings › Feedback & Logs** (it automatically includes recent critical signaling logs). To inspect live logs yourself, temporarily enable the `ike`, `esp`, `sip`, and `reg` debug domains under **Diagnostics › Logs**, click **Reconnect** on **VoWiFi Call Readiness** to reproduce once, and turn the debug domains off immediately afterward (see [Diagnostics](/en/reference/diagnostics/)).

## VoLTE Will Not Turn On

Check the five stages of **VoLTE Call Readiness** (**SIM**, **Cellular**, **Bearer**, **Register**, **Voice**) on the device's **Status** tab, then select the device under **Diagnostics › VoLTE Troubleshooting** for details:

- **VoLTE Unavailable · VoWiFi in Use**: VoWiFi requires the radio off, so one SIM cannot run VoWiFi and VoLTE at the same time. Turn off **Airplane Mode** on the **SIM** tab to switch to VoLTE.
- **VoLTE: Requirements Not Met**: expand the details underneath. Host-side VoLTE currently requires a Qualcomm QMI modem with QMAP multiplexing enabled (MBIM and AT-only modems are not supported). In addition, Docker mounts `/sys` read-only by default, which prevents creating QMAP virtual interfaces. After changing container mounts or Compose settings, recreate the container with `docker compose up -d --force-recreate`. For ordinary settings changes, click **Reconnect** on **VoLTE Call Readiness**.
- **VoLTE Needs Attention**: the carrier refused the voice bearer or registration (the page displays the cause code and automatic retry time). If rejections persist, confirm VoLTE is provisioned on your plan with the carrier.
- **VoLTE: No Cellular Service**: the modem is not registered on a cellular network yet; fix signal and registration under [Signal Present but No Mobile Data](/en/troubleshooting/data-connection/).
- **Stuck while roaming**: VoLTE roaming depends on agreements between your home carrier and the visited network, and most SIMs do not get VoLTE while roaming. Switch to [VoWiFi](/en/guides/calls/enable-vowifi/) instead.

:::note
Do not enable the modem's built-in IMS with manual AT commands. nSIM runs host-side VoLTE on the host and turns off the modem's built-in IMS when managing it; running both at once causes them to fight over incoming calls.
:::

## EVS Is Enabled but Calls Do Not Use It

EVS is experimental. When a new call does not negotiate EVS, check these three items:

- **Component is not ready**: open **Settings › Voice › EVS Codec** and verify **Status** is **Available**. If it shows **Download Failed**, click **Retry**. If it shows **Unavailable**, check whether the partition holding `data/` is mounted `noexec` (check and fix under [Proxy Kernel Download Fails](/en/troubleshooting/proxy/#proxy-kernel-download-fails)), or whether a custom `vowifi.evs_codec_path` lacks execute permissions or targets the wrong CPU architecture.
- **Toggle is off or the call started beforehand**: the switch applies to **new calls** only—hang up and redial for an active call to use EVS. Even if `vowifi.evs_codec_path` is set in `config.yaml`, you still must enable the switch and accept the terms in the web UI.
- **Carrier does not advertise EVS**: outgoing calls offer EVS only when the carrier profile includes it; otherwise audio falls back automatically to AMR-WB or AMR.

## Call Connects with No Audio

Check the most common causes from top to bottom:

1. **Browser lacks microphone permission, or the page was opened over `http://`**: browsers allow microphone access only over `https://` or local `localhost`. Opening nSIM via a LAN HTTP URL such as `http://<host-ip>:7575` shows "Microphone access requires a secure (HTTPS) connection". Configure HTTPS access (see [Place nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/)) and allow microphone permission in your browser's site settings.
2. **Making a web call over 4G/5G through a public domain**: web call audio travels directly over host UDP ports rather than through an HTTP reverse proxy. External mobile networks generally cannot reach your home host's UDP ports directly, resulting in connected calls with silence on both sides. Connect to Tailscale first before calling from the web UI, or use [Linphone](/en/guides/calls/linphone/).
3. **Phone browser backgrounded or screen locked**: mobile operating systems suspend web audio when the browser leaves the foreground or the screen locks. Keep nSIM in the foreground for web calls, or switch to Linphone for background and lock-screen calling.
4. **Modem native call has no audio (USB audio inactive or Docker missing sound permissions)**:
   - Check the **Devices** page for a **Modem Settings Check** prompt. If present, note that applying it takes the device offline briefly for about 10–20 seconds, then click **Write & Restart** to activate USB audio.
   - **Docker deployments must allow host audio device permissions (`c 116:* rwm`)**: verify `docker-compose.yml` includes both entries below, then recreate the container with `docker compose up -d --force-recreate`:

     ```yaml
     device_cgroup_rules:
       - 'c 116:* rwm'   # USB audio (ALSA), /dev/snd/*
     volumes:
       - /dev:/dev
     ```

5. **Still silent after the checks above**: reproduce one silent call and export a diagnostic bundle from **Settings › Feedback & Logs**. To capture real-time audio details, temporarily enable the `rtp` and `media` debug domains under **Diagnostics › Logs**, reproduce once, turn them off immediately, and follow [Collect Information Before Asking for Help](/en/troubleshooting/get-help/).

## Keypad Tones Have No Effect After Connection

Check whether the problem occurs in the browser dialer or an external SIP client. If only the latter fails, check its telephone-event negotiation settings. If tones stop after hold and resume, check what the current call negotiated. Repeated presses won’t help if the other end hasn’t agreed to accept tones.

## Incoming Calls Do Not Ring or Callers Hear a Busy Tone

- **No nSIM tab is open in the foreground, or your phone is locked**: a web page cannot ring continuously on a locked phone screen, so closing the tab or locking the phone stops web ringing. Add a notification channel if you only need alerts, or switch to [Linphone](/en/guides/calls/linphone/) for native lock-screen ringing and answering (see [Answer Calls on Your Phone](/en/guides/calls/answer-on-phone/) for a comparison).
- **Phone OS killed Linphone in the background**: open **Settings › Voice › Answer with Linphone**, confirm your phone is listed as online, and click **Test Push** to make sure push wake-up reaches it.
- **Already on a call while Call Waiting is turned off**: the second caller hears a busy tone and you receive no alert. Read **Supplementary Services** on the device page and turn on **Call Waiting**; see [Configure Call Forwarding and Call Waiting](/en/guides/calls/call-forwarding/).
- **Forward Always or Bar All Incoming is enabled on the SIM**: calls are forwarded or rejected at the carrier before ever reaching nSIM, leaving no ring and no log entry. Check and disable those settings under **Supplementary Services**.
