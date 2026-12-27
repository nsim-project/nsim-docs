---
title: Three Ways to Make Calls
description: How VoWiFi, VoLTE, and modem native calls route audio, what each requires, how call quality and features differ, and how nSIM chooses automatically.
sidebar:
  order: 2
---

When you place a call in nSIM, you speak through your browser or a SIP client, but the call can enter your carrier's network over three different paths: VoWiFi, VoLTE, or a modem native call. Knowing how they differ explains why the same SIM uses different call paths depending on its state.

## Comparison of the Three Paths

| | VoWiFi | VoLTE | Modem Native Call |
| --- | --- | --- | --- |
| How it reaches the carrier | Over the internet to the carrier's VoWiFi gateway (ePDG) | Over the 4G network the modem is registered on | Via the modem's own voice service |
| Cellular radio | None on readers, modem behavior depends on hardware | On, registered | On, registered |
| What handles the call | nSIM on the host | nSIM on the host | The modem itself |
| Audio quality | HD voice (optional EVS) | HD voice (optional EVS) | Standard narrowband audio (via modem USB audio) |
| Dial button label | **Call via VoWiFi** | **Call via VoLTE** | **Call** |
| Best fit | Overseas SIMs, or locations without carrier signal | Local SIM registered on its home network | Fallback when VoLTE is not ready |

Both VoWiFi and VoLTE are handled by nSIM on the host; only the transport differs (internet vs. the modem's 4G network). Both use HD voice codecs by default, and you can optionally enable the external EVS codec component for higher clarity — see [Enable the EVS Voice Codec](/en/guides/calls/enable-evs/).

To avoid competing registrations for incoming calls when managing a recognized Qualcomm-based Quectel modem with an available AT channel, nSIM on Linux—and on Windows and macOS connected via userspace USB QMI—tries to disable built-in IMS/VoLTE in firmware; a successful write takes effect after a modem restart and persists after management ends. In traditional Windows AT serial and WWAN adapter mode, host-side VoLTE is unsupported, so nSIM leaves the modem's existing built-in IMS/VoLTE state untouched and does not automatically restore a previously disabled modem; leaving that state untouched does not by itself guarantee modem native calls will connect, as calling still depends on firmware state, carrier voice support, and matching USB audio devices.

## How nSIM Chooses a Call Path

When dialing, you only choose which SIM to call from. nSIM picks the path automatically based on the SIM's current state and shows the chosen path on the dial button:

1. An active, voice-ready **VoWiFi** connection takes priority.
2. **VoLTE** comes next if voice is ready, the modem responds and the SIM is usable.
3. When neither is ready, a registered modem with working audio may be able to place a **native call**.

Native calls depend on local voice coverage and the modem’s built-in VoLTE setting. Airplane Mode excludes this path even if the modem stays registered.

## One Active Path per SIM at a Time

On modems with radio control, VoWiFi takes effect only in **Airplane Mode**. Leaving that mode stops VoWiFi and immediately restores the saved **Mobile Data** and **VoLTE** settings, which may incur charges. Readers have no cellular radio and use only the **VoWiFi** switch.

Generic MBIM modems on Linux may remain registered during VoWiFi. A modem may also roam before nSIM takes control at boot. Readers avoid cellular registration, but your plan may still charge for calls and SMS.

Host-side VoLTE requires a compatible Qualcomm QMI modem with QMAP support for multiple data channels—verified on Linux with `qmi_wwan`, and available experimentally via userspace USB QMI/QMAP on driverless Linux hosts, Windows (with WinUSB bound), and macOS. Traditional Windows WWAN (`wmbclass`), MBIM, and AT-only modems lack this support. See the [platform comparison](/en/reference/platform-support/). Host-side VoLTE registration was verified on Apple Silicon with a Quectel EC20. Other Mac and modem combinations still need testing.

## Reading the Readiness Progress Bar

The five-stage readiness bar on a device's **Status** tab finishes at a different final stage for VoWiFi and VoLTE:

| Mode | Five Stages | Ready to Call When |
| --- | --- | --- |
| VoWiFi | **SIM** · **Access** · **Tunnel** · **IMS** · **Register** | **Register** turns green |
| VoLTE | **SIM** · **Cellular** · **Bearer** · **Register** · **Voice** | **Voice** turns green |

VoLTE registration alone does not indicate call readiness. Wait for **Voice** to turn green. Voice and SMS have separate availability indicators.

A locked or unreadable SIM stops identification. If the exit is unavailable, check the route. If the carrier restricts the SIM, check eligibility. Readers can only use VoWiFi. A generic MBIM modem may keep its cellular radio on even over VoWiFi. See [Device Status](/en/reference/device-status/).

## Feature Differences and Shared Limits

Several in-call features require nSIM to handle the call on the host:

- In-call transfers, multiparty conferences, video calls, and other features under **Advanced Calling** work only on VoWiFi or VoLTE, and availability still depends on your carrier and plan.
- Whether **Hold** and keypad tones work on a modem native call depends on the modem firmware.

All three paths share these boundaries:

- **No emergency calls.** nSIM blocks recognized emergency numbers but may miss some local numbers. An E911 address does not enable emergency calls. Do not test emergency numbers. In an emergency use a phone that can reach local emergency services.
- **Carrier billing applies as usual.** nSIM does not change how your carrier bills calls or plan minutes.
- **Browser audio network requirements.** Calling in a browser requires HTTPS (or `localhost`) and a direct network path to the nSIM host (such as LAN or VPN). When you are away from home without direct reachability, use a VPN or a SIP client instead.

## Related Pages

- [Enable VoWiFi](/en/guides/calls/enable-vowifi/)
- [Enable VoLTE](/en/guides/calls/enable-volte/)
- [Enable the EVS Voice Codec](/en/guides/calls/enable-evs/)
- [Make Calls in the Browser](/en/guides/calls/call-in-browser/)
- [Why VoWiFi Cares Where You Connect From](/en/concepts/vowifi-egress/)
- [Advanced Calling](/en/reference/advanced-call-features/)
