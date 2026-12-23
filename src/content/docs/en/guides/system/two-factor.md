---
title: Enable Two-Factor Authentication
description: Protect an internet-accessible nSIM web UI with an authenticator app or verification codes sent over a notification channel.
sidebar:
  order: 2
---

If you expose nSIM to the public internet through a reverse proxy, enable two-factor authentication; if you only access nSIM on your home LAN or a Tailscale/WireGuard network, enabling it is optional.

nSIM offers two second-factor methods that you can use individually or together as backups for each other:

- **Authenticator** (recommended): an offline 6-digit TOTP app on your phone (such as Google Authenticator, Microsoft Authenticator, or 1Password) that needs no external network.
- **Verification Codes via Notifications**: sends a one-time code through one of your configured notification channels when signing in.

## Set Up an Authenticator App

1. Open **Settings › Account & Security**, and click **Set Up Authenticator** under **Authenticator**.
2. Enter your sign-in password in **Current Password** and click **Generate QR Code**.
3. Scan the QR code with your authenticator app (or enter **Secret Key** manually if you cannot scan).
4. Enter the 6-digit number from the app in **6-Digit Code** and click **Enable**.
5. The page displays 10 one-time **Recovery Codes** — **they are shown only once**. Click **Copy**, store them somewhere safe off your phone, and click **I’ve Saved Them**.

:::caution
Each recovery code works only once. If you lose your phone without saved recovery codes, you cannot sign in through the web UI and will need to reset access on the host; see [Cannot Open the UI or Sign In](/en/troubleshooting/login-and-access/).
:::

Once complete, **Status** under **Authenticator** shows **Enabled**. After signing out, signing back in prompts for a 6-digit code (or a recovery code) after your username and password.

## Enable Verification Codes via Notifications

Notification verification codes can serve as a backup alongside an authenticator app, or run on their own.

This channel receives nSIM sign-in codes. Verification codes sent to your SIM follow SMS notification settings. [SMS Push Language](/en/guides/sms/translate-sms/) leaves the sign-in channel unchanged.

:::caution
If you enable **only** notification verification codes without an authenticator app, you will not receive sign-in codes whenever that notification channel breaks or loses connectivity, forcing a host-side reset. Verify that test notifications arrive reliably first, or pair it with an offline authenticator app.

**Channel** selects by **channel type**, not an arbitrary instance among multiple channels of the same type — nSIM always sends sign-in codes to the **earliest added enabled channel of that type that still receives default push** (forwarding-only channels are skipped). Before enabling, check which channel of that type matches and verify all of its recipients, **especially to avoid sending sign-in codes into a shared group chat**. Also note that **WeCom is not recommended as the primary 2FA channel yet** (the UI also warns when selected) — prefer another channel or pair it with an authenticator app.
:::

1. Make sure at least one default-push channel is configured and enabled under [Receive Notifications](/en/guides/system/notifications/), and verify the recipients of the earliest added enabled default-push channel of that type.
2. Open **Settings › Account & Security** and click **Change Settings** under **Verification Codes via Notifications**.
3. Check **Enable**, pick a **Channel** type, and adjust **Valid For (Seconds)** and **Max Attempts** if needed.
4. Enter your sign-in password in **Current Password** and click **Confirm Change**.

**Status** under **Verification Codes via Notifications** changes to **Enabled**. When an authenticator app is also configured, the sign-in screen asks for a 6-digit TOTP code by default; click **Use a Notification Code Instead** to send a code to your notification channel instead.

## Switching Phones or Regenerating Recovery Codes

Both actions are under **Settings › Account & Security › Authenticator** and require your **Current Password** to confirm:

- **Switch phones**: click **Switch Authenticator Device** and scan the new QR code on your new phone. Codes from your old phone remain valid until the new phone is confirmed.
- **Out of recovery codes or suspected leak**: click **Regenerate Recovery Codes**. All previous recovery codes stop working immediately.

Wrong two-factor codes also count toward failed sign-ins — 5 consecutive failures temporarily lock the account. See [Failed Sign-in Lockout](/en/reference/settings/#failed-sign-in-lockout).
