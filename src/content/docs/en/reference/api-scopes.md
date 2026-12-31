---
title: API Scopes
description: Endpoint capabilities for each API key scope, admin and web session requirements, and required headers for dangerous actions.
sidebar:
  order: 8
---

What endpoints an API key can call is controlled by the scopes selected when creating it. For creation and usage steps, see [Call the API with an API Key](/en/guides/system/api-key/).

Signed-in web sessions always have full administrative access (`admin`). Use scopes to limit what each API key can do.

## Scopes

There are 19 granular scopes and `admin`, for 20 in total. New keys have every **Read** permission selected by default. Reading one device’s external identity may return its backup and effective IMEIs. Mask both in logs and screenshots.

| **Permissions** group | Scope | **Read** capabilities | **Write** and other permissions |
| --- | --- | --- | --- |
| **Devices** | `device:read` / `device:write` | Device list, hardware, registration, signal, network details, runtime status, individual external identities, SIM PIN/PUK lock status, and Windows WinUSB driver binding candidates | Rename devices, edit phone numbers, rescan USB, ignore or unignore hardware, stop managing modems, restart recovery, redetect SIMs, verify SIM PIN, unblock SIM with PUK, enable/disable or change SIM PIN lock, bind inbox Windows WinUSB drivers, control the locate LED, set supplementary services and individual external identities |
| **SIMs & eSIM** | `card:read` / `card:write` | SIM cards, eSIM profiles, SIM policies, eSIM capacity preflight, and ODSA status | Switch, download, disable, or delete eSIM profiles, reset eUICC, switch SIM slot, edit SIM policy, MMS, RCS, voicemail, and SMSC settings, manage card readers and ODSA transfers |
| **Network (incl. IP Change)** | `network:read` / `network:write` | Network selection and IMS bearer status | Rotate IP, toggle Airplane Mode, change IP type and mobile data network settings, scan and select carrier networks, send USSD, establish or tear down the VoLTE IMS bearer, allow or revoke temporary Windows roaming data |
| **Proxy** | `proxy:read` / `proxy:write` | Inbound proxy instances, traffic, and outbound nodes | Start/stop proxy instances, edit data limits, manage upstream nodes and subscriptions, configure VoWiFi egress |
| **SMS** | `sms:read` / `sms:write` / `sms:send` | Messages, translations, and translation preferences | `write` can mark messages read, mute or pin threads, manage blocking rules, templates and Yellow Pages labels, download MMS attachments, empty trash, translate individual messages and change translation and push preferences (external fees may apply). `send` covers billed SMS, MMS, RCS, bulk and scheduled sending |
| **Voice** | `voice:read` / `voice:write` / `voice:call` | Call log, recordings, transcripts, existing AI call summaries, and per-SIM call screening rules | `write`: toggle recording and transcription, toggle VoWiFi/VoLTE, mark calls read, manage per-SIM call screening rules, delete recordings and call content, manage visual voicemail and supplementary services (generating AI call summaries is restricted to signed-in web sessions; API keys cannot call it); `call`: place calls, answer, hang up, conference calls, real-time text (RTT), control host-side VoLTE sessions (billed) |
| **Automation** | `automation:read` / `automation:write` | Automation list, run history, dry runs, and offline synthetic SMS replay diagnostics | Create, edit, delete, restore versions, run manually, and reset timers |
| **System** | `system:read` / `system:write` / `system:update` | Global profile, system info, metrics, audit log, update status and event stream | `write` covers browser push subscriptions, region, default terminal profile, and developer options. `update` covers update checks, policy changes, skipping, cancellation, installation, and rollback |
| Full administrative access (unavailable in the UI picker) | `admin` | All read permissions above | All write, billed, and update permissions above plus the administrative operations below |

- **Write**, **Send SMS (Billed)**, **Make Calls (Billed)**, and **Manage software updates** include **Read** within their group.
- `admin` implies all scopes. Signed-in web sessions have it automatically. The **New API Key** dialog omits it to limit access for everyday scripts and AI tools. Only `POST /api/system/api-keys` with explicit `scopes: ["admin"]` can create such a key. The list shows it as **All permissions**.
- Keys that include `sms:send` or `voice:call` are marked **Includes billed actions** in the key list.
- To see the exact scope required by any endpoint, open **Settings › API & Monitoring › API Docs**. Calling an endpoint outside a key's scopes returns `403`, with the missing scope named in the response.

