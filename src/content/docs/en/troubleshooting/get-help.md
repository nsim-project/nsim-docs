---
title: Collect Information Before Asking for Help
description: How to export a redacted diagnostic bundle, gather hardware probe output with no private data, describe symptoms clearly, and know which files never to share publicly.
sidebar:
  order: 9
---

Gather the details below before opening a GitHub Issue or posting in the community group so others can diagnose the problem without rounds of follow-up questions.

## Export a Diagnostic Bundle First

Keep raw logs, frontend records, command output and plaintext bundles local. Check the summary and any attachments before sharing.

1. Open **Settings › Feedback & Logs** (or click **Diagnostic Bundle** on the **Diagnostics** page).
2. Choose a **Time Range** covering when the issue happened, select the affected **Device**, and set **Export Mode** to **GitHub Encrypted**.
3. Write a brief summary in **Problem Description**, then click **Generate and Download Bundle**.
4. **Create GitHub Issue** appears only when **GitHub Encrypted** produced an encrypted file. For a plaintext result, keep the file local and choose **Regenerate Encrypted GitHub Bundle**. Changing the selection alone leaves the downloaded file unchanged.
5. Choose **Copy Safe Summary** and review the text locally. Check the outer zip for `bundle.zip.age`, `encrypted: true` in `triage-summary.json` and no plaintext logs. Review the visible summary and `README.txt` before manually attaching a verified encrypted bundle.

Opening **Create GitHub Issue** sends the original summary to GitHub in the URL. For edits, paste your revised text into a [blank issue](https://github.com/nsim-project/nsim-release/issues/new/choose). In a group chat, share a reviewed summary and masked screenshots.

For details and instructions on inspecting an encrypted bundle yourself with the **One-Time Verification Key**, see [Export Diagnostic Bundles and Save Snapshots](/en/guides/system/diagnostics-bundle/).

## Extra Materials by Problem Type

| Problem | Include Alongside the Diagnostic Bundle |
| --- | --- |
| New modem, driver or USB detection | Start with `nsim probe --json` (Docker uses `docker exec nsim /app/nsim probe --json`). Review the [redacted report](/en/reference/supported-modems/#detecting-hardware-with-nsim-probe) and share only relevant model and driver details. |
| Mobile or web UI | Open **Diagnostics › Frontend Records** with **Developer Options** enabled. Share a redacted excerpt with the phone model, OS and keyboard. |
| Startup or access failure | Check `docker compose logs --tail 200` or `journalctl -u nsim -n 200` locally and report the error and `/ready` status without identifiers. |
| Unexpected behavior with no error message | Open **Diagnostics › Flight Records**, click **Save Snapshot Now**, then export a diagnostic bundle covering that timestamp. |

## Describe the Symptoms Clearly

Include the version from **Settings › About**, the time, and the redacted error category. For startup issues, say whether the readiness check showed startup, maintenance, or normal operation.

Include as many of these details as you can:

- The **Version** line from **Settings › About** (already included in the safe summary).
- What you did, what you expected, what actually happened, and any UI message copied verbatim.
- A device nickname in place of its identifier.
- Approximate time the issue occurred and whether it reproduces consistently.
- The SIM's home country, carrier, and whether it is currently roaming.

## Files You Must Never Share Publicly

:::danger
Never post any of the following files to GitHub, chat groups, or any public channel:

- **Backup archives and raw `config.yaml`**: they expose all SMS and call privacy data, your sign-in password, the master key, and saved service credentials.
- **Raw `.log` files downloaded directly from Flight Records**: these are unredacted local logs.
- **The diagnostic bundle's One-Time Verification Key**: keep it strictly for local inspection; never upload it alongside the bundle.
- **Update state files, rollback snapshots, and database copies.** They may contain deployment details and user data.
:::

Prefer the automatically redacted diagnostic bundle. Before taking screenshots, enable **Hide Numbers and Card IDs** under **Settings › Appearance**. Before copying logs, manually remove phone numbers, terminal identity previews, network snapshots, SMS originals and translations, SIM and device identifiers (IMSI, ICCID, EID, IMEI), public IPs, API keys, and other secrets.

## Where to Get Help

- For bug reports and compatibility feedback, use [GitHub Issues](https://github.com/nsim-project/nsim-release/issues/new/choose).
- Private security vulnerability reports: submit via [GitHub Private Vulnerability Reporting](https://github.com/nsim-project/nsim-release/security/advisories/new)—do not disclose security details in public issues.
- Releases and documentation source: [nsim-release](https://github.com/nsim-project/nsim-release) · [nsim-docs](https://github.com/nsim-project/nsim-docs).
- Community group and announcements: Telegram group [t.me/nSIMGroup](https://t.me/nSIMGroup) and announcement channel [t.me/nSIMcc](https://t.me/nSIMcc) (also linked under **Settings › About** in the web UI).
