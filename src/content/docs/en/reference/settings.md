---
title: Settings Overview
description: Meanings, valid ranges, and defaults for every category in the Settings page.
sidebar:
  order: 6
---

The **Settings** page (under **More** on mobile) organizes categories into four visual groups: Personal & Interface, Communication & Apps, Connections & Services, and System & Support. **Search Settings** at the top matches English titles, Chinese titles, and common aliases (such as `2FA`, `EVS`, or `Prometheus`). Notification channels and SMS forwarding rules live on the separate **Notifications** page rather than under **Settings**; see [Notification Channel Parameters](/en/reference/notification-channels/).

Press `/` in Settings to focus search. Use the highlighted terms and paths to pick a result.

## Account & Security

nSIM has a single administrator account whose username and password live in the `web` section of `config.yaml` (see [Configuration File](/en/reference/config-file/#web)).

| Setting | Description |
| --- | --- |
| **Password** | New passwords must be at least 8 characters and at most 72 bytes and cannot be the default password or identical to the username. Saving writes an encrypted hash back to `config.yaml`, signs out all other browser sessions immediately, and keeps the current device signed in |
| **Authenticator** | Standard 6-digit TOTP (30-second interval) with 10 one-time recovery codes generated on setup. Setting up, switching devices, regenerating recovery codes, or removing requires your current password; see [Enable Two-Factor Authentication](/en/guides/system/two-factor/) |
| **Verification Codes via Notifications** | Sends a one-time sign-in code to an enabled notification channel. **Valid For (Seconds)**: 30–1800 (default 300); **Max Attempts**: 1–10 (default 5). Saved to `config.yaml` |
| **Signed-in Devices** | Lists active sessions (browser/OS, source IP, last active time) and lets you click **Sign Out** on other devices. Sessions expire after 30 days of inactivity and extend automatically with use |

You can enable both **Authenticator** and **Verification Codes via Notifications** together. When both are active, sign-in asks for the authenticator code by default, with a **Use a Notification Code Instead** option.

### Failed Sign-in Lockout

| Rule | Details |
| --- | --- |
| What counts | Wrong passwords, wrong two-factor codes, and wrong current-password entries when changing passwords or configuring the authenticator (single global counter across usernames) |
| Lockout schedule | Locks starting on the 5th failure: 1 minute first, doubling each subsequent failure up to 30 minutes. Even the correct password is rejected while locked |
| Persistence and reset | Stored in the database and persists across restarts. Cleared automatically after one full successful sign-in, after 24 hours without failures, or manually from another signed-in device via **Unlock** (**Reset** when not yet locked) |

A separate per-IP in-memory rate limit also caps attempts at 10 per 2 minutes per source IP (cleared on restart). When accessing nSIM through a reverse proxy, set `server.trusted_proxies` so audit logs and rate limits see the real client IP; see [Put nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/).

## Appearance

Stored locally in the current browser only — changes do not affect other devices:

| Setting | Values | Notes |
| --- | --- | --- |
| **Appearance** | **Automatic**, **Light**, **Dark** | Applies immediately |
| **Language** | **简体中文**, **English** | Also serves as the default target language for caption translation |
| **Hide Numbers and Card IDs** | On / Off | Hides phone numbers, ICCID, EID, and IMSI directly across the UI without blurring (including the Dialer and eSIM download and batch import pickers); does not alter raw logs |

## Voice

Also reachable from **Voice › More › Voice Settings**.

| Setting or Subpage | Description |
| --- | --- |
| **Incoming Call Ringtone**, **Keypad Tones** | Per-browser preferences; follows the physical mute switch on iPhone |
| **Call Transcription** | Global transcription switch; requires configuring **AI Services** first — see [Transcribe Calls with AI](/en/guides/system/ai-transcription/) |
| **Call Screening** | Per-SIM allowlists and silence rules (experimental; IMS and modem calls matching a rule are currently marked and still ring); see [Screen Incoming Calls per SIM](/en/guides/calls/call-screening/) |
| **Call Recording** | Global recording toggle and recording file management; see [Call History and Recordings](/en/guides/calls/call-records/) |
| **Answer with Linphone** | Live start/stop for the SIP gateway, listen addresses and ports, QR setup, and push wake-up; see [Answer Calls with Linphone](/en/guides/calls/linphone/) |
| **EVS Codec** | External EVS voice codec switch, patent notice agreement, download, and removal; see [Enable the EVS Voice Codec](/en/guides/calls/enable-evs/) |
| **Voicemail** | View unplayed voicemail counts per SIM and edit voicemail numbers; see [Voicemail](/en/reference/advanced-call-features/#voicemail) |

## SMS & Yellow Pages

- **Settings › SMS**: Manages **SMS Blocking** and **SMS Templates**, with shortcuts to **Notifications › SMS Forwarding** and **Data Retention**.
- **SMS Translation** controls automatic translation of new messages and the target language. Translations send message text to the configured service. [SMS Push Language](/en/guides/sms/translate-sms/) works independently.
- **Settings › Yellow Pages**: Manages **Business Directory** and **Local Labels**; see [Identify Incoming Callers](/en/guides/calls/caller-id/).

## Managed Devices

| Setting | Description |
| --- | --- |
| **Region** | Country or region where the host runs, used for roaming detection and VoWiFi local direct routing; see [Local Direct](/en/concepts/vowifi-egress/#local-direct). Changing it does not immediately drop active VoWiFi tunnels — the UI prompts you to reconnect |
| **Public URL** | External address used in notification deep links and Linphone setup, such as `https://nsim.example.com` |
| **Default Terminal Profile** | Shared by modems and readers without overrides. Applies immediately to new connections and shows a reconnect notice when active VoWiFi/VoLTE sessions inherit the global default; saving a built-in profile clears the four custom fields. See [Set the External Terminal Identity](/en/guides/devices/terminal-identity/) |
| **Managed Devices** | Lists managed modems and card readers with links to each device page and **Stop Managing** |
| **Other Devices** | Lists newly connected unmanaged hardware where you can name and **Manage** or **Ignore** it, plus **Rescan**; see [Manage a Modem](/en/guides/devices/adopt-modem/) |
| **Ignored Devices** | Shown only when hardware has been ignored; provides **Stop Ignoring** |

Filter managed hardware by type, search by name or IMEI, and check total and offline counts.

## Proxy Kernel

Manages installation and runtime state of the external `sing-box` proxy kernel, used only by non-SOCKS5 nodes under **Proxy › Outbound Proxies** (inbound proxy instances do not use the kernel). See [Install the Proxy Kernel](/en/guides/proxy/install-proxy-kernel/) for setup and troubleshooting.

- **On-demand auto-download**: Downloads only when at least one enabled node requires the kernel, verifying the SHA-256 checksum against the official release or built-in checksum before saving and starting.
- **Runtime requirements**: Installed under `data/sing-box/` (the data directory must not be mounted `noexec`) and matched automatically to the host CPU architecture.

## AI Services

**Settings › Voice** controls call transcription. **Caption Translation** also serves SMS translation and on-demand [AI call summaries](/en/guides/calls/call-records/#generate-an-ai-call-summary) (saving changes affects all features sharing this service; SMS works without transcription, and call summaries require explicit confirmation each time and send text only, never audio). With no target specified, captions follow the interface language and SMS set to **Same as AI Service** uses Simplified Chinese. See [Transcribe Calls with AI](/en/guides/system/ai-transcription/).

| Provider | Protocol & Endpoint | Key Fields & Defaults |
| --- | --- | --- |
| **Live Recognition** | **Deepgram-compatible** or **OpenAI Realtime**; endpoint starts with `ws://` or `wss://` | **Endpoint**, **API Key** (optional for self-hosted services), **Model** (leave empty for server default), **Source Language** (leave empty to auto-detect) |
| **Full-Sentence Recognition** | OpenAI `/audio/transcriptions` compatible; enter endpoint through `/v1` | **Endpoint**, **API Key**, and **Model** required; **Source Language** auto-detects when empty. When using Full-Sentence Recognition alone, **Interim Result Interval** (seconds, default `0`) can be set, costing roughly 2.5× when enabled |
| **Caption Translation** | OpenAI `/chat/completions` compatible; enter endpoint through `/v1` | **Endpoint**, **API Key**, **Model**; **Target Language** follows UI language when empty; **Don’t Translate** accepts language codes such as `en, ja`; **Glossary** takes one `term → translation` pair per line |

Testing uses **Save & Test** for **Live Recognition** and **Save & Test (Billed)** for the other two because they invoke billed endpoints. **How It Works** at the top summarizes the active combination: "Shows live drafts, refined by full-sentence recognition", "Live recognition only", "Text appears after each sentence ends", or "Voice recognition not configured; calls will not be transcribed".

## API & Monitoring

| Setting | Description |
| --- | --- |
| **API Keys** | Prefixed with `nsk_`; **Valid For (Days)** accepts 1–3650 (leave empty for no expiry). Revoked keys move under **Revoked**. See [API Scopes](/en/reference/api-scopes/) |
| **API Docs** | Interactive docs at `/api/docs`, with OpenAPI specs at `/api/openapi.yaml` and `/api/openapi.json` |
| **Metrics** | Prometheus uses `/api/system/metrics` with a `system:read` key with no device restrictions. Choose **View Current Metrics** or **Copy prometheus.yml**. |

## GitHub Mirrors

Mirror prefixes can speed up GitHub downloads for the proxy kernel, Yellow Pages and software updates. See [Accelerate GitHub Downloads](/en/guides/proxy/github-mirror/).

- Moving or deleting a URL changes only the draft until you save.
- Accepts `https://` URLs only, up to 8 entries, with no `?` or `#`, no duplicates, and no loopback or LAN targets.
- `github_mirror` in `config.yaml` serves only as the initial value; once saved in the UI, the UI setting takes precedence.

## Data & Backup

### Backup, Restore & Scheduled Backup

Restoring restarts nSIM, interrupts calls and replaces the database. Configuration, keys and attachments may also change. Restored policies can trigger roaming charges. [Back up first](/en/guides/deploy/backup-restore/) and save recordings separately.

| Setting | Description |
| --- | --- |
| **Master Key** / **Storage Location** | Shown only when the master key is missing or has permission issues, or when the data directory is improperly mounted (not mounted from the host, single-file mount, or network file system), along with cause and fix |
| **Backup** | **Backup Password** applies only to this export. The encrypted package contains a database snapshot. Check the manifest for configuration, master key, MMS attachments and Visual Voicemail files. Save recordings separately |
| **Restore from Backup** | After clicking **Choose File**, enter the **Decryption Password**. **Upload and Verify** checks the archive without modifying live data; once verified, choose **Restore and Restart** or **Discard This Backup** |
| **Backup Schedule and Passphrase** | Enable or pause automatic backups live: frequency every 6 hours, 12 hours, daily, every 3 days, or weekly; keep 1–365 archives; **Encryption Password** required |
| **Database** | Shows **Database Size** and compaction status; displays **Manual Compaction Required** past the automatic threshold with a **Compact Database** action to reclaim space |

### Data Retention

Data older than its retention window is pruned automatically. Valid values are 0–3650 days, where `0` means forever; when non-zero, **Audit Log** requires at least 30 days. Shortening any period lists the affected items in a confirmation dialog before permanently deleting older records on save. Recordings also have a separate size cap of 2 GiB by default. When it is exceeded, older files are removed even if no age limit is set.

| Group | Items | Default |
| --- | --- | --- |
| **User Data** | **Messages**, **MMS Photos and Videos**, **Call History**, **Call Recordings**, **RCS Messages** | Forever |
| **Logs** | **Automation Run History** | 30 days |
| | **SMS Delivery Tracking**, **Call Transcripts**, **Audit Log**, **Blocked Messages** | 90 days |
| | **eSIM Notification History** | 180 days |

## Feedback & Logs

[Export a diagnostic bundle](/en/guides/system/diagnostics-bundle/) under **Settings › Feedback & Logs**. **Create GitHub Issue** appears only when **GitHub Encrypted** produced an encrypted file. For a plaintext result, keep the file local and choose **Regenerate Encrypted GitHub Bundle**. Changing the selection alone leaves the downloaded file unchanged. The shortcut prefills a summary. Attach the verified file manually. The bundle and flight record APIs require an `admin` key with no device restrictions.

## About

| Setting | Description |
| --- | --- |
| **Version** and **Build Time** | At the top of the page. You can copy the running version |
| **Updates & Support** | Opens **Software Update**, **Data Backup**, and **Export Diagnostic Bundle**. Find **Upgrade and Rollback Guide** under **Software Update › Update Options** |
| **Config Path** | Configured path to the loaded `config.yaml` (shown as a relative path when `-c` is omitted; on Windows or macOS desktop sessions, use **Open Data Folder** in the tray or menu bar to open the active data folder) |
| **Community**, **Channel** | User group and announcement channel links |
| **Host Environment & Self-Healing** | Shows whether the host supports automatic modem restart, USB reset, and USB port reconnect, plus kernel, runtime environment, USB hub, and QMI status |
| **License Terms**, **Third-Party Notices** | Current license agreement acceptance record, plus font, carrier logo, and open-source notices |

### Software Update

**Settings › About › Software Update** shows the update status and options for your installation. Official Linux, Windows and macOS builds check and verify releases from GitHub Releases. Standalone binaries can install updates after environment and permission checks. Mac apps need a [matching full update package](/en/guides/deploy/upgrade/#macos-app-updates). From v0.1.1, you can review all intervening release notes in English or Chinese. This page flags revoked releases and pauses their installation. Docker deployments show the Docker Compose command to [change images](/en/guides/deploy/upgrade/#manual-upgrade).

Success notifications default to off, while failures and automatic rollbacks always notify through alert channels. On supported supervised hosts (`systemd`, `procd`, Windows tray, Windows Service, and macOS LaunchAgent `cc.nsim.agent`), the defaults below take effect once initial setup and the current license terms are completed:

| Setting | Default and effect |
| --- | --- |
| **Check Automatically** | On. Turning it off also disables **Download Automatically** and **Install Automatically When Idle**. Manual checks remain available |
| **Download Automatically** | On when self-updates are supported. Downloads and verifies packages ahead of time. Turning it off leaves **Install Automatically When Idle** unchanged |
| **Install Automatically When Idle** | On by default (paused until initial setup and license terms are accepted; can be turned off anytime in the web UI or in the Windows tray / macOS menu bar menu). Standalone binaries require supervision as listed above. Mac apps must qualify for automatic updates. Installation restarts the service during the window and waits if calls, SMS activity, or active proxy connections are detected |
| **Install Window** | Server time, 03:00–05:00 by default. Can cross midnight. Automatic installs normally wait 48 hours after release. Manual installs bypass the delay. See [`auto_update`](/en/reference/config-file/#auto_update) |
| **Update Channel** | **Stable** by default, with **Beta** available |

Windows updates check actual NTFS write permissions and ACLs. Services must also be able to query, start and stop themselves. See [Recommended Installation Directory](/en/guides/deploy/install-windows/#recommended-installation-directory).

**Automatically Rolled Back** means the restored version is running. The failure notice names the attempted update.

**Version Rollback** appears only while a rollback point is available. After the health check, the previous version is retained for up to 7 days or until the next update. Rollback restarts nSIM, interrupts calls and proxies and may restore earlier configuration. Back up first. See [Roll Back to the Previous Version](/en/guides/deploy/upgrade/#roll-back-to-the-previous-version).

- With compatible database schema and format (`requires_db_rollback=false`), rollback from the UI keeps the current database, including messages received after the upgrade.
- When snapshot restoration is required, later changes won’t merge back in. The dialog shows the snapshot time, affected SMS and call counts, and where nSIM saves the current database separately; after rollback completes, **Software Update** continues showing a copyable **Pre-Rollback Database Preserved** path and keeps **Check for Updates** available.

## Developer Options

Disabled by default. Enabling it immediately exposes the following troubleshooting tools across all signed-in browsers:

| Tool | Location |
| --- | --- |
| **AT Terminal** | Device tab on the **Devices** page; see [Send AT Commands to a Modem](/en/guides/devices/at-command/) |
| **Signaling** | Subpage under **Diagnostics**; see [Signaling](/en/reference/diagnostics/#signaling) |
| **Frontend Records** | Subpage under **Diagnostics**, plus global shortcut `Ctrl+Shift+D` |
| Control plane switching & **Capability Matrix** | Device **Modem** tab and **Settings › Managed Devices** |

This switch controls only UI visibility and does not change API key permissions.
