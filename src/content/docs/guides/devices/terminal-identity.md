---
title: 设置对外终端身份
description: 选择默认机型，给单台模组或读卡器指定机型或备用 IMEI，并确认重连后的身份。
sidebar:
  order: 10
---

想让几台设备共用同款机型，改一次全局默认即可。只有某台需要不同的身份时，单独设置那台模组或读卡器。

## 选择默认机型

:::caution
如果当前显示自定义机型，保存内置机型会清空配置中的 `manufacturer`、`model`、`android_version` 和 `build`。想保留这组值，先备份[配置文件](/reference/config-file/)。
:::

打开「设置 › 设备接管 › 默认对外机型」，按品牌、机型、型号代码或 TAC 搜索并选择。默认是 iPhone 18 Pro Max。34 款内置机型中有 8 款 Apple iPhone、18 款 Samsung Galaxy 和 8 款 Google Pixel。

修改「默认对外机型」后，未单独指定机型的设备在建立新连接时立即生效，**不会中断正在运行的通话或注册**。如果有继承全局默认机型的 VoWiFi 或主机侧 VoLTE 会话正在运行，「设置」行副标题与保存提示会显示需要重连切换的活跃会话数。

建立 IMS 会话时，nSIM 按生效机型自动选用 SIP User-Agent。Apple 使用 iOS 格式，Google Pixel 和 Samsung Galaxy 各有自己的规则，不需要手填。单个运营商的 Apple 标识还不能单独透传。使用实验性[运营商 eSIM 转移 (ODSA)](/guides/devices/esim-transfer/) 时，若当前生效机型为 Apple / iOS，ODSA 会仅在自身协议内默认改用标准 Android 旗舰机型，不影响 VoWiFi、VoLTE 与 eSIM 下载 TAC（仍可在 ODSA 弹窗内按次覆盖）；修改全局或单设备对外机型也会自动清除受影响卡的 ODSA 缓存会话令牌。

## 只改一台设备

如果设备已同时指定机型和备用 IMEI，请先记下两项设置。界面每次只能保留一种覆盖方式，需要同时指定时用配置文件或 API。

在设备详情中，模组打开「模组」页签，读卡器打开「读卡器」页签。进入「对外终端身份」，按需要选择「身份来源模式」。

| 想达到的效果 | 选项 |
| --- | --- |
| 取消本机覆盖，以后随全局一起变 | 「跟随全局默认机型」 |
| 固定用某款机型，其他设备不变 | 「指定内置机型」，选定机型后保存 |
| 使用自有备用值 | 「手动填写 15 位备用 IMEI」。界面只显示 IMEI 输入框，保存后机型跟随全局默认 |

如果想在填写备用 IMEI 的同时固定这台设备的机型，请在 `config.yaml` 的[模组](/reference/config-file/#devices)或[读卡器](/reference/config-file/#readers)条目中一并填写 `terminal_profile`。通过 API 设置时，选择 `custom_imei` 模式，同时提交 `configured_imei` 和 `terminal_profile`。

请只用自己设备的备用 IMEI。在界面输入时可以带空格或连字符，配置文件和 API 须填不带分隔符的 15 位纯数字。号码必须通过 Luhn 校验。全零和 16 位 IMEISV 都不能用。没有自填时，nSIM 根据机型的 TAC（型号分配码）和当前卡的身份稳定生成，换卡后可能不同。

## 核对生效结果

回到「当前对外身份」，核对「当前生效机型」「身份来源」和「生效对外 IMEI」。这些值用于 nSIM 管理的 VoWiFi、主机侧 VoLTE 和相关业务。模组固件原生 VoLTE 使用模组硬件 IMEI，不受此设置控制。更改对外身份不会改写硬件 IMEI，也不会改变[本地设备归属](/concepts/devices-and-cards/)。分享截图前遮住号码。

正在运行的会话会沿用建立时的身份。**重连会中断通话**，可以等自然重连，或等通话结束再重新建立会话。

如果身份不可用，先看卡是否读出，再检查备用值和机型。自定义机型缺少可用 TAC 时，可以选择有 TAC 的内置机型或填写合法的自有备用值。配置无效时，nSIM 不会改用硬件 IMEI 顶替。
