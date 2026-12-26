---
title: Notification Channels
description: Configuration fields for all twelve notification channels, the ten event categories, Webhook payload format, bot commands, and safety boundaries.
sidebar:
  order: 7
---

The **Notifications** page supports twelve notification channel types: seven interactive bot channels that can take commands and five one-way outbound channels. You can add multiple channels of the same type, except **Browser Push**, which allows only one channel. For guided setup, see [Receive Notifications](/en/guides/system/notifications/).

WeCom, DingTalk, Discord, Slack, and interactive cards can be previewed in the [Live Preview](https://preview.nsim.cc) (simulated demo data only); availability in official builds follows the corresponding release. These four channels and interactive cards are currently experimental and have not yet completed end-to-end verification on live platforms and physical hardware.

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
| **Automation Failures** | Failed or interrupted runs (excluding waits successfully resumed after restart), as well as automations auto-disabled after 10 runs in 1 hour; see [Unattended Safeguards](/en/reference/automation/#unattended-safeguards). Controlled independently from **Automation** — disabling **Automation** does not block failure alerts |

The following messages bypass the table above: SMS matching an [SMS forwarding rule](/en/guides/sms/forward-sms/) go only to the rule's target channels; two-factor login codes select by channel type and go only to the earliest added enabled default-push channel of that type (forwarding-only channels are skipped — if multiple channels of the same type exist, verify the recipients of that earliest default-push channel, especially group chats); bot command replies go only back to the chat that issued the command.

[SMS Push Language](/en/guides/sms/translate-sms/) offers original, Chinese, English, or both texts. Translation sends the body to the configured service. Even single-language translations include the original for codes, amounts, or links. Failures fall back to the original. Forwarding destinations stay the same.

## Channel Fields

In the tables below, **Required** indicates fields needed for normal delivery (some forms still allow saving with empty recipients, such as QQ when first retrieving OpenIDs). Every channel except **Browser Push** (which has its own test panel) provides a **Send Test Notification** button at the bottom of its form after saving. All seven interactive bot channels include a **Bot Options** section with toggles for **Interactive Cards** and **Confirm Dangerous Commands** (see [Confirmation Flow and Safety Boundaries](#confirmation-flow-and-safety-boundaries)).

### Telegram

| Field | Required | Details |
| --- | --- | --- |
| **Bot Token** | Yes | Token issued by `@BotFather`, formatted like `123456:ABC…` |
| **Chat ID** | Yes | Numeric chat ID. Keep the minus sign for groups and correct missing or malformed values. Message the bot first, then read `chat.id` from the Telegram Bot API’s `getUpdates` response |
| **Admin ID** | No | Your Telegram numeric user ID (positive integer). Required for running commands in groups; groups without configured admins only allow `/help` |
| **Additional Admin IDs** | No | Extra numeric admin user IDs separated by commas, merged with **Admin ID**. Anonymous admins, channel/group proxy identities, and bot accounts are ignored |
| **Custom API URL** | No | Under **Network**; replaces `api.telegram.org` when the host cannot reach Telegram directly |
| **HTTP Proxy** | No | Under **Network**; routes Telegram traffic through the specified proxy (does not use VoWiFi egress proxy nodes) |
| **Bot Options** | No | Includes **Interactive Cards** and **Confirm Dangerous Commands**. Verification-code notifications in private chats also include a copy button |

### Feishu

32-bit builds (`armv7`, `armv6`, `386`, `windows/386`) do not include the Feishu channel.

| Field | Required | Details |
| --- | --- | --- |
| **App ID** | Yes | Custom app ID from the Feishu Open Platform (starts with `cli_`) |
| **App Secret** | Yes | Matching App Secret for the app |
| **Chat IDs** | Yes | Target group chat IDs (start with `oc_`), separated by commas |
| **Admin OpenIDs** | No | Admin OpenIDs authorized to run commands in groups, separated by commas; when empty, only `/help` works in groups |
| **Bot Options** | No | Includes **Interactive Cards** and **Confirm Dangerous Commands** |

In the Feishu Open Platform, enable the **Bot** capability on your app, choose persistent connection mode under **Event Configuration**, add the `im:message` and `im:message:send_as_bot` permissions, publish the app, and add the bot to your target groups. Enable card callback and bot menu events as well if you use interactive card buttons or bot menus. nSIM initiates the persistent connection outbound, so your host needs no public IP address.

### QQ

| Field | Required | Details |
| --- | --- | --- |
| **App ID**, **App Secret** | Yes | Created in the official QQ Bot console (direct link available under **How to Get These** in the form) |
| **Group Chats**, **Direct Messages** | At least one for normal delivery (can be left empty initially to retrieve OpenIDs) | Under **Recipients**; enter OpenIDs separated by commas |
| **Admin OpenIDs** | No | Under **Recipients**; admin OpenIDs authorized to run commands in groups, separated by commas (only `/help` works in groups when empty) |
| **Bot Options** | No | Includes **Interactive Cards**, **Confirm Dangerous Commands**, and **Use Markdown** (off by default, uses plain text; supports numbered menu interaction) |

To find an OpenID, save **App ID** and **App Secret** first, send a message to the bot in QQ, and search for `OpenID` under **Diagnostics › Logs**. If **Recipients** is left empty, the channel neither sends notifications nor replies to commands.

### WeCom

Experimental: verified only in local simulation and not yet tested against live WeCom endpoints or physical hardware. **WeCom is not recommended as the primary 2FA channel yet** — pair it with an offline authenticator app or choose another channel for sign-in codes.

| Field | Required | Details |
| --- | --- | --- |
| **Bot ID** | Yes | Bot ID for a WeCom AI bot configured in API mode |
| **Bot Secret** | Yes | Matching bot secret |
| **Group Chat IDs** | At least one with Direct Message User IDs | Under **Recipients**; separate multiple IDs with commas |
| **Direct Message User IDs** | At least one with Group Chat IDs | Under **Recipients**; separate multiple IDs with commas |
| **Admin User IDs** | No | Under **Recipients**; admin user IDs authorized to run commands in groups, separated by commas (only `/help` works in groups when empty) |
| **Bot Options** | No | Includes **Interactive Cards** and **Confirm Dangerous Commands** |

Platform setup and limits:

- Create a WeCom AI bot in **API mode**. nSIM connects outbound over WebSocket (no public URL needed); **HTTP proxy is not supported**.
- Button cards support up to 6 buttons and multi-select vote cards up to 20 items; use slash commands or turn off **Interactive Cards** for numbered menus when more options are needed.
- Native input modals and quote-reply bindings are not supported: use `/compose` or `/send` for SMS, `/vocall` for keep-alive calls, and the web UI for other text-input actions such as USSD.
- One bot shares a single persistent connection; if another client takes over the connection, nSIM stops reconnecting until settings are saved or reloaded. In-place card updates must respond within about 4.5 seconds, and button interactions stay valid for 5 minutes.

### DingTalk

Experimental: verified only in local simulation and not yet tested against the live DingTalk Open Platform or physical hardware.

| Field | Required | Details |
| --- | --- | --- |
| **Client ID** | Yes | App Client ID from the DingTalk Open Platform |
| **Client Secret** | Yes | Matching app Client Secret |
| **Robot Code** | Yes | Bot Robot Code |
| **Card Template ID** | No | Reserved field; interactive card templates are not yet active in this build, so messages use Markdown and numbered menus regardless of whether this field is filled |
| **Open Conversation IDs** | At least one with Direct Message User IDs | Under **Recipients**; target group conversation IDs separated by commas |
| **Direct Message User IDs** | At least one with Open Conversation IDs | Under **Recipients**; target user IDs separated by commas |
| **Admin User IDs** | No | Under **Recipients**; admin user IDs authorized to run commands in groups, separated by commas (only `/help` works in groups when empty) |
| **Bot Options** | No | Includes **Interactive Cards** and **Confirm Dangerous Commands** |

Platform setup and limits:

- Enable a bot in the DingTalk Open Platform and select **Stream mode**. nSIM connects outbound (no public URL needed); **HTTP proxy is not supported**.
- **Interactive card templates are not yet enabled**: even if **Card Template ID** is filled and **Interactive Cards** is on, nSIM currently renders Markdown with `1..N` numbered menus (reply with just the number for single choices, or `选 1,2` for multi-select).
- Native input modals, quote-reply bindings, and ephemeral group replies are not supported: use `/compose` or `/send` for SMS, `/vocall` for keep-alive calls, and the web UI for other text-input actions such as USSD.
- The channel pins to the organization on the first valid message and rejects cross-organization events. Session reply URLs are reused for up to 1 hour before falling back to proactive sends.

### Discord

Experimental: verified only in local simulation and not yet tested against the live Discord API or physical hardware.

| Field | Required | Details |
| --- | --- | --- |
| **Application ID** | Yes | 64-bit positive integer ID from the Discord Developer Portal (identifies the owning application) |
| **Bot Token** | Yes | Bot token for the application |
| **Guild ID** | No | Optional 64-bit positive integer server ID to speed up slash-command sync in that server |
| **Channel IDs** | Yes | Under **Recipients**; 64-bit IDs for DMs, server channels, or threads, separated by commas |
| **Admin User IDs** | No | Under **Recipients**; 64-bit admin user IDs authorized to run commands in server channels, separated by commas (only `/help` works in channels when empty) |
| **HTTP Proxy** | No | Under **Network**; supports `http`, `https`, `socks5`, and `socks5h` (does not use VoWiFi egress proxy nodes) |
| **Bot Options** | No | Includes **Interactive Cards** and **Confirm Dangerous Commands** |

Platform setup and limits:

- Create an application in the Discord Developer Portal, add the bot to your server, and enable Developer Mode in Discord to copy the 64-bit IDs. nSIM connects outbound over Gateway (no public URL needed).
- **Server channels do not listen to plain text messages**: use slash commands (such as `/menu` or `/nsim`) or interactive buttons in server channels. Plain text and quote replies work only in DMs.
- Global slash commands sync automatically; setting **Guild ID** additionally syncs that server immediately.
- Supports native modals, buttons (up to 25), multi-select menus (up to 25 options), and ephemeral replies in channels. Message text is limited to 2000 characters; initial interaction response must complete within 2.5 seconds and follow-ups remain valid for 15 minutes.

### Slack

Experimental: verified only in local simulation and not yet tested against live Slack workspaces or physical hardware.

| Field | Required | Details |
| --- | --- | --- |
| **App Token** | Yes | Starts with `xapp-`; requires the `connections:write` scope |
| **Bot Token** | Yes | Starts with `xoxb-`; requires `chat:write`, `commands`, and `users:read` scopes |
| **App ID** | Auto-extracted when empty | Automatically read from `xapp-1-<APP_ID>-…` when left empty; enter manually if it cannot be extracted |
| **Channel IDs** | Yes | Under **Recipients**; valid `D` (DM), `C` (public channel), or `G` (private channel) IDs separated by commas |
| **Admin User IDs** | No | Under **Recipients**; admin user IDs authorized to run commands in channels, separated by commas (only `/help` works in channels when empty) |
| **HTTP Proxy** | No | Under **Network**; supports `http`, `https`, `socks5`, and `socks5h` (does not use VoWiFi egress proxy nodes) |
| **Bot Options** | No | Includes **Interactive Cards** and **Confirm Dangerous Commands** |

Platform setup and limits:

- Enable **Socket Mode** in the Slack App dashboard (outbound connection, no public URL needed) and **manually configure** slash commands (such as `/nsim`), Interactivity, and event subscriptions (`message.im` for DMs and `app_mention` for channels) — nSIM does not auto-sync Slack slash commands.
- Strictly locked to one workspace and one app. Supports Block Kit buttons (up to 25), multi-select (up to 100 options), native modals, DM thread replies, and ephemeral channel replies (ephemeral messages cannot be edited in place).
- Event responses must complete within 2.5 seconds, and button/form interactions stay valid for 30 minutes.

### Webhook

Sends notifications via HTTP POST to your own endpoint. Outbound notifications only — does not accept bot commands.

| Field | Required | Details |
| --- | --- | --- |
| **Destination URLs** | At least one | Target URLs; click **Add URL** to add multiple endpoints |
| **Signing Secret** | No | When set, requests include `X-NSIM-Signature: sha256=<hex>` (HMAC-SHA256 of the raw request body) |
| **Custom Headers** | No | Extra headers such as `Authorization`. `Content-Type`, `X-NSIM-Event-ID`, `X-NSIM-Timestamp`, `X-NSIM-Signature-V2`, and `X-NSIM-Signature` are reserved by the system and ignored if specified |
| **Text Template** | No | Supports 12 placeholders: `{{text}}`, `{{event}}`, `{{category}}`, `{{otp_code}}`, `{{timestamp}}`, `{{device_id}}`, `{{device_name}}`, `{{device_label}}`, `{{url}}`, `{{sender}}`, `{{original_text}}`, and `{{translated_text}}`; leave empty for default text |
| **Include Codes in Metadata** | No | Off by default. When off, both `meta.otp_code` and the `{{otp_code}}` template variable remain empty; turn on to populate both with recognized codes |
| **Request Timeout** | No | Under **Timeout & Retries**; milliseconds, range 1000–60000 |
| **Max Retries** | No | Under **Timeout & Retries**; range 0–10 (0 disables retries) |

Each attempt includes `X-NSIM-Timestamp` in Unix seconds. With a signing secret, each attempt also recomputes `X-NSIM-Signature-V2`. Verify HMAC-SHA256 over the timestamp, a literal period and the raw body, in that order, using the format `sha256=<hex>`. The receiver can also reject stale timestamps.

SMS events may include structured translation data. Accept events without a translation, preserve the original, and keep text containing phone numbers or verification codes out of public logs. Retries and multi-URL fan-out for the same notification share one `event_id` (sent both at the JSON top level and in the `X-NSIM-Event-ID` header) so receivers can deduplicate deliveries.

Request body is JSON (an extra `url` field is included when **Public URL** is configured and the event links to an in-app page):

```json
{
  "event_id": "00000000-0000-4000-8000-000000000001",
  "event": "sms_received",
  "timestamp": "2026-01-01T08:00:00+08:00",
  "text": "Notification text",
  "meta": {
    "category": "sms_otp",
    "device_id": "<device-id>",
    "device_name": "<device-name>",
    "device_label": "<device-name> (<device-id>)",
    "event": "sms_received",
    "timestamp": "2026-01-01T08:00:00+08:00",
    "sender": "+15550100",
    "source": "cellular"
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

### Bark

| Field | Required | Details |
| --- | --- | --- |
| **Destination URLs** | At least one | Push URL from the Bark app, e.g., `https://api.day.app/YOUR_KEY/`. Click **Add URL** to push to multiple phones |
| **Keep Ringing for Calls** | No | Off by default; applies only to incoming call notifications |
| **Group** | No | Notification group name in Bark |
| **Interruption Level** | No | **Time Sensitive · Wakes screen**, **Active · Wakes screen**, or **Silent · Notification Center only** |
| **Icon URL** | No | Custom notification icon URL |

Verification-code SMS notifications default to not archiving in Bark history and provide manual copy without overwriting your clipboard automatically.

### Email

| Field | Required | Details |
| --- | --- | --- |
| **Host**, **Port** | Yes | Under **SMTP Server**; common ports are 465 and 587 |
| **SSL/TLS** | No | Automatically enabled when port 465 is entered |
| **Username**, **Password** | Yes | Under **Account**; most providers require enabling SMTP and using an app password instead of your account login password |
| **From**, **To** | Yes | Under **Sender & Recipients**; separate multiple recipients with commas |

Emails include both plain-text and HTML card parts (highlighting verification codes and attaching an in-app link only when **Public URL** uses `https://`).

### PushPlus

| Field | Required | Details |
| --- | --- | --- |
| **Token** | Yes | Your PushPlus account token |
| **Group Code** | No | Fill in to send to a group; leave empty to send to yourself |
| **Channel** | No | **WeChat**, **Webhook**, **WeCom**, or **Email** |

Messages are sent in safely escaped Markdown so symbols in incoming SMS text do not break formatting.

### Browser Push

Delivers notifications directly to your browser or phone notification shade without any third-party account. Enable the channel once on the server, then click **Subscribe** under **This Browser** on each device you want notified and verify with **Send Test Push**.

| Field | Required | Details |
| --- | --- | --- |
| **Contact** | No | Starts with `mailto:` or `https://`; contact URI for the push service if delivery issues occur |

Clicking a notification opens the URL configured under **Settings › Managed Devices › Public URL** (or the current site URL if unset).

- Browsers allow push subscriptions only over `https://` or `localhost`; plain `http://` addresses do not work.
- On iPhone and iPad, you must add nSIM to the home screen first and open it from the home screen icon before subscribing. HarmonyOS NEXT browsers do not yet support web push. For platform details, see [Add nSIM to Your Home Screen](/en/guides/system/notifications/#add-nsim-to-your-home-screen).

## Bot Commands

:::caution
Bot commands can send real SMS, place calls, and send USSD (which may incur carrier charges), as well as rotate IPs, switch eSIM profiles, toggle Airplane Mode, or reboot modems (which drop active connections). **Groups or channels without configured admins only allow `/help` and reject all other commands — only add accounts you trust as admins.** Phone numbers and message text you type in a group chat (such as with `/send`, `/compose`, or `/vocall`) may be visible to other members, so prefer an authorized private chat for sensitive inputs. If trailing ICCID digits are not unique, check the full target before switching.
:::

Telegram, Feishu, QQ, WeCom, DingTalk, Discord, and Slack channels support interactive console control once **Take Commands** is enabled (only one enabled channel per bot can take commands at a time). Commands are accepted only from configured chats and authorized senders (anonymous admins, channel/group proxy identities, and bot accounts are ignored). Group and private-chat permissions differ: groups and channels require configured admins for everything except `/help`; in private chats, QQ, WeCom, and DingTalk authorize against their private-chat recipient list, whereas Telegram, Discord, and Slack also require private-chat senders to be in the admin list once admins are configured.

In the table below, `<arg>` is required and `[arg]` is optional. Discord and Slack do not provide `/start`; use `/menu` or configured `/nsim [subcommand]`:

| Command | Action |
| --- | --- |
| `/menu` | Open the interactive console home screen (card or numbered menu; Telegram, Feishu, QQ, WeCom, and DingTalk also support `/start`; Discord and Slack use `/menu` or configured `/nsim`) |
| `/help` | Show usage guidance and permission hints for the current chat |
| `/devices` or `/list` | Show an overview of all devices and per-device actions |
| `/status <device-id>` | Show detailed status for the specified device |
| `/sms [device-id]` | Show recent SMS messages (all devices if omitted) |
| `/calls` | Show recent call and missed-call records |
| `/send <device-id> <number> <message>` | Send an SMS |
| `/compose` | Compose an SMS interactively step by step (prefer an authorized private chat; numbers and message text entered in a group may be visible to members) |
| `/rotate [device-id]` | Rotate the public IP (device ID optional if you have only one device) |
| `/esim [device-id]` | List eSIM profiles (device ID optional if you have only one device) |
| `/switch <device-id> <index-or-iccid>` | Switch eSIM profile by list index or trailing ICCID digits |
| `/vocall <device-id> <number> [hold-seconds]` | Place a keep-alive or test call over VoWiFi (default hold: 15 seconds) |
| `/automation` | List automations and trigger entries |
| `/run <name-or-id>` | Trigger the specified automation |
| `/runs [count]` | Show recent automation runs |
| `/prefs` | Adjust notification categories for this channel or pause alerts temporarily |
| `/confirm <token>` | Confirm a pending dangerous action when prompted with a token |
| `/cancel` | Cancel the current prompt or pending confirmation |

From `/menu` and its sub-screens, you can also toggle VoWiFi or Airplane Mode, reboot a modem, batch-rotate public IPs (up to 10 healthy online devices at once), send USSD, quick-reply / mark read / mark all read on SMS or missed calls (only trusted SMS notification cards include a **Mute** action to enable muting; call menus do not), adjust this channel's notification categories (keeping at least one), and pause notifications temporarily (15 minutes, 1 hour, 8 hours, or resume immediately).

### Confirmation Flow and Safety Boundaries

- **Interactive cards and text fallback**: **Interactive Cards** is enabled by default, and fallback behavior depends on the channel and chat type. DingTalk currently uses Markdown and `1..N` numbered menus by default (reply with just the number for single choices, or `选 1,2` for multi-select; confirmation menus display `1. 确认` (Confirm) and `2. 取消` (Cancel) without a token — reply with just `1` or `2`). Telegram's numbered screen prompts `/confirm <token>` for confirmation. On Discord and Slack, numbered menus work in authorized DMs, while channels with cards off prompt you to continue in an authorized DM with `/menu` or use a slash command.
- **Mandatory two-step confirmation**: Write and billable actions triggered from cards, buttons, quick/quote replies, forms, or numbered menus **always require confirmation** (cannot be disabled). Every confirmation is single-use and valid for **60 seconds** — follow the actual prompt shown: click **Confirm** or **Cancel** on cards; when DingTalk or another channel shows the numbered confirmation menu, reply with just `1` to confirm or `2` to cancel (do not include the dot or label text); and send `/confirm <token>` or `/cancel` only when a token is provided. Turning off **Confirm Dangerous Commands** only skips confirmation for direct commands and text-based `/compose` in trusted private chats; cards, forms, numbered menus, and group commands still require confirmation.
- **Pre-execution re-checks**: Before executing a confirmed action, nSIM re-verifies the sender's permissions, channel enabled state, current SIM identity (preventing misdirected sends after a SIM swap), and automation version.
- **Group redaction and standard push boundary**: Automatic hiding of SMS bodies, verification codes, full phone numbers, full ICCIDs, and raw errors **applies only to command replies and interactive notification cards sent when both Take Commands and Interactive Cards are enabled** — in groups and channels, those show only counts, status, masked summaries, and login-protected links, while full details require an authorized private chat or an ephemeral reply (Discord and Slack). If either **Take Commands** or **Interactive Cards** is turned off, Telegram and similar channels fall back to standard push messages that can display full SMS bodies and verification codes in the group; the admin list restricts commands and cannot replace checking who receives group messages.
- **Lifetimes and rate limits**: Navigation buttons and idle sessions expire after **30 minutes**; quick-action bindings on SMS and missed-call notifications stay valid for **7 days** (immediately invalidated if bot credentials change or the channel is deleted). Built-in rate limits guard against floods (e.g., 6 SMS/min per user and 10 SMS/min per SIM, 3 keep-alive calls/min per user and per SIM, and serialized per-device control actions).
- **Rich media boundary**: MMS images and call recordings continue to send text summaries and login-protected links rather than uploading raw images or audio files to chat platforms.
