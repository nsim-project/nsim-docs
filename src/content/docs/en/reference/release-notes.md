---
title: Release Notes
description: Review features, reliability and security fixes, API changes, and upgrade and downgrade requirements for each nSIM release.
sidebar:
  order: 12
---

If you’re skipping releases, review the changes between your installed version and the one you plan to install. [Upgrades and rollbacks](/en/guides/deploy/upgrade/) restart nSIM and interrupt calls, SMS and proxy connections, so pick a quiet time.

In-app updates automatically save a snapshot of the previous database and configuration. Once the new version passes its checks, nSIM keeps that rollback point for up to 7 days. The next update may replace it sooner. Replacing the program or Docker image manually creates no rollback point.

**Restoring data overwrites current content.** If the older version can’t read the new data, you’ll need to restore the pre-upgrade data as well. Save new messages, call records and settings first. They won’t merge back automatically.

## v0.1.4

This release adds database migration 96 for persistent Carrier eSIM Transfer (ODSA) order records and duplicate-prevention locks. **Settle or verify all open in-memory ODSA sessions before upgrading**—verify outbound requests, WebSheet steps, downloads, and activations, and back up both the database and its matching master key. Older builds refuse to open a migration-96 database, so rolling back to v0.1.3 or earlier requires restoring both the pre-upgrade data copy and its original master key. Never replace only the binary or edit migration records manually.

### Persistent Carrier eSIM Transfer (ODSA) and Duplicate Prevention

- **Persistent order recovery and duplicate-prevention locks.** Orders and exclusive locks are saved to the database before any outbound carrier request is sent. Timeouts, disconnections, SIM swaps, and restarts preserve unresolved state for review instead of automatically resubmitting. Encrypted short-term download secrets expire after at most 24 hours, clearing the secret while keeping the open order for reconciliation. ODSA downloads no longer auto-restart on `SW=6700`, and unconfirmed cancellations move to reconciliation.
- **Pre-submission target chip checks.** Before submitting to a managed target eUICC, nSIM reads its live EID, chip application, installation notifications, and free space. Less than 81,920 bytes blocks submission automatically; when free space is unknown, nSIM requires separate confirmation first. Address-only orders (returning only an SM-DP+ address) go straight to download without a reveal-code button, and exporting a plaintext activation code immediately disables local direct download.
- **Cardless order panel and staged reconciliation.** Added an **ODSA Orders** entry on the **Devices** list so you can inspect open orders even when the source SIM is removed or offline and run the actions currently offered for each order: start with **Check Local eUICC** without contacting the carrier (verifying profiles and matching installation receipts, keeping locks if a receipt is missing), optionally confirm **Check Carrier and SM-DS** (only a unique verified carrier match can restore missing credentials; SM-DS matches are review-only), and use **Probe SM-DP+** only when needed (up to two probes per order; previewing may consume a carrier download attempt and never releases locks).
- **Faulty chip marking, support bundles, and evidence-based closing.** Use **Mark Target Chip as Faulty** if the target eUICC fails to keep locks intact; **Generate Carrier Support Bundle** to produce a carrier handoff containing full card numbers and the target EID without redemption secrets (share only with trusted carrier support); and **Close Order / Mark Closed by Carrier** with an evidence type and reference once confirmed never submitted or closed by the carrier. The transfer dialog also separates **Pause Order** (hides the view without canceling) from **Cancel Download Attempt** in download preview, and fixes narrow-screen controls, pending WebSheet callbacks, handoff after a source SIM swap, and address-only downloads.

### Post-Restore Freeze, Retained Files, and Client Compatibility

- **Post-restore ODSA freeze and downgrade distinction.** Backups and rollback snapshots omit short-lived redemption secrets, and replacing the database writes an out-of-database freeze marker. **When running v0.1.4 or later** (such as after restoring a backup or rolling back between v0.1.4+ releases) and the UI shows a restore freeze, review carrier records and independent evidence since the snapshot even if the order list is empty, then have a full-device administrator check the confirmation in **ODSA Orders** and click **Unfreeze After Review** (or call the admin unfreeze API). **If you roll back to v0.1.3 or earlier**, the older binary lacks this lock and unfreeze UI and will not automatically block duplicate submissions—stop other instances, verify carrier records since the snapshot, and do not start another transfer until confirmed. Key or lock integrity failures cannot be bypassed by unfreezing and require restoring the matching original database and master key. Open orders also block master key resets and automatic updates.
- **Local retained files and multi-instance safety.** Local `.pre-restore` and `.pre-rollback-*` files may contain older secrets; nSIM keeps them private (`0600`) and excludes them from backups and diagnostic bundles. Never share them externally, and remove them only after verification, once startup protection and pending plans have cleared and rollback is no longer needed. A single database cannot prevent duplicate carrier orders across copied hosts or concurrent instances—stop other instances and verify carrier records first.
- **Client and script compatibility.** The server isolates concurrent downloads and late events using order versions and attempt identifiers. Older clients can still read masked state, while deleting a protected order or downloading without the required order version returns HTTP `409`. Upgrade clients and refresh orders before taking action.

