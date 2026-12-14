---
title: Install on Windows
description: Run the standalone pure-Go nSIM binary on Windows with native system tray or Windows Service support, plus directory ACL rules and feature parity.
sidebar:
  order: 3
---

nSIM ships as a single native Windows executable for `windows/amd64`, `windows/arm64`, and `windows/386`. It is built in pure Go (`CGO_ENABLED=0`) with zero external runtime dependencies and no black console window (`-H=windowsgui`) — double-click to run quietly in the system tray.

## Before You Begin

- Windows 10 / 11 or Windows Server (`amd64`, `arm64`, or `386`), with at least 512 MiB of available memory recommended.
- Both the installation directory and data directory must live on a local **NTFS** volume with persistent ACLs (FAT32, exFAT, and SMB shares are not supported; symlinks and directory junctions are rejected).
- Download the binary for your architecture and `SHA256SUMS` from [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) (filenames follow the pattern `nsim_<version>_windows_amd64.exe`).

## Recommended Installation Directory

For desktop tray use, install nSIM in a user-private directory:

```text
%LOCALAPPDATA%\nSIM\nsim.exe
```

By default, this folder grants write permission only to your user account, `SYSTEM`, and `Administrators`, which satisfies the security checks required for in-app automatic updates.

:::caution[Avoid C:\nSIM or Public Folders]
Directories such as `C:\nSIM` and `C:\Users\Public` inherit write permissions for `Users`, `Authenticated Users`, or `Everyone`. To prevent unprivileged accounts from swapping the executable, nSIM disables in-app updates in those locations (reason code `unsafe_install_directory`).

If you place `nsim.exe` in a read-only folder such as `C:\Program Files\nSIM` and launch it as a standard desktop user, nSIM still starts (writing data to `%LOCALAPPDATA%\nSIM`), but in-app self-updates are disabled.
:::

## Verify and Place the Binary

Put the downloaded `.exe` and `SHA256SUMS` from the same release in one folder, verify the SHA-256 digest in PowerShell, and copy the file to `%LOCALAPPDATA%\nSIM\nsim.exe` (adjust the version and architecture as needed):

```powershell
$bin = 'nsim_v0.0.3_windows_amd64.exe'
$actual = (Get-FileHash -Algorithm SHA256 $bin).Hash.ToLower()
$expected = (Select-String -Path .\SHA256SUMS -Pattern "(^|\s)\*?$([regex]::Escape($bin))$").Line.Split()[0].ToLower()
if (-not $expected -or $actual -ne $expected) { throw "SHA-256 verification failed" }

$dir = Join-Path $env:LOCALAPPDATA 'nSIM'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Copy-Item $bin (Join-Path $dir 'nsim.exe') -Force
```

## Launch and System Tray

Double-click `%LOCALAPPDATA%\nSIM\nsim.exe` to start nSIM:

- **Safe first-run bootstrap**: If no `config\config.yaml`, database, or master key exists yet, nSIM writes a minimal loopback-only config (`server.port: "127.0.0.1:7575"`) and automatically opens `http://127.0.0.1:7575` in your browser for initial setup. Browsers treat `127.0.0.1` as a secure context, so local browser calling can use your microphone right away.
- **Single-instance wake-up**: Launching `nsim.exe` a second time for the same data directory does not start a duplicate process — it notifies the running instance and opens the web UI.
- **Portable working directory**: Without `-c`, if the current directory has no `config\config.yaml`, nSIM anchors its working directory to the folder containing `nsim.exe`, keeping `config\`, `data\nsim.db`, `data\secrets\master.key`, and `logs\` together.

Click the nSIM icon in the bottom-right notification area to open the web UI at any time. Right-clicking the tray icon opens this menu (the native Windows tray labels are currently displayed in Simplified Chinese):

| Menu Item | Behavior |
| --- | --- |
| **打开 Web UI** (Open Web UI) | Bold default action; opens the instance web console in your default browser. |
| Status line (disabled) | Displays the current version and running or update state (such as downloading or update available). |
| **开机自启** (Start at Sign-in) | Toggles current-user login autostart under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` (value `nSIM`). If you move the folder and the old path no longer exists, the next launch updates the path automatically. |
| **自动更新** (Auto-Update) | Synced two-way with **Settings › About › Software Update**. Grayed out with a hint until initial setup and the license terms are completed, or when install-directory permissions do not allow safe updates. |
| **检查更新** (Check for Updates) | Checks immediately for a newer signed release. |
| **打开数据目录** (Open Data Folder) | Opens the `data` directory in File Explorer. |
| **打开日志目录** (Open Log Folder) | Opens the `logs` directory in File Explorer. |
| **退出 nSIM** (Quit nSIM) | Gracefully closes sessions, checkpoints the database, and exits. Windows sign-out and shutdown trigger the same graceful shutdown. |

