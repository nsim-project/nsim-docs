---
title: Supported Modems and Hosts
description: Hardware buying guidance and capability comparison for USB card readers and cellular modems, hardware probing with nsim probe, and host and CPU architecture requirements.
sidebar:
  order: 2
---

Choose a reader or modem based on whether you need to register on a cellular network. Check [Platform Support and Limitations](/en/reference/platform-support/) for drivers and features.

- **For VoWiFi calls and SMS only**, prefer a USB reader. It has no cellular radio. Your plan may still charge for calls and SMS.
- **For mobile data, proxies or host-side VoLTE**, consider a Quectel EC20. Host-side VoLTE requires Linux and a compatible Qualcomm QMI modem and driver with QMAP support for multiple data channels.
- **M.2 MBIM modems from laptops** lack host-side VoLTE. Some require an FCC unlock first.

Once connected, check **Devices › Modem › Model Capabilities** in the UI or run `nsim probe` on the host for exact device capabilities.

## Support Tiers

| Tier | Meaning |
| --- | --- |
| Officially verified | Tested item by item on physical hardware and live carrier networks. |
| Community tested | Recorded from redacted `nsim probe` reports and live-network feedback submitted by users, noting working capabilities and caveats. |
| Generic experimental | Adapted from standard 3GPP AT, QMI, or MBIM specifications or datasheets; not yet individually verified on physical hardware. |

Inside **Model Capabilities**, each feature is labeled **Verified**, **Datasheet**, **Unverified**, or **Not supported**. Non-Quectel or unrecognized models automatically skip Quectel-specific features (such as the USB audio switch, locator LED, and modem MMS) and enable an option only when hardware support is detected.

## Hardware Comparison

Modem columns assume the listed Linux connection method. Native Windows needs an AT COM port for modem management and a uniquely matched WWAN adapter for data, IP rotation and per-SIM proxies.

| Hardware Class & Typical Models | Tier | eSIM Management | VoWiFi | Mobile Data / Inbound Proxy | VoLTE & Modem Voice |
| --- | --- | --- | --- | --- | --- |
| **USB smart card readers** (SCR Prime, standard USB CCID / PC/SC readers, multi-slot SIM banks) | Verified (VoWiFi) / Experimental (eSIM) | Experimental | Supported with carrier provisioning, no cellular radio | N/A | N/A |
| **Qualcomm QMI + QMAP modems** (Quectel EC20 / EC25 / EG25 / EM20 / RM500Q / RM520N, SIMCom SIM7600G-H / SIM8200, Sierra in QMI mode) | Verified (EC20) / Generic experimental (others) | Supported | Use in **Airplane Mode** | Supported | EC20 host-side VoLTE and native voice verified, others experimental |
| **Generic MBIM modems** (Sierra EM7430 / EM7455 / EM7565 / EM9191, Dell DW5821e / DW5930e, Fibocom L850-GL / FM350-GL, Telit LN920) | Generic experimental | Supported | Limited (**does not disable cellular radio**) | Supported | No host-side VoLTE; native voice unsupported or limited |
| **AT serial + network interface modems** (Quectel EC200 / EC600, SIMCom A7670, AirM2M Air780E, etc.) | Generic experimental | Firmware-dependent | Generic experimental | Limited (binds host NIC; no managed IP rotation) | No host-side VoLTE; native voice unverified |

Hard hardware limits to weigh before buying:

- Generic MBIM modems on Linux may register on cellular networks during VoWiFi use. Prefer a reader for overseas SIMs or check the [insertion order](/en/guides/devices/prevent-roaming-charges/) first.
- **Host-side VoLTE requires Linux with Qualcomm QMI + QMAP**: Windows, MBIM (USB or PCIe MHI), and AT-only modems do not support host-side VoLTE.
- **Video calls, RCS, real-time text, and EVS**: Implemented in nSIM's host-side protocol stack independent of modem voice hardware; all are currently experimental — see [Feature Maturity](/en/concepts/maturity/).

## Detecting Hardware with `nsim probe`

Use `nsim probe` to check driver bindings and hardware without a config file, server or database.

Active probing accesses control ports and stopping services using them may interrupt connections. Wait until idle. Choose a new output file to avoid overwriting an existing one.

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

The report is redacted. Review it before sharing and include only relevant model, driver and fault details.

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
| Operating system | Linux kernel 5.10+ recommended. Port recovery requires visible, writable USB port controls. Windows 10 / 11 or Server 2016 and later, with cellular data unconfirmed on Server. For macOS use [OrbStack 2.2.3 or later](/en/guides/deploy/try-on-mac/). |
| Memory | 512 MiB or more available RAM recommended; not recommended on hosts with 256 MiB or less. |
| Storage | `data/` must reside on a local POSIX file system (ext4, xfs, btrfs, etc.) on Linux or a local NTFS volume with persistent ACLs on Windows (FAT32, exFAT, NFS, and SMB are not supported). Reserve at least 1 GiB of free space. |
| Connection & power | USB or PCIe MHI; use an externally powered USB hub when running multiple USB modems. |
| System drivers & APIs | Linux: `option` / `cdc_acm` (AT serial), `qmi_wwan` or `cdc_mbim` / MHI (control port & network interface), `snd_usb_audio` (native voice audio). Windows: native `WinSCard` (card readers), WWAN / MBN and COM serial ports (modems), WASAPI (modem native voice audio). |
| Ports & bare-metal deps | Web UI defaults to TCP 6746 (Windows first-run bootstrap binds `127.0.0.1:6746`). Bare-metal Linux QMI recommends `qmi-proxy` from `libqmi` (bundled in Docker) — see [Install qmi-proxy](/en/guides/deploy/install-binary/#install-qmi-proxy). Windows has zero external runtime dependencies. |

### Linux CPU Architecture Tiers

Only `amd64`, `arm64` and `armv7` support automatic `evs-codec` downloads on Linux.

| Tier | Architectures | Known Limitations |
| --- | --- | --- |
| Recommended (Tier-1) | `amd64` (x86_64), `arm64` (aarch64) | Binaries and container images |
| Community experimental (Tier-2) | `armv7`, `armv6`, `386` | No Feishu notifications. Recent diagnostic log buffer capped at 16 MiB on these ARM builds and 32 MiB on `386` |
| Community experimental (Tier-2) | `riscv64` | Not verified with physical modems |
| Community experimental (Tier-2) | `ppc64le` | Native modem USB audio calls are experimental and unverified on hardware |
| Community experimental (Tier-2) | `loong64` | Standalone binary only (no container image); not verified on physical hardware |

Big-endian architectures as well as `mips`, `mipsle`, `mips64`, and `s390x` are not supported.

### Windows CPU Architecture Support

| Architectures | Details & Known Limitations |
| --- | --- |
| `windows/amd64`, `windows/arm64` | Pure-Go static executable with native system tray, Windows Service, WinSCard readers, WWAN / AT modems, WASAPI audio bridge, external `sing-box` and `evs-codec` binaries, and in-app auto-updates; Linux host-side VoLTE and `sysfs` / `usbfs` USB resets remain Linux-only |
| `windows/386` | No Feishu notifications. The recent diagnostic log buffer still holds 32 MiB |
