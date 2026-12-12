---
title: 求助前收集信息
description: 求助或反馈问题前如何导出已脱敏诊断包、采集不含隐私信息的硬件报告、描述现象，以及绝不要公开的文件。
sidebar:
  order: 9
---

先记下故障时间、操作和现象，保留一份能复现问题的本机记录。

## 优先导出诊断包

:::caution
原始日志、现场、前端记录和命令输出可能包含本地地址、设备标识、正文和凭据，先留在本机。不要公开原件或核对私钥。脱敏后的明文包也不要上传。
:::

1. 打开「设置 › 诊断与反馈」（或在「诊断」页点「诊断包」）。
2. 选择故障对应的「时间范围」和「设备」。缺少公钥时默认「本机明文核对」，即使手选「GitHub 加密包」也可能导出明文。
3. 在「问题描述」里简短写清现象，点「生成并下载诊断包」。
4. 点「复制安全摘要」，检查并遮住个人信息后再发帖。群内优先贴摘要和打码截图。

只有「生成结果」确认已加密，且外层 zip 内有 `bundle.zip.age`、没有明文日志时，才考虑在 Issue 中附包。提示输出明文、没有公钥或无法确认时，文件只留本机。对应密钥持有人和拿到本次核对私钥的人都能解密。

详细说明以及如何用「一次性核对私钥」自查加密包内容，见[导出诊断包与保存现场](/guides/system/diagnostics-bundle/)。

## 按问题类型补充的材料

| 问题 | 除诊断包外补充 |
| --- | --- |
| 新模组兼容、驱动识别或 USB 不出现 | 先用 `nsim probe --json`（Docker 用 `docker exec nsim /app/nsim probe --json`）被动探测，只贴核对过的型号和驱动。确需主动查询时先看[硬件探测](/reference/supported-modems/#用-nsim-probe-探测硬件) |
| 界面异常、手机显示错位 | 到「设置 › 开发者选项」打开开发者选项，在出问题的设备上打开「诊断 › 前端记录」点「导出为文件」，并附上手机型号、系统版本、打开方式和输入法 |
| 打不开界面、启动失败 | 本机查看 `docker compose logs --tail 200` 或 `journalctl -u nsim -n 200`，再查 `curl -i http://127.0.0.1:7575/ready`。只摘录脱敏错误和就绪状态 |
| 复现时没报错但行为异常 | 先在「诊断 › 更多 › 现场记录」点「立即保存现场」，再导出覆盖该时刻的诊断包 |

## 写清现象

提交反馈时尽量写清以下几项：

- 「设置 › 关于」里的「版本」一行（「安全摘要」里已自动附带）。
- 做了什么、预期结果、实际现象和去掉标识后的错误提示。
- 涉及的设备型号，用别名区分多台设备，隐去完整设备 ID。
- 大致发生时间，以及能否稳定复现。
- SIM 卡的归属国家、运营商，以及当前是否处于漫游状态。

## 不要公开这些文件

:::danger
切勿把下面任何一种文件发到 GitHub、交流群或其他公开场合：

- **备份包与原始 `config.yaml`**，可能包含登录配置、主密钥与通信记录。
- **「现场记录」里直接下载的 `.log` 文件**：属于本机原文日志，未经脱敏。
- **诊断包的「一次性核对私钥」**：仅用于你本机验包，不要随诊断包一起上传。
:::

手动截图前可在「设置 › 外观」打开「隐藏号码与卡号」。再逐项遮住号码、正文、设备和卡的标识、内外网地址、API Key 等凭据。

## 求助渠道

- 问题报告与模组兼容反馈（推荐）：在「设置 › 诊断与反馈」生成诊断包后点「在 GitHub 创建 Issue」，或直接前往 [GitHub Issues](https://github.com/nsim-project/nsim-release/issues/new/choose)。
- 安全漏洞私密报告：通过 [GitHub Private Vulnerability Reporting](https://github.com/nsim-project/nsim-release/security/advisories/new) 提交，不要在公开 Issue 中披露细节。
- 下载发布物与文档源码：[nsim-release](https://github.com/nsim-project/nsim-release) · [nsim-docs](https://github.com/nsim-project/nsim-docs)。
- 用户交流群与公告频道：Telegram 交流群 [t.me/nSIMGroup](https://t.me/nSIMGroup)、公告频道 [t.me/nSIMcc](https://t.me/nSIMcc)（管理界面的「设置 › 关于」也提供入口）。
