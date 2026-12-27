---
title: Call the API with an API Key
description: Create a scoped API key for scripts, AI tools, or monitoring systems and use it to call nSIM's HTTP endpoints.
sidebar:
  order: 3
---

When scripts, AI tools, or Prometheus need to read SMS, check device status, or trigger actions, create a scoped API key in the UI rather than hardcoding your login password. Each key can be revoked independently at any time.

For access to selected devices only, skip to [Limit access to devices](#limit-access-to-devices). Keys created in the web form cover all devices within the chosen scopes.

## Create an API Key

Grant only the scopes you need. Reading a device may expose its external IMEI. The SMS write scope allows translation requests that send message text to an external AI service and incur fees. Installing updates requires separate permission beyond ordinary system writes.

![New API Key form showing Name, Valid For (Days), and permissions grouped by feature](../../../guides/system/images/api-key/new-api-key-form.png)

1. Open **Settings › API & Monitoring** and click **New API Key**.
2. Enter a recognizable **Name** (for example, `sms-bot` — the audit log uses this name to identify which key ran each action) and optionally set **Valid For (Days)** (leave empty to never expire).
3. Expand the groups you need under **Permissions** and select the required scopes. All **Read** permissions are selected by default; uncheck any you do not need. For the endpoints covered by each scope, see [API Scopes](/en/reference/api-scopes/).
4. Click **Create**. The page displays the plaintext key starting with `nsk_` — **it is shown only once**. Click **Copy** and store it safely before clicking **Done**. If you lose it, revoke the key and create a new one.

The new key appears in the **API Keys** list with its prefix, permission summary, last-used time, and expiration.

## Limit access to devices

With admin access, call `POST /api/system/api-keys` and set `device_ids` to the device `id` values returned by `GET /api/devices` (up to 256). Prepare a place to save the `data.secret` first. It appears only in the creation response.

For a script that should only read SMS on one device, replace the placeholder with its ID.

```json
{"name":"sms-reader","scopes":["sms:read"],"device_ids":["<device-id>"]}
```

**Omitting `device_ids` or passing `[]` allows all devices.** A nonempty list applies to REST and MCP. Access follows the SIM’s current device. Moving a SIM outside the allowlist can remove its records from queries and exports. Device-scoped keys cannot access the host-wide SMS and call streams (`/api/sms/events` and `/api/voice/events`), metrics or software updates. Check the SMS list with the new key.

## Calling Endpoints

Pass the key in the `X-API-Key` header (`Authorization: Bearer` is also supported). Replace the placeholder `nsim.example.com:6746` host and key in the examples below with your own.

List devices (each device's `id` field is the `<device-id>` used in subsequent calls):

```bash
curl -fsS -H 'X-API-Key: <api-key>.xxxxxxxx' \
     http://nsim.example.com:6746/api/devices
```

Search or read recent SMS messages (requires `sms:read`):

```bash
curl -fsS -H 'X-API-Key: <api-key>.xxxxxxxx' \
     'http://nsim.example.com:6746/api/sms/search?limit=10'
```

Read the top-level `devices` for the device list, `data.messages` for SMS searches and the top-level `status` for outgoing SMS. Check `error` on failure. Missing permissions return `403`.

To browse all endpoints, parameters, and required scopes, click **API Docs** under **Settings › API & Monitoring** (served at `/api/docs`). For AI tools or code generators, fetch the machine-readable OpenAPI specification at `/api/openapi.json` or `/api/openapi.yaml` (requires `system:read`).

The OpenAPI document lists API version 5.4.0. Installation and rollback require a dangerous action confirmation and an idempotency key; after a 202 response, poll status or subscribe to events for the final outcome. Container deployments or directories that fail self-update permission checks still reject installation requests even with `system:update`.

### Calling Billed or Irreversible Endpoints

Actions such as sending SMS, placing calls, switching eSIM profiles, or rotating IPs incur real carrier charges or interrupt connectivity. To guard against accidental triggers from scripts or AI agents — and prevent retries from sending duplicate messages or double-billing — these endpoints require two additional headers:

- `X-NSIM-Confirm`: the identifier of the target being acted on. Use `<device-id>` for device-scoped paths, or the action name (such as `sendSms`) when the path has no device ID. Omitting it or passing the wrong value returns `409` with the expected value in `confirm_with`.
- `Idempotency-Key`: a fresh unique string per operation (at least 8 characters, such as `uuidgen`). Repeating the same request with the same key within 24 hours returns the original response without executing the action again.

Sending an SMS can incur charges. Check the recipient first. For this operation (`sms:send`), run `sms_id=$(uuidgen)` once and save its value. On timeout, check sent messages before retrying with the same key and body.

```bash
curl -fsS -X POST http://nsim.example.com:6746/api/sms/send \
     -H 'X-API-Key: <api-key>.xxxxxxxx' \
     -H 'Content-Type: application/json' \
     -H 'X-NSIM-Confirm: sendSms' \
     -H "Idempotency-Key: ${sms_id:?}" \
     -d '{"device_id":"<device-id>","phone":"<recipient-number>","message":"Test SMS"}'
```

Rotating the IP disconnects active proxy sessions. Wait until idle and run `rotate_id=$(uuidgen)` once for this operation. Save the value for retries. This requires `network:write` and the device ID from `/api/devices`.

```bash
curl -fsS -X POST 'http://nsim.example.com:6746/api/devices/<device-id>/actions/rotate-ip' \
     -H 'X-API-Key: <api-key>.xxxxxxxx' \
     -H 'X-NSIM-Confirm: <device-id>' \
     -H "Idempotency-Key: ${rotate_id:?}"
```

For the full list of endpoints requiring these headers and error code details, see [Dangerous Actions](/en/reference/api-scopes/#dangerous-actions).

## Connect MCP

Point HTTP clients at `POST /api/mcp`. nSIM selects a profile from the key's scopes and falls back to the eight-tool `core` set when no single business group fits. For SMS, try `/api/mcp?profile=sms-comms`. The six profiles are `core`, `keepalive`, `proxy-network`, `sms-comms`, `esim-card` and `read-only`. Selecting one cannot grant scopes or expand device access.

For standalone `nsim-mcp`, configure `NSIM_BASE_URL` (site URL without `/api`), `NSIM_API_KEY` and optionally `NSIM_MCP_PROFILE` in the client.

## Connect Prometheus Monitoring

1. Create a key with no device restrictions and only **Read** under **System**.
2. Open **Settings › API & Monitoring**, choose **Copy prometheus.yml** under **Metrics**, replace the placeholder under `credentials` with your new key, add it to Prometheus, and reload:

   ```yaml
   scrape_configs:
     - job_name: nsim
       scheme: http
       metrics_path: /api/system/metrics
       authorization:
         type: Bearer
         credentials: <api-key>.xxxxxxxx
       static_configs:
         - targets: ['nsim.example.com:6746']
   ```

After reloading, look for `nsim` with status `UP` in Prometheus. To preview metrics in nSIM, choose **View Current Metrics**.

## Revoke an API Key

Revocation immediately stops access for every client using the key. Replace it in any scripts first. In **API Keys**, select the delete button, enter the key name and choose **Revoke API Key**.
