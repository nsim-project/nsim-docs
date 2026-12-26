---
title: Install from Binary
description: Run the nSIM binary directly on a Linux host without Docker, managed by systemd.
sidebar:
  order: 2
---

Run nSIM directly on Linux with systemd, especially for QMI interface mode changes or QMAP data channels. Check the [platform and driver requirements](/en/reference/platform-support/). For Windows, see [Install on Windows](/en/guides/deploy/install-windows/); for macOS, see [Install on macOS](/en/guides/deploy/try-on-mac/).

## Before You Begin

- A Linux host using systemd, with at least 512 MiB of available memory recommended. See [Supported Modems and Hosts](/en/reference/supported-modems/) for supported CPU architectures.
- `/opt/nsim/data` on a local POSIX filesystem (such as ext4, xfs, or btrfs) that supports `0600` permission bits. NFS, SMB, and exFAT are not supported.
- Skip this for card readers. Stopping `ModemManager` may disconnect the host if another modem provides internet access. In that case, use a udev rule to exclude only the nSIM modems. Run the following command only if no other device depends on the service.

  ```bash
  systemctl disable --now ModemManager
  ```

  If the command reports that the unit does not exist, `ModemManager` is not installed and you can skip this step.
- You can attach hardware later. Use `/opt/nsim/nsim probe` to check modems or readers after connecting them.
- Download the binary for your host architecture and `SHA256SUMS` from [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) (filenames follow the pattern `nsim_<version>_linux_amd64`).

The commands below require root privileges. Run `sudo -i` first or prefix each command with `sudo`.

## Verify and Place the Binary and Directories

Use the [upgrade procedure](/en/guides/deploy/upgrade/) for an existing installation to avoid overwriting the program. For a new installation, keep the binary and matching checksum file together. Run the first command separately and check that the line for your exact version and architecture says `OK` before continuing. Missing files are skipped.

```bash
sha256sum -c --ignore-missing SHA256SUMS
install -d -m 0755 /opt/nsim
install -d -m 0700 /opt/nsim/config /opt/nsim/data /opt/nsim/logs
install -m 0755 'nsim_<version>_linux_amd64' /opt/nsim/nsim
```

## Create the Config File

Create `/opt/nsim/config/config.yaml` and restrict its permissions:

```yaml
server:
  port: 6746
```

```bash
chmod 600 /opt/nsim/config/config.yaml
```

You do not need to write a password by hand. The first time you open the web console, nSIM walks you through creating an administrator account and writes the hashed password back to this file automatically. If the host is on a shared network or you are doing an unattended deployment, you can preconfigure `web.username` and `web.password` before the first start (see [Configuration File](/en/reference/config-file/#web)). All other options have defaults; see [Configuration File](/en/reference/config-file/) when you need to customize them.

## Install qmi-proxy

If you use QMI modems or eSIMs, install `qmi-proxy` so multiple features can share the modem's QMI control port. If you only use AT-only modems or USB card readers, you can skip this step. Without `qmi-proxy`, nSIM falls back to direct mode with a warning in the logs, and eSIM access may not work.

1. Install on Debian or Ubuntu (on other distributions, install `libqmi` with your package manager):

   ```bash
   apt install libqmi-proxy libqmi-utils
   ```

2. Confirm the binary is at the default path:

   ```bash
   ls -l /usr/libexec/qmi-proxy
   ```

   If your distribution installs it elsewhere, set `qmi_proxy_executable` in your device configuration (see [Configuration File](/en/reference/config-file/#devices)).

## Install the systemd Service

Create `/etc/systemd/system/nsim.service`:

```ini
[Unit]
Description=nSIM
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
WorkingDirectory=/opt/nsim
ExecStart=/opt/nsim/nsim -c /opt/nsim/config/config.yaml
User=root
Group=root
Restart=always
RestartSec=5
KillSignal=SIGTERM
TimeoutStopSec=20
KillMode=mixed
LimitNOFILE=65536
StandardOutput=journal
StandardError=journal
SyslogIdentifier=nsim
Environment=TZ=Asia/Shanghai

[Install]
WantedBy=multi-user.target
```

Keep these key settings as shown:

| Setting | Why |
| --- | --- |
| `WorkingDirectory` | The database is stored at `data/nsim.db`, the master key at `data/secrets/master.key`, and logs in `logs/` relative to this directory. Changing `WorkingDirectory` starts nSIM with an empty database. |
| `User=root` | Binding proxies to modem interfaces, configuring interface routes, resetting USB ports, and accessing USB card readers directly all require root privileges. |
| `TimeoutStopSec=20`, `KillMode=mixed` | On shutdown, nSIM releases connections for each modem (up to about 12 seconds). Killing it early leaves stale connections on the modem, which eventually require a modem restart to clear. |
| `LimitNOFILE=65536` | When running proxies across multiple SIMs at once, the default limit of 1024 file descriptors is too low. |

Change `TZ` to your own time zone. Do not set `HTTP_PROXY` or `HTTPS_PROXY` in the unit file, or all per-SIM outbound requests from nSIM will be routed through that single proxy.

## Start and Open the Console

```bash
systemctl daemon-reload
systemctl enable --now nsim
```

Wait 10–30 seconds, then open `http://<host-ip>:6746` in your browser to start the initial setup wizard. If you preconfigured a password, you will see the sign-in page instead.

If the page does not load, check the following:

- Run `systemctl status nsim` and confirm the service is `active (running)`.
- Run `journalctl -u nsim -f` to follow live logs (the same output is also written daily to `/opt/nsim/logs/app.log`).
- Run `curl -fsS http://127.0.0.1:6746/ready` on the host; `"status":"ok"` means the service is ready (returning `503` during the first few dozen seconds of startup is normal).
- To check whether the host detects your modem or card reader, run `/opt/nsim/nsim probe` (a read-only hardware check whose output automatically redacts phone numbers, SIM IDs, and other private data, so it is safe to share when asking for help).

For USB card readers, nSIM accesses standard CCID readers directly. Models that need a PC/SC driver only require `pcscd` and `libccid` on the host; see [Manage SIMs with a USB Card Reader](/en/guides/devices/card-reader/).

With systemd and a successful environment check, idle installation is available in **Settings › About › Software Update**. Launching from a terminal disables idle installation. Manual installation in the web UI still depends on directory permissions and environment checks. See [Upgrade and Roll Back](/en/guides/deploy/upgrade/).

## Next Steps

- [Complete First-Time Setup](/en/guides/deploy/first-login/)
- [Plug In a Modem and Send Your First SMS](/en/start/first-sms/)
- [Put nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/) to enable browser calling, push notifications, and eSIM QR scanning
