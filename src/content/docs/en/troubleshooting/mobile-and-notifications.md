---
title: Missing Notifications or Mobile UI Issues
description: Troubleshoot missing SMS push alerts, Browser Push subscription failures, unresponsive bots, and mobile navigation or display glitches.
sidebar:
  order: 8
---

Match your symptom below when notifications do not arrive, chat bots stop replying to commands, or the mobile UI behaves unexpectedly. For initial channel setup, see [Receive Notifications](/en/guides/system/notifications/).

## SMS Arrives Without a Push Notification

Run a quick test first to tell whether the channel itself is broken or a rule/switch filtered the message out:

1. **Check channel status and send a test**: open the channel under **Notifications**. Check for **Setup Incomplete** (fill in any missing required fields) or **Paused** (click **Resume Notifications**). Once enabled, click **Send Test Notification** (for Browser Push, click **Send Test Push**; for bot channels with **Take Commands** enabled, you can also send `/menu` or `/help`).
2. **Test fails too (the channel itself cannot deliver)**: usually an expired token/secret or the host cannot reach the upstream API. Search for the channel name under **Diagnostics › Logs** to see the error. If your host cannot reach Telegram, Discord, or Slack directly, set **HTTP Proxy** under **Network** in the channel form (Telegram also supports **Custom API URL**). WeCom and DingTalk do not support HTTP proxies.
3. **Test succeeds, yet SMS alerts do not arrive**: check these four places in order:
   - **Matched an SMS forwarding rule**: once an SMS matches a rule under [SMS Forwarding](/en/guides/sms/forward-sms/), it is sent **only to the channels specified by that rule** instead of all channels. Open **Notifications › SMS Forwarding** and check for overly broad rules.
   - **SMS categories turned off in Notification Content**: open the channel, check **Notification Content**, and confirm **Verification Code SMS** and **Other SMS** are enabled.
   - **Conversation is muted**: muted threads still receive SMS without sending notifications. Open **Number Info** in that conversation and turn off **Mute**.
   - **Caught by an SMS blocking rule**: blocked messages do not trigger notifications. On the **SMS** page, open **⋯ › Blocking › Blocked Messages** (or go to **Settings › SMS › SMS Blocking**) to recover the message and adjust your rules; see [Block Spam SMS](/en/guides/sms/block-sms/).

If only the original arrives, check [SMS Push Language](/en/guides/sms/translate-sms/). A translation failure or timeout sends the original even when the channel works normally.

## Browser Push Won't Subscribe or Deliver

Match the message you see:

