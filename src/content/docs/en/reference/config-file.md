---
title: Config File
description: Quick reference for common config.yaml keys, all sections and defaults, command-line flags, and Docker environment variables.
sidebar:
  order: 1
---

`config.yaml` stores only settings required before startup. Everyday configuration — SIM policies, notification channels, proxy instances and nodes, automations, and similar settings — lives in the database and is managed through the web UI.

## Quick Reference

Most home-LAN and self-hosted setups only need a handful of keys:

| Key | Purpose | Example |
| --- | --- | --- |
| `server.port` | Listen address and port; defaults to `6746` (all interfaces). Bind loopback when using a local reverse proxy | `"127.0.0.1:6746"` |
| `server.trusted_proxies` | Trusted reverse proxy IPs / CIDRs so audit logs and rate limits see real client IPs | `["127.0.0.1", "::1"]` |
| `web.password` | Admin login password; leave empty to use the initial setup wizard, or preset a plaintext password | Empty or plaintext |
| `backup.dir` | Directory for scheduled backups; defaults to `data/backups`. Point to another disk or network share if available | `"/mnt/nas/nsim-backups"` |
| `upstream_proxy.allow_private_subscription` | Allow fetching proxy subscription converters on localhost or LAN; defaults to `false` | `true` |
| `sip_gateway.listen` | LAN or VPN IP addresses for Linphone and other SIP clients | `["<host-ip>"]` |

## Location, Reloading, and Permissions

| Item | Details |
| --- | --- |
| Path | In Docker deployments, `config/config.yaml` under your Compose directory (`/app/config/config.yaml` inside the container). In binary deployments, set by `-c` (defaults to `config/config.yaml` in the working directory; on Windows read-only folders, falls back to `%LOCALAPPDATA%\nSIM` or `%ProgramData%\nSIM`; on macOS without `-c`, uses the working directory when non-root and writable or already containing `config/config.yaml`, and otherwise defaults to `~/Library/Application Support/nSIM` for LaunchAgent, `/`, read-only folder, or `*.app` launches). Check **Config Path** under **Settings › About** for the configured path (relative when `-c` is omitted; on Windows or macOS desktop sessions, choose **Open Data Folder** in the tray or menu bar to open the active data folder directly). |
| Format and reload | YAML format; omitted keys take default values. Manual edits take effect after restarting nSIM (except items that support live updates from the UI). |
| Unknown keys | Misspelled or unrecognized keys are logged with their full path to stderr and `logs/app.log` at startup without blocking startup. |
| Permissions | Contains your login password and backup password. Restrict access to the user running nSIM (e.g., `600`), while keeping both the file and its parent directory writable by the nSIM process (creating the admin account, changing passwords, managing devices, and configuring the SIP gateway write back to this file). |

## Config File vs. Web UI Precedence

The following settings take their initial values from the configuration file. **Back up any custom profile fields you want to keep before saving a built-in default in the UI.**

| Config Key | Web UI Entry | After Editing in UI |
| --- | --- | --- |
| `web.password`, `web.two_factor` | Initial setup wizard, **Settings › Account & Security** | Written back to `config.yaml` (passwords are stored as encrypted hashes) |
| `devices`, `readers`, `ignored_*` | **Settings › Managed Devices**, the **Modem** or **Card Reader** tab in device details, network selection | Written back to the configuration file |
| `vowifi.device_profile` | **Settings › Managed Devices › Default Terminal Profile** | Saving a built-in profile writes it to the file and clears `manufacturer`, `model`, `android_version`, and `build` |
| `sip_gateway` | **Settings › Voice › Answer with Linphone** | Applies immediately without restart and writes back to `config.yaml` |
| `backup` (except `dir`) | **Settings › Data & Backup › Backup Schedule and Passphrase** | Applies immediately and saves to the database; matching keys in `config.yaml` are no longer read. `backup.dir` always comes from `config.yaml` |
| `github_mirror` | **Settings › GitHub Mirrors** | Saves to the database; the `github_mirror` section in `config.yaml` is no longer read |

The following settings live only in the database or browser and have no configuration keys.

