---
title: 在 Mac 上试用
description: 模组插在 Mac 上时，借 OrbStack 的 Linux 环境用 Docker 运行 nSIM。
sidebar:
  order: 4
---

nSIM 原生支持 Linux 与 Windows，暂不提供 macOS 原生程序。如果模组插在 Mac 上，可以借 [OrbStack](https://orbstack.dev) 把 USB 模组透传进它的 Linux 环境，再直接用 Docker Compose 运行 nSIM。

## 开始之前

- 已安装并启动 OrbStack 2.2.3 或更新版本（高通模组的 USB 透传从这一版开始可用）。
- 模组已经通过 USB 接到 Mac。

其他 Mac Docker 方案尚未验证蜂窝模组。OrbStack Docker 的 `/sys` 默认只读，可能影响 QMI 联网、代理和主机侧 VoLTE，也不能在应用内更新或回退。在 OrbStack Linux 虚拟机中直接用 systemd 托管二进制文件可自动更新，并避开容器的只读限制。详见[平台对照](/reference/platform-support/)。

Mac 睡眠或合盖可能暂停虚拟机，打断 USB 透传、通话和代理。需要保持在线时请让 Mac 保持唤醒。

## 把模组透传进 OrbStack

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

## 准备文件并启动

下面的命令直接在 **Mac 终端**中执行即可，不需要切进 OrbStack 的 Linux 终端，也无需执行 Linux 安装页里的 `ModemManager` 步骤（macOS 没有这项服务）。目录建议建在你的个人目录下（例如 `~/nsim`），避免建在 `/opt/nsim` 触发权限问题；OrbStack 会自动将该目录映射进容器并保留文件权限。

1. 在 Mac 终端创建目录：

   ```bash
   mkdir -p ~/nsim/config ~/nsim/data ~/nsim/logs
   cd ~/nsim
   ```

2. 参考[用 Docker 安装](/guides/deploy/install-docker/)的内容，在 `~/nsim` 下创建 `docker-compose.yml` 和 `config/config.yaml`，并执行 `chmod 600 config/config.yaml`。
3. **多台模组时，自动恢复会按设备数量判断，可能连其他型号的正常模组也一起断开再透传，中断通话和联网。** 能接受短暂中断时，再在 `docker-compose.yml` 的 `volumes` 下增加这一行。

   ```yaml
         - /opt/orbstack-guest:/opt/orbstack-guest:ro
   ```

   模组重启后，OrbStack 有时仍显示设备已透传，但 Linux 里已经看不到这台设备。挂载该只读目录后，nSIM 会自动执行断开并重新透传来自愈。这一行仅用于 OrbStack，Linux 主机不要加。
4. 启动容器：

   ```bash
   docker compose up -d
   ```

## 打开管理界面

等待 10–30 秒后，在 Mac 浏览器打开 `http://127.0.0.1:6746` 进入首次使用引导。OrbStack 会自动把端口映射到 Mac 本机，不需要额外设置。

用 `127.0.0.1` 打开时，浏览器会把它视为安全环境，网页通话可以直接使用麦克风。

模组原生通话所需的 USB 声卡透传尚未验证。VoWiFi 通话不依赖这块声卡。请勿在 OrbStack 内手动停用集线器端口或复位 USB，否则设备可能消失，需重新透传或拔插。

USB 设备重新接入后，先在虚拟机里确认透传，再到设备页核对在位卡和当前会话。使用 Docker 部署时按[更换镜像](/guides/deploy/upgrade/#手动升级)更新。

## 接下来

- [完成首次使用引导](/guides/deploy/first-login/)
- [从插上模组到收发第一条短信](/start/first-sms/)
