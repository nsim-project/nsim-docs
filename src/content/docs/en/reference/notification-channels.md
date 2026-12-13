---
title: Notification Channels
description: Configuration fields for all eight notification channels, the ten event categories, Webhook payload format, and bot command syntax.
sidebar:
  order: 7
---

The **Notifications** page supports eight notification channel types. You can add multiple channels of the same type, except **Browser Push**, which allows only one channel. For guided setup, see [Receive Notifications](/en/guides/system/notifications/).

## Which Events Send Notifications

Events are grouped into ten categories. New channels subscribe to all ten by default; adjust them under the channel's **Notification Content** (at least one category must remain selected). Channels added exclusively as targets for SMS forwarding rules do not receive default notifications.

| Category | Included Events |
| --- | --- |
| **Verification Code SMS** | Incoming SMS containing a recognized verification code; the code is extracted into the notification title |
| **Other SMS** | All other incoming SMS (over both cellular and VoWiFi) |
| **Incoming Calls** | Ringing incoming calls, plus the live-caption link notice when a call is answered in Linphone |
| **Missed Calls** | Incoming calls that were not answered |
| **Public IP Changes** | Completion of a manual or automated public IP rotation |
| **Data Quota Alerts** | Data usage reaching a configured alert threshold; see [View Data Usage and Set Limits](/en/guides/devices/traffic-quota/) |
| **eSIM Expiry Reminders** | An eSIM profile is nearing expiration or has expired |
| **Device Alerts** | SIM offline and recovery events, VoWiFi status, update failures and rollbacks. Update success alerts depend on update policy |
| **Automation** | Messages from **Send Notification** actions and enabled deferral alerts |
| **Automation Failures** | Failed or interrupted runs (including runs cut short by a service restart), as well as automations auto-disabled after 10 runs in 1 hour; see [Unattended Safeguards](/en/reference/automation/#unattended-safeguards). Controlled independently from **Automation** — disabling **Automation** does not block failure alerts |

The following messages bypass the table above: SMS matching an [SMS forwarding rule](/en/guides/sms/forward-sms/) go only to the rule's target channels; two-factor login codes go only to the channel selected under **Verification Codes via Notifications**; bot command replies go only back to the chat that issued the command.

[SMS Push Language](/en/guides/sms/translate-sms/) offers original, Chinese, English, or both texts. Translation sends the body to the configured service. Even single-language translations include the original for codes, amounts, or links. Failures fall back to the original. Forwarding destinations stay the same.

## Channel Fields

Every channel except **Browser Push** (which has its own test panel) provides a **Send Test Notification** button at the bottom of its form after saving.

### Telegram

| Field | Required | Details |
| --- | --- | --- |
| **Bot Token** | Yes | Token issued by `@BotFather`, formatted like `123456:ABC…` |
| **Chat ID** | Yes | Numeric chat ID. Keep the minus sign for groups and correct missing or malformed values. Message the bot first, then read `chat.id` from the Telegram Bot API’s `getUpdates` response |
| **Allowed User** | No | Your Telegram numeric user ID. When set, only commands from this user in the target chat are accepted (anonymous admins and forwarded messages are ignored). Leave empty to allow any member in that chat |
| **Custom API URL** | No | Under **Network**; replaces `api.telegram.org` when the host cannot reach Telegram directly |
| **HTTP Proxy** | No | Under **Network**; routes Telegram traffic through the specified proxy |

### Feishu

32-bit builds (`armv7`, `armv6`, `386`) do not include the Feishu channel.

| Field | Required | Details |
| --- | --- | --- |
| **App ID** | Yes | Custom app ID from the Feishu Open Platform (starts with `cli_`) |
| **App Secret** | Yes | Matching App Secret for the app |
| **Chat IDs** | Yes | Target group chat IDs (start with `oc_`), separated by commas |

In the Feishu Open Platform, enable the **Bot** capability on your app, choose persistent connection mode under **Event Configuration**, add the `im:message` and `im:message:send_as_bot` permissions, publish the app, and add the bot to your target groups. nSIM initiates the persistent connection outbound, so your host needs no public IP address.

### QQ

| Field | Required | Details |
| --- | --- | --- |
| **App ID**, **App Secret** | Yes | Created in the official QQ Bot console (direct link available under **How to Get These** in the form) |
| **Group Chats**, **Direct Messages** | At least one | Under **Recipients**; enter OpenIDs separated by commas |

To find an OpenID, save **App ID** and **App Secret** first, send a message to the bot in QQ, and search for `OpenID` under **Diagnostics › Logs**. If **Recipients** is left empty, the channel neither sends notifications nor replies to commands.

### Bark

| Field | Required | Details |
| --- | --- | --- |
| **Destination URLs** | At least one | Push URL from the Bark app, e.g., `https://api.day.app/<key>/`. Click **Add URL** to push to multiple phones |
| **Group** | No | Notification group name in Bark |
| **Interruption Level** | No | **Time Sensitive · Wakes screen**, **Active · Wakes screen**, or **Silent · Notification Center only** |
| **Icon URL** | No | Custom notification icon URL |

### Email

| Field | Required | Details |
| --- | --- | --- |
| **Host**, **Port** | Yes | Under **SMTP Server**; common ports are 465 and 587 |
| **SSL/TLS** | No | Automatically enabled when port 465 is entered |
| **Username**, **Password** | Yes | Under **Account**; most providers require enabling SMTP and using an app password instead of your account login password |
| **From**, **To** | Yes | Under **Sender & Recipients**; separate multiple recipients with commas |

### PushPlus

| Field | Required | Details |
| --- | --- | --- |
| **Token** | Yes | Your PushPlus account token |
| **Group Code** | No | Fill in to send to a group; leave empty to send to yourself |
| **Channel** | No | **WeChat**, **Webhook**, **WeCom**, or **Email** |

### Browser Push

Delivers notifications directly to your browser or phone notification shade without any third-party account. Enable the channel once on the server, then click **Subscribe** under **This Browser** on each device you want notified and verify with **Send Test Push**.

| Field | Required | Details |
| --- | --- | --- |
| **Contact** | No | Starts with `mailto:` or `https://`; contact URI for the push service if delivery issues occur |

Clicking a notification opens the URL configured under **Settings › Managed Devices › Public URL** (or the current site URL if unset).

- Browsers allow push subscriptions only over `https://` or `localhost`; plain `http://` addresses do not work.
- On iPhone and iPad, you must add nSIM to the home screen first and open it from the home screen icon before subscribing. HarmonyOS NEXT browsers do not yet support web push. For platform details, see [Add nSIM to Your Home Screen](/en/guides/system/notifications/#add-nsim-to-your-home-screen).

### Webhook

Sends notifications via HTTP POST to your own endpoint. Outbound notifications only — does not accept bot commands.

| Field | Required | Details |
| --- | --- | --- |
| **Destination URLs** | At least one | Target URLs; click **Add URL** to add multiple endpoints |
| **Signing Secret** | No | When set, requests include `X-NSIM-Signature: sha256=<hex>` (HMAC-SHA256 of the raw request body) |
| **Custom Headers** | No | Extra headers such as `Authorization`. `Content-Type` and `X-NSIM-Signature` are reserved and ignored if specified |
| **Text Template** | No | Supports `{{text}}`, `{{event}}`, `{{timestamp}}`, `{{device_id}}`, `{{device_name}}`, and `{{device_label}}`; leave empty for default text |
| **Request Timeout** | No | Under **Timeout & Retries**; milliseconds, range 1000–60000 |
| **Max Retries** | No | Under **Timeout & Retries**; range 0–10 (0 disables retries) |

SMS events may include structured translation data. Accept events without a translation, preserve the original, and keep text containing phone numbers or verification codes out of public logs.

Request body is JSON (an extra `url` field is included when **Public URL** is configured and the event links to an in-app page):

```json
{
  "event": "sms_received",
  "timestamp": "2026-01-01T08:00:00+08:00",
  "text": "Notification text",
  "meta": {
    "device_id": "<device-id>",
    "device_name": "<device-name>",
    "device_label": "<device-name> (<device-id>)",
    "event": "sms_received",
    "timestamp": "2026-01-01T08:00:00+08:00"
  }
}
```

Values of `event`:

- `sms_received`: incoming SMS
- `incoming_call` / `missed_call`: incoming call / missed call
- `call_on_sip_client`: live-caption notice after a call is answered on a SIP client
- `ip_rotated`: public IP rotation completed
- `test`: triggered by **Send Test Notification**
- `raw`: text-based notifications including data quota alerts, eSIM expiry reminders, device alerts, automations, and automation failures
- `notification`: direct plain-text notifications such as two-factor login verification codes

## Bot Commands

Telegram, Feishu, and QQ channels support the following commands once **Take Commands** is enabled (only one channel per bot can take commands at a time). Commands are accepted only from the configured chats (**Chat ID** for Telegram, **Chat IDs** for Feishu, **Recipients** for QQ).

In the table below, `<arg>` is required and `[arg]` is optional:

| Command | Action |
| --- | --- |
| `/list` | Show an overview of all devices |
| `/status <device-id>` | Show detailed status for the specified device |
| `/sms [device-id]` | Show the 5 most recent SMS messages (all devices if omitted) |
| `/send <device-id> <number> <message>` | Send an SMS |
| `/compose` | Compose an SMS interactively step by step |
| `/rotate [device-id]` | Rotate the public IP (device ID optional if you have only one device) |
| `/esim [device-id]` | List eSIM profiles (device ID optional if you have only one device) |
| `/switch <device-id> <index-or-iccid>` | Switch eSIM profile by list index or trailing ICCID digits |
| `/vocall <device-id> <number> [hold-seconds]` | Place a call over VoWiFi |
| `/run <name-or-id>` | Trigger the specified automation |
| `/runs [count]` | Show recent automation runs (default 10) |

:::caution
These commands execute real SMS, call, IP rotation, and eSIM switch operations and may incur carrier charges. If you add the bot to a multi-user **group chat**, every member of that group can run commands — prefer a direct chat, or set **Allowed User** on Telegram to restrict commands to yourself.
:::
