---
title: Web UI Won't Open or Sign-In Fails
description: Troubleshoot an unreachable web UI, containers stuck in unhealthy status, master key or storage warnings, sign-in lockouts, forgotten passwords, and lost two-factor authentication.
sidebar:
  order: 1
---

When the web UI will not open, the container fails to start cleanly, or sign-in stops working, match your symptom below. All commands run on the host running nSIM, using `/opt/nsim` as the example directory.

## Web UI Won't Open in a Browser

Work from the quickest checks to host networking:

- **Service is not running yet or still initializing**: check the latest logs on the host:

  ```bash
  docker compose logs --tail 50         # Binary install: journalctl -u nsim -n 50
  ```

  At startup, nSIM enumerates modems and brings up VoWiFi tunnels, which can take 1–2 minutes when multiple modems are attached. If there are no errors in the log, wait a moment and refresh; otherwise match the error message below.
- **Opens on the host itself, unreachable from other LAN devices**: verify the service locally with `curl -fsS http://127.0.0.1:6746/ready`. If it returns `ok`, check:
  1. Whether the host firewall allows the web UI port (default TCP `6746`).
  2. Whether `server.port` in `config/config.yaml` is set to `"127.0.0.1:6746"`. When listening on loopback only, other devices must connect through a reverse proxy; see [Place nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/).
- **Changed the port, but the new port does not respond**: the Docker deployment uses host networking, so nSIM reads its listen port strictly from `server.port` in `config/config.yaml`—a `ports:` mapping in `docker-compose.yml` has no effect. Restart the container after editing `config.yaml`, then connect on the new port.

## Blank Page or Repeated Reloads After Sign-In

Check host readiness and browser connectivity. If an asset returns 404, refresh once you’re online. If it still fails, clear stale static files from the reverse proxy cache. Avoid repeated reloads while offline.

## Slow Startup or Container Stuck in `unhealthy`

The Docker image includes a built-in health check that reads `/app/config/config.yaml` inside the container and probes `/ready` on the configured `server.port` (Docker does not automatically restart an `unhealthy` container).

- **Waiting for readiness.** Read the body of `/ready` or `/api/ready`. HTTP 503 with `not_ready` indicates startup. HTTP 200 with `maintenance` indicates a handover in progress. Wait for `status` to become `ok`. For other 503 responses, follow `Retry-After`.
- **Still initializing or compacting the database**: failed health checks during the first 2 minutes are ignored. With several modems attached, or right after an upgrade while the database compacts, startup takes longer than usual. Run `docker compose logs --tail 50`; if there are no errors, wait for it to finish.
- **Disk full, data directory unwritable, or opening a newer database after a downgrade**: check `docker compose logs --tail 100` for the exact error, then verify free disk space and permissions on `data/`. If you rolled back to an older version that cannot open a newer database schema, restore from your pre-upgrade backup; see [Upgrade and Rollback](/en/guides/deploy/upgrade/).
- **Config file not mounted into the container**: run `docker inspect --format '{{json .State.Health}}' nsim` and inspect recent failures under `Log`. If it cannot read `/app/config/config.yaml`, verify the `./config:/app/config` mount in [Install with Docker](/en/guides/deploy/install-docker/) and recreate the container.

## Master Key Missing or Permission Error

