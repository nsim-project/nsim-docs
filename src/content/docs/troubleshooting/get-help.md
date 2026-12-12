---
title: 求助前收集信息
description: 求助或反馈问题前如何导出已脱敏诊断包、采集不含隐私信息的硬件报告、描述现象，以及绝不要公开的文件。
sidebar:
  order: 9
---

按下面准备好材料再提 Issue 或去交流群求助，别人不用反复追问就能定位原因。

## 优先导出诊断包

绝大多数运行期问题（VoWiFi、VoLTE、通话、短信、代理、设备自愈）直接导出一份已脱敏诊断包即可，不需要手工翻日志和逐行打码：

1. 打开「设置 › 诊断与反馈」（或在「诊断」页点「诊断包」）。
2. 选择覆盖故障时刻的「时间范围」和涉及的「设备」，「导出方式」选「GitHub 加密包」。
3. 在「问题描述」里简短写清现象，点「生成并下载诊断包」。
4. 生成后，点「复制安全摘要」，再点「在 GitHub 创建 Issue」，把摘要贴进正文并附上刚下载的诊断包。

:::note[发 GitHub Issue 还是发 Telegram 群？]
「GitHub 加密包」只能由开发者解密，发到 Telegram 交流群里群友是解不开的。提 GitHub Issue 时附加密诊断包；去 Telegram 群求助时，直接贴「复制安全摘要」的内容和打码截图即可。
:::

详细说明以及如何用「一次性核对私钥」自查加密包内容，见[导出诊断包与保存现场](/guides/system/diagnostics-bundle/)。

## 按问题类型补充的材料

| 问题 | 除诊断包外补充 |
| --- | --- |
| 新模组兼容、驱动识别或 USB 不出现 | 运行不含隐私信息的硬件探测命令 `nsim probe --active --json`（Docker 用 `docker exec nsim /app/nsim probe --active --json`，仅输出型号与驱动，不含号码和卡号），附上输出 JSON，见[用 `nsim probe` 探测硬件](/reference/supported-modems/#用-nsim-probe-探测硬件) |
| 界面异常、手机显示错位 | 到「设置 › 开发者选项」打开开发者选项，在出问题的设备上打开「诊断 › 前端记录」点「导出为文件」，并附上手机型号、系统版本、打开方式和输入法 |
| 打不开界面、启动失败 | `docker compose logs --tail 200`（二进制部署用 `journalctl -u nsim -n 200`）的输出，以及 `curl -i http://127.0.0.1:7575/ready` 的返回 |
| 复现时没报错但行为异常 | 先在「诊断 › 更多 › 现场记录」点「立即保存现场」，再导出覆盖该时刻的诊断包 |

## 写清现象

附上「设置 › 关于」里的版本号、发生时间和已脱敏的错误类别。启动问题还可注明就绪检查是在启动、维护还是正常阶段。

提交反馈时尽量写清以下几项：

- 「设置 › 关于」里的「版本」一行（「安全摘要」里已自动附带）。
- 你做了什么操作、期望什么结果、实际发生了什么，界面的提示文字尽量照抄原文。
- 涉及哪台设备（写界面里的设备 ID，不要写 `wwan0` 这类会变化的网卡名）。
- 大致发生时间，以及能否稳定复现。
- SIM 卡的归属国家、运营商，以及当前是否处于漫游状态。

## 不要公开这些文件

:::danger
切勿把下面任何一种文件发到 GitHub、交流群或其他公开场合：

- **备份包与原始 `config.yaml`**：会泄露全部短信与通话隐私、登录密码、主密钥和各类服务凭据。
- **「现场记录」里直接下载的 `.log` 文件**：属于本机原文日志，未经脱敏。
- **诊断包的「一次性核对私钥」**：仅用于你本机验包，不要随诊断包一起上传。
- **更新状态文件、回退快照与数据库副本**。它们可能包含部署信息和业务数据。
:::

反馈日志请优先使用自动脱敏的诊断包。如果必须手动截图或复制日志，截图前先到「设置 › 外观」打开「隐藏号码与卡号」。复制文字前请自行抹去号码、终端身份预览、网络快照、短信原文与译文、卡号标识（IMSI / ICCID / EID / IMEI）、公网 IP 以及 API Key 与各类密钥。

## 求助渠道

- 问题报告与模组兼容反馈（推荐）：在「设置 › 诊断与反馈」生成诊断包后点「在 GitHub 创建 Issue」，或直接前往 [GitHub Issues](https://github.com/nsim-project/nsim-release/issues/new/choose)。
- 安全漏洞私密报告：通过 [GitHub Private Vulnerability Reporting](https://github.com/nsim-project/nsim-release/security/advisories/new) 提交，不要在公开 Issue 中披露细节。
- 下载发布物与文档源码：[nsim-release](https://github.com/nsim-project/nsim-release) · [nsim-docs](https://github.com/nsim-project/nsim-docs)。
- 用户交流群与公告频道：Telegram 交流群 [t.me/nSIMGroup](https://t.me/nSIMGroup)、公告频道 [t.me/nSIMcc](https://t.me/nSIMcc)（管理界面的「设置 › 关于」也提供入口）。
