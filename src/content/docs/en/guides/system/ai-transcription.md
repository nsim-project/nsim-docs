---
title: Transcribe Calls with AI
description: Connect your own speech-to-text service to display live captions during calls and save sentence-by-sentence transcripts in Call Log.
sidebar:
  order: 5
---

After connecting an external speech-to-text service, nSIM displays **Live Captions** during active calls and saves the transcript automatically in the call log once you hang up. nSIM does not bundle an on-device speech model and supports two integration modes:

- **Full-Sentence Recognition**: outputs text after each spoken sentence using any standard OpenAI Whisper-compatible endpoint — broadly supported and low cost. This guide sets it up first.
- **Live Recognition** can run independently or alongside sentence recognition. A local streaming service without authentication can use an empty API key.

:::caution
Both sides of the call are sent to the configured service. The other party receives no automatic notice. Obtain consent first. Tests and recognition may incur fees.
:::

## Before You Begin

For full-sentence recognition, prepare an OpenAI `/audio/transcriptions`-compatible endpoint and model.

- **Cloud API**: for example, OpenAI (`https://api.openai.com/v1`, model `whisper-1`) or another OpenAI-compatible provider.
- **Self-hosted on LAN**: run Speaches, `faster-whisper-server`, or a similar service on your NAS or home server (endpoint shaped like `http://<host-ip>:8000/v1`).

**Caption Translation** is optional. Configure it under **Settings › AI Services** if you want translated captions. This service also powers [SMS translation](/en/guides/sms/translate-sms/) and on-demand [AI call summaries](/en/guides/calls/call-records/#generate-an-ai-call-summary) (each summary requires manual confirmation and sends text only, never audio).

## Configure Full-Sentence Recognition

1. Open **Settings › AI Services** and click **Full-Sentence Recognition**.
2. Turn on **Enabled**, then fill in **Endpoint** (up to `/v1`), **API Key**, and **Model**. If a self-hosted service does not require authentication, enter any placeholder string (such as `local`) in **API Key**.
3. Click **Save & Test (Billed)**. nSIM saves the settings first, then runs a real test request to verify connectivity; once **Connected** appears, the configuration is saved and active — no separate **Save** click is needed.

Return to the **AI Services** overview and confirm **How It Works** reads "Text appears after each sentence ends". To add live word-by-word drafts or automatically translate captions into the target language, configure **Live Recognition** and **Caption Translation** on the same page; see [AI Services](/en/reference/settings/#ai-services) for all options.

## Turn On Call Transcription

1. On the **AI Services** overview, click **Call Transcription Switch** (or go directly to **Settings › Voice**).
2. Turn on **Call Transcription** and click **Enable** in the first-time confirmation dialog.

Once enabled, the **AI Service** row displays "Translation not set up; original text only" (or "Translation enabled; captions include translations" if you also configured caption translation).

## Verify It Works

Place a call and watch **Live Captions** appear in the call UI, split by **Other Party** and **This Device** as each sentence finishes.

After hanging up, open the call in **Voice › Call Log** to view the sentence-by-sentence record under **Transcript**. If call recording is also enabled, clicking any transcript line jumps directly to that timestamp in the audio track. With **Caption Translation** enabled, you can also manually generate a topic, key points, and action items under **AI Call Summary**; see [Generate an AI Call Summary](/en/guides/calls/call-records/#generate-an-ai-call-summary).

## Next Steps

- The **Transcription** switch in **Live Captions** persists across calls. Turn it back on when needed. After brief network drops, captions resume and translations catch up.
- Adjust retention: transcripts are kept for 90 days by default and can be changed under **Settings › Data & Backup › Data Retention**; see [Data Retention](/en/reference/settings/#data-retention).
