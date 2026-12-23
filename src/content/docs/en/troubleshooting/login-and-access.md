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

When a **Master Key** warning appears in the web UI or under **Settings › Data & Backup**, authenticator sign-in, reading notification and AI credentials, and inbound proxies become unavailable.

- **You can recover the original `master.key`** (common when Docker previously mounted only `nsim.db` as a single file, recreating the container lost `master.key`, and you still have an encrypted backup): every encrypted backup includes `data/secrets/master.key`. Extract it with [age](https://age-encryption.org), copy it back to `data/secrets/` on the host, restrict permissions, and restart nSIM:

  ```bash
  age -d nsim-backup-xxxx.tar.gz.age | tar -xzf - data/secrets/master.key
  chmod 600 data/secrets/master.key
  docker compose restart                # Binary install: systemctl restart nsim
  ```

  To restore the entire backup instead, follow [Restore from Backup](/en/guides/deploy/backup-restore/#restore-from-backup).
- **Permissions too open or wrong owner** (common when `data/` sits on exFAT, SMB, or another file system that does not preserve POSIX permission bits): check the cause listed under **Settings › Data & Backup › Master Key**, fix ownership and set `0600` permissions, or move `data/` to a local `ext4`, `xfs`, or `btrfs` disk and restart.
- **The original key is permanently lost**: stop the service and reset secrets offline.

  :::caution
  An offline reset clears encrypted credentials that can no longer be decrypted and removes authenticator enrollment (SMS, call history, and SIM policies are kept). After restarting, you must re-enroll your authenticator and re-enter credentials for notifications, AI services, outbound nodes, and proxies. Copy the `data/` directory first as a precaution.
  :::

  ```bash
  # Docker install
  cd /opt/nsim
  docker compose stop
  docker compose run --rm --entrypoint /app/nsim nsim -reset-secrets
  docker compose start

  # Binary install
  systemctl stop nsim
  cd /opt/nsim && ./nsim -reset-secrets
  systemctl start nsim
  ```

  Type the confirmation word `reset-secrets` when prompted to complete the reset.

## Storage Location Warning

When **Settings › Data & Backup** shows a **Storage Location** warning, follow the matching fix:

- **"Data Directory Not Mounted from the Host"**:

  :::danger
  If the container has already been running and holds messages and settings, **do not bind-mount an empty `./data:/app/data` directory and recreate the container**—the empty host directory hides everything inside the container layer, wiping your existing records, settings, and master key.
  :::

  Copy the container's existing data to the host first, then add the `./data:/app/data` mount per [Install with Docker](/en/guides/deploy/install-docker/) and recreate the container:

  ```bash
  mkdir -p /opt/nsim/data
  docker cp nsim:/app/data/. /opt/nsim/data/
  ```

  Confirm `/opt/nsim/data/` contains both `nsim.db` and `secrets/master.key` before editing `docker-compose.yml` and running `docker compose up -d --force-recreate`.
- **"Master Key and Database on Different Mounts"**: usually happens when Compose mounts `nsim.db` as a single file. Copy the key directory out with `docker cp nsim:/app/data/secrets /opt/nsim/data/`, confirm `nsim.db` and `secrets/master.key` both live under host `./data/`, then change Compose to mount the entire `./data:/app/data` directory and recreate the container.
- **"Data Directory on a Network File System"**: move `data/` to a local disk. SQLite databases are prone to corruption on NFS or SMB. You can still point `backup.dir` for scheduled backups to a network share separately.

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
  - If no other device is signed in, wait for the lockout to expire before retrying—attempting to sign in while locked doubles the next lockout window.
- **Per-IP rate limit** (more than 10 attempts in 2 minutes from the same IP; clears on restart), or missing trusted proxy configuration: when accessing nSIM through Nginx, Caddy, or another reverse proxy without setting `server.trusted_proxies`, all clients appear to share the proxy's IP and trip the limit together. Add your reverse proxy IP (such as `127.0.0.1` or a LAN proxy like `<host-ip>`) to `server.trusted_proxies` and restart; see [Configure a Trusted Reverse Proxy](/en/guides/deploy/https-reverse-proxy/#configure-a-trusted-reverse-proxy).
- **Repeated lockouts when you did not mistype your password**: check whether an old browser tab, mobile app, or script is reconnecting with an outdated password. If not, verify whether nSIM is exposed directly to the public internet. Note that **an HTTPS reverse proxy prevents eavesdropping in transit, not public password guessing**. If public access is unnecessary, move nSIM back to your LAN or a VPN such as Tailscale. If you must expose it publicly, use a strong password, enable two-factor authentication, and add source restrictions or login rate limiting at the reverse proxy.

## Forgot Your Password

nSIM has a single administrator account and no email recovery. Reset the password by editing `config/config.yaml` on the host:

1. Edit `/opt/nsim/config/config.yaml` and set `web.password` to a new plaintext password (at least 8 characters, not `admin`, and not the same as `username`):

   ```yaml
   web:
     username: admin
     password: "<your-new-password>"
   ```

2. Restart nSIM:

   ```bash
   docker compose restart                # Binary install: systemctl restart nsim
   ```

3. Open the web UI and sign in with the new password. Afterward, change your password once more in **Settings › Account & Security** so nSIM writes it back to the config file as an encrypted hash.

:::tip
To rename the administrator or re-run initial setup as well, remove the `web.password` line and restart nSIM. The web UI returns to the initial setup wizard (existing browser sessions are invalidated, while API keys and authenticator enrollment remain; if the instance is publicly reachable, complete setup right after restarting). If you also lost your authenticator, remove it first using the next section.
:::

## Lost Your Authenticator

Start with the fastest option you still have:

- **You saved your recovery codes**: enter a recovery code in the verification code field (each code works once), then re-enroll under **Settings › Account & Security**; see [Enable Two-Factor Authentication](/en/guides/system/two-factor/).
- **Notification verification codes are also enabled**: click **Use a Notification Code Instead** on the verification screen to sign in.
- **No recovery codes and no backup channel**: stop nSIM on the host, back up the database, and clear the `user_totp` table:

  ```bash
  cd /opt/nsim
  docker compose stop                   # Binary install: systemctl stop nsim
  cp data/nsim.db data/nsim.db.bak
  sqlite3 data/nsim.db "DELETE FROM user_totp;"
  docker compose start                  # Binary install: systemctl start nsim
  ```

  If `sqlite3` is not installed on your NAS or host, install it (for example, `apt install sqlite3` on Debian/Ubuntu) or run the same query with Python:

  ```bash
  python3 -c 'import sqlite3; c=sqlite3.connect("data/nsim.db"); c.execute("DELETE FROM user_totp"); c.commit()'
  ```

  Once nSIM starts, sign in with your password and re-enroll your authenticator if needed.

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
