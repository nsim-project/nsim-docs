---
title: Supported Modems and Hosts
description: Hardware buying guidance and capability comparison for USB card readers and cellular modems, hardware probing with nsim probe, and host and CPU architecture requirements.
sidebar:
  order: 2
---

nSIM runs natively on Linux and Windows hosts, supporting USB smart card readers as well as 4G, LTE-A, and 5G cellular modems (AT, QMI, and MBIM on Linux; native WWAN / MBIM and AT COM serial ports on Windows). If you are still choosing hardware, start with three practical rules:

- **Receiving SMS and using VoWiFi only (typical overseas SIM keep-alive setup)**: Buy a USB smart card reader. It has no cellular radio, can never roam, and works plug-and-play.
- **Need mobile data, inbound proxies, or host-side VoLTE**: Choose a Quectel EC20 (fully verified on real hardware). Other Qualcomm QMI modems have generic experimental support.
- **Pulled laptop M.2 MBIM modems** (such as Dell DW5821e or Sierra EM7455): Do not support host-side VoLTE, do not turn off the cellular radio while running VoWiFi (roaming risk for overseas SIMs), and some require unlocking the FCC lock on the host first.

Once connected, check **Devices › Modem › Model Capabilities** in the UI or run `nsim probe` on the host for exact device capabilities.

## Support Tiers

| Tier | Meaning |
| --- | --- |
| Officially verified | Tested item by item on physical hardware and live carrier networks. |
| Community tested | Recorded from redacted `nsim probe` reports and live-network feedback submitted by users, noting working capabilities and caveats. |
| Generic experimental | Adapted from standard 3GPP AT, QMI, or MBIM specifications or datasheets; not yet individually verified on physical hardware. |

Inside **Model Capabilities**, each feature is labeled **Verified**, **Datasheet**, **Unverified**, or **Not supported**. Non-Quectel or unrecognized models automatically skip Quectel-specific features (such as the USB audio switch, locator LED, and modem MMS) and enable an option only when hardware support is detected.

## Hardware Comparison

| Hardware Class & Typical Models | Tier | eSIM Management | VoWiFi | Mobile Data / Inbound Proxy | VoLTE & Modem Voice |
| --- | --- | --- | --- | --- | --- |
| **USB smart card readers** (SCR Prime, standard USB CCID / PC/SC readers, multi-slot SIM banks) | Officially verified (VoWiFi) / Experimental (eSIM) | Supported (experimental) | Supported (no radio, never roams) | N/A | N/A |
| **Qualcomm QMI + QMAP modems** (Quectel EC20 / EC25 / EG25 / EM20 / RM500Q / RM520N, SIMCom SIM7600G-H / SIM8200, Sierra in QMI mode) | Officially verified (EC20) / Generic experimental (others) | Supported | Supported (enters Airplane Mode automatically) | Supported | EC20 host-side VoLTE and native voice verified; others generic experimental |
| **Generic MBIM modems** (Sierra EM7430 / EM7455 / EM7565 / EM9191, Dell DW5821e / DW5930e, Fibocom L850-GL / FM350-GL, Telit LN920) | Generic experimental | Supported | Limited (**does not disable cellular radio**) | Supported | No host-side VoLTE; native voice unsupported or limited |
| **AT serial + network interface modems** (Quectel EC200 / EC600, SIMCom A7670, AirM2M Air780E, etc.) | Generic experimental | Firmware-dependent | Generic experimental | Limited (binds host NIC; no managed IP rotation) | No host-side VoLTE; native voice unverified |

Hard hardware limits to weigh before buying:

- **MBIM modems keep the cellular radio on during VoWiFi**: Overseas SIMs risk local roaming. If you need the radio strictly off for VoWiFi, use a USB card reader or a Qualcomm QMI modem.
- **Host-side VoLTE requires Linux with Qualcomm QMI + QMAP**: Windows, MBIM (USB or PCIe MHI), and AT-only modems do not support host-side VoLTE.
- **Video calls, RCS, real-time text, and EVS**: Implemented in nSIM's host-side protocol stack independent of modem voice hardware; all are currently experimental — see [Feature Maturity](/en/concepts/maturity/).