Keep any active sign-in and check **Settings › Data & Backup**. If you forgot the login password, use [password recovery](#forgot-your-password).

1. Check the data directory, mounts, owner and `0600` key permissions first. Use a local filesystem that preserves permissions.
2. If the original key is missing, [stop and save a copy](#stop-and-save-a-copy). Unpack a matching encrypted backup with [age](https://age-encryption.org) in a separate private directory. Keep a copy of any existing key before restoring the matching `data/secrets/master.key`. If unsure of the match, test a [full restore](/en/guides/deploy/backup-restore/#restore-from-backup) in isolation.

:::danger
Only reset secrets if the original key is permanently lost. This removes authenticator enrollment, push keys and subscriptions, clears protected credentials including notifications, AI and outbound nodes, and regenerates proxy and SIP credentials. Reconfigure clients afterward. SMS, call history and SIM policies remain. This cannot recover a forgotten password.
:::

After stopping nSIM and verifying the complete copy, run only the command for your deployment from the installation directory. Confirm with `reset-secrets` when prompted. Start nSIM only after success.

- Docker uses `docker compose run --rm --entrypoint /app/nsim nsim -reset-secrets`.
- Binary installations use `./nsim -reset-secrets`.

## Storage Location Warning

:::danger
If the data directory is unmounted or the key and database use separate mounts, recreating the container could lose the only copy of the key. An empty mount can hide existing data. Stopping nSIM interrupts calls and proxies.
:::

Keep the original container. Stop it and copy the whole configuration and data directories into a private, empty folder. Save any separately mounted files on the host as well.

```bash
cd /opt/nsim && umask 077 && docker compose stop &&
saved=$(mktemp -d ./container-copy-XXXXXX) && echo "$saved" &&
docker cp -a nsim:/app/data "$saved/data" &&
docker cp -a nsim:/app/config "$saved/config"
```

Stop on any error. Verify the configuration, database, matching side files and `secrets/master.key` against the mounts. Keep a separate copy. Move existing target directories aside before copying the verified set to `./config` and `./data`. Check ownership and permissions, then [mount both directories](/en/guides/deploy/install-docker/) before recreating the container. For network storage warnings, move data to local disk while stopped. Scheduled backups can stay on network storage.

## Opens Straight to First-Time Setup Without a Sign-In Form

When `web.password` in `config/config.yaml` is unset or still holds the uninitialized placeholder value, nSIM opens the initial setup wizard.

- **Fresh installation**: follow [Complete First-Time Setup](/en/guides/deploy/first-login/#create-an-administrator) to create the administrator account and password.
- **Previously signed in, now back in setup**: `web.password` in `config/config.yaml` was cleared, or the container was recreated without mounting the original `config/config.yaml`. Check the config file and its mount path on the host.

## Error Saying Config File Is Not Writable During Admin Setup

Creating the administrator writes the password into `config/config.yaml`. If the container mounts the config directory read-only (`:ro`) or mounts only a single file, that write fails. Choose one fix:

- **Make the config directory writable (recommended)**: verify `./config:/app/config` per [Install with Docker](/en/guides/deploy/install-docker/), remove `:ro`, mount the directory instead of a single file, recreate the container, and create the administrator in the web UI.
- **Set the password directly in the config file**: add `password` under `web:` in `config/config.yaml` (at least 8 characters, not `admin`, and not the same as `username`), save, and restart nSIM. You can then sign in directly and skip admin creation.

## Incorrect Username or Password

- **Do not paste the password hash from `config.yaml`**: once you change your password in the web UI, `web.password` in `config/config.yaml` becomes an encrypted hash starting with `$2a$` or `$2b$`, not plaintext. Pasting that hash into the sign-in box always fails.
- **Check the username and stop guessing after a few tries**: 5 consecutive failed attempts lock the account. If you cannot remember the password, reset it using [Forgot Your Password](#forgot-your-password) instead of retrying.

## Too Many Sign-In Attempts

This error comes from two separate protections:

- **Account lockout after consecutive wrong passwords** (locks for 1 minute on the 5th failed attempt, doubling on each further failure up to 30 minutes; even the right password is rejected while locked; restarting does not clear the lockout; resets automatically after 24 hours without failures):
  - If another device is still signed in, open **Settings › Account & Security**, locate **Failed Sign-ins** under **Signed-in Devices**, and click **Unlock**.
  - Attempts blocked during a lockout do not extend it. A new failure after it expires increases the next lockout.
- **Per-IP rate limit** (more than 10 attempts in 2 minutes from the same IP; clears on restart), or missing trusted proxy configuration: when accessing nSIM through Nginx, Caddy, or another reverse proxy without setting `server.trusted_proxies`, all clients appear to share the proxy's IP and trip the limit together. Add your reverse proxy IP (such as `127.0.0.1` or a LAN proxy like `<host-ip>`) to `server.trusted_proxies` and restart; see [Configure a Trusted Reverse Proxy](/en/guides/deploy/https-reverse-proxy/#configure-a-trusted-reverse-proxy).
- **Repeated lockouts.** Check for scripts or old tabs using a previous password. Failed second-factor codes count too.

## Stop and Save a Copy

Stopping interrupts calls and proxies. Use an active session or backup sign-in method first. Confirm the mounts or address the [storage warning](#storage-location-warning). From `/opt/nsim`, run `docker compose stop` or `systemctl stop nsim`. Once stopped, save a private, unencrypted copy. Include any custom paths separately.

```bash
cd /opt/nsim && umask 077 && saved=$(mktemp -d /root/nsim-rescue-XXXXXX) &&
echo "$saved" && cp -a config data "$saved/" &&
diff -qr config "$saved/config" && diff -qr data "$saved/data"
```

Verify all files before changing anything. Stop on errors. Start with `docker compose start` or `systemctl start nsim` only after the repair succeeds.

## Forgot Your Password

First try another signed-in session. To reset the password offline, [stop and save a copy](#stop-and-save-a-copy). Edit only `web.password` in `config/config.yaml`. Use at least 8 characters and at most 72 bytes. The password cannot be all whitespace, the default password or the username. Keep the existing account and second-factor settings. Start nSIM and sign in with the new password, then change it in **Settings › Account & Security** to save a password hash.

## Lost Your Authenticator

Start with the fastest option you still have:

- **You saved your recovery codes**: enter a recovery code in the verification code field (each code works once), then re-enroll under **Settings › Account & Security**; see [Enable Two-Factor Authentication](/en/guides/system/two-factor/).
- **Notification verification codes are also enabled**: click **Use a Notification Code Instead** on the verification screen to sign in.
- **No recovery codes or backup channel.** Only consider clearing the authenticator if you have no other way to sign in.

:::danger
This removes all authenticator enrollments and their recovery codes. Notification verification stays enabled. [Stop and save a copy](#stop-and-save-a-copy), verify the database path and confirm the backup before proceeding.
:::

```bash
cd /opt/nsim && test -s data/nsim.db &&
sqlite3 -bail data/nsim.db 'DELETE FROM user_totp;'
```

Stop on error. After success, start nSIM, sign in with the remaining verification method and re-enroll.

## Not Receiving Sign-In Verification Codes

When **Verification Codes via Notifications** is enabled but that notification channel is down (for example, an expired token or unreachable upstream service), sign-in codes will not arrive.

Edit `config/config.yaml` on the host and set `web.two_factor.enabled` to `false` (if `two_factor` is not present under `web:`, add it):

```yaml
web:
  two_factor:
    enabled: false
```

Save and restart nSIM, sign in with your password, fix the channel under **Notifications** and confirm a test notification arrives, then turn notification verification codes back on.

## Interface Doesn't Auto-Update Behind a Reverse Proxy

The page loads, but device status, incoming SMS, and logs do not update in real time, and incoming calls do not pop up automatically.

Check service readiness first and wait for the event stream to reconnect once the network recovers. If direct access works but the proxied page stays stale, disable response buffering for server-sent events (SSE) and increase the read timeout. See [Set Up an HTTPS Entry Point](/en/guides/deploy/https-reverse-proxy/#set-up-an-https-entry-point).
