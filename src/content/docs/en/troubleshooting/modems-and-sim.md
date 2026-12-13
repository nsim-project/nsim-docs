---
title: Modem Not Appearing or SIM Not Detected
description: Troubleshoot missing modems or USB card readers, devices dropping off USB, device recovery needing attention, unresponsive qmi-proxy, and inserted SIM cards showing No SIM.
sidebar:
  order: 2
---

When a modem, USB card reader, or SIM card fails to appear, start with physical cables and USB power before checking drivers and container permissions. Commands such as `lsusb` and `dmesg` run on the host.

## Modem Missing in Settings › Managed Devices

Check in order from fastest to deepest:

1. **Unplug, replug, and check USB power (most common)**: reseat the modem or move it to a USB port directly on the motherboard. When sharing a USB hub across multiple modems, always use a hub with an external power supply—insufficient power causes modems to drop repeatedly or fail to boot. Also rule out charge-only USB cables.
2. **Check whether the device was previously ignored**: open **Settings › Managed Devices** and check **Ignored Devices** at the bottom. If the modem is listed there, click **Stop Ignoring**; otherwise click **Rescan** under **Other Devices**.
3. **Confirm the host detects the hardware**: run `nsim probe` on the host (`docker exec nsim /app/nsim probe` for Docker) to list detected modems, drivers, and card readers. You can also run `lsusb` and `ls /dev/ttyUSB* /dev/ttyACM* /dev/cdc-wdm* 2>/dev/null` to verify device nodes. If no nodes exist on the host, focus on power, cables, and Linux kernel drivers.
4. **Confirm the Docker container sees the host nodes**: run the same `ls /dev/ttyUSB* /dev/ttyACM* /dev/cdc-wdm* 2>/dev/null` inside the container. If the host sees the nodes but the container does not, verify that the entire `/dev:/dev` directory is mounted per [Install with Docker](/en/guides/deploy/install-docker/).

## Unable to Read IMEI When Managing a Modem

nSIM identifies modems by hardware IMEI. A backup IMEI cannot fix a read failure. After power-up, let initialization retries finish before checking the control port and power supply.

The modem row under **Other Devices** is grayed out and says "Device not responding; unable to read IMEI":

1. **Modem recently powered on or restarted**: boot initialization takes 20–30 seconds. Wait half a minute and click **Rescan** under **Other Devices**.
2. **Host `ModemManager` is holding the serial port**: run `systemctl status ModemManager` on the host. If it is active and no other device on the host needs it, disable it with `systemctl disable --now ModemManager`, then click **Rescan**.
3. **Modem control port is hung**: unplug the USB cable, wait a few seconds, and plug it back in—or power-cycle that port on a switched USB hub.

## Device Nodes Visible in Container but Cannot Be Opened

The container sees `/dev/ttyUSB*` and other nodes, but logs report `operation not permitted` or permission errors. This means the container lacks character-device cgroup permissions or network capabilities.

Verify that `docker-compose.yml` includes `cap_add: [NET_ADMIN]`, all five `device_cgroup_rules` entries (`188:*`, `166:*`, `180:*`, `189:*`, `116:*`), and a mount of the entire `/dev:/dev` directory (do not list individual paths under `devices:`, as node numbers shift when a modem restarts). After updating `docker-compose.yml`, recreate the container with `docker compose up -d --force-recreate`. See [Install with Docker](/en/guides/deploy/install-docker/) for the complete configuration.

## Modem Appears Then Disappears

- **Normal restart in progress**: restarting a modem, switching SIM slots, or writing modem settings takes the device offline for 20–30 seconds. It returns with new device nodes, and nSIM matches it back by IMEI while keeping the same device ID and name. If the list does not refresh after replugging, click **Rescan USB Devices** on the **Devices** page.
- **USB port hung**: run `dmesg | tail -50` on the host. If you see `unable to enumerate USB device`, follow the next section.

## Modem Drops Off the USB Bus and Never Returns

A bumped cable or power dip can occasionally break USB enumeration, causing the Linux kernel to give up on that port. The modem and SIM are usually fine, but waiting alone will not bring the port back. Start with the fastest option available:

