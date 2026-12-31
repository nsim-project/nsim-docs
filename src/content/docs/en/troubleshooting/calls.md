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
| SIM locked or unreadable | **Never guess a PIN or PUK** (even if **Attempts Remaining** is not shown)—exhausting PUK attempts permanently blocks the SIM card. Verify the carrier's code first, then select **Status › Unlock SIM (PIN / PUK)** to verify the PIN or reset it with the PUK. Once unlocked, use **SIM PIN Lock** to enable, disable or change the PIN. See [SIM PIN or PUK lock is active](/en/troubleshooting/modems-and-sim/#sim-inserted-but-shows-no-sim-or-unable-to-read-sim). For read errors, check the contacts and current slot |
| VoWiFi off on a reader | Readers have no cellular channel. Enable VoWiFi in the SIM policy |
| Airplane Mode | Try **VoWiFi** first. Turning off **Airplane Mode** stops VoWiFi and restores the saved **Mobile Data** setting. Check roaming and data rates before switching to cellular. |
| VoWiFi Not Established | **VoWiFi** is enabled, but the tunnel is not up yet. See [VoWiFi Will Not Connect](#vowifi-will-not-connect). |
| Searching, Registration Denied, Not Registered, or no available network | The radio is on but not registered. Check signal, antennas, balance, and roaming permissions; see [Signal Present but No Mobile Data](/en/troubleshooting/data-connection/). |
| No audio channel detected | Check whether the host detects modem audio. Firmware changes persist after management ends and restarting interrupts calls and data. Only if **Modem Settings Check** requests audio activation, wait until idle and select **Write & Restart**. |

A registered modem may try native voice (CS) when host calling is unavailable. Check the displayed failure reason first. nSIM extracts and redacts it from `AT+CEER` or QMI `CallEndReason`. If the line is busy, try later. For persistent failures, check local voice service and modem audio.

On VoWiFi or VoLTE, the carrier can send early media (IMS `183`) before answer. Local ringing stops when audio arrives. If the announcement says the line is suspended or the phone is off, check with the recipient first.

## Blocked from Calling an Emergency Number

nSIM does not provide emergency calling. It blocks recognized emergency numbers but cannot cover every region. Use a regular phone in an emergency.

## VoWiFi Will Not Connect

nSIM blocks VoWiFi for SIMs with a mainland China home network (MCC 460). Changing the exit cannot lift this restriction. Use [VoLTE](/en/guides/calls/enable-volte/) on a compatible modem.

In **VoWiFi Troubleshooting**, check the **5-Step Diagnostic Chain**. For the first two steps check the exit and DNS, for the third check UDP ports 500 and 4500, and for the last two check SIM authentication and carrier registration. Reconnecting interrupts calls on this SIM. Wait until idle before choosing **Reconnect VoWiFi**.

Open the device's **Status** tab and check both the top banner and the five stages of **VoWiFi Call Readiness** (**SIM**, **Access**, **Tunnel**, **IMS**, **Register**). **The first stage that is not green shows where setup is stuck:**

- **Carrier restriction.** Ask the carrier to confirm eligibility. Adding nodes cannot lift the restriction.
- **Identity unavailable.** Open [External Terminal Identity](/en/guides/devices/terminal-identity/) and check the active profile, backup IMEI, and whether nSIM read the SIM.
- **Banner shows VoWiFi Not Established (Egress unavailable)**: no usable outbound node is available, a pinned node failed, or the proxy kernel is missing (nSIM never falls back to a direct connection when egress is unavailable). Click **Set Egress** next to the banner, and see [VoWiFi Not Established Because No Egress Is Available](/en/troubleshooting/proxy/#vowifi-not-established-because-no-egress-is-available) for every error message. If the host is physically in the SIM's home country yet nSIM asks for a node, set the right **Region** under **Settings › Managed Devices**.
- **Stuck on SIM**: the SIM is not ready; troubleshoot under [Modem Not Appearing or SIM Not Detected](/en/troubleshooting/modems-and-sim/).
- **Stuck on Access or Tunnel**: nSIM cannot reach the carrier's VoWiFi gateway (ePDG), or SIM authentication failed. Check the node's health under **Proxy › Outbound Proxies › Nodes** and switch to a node with stable latency and working UDP forwarding (SOCKS5 nodes must have UDP forwarding enabled on the proxy server). See [Proxy Won't Connect or Wrong Egress](/en/troubleshooting/proxy/).
- **Stuck at IMS or registration.** Wait for the next scheduled retry. If rejections persist, record the reason and check whether the carrier enabled service on this SIM.

VoWiFi over AT alone depends on firmware that can authenticate the SIM in **Airplane Mode**. Reconnecting interrupts calls and messages, so wait until idle. See [Collect Information Before Asking for Help](/en/troubleshooting/get-help/) if it still fails.

## VoLTE Will Not Turn On

Check the five stages of **VoLTE Call Readiness** (**SIM**, **Cellular**, **Bearer**, **Register**, **Voice**) on the device's **Status** tab, then select the device under **Diagnostics › VoLTE Troubleshooting** for details:

- **VoLTE Unavailable · VoWiFi in Use**. Disabling **Airplane Mode** stops VoWiFi and restores the saved **Mobile Data** setting. Check data and roaming charges before [enabling VoLTE](/en/guides/calls/enable-volte/).
- **VoLTE: Requirements Not Met**. Host-side VoLTE requires a compatible Qualcomm QMI modem with QMAP data channels—verified on Linux (`qmi_wwan`), and available experimentally via userspace USB QMI/QMAP on driverless Linux hosts, Windows (with WinUSB bound), and macOS. Traditional Windows WWAN (`wmbclass`), MBIM, and AT-only modems lack support. Under Linux Docker's default `usb.transport_mode: auto`, a read-only `/sys` can still block QMAP on modems bound to host kernel drivers (the USB recovery mount cannot fix this); prefer [native Linux](/en/reference/platform-support/). Host-side VoLTE registration was verified on Apple Silicon with a Quectel EC20. Other Mac and modem combinations still need testing.
- **Registered but cannot call.** Check **Voice** and **SMS** separately. Wait for **Voice** to show **Available**. Reconnecting interrupts calls, so wait until idle before choosing **Reconnect**.
- **VoLTE Needs Attention**: the carrier refused the voice bearer or registration (the page displays the cause code and automatic retry time). If rejections persist, confirm VoLTE is provisioned on your plan with the carrier.
- **VoLTE: No Cellular Service**: the modem is not registered on a cellular network yet; fix signal and registration under [Signal Present but No Mobile Data](/en/troubleshooting/data-connection/).
- **Stuck while roaming**: VoLTE roaming depends on agreements between your home carrier and the visited network, and most SIMs do not get VoLTE while roaming. Switch to [VoWiFi](/en/guides/calls/enable-vowifi/) instead.
- **Bearer setup stalls.** The probe can incur roaming charges. Check rates before running **Core Network Probe** in **Diagnostics › VoLTE Troubleshooting**. It opens a temporary connection, queries the carrier’s IMS server addresses and releases the connection. Check voice readiness separately.

Simultaneous IMS registrations can compete for incoming calls: when managing a recognized Qualcomm-based Quectel modem with an available AT channel, nSIM on Linux—and on Windows and macOS connected via userspace USB QMI—tries to disable built-in IMS/VoLTE in firmware (successful writes take effect after a modem restart and persist after management ends), so avoid enabling built-in IMS manually when using host-side VoLTE. Traditional Windows AT serial and WWAN adapter mode does not support host-side VoLTE, so nSIM leaves built-in IMS/VoLTE untouched and does not automatically restore a previously disabled modem; leaving that state untouched does not guarantee modem native calls will work—check firmware state, carrier voice support, and WASAPI audio devices.

## EVS Is Enabled but Calls Do Not Use It

EVS is experimental. Automatic downloads cover Linux (`amd64`, `arm64`, `armv7`), Windows (`amd64`, `arm64`, `386`), and macOS (`arm64`, `amd64`). Other Linux architectures need a compatible component supplied manually.

- **Component is not ready**: open **Settings › Voice › EVS Codec** and verify **Status** is **Available**. If it shows **Download Failed**, click **Retry**. If it shows **Unavailable**, check whether the partition holding `data/` is mounted `noexec` (check and fix under [Proxy Kernel Download Fails](/en/troubleshooting/proxy/#proxy-kernel-download-fails)), or whether a custom `vowifi.evs_codec_path` lacks execute permissions or targets the wrong CPU architecture.
- **Toggle is off or the call started beforehand**: the switch applies to **new calls** only—hang up and redial for an active call to use EVS. Even if `vowifi.evs_codec_path` is set in `config.yaml`, you still must enable the switch and accept the terms in the web UI.
- **Carrier does not advertise EVS**: outgoing calls offer EVS only when the carrier profile includes it; otherwise audio falls back automatically to AMR-WB or AMR.

## Call Connects with No Audio

Check the most common causes from top to bottom:

1. **Browser lacks microphone permission, or the page was opened over `http://`**: browsers allow microphone access only over `https://` or local `localhost`. Opening nSIM via a LAN HTTP URL such as `http://<host-ip>:6746` shows "Microphone access requires a secure (HTTPS) connection". Configure HTTPS access (see [Place nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/)) and allow microphone permission in your browser's site settings.
2. **Making a web call over 4G/5G through a public domain**: web call audio travels directly over host UDP ports rather than through an HTTP reverse proxy. External mobile networks generally cannot reach your home host's UDP ports directly, resulting in connected calls with silence on both sides. Connect to Tailscale first before calling from the web UI, or use [Linphone](/en/guides/calls/linphone/).
3. **Phone browser backgrounded or screen locked**: mobile operating systems suspend web audio when the browser leaves the foreground or the screen locks. Keep nSIM in the foreground for web calls, or switch to Linphone for background and lock-screen calling.
4. **Only native modem calls are silent.**
   - Windows requires WASAPI to uniquely match the modem’s recording and playback devices (from v0.1.1, nSIM matches automatically and retries a lost device up to three times during a call). nSIM will not substitute the PC’s microphone or speakers.
   - On macOS, confirm **Microphone** permission is granted for nSIM (`System Settings › Privacy & Security › Microphone`) and check `./nsim probe` for the modem's USB audio device. CoreAudio skips ambiguous device matches.
   - On Linux check USB audio detection and permissions. In Docker, verify `/dev:/dev` and add `c 116:* rwm` to the existing rules if missing. See the [installation example](/en/guides/deploy/install-docker/).
   - Firmware changes persist after management ends. Restarting the modem or recreating the container interrupts calls and proxies. Wait until idle before applying any audio change that requests a restart. Recreate the container only after mount or permission changes.

5. **Still silent after the checks above**: reproduce one silent call and export a diagnostic bundle from **Settings › Feedback & Logs**. To capture real-time audio details, temporarily enable the `rtp` and `media` debug domains under **Diagnostics › Logs**, reproduce once, turn them off immediately, and follow [Collect Information Before Asking for Help](/en/troubleshooting/get-help/).

## Keypad Tones Have No Effect After Connection

Check whether the problem occurs in the browser dialer or an external SIP client. If only the latter fails, check its telephone-event negotiation settings. If tones stop after hold and resume, check what the current call negotiated. Repeated presses won’t help if the other end hasn’t agreed to accept tones.

## Incoming Calls Do Not Ring or Callers Hear a Busy Tone

- **No nSIM tab is open in the foreground, or your phone is locked**: a web page cannot ring continuously on a locked phone screen, so closing the tab or locking the phone stops web ringing. Add a notification channel if you only need alerts, or switch to [Linphone](/en/guides/calls/linphone/) for native lock-screen ringing and answering (see [Answer Calls on Your Phone](/en/guides/calls/answer-on-phone/) for a comparison).
- **Phone OS killed Linphone in the background**: open **Settings › Voice › Answer with Linphone**, confirm your phone is listed as online, and click **Test Push** to make sure push wake-up reaches it.
- **Call Waiting is off during another call.** The caller may hear a busy tone or reach the busy forwarding destination. Check [call waiting and forwarding](/en/guides/calls/call-forwarding/).
- **Forward Always or Bar All Incoming is enabled on the SIM**: calls are forwarded or rejected at the carrier before ever reaching nSIM, leaving no ring and no log entry. Check and disable those settings under **Supplementary Services**.
