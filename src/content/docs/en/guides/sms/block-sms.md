---
title: Block Spam SMS
description: Block promotional and spam SMS by number, keyword, or Yellow Pages category, and recover false positives from Blocked Messages.
sidebar:
  order: 3
---

Once a blocking rule is active, matching promotional or spam SMS messages **skip conversations, send no notifications, and do not trigger SMS forwarding rules or automations**. By default they are moved to **Blocked Messages** and kept for **90 days** before automatic cleanup (adjustable under **Settings › Data & Backup › Data Retention › Blocked Messages**), so you can recover false positives at any time.

## Add a Blocking Rule

The list shows the count of enabled rules. For false positives, check active regular expressions first. When reprocessing a message, nSIM checks both the inbox and blocked messages for duplicates. Look in both places for missing messages.

1. Open **SMS › Blocking**:
   - **Mobile / touch shortcut**: On the **SMS** page, long-press the conversation you want to block and select **Block This Number**. The sender number is prefilled and you can jump straight to step 3.
   - **Desktop or manual setup**: Desktop has no conversation long-press action. On the **SMS** page, click **⋯** › **Blocking** in the top-right corner (or go to **Settings › SMS › SMS Blocking**), then click **New Rule**.
2. Choose what to match under **Match On**:
   - **Number**: pick **Is**, **Starts with**, or **Regex**, and enter the number (such as `10690`).
   - **Content**: pick **Contains** or **Regex**, and enter a keyword (such as `unsubscribe`).
   - **Yellow Pages category**: pick a category (such as advertising/telemarketing) or a number type (such as `106`-prefixed SMS port numbers). Category matching uses the local Yellow Pages directory and your own manual labels — see [Identify Incoming Callers](/en/guides/calls/caller-id/).
3. Optionally limit the rule to a single card under **SIM**; it applies to **All SIMs** by default.
4. Choose the action under **On Match**: start with **Move to Blocked** until you are confident the rule does not catch verification codes. Choosing **Delete permanently (can’t be recovered)** drops matching messages immediately with no way to recover them.
5. Add an optional **Note**, leave **Enable** turned on, and click **Save**.

![SMS Blocking page showing the Blocked Messages entry, blocking rules list, and messages inside Blocked Messages](../../../guides/sms/images/block-sms/blocking-page.png)

Saved rules appear under **Rules** with their scope, action, and total hit count, and can be toggled on or off at any time.

## Recover a Falsely Blocked Message

1. On the **SMS › Blocking** page, open **Blocked Messages**. Type a keyword in **Search numbers or content** and press Enter to filter; each entry shows its timestamp and the rule that matched it.
2. Click **Restore to Inbox** on the message you want back.

Restored messages return to their normal conversation (marked as read, without re-sending notifications). If a rule is too broad, tighten its match condition or toggle it off right away.
