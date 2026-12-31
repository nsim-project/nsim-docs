---
title: Modem Not Appearing or SIM Not Detected
description: Troubleshoot missing modems or USB card readers, devices dropping off USB, device recovery needing attention, unresponsive qmi-proxy, and inserted SIM cards showing No SIM.
sidebar:
  order: 2
---

For a missing modem, reader or SIM, start with the device list and power supply, then check drivers and permissions. The `lsusb`, `dmesg` and `/dev` checks below apply to Linux.

## Modem Missing in Settings › Managed Devices

1. Under **Settings › Managed Devices**, check **Ignored Devices**. If no other app needs the modem, select **Stop Ignoring** and rescan.
2. Unplugging interrupts calls and data. Wait until idle, then check power, USB cable and fit. Try a direct port.
3. **On Windows**, check **Settings › Managed Devices** for **Windows WinUSB Driver Setup**: if a supported modem's interfaces report Code 28 in Windows Device Manager (**Code 28 · Missing driver** in nSIM), make sure you are running the native binary matching your Windows OS architecture (32-bit WOW64 cannot bind drivers), select **Bind Inbox WinUSB Driver**, approve the UAC prompt, and select **Rescan** if **Driver Bound; Rescan Incomplete** appears (or restart Windows if **Restart Required** appears). For AT serial mode, check the COM port with `nsim.exe probe` and close any serial utility or vendor app holding it. Windows may detect a Mobile Broadband interface as `mbn` without a COM port. Some details will be unavailable. Keep the working driver.
4. **On Linux or macOS**, run `nsim probe` (`lsusb` and `nsim probe` on Linux; `./nsim probe` on macOS). On WSL2, check USB attachment first and then kernel modules. See the [platform comparison](/en/reference/platform-support/).
5. For Docker, compare the host results with `docker exec nsim /app/nsim probe`. If only the container misses the device, check the [mounts](/en/guides/deploy/install-docker/).

## Unable to Read IMEI When Managing a Modem

nSIM identifies modems by hardware IMEI. A backup IMEI cannot fix a read failure. After power-up, let initialization retries finish before checking the control port and power supply.

The modem row under **Other Devices** is grayed out and says "Device not responding; unable to read IMEI":

1. **Modem recently powered on or restarted**: boot initialization takes 20–30 seconds. Wait half a minute and click **Rescan** under **Other Devices**.
2. **Busy port.** Check whether Linux `ModemManager` is using it. Stopping the service can disconnect other modems. Use a udev rule to exclude just the target modem.
3. **Unresponsive port.** Unplugging interrupts calls and data. When idle, reconnect the USB cable or cycle only that port on a switched hub.

## Device Nodes Visible in Container but Cannot Be Opened

The container sees `/dev/ttyUSB*` and other nodes, but logs report `operation not permitted` or permission errors. This means the container lacks character-device cgroup permissions or network capabilities.

Check `cap_add: [NET_ADMIN]`, the full `/dev:/dev` mount and all five `device_cgroup_rules` against the [installation example](/en/guides/deploy/install-docker/). PCIe MHI may need extra permissions. Recreating the container interrupts all calls and proxies. Confirm the configuration, data and master key are persistent and wait until idle before running `docker compose up -d --force-recreate`.

## Modem Appears Then Disappears

- **Restart in progress.** Modem restarts, slot switches or writing settings with a restart may briefly remove the device. Writing a setting alone need not trigger a restart.
- **USB port hung**: run `dmesg | tail -50` on the host. If you see `unable to enumerate USB device`, follow the next section.

## Modem Drops Off the USB Bus and Never Returns

1. Check **Settings › About › Host Environment & Self-Healing** and wait for recovery in progress. Linux needs visible, writable hub port controls. Windows lacks USB resets and port cycling.
2. **On OrbStack, do not write to `port/disable` or perform a USB hardware reset.** A device can disappear from the VM even while marked `attached`. Reattachment may interrupt calls and data on other modems. Wait until idle, then follow the [Mac guide](/en/guides/deploy/try-on-mac/) to restore passthrough or physically reconnect the device.
3. On other Linux hosts, disabling the wrong port remotely can disconnect your management session. Check power and logs first. Unplugging disconnects the device’s sessions, so wait until idle before reconnecting the correct device.

## Device Recovery Shows Needs Attention

**Needs attention** means nSIM tried multiple rounds of reconnection and reset without recovering the device, or skipped certain recovery steps because the device was busy or the host lacked permissions.

1. Open the device's **Status** tab and read **What to Do** and **Previous Step** under **Device Recovery**.
2. For Linux Docker, pair the included `/sys/devices:/hostsys/devices` mount with `usb_recovery.sysfs_write_root: /hostsys`. Host udev rules only handle autosuspend.
3. Retrying may restart the modem and interrupt calls and data. After checking power and cables, wait until idle before using **Restart Modem** or **Restart Recovery** as prompted.

## Device Stuck in Offline, Control Recovering, or `qmi-proxy` Not Responding

