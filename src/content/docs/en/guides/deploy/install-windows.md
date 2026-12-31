---
title: Install on Windows
description: Run nSIM in the Windows tray or as a service and check modem support, folder permissions and updates.
sidebar:
  order: 3
---

Run nSIM in the Windows tray or as a service. Readers use Windows PC/SC. Modems can use Windows Mobile Broadband, AT serial ports or supported WinUSB interfaces. Compare all setups in the [Deployment Method vs. Feature Matrix](/en/reference/platform-support/#deployment-method-vs-feature-matrix).

## Before You Begin

- Use Windows 10, 11 or Windows Server 2016 or later, choosing the native binary that matches your host Windows architecture (`windows_amd64.exe` on 64-bit x64, `windows_arm64.exe` on ARM64, or `windows_386.exe` on 32-bit x86; running a 32-bit build under WOW64 or cross-architecture emulation on 64-bit Windows cannot bind WinUSB drivers). Allow 512 MiB of available memory. WWAN cellular data on Windows Server is unconfirmed. The experimental `386` build lacks Feishu support.
- Both the installation directory and data directory must live on a local **NTFS** volume with persistent ACLs (FAT32, exFAT, and SMB shares are not supported; symlinks and directory junctions are rejected).
- Download the binary for your architecture and `SHA256SUMS` from [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) (filenames follow the pattern `nsim_<version>_windows_amd64.exe`).

:::caution
Before inserting an overseas SIM, disable auto-connect and data roaming in Windows **Settings › Network & internet › Cellular**. `WwanSvc` may connect before nSIM starts, after it stops, or after wake; Windows protection applies only while nSIM is running on uniquely bound managed WWAN adapters and **cannot guarantee zero roaming charges**. A standard user can bind a per-SIM proxy but cannot raise the cellular metric (route protection degrades visibly). Even when an Administrator or service sets it to `5000`, that only lowers priority, so the PC can still use SIM data if Wi-Fi or Ethernet drops. An opt-in Administrator option `windows_guard.experimental_disable_default_routes` defaults to off (see [Config File](/en/reference/config-file/#windows_guard)). Cold boot, update self-test, `nsim.exe probe`, and Quectel EC25 USB audio detection are live-verified on Windows 11 ARM64, while Windows cellular WWAN/MBIM runtime, roaming protection, and experimental routing are not yet verified on physical Windows x64 cellular hardware; see [Prevent Roaming Charges](/en/guides/devices/prevent-roaming-charges/).
:::

## Recommended Installation Directory

For desktop tray use, install nSIM in a user-private directory:

```text
%LOCALAPPDATA%\nSIM\nsim.exe
```

In-app updates check actual write access and NTFS permissions (ACLs). The current account needs write access to the program folder. Other standard users should have none.

If you omit `-c` and the working directory has no `config\config.yaml`, nSIM can still start from a read-only program folder. Desktop mode stores data in `%LOCALAPPDATA%\nSIM` and services use `%ProgramData%\nSIM`. In-app updates are disabled in both cases.

## Verify and Place the Binary

Both installation examples overwrite any existing executable at the destination. For an existing installation, follow [Upgrade and Roll Back](/en/guides/deploy/upgrade/).

Put the downloaded `.exe` and `SHA256SUMS` from the same release in one folder, verify the SHA-256 digest in PowerShell, and copy the file to `%LOCALAPPDATA%\nSIM\nsim.exe` (adjust the version and architecture as needed):

```powershell
$bin = 'nsim_v<version>_windows_amd64.exe'
$actual = (Get-FileHash -Algorithm SHA256 $bin).Hash.ToLower()
$expected = (Select-String -Path .\SHA256SUMS -Pattern "(^|\s)\*?$([regex]::Escape($bin))$").Line.Split()[0].ToLower()
if (-not $expected -or $actual -ne $expected) { throw "SHA-256 verification failed" }

$dir = Join-Path $env:LOCALAPPDATA 'nSIM'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Copy-Item $bin (Join-Path $dir 'nsim.exe') -Force
```

## Launch and System Tray

Double-click `%LOCALAPPDATA%\nSIM\nsim.exe` to start nSIM:

- **Safe first-run bootstrap**: If no `config\config.yaml`, database, or master key exists yet, nSIM writes a minimal loopback-only config (`server.port: "127.0.0.1:6746"`) and automatically opens `http://127.0.0.1:6746` in your browser for initial setup. Browsers treat `127.0.0.1` as a secure context, so local browser calling can use your microphone right away.
- **Single-instance wake-up**: Launching `nsim.exe` a second time for the same data directory does not start a duplicate process — it notifies the running instance and opens the web UI.
- **Data location.** With the recommended setup, configuration, database, master key and logs live under the program folder. Keep the entire folder together when moving it.

Right-click the tray icon to open the web UI, data or logs. The tray supports English and Simplified Chinese. **Launch at Login** starts nSIM at sign-in. **Auto-Update** syncs with **Settings › About › Software Update**. Quitting interrupts calls and proxies. Wait until idle before choosing **Quit nSIM**.

Restarting interrupts calls and proxies. For LAN access, finish setup and set the administrator password, then change `server.port` in `config\config.yaml` to `6746` or a specific LAN address. Allow the port through Windows Firewall and restart nSIM when idle.

## Command-Line Flags and Windows Service

### Windows Command-Line Flags

When launching `nsim.exe` from PowerShell or Command Prompt, two desktop tray and console flags are available alongside the standard flags (`-c`, `-backend-only`, `-healthcheck`, `-reset-secrets`, and `probe`):

| Flag | Purpose |
| --- | --- |
| `-no-tray` | Disable the Windows system tray icon and menu while running in a user session. |
| `-console` | Attach to the parent console for log output and disable the system tray (useful for foreground troubleshooting). |

Running `nsim.exe probe`, `-healthcheck`, `-reset-secrets`, or `-h` automatically attaches to the parent console when stdout and stderr are not redirected, while preserving piped or redirected streams (such as `nsim.exe probe --json > probe.json`). See [Command-Line Flags and Subcommands](/en/reference/config-file/#command-line-flags-and-subcommands) for the full list.

### Running as a Windows Service

There is no separate `-service` flag: when launched by the Windows Service Control Manager (SCM), `nsim.exe` detects service mode automatically, disables the tray, and handles SCM start, stop, and shutdown requests cleanly.

When running as a `LocalSystem` service, place `nsim.exe` in an NTFS directory writable only by `SYSTEM` and `Administrators` (such as `C:\Program Files\nSIM\`) so the NTFS ACL safety check allows in-app updates. From an elevated PowerShell prompt:

```powershell
New-Item -ItemType Directory -Force -Path 'C:\Program Files\nSIM' | Out-Null
Copy-Item '.\nsim_v<version>_windows_amd64.exe' 'C:\Program Files\nSIM\nsim.exe' -Force

sc.exe create nSIM binPath= "`"C:\Program Files\nSIM\nsim.exe`"" start= auto DisplayName= "nSIM"
sc.exe start nSIM
```

In-app updates also require permission to query, start and stop the service. If the new version fails its 120-second health check, nSIM rolls back automatically. Manual rollback to the previous version lasts up to 7 days or until the next update, whichever comes first.

## Before Connecting a Modem

Modems on Windows connect in one of two ways—check which driver owns your modem before inserting an overseas SIM:

:::caution
- **Mobile Broadband only**. A device without a COM port may appear as `mbn`. Signal and registration are available, but some details and AT commands are unavailable. Keep the working mobile broadband driver.
- **Inbox WinUSB userspace USB mode (experimental on physical Windows cellular hosts)**: If you bind WinUSB to a modem's QMI interface, managing a recognized Qualcomm-based Quectel modem that also exposes AT access attempts to write **Boot in Airplane Mode** and disable built-in IMS/VoLTE in modem firmware for experimental host-side VoLTE. Successful firmware writes take effect after a modem restart and **are not restored** when you stop managing the modem. **Windows WWAN Guard roaming blocks do not apply to WinUSB userspace USB**—cellular data follows nSIM's saved **SIM Policy** directly.
- **Traditional Windows WWAN + AT COM mode**: When an AT channel is available on a recognized Qualcomm-based Quectel modem, nSIM still attempts to write persistent **Boot in Airplane Mode** to modem firmware (takes effect after a modem restart and **is not restored** when you stop managing). Because host-side VoLTE is unsupported on Windows WWAN, nSIM leaves the modem's existing built-in IMS/VoLTE firmware state untouched and **does not automatically restore** a modem whose built-in IMS/VoLTE was previously disabled—leaving IMS untouched does not mean other firmware settings remain unchanged. It also does not guarantee modem native calls will connect, as calling still depends on firmware state, carrier voice support, and matching WASAPI audio devices. Prefer VoWiFi for voice calls on Windows.
:::

- **Setting up modems missing vendor drivers (`Code 28`)**: When a supported cellular modem shows Code 28 in Windows Device Manager (**Code 28 · Missing driver** in nSIM), open **Settings › Managed Devices › Windows WinUSB Driver Setup** and select **Bind Inbox WinUSB Driver** (running from an unelevated tray session prompts Windows UAC confirmation; from an Administrator shell you can also run `nsim.exe -bind-winusb -instance-id "<USB\VID_...&MI_xx\...>"` and then select **Rescan** in the UI). From v0.1.1, compatible USB QMI/QMAP modems over WinUSB support multiple cellular data connections so cellular MMS and experimental host-side VoLTE can each open a separate connection (unavailable via a system WWAN adapter alone). Use the native binary matching your host Windows architecture—32-bit WOW64 processes are rejected (**Running in 32-Bit Compatibility Mode (WOW64)**). nSIM binds Microsoft's built-in `winusb.inf` only to allowlisted cellular child interfaces (`&MI_xx`), skips composite parent `usbccgp` and USB audio interfaces such as `MI_05` (**Skipped (USB Audio)**) so WASAPI call audio stays intact, and preserves healthy `wmbclass.sys` Mobile Broadband interfaces by default (**Preserved (wmbclass)**). If **Driver Bound; Rescan Incomplete** appears, select **Rescan**; if **Restart Required** appears, wait for active calls and proxies to finish before restarting Windows for the driver change to take effect.
- **Roaming guard on Windows WWAN**: While roaming on a uniquely bound managed Windows WWAN adapter, nSIM blocks cellular data by default without affecting voice, SMS, AT control, or your saved normal **Mobile Data** preference. Allowing roaming data may incur high roaming charges; after checking carrier rates, explicitly confirm **Temporarily Allow Data Roaming** on the device page (applies only to the current SIM and session). Clicking **Revoke Temporary Access** immediately disconnects roaming data. Unbound or ambiguous WWAN adapters are never blindly disconnected.
- **COM ports, WWAN matching, and WASAPI audio**: For AT serial mode, close any program holding the COM port (VoWiFi over AT alone is experimental and requires firmware that can authenticate the SIM in Airplane Mode). In WWAN mode, data, IP rotation, and per-SIM proxies require a unique WWAN adapter match. For modem native calls in either mode, WASAPI separately matches the modem's recording and playback devices (run `nsim.exe probe` to inspect detected USB sound cards and composite parent grouping without exposing private data). From v0.1.1, nSIM automatically matches WASAPI audio devices to modems and retries a lost device up to three times during a call; ambiguous matches never fall back to the PC's microphone or speakers.
- **External reader cold reset and tray/service coordination (experimental)**: After certain read failures, nSIM can attempt one card cold reset on a verified external single-slot PC/SC reader that it controls exclusively (without cycling USB port power). Tray and Windows Service instances coordinate hardware access through a local shared directory initialized on the first Administrator or SYSTEM run: driver binding is blocked while devices are busy, read-only diagnostics remain available with limited permissions, and after an unexpected exit the next startup checks the SIM, adapter, and settings before reversing only unchanged routes written by nSIM.
- **Sleep and wake**: After Windows wakes from sleep, nSIM checks for due scheduled automations and rechecks device state.
- See [Platform Support and Limitations](/en/reference/platform-support/) for full platform details.

## Next Steps

- [Complete First-Time Setup](/en/guides/deploy/first-login/)
- [Manage SIMs with a USB Card Reader](/en/guides/devices/card-reader/) or [Manage a Modem](/en/guides/devices/adopt-modem/)
- [Upgrade and Roll Back](/en/guides/deploy/upgrade/) to review Windows auto-update and rollback protection