- [SIM policies](/en/reference/card-policy/), region and public URL, appearance and interface language.
- Notification channels, inbound proxy instances and outbound proxy routing, node subscriptions, SMS forwarding, blocking and templates, translation preferences and push language (site-wide safety and resource boundaries live under [`upstream_proxy`](#upstream_proxy) and [`inbound_proxy`](#inbound_proxy) below).
- Routine software update preferences, automations, retention periods, API keys, authenticator setup, EVS enablement and license consent.

## Data and Log Directories

All paths are relative to the active working directory (`/app` in Docker, or the separated data directory on Windows/macOS when applicable) and cannot be relocated individually. `data/` must reside on a local POSIX filesystem (such as ext4, xfs, or btrfs on Linux; local APFS recommended on macOS), or a local NTFS volume with persistent ACLs on Windows — never on FAT32, exFAT, NFS, or SMB.

| Path | Contents |
| --- | --- |
| `data/nsim.db` | Main database (devices, SIM policies, SMS, call history, etc.) |
| `data/secrets/master.key` | Master key encrypting stored credentials (`0600`); if lost, encrypted credentials in the database cannot be recovered |
| `data/backups/` | Default directory for scheduled automatic backups |
| `data/mms/`, `data/vvm/` | MMS attachments and visual voicemail files |
| `data/sing-box/`, `data/evs-codec/` | Auto-downloaded proxy kernel and EVS codec binaries (excluded from backups; disk must not be mounted `noexec`) |
| `data/carrierconfig/`, `data/operator-icons/` | Cached carrier parameters and on-demand carrier logos (excluded from backups) |
| `logs/app.log` | Current day's runtime log, pointing to `logs/app-<date>.log` |
| `logs/flight/` | Local flight records saved automatically on errors or manually (unredacted, rotated automatically) |

## server

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `port` | Web UI listen port or address. Use `6746` or `":6746"` for all interfaces, or `"127.0.0.1:6746"` for localhost only. | `6746` | Docker healthcheck reads this automatically, so changing the port needs no extra healthcheck config. |
| `trusted_proxies` | Reverse proxy IPs / CIDRs trusted to supply `X-Forwarded-For` and `X-Real-IP`, e.g., `["127.0.0.1", "::1"]`. | `[]` | Recommended behind Nginx, Caddy, or Tailscale Serve; see [Put nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/). |
| `mcp_trusted_origins` | Trusted browser origins allowed to access the MCP endpoint (scheme, host, and non-default port, e.g., `["https://console.example.com"]`). | `[]` | Defaults to loopback origins or clients without an `Origin` header; set the browser-facing HTTPS origin when terminating TLS at a reverse proxy. |
| `debug` | Enable debug-level logging. | `false` | Enable temporarily while troubleshooting. |
| `debug_domains` | Comma-separated protocol stack debug domains enabled at startup (`all` enables every domain). | Empty | Use only when debugging startup issues; during runtime, toggle domains in **Diagnostics › Logs**. Clear when finished. |

## web

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `username` | Administrator username. | `admin` | Change as needed. |
| `password` | Administrator login password; accepts plaintext and is rewritten as a hash once changed via the wizard or UI. | Empty | Leave empty to complete setup in the browser wizard; for unattended deployments, preset a plaintext password before first start. If forgotten, delete this line or set a new plaintext value and restart. |
| `two_factor.enabled` | Enable login verification codes via notification channels. | `false` | Configure directly in **Settings › Account & Security**. |
| `two_factor.channel` | Channel name used for login verification codes (e.g., `telegram`, `bark`, `email`). | Empty | Configure the channel under **Notifications** first. |
| `two_factor.code_ttl_seconds` | Verification code validity period (seconds). | `300` | Usually left at default. |
| `two_factor.max_attempts` | Maximum attempts per login. | `5` | Usually left at default. |

When `password` is empty or still set to the default `admin`, nSIM treats the administrator account as uninitialized and opens the initial setup wizard (see [Complete Initial Setup](/en/guides/deploy/first-login/)). Deleting the `password` line and restarting returns to this state: all browser sessions are invalidated, while API keys and authenticator enrollment remain intact. See [Cannot Open UI or Sign In](/en/troubleshooting/login-and-access/).

## devices

Modem firmware changes made during management persist after you stop managing it. The `devices` list starts empty and records identity and policy for managed modems. nSIM finds the device by IMEI at startup, so no `/dev` path is needed.

**Changing the modem connection method, USB transport mode, proxy, or active eSIM channel may interrupt calls and data.** Online devices reconnect. Offline devices apply changes on startup. Linux uses matching kernel drivers or userspace USB; Windows supports either an AT serial port + WWAN adapter or WinUSB userspace USB; macOS uses userspace USB. See the [platform comparison](/en/reference/platform-support/).

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `id` | Device ID linking SMS and call history. | Model + last 4 IMEI digits | Do not change after creation. |
| `name` | Display name in the UI. | Empty | Can be changed anytime. |
| `modem_imei` | Modem IMEI used to identify the hardware at runtime. | None | Required when adding manually. |
| `terminal_profile` | External profile for this modem. | Empty | Inherits the global default unless you specify a built-in profile ID. |
| `terminal_imei` | Your own backup IMEI. | Empty | Used only for external protocols. Local device identification stays the same. |
| `device_backend` | Control plane: `at`, `qmi`, or `mbim`. Windows may detect `mbn` automatically. It is not a valid setting here. | `at` | Prefer switching in the UI; `qmi` / `mbim` must match the modem's actual driver. |
| `disable_public_ip_redial` | Disable automatic redial recovery after consecutive public IP probe failures. | `false` | **Set to `true` for private-APN or zero-rated SIMs** that cannot reach the public internet, preventing a redial every 30 minutes. |
| `operator_selection_mode` | Network selection mode: `automatic` or `manual`. | `automatic` | Prefer editing on the device's status page. |
| `operator_selection_plmn` | PLMN code for manual selection (e.g., `"46001"`). | Empty | Applies only when `manual`. |
| `operator_selection_rat` | Radio access technology lock for manual selection: `gsm`, `wcdma`, `lte`, or `nr5g`. | Empty (any) | Applies only when `manual`. |

<details>
<summary>Low-level transport and troubleshooting keys (rarely changed)</summary>

| Key | Purpose | Default |
| --- | --- | --- |
| `esim_transport` | Empty, `at`, `qmi`, or `mbim`. An explicit `device_backend` takes precedence | `at` |
| `qmi_transport` | QMI control port mode: `auto` (prefer `qmi-proxy`, fall back to direct), `proxy` (`qmi-proxy` only), or `direct` (direct access; disables QMI eSIM channel) | `auto` |
| `qmi_use_proxy` | Still open the QMI control port via `qmi-proxy` when `device_backend: at` (recommended when managing eSIM on an AT-backend modem) | `false` |
| `qmi_proxy_path`, `qmi_proxy_executable` | `qmi-proxy` socket name and binary path (adjust if your distro installs it elsewhere) | Empty (`/usr/libexec/qmi-proxy`) |
| `mbim_transport` | MBIM control port mode: `auto`, `proxy`, or `direct` | `auto` |
| `data_plane_mode` | Data path: `native` or `qmap` (kernel host-side VoLTE requires `qmap`, changing the interface from `wwan*` to `qmimux*`; switched automatically by SIM policy, while userspace USB QMI uses QMAP natively) | `native` |
| `usb_transport_mode` | Per-device USB transport override: `""` (inherit global `usb.transport_mode`), `auto`, `kernel`, or `userspace` | Empty (inherit `usb.transport_mode`) |
| `at_sidecar` | Keep an AT side channel open in QMI/MBIM mode for call audio and vendor commands | `true` |
| `esim_switch.*` | Low-level eSIM switch settings (`use_refresh_true`, `event_gated_converge`, `radio_cycle`, `reinit_window_ms`, `nas_attach_timeout_ms`); see the 4-state readiness-event table below | `false` / `0` (12 s event window active) |
| `proxy_port` | Reserved for display. The **Proxy** page stores actual instance ports, authentication, and quotas in the database and ignores this field | `0` |
| `baud_rate`, `data_bits`, `stop_bits`, `parity` | Saved for reference only. The serial port always uses 115200/8N1 | `115200` / `8` / `1` / `N` |

On modems supporting SIM readiness checks, `esim_switch.event_gated_converge` and `esim_switch.reinit_window_ms` interact as follows:

| `event_gated_converge` | `reinit_window_ms` | Post-Switch Readiness Event Behavior |
| --- | --- | --- |
| `false` | `0` | Enabled with the default 12-second (`12000` ms) event wait window |
| Any | Positive (`> 0`) | Enabled with the custom `reinit_window_ms` event wait window |
| `false` | Negative (`< 0`) | Event-gated waiting disabled (falls back to polling) |
| `true` | Non-positive (`<= 0`) | Enabled with the default 12-second (`12000` ms) event wait window |

</details>

## readers

Managed USB smart card readers, normally added via **Settings › Managed Devices**.

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `id` | Card reader device ID derived from the card identifier. | `rd-` + trailing card ID | Do not change after creation. |
| `name` | Display name in the UI. | Empty | Can be changed anytime. |
| `card` | Card identifier: EID for eSIM cards, ICCID for regular SIMs. | None | Identity follows the card, so moving the card to another reader keeps the same device. |
| `terminal_profile` | External profile for this reader. | Empty | Choose a built-in profile or leave empty to inherit the global default. |
| `imei` | Your own backup IMEI. | Empty | Keep `card` for identification. Modems use `terminal_imei` instead. |

## ignored_modems and ignored_readers

Written automatically when you click **Ignore** under **Settings › Managed Devices**. nSIM neither manages nor opens ignored hardware (an already-managed device cannot also be ignored).

- `ignored_modems`: List of modem IMEIs (matched by the first 14 digits) — useful for modems reserved for other software on the host.
- `ignored_readers`: List of reader names (matching the UI) — useful for hiding non-SIM smart card devices such as YubiKeys.

## vowifi

Enabling VoWiFi is controlled per SIM in [SIM Policy](/en/reference/card-policy/). This section configures only the handset profile and external EVS codec path.

**Saving a global built-in profile in the UI clears the four custom fields below.** Back them up first. A device-specific profile takes precedence, followed by a complete global custom profile and finally the global built-in profile.

A backup IMEI must contain 15 digits, pass the Luhn check, and contain at least one nonzero digit. If blank, nSIM derives it from the profile TAC and current SIM identity. Without a usable TAC, choose another profile or supply a backup IMEI. Invalid values never fall back to the hardware IMEI. Changes take effect on reconnection. See [Set the External Terminal Identity](/en/guides/devices/terminal-identity/).

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `device_profile.profile` | Global built-in profile ID, with 34 choices. | `iphone18promax` | An unknown name produces a warning and selects the default. |
| `device_profile.manufacturer` / `model` / `android_version` / `build` | Custom handset identity fields. | Empty | All four must be set together to take effect; otherwise the built-in profile is used. |
| `evs_codec_path` | Local path to an external `evs-codec` binary (overrides auto-download; applies to both VoWiFi and host-side VoLTE). | Empty (auto-download) | For offline hosts or custom builds. You still need to enable it under **Settings › Voice › EVS Codec**; see [Enable EVS Codec](/en/guides/calls/enable-evs/). |

## sms

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `suppress_binary` | Drop binary control SMS addressed to the SIM card itself. | `false` | Off by default to avoid misclassifying and dropping normal messages. |

## esim

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `qmi_transport_mode` | Low-level QMI eSIM access mode: `shared_mux` (reuse primary connection) or `legacy_separate` (separate `qmi-proxy` connection). | `shared_mux` | Fall back to `legacy_separate` only as a workaround for QMI eSIM switching compatibility issues; restart required. |

## odsa

Site-wide host allowlists for GSMA TS.43 Carrier eSIM Transfer (ODSA), editable only in `config.yaml` (restart required). Both lists default to empty and do not affect standard EAP-AKA transfers or cross-device transfer tokens. Configure them only when enabling interactive 302 OIDC sign-in or trusting additional carrier WebSheet hosts.

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `oidc_callback_allowed_hosts` | Trusted hosts allowed for interactive 302 OIDC callbacks (bare hostname or `host:port`, without scheme, path, or wildcards; `:443` matches default HTTPS). | `[]` | Leave empty to keep interactive external OIDC sign-in disabled by default. |
| `websheet_trusted_hosts` | Explicitly trusted carrier WebSheet hosts (bare hostname or `host:port`, without scheme, path, or wildcards; `:443` matches default HTTPS). | `[]` | Leave empty to trust no extra hosts beyond signed carrier endpoints. |

## usb

Controls modem USB access and WinUSB selective suspend on Windows. By default, nSIM selects the transport and QMAP version automatically and leaves WinUSB power settings unchanged. Restart to apply changes. **Switching an active Linux modem to `userspace` detaches its OS kernel driver and interrupts active calls, mobile data, and proxies on that modem.**

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `transport_mode` | Global USB transport mode: `auto`, `kernel`, or `userspace`. | `auto` | `auto` keeps already-bound Linux kernel drivers (`qmi_wwan`, `cdc_mbim`, `option`) and uses userspace USB only for unbound Linux modems or supported vendor interfaces on Windows (WinUSB) and macOS (never touching USB audio interfaces). `kernel` forces OS kernel drivers only as an immediate fallback. `userspace` prefers userspace USB AT/QMI/QMAP/MBIM. Can be overridden per modem via `devices[].usb_transport_mode`. |
| `qmap_version` | Userspace USB QMAP multiplexing version: `auto`, `v1`, or `v5`. | `auto` | `auto` defaults to `v1` and can negotiate `v5` when needed. If firmware rejects `v5`, nSIM retries `v1`. |
| `winusb_auto_suspend` | WinUSB selective suspend on managed Windows modems (`v0.1.1+`) | `system` | `system` leaves the driver policy alone. `enabled` allows idle suspend and `disabled` asks the driver to prevent it. Windows may ignore the request. |
| `winusb_suspend_delay_ms` | Idle delay in milliseconds (`v0.1.1+`) | `0` | Zero keeps the driver’s delay. Only `enabled` accepts a nonzero value. |

## usb_recovery and recovery

Hardware recovery may interrupt calls and data. nSIM can rebuild connections or soft-restart a modem. Linux may also allow USB resets and hub port cycling depending on host support. Windows lacks both. OrbStack disables both and uses USB reattachment, which can interrupt healthy modems too. See **Settings › About › Host Environment & Self-Healing**.

The Linux Docker example already mounts `/sys/devices:/hostsys/devices`. Pairing it with `/hostsys` below covers only USB port recovery and autosuspend writes. It does not allow QMI mode changes or QMAP setup. Port recovery needs visible, writable port controls, usually on Linux 6.0 or later.

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `usb_recovery.disabled` | Disable USB port reconnect recovery. | `false` | Keep enabled unless troubleshooting. |
| `usb_recovery.sysfs_write_root` | Alternate root path for writing sysfs. | Empty (writes `/sys` directly) | Set to `/hostsys` in Docker (with `/sys/devices:/hostsys/devices` mounted); leave empty for binary installs. |
| `recovery.disabled` | Disable all hardware-level recovery steps (automatic modem restart, USB reset, USB port reconnect); connection rebuilds and alerts continue. | `false` | Set to `true` if you never want automatic hardware resets. |
| `recovery.profile` | Reconnect wait profile: `auto` (uses `aggressive` on single-modem hosts), `standard`, or `aggressive`. | `auto` | Set to `standard` if you prefer standard pacing on a single-modem host. |
| `recovery.soft_reboot.unknown_model` | Soft-reboot behavior for unlisted modem models: `alert` (notify only) or `at_cfun` (send restart command). | `alert` | Set to `at_cfun` once you confirm an unlisted model reboots cleanly. |

<details>
<summary>Recovery timing and quota tuning (rarely changed)</summary>

| Key | Purpose | Default |
| --- | --- | --- |
| `recovery.probe_failure_threshold` | Consecutive probe failures (1 per minute) before starting a connection rebuild | `3` |
| `recovery.stable_clear_minutes` | Minutes of healthy operation required to reset failure counters | `10` |
| `recovery.max_ineffective` | Stop using a recovery step after this many consecutive ineffective attempts | `2` |
| `recovery.max_defer_minutes` | Maximum deferral while the device is busy (on a call, switching eSIM, sending/receiving SMS, or active proxy traffic) or the USB bus is active (minutes) | `30` |
| `recovery.bus_quiet_seconds` | Seconds without USB plug/unplug events required before running a hardware recovery action | `15` |
| `recovery.unknown_max_minutes` / `suppress_max_minutes` / `notify_min_interval_minutes` | Timeout before identity/scan alerts, probe suppression cap, and minimum interval between identical **Needs attention** notifications (minutes) | `10` / `10` / `60` |
| `recovery.autosuspend_guard_disabled` / `speed_alert_disabled` | Disable automatic USB autosuspend guard for modems / disable slow external USB hub alerts | `false` / `false` |
| `recovery.rebuild.{max,window_minutes,verify_seconds}` | Connection rebuild quota, window, and verification period | `3` / `30` / `180` |
| `recovery.soft_reboot.{disabled,max,window_hours,verify_seconds}` | Automatic modem restart toggle, quota, window, and verification period | `false` / `2` / `6` / `300` |
| `recovery.usb_reset.{disabled,max,window_hours,verify_seconds}` | Single-device USB reset toggle, quota, window, and verification period | `false` / `2` / `6` / `180` |
| `recovery.port_toggle.{disabled,missing_grace_seconds,max_per_episode,cooldown_seconds,verify_seconds}` | Single-port USB reconnect toggle, missing-device grace period, per-episode cap, cooldown and verification period | `false` / `180` / `3` / `300` / `120` |

</details>

## log

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `format` | Log encoding: `text` or `json`. | `text` | Switch to `json` for structured log collectors. |
| `stdout` | Mirror logs to standard output. | `true` | Set to `false` on binary deployments if you do not want duplicate copies in both journald and `logs/`. |
| `max_age_days` | Retention period in days for `logs/app-*.log` (built-in daily rotation; do not use `logrotate`). | `30` | Adjust as needed. |
| `access_log` | Log every HTTP request (failed requests are always logged even when off). | `false` | Enable temporarily when debugging API requests. |

## backup

Automatic scheduled backups. Configure directly in **Settings › Data & Backup › Backup Schedule and Passphrase** for live updates; once saved in the UI, all fields except `dir` are read from the database. See [Backup and Restore](/en/guides/deploy/backup-restore/).

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `enabled` | Enable scheduled automatic backups. | `false` | Recommended. |
| `interval_hours` | Backup interval in hours; the first backup runs after one interval following startup. | `24` | Adjust as needed. |
| `keep` | Maximum backups retained; older copies are deleted automatically. | `7` | Adjust as needed. |
| `dir` | Backup destination directory. | `data/backups` | Point to a separate disk or network share to protect against disk failure. |
| `passphrase` | Encryption password for scheduled backups (encryption is mandatory). | Empty | **Required when scheduled backups are enabled**; if left empty, status stays **Paused** and no backups are written. Backups cannot be decrypted if the password is lost. |

## upstream_proxy

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `allow_private_subscription` | Allow importing from a **Subscription URL** that resolves to localhost or private ranges (`127.0.0.1`, RFC 1918 LANs, shared carrier-grade NAT address space, etc.). Does not affect nodes or DNS servers inside a subscription pointing to LAN addresses. | `false` | Blocked by default (SSRF protection). Set to `true` if you run a local or LAN subscription converter (config file only). |

## inbound_proxy

Inbound proxy instances (listen port, authentication, rate limits, data quotas, and bound device) are managed under **Proxy › Inbound Proxies** and stored in the database. This section sets site-wide outbound target boundaries and SOCKS5 UDP resource limits shared by all inbound proxy instances and can only be edited in `config.yaml`. Restarting nSIM interrupts active calls and proxy connections, so edit when idle and restart to apply.

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `block_private_targets` | Block inbound proxy connections targeting localhost (including `localhost` and `*.localhost`), private LANs, shared carrier-grade NAT / Tailscale (`100.64.0.0/10`), cloud metadata endpoints (including `169.254.169.254` and Azure `168.63.129.16`), NAT64 (`64:ff9b::/96`), and 6to4 (`2002::/16`). Private carrier DNS servers assigned to the modem on port `53` are allowed automatically. | `true` | Set to `false` only when a private or enterprise APN SIM genuinely needs to reach private network addresses over cellular data. Upstream Fake-IP destinations (`198.18.0.0/15`) are always rejected regardless of this setting. |
| `block_smtp` | Block inbound proxy connections to standard SMTP ports (`25`, `465`, and `587`). | `true` | Enabled by default so outbound mail traffic over cellular data does not trigger carrier SIM suspension; set to `false` only when intentionally required. |
| `max_udp_assocs` | Maximum concurrent `UDP ASSOCIATE` sessions allowed per SOCKS5 inbound proxy instance. | `128` | `0` uses `128`, preventing bursts of QUIC or UDP sessions from exhausting host ephemeral ports. |
| `udp_idle_timeout_seconds` | Idle timeout in seconds for reclaiming inactive SOCKS5 `UDP ASSOCIATE` sessions and remote UDP flows. | `60` | `0` uses `60`; active packet traffic refreshes the timeout, and idle sessions release ephemeral ports automatically. |

## sip_gateway

Allows Linphone and other SIP clients to connect. Configure live under **Settings › Voice › Answer with Linphone**; see [Answer Calls with Linphone](/en/guides/calls/linphone/). Account secrets and push credentials are stored in the database.

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `enabled` | Enable the SIP gateway. | `false` | Enable when answering calls with a SIP client. |
| `listen` | List of private or VPN listen IPs; `0.0.0.0` and `::` are rejected. | `[]` | Required when enabled. |
| `sip_port` | SIP signaling port (UDP and TCP). | `5060` | Change if the port is already in use. |
| `rtp_port_min`, `rtp_port_max` | Voice media port range. | `31000`, `31999` | Adjust for port conflicts or firewall rules. |
| `advertise_host` | Server address written into SIP client provisioning configs. | Empty (first entry in `listen`) | Set if clients connect through a different IP or hostname. |

For TLS, PBX trunks, push wake-up or voicemail with live pickup, set the environment variable `NSIM_SIPGW_PBX_CONFIG` to the absolute path of a separate JSON file with `"version": 1`. Ordinary Linphone setup needs no extra file. Keep referenced files under the same directory tree without symlinks. On Linux and macOS use `700` for directories and `600` for files. Save these files separately when migrating.

## yellow_pages

Business directory for identifying incoming calls and SMS. All lookups happen locally; downloading the directory never uploads phone numbers.

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `directory_enabled` | Automatically download and periodically update the directory (cached data keeps working when disabled). | `true` | Disable on offline hosts or if you do not want automatic updates. |
| `directory_urls` | Custom download URLs tried in order. | Empty (built-in URLs) | Set when hosting your own mirror. |
| `refresh_hours` | Update interval in hours. | `168` | Usually left at default. |

## github_mirror

Public GitHub mirror prefixes used when downloading the proxy kernel and Yellow Pages directory. Once saved under **Settings › GitHub Mirrors**, the UI setting takes precedence. See [Accelerate GitHub Downloads](/en/guides/proxy/github-mirror/).

| Key | Purpose | Default |
| --- | --- | --- |
| `enabled` | Enable download mirrors (when off, connects directly to GitHub) | `true` |
| `prefixes` | List of mirror prefixes, e.g., `https://example.com/` | Empty (built-in list) |

## carrier_config

Downloads carrier parameters and carrier logos on demand (sends only public network codes or icon hashes — never ICCIDs or phone numbers) and caches them locally for offline use.

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `urls` | Custom download URLs tried in order. | Empty (`https://carrier.nsim.cc/`) | Set when hosting your own mirror. |
| `refresh_hours` | Update check interval in hours. | `168` (7 days) | Usually left at default. |
| `runtime` | `new` uses downloaded and cached carrier parameters; `legacy` uses built-in defaults only. | `new` | Switch to `legacy` only as a temporary fallback if downloaded parameters cause an issue. |

## auto_update

Official Linux, Windows, and standalone macOS releases embed both official Ed25519 verification keys (`rel-2026-01` and `ch-2026-01`) and check GitHub Releases (`nsim-project/nsim-release`) out of the box. This section controls whether this deployment can update itself, where it checks, and how it starts the new binary. Change these keys only in `config.yaml` and restart. Neither the web console nor the API can edit them.

The database stores **Check Automatically**, **Download Automatically**, **Install Automatically When Idle**, **Install Window**, **Update Channel**, and **Notify After Automatic Update**. Adjust them in [Settings › About › Software Update](/en/reference/settings/#software-update) (or toggle **Auto-Update** in the Windows system tray or macOS menu bar menu). On supported supervised hosts (`systemd`, `procd`, Windows tray, Windows Service, and macOS LaunchAgent `cc.nsim.agent`), all three automatic switches default to on once initial setup and the license terms are completed. Turn off **Install Automatically When Idle** anytime to control restarts manually. Windows checks NTFS permissions on the installation directory. Standalone macOS builds check ownership and write permissions. Terminal launches require manual installation through the web UI. Eligible Mac apps need a matching [full update package](/en/guides/deploy/upgrade/#macos-app-updates) in the target release.

| Key | Default | Effect |
| --- | --- | --- |
| `disabled` | `false` | Set to `true` to disable manual and automatic online checks and in-app self-updates. |
| `manifest_base_url` | Empty | Base URL for manifests and channel information. Defaults to GitHub Releases (`nsim-project/nsim-release`). Changing it leaves the built-in verification keys unchanged. |
| `check_interval_hours` | `6` | Automatic check interval, 1–168 hours. Actual intervals vary by up to 10% in either direction. |
| `soak_hours` | `48` | Wait 0–336 hours after publication before automatic installation. `0` removes the wait. Manual installation is unaffected. |
| `layout` | `auto` | `auto` detects the installation layout. `flat` replaces the binary directly (e.g. `/opt/nsim/nsim`). `symlink` switches the `nsim-current` symbolic link. |
| `allow_in_container` | `false` | Normally replace the image. Set to `true` only for system containers such as LXC where you manage the binary yourself. All other self-update requirements still apply. |
| `exec_path` | Empty | Restart path after updating. Leave empty to run the binary or its symlink directly, or supply a wrapper script path. |

## windows_guard

Applies only to uniquely bound managed Windows WWAN interfaces on native Windows installations (ignored on Linux, macOS, and WinUSB userspace USB modems); restart nSIM after editing. By default, nSIM raises the interface metric (`Metric=5000`) on a uniquely matched managed WWAN adapter to deprioritize host cellular traffic (not hard isolation; degrades visibly without Administrator privileges) without touching the registry, firewall, global `WwanSvc` service, or unmanaged adapters.

| Key | Purpose | Default | Notes |
| --- | --- | --- | --- |
| `experimental_disable_default_routes` | When running with Administrator privileges, disables default routes on the single managed WWAN interface and restores the previous value on disconnect or normal shutdown. | `false` | Experimental and not yet verified on physical Windows hardware (including compatibility with card-bound egress). From `v0.1.1`, nSIM rechecks the SIM, adapter and settings on startup after an unexpected exit. It only undoes changes it can verify as its own. |

## Command-Line Flags and Subcommands

| Flag or Subcommand | Purpose | Default |
| --- | --- | --- |
| `-c <path>` | Path to the config file (relative to the working directory). | `config/config.yaml` |
| `-backend-only` | Run only the API server without serving the web UI. | Off |
| `-healthcheck` | Probe `/ready` using `server.port` from the config selected by `-c`, exiting 0 when ready (used by Docker healthcheck). | Off |
| `-reset-secrets` | Run while nSIM is stopped to regenerate a lost master key and clear credentials that can no longer be decrypted (requires typing a confirmation phrase). See [Cannot Open UI or Sign In](/en/troubleshooting/login-and-access/). | Off |
| `-no-tray` | Windows and macOS: disable the Windows system tray or macOS menu bar icon while running in a user session. | Off |
| `-console` | Windows and macOS: attach to the parent console for log output and disable the system tray or menu bar icon. | Off |
| `probe [--active] [--json] [--out <file>] [--timeout <duration>] [--sys-root <path>] [--proc-root <path>]` | Read-only, redacted hardware probe subcommand that scans modems, card readers, and drivers without needing a config file or database. See [Supported Modems and Hosts](/en/reference/supported-modems/#detecting-hardware-with-nsim-probe). | Passive read-only mode |

When launched by the Windows Service Control Manager (SCM), nSIM detects service mode automatically and disables the tray with no extra CLI flag; see [Running as a Windows Service](/en/guides/deploy/install-windows/#running-as-a-windows-service).

On Windows, `nsim.exe` also provides an elevated pre-lock driver helper subcommand `nsim.exe -bind-winusb -instance-id "<USB\VID_...&MI_xx\...>"` (invoked automatically via UAC when clicking **Bind Inbox WinUSB Driver** in **Settings › Managed Devices**, or run manually from an Administrator shell without conflicting with a running nSIM instance; manual CLI execution does not automatically rescan a running daemon—click **Rescan** in the UI afterward). Healthy Windows `wmbclass` Mobile Broadband interfaces are preserved by default; **overriding a healthy `wmbclass` driver disconnects existing OS-managed WWAN networking on that interface**, so pass the extra `-allow-wmbclass-override` flag only when you intentionally want to replace `wmbclass` with WinUSB.

## Docker Environment Variables

| Variable | Purpose | Default |
| --- | --- | --- |
| `TZ` | Time zone used for logs and scheduled tasks (e.g., `Asia/Shanghai`, `America/New_York`). | `UTC` |
| `NSIM_PCSC_MODE` | Card reader driver source: `auto` (prefer host PC/SC, fall back to bundled), `system` (host only), or `bundled` (bundled only). | `auto` |

When a Linux container or systemd cgroup sets a finite memory limit (64 MiB or higher), nSIM automatically sets Go's soft memory limit to 75% of that cap at startup (or 70% of available host physical memory when no finite cgroup cap is set, while always respecting an explicit `GOMEMLIMIT` environment variable). Do not set `HTTP_PROXY` or `HTTPS_PROXY` on the nSIM container: they force all outbound traffic through a single proxy and conflict with nSIM's per-SIM, per-purpose routing.
