---
title: Release Notes
description: Review features, reliability and security fixes, API changes, and upgrade and downgrade requirements for each nSIM release.
sidebar:
  order: 12
---

## v0.1.0

See [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) for availability and downloads.

A Quectel EC20 on a Mac has been tested for per-SIM proxy traffic and VoLTE registration. On desktop and mobile, open a device from the list, compare **All Devices Data Usage** or check **Connection Stability** to see when VoWiFi dropped.

### Before You Upgrade

:::caution
Restarting interrupts calls, SMS processing and proxy connections. [Export an encrypted backup](/en/guides/deploy/backup-restore/) under **Settings › Data & Backup** and keep its passphrase. For an offline copy, stop nSIM first and save `config` and all of `data`, including `data/secrets/master.key`.
:::

Upgrading from v0.0.9 preserves the configuration, license acceptance and database schema (`92`). You can return to v0.0.9 with the current database. **A direct upgrade from v0.0.8 or earlier runs intervening migrations.** Read the rollback requirements below before upgrading.

Managed native installations can update under **Settings › About › Software Update**. Once released, Docker users can switch to `ghcr.io/nsim-project/nsim:0.1.0`. Manual binary and image replacements create no in-app rollback point. See [Upgrade and Roll Back](/en/guides/deploy/upgrade/).

### Devices and Calls

- **[Native macOS](/en/guides/deploy/try-on-mac/)**. Testing on Apple Silicon with an EC20 covered rootless QMI/QMAP proxy traffic over IOKit, active probing, host-side VoLTE registration and CoreAudio device matching. PC/SC detection was verified with an SCR Prime. Current releases lack a Developer ID signature and Apple notarization. A `.app` bundle can check for updates but requires manual replacement of the whole app.
- **[Dialer](/en/guides/calls/call-in-browser/)**. Carrier names stay visible beside their icons and wrap when needed. The four major mainland Chinese carriers now use localized names based on the SIM's home network and full aliases. A virtual operator or roaming SIM keeps its brand even when connected to a different network.
- **Voice registration and call setup**. Fixed a problem starting the VoLTE core network probe. The standalone IMS stack `imsue` is now at v0.6.2. If sending a response to PRACK fails during call setup, the stack releases the sequence number first so it no longer treats a retransmission as a conflicting request (`491`).
- **VoWiFi reconnection**. nSIM counts each connection failure only once. If the carrier asks nSIM to wait before retrying, the delay still applies when the same SIM reconnects. Switching SIMs does not carry the delay over to the new SIM.

### Feedback and Everyday Use

- **[Diagnostic bundles](/en/guides/system/diagnostics-bundle/)**. Choose **GitHub Encrypted** under **Settings › Feedback & Logs**. **Create GitHub Issue** appears only after a successful encrypted GitHub export. Keep plaintext local and regenerate an encrypted bundle before attaching it manually.
- **Mobile controls**. The SMS reply field stays in place as you type the first character. ODSA improves number masking and landscape QR scanning. Proxy navigation fits narrow screens and editing automation parameters is less likely to select an adjacent row.

## v0.0.9

This release improves incoming SIP calls and SMS delivery across restarts. If you move a SIM between devices, check the device scope of any API keys used by your scripts.

### Before You Upgrade

:::caution
- **Back up first.** Restarting interrupts calls, SMS processing and proxies. [Export an encrypted backup](/en/guides/deploy/backup-restore/) and keep its passphrase. Stop nSIM before making an offline copy.
- **Automatic database migration `90 → 92`**. v0.0.8 cannot open the migrated database. Restore both the old binary or image and its pre-upgrade backup to roll back. Save newer messages, call records and receipts separately. They will not merge into the restored database.
:::

Keep your configuration and license acceptance. Update under **Settings › About › Software Update** or switch Docker to `ghcr.io/nsim-project/nsim:0.0.9`. Check devices, SIP and VoWiFi registration, then test incoming SMS.

### Calls, Messages and eSIM

