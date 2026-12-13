---
title: Forward SMS to Other Channels
description: Route SMS matching keywords, regexes, senders, or specific SIMs to dedicated notification channels such as a family group or email.
sidebar:
  order: 2
---

Use SMS forwarding rules when you want specific messages routed to another destination — such as forwarding verification codes to a family Telegram group or sending one SIM's billing alerts to email. If you only want incoming SMS notifications for yourself, you do not need forwarding rules; configure a notification channel directly as described in [Receive Notifications](/en/guides/system/notifications/).

Keep one core rule in mind before starting: **an SMS that matches a forwarding rule is sent only to the channels checked in that rule and skips default channel notifications**. Unmatched messages continue to use your default notification channels as usual.

## Add a Forwarding Rule

Here is the most common example — forwarding SMS messages containing several verification-code keywords to Telegram:

1. Open **Notifications › SMS Forwarding** (or open **⋯** › **Forwarding** from the top-right corner of **SMS**) and click **New Rule**.
2. Enter a clear **Name** (such as `Forward Codes`) and leave **Enable** checked.
3. Configure the matching scope under **Conditions**:

   :::caution
   **Do not leave all conditions empty.** A rule with no conditions matches every incoming SMS, overriding default notifications so you stop receiving normal SMS alerts completely.
   :::

   - **Device**: leave on **All devices**, or pick from **Online Devices** or **SIMs in Online Devices**. Picking by SIM keeps the rule working even if you move that card to another modem; the dropdown lists currently online devices and SIMs when creating a rule.
   - **Keyword**: matches a single substring by default. To match multiple terms at once (such as `code|OTP|verification`), expand **More Conditions** and check **Match Keyword as Regex**; the field label switches to **Regex**, where you can enter `code|OTP|verification`.
   - **More Conditions** (optional): narrow further by **Sender** (substring match on number or label), **Source** (**Any**, **VoWiFi**, or **Cellular**), and time window (**Start Time** / **End Time**), and switch **Match** between **All conditions** and **Any condition**.
4. Select one or more destinations under **Forward To**:
   - **Forward to others while still getting notified yourself**: because matched messages bypass default pushes, **check your own notification channel here too**.
   - **Forward to a dedicated group or address**: click **New Target…** to add a forwarding-only destination (pick the channel type, fill in its details, and it is checked automatically after saving). Forwarding-only targets stay out of the main **Notifications** list and never receive default alerts; click **Edit** on the row to change, pause, or delete one.
   - If no channel is checked, matched messages are not pushed anywhere (they are still saved in your inbox).
5. Optionally adjust **Priority** under **Order** (lower numbers are evaluated first). When multiple rules match, nSIM continues evaluating later rules and merges all target channels by default; check **Stop on Match** to stop checking subsequent rules once this one hits.
6. Review rules in priority order and use 24-hour times. Check which destinations remain after **Stop on Match** and whether any are paused. Click **Save**.

You can toggle rules on or off from the list at any time, or open a rule and delete it at the bottom. If a notification channel or target is still referenced by a rule, nSIM blocks deletion and lists the dependent rules — uncheck it in those rules first.

## Test and Troubleshoot

Including a translation sends the text to your configured AI service. nSIM waits up to about 3.5 seconds for verification codes and 8 seconds for other SMS, falling back to the original on failure. It rechecks rules and destinations before sending, so a late translation won’t reach a paused channel. See [Translate SMS and Notifications](/en/guides/sms/translate-sms/).

- **Verify channel delivery**: click **Send Test Notification** when creating or editing a destination channel to confirm the bot token, chat ID, or HTTP proxy works.
- **Verify rule matching**: send a test SMS containing your keyword to the target SIM. If it is not forwarded, check that the rule is enabled, confirm the conditions are not overly strict (such as enabling regex with a typo or leaving **Match** on **All conditions** unintentionally), verify the target channel is not **Paused**, and inspect **Diagnostics** logs or [Missing Notifications or Mobile UI Issues](/en/troubleshooting/mobile-and-notifications/).
