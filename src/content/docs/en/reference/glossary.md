---
title: Glossary
description: Concise explanations of common hardware, cellular network, calling, proxy, and system terms used across nSIM.
sidebar:
  order: 11
---

Terms you will encounter across nSIM and this documentation are grouped by area below. Terms in **bold** match the English web interface verbatim.

## Devices & SIMs

| Term | Meaning |
| --- | --- |
| Modem | A 4G or 5G cellular module connected to the host over USB or PCIe, such as a Quectel EC20 |
| Card reader | A USB smart card reader used to manage a regular SIM or pluggable eSIM card. It has no cellular radio, so SMS and calls work only over VoWiFi |
| Device | A modem or card reader managed by nSIM, shown as one row on the **Devices** page |
| Device ID | A stable identifier created when a device is managed; it stays the same across USB replugs and is used in scripts, APIs, and troubleshooting |
| Manage / Stop Managing | Confirming a piece of hardware under **Settings › Managed Devices** so nSIM starts managing it (newly plugged hardware is never managed automatically); releasing it is **Stop Managing** |
| Ignore | Marking a modem or card reader under **Settings › Managed Devices** as off-limits to nSIM (for example, hardware reserved for another program or a YubiKey) so nSIM stops opening it |
| Control plane | The protocol channel nSIM uses to communicate with a modem: AT, QMI, or MBIM |
| IMEI | The hardware IMEI identifies a modem locally. Protocols managed by nSIM use a separate [external terminal identity](/en/guides/devices/terminal-identity/) |
| TAC | Type Allocation Code. The model’s TAC and the current SIM identity determine the generated external IMEI |
| Backup IMEI | Your own 15-digit, Luhn-valid number for one modem or reader. It leaves the hardware IMEI intact |
| SIM card | A physical card inserted into a modem slot or card reader, covering both regular SIMs and pluggable eSIM cards |
| ICCID | The SIM card identifier (typically 19–20 digits starting with `89`). nSIM stores SIM policies per ICCID |
| IMSI | The subscriber identifier used by the SIM on a carrier network |
| Phone number | The telephone number assigned to a SIM (**Phone Number** in the UI) |
| eUICC | A programmable SIM chip capable of storing and switching between multiple carrier profiles |
| EID | The 32-digit identifier of an eUICC chip |
| eSIM card | A physical card with the same form factor as a regular SIM, containing an eUICC chip |
| Profile | A carrier subscription stored inside an eUICC; only one profile can be enabled per eUICC at a time, and each profile has its own ICCID |
| SM-DP+ | The carrier server that hosts eSIM profiles for download |
| Activation code | The profile download string issued by a carrier, formatted as `LPA:1$<SM-DP+ address>$<matching ID>`, commonly provided as a QR code |
| SIM policy | Per-ICCID network and calling switches that govern the radio, mobile data, and calling mode; see [SIM Policy](/en/reference/card-policy/) |
| Carrier logos | Trademark images fetched and cached on demand alongside carrier settings to distinguish carriers in the UI |
| PLMN | A mobile network identified by its country and network codes |
| MBN | Windows Mobile Broadband. A modem without a COM port may appear as `mbn` |
| Region | The country or region where the nSIM host is located, used to determine roaming status and whether VoWiFi can use local direct connections |
| ODSA | A [carrier subscription transfer](/en/guides/devices/esim-transfer/) that may deactivate the source SIM on submission |
| Device recovery | Rebuilds a connection, restarts a modem or restores USB access depending on [host support](/en/reference/platform-support/) |

## Cellular Network

| Term | Meaning |
| --- | --- |
| Radio | The modem's cellular RF transceiver; turning the radio on lets the SIM search for and register on a network |
| Airplane Mode | Requests radio shutdown. New SIMs default to this setting but a modem can still register at boot and incur roaming charges |
| Registered | State in which the radio is on and the SIM has successfully joined a cellular carrier network |
| Roaming | A SIM registered on a network other than its home carrier; registering abroad typically incurs roaming charges |
| Data connection | An internet connection established over the cellular network, controlled by the **Mobile Data** switch in SIM policy |
| APN | Access Point Name specified by a carrier for establishing mobile data connections |
| Rotate IP | Disconnect and redial cellular data. The carrier may assign the same address |
| Data limit | A per-billing-cycle usage cap on a SIM (**Data Limit**) or proxy instance (**Data Quota**) that sends alerts or blocks new proxy connections once reached |
| USSD | Short carrier service codes such as `*100#`, commonly used to check balance or plan status |

## Calls & SMS

