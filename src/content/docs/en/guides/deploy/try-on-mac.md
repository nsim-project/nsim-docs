---
title: Try on Mac
description: Run nSIM with Docker inside OrbStack's Linux environment when your modem is plugged into a Mac.
sidebar:
  order: 4
---

nSIM runs natively on Linux and Windows without a native macOS build. When your modem is plugged into a Mac, you can pass the USB modem into [OrbStack](https://orbstack.dev)'s Linux environment and run nSIM with Docker Compose.

## Before You Begin

- OrbStack 2.2.3 or later installed and running (USB passthrough for Qualcomm modems became available in this version).
- Your modem connected to the Mac over USB.

Cellular modems are untested on other Mac Docker setups. OrbStack Docker mounts `/sys` read-only by default, which can affect QMI data, proxies and host-side VoLTE. Containers lack in-app updates and rollback. The binary under systemd in an OrbStack Linux VM supports automatic updates and avoids that container restriction. See the [platform comparison](/en/reference/platform-support/).

Sleep or closing the lid may pause the VM and interrupt USB passthrough, calls and proxies. Keep the Mac awake for continuous use.

## Pass the Modem Into OrbStack

1. List USB devices in your macOS terminal:

   ```bash
   orb usb list
   ```

   Find your modem (for example, vendor ID `2c7c` for Quectel, `05c6` for Qualcomm, or another modem/card-reader vendor) and note the device ID in the first column.
2. Attaching disconnects Mac apps using the device. Wait until idle and substitute the device ID from the first column.

   ```bash
   usb_id='replace-with-device-id'
   orb usb attach "$usb_id"
   ```

   Run `orb usb list` again; when that row shows `attached`, passthrough is active.

## Prepare Files and Start

Run the commands below directly in your **macOS terminal**. There is no need to open an OrbStack Linux shell or follow the `ModemManager` step from the Linux guide (macOS does not run `ModemManager`). Create the directory under your home folder (for example, `~/nsim`) rather than `/opt/nsim` to avoid permission issues; OrbStack maps it into the container automatically and preserves file permissions.

1. Create the directories in your macOS terminal:

   ```bash
   mkdir -p ~/nsim/config ~/nsim/data ~/nsim/logs
   cd ~/nsim
   ```

2. Following [Install with Docker](/en/guides/deploy/install-docker/), create `docker-compose.yml` and `config/config.yaml` inside `~/nsim`, then run `chmod 600 config/config.yaml`.
3. **With multiple modems, automatic recovery checks device counts and may also detach and reattach healthy modems of any model, interrupting calls and data.** If that brief interruption is acceptable, add this line under `volumes` in `docker-compose.yml`.

   ```yaml
         - /opt/orbstack-guest:/opt/orbstack-guest:ro
   ```

   After a modem restarts, OrbStack can sometimes still show the device as attached even though Linux no longer sees it. With this read-only directory mounted, nSIM automatically detaches and re-attaches the device to recover. Add this line for OrbStack only; do not add it on a Linux host.
4. Start the container:

   ```bash
   docker compose up -d
   ```

## Open the Console

Wait 10–30 seconds, then open `http://127.0.0.1:6746` in your Mac browser to start the initial setup wizard. OrbStack forwards the port to your Mac automatically with no extra configuration.

Because browsers treat `127.0.0.1` as a secure context, browser calling can use your microphone right away.

USB audio passthrough for native modem calls remains unverified. VoWiFi calls do not use it. Avoid manual hub port cycling or USB resets in OrbStack. Devices may disappear until you reattach or physically reconnect them.

After reconnecting a USB device, check passthrough in the VM, then verify the inserted SIM and current session on the device page. For Docker, update by [replacing the image](/en/guides/deploy/upgrade/#manual-upgrade).

## Next Steps

- [Complete First-Time Setup](/en/guides/deploy/first-login/)
- [Plug In a Modem and Send Your First SMS](/en/start/first-sms/)