## Detecting Hardware with `nsim probe`

When evaluating a new modem, checking driver bindings, or submitting compatibility reports, run the built-in read-only subcommand `nsim probe`. It needs no config file, starts no server, and does not open the database:

```bash
# Passive read-only scan (recommended first run): opens no /dev ports; safe while nSIM is running
/opt/nsim/nsim probe

# Run inside a Docker container
docker exec nsim /app/nsim probe

# Print or save a redacted JSON report containing no private data
/opt/nsim/nsim probe --json
/opt/nsim/nsim probe --out probe-report.json

# Optional read-only active probe: reads firmware version and standard capabilities (no writes, no SIM IDs)
/opt/nsim/nsim probe --active --out probe-report.json
```

| Flag | Default | Description |
| --- | --- | --- |
| `--active` | Off | Enables read-only active probing (queries standard firmware and service info only; sends no write or vendor commands). Stop services holding serial ports first, or share access through `qmi-proxy` / `mbim-proxy`. |
| `--json` | Off | Prints the formatted redacted JSON report to stdout. |
| `--out <file>` | Empty | Writes the redacted JSON report to the specified file. |
| `--timeout <duration>` | `3s` | Timeout per active probe query (applies only with `--active`). |

`nsim probe` never reads USB serial numbers, IMEI, IMSI, ICCID, EID, phone numbers, hostnames, IPs, or MAC addresses, and automatically redacts any sensitive strings that might appear in device output. The resulting report contains no private data and is safe to share publicly.

## Common Cellular Modem Models

nSIM identifies modems using a combination of firmware version prefix, model string, and USB VID/PID. Unlisted modems appear as **Unknown model** and receive standard protocol commands only.

### Quectel 4G and LTE-A / 5G

| Series | Covered Models | Tech | Host-Side VoLTE | Modem Voice / USB Audio | eSIM & Other Capabilities |
| --- | --- | --- | --- | --- | --- |
| EC20 | EC20 regional variants | 4G | Verified | Verified | eSIM, locator LED, and MMS verified |
| EC25 / EC21 / EG25 / EG21 / EG9x | EC25, EC21, EG25, EG21, EG91, EG95 | 4G | Datasheet | Datasheet | eSIM and MMS per datasheet; EC25 locator LED per datasheet |
| EM05 | EM05 (M.2) | 4G | Unverified | Unverified | eSIM and MMS per datasheet |
| EG06 / EM12 / EM20 | EG06, EM06, EM12, EG12, EM120R, EM160R, EM20, EG20 | 4G LTE-A | Firmware & QMAP dependent | Unverified | eSIM per datasheet |
| RM500Q / RM520N | RM500Q / RM502Q / RM505Q / RM510Q / RG500Q / RG502Q; RM520N / RM521F / RM530N / RG520N / RG530F | 5G | Firmware & QMAP dependent | Unverified | eSIM per datasheet |
| EC200 / EC600 / EG800 | Non-Qualcomm (AT-only) | 4G Cat 1 | Not supported | Unverified | eSIM firmware-dependent; no locator LED or MMS |

### Other Vendors (Generic Experimental)

| Vendor & Models | Control Plane | Host-Side VoLTE | eSIM Management | Notes |
| --- | --- | --- | --- | --- |
| Sierra Wireless EM7430 / EM7455 / EM7565 / EM9191 | USB MBIM / QMI | Not supported on MBIM; unverified on QMI | Supported | Some pulled cards require FCC unlock first |
| SIMCom SIM7600G-H / SIM8200 | QMI / AT | Generic experimental on QMI | Supported | No standard USB audio |
| Dell / Foxconn DW5821e / DW5930e; Fibocom L850-GL / FM150 / FM350-GL; Telit LN920 | USB / PCIe MHI MBIM | Not supported | Supported | VoWiFi does not disable cellular radio; some pulled cards require FCC unlock |
| SIMCom A7670, AirM2M Air780E, etc. | AT-only + host NIC | Not supported | Firmware-dependent | Standard 3GPP AT and host network interface binding only |

