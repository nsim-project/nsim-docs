---
title: Transcribe Calls with AI
description: Connect your own speech-to-text service to display live captions during calls and save sentence-by-sentence transcripts in Call Log.
sidebar:
  order: 5
---

After connecting an external speech-to-text service, nSIM displays **Live Captions** during active calls and saves the transcript automatically in the call log once you hang up. nSIM does not bundle an on-device speech model and supports two integration modes:

- **Full-Sentence Recognition**: outputs text after each spoken sentence using any standard OpenAI Whisper-compatible endpoint — broadly supported and low cost. This guide sets it up first.
- **Live Recognition**: streams interim drafts word by word using a WebSocket API such as Deepgram or OpenAI Realtime, and can be layered on top when needed.

:::note
When enabled, audio from both sides of the call is sent to the recognition service you configure (cloud APIs incur usage fees; if privacy is a priority, point to a self-hosted Whisper server on your LAN). Follow local laws regarding call recording and transcription.
:::

## Before You Begin

Have an OpenAI `/audio/transcriptions`-compatible speech-to-text service ready and note its endpoint URL, API key, and model name:

- **Cloud API**: for example, OpenAI (`https://api.openai.com/v1`, model `whisper-1`) or another OpenAI-compatible provider.
- **Self-hosted on LAN**: run Speaches, `faster-whisper-server`, or a similar service on your NAS or home server (endpoint shaped like `http://<host-ip>:8000/v1`).

Under **Settings › AI Services › Caption Translation**, enter the translation endpoint, API key, and model, then enable the service. This service also powers [SMS translation](/en/guides/sms/translate-sms/). Before enabling automatic translation or translated notifications, make sure you’re comfortable sending messages to that service. SMS translation works without call transcription. Run a test to see sample output and latency. With no target set, captions follow the interface language and SMS set to **Same as AI Service** defaults to Simplified Chinese.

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

After hanging up, open the call in **Voice › Call Log** to view the sentence-by-sentence record under **Transcript**. If call recording is also enabled, clicking any transcript line jumps directly to that timestamp in the audio track.

## Next Steps

- Pause mid-call: turn off **Transcription** inside the **Live Captions** panel.
- Adjust retention: transcripts are kept for 90 days by default and can be changed under **Settings › Data & Backup › Data Retention**; see [Data Retention](/en/reference/settings/#data-retention).
