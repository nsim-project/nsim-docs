---
title: Install with Docker
description: Run nSIM on a Linux host or NAS with Docker Compose, then open the web console to finish initial setup.
sidebar:
  order: 1
---

Most people run nSIM with Docker Compose on a Linux host or home NAS. If you prefer not to use Docker, see [Install from Binary](/en/guides/deploy/install-binary/); on Windows, see [Install on Windows](/en/guides/deploy/install-windows/); if your modem is plugged into a Mac, see [Try on Mac](/en/guides/deploy/try-on-mac/).

## Before You Begin

- A Linux host with at least 512 MiB of available memory recommended. See [Supported Modems and Hosts](/en/reference/supported-modems/) for supported CPU architectures.
- Docker and the Compose plugin installed (supporting the `docker compose` command).
- Disable `ModemManager` on the host so it does not claim your modem's serial and control ports:

  ```bash
  systemctl disable --now ModemManager
  ```

  If the command reports that the unit does not exist, `ModemManager` is not installed and you can skip this step. If another modem on the same host needs `ModemManager`, use a udev rule to exclude only the modems used by nSIM.
- At least one modem or USB card reader connected to the host. After plugging in a modem, run the command below to confirm its device nodes appear:

  ```bash
  ls /dev/ttyUSB* /dev/ttyACM* /dev/cdc-wdm* 2>/dev/null
  ```

  If there is no output, the host has not detected the modem yet. See [Modem Not Appearing or SIM Not Detected](/en/troubleshooting/modems-and-sim/).

The commands below require root privileges. Run `sudo -i` first or prefix each command with `sudo`.

## Prepare Directories

```bash
mkdir -p /opt/nsim/config /opt/nsim/data /opt/nsim/logs
cd /opt/nsim
```

:::caution
`/opt/nsim/data` must reside on a local disk (such as ext4, xfs, or btrfs), not on NFS, SMB, or exFAT, and you must mount the entire `./data` directory to `/app/data` in the container (do not mount `nsim.db` alone). Besides the database, this directory holds `data/secrets/master.key`, the master key used to encrypt authenticator secrets, notification channels, and proxy credentials. If it is lost or its permission bits cannot be preserved, all saved credentials become unreadable.
:::

## Create the Compose File

