---
title: Complete First-Time Setup
description: Create the administrator account, accept the license terms (optionally enabling the EVS codec), and confirm your region and public URL on first launch.
sidebar:
  order: 5
---

The first time you open the web console after installing nSIM, a 5-step setup wizard walks you through creating the administrator account, accepting the license terms, and setting your region and public URL.

## Before You Begin

- Start nSIM with [Docker](/en/guides/deploy/install-docker/), the [Linux binary](/en/guides/deploy/install-binary/), the [Windows app](/en/guides/deploy/install-windows/), or [macOS](/en/guides/deploy/try-on-mac/).
- The config file and its parent directory are writable by nSIM (creating the administrator account writes the hashed password back to `config/config.yaml`).

## Open the Console

The sign-in page remembers your language selection. Once setup is complete, sign in directly. The terms appear again only when you need to accept them again.

On first launch, Windows and native macOS desktop sessions listen only on the local machine by default (`http://127.0.0.1:6746`) and open the browser automatically; OrbStack on a Mac uses the same local address. On Linux or a NAS, use the host address, such as `http://<host>:6746`.

With no password configured, setup starts directly. On **Welcome to nSIM**, choose your **Language** (saved in this browser) and click **Continue**.

![First step of the initial setup wizard, letting you choose Simplified Chinese or English as the interface language](../../../guides/deploy/images/first-login/setup-language.png)

## Create an Administrator

Choose a username of up to 64 characters. Use a password of at least 8 characters and at most 72 bytes. It cannot consist entirely of whitespace, equal the default password or match the username. **Continue** saves the password hash and signs you in.

If the config file is not writable, check permissions on `config/config.yaml` and its directory. For Docker, remove `:ro` from the config mount and preserve the configuration, data and master key before recreating the container. Restarting interrupts calls and proxies. Wait until idle before restarting.

## Accept the License Terms

Use the table of contents to jump to a section. The text scrolls independently, keeping the checkbox and **Continue** at the bottom.

Read the terms and check **I have read and agree to the License Terms** to activate nSIM; this step has no **Skip** button. You can review the terms anytime under **Settings › About › License Terms**.

**EVS Codec** is optional and unchecked by default. This HD voice codec for VoWiFi and VoLTE involves third-party patents. You’re responsible for obtaining any required licenses. Select **Download and Enable EVS Codec** and confirm separately in the dialog. nSIM downloads and verifies the component in the background. A failed download won’t block activation. Regular calls work without EVS. You can [enable or disable EVS](/en/guides/calls/enable-evs/) later under **Settings › Voice › EVS Codec**.

## Confirm Region and Public URL

Review the next two steps against your actual setup; both can be changed later at any time:

- **Region** controls roaming detection and local VoWiFi routing. **Skip the rest** accepts the suggested region, so correct it first.

  ![Region step of the setup wizard, with China preselected based on Detected from modem network](../../../guides/deploy/images/first-login/setup-region.png)

- **Public URL** determines links in notifications. Use an address reachable from your phone. **Skip the rest** leaves the prefilled address unsaved.

## Finish Setup

The completion screen lists how many modems and SIMs were detected, and shows remaining suggestions under **Recommended** (**Set Up Authenticator**, **Set Up Notification Channels**, **Set Up HTTPS**). If no modems are detected, see [Modem Not Appearing or SIM Not Detected](/en/troubleshooting/modems-and-sim/).

When opened on a mobile browser, this screen also prompts you to add nSIM to your Home Screen. On iPhone, nSIM must be opened from the Home Screen to receive push notifications (see [Add nSIM to Your Home Screen](/en/guides/system/notifications/#add-nsim-to-your-home-screen)). The Home Screen app does not share sign-in state with Safari, so you will sign in once the first time you open it from the Home Screen.

Click **Get Started** to enter the console; no browser will show the first-time wizard again. Everything configured here can be changed later in **Settings**: language under **Settings › Appearance**, region and public URL under **Settings › Managed Devices**, and EVS under **Settings › Voice › EVS Codec**.

## If You Preconfigured a Password

If you already set `web.password` in the config file before starting nSIM, you will see the sign-in page instead of the administrator creation step. Sign in with the configured username and password, then complete the remaining four steps: language, license terms, region, and public URL.

![nSIM sign-in page with Username and Password fields and a Sign In button](../../../guides/deploy/images/first-login/login.png)

## Next Steps

- [Plug In a Modem and Send Your First SMS](/en/start/first-sms/)
- [Enable Two-Factor Authentication](/en/guides/system/two-factor/)
- [Put nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/) to make browser calls and receive push notifications