| Term | Meaning |
| --- | --- |
| IMS | IP Multimedia Subsystem — the carrier voice and messaging core used by both VoWiFi and VoLTE |
| VoWiFi | Voice and SMS over the host's internet connection via the carrier's ePDG gateway; works with the cellular radio off (**Airplane Mode**) |
| ePDG | Evolved Packet Data Gateway — the carrier entry point that VoWiFi connects to over an encrypted tunnel |
| VoLTE | Voice and SMS over a modem's 4G cellular network, controlled by nSIM's host-side IMS stack |
| Modem native call | A voice call placed directly by the modem over 2G/3G cellular voice, with audio routed through the modem's USB audio interface |
| Call modes | Collective term for VoWiFi, VoLTE, and modem native calls; see [Three Ways to Make Calls](/en/concepts/call-types/) |
| EVS codec | Optional external super-wideband voice codec (`evs-codec`), disabled by default and downloaded on demand after accepting patent terms |
| SIP client | A softphone app registered to nSIM's SIP gateway to make and answer calls, such as Linphone |
| Supplementary services | Carrier-side calling features including call forwarding, call waiting, caller ID restriction, and call barring |
| Call screening | Per-SIM allowlist and silence rules; see [Screen Incoming Calls per SIM](/en/guides/calls/call-screening/) |
| AI call summary | Topic, key points, and action items generated manually after a call and its transcription finish, sending text only with per-request confirmation; see [Generate an AI Call Summary](/en/guides/calls/call-records/#generate-an-ai-call-summary) |
| Debug domains | Per-subsystem verbose log switches for the VoWiFi and VoLTE stacks (such as `sip` and `ike`); see [Debug Domains](/en/reference/diagnostics/#debug-domains) |

## Proxy

**Inbound Proxies** and **Outbound Proxies** work in opposite directions and operate independently; see [Two Kinds of Proxy](/en/concepts/two-kinds-of-proxy/).

| Term | Meaning |
| --- | --- |
| Inbound proxy | A SOCKS5 or HTTP proxy server exposed by nSIM (**Proxy › Inbound Proxies**) so other devices or programs can access the internet through a specific SIM |
| Proxy instance | A single listening port inside Inbound Proxies bound to one modem's mobile data connection |
| Outbound proxy | VoWiFi egress routing and upstream proxy node management (**Proxy › Outbound Proxies**) |
| Node | An upstream proxy server you provide to nSIM (must support UDP forwarding) to serve as VoWiFi egress |
| Egress | The network path a SIM uses to establish VoWiFi — either through a proxy node or directly from the host |
| Local direct | Default VoWiFi behavior when a SIM's home country matches the host's **Region**: connects directly from the host without going through a proxy node |
| Home country | The country or region of the SIM's issuing carrier, used for default egress matching and roaming detection |
| Subscription | A provider-hosted URL listing proxy nodes that nSIM can batch-import and refresh on a schedule |
| Proxy kernel | The external binary (`sing-box`) used to connect to non-SOCKS5 proxy protocols such as Shadowsocks and VMess |

## Account & System

| Term | Meaning |
| --- | --- |
| Deferral start time | Actual SIM activity or reset time used to recalculate the next [fixed-interval run](/en/reference/automation/#deferral-and-timer-resets) |
| Rollback point | Previous release and database snapshot retained for up to 7 days or until the next update, whichever comes first. [Manual upgrades](/en/guides/deploy/upgrade/) need a separate backup |
| Maintenance | nSIM is preparing data, handing over to another process, or recovering. Writes may be temporarily unavailable even if the UI loads |
| Login password | Administrator password for signing in to the nSIM web interface, stored in the `web` section of `config.yaml` |
| Default password | `admin`; when the password is empty or still set to the default, opening the web UI launches the initial setup wizard |
| Initial setup wizard | First-time onboarding flow on a fresh install: interface language, administrator account, license terms, region, and public URL |
| Two-factor authentication | A second verification step at sign-in beyond the password, supporting an authenticator app and verification codes via notification channels |
| Authenticator | A mobile app generating 6-digit TOTP codes (such as Google Authenticator) |
| Recovery codes | Ten one-time backup codes generated when setting up an authenticator, used for emergency sign-in if you lose your phone |
| Master key | Local key stored at `data/secrets/master.key` used to encrypt sensitive credentials in the database |
| Notification channel | A delivery target for SMS, calls, and system alerts, such as Telegram, Bark, or Browser Push |
| API Key | A credential prefixed with `nsk_` for scripts and monitoring tools, scoped by permissions and optionally by device and revocable at any time |
| API scopes | Permission tokens controlling which endpoints an API key can access (such as `sms:read`); see [API Scopes](/en/reference/api-scopes/) |
| Dangerous actions | API calls that incur carrier charges, act on live networks, or cannot be undone; they require a confirmation header and an idempotency key |
| Automation | An automated workflow pairing one trigger with an ordered sequence of actions; see [Automation Triggers and Actions](/en/reference/automation/) |
| Keep-alive | Periodic SMS, data, or call activity to keep a SIM active so the carrier does not recycle the number |
| Config file | The `config.yaml` file loaded when nSIM starts; see [Configuration File](/en/reference/config-file/) |
| Developer Options | A toggle under **Settings** (off by default) that reveals low-level tools such as the AT Terminal, Signaling, and control plane switching; see [Developer Options](/en/reference/settings/#developer-options) |
| Backup archive | Mandatory encrypted archive exported from **Settings › Data & Backup**, containing the database, config file, master key, MMS media, and visual voicemail data |
| Backup password | Password used to encrypt and decrypt backup archives (**Backup Password** / **Decryption Password**); a backup cannot be decrypted if it is lost |
| Diagnostic bundle | Troubleshooting archive from **Settings › Feedback & Logs**. Only a verified **GitHub Encrypted** export offers the issue shortcut. Keep plaintext local and regenerate an encrypted bundle. |
| Flight records | Recent in-memory logs saved automatically on errors or captured manually on the host; they contain unredacted raw data and are strictly for local troubleshooting |
| Home screen app | Adding nSIM to a phone's home screen so it opens in a standalone window; see [Add nSIM to Your Home Screen](/en/guides/system/notifications/#add-nsim-to-your-home-screen) |
| Preview | The online demo site running with simulated data in the browser, with no physical hardware or real SIMs attached |
