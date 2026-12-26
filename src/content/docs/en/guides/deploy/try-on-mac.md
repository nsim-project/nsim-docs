---
title: Install on macOS
description: Run the experimental native macOS binary on Apple Silicon or Intel Macs, or run the Linux container in OrbStack.
sidebar:
  order: 4
---

nSIM provides experimental native macOS binaries for Apple Silicon (`darwin/arm64`) and Intel (`darwin/amd64`) on macOS 13.0 or later. Native builds access USB smart card readers directly through macOS PC/SC, connect to supported cellular modems over userspace USB without root privileges or kernel extensions, and run from the macOS menu bar. You can also pass USB hardware into [OrbStack](https://orbstack.dev) if you prefer a Linux container or VM.

:::note
Native macOS support is experimental. Long-running modem sessions and USB audio calls still need more hardware testing, especially on Intel Macs. See [Platform Support and Limitations](/en/reference/platform-support/).
:::

## Before You Begin

- macOS 13.0 (Ventura) or later on Apple Silicon (`darwin/arm64`) or Intel (`darwin/amd64`), with at least 512 MiB of available memory.
- Store nSIM and its `data/` directory on a local POSIX filesystem (local APFS recommended; FAT32, exFAT, NFS, and SMB are not supported). Reserve at least 1 GiB of free space.
- Create a dedicated folder such as `~/nsim` rather than running the binary directly from `~/Downloads` or your home directory, so `config/`, `data/`, and `logs/` stay isolated in one place.
- Download `nsim_v<version>_darwin_arm64` (Apple Silicon) or `nsim_v<version>_darwin_amd64` (Intel) along with `SHA256SUMS` from [GitHub Releases](https://github.com/nsim-project/nsim-release/releases).

:::caution
Before inserting an overseas SIM into a cellular modem, review [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/). When managing a recognized Qualcomm-based Quectel modem with an available AT channel over userspace USB QMI, nSIM attempts to write **Boot in Airplane Mode** and disable built-in IMS/VoLTE in modem firmware. Successful firmware writes take effect after a modem restart and are not restored when you stop managing the modem. For VoWiFi calls and SMS only, a USB card reader has no cellular radio.
:::

## Install and Start the Native macOS Binary

1. Put the downloaded binary and `SHA256SUMS` in the same folder, verify the SHA-256 checksum in Terminal, and install the binary into a dedicated `~/nsim` directory (replace `<version>` and the architecture suffix to match your Mac):

   ```bash
   shasum -a 256 -c --ignore-missing SHA256SUMS
   ```

   Continue only if the matching line prints `OK`. For an existing installation, [back up before upgrading](/en/guides/deploy/upgrade/).

   ```bash
   install -d -m 0700 ~/nsim &&
   install -m 0755 'nsim_v<version>_darwin_arm64' ~/nsim/nsim
   ```

2. Launch nSIM from its directory:

   ```bash
   cd ~/nsim
   ./nsim
   ```

   - **First-run loopback bootstrap and menu bar**: In an interactive desktop session, nSIM places an icon in the macOS menu bar (without occupying the Dock). When no `config/config.yaml`, database, or master key exists yet, it writes a loopback-only config (`server.port: "127.0.0.1:6746"`) and opens `http://127.0.0.1:6746` in your browser for initial setup. Because browsers treat `127.0.0.1` as a secure context, local browser calls can access your microphone right away.
   - **Menu bar actions**: Click the menu bar icon to open the web UI, data folder, or logs. Menu labels currently appear in Simplified Chinese: **打开 Web UI** (Open Web UI), **开机自启** (Start at Login), **自动更新** (Auto-Update), **检查更新** (Check for Updates), **打开数据目录** (Open Data Folder), **打开日志目录** (Open Log Folder), and **退出 nSIM** (Quit nSIM). Quitting stops active calls and proxies, so wait until idle before choosing **退出 nSIM**.
   - **Terminal and headless flags**: Pass `-no-tray` to run without the menu bar icon, or `-console` to stay attached to the current terminal without the menu bar. Run `./nsim probe` anytime for a read-only, redacted hardware check.

### Data Directory and Start at Login

Where macOS stores `config/`, `data/`, and `logs/` depends on how nSIM is started:

- **Explicit `-c <path>`**: Keeps the caller's current working directory.
- **Standalone binary in a writable folder**: When started from a non-root directory that already contains `config/config.yaml` or is writable (such as `cd ~/nsim && ./nsim`), nSIM keeps using that folder.
- **LaunchAgent, root `/`, read-only folder, or `.app` bundle**: When launched with working directory `/`—including login autostart via **开机自启** (`~/Library/LaunchAgents/cc.nsim.agent.plist`)—or from inside an `*.app` bundle or read-only directory without a local `config/config.yaml`, nSIM stores data in `~/Library/Application Support/nSIM` (`0700`).

To check which directory a running instance is actually using, choose **打开数据目录** (Open Data Folder) from the macOS menu bar—Finder opens the active `data/` folder, and its parent directory holds both `config/` and `data/` (do not rely on **Settings › About › Config Path**, which displays the relative path `config/config.yaml` by default).

Because the default LaunchAgent (`~/Library/LaunchAgents/cc.nsim.agent.plist`) starts without a `WorkingDirectory`, enabling **开机自启** (Start at Login) after a manual `cd ~/nsim && ./nsim` run switches the next login start to `~/Library/Application Support/nSIM`. Passing `-c` alone changes only the config file path while `data/nsim.db` still follows the active working directory. To preserve existing messages, settings, and `data/secrets/master.key` when switching to **开机自启**, back up first, wait until calls and proxies are idle, quit nSIM and check that the destination has no existing data before moving `config/` and `data/` together into `~/Library/Application Support/nSIM` (or configure `WorkingDirectory` in a custom LaunchAgent plist).

### Updates, Hardware Access, and Optional `.app` Packaging

- **In-app updates**: A standalone binary owned by your user in a directory without group or world write permissions supports signed in-app updates and 7-day rollback under **Settings › About › Software Update**. Idle automatic installation (**Install Automatically When Idle**) requires LaunchAgent supervision (**开机自启**); an unsupervised foreground terminal session allows manual in-app installation only.
- **Modems, readers, audio, and sleep**: USB card readers work out of the box via macOS PC/SC. Supported modem interfaces use IOKit userspace USB (`auto` or `userspace`) without root. Both `sing-box` and `evs-codec v0.2.3` support automatic downloads on both Mac architectures. Placing a modem native call over CoreAudio USB audio prompts macOS for **Microphone** permission (`System Settings › Privacy & Security › Microphone`); VoWiFi and host-side VoLTE browser calls only use your browser's microphone permission. When your Mac wakes from sleep, nSIM automatically triggers a scheduler and session check, though active calls and proxies still drop while the Mac is asleep—keep an always-on host awake.
- **Optional `.app` / `.dmg` bundle**: The source repository includes `deploy/macos/package-app-dmg.sh` to assemble a signed Universal `nSIM.app` menu bar bundle (storing data under `~/Library/Application Support/nSIM` by default and managing login autostart through macOS Login Items). Inside any `*.app` bundle, nSIM intentionally disables in-place binary replacement (**In-app installation unavailable in this environment**) so self-updates never break the bundle's code signature or Microphone permission; see [Manual Upgrade](/en/guides/deploy/upgrade/#manual-upgrade) for replacing the entire app from a new `.dmg` (`macos_app_bundle`).

## Running Linux in OrbStack

If you specifically need a Linux container or Linux VM on a Mac, OrbStack 2.2.3 or later supports USB passthrough for Qualcomm modems and card readers. Cellular modems remain untested on other Mac Docker setups.

OrbStack Docker mounts `/sys` read-only by default, which can block kernel QMI mode switches and kernel QMAP setup, and containers lack in-app updates and rollback. Running the Linux binary under `systemd` inside an OrbStack Linux VM avoids read-only `/sys` and supports in-app updates. Sleep or closing the lid can pause the VM and drop USB passthrough, interrupting calls and proxies.

### Pass the Modem Into OrbStack

1. List USB devices in your macOS terminal:

   ```bash
   orb usb list
   ```

   Find your modem or card reader (for example, vendor ID `2c7c` for Quectel or `05c6` for Qualcomm) and note the device ID in the first column.
2. Attaching disconnects Mac apps using that USB device—stop native macOS nSIM or release the device first, wait until idle, and attach the device ID:

   ```bash
   usb_id='replace-with-device-id'
   orb usb attach "$usb_id"
   ```

   Run `orb usb list` again; when that row shows `attached`, passthrough is active.

### Start the Container in OrbStack

Run the commands below in your **macOS terminal** using a dedicated folder under your home directory (such as `~/nsim-orbstack`):

1. Create the directories:

   ```bash
   mkdir -p ~/nsim-orbstack/config ~/nsim-orbstack/data ~/nsim-orbstack/logs
   cd ~/nsim-orbstack
   ```

2. Following [Install with Docker](/en/guides/deploy/install-docker/), create `docker-compose.yml` and `config/config.yaml` inside `~/nsim-orbstack`, then run `chmod 600 config/config.yaml`.
3. **With multiple modems, OrbStack USB recovery checks device counts and may detach and reattach healthy modems of any model, interrupting active calls and data.** Only if that interruption is acceptable, add this read-only volume under `volumes` in `docker-compose.yml` (for OrbStack only; never add it on a native Linux host):

   ```yaml
         - /opt/orbstack-guest:/opt/orbstack-guest:ro
   ```

4. Start the container and open `http://127.0.0.1:6746`:

   ```bash
   docker compose up -d
   ```

USB audio passthrough for modem native calls remains unverified in OrbStack (VoWiFi calls do not use it). Avoid manual hub port cycling or USB resets inside OrbStack, which can make devices disappear until reattached or physically reconnected. Update Docker deployments by [replacing the image](/en/guides/deploy/upgrade/#manual-upgrade).

## Next Steps

- [Complete First-Time Setup](/en/guides/deploy/first-login/)
- [Manage SIMs with a USB Card Reader](/en/guides/devices/card-reader/) or [Plug In a Modem and Send Your First SMS](/en/start/first-sms/)
- [Upgrade and Roll Back](/en/guides/deploy/upgrade/)
