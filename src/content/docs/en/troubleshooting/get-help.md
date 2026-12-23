---
title: Collect Information Before Asking for Help
description: How to export a redacted diagnostic bundle, gather hardware probe output with no private data, describe symptoms clearly, and know which files never to share publicly.
sidebar:
  order: 9
---

Gather the details below before opening a GitHub Issue or posting in the community group so others can diagnose the problem without rounds of follow-up questions.

## Export a Diagnostic Bundle First

For almost all runtime problems (VoWiFi, VoLTE, calls, SMS, proxies, or device recovery), exporting a redacted diagnostic bundle is enough—you do not need to dig through logs or redact lines by hand:

1. Open **Settings › Feedback & Logs** (or click **Diagnostic Bundle** on the **Diagnostics** page).
2. Choose a **Time Range** covering when the issue happened, select the affected **Device**, and set **Export Mode** to **GitHub Encrypted**.
3. Write a brief summary in **Problem Description**, then click **Generate and Download Bundle**.
4. Once generated, click **Copy Safe Summary**, then click **Create GitHub Issue**. Paste the summary into the issue body and attach the downloaded bundle.

:::note[GitHub Issue or Telegram group?]
**GitHub Encrypted** bundles can only be decrypted by the maintainers—other users in the Telegram group cannot open them. Attach the encrypted bundle to a GitHub Issue; when asking in the Telegram group, paste the output from **Copy Safe Summary** along with masked screenshots.
:::

For details and instructions on inspecting an encrypted bundle yourself with the **One-Time Verification Key**, see [Export Diagnostic Bundles and Save Snapshots](/en/guides/system/diagnostics-bundle/).

## Extra Materials by Problem Type

| Problem | Include Alongside the Diagnostic Bundle |
| --- | --- |
| New modem compatibility, driver detection, or USB device missing | Run the hardware probe command `nsim probe --active --json` (Docker: `docker exec nsim /app/nsim probe --active --json`)—it contains no private data, outputting only model and driver info with no phone numbers or card IDs—and attach the JSON output; see [Detecting Hardware with `nsim probe`](/en/reference/supported-modems/#detecting-hardware-with-nsim-probe). |
| UI bug or mobile display misalignment | Enable **Settings › Developer Options**, open **Diagnostics › Frontend Records** on the affected device, click **Export to File**, and include your phone model, OS version, launch mode, and keyboard/IME. |
| Web UI will not open or startup failure | Output of `docker compose logs --tail 200` (binary install: `journalctl -u nsim -n 200`) and `curl -i http://127.0.0.1:6746/ready`. |
| Unexpected behavior with no error message | Open **Diagnostics › More › Flight Records**, click **Save Snapshot Now**, then export a diagnostic bundle covering that timestamp. |

## Describe the Symptoms Clearly

Include the version from **Settings › About**, the time, and the redacted error category. For startup issues, say whether the readiness check showed startup, maintenance, or normal operation.

Include as many of these details as you can:

- The **Version** line from **Settings › About** (already included in the safe summary).
- What you did, what you expected, what actually happened, and any UI message copied verbatim.
- Which device was affected (use the device ID shown in the web UI, not volatile interface names like `wwan0`).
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

- Bug reports and modem compatibility feedback (recommended): generate a bundle under **Settings › Feedback & Logs** and click **Create GitHub Issue**, or go directly to [GitHub Issues](https://github.com/nsim-project/nsim-release/issues/new/choose).
- Private security vulnerability reports: submit via [GitHub Private Vulnerability Reporting](https://github.com/nsim-project/nsim-release/security/advisories/new)—do not disclose security details in public issues.
- Releases and documentation source: [nsim-release](https://github.com/nsim-project/nsim-release) · [nsim-docs](https://github.com/nsim-project/nsim-docs).
- Community group and announcements: Telegram group [t.me/nSIMGroup](https://t.me/nSIMGroup) and announcement channel [t.me/nSIMcc](https://t.me/nSIMcc) (also linked under **Settings › About** in the web UI).
