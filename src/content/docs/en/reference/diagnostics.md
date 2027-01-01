---
title: Diagnostics
description: Overview of the Diagnostics page tabs, debug domains, diagnostic bundles, flight records, and redaction boundaries for sharing.
sidebar:
  order: 10
---

The **Diagnostics** page (found under **More** on mobile) brings together logs, signaling, VoWiFi and VoLTE troubleshooting, the audit log, frontend records, flight records, and diagnostic bundle export. **Signaling** and **Frontend Records** appear only after enabling [Developer Options](/en/reference/settings/#developer-options) under **Settings › Developer Options**. To send AT commands, open the **AT Terminal** tab on the **Devices** page; see [Send AT Commands to a Modem](/en/guides/devices/at-command/).

## Logs

Displays live nSIM runtime logs with filtering by log level (threshold-based, such as **WARN and Above**), device, and keyword, along with controls for initial load count and maximum retained lines.

- **Copy** and **Export** on this page automatically redact sensitive data. **Clear** empties only the current browser list and does not delete log files on the host.
- Host log files live at `logs/app.log` in the working directory (rotated daily). On Docker deployments, you can also run `docker compose logs`.

## Debug Domains

Debug domains control whether verbose VoWiFi and VoLTE protocol stack logs are written to the log stream. All domains are off by default. Even when disabled on disk, nSIM keeps recent stack logs in memory so they are still captured when you export a diagnostic bundle or save a snapshot. Open **Debug Domains** on the **Logs** tab to toggle individual domains:

| Domain | What It Logs | When to Enable |
| --- | --- | --- |
| `ike` | VoWiFi tunnel negotiation, rekeying, and keepalives | VoWiFi tunnel fails to establish or disconnects repeatedly |
| `esp` | Tunnel encrypted packet encapsulation and decapsulation | Same as above |
| `sip` | SIP signaling sent and received | Incoming/outgoing calls or IMS SMS fail |
| `reg` | IMS registration and authentication | IMS registration fails |
| `sms` | IMS SMS encoding, decoding, and delivery status | VoWiFi or VoLTE SMS send/receive failures |
| `call` | Call state transitions and media negotiation | Call setup or hang-up issues |
| `rtp` | Individual voice packets (~1 entry every 20 ms) | Connected calls with no audio or one-way audio |
| `media` | Transcoding, packet reordering, jitter, and audio bridging | Same as above |
| `tcp` | Internal TCP connections inside the protocol stack | Rarely needed; enable only when investigating low-level protocol issues |
| `wire` | Raw network byte streams (very high log volume) | Rarely needed; pair with other domains only for deep byte-level debugging |

- Debug domains turned on in the UI are automatically disabled when nSIM restarts.
- `rtp` and `media` generate heavy log volume — turn them off immediately after reproducing the issue.
- To debug startup issues, pre-enable domains via `server.debug_domains` in `config.yaml` (e.g., `"ike,esp"`), and clear it once done. See [Config File](/en/reference/config-file/).

## Diagnostic Bundles and Flight Records

**Create GitHub Issue** appears only when **GitHub Encrypted** produced an encrypted file. For a plaintext result, keep the file local and choose **Regenerate Encrypted GitHub Bundle**. Changing the selection alone leaves the downloaded file unchanged. Without a public key, even a request for encryption can produce plaintext. The bundle and flight record APIs require an `admin` key with no device restrictions.

| Feature | Entry Point | Redacted | Details |
| --- | --- | --- | --- |
| **Diagnostic Bundle** | **Settings › Feedback & Logs** | Redaction applied | **GitHub Encrypted** up to 20 MiB, **Local Plaintext** up to 50 MiB; includes only ODSA order phase counts (no redemption secrets or retained `.pre-restore` / `.pre-rollback-*` files). [Check the result before attaching it](/en/guides/system/diagnostics-bundle/). |
| **Flight Records** | **Diagnostics › Flight Records** (under **⋯** on mobile) | **Unredacted** | Recent in-memory logs saved automatically on errors, reconnect storms, device disconnects, or unexpected exits, or manually via **Save Snapshot Now**. For local troubleshooting only. |

Check the count, size, and notes in the saved records list. Notes can contain up to 500 characters. Keep personal details out.

## Signaling

Signaling stays empty until you subscribe to a device. Select the device handling the call and check for new messages.

Check SIP registration, calls and messages or inspect IKE exchanges for the VoWiFi tunnel. Full signaling messages may contain private information.

## VoWiFi Troubleshooting

For a modem or reader, start with the first failed step in the five-step check. Gray steps were skipped. Reconnecting interrupts VoWiFi calls, so wait until idle before selecting **Reconnect VoWiFi**.

## VoLTE Troubleshooting

Shows host-side VoLTE bearer setup and registration stage by stage for the selected modem so you can see where connection stalls. Not applicable to card readers, which have no cellular radio. See [Enable VoLTE](/en/guides/calls/enable-volte/).

## Audit

**Audit Log** records every write action with its timestamp, source, actor, action, status code, source IP, IMEI, ICCID, and request ID:

- **Source** is categorized into **Web Sign-in**, **API Key**, **System** (automations, scheduled backups, device recovery, etc.), and **Auth Failed**. Open an entry to see which API key or automation triggered it.
- **Dangerous Actions Only** is on by default. Keyword and failure filters apply to the current page only.
- If devices have historical ID migrations or renames, **Device ID Renames** appears at the top of the page to map old records to current devices.

Adjust audit log retention under **Settings › Data & Backup**; see [Data Retention](/en/reference/settings/#data-retention) for defaults.

The URL preserves dangerous action and source filters across reloads. Review filters before sharing and remove raw audit data, terminal identities, SMS translations, and copied network snapshots.

## Frontend Records

Captures recent browser routes, API errors, frontend script errors, and authentication events — helpful for diagnosing unresponsive buttons or UI glitches. Once **Developer Options** is enabled, press `Ctrl+Shift+D` on any page to open it, or enable **Open Automatically on Errors**. Records stay local to the current browser, so mobile UI issues must be exported from that phone.

## Redaction and Sharing Boundaries

Before sharing logs or screenshots publicly, distinguish between redacted outputs and raw local files:

| Category | Contents | Sharing Guidance |
| --- | --- | --- |
| Review before sharing | Summaries, log excerpts and **Frontend Records** | Remove identifiers and addresses. Share only reviewed excerpts and verified encrypted GitHub bundles. |
| ODSA carrier support bundle | Support bundle generated under **ODSA Orders** | Contains full card numbers and target EID (excludes activation codes and other redemption secrets) — **share only with your carrier over a trusted channel**, never in public issues |
| Unredacted raw data | Downloaded **Flight Records**, full **Signaling** messages, **Audit** details, host `logs/app.log`, and `config.yaml` | Local inspection only — export a **Diagnostic Bundle** instead when reporting issues |
| UI screenshots | Screenshots of Devices, SMS, or eSIM pages | Enable **Hide Numbers and Card IDs** under **Settings › Appearance** before taking screenshots to hide phone numbers and card identifiers directly |

For a checklist of what to gather before asking for help, see [Before Asking for Help](/en/troubleshooting/get-help/).