- **Fresh startup or brief glitch**: if the status shows **Control Recovering** or **Initializing**, wait 1–2 minutes—most transient issues clear on their own (see [Device Status and Indicators](/en/reference/device-status/#status-indicator-and-run-states)).
- **Several QMI devices are offline.** Check USB and power first. Docker with host networking may share the host’s `qmi-proxy`. Restarting it affects other modems and apps using it. If it is stalled, wait until idle and restart it on the host.
- **Persistent connection failure.** On Windows COM mode, check for a busy serial port; for Code 28 interfaces, verify WinUSB driver status under **Settings › Managed Devices**. Switching control planes interrupts calls and data—verify matching kernel drivers or userspace USB support first, then [switch when idle](/en/reference/device-status/#control-plane).

## USB Card Reader Stops Responding or Disappears

After a timeout, wait for reconnection and verify the last write. Unplugging interrupts this reader’s sessions and recreating the container also interrupts other devices. Wait until idle.

1. **Card not seated properly or dirty contacts**: unplug the card reader and remove the SIM, check chip orientation, wipe the metal contacts, and reinsert firmly.
2. **SIM in use.** Close other management tools accessing the reader on the host, then click **Rescan** under **Settings › Managed Devices**.
3. **Missing Docker permissions.** Check the full `/dev:/dev` mount and add `c 189:* rwm` to existing rules if missing. Keep the other entries. Follow [container troubleshooting](#device-nodes-visible-in-container-but-cannot-be-opened) before recreating it.
4. **Stalled reader.** Only direct USB CCID on Linux attempts an automatic USB reset when idle. Linux PC/SC, Windows WinSCard, and macOS PC/SC lack USB port resets (on Windows, verified exclusive external single-slot PC/SC readers support one card cold reset after certain read failures without cycling USB power; on macOS, wake triggers a reader and SIM identity recheck). During large eSIM profile downloads, nSIM extends reader command timeouts automatically—let an active download finish before unplugging.
5. **PC/SC service unavailable.** Check the Linux socket and service. Stopping `pcscd` may interrupt other apps. If the host service lacks support, wait for shared sessions to finish and the socket to be released before using `NSIM_PCSC_MODE=bundled` and recreating the container. See [driver modes](/en/guides/devices/card-reader/#driver-modes-and-automatic-hang-recovery).
6. **Disconnects only after sitting idle.** Check USB autosuspend on the host. Standard CCID interfaces can use `60-nsim-modem-autosuspend.rules`. Check power management separately for custom interfaces.
7. **PC/SC read or write timeout.** Wait for reconnection and a fresh read. Verify the inserted SIM and previous write result before retrying.

## SIM Inserted but Shows No SIM or Unable to Read SIM

After a slot switch or power cycle, let the old session close and match the detected SIM to the physical slot. If the previous SIM still appears, pause sending and SIM writes until you redetect the SIM.

Reseating or redetecting a SIM can interrupt service. Phones and modems may register automatically, so check [roaming risks](/en/guides/devices/prevent-roaming-charges/) first. Wait until idle.

1. **Wrong orientation, loose contact, or automatic resets exhausted (most common)**: remove the SIM, verify orientation, wipe the contacts, and reinsert firmly (try another USB port or hub if power noise is suspected). Then open the device's **Status** tab and click **Redetect SIM** under **SIM Card** to clear the retry counter and reread immediately.
2. **SIM PIN or PUK lock is active**: if the banner shows **SIM Locked** (**PIN or PUK Required**), unlock the SIM directly in nSIM: Swapping SIMs in the same slot clears any entered PIN. Check the active SIM before typing again.

   :::danger
   Never guess a PIN or PUK—even when the modem does not report remaining attempts. Exhausting PIN attempts locks the card until you enter the 8-digit PUK from your carrier, and **exhausting PUK attempts permanently blocks the physical SIM card** (**SIM Permanently Blocked**), requiring a replacement SIM.
   :::

   Select **Unlock SIM (PIN / PUK)** on the device's **Status** tab (once unlocked and the ICCID is identified on a modem, you can also choose **Enable / Disable Lock** or **Change PIN** under **SIM › Advanced › SIM Services › SIM PIN Lock › Manage**). Check **Attempts Remaining** when shown, enter the 4–8 digit PIN (**Verify PIN**) or 8-digit PUK plus a new PIN (**Unblock with PUK**), and wait for service to recover automatically. AT, QMI and MBIM support this dialog. The last known ICCID stays visible while locked. Logs and audits hide PINs and PUKs. Powered-down SIM slots during an eSIM switch are tracked separately from PIN locks, and nSIM attempts to power the slot back up when supported.
3. **Quectel modem has inverted SIM Hot-Swap Detection**: the classic symptom is that the SIM works normally while running, then loses power and disappears the moment the modem restarts. Open the **Devices** page and expand **Modem Settings Check** at the top to read the **SIM Hot-Swap Detection** status.

   :::caution
   Firmware changes persist after management ends. **Restart to Verify** can restart the modem up to 3 times, interrupting calls, mobile data, proxies and VoWiFi each time. Wait until idle.
   :::

   | Status Starts With | Cause & Fix |
   | --- | --- |
   | SIM ready, but slot reports empty | Detection polarity is inverted and will cut power to the SIM on the next restart. Rule out loose contacts and USB hub issues first, then click **Restart to Verify**. |
   | Slot reports SIM present, but SIM not ready | Check contacts and PIN first. Detection polarity may still be uncertain. |
   | Hot-swap detection disabled | Does not affect daily operation, though swapping SIMs while powered on waits for a reset or restart before detecting the new card. Click **Restart to Verify** if you want automatic detection. |

   Do not change hot-swap detection with manual AT commands—use **Restart to Verify** so nSIM tests polarity automatically and reverts if verification fails.

## Swapped SIM While Running Takes Minutes to Appear

Without hot-swap detection, wait for the next SIM check. Redetection and restarts may interrupt service. When idle, try **Redetect SIM**. For calibration, see the preceding section.

## Network Interface Name Changed After Restart

Linux device names such as `wwan0` and `ttyUSB2` change whenever USB re-enumerates; this is expected. nSIM tracks modems by IMEI, so the device ID and display name in the web UI stay fixed. Always reference the device ID in scripts and API calls rather than hardcoding interface names or `/dev` paths.
