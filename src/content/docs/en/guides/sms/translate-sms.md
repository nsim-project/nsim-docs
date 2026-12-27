---
title: Translate SMS and Notifications
description: Translate individual messages, automatically translate incoming SMS, or receive original, translated, or bilingual notifications.
sidebar:
  order: 4
---

Translate an occasional message on demand. For frequent messages in another language, translate new arrivals automatically or translate only your notifications.

:::caution
Translation sends message text to your configured AI service, which may charge fees. Even with automatic translation off, translating or retranslating a message and requesting translated notifications can still send text to that service. To keep SMS out of the translation service, turn off automatic translation, choose **Original Text Only** for notifications, and avoid manual translation.
:::

## Test the Translation Service

1. Configure and enable the [translation service](/en/guides/system/ai-transcription/) under **Settings › AI Services › Caption Translation**. SMS and call captions share this service. SMS translation works without voice transcription.
2. Open **Settings › SMS › SMS Translation** and click **Test Translation Service** to see the response time and a sample translation.
3. Choose a **Target Language**. Options include Simplified Chinese, Traditional Chinese (Taiwan or Hong Kong), English, Japanese, Korean, French, German, Spanish, and Russian. **Same as AI Service** uses the caption translation target, falling back to Simplified Chinese if that’s also blank.

## Translate One Message

Open the message menu in a conversation, select **Translate Message**, and confirm. The translation appears below the original. Click **Retranslate** for another attempt or **Copy Translation (with Original)** to share both texts for review.

nSIM replaces verification codes, amounts, links, and email addresses with placeholders during translation and restores them afterward. This cannot hide every personal detail. Look for a truncation warning on messages longer than 2,000 characters. Check the original before paying, signing in, or opening a link.

## Translate Incoming SMS Automatically

Under **SMS Translation**, enable **Translate Incoming SMS** and confirm. This applies only to new arrivals. You can still translate older messages individually. nSIM stores translations alongside originals and deletes them when you permanently delete the message.

## Choose What Notifications Include
Choose **Settings › SMS › SMS Push Language**. The [notification channels](/en/guides/system/notifications/) view edits the same preference with shorter labels (**Original**, **Chinese**, **English**, **Original + Translation**). Inbox translation is independent.
Find **SMS Push Language** under [notification channels](/en/guides/system/notifications/). It works independently of automatic translation in the inbox.

| Option | Notification |
| --- | --- |
| **Original Text Only** | Sends immediately without waiting for translation |
| **Simplified Chinese Translation** | Prefers the Chinese translation |
| **English Translation** | Prefers the English translation |
| **Bilingual (Original + Translation)** | Includes both texts |

Even with a single translation language, messages containing codes, amounts, or links include the original. nSIM waits up to about 3.5 seconds for verification codes and 8 seconds for other SMS. It sends the original if the request times out, the service is unavailable, the queue is full, or the result is unreliable. If no notification arrives, check [forwarding rules](/en/guides/sms/forward-sms/) and channel status first.