To allow access from other devices on your LAN, finish initial setup to set an administrator password first, then edit `config\config.yaml` to change `server.port` to `7575` (or a specific LAN address), allow the port through Windows Firewall, and restart nSIM.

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
Copy-Item '.\nsim_v0.0.3_windows_amd64.exe' 'C:\Program Files\nSIM\nsim.exe' -Force

sc.exe create nSIM binPath= "`"C:\Program Files\nSIM\nsim.exe`"" start= auto DisplayName= "nSIM"
sc.exe start nSIM
```

`LocalSystem` has query, start, and stop permissions on the default `nSIM` service, enabling in-app updates and automatic rollback. If you run under a custom low-privilege service account without permission to control the service, in-app updates fail closed (`service_control_unavailable`) and you should upgrade manually.

## Feature Parity on Windows

Windows supports the full day-to-day nSIM feature set, with only Linux kernel–specific features remaining Linux-only:

| Feature | Windows Support | Notes |
| --- | --- | --- |
| VoWiFi voice, SMS, MMS, RCS, and USSD | Supported | Includes browser calls, recordings, AI transcription/translation, and Linphone SIP gateway |
| USB smart card readers | Supported | Uses native Windows PC/SC (`WinSCard`) with PnP hot-plug monitoring — no extra daemon required |
| Cellular modems (WWAN / MBIM & AT serial) | Supported | Native Windows MBN COM API and COM serial ports, including mobile data, per-SIM inbound proxies, and traffic counters |
| Modem native voice audio bridge | Supported | Pure-Go COM WASAPI bridge strictly bound to the modem's audio endpoints (never falls back to system default mic/speaker) |
| External `sing-box` proxy kernel | Supported | Auto-downloads and verifies official Windows 3-arch (`amd64` / `arm64` / `386`) archives and binaries |
| External `evs-codec` voice component | Supported | Supports Windows 3-arch (`v0.2.2`) on-demand downloads with hidden subprocess windows |
| Encrypted backups, live restore, automation, and notifications | Supported | Full web backup/restore and scheduled backups; `windows/386` omits the Feishu notification channel (same as Linux 32-bit) |
| In-app auto-updates and automatic rollback | Supported | Crash-consistent single-step replacement via transaction-isolated guard and 120-second trial; see [Upgrade and Roll Back](/en/guides/deploy/upgrade/) |
| Host-side VoLTE (user-space QMI + QMAP) | Linux only | Requires Linux Qualcomm QMI and QMAP data plane; not supported on Windows |
| USB hardware reset and port power-toggle self-healing | Linux only | Depends on Linux `sysfs` / `usbfs`; connection rebuild and AT soft reboot still apply on Windows |

## Next Steps

- [Complete First-Time Setup](/en/guides/deploy/first-login/)
- [Manage SIMs with a USB Card Reader](/en/guides/devices/card-reader/) or [Manage a Modem](/en/guides/devices/adopt-modem/)
- [Upgrade and Roll Back](/en/guides/deploy/upgrade/) to review Windows auto-update and rollback protection
