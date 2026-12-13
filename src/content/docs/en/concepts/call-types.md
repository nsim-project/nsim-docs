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
| How it reaches the carrier | Over the internet to the carrier's VoWiFi gateway (ePDG) | Over the 4G network the modem is registered on | Over the modem's legacy 2G/3G cellular voice |
| Cellular radio | Off (except generic MBIM modems) | On, registered | On, registered |
| What handles the call | nSIM on the host | nSIM on the host | The modem itself |
| Audio quality | HD voice (optional EVS) | HD voice (optional EVS) | Standard narrowband audio (via modem USB audio) |
| Dial button label | **Call via VoWiFi** | **Call via VoLTE** | **Call** |
| Best fit | Overseas SIMs, or locations without carrier signal | Local SIM registered on its home network | Fallback when VoLTE is not ready |

Both VoWiFi and VoLTE are handled by nSIM on the host; only the transport differs (internet vs. the modem's 4G network). Both use HD voice codecs by default, and you can optionally enable the external EVS codec component for higher clarity — see [Enable the EVS Voice Codec](/en/guides/calls/enable-evs/).

On modems that support host-side VoLTE, nSIM disables the modem's built-in VoLTE registration once managed so the host handles registration alone and the two do not compete for incoming calls.

## You Pick the SIM, Not the Call Path

When dialing, you only choose which SIM to call from. nSIM picks the path automatically based on the SIM's current state and shows the chosen path on the dial button:

1. If VoWiFi is ready on this SIM, use **VoWiFi**.
2. Otherwise, if VoLTE is ready, use **VoLTE**.
3. Otherwise, as long as the SIM is registered and the modem has a working USB audio interface, fall back to a **modem native call**.

The third path is a best-effort fallback: many regions have shut down 2G/3G networks, so calls fail where the carrier no longer supports 2G/3G voice fallback. Where 2G/3G voice coverage still exists, it can still get a call through.

## One Active Path per SIM at a Time

On QMI and AT modems, VoWiFi requires the cellular radio to be off, while VoLTE and modem native calls require the radio to be on and registered. A single SIM therefore never runs both paths simultaneously. **Airplane Mode** in the SIM policy controls which side is active: turn on **Airplane Mode** and **VoWiFi** to use VoWiFi, or turn off **Airplane Mode** to use cellular. The **VoWiFi** and **VoLTE** switch values are stored independently and take effect only in their matching mode.

This is also why VoWiFi works well for overseas SIMs: with the radio off, the card never registers on local cell towers and cannot incur roaming charges.

Keep two hardware limits in mind when choosing a modem:

- Generic MBIM modems **do not turn off the cellular radio** when running VoWiFi, so an overseas SIM can still register locally and roam. If you need strict radio-off VoWiFi, use a USB card reader or a Qualcomm QMI modem.
- Host-side VoLTE requires multiple data channels (multi-PDN) on a Qualcomm QMI modem. MBIM and AT-only modems do not support host-side VoLTE.

## Reading the Readiness Progress Bar

The five-stage readiness bar on a device's **Status** tab finishes at a different final stage for VoWiFi and VoLTE:

| Mode | Five Stages | Ready to Call When |
| --- | --- | --- |
| VoWiFi | **SIM** · **Access** · **Tunnel** · **IMS** · **Register** | **Register** turns green |
| VoLTE | **SIM** · **Cellular** · **Bearer** · **Register** · **Voice** | **Voice** turns green |

For VoWiFi, calls work as soon as **Register** turns green. For VoLTE, **Register** is only the fourth stage — wait until the final **Voice** stage turns green before dialing.

A locked or unreadable SIM stops identification. If the exit is unavailable, check the route. If the carrier restricts the SIM, check eligibility. Readers can only use VoWiFi. A generic MBIM modem may keep its cellular radio on even over VoWiFi. See [Device Status](/en/reference/device-status/).

## Feature Differences and Shared Limits

Several in-call features require nSIM to handle the call on the host:

- In-call transfers, multiparty conferences, video calls, and other features under **Advanced Calling** work only on VoWiFi or VoLTE, and availability still depends on your carrier and plan.
- Whether **Hold** and keypad tones work on a modem native call depends on the modem firmware.

All three paths share these boundaries:

- **No emergency calls.** nSIM includes a built-in table of emergency numbers by country, recognizes them even offline, and always blocks them with no override. Over VoWiFi, the carrier's inferred location does not match your physical location and could dispatch responders to the wrong place.
- **Carrier billing applies as usual.** nSIM does not change how your carrier bills calls or plan minutes.
- **Browser audio network requirements.** Calling in a browser requires HTTPS (or `localhost`) and a direct network path to the nSIM host (such as LAN or VPN). When you are away from home without direct reachability, use a VPN or a SIP client instead.

## Related Pages

- [Enable VoWiFi](/en/guides/calls/enable-vowifi/)
- [Enable VoLTE](/en/guides/calls/enable-volte/)
- [Enable the EVS Voice Codec](/en/guides/calls/enable-evs/)
- [Make Calls in the Browser](/en/guides/calls/call-in-browser/)
- [Why VoWiFi Cares Where You Connect From](/en/concepts/vowifi-egress/)
- [Advanced Calling](/en/reference/advanced-call-features/)
