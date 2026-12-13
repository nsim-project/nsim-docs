---
title: Speed Up GitHub Downloads
description: Benchmark and select the fastest public GitHub mirror proxies to speed up proxy kernel and Yellow Pages directory downloads.
sidebar:
  order: 5
---

nSIM downloads two kinds of files from GitHub: the **proxy kernel (sing-box)** and the **Yellow Pages business directory** (carrier configs and EVS codec downloads from official domains do not use GitHub mirrors). When direct connections to GitHub are slow or time out on your network, you can benchmark and enable mirror proxies here. Every downloaded file is verified against its checksum, so a mirror cannot tamper with the contents.

## Run a Speed Test and Pick the Fastest Mirror

1. Open **Settings › GitHub Mirrors** and confirm **Enable** is checked.
2. Under **Speed Test**, click **Run Speed Test** and wait for the built-in mirror proxies and **Direct to GitHub** to report timings (you can click **Stop Speed Test** at any time without losing completed results).
3. Click **Sort by Speed Test** to move working mirrors to the top, ordered fastest to slowest.
4. Click **Save**.

![Speed test results showing four mirror proxies labeled available with timings, slower than direct, or Unavailable: Timed out, alongside the Direct to GitHub timing](../../../guides/proxy/images/github-mirror/mirror-speedtest.png)

If the speed test shows **Direct to GitHub** is already fastest, uncheck **Enable** and click **Save** to connect directly instead.

Changes take effect immediately—go back to **Settings › Proxy Kernel** or **Settings › Yellow Pages** and start the download again.

Moving or deleting a URL only edits the draft. Save to change the download order. Mirrors cannot change the verification keys for nSIM update manifests or enable self-updates.

## Add Your Own Mirror URL

If none of the built-in mirrors work well on your network, add your own self-hosted or preferred mirror prefix:

1. Under **Mirror Proxies**, click **Add Proxy** and enter the URL prefix (for example, `https://example.com/`).
2. Optional: click **Run Speed Test** to verify it (the speed test includes unsaved edits).
3. Click **Save**.

Editing the list switches it to a custom list; to go back to the defaults later, click **Restore Built-in** and save. For URL format rules, maximum entry count, and config-file precedence, see [GitHub Mirrors](/en/reference/settings/#github-mirrors).
