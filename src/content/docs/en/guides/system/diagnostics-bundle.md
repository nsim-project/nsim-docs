---
title: Export Diagnostic Bundles and Save Snapshots
description: Export an automatically redacted diagnostic bundle with optional age encryption for issue reports, or save an in-memory log snapshot right when an issue happens.
sidebar:
  order: 6
---

When VoWiFi drops, call audio goes silent, or a device misbehaves and you need to attach troubleshooting data to a GitHub Issue or share it with developers, export an automatically redacted diagnostic bundle directly from the web UI. The bundle downloads only to your computer or phone and is never uploaded automatically.

## Export a Diagnostic Bundle

If you want to capture detailed in-memory communication logs right after reproducing an issue, [save a snapshot manually](#save-a-snapshot-manually) first, then export the bundle.

1. Open **Settings › Feedback & Logs** (you can also click **Diagnostic Bundle** on the **Diagnostics** page, or **Export Diagnostic Bundle** under **Settings › About**).
2. Under **Export Settings**, choose a **Time Range** matching the incident (**Last 24 Hours** by default; options run from **Last 1 Hour** to **Last 7 Days**, or **Custom**). If only one device is affected, select it under **Device**; otherwise leave **All Devices**.
3. Choose an **Export Mode**:
   - **GitHub Encrypted** (default, up to 20 MB): intended for public GitHub Issues. Official releases encrypt the redacted archive with [age](https://age-encryption.org), leaving only an info file and a summary containing no private data outside the encrypted layer.
   - **Local Plaintext** (up to 50 MB): outputs a redacted plaintext zip for your own local inspection. Do not upload it directly to public pages.
4. Optional: add a brief note under **Problem Description** (for example, "No audio on either side after call connects"); this text is redacted on export as well.
5. Check **Export Summary** (click into **Package Contents** to inspect included file categories and estimated redaction counts), then click **Generate and Download Bundle**. Generation can take over ten seconds and keeps running even if you leave the page; your browser downloads the zip automatically when ready.

The estimate samples live data, saved records, and logs. The actual size can vary. Cancel a slow preview and shorten the time range. The bundle excludes update rollback snapshots.

## After Exporting

When **Export Result** appears, click **Copy Safe Summary**, then click **Create GitHub Issue**. Paste the summary into the issue body and attach the encrypted diagnostic bundle you downloaded.

## What the Diagnostic Bundle Redacts

During export, nSIM applies redaction rules to every line with no raw-export option:

- **All credentials masked**: auth headers, cookies, API keys, passwords, private keys, proxy and subscription credentials, and notification secrets are replaced with `***`.
- **Identifiers replaced with aliases**: IMSIs, IMEIs, ICCIDs, EIDs, phone numbers, and card-reader card IDs are hashed with a per-bundle random salt into consistent short aliases — you can correlate the same SIM within one bundle, but aliases cannot be reversed or matched across bundles.
- **Message payloads reduced to lengths**: SMS text, USSD text, and DTMF digits keep only placeholders and character lengths, never the actual content.
- **Troubleshooting context preserved**: device names, device IDs, network and gateway IPs, ports, and SIP/IKE status codes.

Runtime status snapshots and redacted configuration always reflect the moment of export and do not roll back with **Time Range**.

Redaction covers numeric terminal identifiers and folded SIP headers. Keep notes to the time, symptoms, and steps taken. Leave out real numbers and SMS text.

## Save a Snapshot Manually

nSIM keeps recent detailed communication logs in memory and dumps them to disk automatically when errors or process faults occur. If something misbehaves without logging an error (such as two-way silent audio after connecting), capture a snapshot manually:

1. Open **Diagnostics** and click **More › Flight Records**.
2. Under **Save Snapshot**, select a **Device** (or leave **All Devices**) and optionally add a **Note**.
3. Click **Save Snapshot Now**.

A new entry appears under **Saved Snapshots**. When you later export a diagnostic bundle covering that timestamp, this snapshot is automatically redacted and included.

:::caution
Clicking **Download** directly in **Saved Snapshots** downloads **unredacted raw data** containing real phone numbers, SIM IDs, public IPs, and signaling payloads. Never upload or share these files publicly — always export a diagnostic bundle under **Settings › Feedback & Logs** before sharing.
:::

## Optional: Inspect an Encrypted Archive Locally

To verify what is inside an encrypted archive before attaching it to an issue, expand **Verify Encrypted Archive** under **Export Result** and click **Download** to save the **One-Time Verification Key** (`nsim-diag-verify-key.txt`). With the open-source `age` tool installed locally, run the **Verify Command** shown on the page:

```bash
unzip -p <bundle-filename>.zip bundle.zip.age | age -d -i nsim-diag-verify-key.txt > verified.zip
```

Leaving the page or clicking **Clear Verification Key** removes the key download link from your browser. A key file you already downloaded continues to decrypt that specific bundle — **never upload it alongside the bundle to GitHub**, and delete it once you finish checking.

:::note
Use the web console for diagnostic bundles and flight records. API keys created with grouped permissions cannot export them.
:::

## Related Pages

- [Collect Information Before Asking for Help](/en/troubleshooting/get-help/)
- [Diagnostics Page](/en/reference/diagnostics/)
