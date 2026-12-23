---
title: Install on Windows
description: Run nSIM in the Windows tray or as a service and check modem support, folder permissions and updates.
sidebar:
  order: 3
---

Run nSIM in the Windows tray or as a service. USB card readers can use Windows PC/SC. A modem needs an available AT serial port (COM).

## Before You Begin

- Use Windows 10, 11 or Windows Server 2016 or later with the `amd64`, `arm64` or `386` build. Allow 512 MiB of available memory. WWAN cellular data on Windows Server is unconfirmed.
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

Right-click the tray icon to open the web UI, data or logs. The menu is in Simplified Chinese only. **开机自启** starts nSIM at sign-in. **自动更新** syncs with **Settings › About › Software Update**. Quitting interrupts calls and proxies. Wait until idle before choosing **退出 nSIM**.

Restarting interrupts calls and proxies. For LAN access, finish setup and set the administrator password, then change `server.port` in `config\config.yaml` to `6746` or a specific LAN address. Allow the port through Windows Firewall and restart nSIM when idle.

## Command-Line Flags and Windows Service

### Windows Command-Line Flags

When launching `nsim.exe` from PowerShell or Command Prompt, two Windows-specific flags are available alongside the standard flags (`-c`, `-backend-only`, `-healthcheck`, `-reset-secrets`, and `probe`):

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

Windows does not support host-side VoLTE. When managing a modem on Windows, nSIM leaves the modem's existing built-in IMS/VoLTE firmware state untouched and **does not automatically restore** a modem whose built-in IMS/VoLTE was previously disabled. Leaving that state untouched does not guarantee that modem native calls will connect—actual calling still depends on the modem's firmware state, carrier voice support, and matching WASAPI audio devices. Prefer a card reader with VoWiFi on Windows.

- While roaming on a uniquely bound managed WWAN adapter, nSIM blocks cellular data by default without affecting voice, SMS, AT control, or your saved normal **Mobile Data** preference. To use roaming data after checking carrier rates, explicitly confirm **Allow Roaming Data** on the device page (applies only to the current SIM and session; roaming charges may apply) and click **Revoke Roaming Data** anytime to disconnect. Unbound or ambiguous adapters are never blindly disconnected.
- Close any program holding the COM port. AT supports scanning and manual operator selection. VoWiFi over AT alone is experimental and requires firmware that can authenticate the SIM in Airplane Mode.
- Data, IP rotation and per-SIM proxies require a unique WWAN adapter match. For native calls, WASAPI separately matches the modem’s recording and playback devices (run `nsim.exe probe` to check detected USB sound cards and composite parent grouping without exposing private information). Ambiguous matches never fall back to the PC’s microphone or speakers.
- See [Platform Support and Limitations](/en/reference/platform-support/) for other differences.

## Next Steps

- [Complete First-Time Setup](/en/guides/deploy/first-login/)
- [Manage SIMs with a USB Card Reader](/en/guides/devices/card-reader/) or [Manage a Modem](/en/guides/devices/adopt-modem/)
- [Upgrade and Roll Back](/en/guides/deploy/upgrade/) to review Windows auto-update and rollback protection