## v0.1.3

This release includes no new database migrations. Rolling back to v0.1.2 preserves the current database; rolling back to v0.1.1 or earlier still requires restoring the pre-upgrade database snapshot.

### Carrier eSIM Transfer (ODSA) Experience and Safeguards

- **Automatic unfinished session detection and recovery.** Opening [Carrier eSIM Transfer](/en/guides/devices/esim-transfer/) automatically detects active unfinished sessions in memory so you can click **Resume Session** to continue downloading or view the activation code again. The carrier WebSheet defaults to **Minimize (Keep Session)** when closed, terminating verification only after confirming **End Verification**.
- **High-risk cancellation warning and download reconciliation.** Once the carrier has issued an activation code, clicking **Cancel Session** requires confirming a high-risk warning because canceling destroys local credentials while the carrier transfer cannot be revoked. While a download is in progress or unconfirmed, duplicate submissions are blocked until you check the target **eSIM** tab.
- **Post-install activation and VoWiFi handoff.** When a carrier requires post-install activation confirmation, click **Complete Carrier Activation** in the dialog to complete activation and any required re-authentication. After transfer, nSIM never deletes the old profile automatically; it offers confirmation actions to **Enable New Profile & Copy Source VoWiFi Settings** or **Disable VoWiFi on Transferred Old SIM**, along with a read-only notice if the carrier advises deleting the old profile.
- **Error classification, cooldown retries, and host allowlists.** Transfer error cards distinguish network/proxy reachability, carrier `5xx` maintenance or rate-limit cooldowns, active session conflicts, and reconciliation states, with countdown retries and copyable technical details. Carrier SPA WebSheet compatibility is improved, and `config.yaml` adds optional [`odsa`](/en/reference/config-file/#odsa) host allowlists (empty by default).

### Voice, VoWiFi, and Stability

- **Voice stack and VoWiFi.** Upgraded the built-in IMS stack to `v0.6.6`, fixed an encrypted tunnel initialization edge case, and improved VoWiFi retry backoff log accuracy.
- **Shutdown and proxy handling.** Improved error handling and connection cleanup during service shutdown and device teardown, and tightened WebSheet and ODSA proxy connection lifecycle and boundary checks.

## v0.1.2

This release standardizes how SMS timestamps are stored. Rolling back to v0.1.1 or earlier requires restoring the pre-upgrade database snapshot; later changes do not merge automatically.

### Updates and SMS Timestamps

- **In-app updates and rollback.** Improved shutdown handoff and rollback snapshot validation, added explicit **Update not applied** feedback and audit log labels when handoff aborts, and fixed failed manual rollbacks waiting until timeout.
- **SMS timestamps and unread counts.** Standardized parsing and storage for mixed-timezone (including western-hemisphere) SMS timestamps and fixed historical messages being marked unread in bulk after an upgrade restart.

### Cellular, Voice, and eSIM

- **Cellular registration status.** Fixed modems with signal and mobile data disabled falsely reporting **Searching for Network**, and completed 3GPP registration states such as **SMS only** and **Emergency bearer only**.
- **Voice, VoWiFi, and device connections.** Upgraded the built-in IMS stack to `v0.6.5`, clarified VoWiFi and voice failure messages, and fixed disconnected old devices blocking updates or leaving voice connections open during reconnect or shutdown.
- **ODSA 4FF conversion and controlled OIDC plan restore.** Added local 4FF temporary-token conversion and controlled OIDC sign-in transfer / empty-eUICC plan restore (no database migration required).

### Interface and Privacy

- **Direct number and ID hiding without blur.** Unified **Hide Numbers and Card IDs** to hide identifiers directly with no remaining blur placeholders, and extended hiding to eSIM download and batch import pickers.
- **Responsive layout and visual polish.** Refined dark-mode contrast, focus-ring clipping, Software Update action hierarchy, and SIM picker, dialog, dialer alias hint, and scroll overflow behavior across portrait/landscape phones, tablets, and desktops.

## v0.1.1

### New Features and Platform Support

- **AI call summaries.** Once transcription finishes, you can generate key points and action items from [call history](/en/guides/calls/call-records/). Each request needs your confirmation. The selected translation service receives text only, never the recording.
- **[Per-SIM call screening](/en/guides/calls/call-screening/).** Each SIM has its own allowlist and silence rules. For now, IMS and modem calls that match a silence rule show a label and still ring.
- **Batch eSIM import.** Paste multiple activation codes or select several QR code images to check for duplicates locally. Preflight checks available space without downloading or enabling a profile.
- **Offline [automation](/en/guides/system/automation/) replay.** Trace a simulated text message through a read-only flowchart without sending messages, dialing or switching SIMs.
- **[Windows modem support](/en/reference/platform-support/).** Compatible USB QMI/QMAP modems can open separate connections for cellular MMS and host-side VoLTE. nSIM automatically matches audio devices for modem calls.
- **[Wake and login on Mac](/en/guides/deploy/try-on-mac/).** nSIM rechecks the reader and SIM after wake. Enabling **Launch at Login** leaves other installations’ login items intact.

### UI & Experience Improvements

- **Faster message browsing.** The list starts with 15 conversations and loads more as you scroll.
- **Easier SIM selection on phones.** A new bar at the bottom groups communication controls together. The SIM picker shows more card details and carrier icons.
- **Combined release notes.** You can now read the notes for all intervening releases in English or Chinese under **Software Update**.

### Stability and Security Fixes

- **eSIM transfers.** You can compare the source and target cards side by side. An expired transfer token no longer signs the administrator out.
- **Data protection.** nSIM prevents overwriting encrypted data if the master key is missing. It checks device permissions when an API client reads or deletes call content or marks calls as read.

Rolling back to v0.1.0 or earlier also requires restoring your pre-upgrade data because the old program won’t start with the new data.

## v0.1.0

See [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) for availability and downloads.

### New & Platform Support

- **[Native macOS](/en/guides/deploy/try-on-mac/) hardware support**: Verified live Quectel EC20 modem and PC/SC reader support on Apple Silicon, including device detection, automatic USB audio matching, data proxy, and VoLTE registration, plus a fix for macOS DMG packaging. (macOS builds are not yet Apple-signed or notarized.)

### UI & Experience Improvements

- **Simpler Devices page**: Desktop and mobile consistently default to the clean device list, while keeping All-Device Traffic and Connection Stability views intact.
- **Polished [Voice Dialer](/en/guides/calls/call-in-browser/)**: Always displays carrier names in the device selector and fixes input vertical alignment, cursor glitches, and typing jump.
- **Consistent carrier names**: Mainland China's four major carriers now follow the active Chinese or English UI language cleanly without affecting roaming or MVNO SIM labels.
- **70+ visual & interaction fixes**: Refined layouts, touch targets, modals, and contrast across desktop, tablet, and mobile—including SMS reply first-character jump, landscape QR overflow, and narrow-screen clipping.

### Voice, VoWiFi & Diagnostics Fixes

- **More reliable calling & VoWiFi**: Upgraded the built-in IMS voice stack for smoother call setup and reconnection, isolated per-SIM VoWiFi retry waits across SIM swaps, and improved E911 provider suggestions.
- **Fixed VoLTE diagnostics**: Resolved an error that prevented VoLTE diagnostic probes from starting.
- **Safer [diagnostic bundle](/en/guides/system/diagnostics-bundle/) sharing**: Under **Settings › Feedback & Logs**, the GitHub issue shortcut now appears only when an encrypted bundle was actually generated, preventing accidental plaintext uploads and adding one-click encrypted regeneration.

## v0.0.9

**Rolling back to v0.0.8 requires restoring your pre-upgrade data.** The old program or image won’t start with the new data.

### Calls, SMS and MMS

- **Fixed missed SIP calls.** SIP clients now receive calls that arrive immediately after registration over TCP.
- **Long message recovery after a restart.** nSIM saves incoming VoLTE and VoWiFi message segments as they arrive. After a restart, it checks the original SIM and device before putting the segments back together.
- **Automatic image compression for [outgoing MMS](/en/guides/sms/send-sms/).** If the compressed image still exceeds the limit for one message, nSIM stops sending to avoid charges for multiple messages.

### SIM Changes and Device Access

- **[API key permissions](/en/reference/api-scopes/) depend on the SIM’s current device.** After you move a SIM, scripts with access only to the original device may lose access to that SIM’s records. Check which devices the key allows.
- **[eSIM downloads](/en/guides/devices/esim/) stay visible when you switch devices.** If the connection drops, check the task on the original device and refresh its profile list. Retry only if the profile wasn’t installed. Replacing the SIM in the same slot clears any PIN you entered.

## v0.0.8

### Cellular Proxy and Mac Updates

- **The cellular proxy blocks local and private addresses and SMTP ports `25`, `465` and `587` by default.** If you use a corporate APN to reach a private network or send mail through the proxy, check [`inbound_proxy` settings](/en/reference/config-file/#inbound_proxy) before upgrading. Set `block_private_targets` or `block_smtp` to `false` as needed. Ordinary web browsing needs no changes.
- **First experimental [native macOS release](/en/guides/deploy/try-on-mac/).** You can manage nSIM from the menu bar on macOS 13 or later. The `.app` can only check for updates. Replace the entire app manually using the new `.dmg`. The standalone binary can update in place after permission checks pass.

### Modems, SMS and Calls

- **Direct USB access.** On a NAS or [Windows PC](/en/guides/deploy/install-windows/) without a modem driver, you can try experimental USB access for compatible modems. Manual network selection follows the SIM, so switching eSIMs releases the previous SIM’s network lock.
- **[SIM unlocking](/en/troubleshooting/modems-and-sim/).** Running out of PUK attempts permanently locks the SIM. Check the remaining attempts first. On supported modems, you can unlock the SIM with its PIN or reset the PIN with a PUK in the web interface.
- **[SMS storage alerts](/en/troubleshooting/sms/).** nSIM warns you when SMS storage on a SIM or modem reaches 80% capacity. You can also limit outgoing texts to VoWiFi for individual SIMs.
- **Carrier audio during dialing.** On VoWiFi and VoLTE calls, carrier announcements and ringback tones replace the local ringing sound when available.

## v0.0.7

**If a native Linux or Windows install reached v0.0.5 or v0.0.6 through an in-app update and is still on that version, [replace the program manually once](/en/guides/deploy/upgrade/#manual-upgrade).** The updater may incorrectly show **Up to Date**. You can go straight to v0.0.7 or a newer supported release and resume in-app updates afterward.

Fresh installs and manual upgrades to v0.0.5 or v0.0.6 are unaffected, as are v0.0.3 and v0.0.4 installations managed by a system service or the Windows tray. For Docker, update the image as usual.

### Software Updates and Rollback

- **The updater finds new releases after successive upgrades.** Version numbers no longer flash briefly during checks.
- **Fewer unnecessary rollbacks on slow startups.** With large message and call histories, nSIM waits until startup checks pass before doing database maintenance. You can still check for and install a fix after an automatic rollback.
- **Alerts for withdrawn releases.** A warning stays on the update page if your installed version is withdrawn. If a pending update is withdrawn, nSIM pauses installation.

## v0.0.6

**This release was withdrawn from the stable channel.** If you’re still running it, upgrade to a supported release with the fix. If you updated to this version in the app, first see the [one-time manual upgrade instructions for v0.0.7](#v007).

On v0.0.4 and v0.0.5, failed voice service deregistration during previous shutdowns can block automatic installation. If that happens, [upgrade manually to a newer supported release](/en/guides/deploy/upgrade/#manual-upgrade).

### Connection Stability and Device Detection

- **Outage history for each SIM.** Alongside VoWiFi, you can see why 4G/5G registration, mobile data or VoLTE dropped and check availability over the past 24 hours or 7 days.
- **Maintenance on the connection timeline.** The timeline identifies brief outages caused by in-app updates and rollbacks separately from network drops.
- **USB audio detection on Windows.** When several modems come from the same manufacturer, nSIM matches each modem to its USB audio device more reliably.

## v0.0.5

If you updated to v0.0.5 in the app and still run that version, first see the [one-time manual upgrade instructions for v0.0.7](#v007).

### Group Commands and Notifications

- **Group commands require both an allowed chat and an authorized administrator.** If a Telegram, Feishu or QQ group only responds to `/help` or shows setup hints, check the chat allowlist and administrators for that [notification channel](/en/reference/notification-channels/).
- **New bots for WeCom, DingTalk, Discord and Slack.** nSIM connects to these four experimental channels directly, so you don’t need a public IP address. Group replies hide message text, verification codes and full phone numbers.

### Windows Roaming, Modem Calls and VoWiFi

- **Roaming data is blocked by default.** This experimental protection applies only while nSIM is running and only to managed mobile broadband adapters it can uniquely identify. Windows may still incur roaming charges if it connects on its own. After checking your rates and potential roaming charges, select **Temporarily Allow Data Roaming** on the device page to connect. Permission expires when you restart nSIM or change SIMs.
- **Windows preserves the modem’s built-in VoLTE setting.** If VoLTE was already off, the update won’t turn it back on. Native calls also require a matching audio device. See [platform support and limitations](/en/reference/platform-support/).
- **Fewer repeated VoWiFi reconnections.** nSIM waits for 5 minutes of continuous registration before resetting the retry interval to its shortest value. This reduces repeated attempts on unstable networks.

## v0.0.4

**The default web port changed from `7575` to `6746` for installations without an explicit port.** If you rely on the default, update your bookmarks, reverse proxy and monitoring settings. An explicitly configured port stays the same.

### Missed Calls and Multi-SIM Messaging

- **[Call history](/en/guides/calls/call-records/) adds an unread count and Mark All Read.** Existing records are kept and marked as read. Calls you decline count as read. Calls that time out or end before you answer count as missed and unread.
- **It’s easier to identify the receiving SIM.** The message list shows the carrier icon and your number. If you switch SIMs during a send or retry, nSIM stops unsent texts from going out on the wrong SIM.
- **VoWiFi history for each SIM.** Device details and the overview show when each SIM lost its connection and how long it took to recover.

## v0.0.3

**Upgrading from v0.0.1 or v0.0.2 still requires [replacing the program or image manually](/en/guides/deploy/upgrade/#manual-upgrade).** Starting with v0.0.3, eligible native Linux and Windows installations support in-app updates.

### Native Windows App and Automatic Updates

- **The [Windows app](/en/guides/deploy/install-windows/) runs in the system tray or as a service.** For desktop use, install it in a private folder such as `%LOCALAPPDATA%\nSIM`. In-app updates are disabled if other regular users can modify the program or its installation folder.
- **Automatic installation when idle.** After setup and license acceptance, this is on by default under `systemd`, `procd`, the Windows tray or a Windows service. To choose when to restart, turn off **Install Automatically When Idle** under **Settings › About › Software Update**.
- **Desktop layout and text input fixes.** Settings align with the sidebar on wide screens. Pressing Enter to confirm text in an input method no longer triggers an unintended call.

## v0.0.2

**To upgrade from v0.0.1, [replace the program or image manually](/en/guides/deploy/upgrade/#manual-upgrade).** Version v0.0.2 itself also lacks in-app updates.

### Device Identity, SMS Translation and SIM Activity

- **The [default model reported to carriers](/en/guides/devices/terminal-identity/) changed from Galaxy A55 to iPhone 18 Pro Max.** Valid selections stay in effect, and you can choose a model for each modem or reader. **Saving a built-in model clears all four custom values.** If you need them, record the manufacturer, model, Android version and build number first.
- **[Automatic translation of incoming texts](/en/guides/sms/translate-sms/) is off by default.** Manual translation, automatic translation and notifications with translations may send message text to your configured AI service and incur charges. If translation fails or times out, notifications still include the original text.
- **[SIM keep-alive schedules](/en/reference/automation/#deferral-and-timer-resets) can adjust to actual use.** A successfully sent text or connected outgoing call can restart the timer for a fixed-interval task if it meets your criteria. **Resetting the timer clears that task’s pending retries.**

## v0.0.1

The first public release provided a [standalone Linux binary](/en/guides/deploy/install-binary/) and a [Docker image](/en/guides/deploy/install-docker/). Connect a modem or USB card reader to manage SIMs and eSIMs, send and receive texts, make calls, configure a cellular proxy, forward notifications and schedule tasks from the web interface.

- **Keep the master key when using Docker.** Without it, encrypted credentials become unreadable. Mount the entire `/app/data` directory on local storage so the database and its matching master key survive container recreation.
- **[Scheduled backups](/en/guides/deploy/backup-restore/) require an encryption passphrase.** No backup file is created without one.