1. **Physical access to the host (fastest)**: unplug and replug the modem's USB cable, move it to a tighter and better-powered USB port, or power-cycle the external USB hub.
2. **Enable automatic port recovery (prevents future trips)**: on hosts running Linux 6.0 or later (for Docker, also mount `/sys/devices:/hostsys/devices` and set `usb_recovery.sysfs_write_root: /hostsys` in `config/config.yaml`), nSIM automatically disconnects and reconnects only the affected USB port after a modem stays missing. Check readiness under **Settings › About › Host Environment & Self-Healing**.
3. **Remote access only (software port toggle)**: use `lsusb` to find the bus and device number `<bus>:<hubdev>` of the hub the modem is attached to, then inspect port statuses:

   ```bash
   lsusb -v -s <bus>:<hubdev> 2>/dev/null | grep "Port [0-9]:"
   ```

   Status `0x0503` means healthy, `0x0100` means empty, and **`0x0101`** means a device is attached to a hung port. Once confirmed, disable and re-enable that port (replace `<hub>` and `<N>` with your host's actual values):

   :::caution
   After writing `1` to disable the port, **you must write `0` back immediately**, or that USB port stays disabled. Tools like `usbreset` and `uhubctl` usually cannot recover a port the kernel has already abandoned.
   :::

   ```bash
   P=/sys/bus/usb/devices/<hub>/<hub>:1.0/<hub>-port<N>/disable
   echo 1 > "$P" && sleep 6 && echo 0 > "$P"
   ```

## Device Recovery Shows Needs Attention

**Needs attention** means nSIM tried multiple rounds of reconnection and reset without recovering the device, or skipped certain recovery steps because the device was busy or the host lacked permissions.

1. Open the device's **Status** tab and read **What to Do** and **Previous Step** under **Device Recovery**.
2. If you see "Some recovery steps aren’t available on this host", click **Recovery Capabilities** to open **Settings › About › Host Environment & Self-Healing** and add the missing mounts, permissions, or udev rules.
3. If you see "Restart the modem manually once to enable automatic restarts", click **Restart Modem** while the device is idle and confirm it comes back online. Automatic restarts are enabled afterward.
4. Once you have checked power, cables, or reseated the modem, click **Restart Recovery** under **Device Recovery** to clear the failure counter and retry immediately.

## Device Stuck in Offline, Control Recovering, or `qmi-proxy` Not Responding

- **Fresh startup or brief glitch**: if the status shows **Control Recovering** or **Initializing**, wait 1–2 minutes—most transient issues clear on their own (see [Device Status and Indicators](/en/reference/device-status/#status-indicator-and-run-states)).
- **Host `qmi-proxy` hung**: open **Settings › About › Host Environment & Self-Healing** and check **qmi-proxy Watchdog**. If it reports "The host’s qmi-proxy isn’t responding; restart it on the host", the container is sharing a stuck host `qmi-proxy` process. Because `qmi-proxy` is not a standalone systemd service, `systemctl restart qmi-proxy` will fail—confirm `ModemManager` is disabled, then kill the process and restart nSIM:

  ```bash
  sudo pkill qmi-proxy
  docker compose restart                # Binary install: systemctl restart nsim
  ```

- **Multiple QMI modems drop at once while still visible in `lsusb`**: restart nSIM (`docker compose restart` or `systemctl restart nsim`).
- **Current protocol channel will not come up**: the **Control Plane** is the protocol channel nSIM uses to talk to the modem (QMI, MBIM, or AT). Enable **Settings › Developer Options**, then open the device's **Modem** tab and try switching to another control plane; see [Device Status and Indicators](/en/reference/device-status/#control-plane).

## USB Card Reader Stops Responding or Disappears

Check the most likely causes in order:

1. **Card not seated properly or dirty contacts**: unplug the card reader and remove the SIM, check chip orientation, wipe the metal contacts, and reinsert firmly.
2. **SIM in use.** Close other management tools accessing the reader on the host, then click **Rescan** under **Settings › Managed Devices**.
3. **Docker container missing USB device permission (`c 189:* rwm`)**: if container logs show `permission denied` or fail to open `/dev/bus/usb/*`, verify `docker-compose.yml` mounts `/dev:/dev` and allows `c 189:* rwm`:

   ```yaml
   device_cgroup_rules:
     - 'c 189:* rwm'   # USB card readers and USB reset, /dev/bus/usb/*
   volumes:
     - /dev:/dev
   ```

   Recreate the container with `docker compose up -d --force-recreate`.
4. **Occasional card reader firmware lockup**: when using native USB CCID, nSIM automatically resets the reader after consecutive communication errors. If repeated resets do not recover it, unplug and replug the reader.
5. **Host `pcscd` is too old to recognize the reader**: on Docker deployments, stop the host's `pcscd`, set `NSIM_PCSC_MODE=bundled` under `environment` in `docker-compose.yml` to use the bundled driver, and recreate the container; see [Manage SIMs with a USB Card Reader](/en/guides/devices/card-reader/#driver-modes-and-automatic-hang-recovery).
6. **Disconnects only after sitting idle.** Check USB autosuspend on the host. Standard CCID interfaces can use `60-nsim-modem-autosuspend.rules`. Check power management separately for custom interfaces.
7. **PC/SC read or write timeout.** Wait for reconnection and a fresh read. Verify the inserted SIM and previous write result before retrying.

## SIM Inserted but Shows No SIM or Unable to Read SIM

After a slot switch or power cycle, let the old session close and match the detected SIM to the physical slot. If the previous SIM still appears, pause sending and SIM writes until you redetect the SIM.

Check physical contact and PIN locks first; for Quectel modems, also check SIM hot-swap detection:

1. **Wrong orientation, loose contact, or automatic resets exhausted (most common)**: remove the SIM, verify orientation, wipe the contacts, and reinsert firmly (try another USB port or hub if power noise is suspected). Then open the device's **Status** tab and click **Redetect SIM** under **SIM Card** to clear the retry counter and reread immediately.
2. **SIM PIN or PUK lock is active**: if the banner shows **SIM Locked**, the card requires a PIN. nSIM cannot enter a SIM PIN and will not reset a locked card automatically. Insert the SIM into a regular phone, disable the PIN lock, reinsert it into the modem, and click **Redetect SIM**.
3. **Quectel modem has inverted SIM Hot-Swap Detection**: the classic symptom is that the SIM works normally while running, then loses power and disappears the moment the modem restarts. Open the **Devices** page and expand **Modem Settings Check** at the top to read the **SIM Hot-Swap Detection** status.

   :::caution
   Clicking **Restart to Verify** restarts the modem up to 3 times. Each restart interrupts calls, mobile data, proxy connections, and VoWiFi on this device for roughly 15–60 seconds.
   :::

   | Status Starts With | Cause & Fix |
   | --- | --- |
   | SIM ready, but slot reports empty | Detection polarity is inverted and will cut power to the SIM on the next restart. Rule out loose contacts and USB hub issues first, then click **Restart to Verify**. |
   | Slot reports SIM present, but SIM not ready | Unrelated to detection polarity—go back to steps 1 and 2 to check the SIM, contacts, and PIN lock. |
   | Hot-swap detection disabled | Does not affect daily operation, though swapping SIMs while powered on waits for a reset or restart before detecting the new card. Click **Restart to Verify** if you want automatic detection. |

   Do not change hot-swap detection with manual AT commands—use **Restart to Verify** so nSIM tests polarity automatically and reverts if verification fails.

## Swapped SIM While Running Takes Minutes to Appear

When **SIM Hot-Swap Detection** is disabled on a modem, a newly inserted SIM is not recognized until nSIM's periodic SIM interface reset runs, which can take several minutes. Click **Redetect SIM** or restart the modem to detect it right away. On Quectel modems, enable hot-swap detection with **Restart to Verify** (above) so future swaps are recognized within seconds.

## Network Interface Name Changed After Restart

Linux device names such as `wwan0` and `ttyUSB2` change whenever USB re-enumerates; this is expected. nSIM tracks modems by IMEI, so the device ID and display name in the web UI stay fixed. Always reference the device ID in scripts and API calls rather than hardcoding interface names or `/dev` paths.