## USB Smart Card Readers

Common USB CCID and PC/SC smart card readers work plug-and-play on both platforms. On Linux, standard CCID readers are accessed directly via `/dev/bus/usb/` with no extra driver required, supporting multi-slot readers and automatic hang resets, while other readers fall back to PC/SC automatically (the Docker image bundles `pcsc-lite` and `libccid`; on bare metal, install `pcscd` and `libccid` on the host). On Windows, nSIM accesses readers directly through native Windows PC/SC (`WinSCard`) with PnP hot-plug monitoring and no extra daemon. See [Manage SIMs with a USB Card Reader](/en/guides/devices/card-reader/).

The optional host autosuspend rule matches standard CCID interfaces. Check vendor-specific classes separately. The [external profile catalog](/en/guides/devices/terminal-identity/) defines protocol identities only. A listed phone model does not imply you can connect that phone to nSIM.

## Host and CPU Architecture

| Requirement | Details |
| --- | --- |
| Operating system | Linux (kernel 5.10+ recommended; USB port reconnect recovery requires kernel 6.0+ and writable `/sys`); Windows 10 / 11 or Windows Server (native pure-Go binary; see [Install on Windows](/en/guides/deploy/install-windows/)). On macOS, nSIM can run via OrbStack 2.2.3+ — see [Try nSIM on macOS](/en/guides/deploy/try-on-mac/). |
| Memory | 512 MiB or more available RAM recommended; not recommended on hosts with 256 MiB or less. |
| Storage | `data/` must reside on a local POSIX file system (ext4, xfs, btrfs, etc.) on Linux or a local NTFS volume with persistent ACLs on Windows (FAT32, exFAT, NFS, and SMB are not supported). Reserve at least 1 GiB of free space. |
| Connection & power | USB or PCIe MHI; use an externally powered USB hub when running multiple USB modems. |
| System drivers & APIs | Linux: `option` / `cdc_acm` (AT serial), `qmi_wwan` or `cdc_mbim` / MHI (control port & network interface), `snd_usb_audio` (native voice audio). Windows: native `WinSCard` (card readers), WWAN / MBN and COM serial ports (modems), WASAPI (modem native voice audio). |
| Ports & bare-metal deps | Web UI defaults to TCP 7575 (Windows first-run bootstrap binds `127.0.0.1:7575`). Bare-metal Linux QMI recommends `qmi-proxy` from `libqmi` (bundled in Docker) — see [Install qmi-proxy](/en/guides/deploy/install-binary/#install-qmi-proxy). Windows has zero external runtime dependencies. |

### Linux CPU Architecture Tiers

| Tier | Architectures | Known Limitations |
| --- | --- | --- |
| Recommended (Tier-1) | `amd64` (x86_64), `arm64` (aarch64) | Full feature set and multi-arch container images |
| Community experimental (Tier-2) | `armv7`, `armv6`, `386` | No Feishu notification channel on 32-bit platforms; in-memory recent diagnostic log buffer capped at 16 MiB |
| Community experimental (Tier-2) | `riscv64` | Not verified with physical modems |
| Community experimental (Tier-2) | `ppc64le` | Modem USB audio native calls unavailable; VoWiFi calls unaffected |
| Community experimental (Tier-2) | `loong64` | Standalone binary only (no container image); not verified on physical hardware |

Big-endian architectures as well as `mips`, `mipsle`, `mips64`, and `s390x` are not supported.

### Windows CPU Architecture Support

| Architectures | Details & Known Limitations |
| --- | --- |
| `windows/amd64`, `windows/arm64` | Pure-Go static executable with native system tray, Windows Service, WinSCard readers, WWAN / AT modems, WASAPI audio bridge, external `sing-box` and `evs-codec` binaries, and in-app auto-updates; Linux host-side VoLTE and `sysfs` / `usbfs` USB resets remain Linux-only |
| `windows/386` | Same Windows feature set; 32-bit build omits the Feishu notification channel and caps the in-memory recent diagnostic log buffer at 16 MiB |
