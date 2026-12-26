---
title: 在 macOS 上安装与运行
description: 在 macOS 13 及以上运行原生 nSIM 程序（实验性），或按需借 OrbStack 的 Linux 环境运行。
sidebar:
  order: 4
---

nSIM 现已提供原生 macOS 程序（实验性，支持 Apple Silicon 与 Intel，要求 macOS 13 及以上），免 root 直接使用 USB 读卡器与受支持蜂窝模组。如果需要 Linux 内核驱动或完整的 Linux 容器环境，仍可选用下方的 OrbStack 备选方案。

## 原生 macOS 版（实验性）

:::caution
Apple Silicon（`darwin/arm64`）和 Intel（`darwin/amd64`）均有原生程序。模组长时间运行和 CoreAudio USB 声卡通话仍在实测，尤其是 Intel Mac。

用 USB QMI 接管已识别的移远高通模组时，如果 AT 通道可用，nSIM 会尝试写入「开机即飞行」并关闭模组内置 IMS/VoLTE（写入成功后需重启模组才能生效，停止接管不会还原）。境外卡请先按[防止漫游产生费用](/guides/devices/prevent-roaming-charges/)核对插卡顺序。
:::

### 准备专用目录并校验程序

请为 nSIM 单独创建一个专用目录（例如 `~/nsim`），**不要直接在家目录或下载目录中启动**，以免日后清理或迁移时与个人文件混在一起。

