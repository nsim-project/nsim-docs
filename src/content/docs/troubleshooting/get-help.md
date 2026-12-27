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
2. 选择故障对应的「时间范围」和「设备」。「GitHub 加密包」上限 20 MiB，「本机明文核对」上限 50 MiB。缺少公钥时默认「本机明文核对」，即使手选「GitHub 加密包」也可能导出明文。
3. 在「问题描述」里简述现象，避开号码、地址和凭据，点「生成并下载诊断包」。

   只有本次确实生成「GitHub 加密包」，才显示「在 GitHub 创建 Issue」。明文包仅供本机核对，页面会提示「重新生成 GitHub 加密包」。切换选项不会加密已下载的文件。
4. 点「复制安全摘要」，粘贴到本机文本编辑器，检查描述和设备标识，核对 `Mode` 行是否有 `age X25519 encrypted`。
5. 打开外层 zip，确认 `triage-summary.json` 中的 `encrypted` 为 `true`，有 `bundle.zip.age` 且没有明文日志。检查外层可直接读取的摘要和 `README.txt`。若有不宜公开的内容，清空「问题描述」后重新生成并复核，或只贴修订稿。**无法确认加密或外层内容不宜公开时，不附包。** 对应密钥持有人和拿到本次核对私钥的人都能解密。

「在 GitHub 创建 Issue」会把应用内摘要编码进 URL 参数，打开时就发往 GitHub，修改剪贴板副本不会改变链接。需要删改时，跳过这个按钮，从 [GitHub Issues](https://github.com/nsim-project/nsim-release/issues/new/choose) 打开空白表单，手动粘贴修订稿。群内优先贴核对过的摘要和打码截图。

详细说明以及如何用「一次性核对私钥」自查加密包内容，见[导出诊断包与保存现场](/guides/system/diagnostics-bundle/)。

## 按问题类型补充的材料

| 问题 | 除诊断包外补充 |
| --- | --- |
| 新模组兼容、驱动识别或 USB 不出现 | 先用 `nsim probe --json`（Docker 用 `docker exec nsim /app/nsim probe --json`）被动探测，只贴核对过的型号和驱动。确需主动查询时先看[硬件探测](/reference/supported-modems/#用-nsim-probe-探测硬件) |
| 界面异常、手机显示错位 | 到「设置 › 开发者选项」打开开发者选项，在出问题的设备上打开「诊断 › 前端记录」点「导出为文件」。原件留在本机，只摘录去掉标识的错误信息，另写明手机型号、系统版本、打开方式和输入法 |
| 打不开界面、启动失败 | 本机查看 `docker compose logs --tail 200` 或 `journalctl -u nsim -n 200`，再查 `curl -i http://127.0.0.1:6746/ready`。只摘录脱敏错误和就绪状态 |
| 复现时没报错但行为异常 | 先在「诊断 › 现场记录」点「立即保存现场」，再导出覆盖该时刻的诊断包 |

## 写清现象

启动问题请注明检查就绪状态时处于启动、维护还是正常阶段。反馈时附上以下信息。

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
- **更新状态文件、回退快照与数据库副本**。它们可能包含部署信息和业务数据。
:::

优先用诊断包和核对过的摘要。手动截图前可在「设置 › 外观」打开「隐藏号码与卡号」。分享截图或日志摘录前，再逐项遮住号码、终端身份预览、网络快照、短信原文与译文、设备和卡的标识（IMSI / ICCID / EID / IMEI）、内外网地址、API Key 和各类密钥。

## 求助渠道

- 问题报告与模组兼容反馈请用 [GitHub Issues](https://github.com/nsim-project/nsim-release/issues/new/choose) 的空白表单，手动粘贴核对过的内容。只有应用内摘要可原样公开时，才用「在 GitHub 创建 Issue」预填，打开链接就会发送原摘要。
- 安全漏洞私密报告：通过 [GitHub Private Vulnerability Reporting](https://github.com/nsim-project/nsim-release/security/advisories/new) 提交，不要在公开 Issue 中披露细节。
- 下载发布物与文档源码：[nsim-release](https://github.com/nsim-project/nsim-release) · [nsim-docs](https://github.com/nsim-project/nsim-docs)。
- 用户交流群与公告频道：Telegram 交流群 [t.me/nSIMGroup](https://t.me/nSIMGroup)、公告频道 [t.me/nSIMcc](https://t.me/nSIMcc)（管理界面的「设置 › 关于」也提供入口）。
