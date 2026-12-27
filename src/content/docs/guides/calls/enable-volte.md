---
title: 开启 VoLTE
description: 让在当地有 4G 信号的 SIM 卡经蜂窝网络拨打高清电话和收发短信。
sidebar:
  order: 2
---

当 SIM 卡在当地能收到所属运营商的 4G 信号时，可以开启 VoLTE，直接经蜂窝网络打高清电话和收发短信。它与 VoWiFi 的区别见[三种通话方式](/concepts/call-types/)。

## 开始之前

- 主机侧 VoLTE 需要支持 QMAP 多路数据的兼容高通 QMI 模组：Linux 原生内核驱动为已验证主力路径；无内核驱动的 Linux 容器、绑定 WinUSB 后的 Windows 与原生 macOS 也可经用户态 USB QMI 路径使用（实验性）。读卡器、Windows 传统 COM + WWAN、MBIM 和纯 AT 模组均不支持。Linux Docker 下已绑定内核驱动时，默认只读的 `/sys` 仍会阻止配置 QMAP，建议[直接在 Linux 上运行](/reference/platform-support/)。Apple Silicon 搭配移远 EC20 已实测主机侧 VoLTE 注册，其他 Mac 和模组组合仍需验证。
- 当地有该运营商（或其漫游伙伴）的 4G 信号，且这张卡已开通 VoLTE。卡在漫游时能否使用 VoLTE 取决于归属运营商策略。

:::caution
关闭「飞行模式」会立即停止 VoWiFi，可能打断通话，并恢复已保存的「移动数据」设置。若只想通话，请先确认「移动数据」已关。
境外卡在当地驻网还可能产生[漫游费用](/guides/devices/prevent-roaming-charges/)。
:::

## 开启步骤

1. 在「设备」页选中这台模组，打开「状态」页签。
2. 在「卡」分组里确认「VoLTE」开关已打开（新卡默认开启）。
3. 关闭「飞行模式」，模组随即开始搜网并注册 VoLTE。
4. 等待「VoLTE 通话就绪」五段状态（「SIM」「蜂窝」「承载」「注册」「语音」）全部变绿。

VoLTE 不要求开启[移动数据](/guides/devices/card-data/)。注册成功后，分别核对「语音」和「短信」是否「可用」。试拨可能计费，确认资费后再[用浏览器打电话](/guides/calls/call-in-browser/)。

主机侧 VoLTE 还需要建立 IMS 会话。更改[对外终端身份](/guides/devices/terminal-identity/)后，正在运行的会话等下次重连才会采用新值。

开关设置按卡保存，换到别的设备时会自动跟随这张卡。如果卡在某一段不动，见[VoLTE 开不了](/troubleshooting/calls/#volte-开不了)。