Keep all of `/app/data` mounted so the database and `secrets/master.key` persist together. Pin images with a version tag without the leading `v`. To update later, [replace the image manually](/en/guides/deploy/upgrade/#manual-upgrade).

Create `/opt/nsim/docker-compose.yml`:

```yaml
services:
  nsim:
    image: ghcr.io/nsim-project/nsim:latest
    container_name: nsim
    restart: unless-stopped
    network_mode: host
    cap_add:
      - NET_ADMIN
    device_cgroup_rules:
      - 'c 188:* rwm'   # AT serial port, /dev/ttyUSB*
      - 'c 166:* rwm'   # ACM AT serial port, /dev/ttyACM*
      - 'c 180:* rwm'   # QMI / MBIM control port, /dev/cdc-wdm*
      - 'c 189:* rwm'   # USB card readers and USB reset, /dev/bus/usb/*
      - 'c 116:* rwm'   # USB audio (ALSA), /dev/snd/*
    volumes:
      - ./config:/app/config
      - ./data:/app/data
      - ./logs:/app/logs
      - /dev:/dev
      - /run/pcscd:/run/pcscd
      - /sys/devices:/hostsys/devices
    logging:
      driver: json-file
      options:
        max-size: "20m"
        max-file: "3"
    environment:
      - TZ=Asia/Shanghai
      - NSIM_PCSC_MODE=auto
```

Do not add `HTTP_PROXY` or `HTTPS_PROXY` under `environment`, or all per-SIM outbound requests from nSIM will be routed through that single proxy. See [Configuration Reference](#configuration-reference) at the bottom of this page for what each option does.

## Create the Config File

Create `/opt/nsim/config/config.yaml`:

```yaml
server:
  port: 7575

usb_recovery:
  sysfs_write_root: /hostsys
```

Restrict the config file permissions:

```bash
chmod 600 config/config.yaml
```

- `server.port` sets the web console port. Keep `7575` unless it conflicts with another service; if you change it, the container's built-in health check follows the new port automatically.
- `usb_recovery.sysfs_write_root` lets nSIM use the `/hostsys` mount above for automatic recovery when a USB port hangs.

You do not need to write a password by hand. The first time you open the web console, nSIM walks you through creating an administrator account and writes the hashed password back to this file automatically. If the host is on a shared network or you are doing an unattended deployment, you can preconfigure `web.username` and `web.password` before the first start (see [Configuration File](/en/reference/config-file/#web)). All other options have defaults; see [Configuration File](/en/reference/config-file/) when you need to customize them.

## Start and Open the Console

```bash
docker compose up -d
```

Wait 10–30 seconds, then open `http://<host-ip>:7575` in your browser to start the initial setup wizard. If you preconfigured a password, you will see the sign-in page instead.

If the page does not load, check the following:

- Inspect container logs for errors or restart loops (press `Ctrl+C` to exit logs; the container keeps running):

  ```bash
  docker compose logs -f
  ```

- Check health status: run `docker ps` and confirm `nsim` becomes `healthy` once startup completes. You can also run `curl -fsS http://127.0.0.1:7575/ready` on the host; `"status":"ok"` means the service is ready (returning `503` during the first few dozen seconds of startup is normal).
- To verify whether the container detects your modem or card reader, run the read-only hardware probe (its output automatically redacts phone numbers, SIM IDs, and other private data, so it is safe to share when asking for help):

  ```bash
  docker exec nsim /app/nsim probe
  ```

Still having trouble? See [Can't Open the Interface or Sign In](/en/troubleshooting/login-and-access/).

## Configuration Reference

The table below explains why each setting in `docker-compose.yml` is needed. Leave them at their defaults for normal use:

| Option | Purpose |
| --- | --- |
| `network_mode: host` | Per-SIM proxies bind traffic to specific modem network interfaces, so the container must see the host's interfaces directly. In this mode `ports:` has no effect; change `server.port` in `config.yaml` instead. |
| `cap_add: [NET_ADMIN]` | Needed to configure IP addresses, routes, and MTU on modem interfaces and listen for kernel USB hot-plug events, without enabling `privileged: true`. |
| `device_cgroup_rules` | Allows access only to the five character-device classes used by modem serial ports, control ports, USB card readers, and USB audio, again without `privileged: true`. |
| `/dev:/dev` | Device node numbers often change after a modem restarts or is hot-plugged. Mounting all of `/dev` lets the container discover new nodes automatically; do not replace it with a fixed `devices:` list. |
| `./config`, `./data`, `./logs` | Store configuration, the database and master key, and runtime logs respectively. Do not add `:ro` to `./config`; creating the administrator account and changing passwords both write back to the config file. |
| `/run/pcscd` | Reuses the host's PC/SC service if one is running; if not, the image includes its own card-reader driver. |
| `/sys/devices:/hostsys/devices` | `/sys` is read-only inside containers by default; this separate writable bind mount enables automatic recovery when a USB port hangs. |
| `logging` | Caps container stdout log size so long-running instances do not fill the disk. |
| `TZ`, `NSIM_PCSC_MODE` | `TZ` sets the log time zone (change it to your local time zone); `NSIM_PCSC_MODE=auto` reuses the host PC/SC daemon when present and starts the built-in driver on demand otherwise. |

If a USB reader goes offline after sitting idle and the container cannot change its power settings, check [USB autosuspend on the host](/en/troubleshooting/modems-and-sim/#usb-card-reader-stops-responding-or-disappears).

## Next Steps

- [Complete First-Time Setup](/en/guides/deploy/first-login/)
- [Plug In a Modem and Send Your First SMS](/en/start/first-sms/)
- [Put nSIM Behind an HTTPS Reverse Proxy](/en/guides/deploy/https-reverse-proxy/) to enable browser calling, push notifications, and eSIM QR scanning