- Fixed missed calls immediately after SIP registration over TCP. Point `NSIM_SIPGW_PBX_CONFIG` to an [advanced configuration file](/en/reference/config-file/#sip_gateway) for TLS, PBX trunks, push wake-up or voicemail with live takeover.
- VoLTE and VoWiFi save incoming SMS parts before acknowledging them. After a restart, nSIM verifies the original SIM and device before resuming delivery. [Outgoing MMS](/en/guides/sms/send-sms/) checks formats, strips recognized private metadata and compresses images. If the message still exceeds the limit, sending stops without splitting it into multiple messages.
- Switching devices during an eSIM download keeps the original task in view. After a disconnect, refresh the original device's profile list before retrying. Changing SIMs in the same slot clears any PIN you entered.

### Platforms and Interfaces

- Linux AT data connections require a [specific EC200U firmware and adapter combination](/en/reference/supported-modems/). A Windows modem with only a Mobile Broadband interface may appear as `mbn` with limited details.
- [Device-scoped API keys](/en/reference/api-scopes/) check the SIM's current device. Eight SSE streams support limited replay with `Last-Event-ID`. Fetch fresh state on `resync`. Proxy logs may group connections. Sum `conn_count`, counting a missing value as one.

## v0.0.8

See [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) for the release date and available packages.

NAS and Windows hosts missing a modem driver can try direct USB access. Mac users can try a native build. The web UI can now unlock a SIM, show how much SMS storage is left and explain why a call failed.

### Before You Upgrade

:::caution
- **Back up before stopping nSIM.** The restart interrupts calls, SMS and proxy connections. While nSIM is running, export an [encrypted backup](/en/guides/deploy/backup-restore/) under **Settings › Data & Backup** and save the passphrase. For an offline copy, stop nSIM first, then copy `config` and all of `data`, including `data/secrets/master.key`. Never copy a live SQLite database.
- **Database migration `85 → 90`.** Upgrading from v0.0.7 or v0.0.6 migrates the database on first start. An in-place downgrade is impossible. To return to v0.0.7 or earlier, restore both the previous binary or image and its pre-upgrade snapshot. **Save new messages and call records separately before rollback. They will not merge back automatically.** In-app updates keep a rollback point for up to 7 days after health checks pass. Manual binary and image replacements create none.
- **Some native installs need one manual update.** If you reached v0.0.5 or v0.0.6 through an in-app update and have yet to reach v0.0.7, a stale `to_version` can make the updater report that you are up to date. [Replace the binary manually](/en/guides/deploy/upgrade/#manual-upgrade) once. Fresh installations and manual upgrades to those versions are unaffected.
- **Cellular proxies block private destinations and SMTP by default.** If a private or enterprise APN needs internal addresses, or a client sends mail through the proxy, set the relevant `block_private_targets` or `block_smtp` option to `false` under top-level [`inbound_proxy:`](/en/reference/config-file/#inbound_proxy) in `config.yaml` before upgrading. Ordinary browsing needs no changes.
:::

Managed v0.0.7 installations can update under **Settings › About › Software Update**. Docker users can switch to `ghcr.io/nsim-project/nsim:0.0.8`. Review skipped releases when upgrading from earlier versions. Check the version, master key and storage after startup, then test SMS, calls and proxies. See [Upgrades and rollback](/en/guides/deploy/upgrade/).

### Modems, Readers and Desktop Systems

- **Userspace USB and host VoLTE (experimental).** Pure Go USB supports AT, QMI, QMAP and MBIM. With `cellstack`, proxies and DNS can use the selected SIM's data connection directly. Linux keeps bound kernel drivers by default. NAS hosts missing `qmi_wwan` can try userspace USB. Compatible QMI modems with QMAP can also try [host VoLTE](/en/guides/calls/enable-volte/) on Windows and macOS.
- **WinUSB setup on all three Windows architectures (experimental).** For `Code 28` in Device Manager, bind the built-in `winusb.inf` to eligible interfaces under **Settings › Managed Devices**. USB audio and working mobile broadband drivers are preserved by default. Use the matching 64-bit build on 64-bit Windows. See [Windows installation](/en/guides/deploy/install-windows/).
- **[Native macOS](/en/guides/deploy/try-on-mac/) (experimental).** On macOS 13 or later, use the menu bar, IOKit for modems, PC/SC for readers and CoreAudio for modem USB audio. To preserve the signature and microphone permission, a `.app` bundle only checks for updates (`macos_app_bundle`). Replace the entire app from a new `.dmg`. Standalone binaries can update in place after permission checks.
- **Hardware and network selection.** Improved detection and compatibility for 5G RedCap, Cat.1, FM350, Unisoc and DJI modems and multi-slot readers. Manual network preferences follow each SIM, so switching profiles clears the previous SIM's network lock. Linux boards can report undervoltage, thermal throttling and shared USB power.

### Messages, Calls and SIM Switching

- **[SIM PIN and PUK management](/en/troubleshooting/modems-and-sim/).** Exhausting PUK attempts permanently blocks the SIM. Check remaining attempts before submitting. Supported AT, QMI and MBIM modems can unlock with a PIN, reset it with a PUK, toggle the lock or change the PIN in the web UI. The last known ICCID remains available while locked. Logs and audit records hide PINs and PUKs.
- **SMS.** The inbox refreshes live, duplicate messages across transports are filtered and multipart messages can be reassembled across restarts. Each SIM can restrict outgoing SMS to VoWiFi. SIM or modem storage warnings start at 80% and clear below 70%. See [SMS troubleshooting](/en/troubleshooting/sms/).
- **Calls.** On outgoing VoWiFi and VoLTE calls, carrier audio replaces local ringback as soon as early media arrives (IMS `183`). Native modem calls (CS) can show a redacted reason for a failed dial. Switch audio devices and check levels during a call.
- **Carriers and diagnostics.** Improved carrier identification, emergency address registration and roaming network matching. The VoWiFi **5-Step Diagnostic Chain** checks DNS, Fake-IP, UDP ports, SIM authentication and voice registration inside the tunnel. `imsue v0.5.3` improves dual-stack connectivity and call hold. `wwan-go` updates to `v0.1.1-0.20261218024429-5a81cd12e565` for cleaner modem disconnects and reconnects.
- **[eSIM downloads](/en/guides/devices/esim/).** If the card rejects large chunks, nSIM can split the downloaded profile into smaller chunks in memory, reducing the risk of reusing a one-time activation code. After a switch, nSIM waits for a ready event by default, normally up to 12 seconds. ODSA retries honor valid carrier `Retry-After` delays.

### Proxies, Storage and Notifications

- **[Proxy diagnostics](/en/troubleshooting/proxy/).** Check the Fake-IP rejection count (`fake_ip_rejected`), actual link MTU (`effective_mtu`) and quota block status (`quota_blocked`) to distinguish DNS, transport and allowance issues.
- **Multi-SIM and low-memory hosts.** SQLite uses separate read and write pools. Access logs and expired records are written and pruned in batches. Linux containers with a usable memory limit default to a Go soft memory limit of 75% of that limit.
- **Sleep and restarts.** Windows and macOS check for due jobs on wake. Automations awaiting an SMS reply can resume after a restart when safe, keeping the original deadline.
- **Notifications and forwarding.** All 12 channels support encrypted retry queues and records of final failures. SMS forwarding defaults to all targets (`fan_out`) or can try them in order until one succeeds (`until_success`). Signed webhooks retain the original signature and recompute `X-NSIM-Signature-V2` with `X-NSIM-Timestamp` on each attempt.
- **Accessibility.** Screen readers can announce unread messages, calls and updates on desktop and mobile navigation and identify the SMS center number input.

### API Changes and Platform Support

- OpenAPI `3.1.0`, API version `5.4.0`, covers 360 paths, 444 operations (90 dangerous), 548 schemas and 126 error codes. Additions include five SIM PIN/PUK operations, two WinUSB operations, `GET /api/sms/events` and `GET /api/mcp/skills/nsim-control.zip`. A separate public route serves `GET /llms.txt`. See [API scopes](/en/reference/api-scopes/).
- MCP offers 8 tools in `core` and chooses a profile by scope or accepts one of six profiles via `?profile=`. [API keys](/en/guides/system/api-key/) can restrict REST and MCP to selected devices and their SIMs using `device_ids`.
- Of the [13 binary targets](/en/reference/platform-support/), Tier-1 covers Linux and Windows on `amd64` and `arm64`. Tier-2 (experimental) covers Linux `armv7`, `armv6`, `386`, `riscv64`, `ppc64le` and `loong64`, Windows `386`, and macOS `darwin/arm64` and `darwin/amd64`. Images cover seven Linux architectures, excluding `loong64`.
- `linux/arm64` skips UPX compression to support 4 KB, 16 KB and 64 KB pages. `evs-codec v0.2.3` downloads automatically on all eight supported platforms, including both Mac architectures. All 141 codec tests produced byte-for-byte matches with Linux.

## v0.0.7

See [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) for the release date and available packages.

v0.0.7 fixes a multi-hop in-app update lock caused by stale upgrade history and eliminates phantom version flashing during update checks, while hardening rollback recovery, 120-second trial stability, revoked-version alerts, maintenance-state isolation, update transport security, and release pipeline verification.

### Before You Upgrade

:::caution
- **One-time manual binary upgrade required for native instances previously upgraded in-app onto v0.0.5 or v0.0.6**: Earlier builds left the prior hop's version in `data/update-state.json` (`to_version`) after a healthy in-app update. On those older binaries, that stale field resets newly discovered updates back to **Up to Date**, preventing them from self-updating to v0.0.7. Perform a **one-time manual binary replacement** using [Manual Upgrade](/en/guides/deploy/upgrade/#manual-upgrade); once on v0.0.7, all subsequent multi-hop in-app updates work normally. **Fresh installs, manually replaced v0.0.5 / v0.0.6 binaries, and managed v0.0.4 / v0.0.3 instances** are unaffected and can upgrade in-app directly. Docker deployments simply update to `ghcr.io/nsim-project/nsim:0.0.7` (or `latest`).
- **Downtime and backups**: Upgrading restarts nSIM and interrupts active calls, SMS delivery, and proxy connections. While running, export an [encrypted backup](/en/guides/deploy/backup-restore/) under **Settings › Data & Backup** and keep its passphrase safe. For an offline copy, **stop the service first and copy `config` and all of `data` (including `data/secrets/master.key`)**—never copy live SQLite files while nSIM is running. **Manual binary or image replacement creates no built-in rollback point.**
- **Zero database migration**: Relative to v0.0.6, there is **no database schema change (schema stays `85 → 85`, data format generation `1`)**. Upgrading directly from v0.0.5 (`84 → 85`), v0.0.4 (`83 → 85`), v0.0.3 / v0.0.2 (`78 → 85`), or v0.0.1 (`75 → 85`) applies all skipped migrations in order; review every skipped release first.
:::

1. **Upgrade paths**: Native Linux and Windows instances previously upgraded in-app to v0.0.5 or v0.0.6 (as well as v0.0.2 / v0.0.1) should follow [Manual Upgrade](/en/guides/deploy/upgrade/#manual-upgrade) with the verified v0.0.7 binary and `SHA256SUMS`. Fresh or manually replaced v0.0.6 / v0.0.5 installations and managed v0.0.4 / v0.0.3 installations can update directly in **Settings › About › Software Update**. Docker deployments switch to `ghcr.io/nsim-project/nsim:0.0.7` and run `docker compose pull && docker compose up -d`.
2. **Configuration and license**: Relative to v0.0.6, `config.example.yaml` and the license terms are unchanged. Existing `config.yaml` files work as-is with no re-acceptance required.
3. **Post-upgrade checks**: Confirm `GET /ready` returns `status=ok` and `GET /api/system/info` reports `version=v0.0.7`, `secrets.state=ready`, and an empty `storage_warnings` array. Click **Check for Updates** under **Settings › About › Software Update** and confirm it settles cleanly on **Up to Date** without flashing.

### Multi-Hop In-App Update Hotfix and Safeguards

- **Fixes stale `to_version` multi-hop self-lock**: Historical `to_version` values at or below the running version left in `data/update-state.json` no longer reset newly discovered updates back to **Up to Date** or block background prefetching, manual installs, and idle auto-installs, while preserving cold-boot stale-state cleanup.
- **Eliminates phantom version flashing while checking**: Starting a check from **Up to Date**, **Unable to Verify**, or other non-available states no longer briefly flashes a target version or available banner while the check is in flight.
- **Preserves staged fixes under revocation and 7-day rollback metadata**: Revoking the currently running release no longer purges a newer staged fix binary. Manual rollback within the 7-day window backfills the running version when needed so skipped-version tracking (preventing automatic reinstall the next day) and audit metadata stay intact.

### Rollback Recovery, Trial Watchdog, and Handoff Hardening

- **Prevents post-rollback lockouts**: Allows checking for and installing newer fixed releases after an automatic rollback or after a failed rollback attempt that left no binary/database mismatch. Extends slow-architecture (ARM / RISC-V / Loong64 / 386) rollback config-preflight timeout to at least 30 seconds, stops side-effect-free preflight aborts from latching a rollback-failed state, and clears pending rollback state on Windows if preflight or guard launch fails.
- **Eliminates false trial rollbacks on large databases**: Defers startup audit log scrubbing and full SQLite `VACUUM` compaction until after the 120-second trial commits as healthy, aligns in-process trial health with out-of-process guard checks, and extends the Windows guard commit grace period to 330 seconds so large databases do not trigger false rollbacks.
- **Host and Windows handoff reliability**: Adds a startup-hang watchdog escape path, fail-closed live database metadata inspection during rollback, and backward-clock-safe 7-day rollback expiration; automatically cleans obsolete binaries under the `symlink` layout while protecting the active version and 7-day rollback target; resolves custom Windows service names via process PID against the Service Control Manager; and relaunches the Windows tray automatically if shutdown fails midway.

### Revoked-Version Alerts, Maintenance Isolation, and Web UI

- **Revoked-version alerts and localized errors**: Detects when the running release has been revoked (`current_version_revoked`, persisted across restarts) and shows **Current Version Revoked** under **Settings › About › Software Update** with guidance to roll back or install a fixed release. Pauses installation with **Release Revoked** when the channel head is revoked while keeping pointer freshness updated. Adds 9 dedicated `update_*` API error codes and structured `last_error_code` so the English UI no longer surfaces raw Chinese error messages.
- **Maintenance isolation and UI recovery**: Tags maintenance and admission-freeze `503` responses with `maintenance_reason` (`updating` | `rolling_back` | `restoring`) so backup restores and manual rollbacks are never mislabeled as software updates. Fixes download-cancel broadcast races so action buttons stay responsive, keeps **Check for Updates** available after rollback states, shows a copyable **Pre-Rollback Database Preserved** path after cross-schema rollbacks, automatically reloads the full page on post-rollback `401` so the matching older web bundle loads cleanly, returns `404` for missing static assets during maintenance, ignores transient proxy-connection count fluctuations during manual force-interrupt checks, surfaces newer releases discovered during the 120-second trial, and supports manual installation of authorized intermediate stepping versions.

### Update Transport Security and Release Pipeline Hardening

- **Transport security and atomic verification-to-execution**: Enforces `HTTPS` and public-network-only access (blocking downgrade redirects and SSRF) on default update sources, and blocks link-local metadata ranges (`169.254.0.0/16`) and cross-origin plaintext on custom sources. Re-verifies install directory permissions before self-test and holds the verified read-only handle open across verification and execution. Routes default channel fallbacks to dual-slot backup assets under `update-channels` so older release pointers cannot bypass revocations.
- **Release pipeline consistency**: Serializes channel updates under one concurrency lock, moves channel signing and dual-slot verification after asset uploads, adds dual-signing key-rotation checks, prevents overwriting published release tags, and guards multi-arch container `:latest` tags against downgrades.

### API Changes and Platform Support

- **OpenAPI specification**: Remains OpenAPI `3.1.0`, `info.version` **`5.2.0`** (351 paths, 435 operations, 90 dangerous operations, 536 schemas), with backward-compatible additive refinements to software-update schemas:
  - `SystemUpdateStatus` adds optional read-only fields `current_version_revoked`, `revoked_channel_head`, `last_error_code`, and `rollback_unresolved`; narrows `phase` to 16 exact literals and `attention_kind` to 5 literals (adding `revoked`).
  - `UpdateMaintenanceError` adds optional `error.details.maintenance_reason` (`updating` | `rolling_back` | `restoring`); `/system/update/{check,policy,skip,install,cancel,rollback}` document `503` responses (plus `409` on `PUT /system/update/policy`).
  - `ErrorCode` adds 9 dedicated update error codes: `update_signature_invalid`, `update_rollback_failed`, `update_no_update_available`, `update_no_rollback_point`, `update_stepping_required`, `update_check_in_progress`, `update_download_in_progress`, `update_disk_space_insufficient`, and `update_pointer_unavailable`.
- **Architecture tiers**: Unchanged from v0.0.6 (Tier-1: Linux `amd64`/`arm64` and Windows `amd64`/`arm64`; experimental Tier-2: Linux `armv7`/`armv6`/`386`/`riscv64`/`ppc64le`/`loong64` and Windows `386`; container images cover seven Linux architectures, excluding `loong64`).

## v0.0.6

See [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) for the release date and available packages.

v0.0.6 adds multi-track cellular connection stability monitoring (4G/5G registration, mobile data, and VoLTE), separate attribution for software update and rollback downtime, on-demand carrier config checks and ODSA-only Apple/iOS-to-Android fallback, active-session reconnect notices for global terminal profile changes, Windows WASAPI USB audio probe fixes, an updated IMS stack, and auto-update reliability improvements.

### Before You Upgrade

:::caution
Upgrading restarts nSIM and interrupts active calls, SMS delivery, and proxy connections. While running, export an [encrypted backup](/en/guides/deploy/backup-restore/) under **Settings › Data & Backup** and keep its passphrase safe. For an offline copy, **stop the service first and copy `config` and all of `data` (including `data/secrets/master.key`)**—never copy live SQLite files while nSIM is running.

- **Database migration**: Data format generation stays at **`1`**. Upgrading from v0.0.5 migrates schema **`84 → 85`** (adding the `connectivity_continuity_segments` table, indexes, and duration constraint to persist cellular registration, mobile data, and VoLTE continuity history, leaving existing SMS, call, VoWiFi continuity, SIM policy, and notification tables untouched). Upgrading directly from v0.0.4 (`83 → 85`), v0.0.3 / v0.0.2 (`78 → 85`), or v0.0.1 (`75 → 85`) applies all skipped migrations in order.
- **No in-place downgrade**: v0.0.5 and earlier refuse schema `85`. Rollback requires restoring both the previous binary or image and a pre-upgrade database snapshot, and **post-upgrade SMS, call records, and settings are not automatically merged back into the active database**—save current data first. In-app updates keep a local rollback point for **at most 7 days** after healthy commit (the next update may replace it earlier); manual binary or image replacement creates no built-in rollback point.
:::

1. **Upgrade paths**: Eligible Linux (`systemd`/`procd`) and Windows (tray/service) v0.0.5, v0.0.4, and v0.0.3 installations can update under **Settings › About › Software Update**. Docker deployments can switch to `ghcr.io/nsim-project/nsim:0.0.6` and run `docker compose pull && docker compose up -d`. For manual steps, see [Upgrade and Roll Back](/en/guides/deploy/upgrade/).
2. **Configuration and license**: Relative to v0.0.5, `config.example.yaml` adds, removes, and renames no keys, so existing `config.yaml` files work as-is. The license terms are unchanged and require no re-acceptance.
3. **Legacy deregister block notices**: Instances previously blocked from auto-installing on v0.0.5 or v0.0.4 by the old `< 95%` deregister gate have that block removed after upgrading to v0.0.6, and stale persisted block notices clear automatically on startup.
4. **Windows verification boundary**: Cold boot, `-update-selftest`, `nsim.exe probe`, and Quectel EC25 USB audio detection are live-verified on Windows 11 ARM64. Windows cellular WWAN/MBIM runtime, late completion-callback safeguards, and the roaming data guard remain verified via cross-builds and offline simulation tests and **are not yet verified on physical Windows x64 cellular hardware**.
5. **Post-upgrade checks**: Confirm `GET /ready` returns `status=ok`, `GET /api/system/info` reports `version=v0.0.6`, `secrets.state=ready`, and an empty `storage_warnings` array, then check 4G/VoLTE/VoWiFi connection stability, SIM registrations, SMS, and calling.

### Multi-Track Connection Stability and Update Attribution

- **Three new cellular continuity tracks**: Extends stability monitoring beyond VoWiFi with independent per-SIM tracks for **Cellular Network** (`cellular_reg`), **Mobile Data** (`cellular_data`), and **VoLTE** (`volte`), persisting live state, historical segments, outage causes, and 24-hour / 7-day uptime across restarts, slot handovers, and SIM swaps.
- **State clarity and permanent dial-rejection hold**: Explicitly separates disabled, unsupported, unknown, and real outages; exposes a read-only hold state when the carrier permanently rejects mobile data dialing (`data_dial_hold`, 3GPP SM/ESM causes); and guards Windows mobile data status against late failure callbacks overwriting active sessions.
- **Software update and rollback attribution**: Brief outages caused by in-app software updates and rollbacks are labeled separately as **Software update** or **Software rollback** in VoWiFi and cellular continuity timelines (including short maintenance windows) instead of generic restarts, while crashes, pre-existing failures, and uncertain outages longer than 10 minutes remain conservatively classified.

### ODSA Hardening, On-Demand Carrier Config Check, and Global Terminal Identity

- **On-demand carrier config check and SIM-swap isolation**: Normal browsing stays read-only against local cache; only operations requiring newly introduced dedicated keys (such as ODSA) fetch signed carrier config updates on demand when missing (honoring rate limits, backoff, and signature checks without interrupting active calls or registrations) and display actionable hints when still missing or unavailable. Modem and reader views and ODSA dialogs isolate state across SIM swaps, clearing stale URLs, form fields, and session state automatically.
- **ODSA-only Apple/iOS-to-Android fallback**: When the active global or per-device profile is Apple/iOS (including default iPhone 18 Pro Max), experimental GSMA TS.43 ODSA automatically uses a standard Android flagship profile (`Galaxy S24 Ultra` / `SM-S928B`) strictly inside ODSA without affecting VoWiFi, VoLTE, or eSIM download TAC. Android profiles pass through untouched, per-request overrides are honored, and the ODSA dialog displays the outbound **ODSA Terminal Identity** with an inline note.
- **Token isolation, response compatibility, and redacted diagnostics**: Permanent ODSA session tokens are isolated by `(iccid, server_url, app_id, terminal_id)`, cleared immediately on global or per-device terminal identity changes, and retried at most once with full EAP-AKA if a cached token expires or receives an unexpected response. Supports GSMA TS.43 `text/vnd.wap.connectivity-xml` and OMA XML-to-JSON decoding with redacted `Warn` diagnostics even outside debug mode (never logging tokens, IMSI, EAP_ID, UserData, or activation codes).
- **Global terminal profile consistency and reconnect notice**: Updating **Settings › Managed Devices › Default Terminal Profile** symmetrically refreshes SIM profile caches for affected modems and readers without dropping active VoWiFi/VoLTE sessions, and returns `active_session_count` so Settings informs you when active global-inheriting sessions require reconnecting.

### Windows Audio Probe, Auto-Update, and Stack Improvements

- **Windows WASAPI USB audio probe and composite parent correlation**: Fixes Windows audio endpoint instance ID lookup in `nsim.exe probe` and device audio matching (prioritizing `PKEY_Device_InstanceId` with safe fallbacks), restoring USB sound card reporting in `probe` and multi-modem USB composite parent correlation while keeping probe output free of private information.
- **IMS stack upgraded to `imsue v0.5.2`**: Upgrades `imsue` from `v0.5.1` to **`v0.5.2`**, canonicalizing IPv6 literals in SIP `Via sent-by` comparisons and aligning lazy-reconnected TCP transport before sending shutdown deregistration so carrier `200 OK` responses are not misclassified as timeouts.
- **Auto-update reliability and consecutive daily release selection**: Removes the `< 95%` deregister-rate auto-install block while preserving per-stack (VoWiFi and host-side VoLTE) shutdown deregister history (`data/update-deregister-history.json`, last 10 shutdowns) for read-only troubleshooting. Across consecutive daily releases, selects the newest signed, non-revoked release that has completed the 48-hour wait period (same-version channel re-signs no longer reset the wait) and safely cleans obsolete staged packages while protecting active, in-flight, and rollback files. Official releases now verify all assets inside a managed draft before atomic publication.

### API Changes and Platform Support

- **OpenAPI specification**: Remains OpenAPI `3.1.0`, `info.version` **`5.2.0`** (351 paths, 435 operations, 90 dangerous operations, 536 schemas—up from 515).
  - Adds three endpoints: `GET /api/connectivity/continuity`, `GET /api/devices/{device_id}/connectivity/continuity`, and `POST /api/devices/{device_id}/odsa/actions/refresh-config`.
  - Schema updates: optional `data_dial_hold` on `DeviceMgmtListItem` and `DeviceOverviewLiteItem`; optional `maintenance_reasons` on `VoWiFiContinuityBucket`; required `active_session_count` on `TerminalIdentitySettingsResponse`; optional `fallback_from` on `OdsaDefaultTerminal`; `config_status`, `config_checked_at`, `config_retry_after_seconds`, `config_not_published`, and `config_rate_limited` on `OdsaDiscoveryEntitlement`, plus `OdsaCarrierConfigRefreshResponse`, error codes `odsa_carrier_config_key_unsupported` / `odsa_carrier_config_refresh_failed`, and a `409` response on ODSA discovery; `SystemUpdateDeregisterGate` keeps its exact 6-field schema for backward compatibility (`allowed` is always `true`).
- **Architecture tiers**: Unchanged from v0.0.5 (Tier-1: Linux `amd64`/`arm64` and Windows `amd64`/`arm64`; experimental Tier-2: Linux `armv7`/`armv6`/`386`/`riscv64`/`ppc64le`/`loong64` and Windows `386`; container images cover seven Linux architectures, excluding `loong64`).

## v0.0.5

See [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) for the release date and available packages.

v0.0.5 adds four pure-Go persistent bot channels and twelve-channel rich interactive notifications, native Windows roaming cellular data guard and native IMS/VoLTE preservation, continuous-uptime VoWiFi auto-recovery accounting, experimental GSMA TS.43 ODSA client hardening, updated IMS and container `pcsc-lite` stacks, and smaller binary footprints.

### Before You Upgrade

:::caution
Upgrading restarts nSIM and interrupts active calls, SMS delivery, and proxy connections. While running, export an [encrypted backup](/en/guides/deploy/backup-restore/) under **Settings › Data & Backup** and keep its passphrase safe. For an offline copy, **stop the service first and copy `config` and all of `data` (including `data/secrets/master.key`)**—never copy live SQLite files while nSIM is running.

- **Database migration**: Data format generation stays at **`1`**. Upgrading from v0.0.4 migrates schema **`83 → 84`** (adding only the `bot_message_bindings` table and indexes for short-lived interactive token digests with 7-day automatic expiry, leaving existing SMS, call, SIM policy, and channel tables untouched). Upgrading directly from v0.0.3 / v0.0.2 (`78 → 84`) or v0.0.1 (`75 → 84`) applies all skipped migrations in order.
- **No in-place downgrade**: v0.0.4 and earlier refuse the migrated database. Rollback requires restoring both the previous binary or image and a pre-upgrade database snapshot, and **post-upgrade SMS, call records, and settings are not automatically merged back into the active database**—save current data first. In-app updates keep a local rollback point for **at most 7 days** after healthy commit (the next update may replace it earlier); manual binary or image replacement creates no built-in rollback point.
:::

1. **Upgrade paths**: Eligible Linux (`systemd`/`procd`) and Windows (tray/service) v0.0.4 and v0.0.3 installations can update under **Settings › About › Software Update**. Docker deployments can switch to `ghcr.io/nsim-project/nsim:0.0.5` and run `docker compose pull && docker compose up -d`. For manual steps, see [Upgrade and Roll Back](/en/guides/deploy/upgrade/).
2. **Configuration and default port**: Relative to v0.0.4, no configuration keys are removed or renamed; only the opt-in Windows-only `windows_guard.experimental_disable_default_routes` key is added (default `false`, ignored on Linux), so existing `config.yaml` files work as-is. Deployments upgrading from v0.0.3 or earlier without an explicit `server.port` switch from default port `7575` to `6746`. The license terms are unchanged.
3. **Existing group-chat bots**: Group commands now enforce least privilege (chat allowlist plus admin list). Existing Telegram, Feishu, or QQ groups with commands enabled and no admins configured (including legacy Telegram `admin_id=0`) reply only to `/help` and setup guidance after upgrading until Admin IDs or OpenIDs are added under **Notifications**.
4. **Platform and safety boundaries**: **WeCom is not recommended as a primary login 2FA channel yet.** 32-bit builds (`armv7`, `armv6`, `386`, `windows/386`) continue omitting Feishu (the four new bot channels are available on all architectures). GSMA TS.43 ODSA remains experimental and submitting a carrier conversion or transfer may deactivate the source physical SIM.
5. **Post-upgrade checks**: Confirm `GET /ready` returns `status=ok`, `GET /api/system/info` reports `version=v0.0.5`, `secrets.state=ready`, and an empty `storage_warnings` array, then check notification channels (especially group admin lists), SIM registrations, SMS, and calling.

### Twelve Notification Channels and Interactive Bots

- **Four new pure-Go persistent bot channels** (experimental; verified in local simulation only and not yet verified against live platforms or physical hardware): WeCom AI Bot (`wecom_bot`, WebSocket), DingTalk (`dingtalk`, Stream), Discord (`discord`, Gateway v10, no privileged intents), and Slack (`slack`, Socket Mode). All four connect outbound from nSIM without requiring a public IP or reverse proxy. All twelve channels are ordered as seven interactive bot channels and five one-way outbound channels; see [Notification Channels](/en/reference/notification-channels/).
- **Updates to existing channels**: Telegram adds interactive keyboards, callback polling, and **Additional Admin IDs** (merged with positive `admin_id`); Feishu replaces the third-party SDK with a lightweight pure-Go client and Card JSON 2.0 callbacks; QQ improves ordering, pre-send validation, deduplication, and numbered menus; Bark adds **Continuous Call Ringing** (`call_ring`, off by default); Webhook adds **Include Verification Code in Metadata** (`include_otp_code`) and standardizes `timeout_ms` (`5000`) and `retry_max` (`3`, with `0` disabling retries); Email and PushPlus gain improved layouts.
- **Interaction safeguards**: Dangerous card, button, and form actions require 60-second two-step confirmation. Group replies expose only counts, status, masked summaries, and console links requiring sign-in (never SMS text, OTPs, full phone numbers, or ICCIDs). Quick SMS actions bind to the receiving SIM identity and invalidate after SIM switches or credential rotation. Device-level **Mark All Read** applies only to the current SIM.

### Windows Roaming Data Guard and Native IMS/VoLTE Preservation

- **Default roaming block and session-only manual consent**: On uniquely bound managed Windows WWAN adapters, roaming cellular data is blocked by default across auto-dial, startup roaming, mid-session roaming transitions, explicit data enablement, and IP rotation, while preserving voice, SMS, AT control, and saved normal Mobile Data preferences. Unbound or ambiguous adapters are never blindly disconnected and report a diagnostic notice.
- **Explicit allow and revoke**: Toggling **Mobile Data** no longer counts as roaming consent. Allowing roaming data requires explicit confirmation via **Allow Roaming Data** on the device page (API requires `network:write` plus `X-NSIM-Confirm` and `Idempotency-Key`; binds the current SIM identity and rolls back on dial failure) and can be stopped anytime via **Revoke Roaming Data** (`network:write`, no danger headers) without changing saved Mobile Data preferences. Temporary authorization is in-memory for the current run and SIM only—it clears immediately on exit/restart, SIM or eSIM change/removal, turning off **Mobile Data**, or enabling **Airplane Mode**. **Saving VoWiFi preference alone does not guarantee revoking** active roaming authorization; explicitly revoke or turn off **Mobile Data** to stop roaming data immediately.
- **Route protection and verification limits**: By default, nSIM monitors unauthorized OS auto-connects only on the bound WWAN adapter and sets a high metric (`Metric=5000`, deprioritization only; degrades visibly without Administrator privileges) without modifying global `WwanSvc`, the registry, firewall, or unmanaged adapters. An opt-in Administrator option `windows_guard.experimental_disable_default_routes` (default `false`) disables default routes on the single managed adapter and restores on disconnect or normal shutdown (not after forced termination or power loss). Protection applies only while nSIM is running, cannot cover OS auto-connect while stopped or waking from sleep, and **cannot guarantee zero roaming charges** (also disable auto-connect and data roaming in Windows Cellular settings). **The Windows roaming guard and experimental route option have passed local simulation tests only and have not yet been verified on physical Windows hardware.**
- **Native IMS/VoLTE preserved without automatic restore**: Windows does not support host-side VoLTE, so nSIM stops automatically disabling built-in IMS/VoLTE in modem firmware, reports host-side VoLTE as unsupported, and hides non-actionable VoLTE reconnect controls. nSIM **does not automatically restore** built-in IMS/VoLTE on modems previously disabled in firmware, and leaving firmware untouched does not by itself guarantee modem native calls will work (actual calling still depends on firmware state, carrier voice support, and matching WASAPI audio devices). See [Platform Support and Limitations](/en/reference/platform-support/).

### VoWiFi Recovery Stability, Connectivity, and Experimental ODSA

- **VoWiFi recovery stability window**: Auto-recovery resets its backoff ladder (`90s → 180s → 360s → 900s`) and rolling 6/hour quota only after 5 full minutes of continuous registration, reducing churn during short outages and removing startup egress races and serial shutdown delays.
- **Device and reader reliability**: Hardened MBIM live-session adoption with ownership checks; switched multi-reader startup to concurrent probing with persistent online, initializing, and offline states for registered readers, fixing false-offline status on empty eUICC or VoWiFi-off readers.
- **Experimental GSMA TS.43 ODSA client hardening**: Separated **Convert & Transfer** and **Redeem Token** target selection (preventing self-transfer, removing default preselection, probing EID read-only on demand for managed devices, allowing manual EID only for external devices) and added dedicated ODSA Entitlement carrier-config consumption with fallback (client capability only; live carrier support still depends on carrier configurations and carrier policies).

### Update Experience, Performance, Protocol Stack, and API Changes

- **Updates and UI**: Prevented repeat prompts for same or older versions; added a centered 180-second handoff status page during restarts; added in-memory page caching, three-part SMS cursor pagination, and weak ETag / `304` conditional GET support on allowlisted endpoints (keeping `Cache-Control: no-store`); fixed iOS Safari toggle animation and wide-screen search bar overlap.
- **Protocol stack, compliance, and size**: Upgraded `imsue` from `v0.4.28` to **`v0.5.1`** and bundled container `pcsc-lite` from `2.4.1` to **`2.5.5`** (`libccid` stays at `1.8.4`). Switched to independently verified official ITU-T E.118 EUM and root SKI tables, pure-Go Linux ALSA, and a lightweight pure-Go Feishu client, reducing binary sizes while shipping license and source-offer files in container images.
- **API and platform tiers**: OpenAPI `3.1.0` advances `info.version` to **`5.2.0`** (348 paths, 432 operations, 90 dangerous operations, 515 schemas), adding Windows roaming allow/revoke operations (`allowDeviceRoamingData`, `revokeDeviceRoamingData`), device `windows_guard` status fields, twelve-channel schemas, `ReaderRegistration.state`, and ODSA fields. Tier-1 platforms are Linux `amd64`/`arm64` and Windows `amd64`/`arm64`; experimental Tier-2 targets are verified mainly via cross-builds and container health checks rather than full physical modem testing.

## v0.0.4

Released: 2026-12-21

This release introduces unread call records with one-click Mark All Read and structured missed/rejected call classification, receiving-card operator icons and compact local phone numbers in SMS, per-SIM VoWiFi registration continuity monitoring, a new default port (`6746`) for fresh installations, an upgraded IMS stack (`imsue v0.4.28`), and broad cellular bearer and SIM-switch isolation hardening.

### Before You Upgrade

:::caution
Upgrading from v0.0.3 automatically migrates the database schema from **78 to 83** (`75 → 83` from v0.0.1). Older binaries cannot open the migrated database, and upgrading restarts the service and interrupts active calls and proxies, so export an [encrypted backup](/en/guides/deploy/backup-restore/) first.
:::

1. Eligible Linux and Windows v0.0.3 installations can update in **Settings › About › Software Update**. For Docker use `ghcr.io/nsim-project/nsim:0.0.4`.
2. Existing installations keep the `server.port` already set in `config.yaml`; fresh installations now default to port **`6746`**.
3. After startup, verify the version, master key health, SIM registrations, call records, and SMS threads.

### Unread Call Records and Call End Classification

- Added per-record read/unread tracking, unread counts, and **Mark All Read** for call history. See [Call Records and Recordings](/en/guides/calls/call-records/).
- Wired structured IMS call end causes: only explicit local rejections are marked rejected and read; ring timeouts, remote cancellations, local unavailability, and ICE/PRACK timeouts are accurately classified as missed and unread and trigger missed-call notifications.
- Unified record-scoped disambiguation when reading or deleting call recordings and transcripts sharing a call identifier.

### SMS Receiving-Card Operator Icons, Compact Numbers, and Cross-SIM Send Protection

- SMS thread rows, thread details, and Recently Deleted now show the receiving card’s operator icon across live modems, smart card readers, and switched-out eSIM profiles, with deterministic monogram fallbacks and full privacy-mask alignment.
- Compacted the receiving phone number on the second row of each SMS thread (full formatted number and device name remain on hover) and fixed full-text search jumps to use exact stored peer keys.
- Added SIM-bound send leases so outgoing SMS and retries abort before transmission if a SIM switch or identity refresh occurs.
- `GET /api/sms/contacts?device_id=all` without `imsi` now returns threads across all SIMs; specify a device or `imsi` for a single SIM, while `/api/sms/thread` with `device_id=all` still requires `imsi`.

### VoWiFi Registration Continuity Monitoring

- Added persistent per-SIM VoWiFi registration continuity tracking and stability summaries for individual devices and across all SIMs.
- Updated the OpenAPI specification to **5.1.0** (430 operations), adding read-only endpoints for per-device and all-SIM VoWiFi continuity history.
- Updated `nsim_device_vowifi_active` to reflect active verified registrations (counting connecting or dead tunnels as 0) and include managed smart card readers.

### Protocol Stack, Default Port, and Cellular Bearer Hardening

- Changed the default listen port for fresh installations from `7575` to **`6746`** and added safe read-only Markdown rendering for in-app release notes.
- Upgraded the IMS stack from imsue v0.4.20 to **imsue v0.4.28**, hardening multi-call hold, conference add/rollback, transfer rollback, Replaces call ownership, early video, and delayed-offer ICE concurrency.
- Hardened QMI, MBIM, and Windows WWAN bearer recovery alongside consecutive eSIM switch and smart card reader identity-verification isolation.

## v0.0.3

Released: 2026-12-14

This release adds native Windows builds for three architectures, tray and service operation, and in-app updates for eligible installations.

### Before You Upgrade

:::caution
Upgrading restarts nSIM and interrupts calls and proxies. [Export a backup](/en/guides/deploy/backup-restore/) first. Installations on v0.0.1 or v0.0.2 require a [manual upgrade](/en/guides/deploy/upgrade/#manual-upgrade).
:::

1. For Docker, switch the image to `ghcr.io/nsim-project/nsim:0.0.3`. For Linux binary and Windows installations, verify your architecture binary against `SHA256SUMS` from the same release before replacing it.
2. Upgrading from v0.0.2 keeps the database schema at **78** (data format generation **1**) with no schema migration. Upgrading directly from v0.0.1 automatically migrates schema 75 to 78.
3. After startup, check the version and **Software Update** status under **Settings › About**, confirm there are no master key or storage warnings under **Settings › Data & Backup**, and verify your SIMs, voice registration, SMS, and automations.

### Native Windows Builds (Three Architectures)

- Added standalone pure-Go (`CGO_ENABLED=0`) Windows builds for `windows/amd64`, `windows/arm64`, and `windows/386` with zero external runtime dependencies and no black console window (`-H=windowsgui`). See [Install on Windows](/en/guides/deploy/install-windows/).
- Added the Windows tray. First launch listens locally and opens the web UI. Launching again brings up the running instance.
- Added automatic Windows Service Control Manager (SCM) detection (no extra flag required) alongside `-no-tray` and `-console` flags; `nsim.exe probe` and CLI flags attach to the parent console only when stdout/stderr are not redirected.
- Added WinSCard readers and AT serial modems. Data requires a unique WWAN adapter match and native calls need matching WASAPI audio devices. The `windows/386` build omits Feishu notifications. See [platform limits](/en/reference/platform-support/).
- For desktop use, prefer a private NTFS folder such as `%LOCALAPPDATA%\nSIM`. Write access for other standard users disables in-app updates.

### In-App Auto-Updates Enabled Out of the Box

- Official builds verify update signatures and program digests from GitHub Releases.
- **Install Automatically When Idle** defaults to on after setup and license acceptance under `systemd`, `procd`, the Windows tray or a service.
- Windows supports automatic rollback after a failed 120-second health check. Manual rollback lasts up to 7 days or until the next update, whichever comes first.

### Wide-Screen Desktop Layout and UI Polish

- Unified wide-screen desktop layout and content width across all Settings categories, removing centered detachment on wide monitors and aligning split panes across 390–2560px viewports and classic Windows scrollbars.
- Fixed Settings child back-navigation and search return paths, live call and toast overlay stacking above modals, fullscreen video call fallback, centralized IME composition guards (including the Voice dialer), WCAG AA contrast, and ARIA screen-reader and keyboard focus behavior.

### Protocol Stack, API, and Runtime Improvements

- Upgraded the IMS stack from imsue v0.4.17 to **imsue v0.4.20**, hiding the external `evs-codec` subprocess console window on Windows and fixing 32-bit RTT timestamp arithmetic, download limit mapping, and registration/deregistration edge cases.
- Upgraded the external EVS codec to **evs-codec v0.2.2** with Windows 3-arch support, and added pinned Windows 3-arch archive and binary digests for `sing-box` `1.14.4`.
- Updated the OpenAPI specification from 4.1.0 to **5.0.0**, adding the shared-kernel MCP (HTTP and stdio) interface, `server.mcp_trusted_origins`, and Windows supervisor types, `auto_install_activation_pending`, and new reason codes in update status.
- The database schema remains at 78 (data format generation 1). If the master key cannot load, nSIM stops saving new credentials. Restore progress tracking and platform stability were improved.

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
- [eSIM](/en/guides/devices/esim/) checks the chip and space before installation and verifies that a profile is disabled before deletion. If unsure, check profiles and notifications first. [Carrier transfers](/en/guides/devices/esim-transfer/) may deactivate the source SIM. Cross-device activation checks both identities, the subscription and the transaction. Reader writes and cross-device workflows remain [experimental](/en/concepts/maturity/).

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
- In-app updates include signature and digest verification, migration rehearsal, idle checks and a 120-second trial. The previous version is kept for up to 7 days or until the next update. Restoring the database overwrites data added after the snapshot.

## v0.0.1

The first public release offers Linux binaries and Docker images, modem and USB reader management, SIM and eSIM management, SMS, calls, proxies, notifications, automations, and encrypted backups. Start with [Install with Docker](/en/guides/deploy/install-docker/) or [Install the Binary](/en/guides/deploy/install-binary/).