- **"Browser Push requires a secure connection. Open nSIM over HTTPS to subscribe."**: browsers allow web push only over `https://` or local `localhost`—LAN HTTP addresses such as `http://<host-ip>:6746` cannot subscribe. Set up an HTTPS entry point per [Place nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/), then open nSIM over HTTPS and subscribe.
- **No Subscribe button or unable to subscribe on iPhone / iPad**: iOS requires version 16.4 or later, and you **must add nSIM to the Home Screen first** and open it from that Home Screen icon to subscribe (opening directly in Safari does not expose web push). See [Add nSIM to Your Home Screen](/en/guides/system/notifications/#add-nsim-to-your-home-screen).
- **HarmonyOS NEXT phone receives no browser push**: the HarmonyOS NEXT browser does not currently support Web Push, and adding to the home screen creates a standard shortcut only. Use Feishu, QQ, WeCom, DingTalk, PushPlus, Telegram, or Email instead.
- **Subscription shows "Notifications blocked · Allow them in the browser’s site settings"**: once you tap Block/Deny, the browser will not prompt again. Change notification permission for this site to Allow in your browser's site settings, then return and click **Subscribe**.
- **Shows Subscribed, yet this device gets no alerts**:
  1. Browser Push subscribes **independently per device**. Open **Notifications › Browser Push** on the affected device and confirm **Subscription** reads **Subscribed**.
  2. If **This Browser** displays "Channel disabled. Subscriptions are kept, but nothing is sent.", go back to **Notification Channels** and turn on the **Browser Push** channel toggle.
  3. If this device shows "N failed deliveries in a row" under **Subscribed Devices**, click **Remove**, subscribe again on this device, and click **Send Test Push** to confirm.

## Bot Doesn't Reply to Commands

Confirm the channel is enabled with **Take Commands** on, and test with `/menu` or `/help` in an authorized direct chat first (in Discord server channels, use a slash command).

- **Channel disabled, Take Commands off, or another channel already uses this bot**: under **Notifications**, confirm the channel is **Enabled** and **Take Commands** is checked. Only one enabled channel per bot can take commands at a time.
- **Group or channel only replies to `/help` and rejects other commands**: group chats and channels require configured admins. Add your account under the matching field — **Admin ID** (and **Additional Admin IDs**) for Telegram, **Admin OpenIDs** for Feishu and QQ, or **Admin User IDs** for WeCom, DingTalk, Discord, and Slack — and make sure you are not posting as an anonymous admin, channel/group proxy identity, or bot account.
- **Chat is outside the allowed scope**: verify the chat ID matches your configuration — **Chat ID** (keep the leading minus sign for groups) on Telegram, **Chat IDs** on Feishu, **Recipients** on QQ, **Group Chat IDs** or **Direct Message User IDs** on WeCom, **Open Conversation IDs** or **Direct Message User IDs** on DingTalk, and **Channel IDs** on Discord and Slack.
- **Plain text ignored in Discord server channels, or Slack commands never fire**: Discord server channels do not listen to plain text — use a slash command (such as `/menu` or `/nsim`) or interactive button instead (plain text works only in DMs), and verify all 64-bit IDs are entered in full. Slack does not auto-sync commands; manually configure slash commands, Interactivity, and event subscriptions (`message.im` and `app_mention`) in your Slack App settings.
- **WeCom stops reconnecting, or DingTalk rejects messages**: WeCom shares one persistent connection per bot; if another client replaces it, nSIM stops reconnecting until you close the other client and save or reload the channel. DingTalk locks to the first organization it sees and rejects cross-organization events; also note that DingTalk **Card Template ID** currently falls back to Markdown and numbered menus.
- **Button click or `/confirm` says expired, rejected, or busy**: confirmation tokens expire after 60 seconds and navigation sessions after 30 minutes; actions are also rejected if the SIM changed, an automation was edited, or a rate limit was hit. Run `/menu` again or wait a moment and retry.
- **Host cannot reach the bot platform, or UI warns that runtime reload didn't fully complete**: configure **HTTP Proxy** under **Network** for Telegram, Discord, or Slack (Telegram also supports **Custom API URL**); WeCom and DingTalk do not support HTTP proxies. If you see a warning that settings were saved but runtime reload didn't fully complete, search the channel name under **Diagnostics › Logs** for credential or connection errors, fix them, and refresh channel status.

## Mobile Usage and Display Issues

In landscape, dismiss the keyboard and check the bottom toolbar for actions specific to this page. After going back online, wait for the live connection to recover before checking the page.

- **Phone does not ring on incoming calls**: web pages cannot ring continuously while a phone is locked or in the background. Use [Linphone](/en/guides/calls/linphone/) for lock-screen calling; see [Incoming Calls Do Not Ring or Callers Hear a Busy Tone](/en/troubleshooting/calls/#incoming-calls-do-not-ring-or-callers-hear-a-busy-tone) for more checks.
- **Cannot find Settings, Automation, or Diagnostics**: the mobile bottom bar cannot fit every tab—those three live under **More** at the far right of the bottom bar.
- **Layout misaligned, viewport shifted after keyboard opens, or taps unresponsive**:
  1. Open the same URL directly in Safari or Chrome to see whether the glitch happens only in the home screen app.
  2. Frontend records are separate from diagnostic bundles. Keep the file local and check addresses and request details before sharing an excerpt.
  3. Enable **Settings › Developer Options**, then open **Diagnostics › Frontend Records** on the affected phone and tap **Export to File**.
  4. Note your phone model, OS version, launch mode (browser vs. home screen icon), and active keyboard/IME, then report it following [Collect Information Before Asking for Help](/en/troubleshooting/get-help/).
