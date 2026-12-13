---
title: Release Notes
description: Review features, reliability and security fixes, API changes, and upgrade and downgrade requirements for each nSIM release.
sidebar:
  order: 12
---

## v0.0.2

You can now choose a terminal profile per device, translate SMS and notifications, and adjust keep-alive schedules based on actual SIM usage. Many fixes preserve the outcome of the last operation across SIM changes, disconnections, and restarts.

### Before You Upgrade

:::caution
[Upgrade manually](/en/guides/deploy/upgrade/#manual-upgrade) from v0.0.1. This release lacks the public keys for verifying the channel pointer and release manifest. nSIM rejects online checks, advance downloads, and self-updates. Replacing the image or binary creates no seven-day rollback point.
:::

1. Record the version and profile settings and export an [encrypted backup](/en/guides/deploy/backup-restore/). After shutdown, save the configuration, the entire data directory including the master key, and the old binary or image version separately.
2. For Docker, use `ghcr.io/nsim-project/nsim:0.0.2`. For binary installations, verify the file for your architecture against `SHA256SUMS` from the same release before replacing it. The database migrates automatically on first startup.
3. Check readiness, version, master key, and storage location, then verify SIMs, voice registration, SMS, and automation schedules. To return to v0.0.1, save new data first and [manually restore](/en/guides/deploy/upgrade/#manual-downgrade) the matching program, configuration, and backup. Restoring overwrites later messages and settings. The old binary cannot open the migrated database.

### External Terminal Identity

- The [default terminal profile](/en/guides/devices/terminal-identity/) changes from Galaxy A55 to iPhone 18 Pro Max. The catalog expands from 17 to 34 models across Apple iPhone, Samsung Galaxy, and Google Pixel. Explicit valid choices remain active. Unknown names trigger a warning and use the new default. **Saving a built-in profile in the UI clears all four custom fields.**
- Each modem or reader can follow the global profile, pin a model, or use your own 15-digit backup IMEI. Without a backup value, nSIM derives one from the model TAC and current SIM. Invalid values never fall back to the modem hardware IMEI. Check the source and validity in device details.
- VoWiFi, host-side VoLTE, supplementary services, emergency address registration, cross-device subscriptions, and RCS configuration share this identity as needed. Existing sessions pick up changes on reconnection. Each brand has its own SIP User-Agent rules. More specific Apple identifiers cannot yet be passed through per carrier.

### SMS, MMS, and Notifications

- [SMS translation](/en/guides/sms/translate-sms/) supports individual messages, retries, copying both texts, and automatic translation of new arrivals. It shares the caption AI service with a separate target language. **The configured service receives message text.** Selecting translated notifications can trigger translation too.
- Notifications offer original text, Chinese, English, or both texts. Placeholders protect codes, amounts, and links. Critical content includes the original. nSIM waits up to about 3.5 seconds for codes and 8 seconds for other SMS, sending the original on timeout or failure. It rechecks forwarding rules and destinations before sending and skips paused or invalid channels.
- Long SMS segments merge across storage areas while distinct messages sharing a reference stay separate. Duplicate checks cover the inbox and blocked messages. Incomplete messages are rechecked on restart. Direct cellular deliveries are buffered with per-SIM encryption. Reception mode recovers after VoWiFi switches. Voicemail control messages are classified once all segments arrive, reducing stray messages in conversations.
- nSIM checks the original SIM before sending, resending, or changing the SMS center. Partial submissions keep the original record to prevent accidental sends after a SIM change. MMS saves the attachment list before acknowledging receipt. Retries preserve successfully downloaded attachments.
- Filter unread conversations, jump to full-text matches, and view scheduled SMS separately. Desktop menus support right-click and keyboard access. Mobile long presses are less prone to accidental activation. Forwarding lists show priority, times, and **Stop on Match**. Channels distinguish paused from incomplete configuration.

### SIM Keep-Alives and Scheduling

- For fixed intervals, enable [Defer When SIM Was Used](/en/reference/automation/#deferral-and-timer-resets). Before a due run or retry, nSIM checks successful outgoing SMS and connected outbound calls on the selected SIM. The default counts only international numbers outside the SIM’s home country. Use an allowlist or allow any country instead. Recalculation uses actual activity time and cannot confirm billing or renewal.
- Run immediately or reset the timer in the editor. A reset can record earlier activity in the current cycle and clears pending retries. Other automations can reset a target timer. SMS triggers then require a sender. Schedule runs every few months or preview a custom Cron explanation and next runs.
- The list and history distinguish estimated and confirmed deferrals. Run details show failed steps, reasons, and retries. Reply waits retain their original deadline. Temporary switches verify SIM ownership before switching back. Uncertain outcomes, manual takeover, or failure to switch back stop affected retries to avoid duplicate charges.

### Devices, Readers, and eSIM

- Device lists, details, and the dialer agree on missing, locked, and unreadable SIMs, blocked exits, and carrier restrictions. [Reader issues](/en/reference/device-status/) include enabled but unregistered readers. Empty eUICCs, explicitly disabled VoWiFi, and registered readers are generally excluded. SIM changes refresh SIM and carrier associations.
- Saving backend or channel changes can reinitialize one device, briefly interrupting network access and calls. After AT timeouts, the port resynchronizes before the next command. MBIM checks that responses match requests. Fixes cover 5G registration and SIM application identification. Power recovery checks the physical slot and inserted SIM and discards stale responses.
- PC/SC timeouts include queueing and actual transfers. Out-of-sync readers reconnect to avoid replaying writes. Standard CCID readers have improved wake and reset handling. An optional host rule disables autosuspend.
- [eSIM](/en/guides/devices/esim/) checks the chip and space before installation and verifies that a profile is disabled before deletion. For uncertain results, read back profiles and notifications first. Cross-device activation checks both identities, subscription, and transaction to avoid reusing codes. Reader writes and cross-device workflows remain [experimental](/en/concepts/maturity/).

### Calls and imsue v0.4.7 to v0.4.17

- Fixes cover local dialing context for calls and forwarding, and SMS center address parsing. Hangup can complete after an authentication challenge. Shutdown deregistration can reopen idle connections and records success, no response, failure, and skipped attempts separately.
- With multiple answer branches, only the connected branch supplies media and keys. Hold, resume, early media, audio, and real-time text negotiate per session. The external SIP gateway waits for matching confirmation before switching media, reducing duplicate keypad tones and silence after resume.
- USSD fixes cover amounts, cancellation, and the last screen of multi-step menus. Supplementary services pass the correct authentication data when a SIM requests resynchronization. Carrier network domain handling is consistent.
- v0.4.14 tightened deregistration and USSD response matching, digest authentication, gateway ports, and ISIM reads. Five default protections in v0.4.17 isolate gateway selection by exit, prevent SMS acknowledgment without a valid recipient, preserve redelivery associations after report write failures, recheck negotiation for each keypress, and ignore reserved bits when parsing tunnel addresses.
- Of 57 commits since v0.4.7, number 56 runs keep-alive timing tests serially. Number 57 makes RCS recall tests finish identity switching or cancellation before allowing the recall request, preventing timing-related false failures on slower machines. Both change tests only.
- The library provides interfaces for durable acceptance of individual SMS segments and report registration. nSIM has yet to integrate host persistence callbacks, so segment recovery and report replay after restart are not guaranteed.
- Filter calls by number. Recordings group by call and direction. Voicemail and recordings play one at a time. Transcripts scroll and voicemail summarizes unheard messages. Line tests show upstream and downstream loss separately, round-trip time, and jitter. EVS downloads show progress and source.

### Networking, Proxies, and Traffic

- Dual-stack connections keep usable address families and reduce the risk of cellular default routes taking over the host’s exit. IP rotation requires a new public address in the same family. Before redialing, nSIM confirms the original SIM, requested connection state, and active line so stale probes won’t interrupt transfers.
- Subscription refreshes preserve valid health results. Exit changes are checked before reconnection. Concurrent attempts on one route are limited. Carrier restrictions no longer count as missing nodes. Country summaries show available nodes, SIMs in use, and latency. Details follow filters.
- Inbound proxies show authentication and listener conflicts and track existing connections after quota exhaustion. A tunnel can finish receiving data after one side stops sending. Traffic charts support touch readings and wheel zoom. Failed range loads can be retried.

### Interface, Diagnostics, and Security

- Desktop lists and details scroll independently and restore position on return. Settings support search and keyboard focus. Sign-in remembers language. Landscape mobile layouts adjust the keypad, bottom toolbar, and dialogs. Keyboard, screen reader, focus, and touch handling have improved.
- Live event streams add heartbeats and interruption detection. Offline pages avoid reload loops. Stale requests cannot overwrite the current SIM or drafts. The preview includes translation, automation, update, and multilingual workflows.
- Cancel diagnostic size estimates. Redaction covers more numeric identifiers and multiline headers. Saved records show notes and audit filters persist. Manually mask raw logs and network snapshots. External requests limit redirects, response sizes, and retries. Cross-origin redirects drop authorization headers.

### API, Configuration, and Database

- The API version in OpenAPI changes from 3.0.0 to 4.1.0. The specification remains 3.1.0. Existing operations remain, with 13 new paths, 16 operations, and 28 models. Review generated clients for nullable values, empty arrays, `skipped`, carrier restrictions, and reasons devices cannot dial. New automations require steps. Updates cannot explicitly submit an empty step list.
- Adding `system:update` brings the total to [19 granular scopes plus admin](/en/reference/api-scopes/). Update and system write permissions are independent. SMS writes can invoke external translation and individual device reads may return an external IMEI.
- The [configuration file](/en/reference/config-file/) adds `terminal_profile` and `terminal_imei` for modems, `terminal_profile` and `imei` for readers, and seven deployment options under `auto_update`. Keep your existing configuration.
- Database schema 75 advances to 78. The data format generation stays at 1. Schema 76 stores deferral rules for automations and their historical versions, off by default. Schema 77 stores translations and preferences without bulk-translating old messages. Schema 78 stores update policies. The protocol library needs no additional migration.
- In-app updates support two signature checks, binary digest verification, a migration rehearsal, idle checks, and a 120-second trial. Only verified in-app installations retain a seven-day rollback point. Compatible databases default to binary-only rollback. Schema changes or explicit database restoration overwrite data added after the snapshot.

## v0.0.1

The first public release offers Linux binaries and Docker images, modem and USB reader management, SIM and eSIM management, SMS, calls, proxies, notifications, automations, and encrypted backups. Start with [Install with Docker](/en/guides/deploy/install-docker/) or [Install the Binary](/en/guides/deploy/install-binary/).