从 [GitHub Releases](https://github.com/nsim-project/nsim-release/releases) 下载与芯片匹配的程序（Apple Silicon 选 `nsim_v<版本>_darwin_arm64`，Intel 选 `nsim_v<版本>_darwin_amd64`）与同版 `SHA256SUMS` 放在同一目录，核对校验和后再复制到专用目录：

```bash
shasum -a 256 -c --ignore-missing SHA256SUMS
```

确认对应的文件名后显示 `OK` 再安装。下面以 Apple Silicon 为例，请按实际版本和芯片修改文件名。若目录里已有 nSIM，先按[升级指南](/guides/deploy/upgrade/)备份，不要直接覆盖。

```bash
bin='nsim_v<版本>_darwin_arm64'
mkdir -p ~/nsim &&
install -m 0755 "$bin" ~/nsim/nsim
```

如需同时支持两种芯片的 Universal `nSIM.app` 和 `.dmg`，可参考源码仓的 `deploy/macos/README.md` 与 `package-app-dmg.sh` 自行组装。

### 启动、数据目录与菜单栏

在专用目录中启动 nSIM：

```bash
cd ~/nsim
./nsim
```

- **首次运行自举**：若目录下尚无配置、数据库与主密钥，nSIM 会自动生成仅监听本机的最小配置（`127.0.0.1:6746`）并可直接在浏览器打开 `http://127.0.0.1:6746` 完成首次使用引导。`127.0.0.1` 属于安全环境，本机可直接进行网页通话。
- **数据目录规则**：显式传入 `-c` 时沿用调用方工作目录；独立程序在非根目录且已有 `config/config.yaml` 或当前目录可写时，配置、数据库与日志都保存在该目录（例如 `~/nsim`）；若从 `.app` 应用包、系统启动路径 `/` 或只读目录启动，数据默认保存在 `~/Library/Application Support/nSIM`（须为本地 APFS / POSIX 分区）。
- **顶部菜单栏**：桌面运行时顶部菜单栏提供「打开 Web UI」「开机自启」「自动更新」「检查更新」「打开数据目录」「打开日志目录」「退出 nSIM」。**退出会中断正在进行的通话和代理连接，请等空闲后再点「退出 nSIM」。** 无界面或后台终端运行可加 `-no-tray` 或 `-console`。

开启「开机自启」前，先点「打开数据目录」核对位置。独立程序默认的 LaunchAgent 从 `/` 启动，下次登录可能改用 `~/Library/Application Support/nSIM`。若原来从 `~/nsim` 启动，先备份并在空闲时退出程序，确认目标目录没有其他数据后，将 `config` 和整个 `data` 一起移过去。也可在自定义 LaunchAgent 中指定原工作目录。`-c` 只指定配置文件，不能单独改变数据库位置。

### 硬件能力、休眠与更新说明

- **读卡器与模组**：USB 读卡器直连系统原生 PC/SC（不支持卡死自动 USB 复位）；受支持蜂窝模组免 root 经用户态 USB（IOKit，`auto` 或 `userspace`）接入；模组原生语音使用 CoreAudio 访问 USB 声卡，首次通话需在「系统设置 › 隐私与安全性 › 麦克风」允许 nSIM 使用麦克风。
- **外置组件**：`sing-box` 代理内核与 `evs-codec`（v0.2.3 起）均支持在 macOS 双架构自动下载。
- **休眠唤醒**：Mac 从完整休眠唤醒后，nSIM 会立即扫描到期的保号等定时自动化任务（忽略暗唤醒）；但合盖或休眠期间通话、VoWiFi、VoLTE 与代理仍会中断，需要持续在线请让 Mac 保持唤醒。
- **应用内更新**：运行在 `.app` 应用包内时自动关闭原地更新以保护应用签名与系统麦克风授权，仅可验签检查新版本并按[手动升级](/guides/deploy/upgrade/#手动升级)从新版 `.dmg` 替换整个应用（`macos_app_bundle`）；独立程序通过目录与文件权限检查后支持验签应用内更新（由 LaunchAgent 托管时支持空闲自动安装，普通终端启动仅支持网页手动安装）。

## 用 OrbStack 运行 Linux 环境

如果希望在 Mac 上使用 Linux 内核驱动或 Linux Docker 环境，可以借 [OrbStack](https://orbstack.dev) 把 USB 模组透传进它的 Linux 环境运行 nSIM。

### 开始之前

- 已安装并启动 OrbStack 2.2.3 或更新版本（高通模组的 USB 透传从这一版开始可用）。
- 模组已经通过 USB 接到 Mac。

其他 Mac Docker 方案尚未验证蜂窝模组。OrbStack Docker 的 `/sys` 默认只读，已绑定内核驱动时可能影响 QMI 联网、代理和主机侧 VoLTE，也不能在应用内更新或回退。在 OrbStack Linux 虚拟机中直接用 systemd 托管二进制文件可自动更新，并避开容器的只读限制。详见[平台对照](/reference/platform-support/)。

Mac 睡眠或合盖可能暂停虚拟机，打断 USB 透传、通话和代理。需要保持在线时请让 Mac 保持唤醒。

### 把模组透传进 OrbStack

1. 在 Mac 终端里列出 USB 设备：

   ```bash
   orb usb list
   ```

   找到你的模组（例如厂商 ID 为 `2c7c` 移远、`05c6` 高通，或其他模组/读卡器厂商），记下第一列的设备 ID。
2. 把下面的值换成第一列的设备 ID。透传会让 Mac 上占用它的程序失去连接，确认设备空闲后再执行。

   ```bash
   usb_id='请替换为设备 ID'
   orb usb attach "$usb_id"
   ```

   再次运行 `orb usb list`，对应那一行显示 `attached` 即表示透传成功。

### 准备文件并启动

下面的命令直接在 **Mac 终端**中执行即可，不需要切进 OrbStack 的 Linux 终端，也无需执行 Linux 安装页里的 `ModemManager` 步骤（macOS 没有这项服务）。目录建议建在你的个人目录下（例如 `~/nsim-orbstack`），避免建在 `/opt/nsim` 触发权限问题；OrbStack 会自动将该目录映射进容器并保留文件权限。

1. 在 Mac 终端创建目录：

   ```bash
   mkdir -p ~/nsim-orbstack/config ~/nsim-orbstack/data ~/nsim-orbstack/logs
   cd ~/nsim-orbstack
   ```

2. 参考[用 Docker 安装](/guides/deploy/install-docker/)的内容，创建 `docker-compose.yml` 和 `config/config.yaml`，并执行 `chmod 600 config/config.yaml`。
3. **多台模组时，自动恢复会按设备数量判断，可能连其他型号的正常模组也一起断开再透传，中断通话和联网。** 能接受短暂中断时，再在 `docker-compose.yml` 的 `volumes` 下增加这一行。

   ```yaml
         - /opt/orbstack-guest:/opt/orbstack-guest:ro
   ```

   模组重启后，OrbStack 有时仍显示设备已透传，但 Linux 里已经看不到这台设备。挂载该只读目录后，nSIM 会自动执行断开并重新透传来自愈。这一行仅用于 OrbStack，Linux 主机不要加。
4. 启动容器：

   ```bash
   docker compose up -d
   ```

等待 10–30 秒后，在 Mac 浏览器打开 `http://127.0.0.1:6746` 进入首次使用引导。OrbStack 会自动把端口映射到 Mac 本机，不需要额外设置。

OrbStack 下模组原生通话所需的 USB 声卡透传尚未验证（VoWiFi 通话不依赖这块声卡）。请勿在 OrbStack 内手动停用集线器端口或复位 USB，否则设备可能消失，需重新透传或拔插。使用 Docker 部署时按[更换镜像](/guides/deploy/upgrade/#手动升级)更新。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [从插上模组到收发第一条短信](/start/first-sms/)
- [用 USB 读卡器管理卡](/guides/devices/card-reader/)
