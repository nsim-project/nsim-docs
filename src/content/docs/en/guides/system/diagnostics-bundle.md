---
title: Export Diagnostic Bundles and Save Snapshots
description: Export an automatically redacted diagnostic bundle with optional age encryption for issue reports, or save an in-memory log snapshot right when an issue happens.
sidebar:
  order: 6
---

When VoWiFi drops, call audio goes silent, or a device misbehaves and you need to attach troubleshooting data to a GitHub Issue or share it with developers, export an automatically redacted diagnostic bundle directly from the web UI. The bundle downloads only to your computer or phone and is never uploaded automatically.

## Export a Diagnostic Bundle

If you want to capture detailed in-memory communication logs right after reproducing an issue, [save a snapshot manually](#save-a-snapshot-manually) first, then export the bundle.

Without a public key, nSIM defaults to **Local Plaintext** and may produce a plaintext file even if you request encryption. Keep plaintext, raw snapshots and verification keys on your device.

1. Open **Settings › Feedback & Logs** (you can also click **Diagnostic Bundle** on the **Diagnostics** page, or **Export Diagnostic Bundle** under **Settings › About**).
2. Under **Export Settings**, choose a **Time Range** matching the incident (**Last 24 Hours** by default; options run from **Last 1 Hour** to **Last 7 Days**, or **Custom**). If only one device is affected, select it under **Device**; otherwise leave **All Devices**.
3. Choose an **Export Mode**:
   - **GitHub Encrypted** (up to 20 MiB) for issue reports. Verify the result before attaching it.
   - **Local Plaintext** (up to 50 MiB) for local inspection only.
4. Describe the symptoms under **Problem Description**. Leave out numbers, addresses and credentials.
5. Select **Estimated Size** under **Export Summary** to review **Package Contents**, then choose **Generate and Download Bundle**. The browser downloads the zip when ready.

The estimated size may differ from the actual download. Shorten the time range if previews are slow. Bundles exclude rollback snapshots.

## After Exporting

**Create GitHub Issue** appears only when **GitHub Encrypted** produced an encrypted file. For a plaintext result, keep the file local and choose **Regenerate Encrypted GitHub Bundle**. Changing the selection alone leaves the downloaded file unchanged.

1. Choose **Copy Safe Summary** and review the description, device names and addresses locally. Check the `Mode` line for `age X25519 encrypted`.
2. Open the outer zip. Check that `triage-summary.json` shows `encrypted` as `true`, that `bundle.zip.age` is present and that there are no plaintext logs. Review the visible summary and `README.txt`. **If in doubt, leave the file off the issue.**
3. Opening **Create GitHub Issue** sends the original summary to GitHub in the URL. If it needs editing, open a [blank issue](https://github.com/nsim-project/nsim-release/issues/new/choose) and paste your revised text. Attach only a verified encrypted bundle, by hand.

## What the Diagnostic Bundle Redacts

nSIM applies redaction rules during export. Review any visible details before sharing.

- **Credentials**. Redaction covers recognized passwords, keys, cookies and authorization headers.
- **Identifiers replaced with aliases**: IMSIs, IMEIs, ICCIDs, EIDs, phone numbers, and card-reader card IDs are hashed with a per-bundle random salt into consistent short aliases — you can correlate the same SIM within one bundle, but aliases cannot be reversed or matched across bundles.
- **Message payloads reduced to lengths**: SMS text, USSD text, and DTMF digits keep only placeholders and character lengths, never the actual content.
- **Troubleshooting context preserved**: device names, device IDs, network and gateway IPs, ports, and SIP/IKE status codes.

Runtime status snapshots and redacted configuration always reflect the moment of export and do not roll back with **Time Range**.

Redaction covers numeric terminal identifiers and folded SIP headers. Keep notes to the time, symptoms, and steps taken. Leave out real numbers and SMS text.

## Save a Snapshot Manually

nSIM keeps recent detailed communication logs in memory and dumps them to disk automatically when errors or process faults occur. If something misbehaves without logging an error (such as two-way silent audio after connecting), capture a snapshot manually:

1. Open **Diagnostics › Flight Records**. On a phone, look in the **⋯** menu.
2. Under **Save Snapshot**, select a **Device** (or leave **All Devices**) and optionally add a **Note**.
3. Click **Save Snapshot Now**.

A new entry appears under **Saved Snapshots**. When you later export a diagnostic bundle covering that timestamp, this snapshot is automatically redacted and included.

:::caution
Clicking **Download** directly in **Saved Snapshots** downloads **unredacted raw data** containing real phone numbers, SIM IDs, public IPs, and signaling payloads. Never upload or share these files publicly — always export a diagnostic bundle under **Settings › Feedback & Logs** before sharing.
:::

## Optional: Inspect an Encrypted Archive Locally

To verify what is inside an encrypted archive before attaching it to an issue, expand **Verify Encrypted Archive** under **Export Result** and click **Download** to save the **One-Time Verification Key** (`nsim-diag-verify-key.txt`). With the open-source `age` tool installed locally, use Bash and replace `bundle.zip` with the downloaded filename. Keep the decrypted files and key local.

```bash
set -o pipefail
umask 077 && out=$(mktemp -d) &&
unzip -p 'bundle.zip' bundle.zip.age | age -d -i 'nsim-diag-verify-key.txt' > "$out/verified.zip" &&
echo "$out/verified.zip"
```

Refreshing, signing out or clicking **Clear Verification Key** removes the key download link from your browser. A key file you already downloaded continues to decrypt that specific bundle — **never upload it alongside the bundle to GitHub**, and delete it once you finish checking.

:::note
The bundle and flight record APIs require an `admin` key with no device restrictions.
:::

## Related Pages

- [Collect Information Before Asking for Help](/en/troubleshooting/get-help/)
- [Diagnostics Page](/en/reference/diagnostics/)