`sms:write` can send message text to the configured translation service but cannot send SMS. `sms:send` does not include `sms:write`. Grant each as needed.

### Software Update Permissions

`system:read` lets you view status and subscribe to update events. Initiating a check requires **System › Manage software updates** (`system:update`). Installation and rollback restart the service. Rollback may also [restore a database snapshot](/en/guides/deploy/upgrade/#roll-back-to-the-previous-version).

Both `system:update` and `system:write` include `system:read`. They are independent and can be combined. With only `system:write` you cannot install updates. With only `system:update` you cannot change the region.

HTTP 202 only means nSIM accepted an install or rollback request. Check the status or subscribe to update events for the result. Containers and directories that fail permission checks do not support in-app installation. Mac apps must also meet the [full update requirements](/en/guides/deploy/upgrade/#macos-app-updates).

## Device Allowlist and Endpoint Reference

Set `device_ids` to up to 256 device IDs when creating an API key. **Omitting it or sending an empty array allows all devices**, including for existing keys without an allowlist. A nonempty list limits REST and MCP to those devices and their SIMs. Collections are filtered. Out-of-scope targets and host-wide operations below return `403` even with the listed scope.

Access follows the SIM’s current device. Moving a SIM outside the allowlist can remove its records from queries and exports. Reading or deleting call content, reading existing call summaries (`GET /api/voice/calls/{call_id}/summary?record_id=…`, requiring `voice:read`), and marking call records as read all verify the API key’s device permissions. Generating an AI call summary (`POST /api/voice/calls/{call_id}/summary`) is restricted to signed-in web sessions with per-request confirmation; any API key (including `voice:write` and `admin`) receives `403`. Managing per-SIM call screening rules (`/api/cards/{iccid}/call-screening/rules`) requires `voice:read` or `voice:write` and strict current SIM ownership for device-scoped keys (access to past call logs on an older device alone does not grant rule management; administrators and unrestricted keys with `voice:write` can also revoke offline rules by original ICCID). Device-scoped keys cannot access the host-wide SMS and call streams (`/api/sms/events` and `/api/voice/events`), metrics or software updates.

**Never retry a PIN or PUK automatically.** Exhausted PIN attempts require a PUK. Exhausted PUK attempts permanently block the SIM. PINs and PUKs are redacted in logs and audit records.

| Request | Required scope | Purpose |
| --- | --- | --- |
| `GET /api/devices/{device_id}/sim/pin` | `device:read` | Lock status and remaining attempts when available |
| `POST /api/devices/{device_id}/sim/pin/verify` | `device:write` | Verify PIN to unlock |
| `POST /api/devices/{device_id}/sim/pin/unblock` | `device:write` | Unblock with PUK and a new PIN |
| `POST /api/devices/{device_id}/sim/pin/lock` | `device:write` | Enable or disable the PIN lock |
| `POST /api/devices/{device_id}/sim/pin/change` | `device:write` | Change PIN |
| `GET /api/devices/winusb-candidates` | `device:read` | Host-wide, list WinUSB candidates |
| `POST /api/devices/bind-winusb` | `device:write` | Host-wide, bind and rescan, optional `Idempotency-Key` |
| `GET /api/cards/{iccid}/call-screening/rules` | `voice:read` | List per-SIM call screening rules (`POST` creates a rule; updating or revoking appends `/{id}` using `voice:write`, passing the latest `revision` in the `PUT` body or `DELETE` query string) |
| `GET /api/voice/calls/{call_id}/summary?record_id=…` | `voice:read` | Read an existing AI call summary (device-scoped; `POST` generation is restricted to signed-in web sessions and returns `403` for API keys) |
| `POST /api/automation/scripts/{id}/diagnose` | `automation:read` | Offline synthetic SMS replay diagnostics (device-scoped keys verified against script snapshot) |
| `POST /api/devices/{device_id}/esim/actions/preflight` | `card:read` | Live eSIM capacity preflight (never downloads or enables a profile) |
| `GET /api/sms/events` | `sms:read` | Host-wide SSE change notifications without numbers, message bodies or codes |
| `GET /api/mcp/skills/nsim-control.zip` | Web session or any business read scope | Download the MCP skill and permission reference |
| `GET /llms.txt` | Public | Static API index at the site root |

### Reconnecting to SSE Streams

Eight streams support limited replay: device overview, logs, RCS, SMS, software updates, voice, VoWiFi signaling and transcription. On reconnect, set `Last-Event-ID` to the complete ID of the last event processed on that same stream. On `resync`, fetch the current state again. SMS events only signal changes. Query the message list to get the text.

## Operations Requiring Admin Access

The operations below involve account security, notification routing, or low-level hardware and require `admin`. Keys created with grouped permissions cannot call them. **Managing sign-in sessions, clearing sign-in lockouts, linking or unlinking an authenticator (including recovery codes), and manually generating AI call summaries (`POST /api/voice/calls/{call_id}/summary`, requiring `record_id` and both danger headers)** require a signed-in web session. Even an `admin` or `voice:write` API key receives `403` for those operations.

| Category | Actions |
| --- | --- |
| Accounts & Keys | Change the login password, manage sessions, clear lockouts, link or unlink an authenticator (the last three require a web session), create, view, or revoke API keys |
| Notifications & Access URL | Create, edit, or delete notification channels, send test notifications, edit SMS forwarding rules, configure verification codes via notifications, change **Public URL** |
| Low-Level Hardware Control | Send AT commands, switch control planes, restart modems, modify low-level modem settings (including **Modem Settings Check** writes and USB network mode), manage new modems |
| Logs & Diagnostics | View live and historical runtime logs, toggle debug domains, toggle full raw signaling capture, edit carrier parameter overrides, save and download flight records, preview and export diagnostic bundles. Bundle and flight record operations require an admin key without device restrictions |
| Backup & Data | Export backups, upload and restore backups, configure scheduled backups, change data retention periods, compact the database |
| Downloads & Components | Configure GitHub mirrors, download or delete the proxy kernel, enable, disable, or delete the EVS codec |
| AI Services | Configure and test external services and API keys for call transcription and caption translation |
| Linphone & E911 | Enable, disable, and configure the SIP gateway, test push wake-up, replace the setup link; enable E911 emergency address registration |

## Recommended Scopes

Grant only the scopes your script actually needs:

| Common Use Case | Recommended Permissions |
| --- | --- |
| Check devices or read SMS | `device:read` or `sms:read` respectively |
| Scheduled IP rotation script | **Write** under **Network (incl. IP Change)** |
| Periodic keep-alive SMS or automated messaging | **Send SMS (Billed)** under **SMS** |
| Prometheus metrics scraping | Only `system:read`, with no device restrictions |

## Dangerous Actions

Endpoints that may incur carrier charges, interact with a live cellular/IMS network, or perform irreversible changes require two extra headers when called with an API key (in the web UI, confirmation dialogs attach them automatically):

| Header | Value | If Missing or Invalid |
| --- | --- | --- |
| `X-NSIM-Confirm` | Identifier of the target resource (the last path parameter, such as a device ID or ICCID; for global endpoints without path parameters, use the endpoint's `operationId`). Do not pass `true`. | Returns `409` with error code `confirmation_required`; `confirm_with` in the response gives the exact expected value |
| `Idempotency-Key` | A unique string generated per operation, at least 8 characters long (for example, `uuidgen` output) | Returns `400` if missing or shorter than 8 characters |

The table below gives examples only; see **API Docs** for the full contract. When multiple scopes are listed, any one suffices. **No** only means there is no fixed two-header requirement—the action may still incur charges or require conditional confirmation.

**Deleting a single recording file (`deleteRecording`) cannot be undone, so verify the filename before sending the request.** Deleting all content for a call (`deleteCallContent`) always requires both danger headers.

| operationId | Allowed Scopes | Both Headers Required |
| --- | --- | --- |
| `sendSms` | `sms:send` | Yes |
| `deleteRecording` | `voice:write` | No |
| `deleteCallContent` | `voice:write` | Yes |
| `generateCallSummary` | `voice:write` | Yes |
| `listCallScreeningRules` | `voice:read` | No |
| `createCallScreeningRule` | `voice:write` | No |
| `translateSmsMessage` | `sms:write` | No |
| `rotateDeviceIP` | `network:write` | Yes |
| `allowDeviceRoamingData` | `network:write` | Yes |
| `revokeDeviceRoamingData` | `network:write` | No |
| `refreshUpstreamProxySubscription` | `proxy:write` | No |
| `getSystemUpdateStatus` | `system:read` or `system:update` | No |
| `installSystemUpdate` | `system:update` | Yes |
| `rollbackSystemUpdate` | `system:update` | Yes |

Note: Although OpenAPI declares `voice:write` and both danger headers (plus `record_id`) for `generateCallSummary` (`POST /api/voice/calls/{call_id}/summary`), the auth middleware restricts it to **signed-in web sessions only**—any API key receives `403`.

Rotating the IP interrupts proxy connections on this device and requires `network:write`. Set the service URL (`base`), API key (`key`) and device ID (`device`) in your shell. Run `request_id=$(uuidgen)` once for this operation and keep the value. When ready for the interruption, run the request.

```bash
curl -sS -i -X POST "${base:?}/api/devices/${device:?}/actions/rotate-ip" \
  -H "X-API-Key: ${key:?}" -H "X-NSIM-Confirm: $device" \
  -H "Idempotency-Key: ${request_id:?}"
```

If the request times out, check its result first. For retries within 24 hours, reuse the same key, caller, method, path, query and body.

| Scenario | Behavior |
| --- | --- |
| Same key and identical request within 24 hours | Returns the original result directly with response header `Idempotency-Replayed: true` |
| Same key with a different HTTP method, path, or body | Returns `422` with error code `idempotency_key_reused` |
| Previous request with the same key is still running | Returns `409` with error code `request_in_flight` |

Dangerous actions callable via API key include (excluding web-session-only `generateCallSummary`):

- **SMS, MMS, and RCS**: send, resend, bulk-send, or schedule SMS; send MMS; send RCS messages and files; create RCS groups; download MMS attachments; permanently delete messages from Recently Deleted and Blocked Messages; leave or remove members from an RCS group.
- **Voice calls**: place calls (including test calls, modem native calls, and WebRTC voice/video/RTT calls); answer video or RTT calls; create conferences and add participants; trigger call completion; start or stop host-side VoLTE sessions; toggle VoWiFi/VoLTE; delete call content; modify call forwarding, call waiting, or call barring; operate visual voicemail (activate, query, delete messages).
- **SIMs and eSIM**: switch, download, disable, or delete eSIM profiles; reset eUICC; change the default SM-DP+; delete eSIM notification records; switch SIM slots; change SIM policy or SMSC; stop managing a card reader; trigger ODSA or RCS auto-configuration.
- **Devices and network**: rotate IP; toggle Airplane Mode; modify mobile data network settings; allow temporary Windows roaming data (`allowDeviceRoamingData`, requires `network:write` and both headers; revoking via `revokeDeviceRoamingData` requires `network:write` without danger headers); run manual or automatic network selection; send USSD; establish or tear down the VoLTE IMS bearer; stop managing a modem; configure supplementary services.
- **Proxy and automation**. Deleting upstream nodes or subscriptions, starting manual runs, restoring versions or deleting automations require confirmation. Forced subscription refresh may need confirmation depending on the changes.
- **Software updates** require `installSystemUpdate` to confirm installation and `rollbackSystemUpdate` to confirm rollback.

See **API Docs** for the complete list; every dangerous endpoint documents its required confirmation value and side effects.

## Audit

Every write operation performed through an API key is logged with the key's name in **Diagnostics › Audit**. See [Diagnostics](/en/reference/diagnostics/#audit).
