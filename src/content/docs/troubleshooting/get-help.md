---
title: 求助前收集信息
description: 求助或报告问题前怎么导出脱敏诊断包、采集零隐私硬件报告、描述现象，以及绝对不要发出的文件。
sidebar:
  order: 9
---

按这一页准备好材料再求助，别人不用来回追问就能判断问题出在哪。

## 优先导出诊断包

绝大多数运行期问题（VoWiFi、VoLTE、通话、短信、代理、设备自愈）直接导出一份诊断包即可，不需要手动拷日志和逐行抹号：

1. 打开「设置 › 诊断与反馈」（或在「诊断」页点「诊断包」）。
2. 选择覆盖故障时刻的「时间范围」和涉及的「设备」，「导出方式」选「GitHub 加密包」。
3. 在「问题描述」里简述现象，点「生成并下载诊断包」。
4. 生成后，点「复制安全摘要」，再点「在 GitHub 创建 Issue」，粘贴摘要并附上刚下载的诊断包。

详细步骤和如何用「一次性核对私钥」自查加密包内容，见[导出诊断包与保存现场](/guides/system/diagnostics-bundle/)。

## 按问题类型补充的材料

| 问题 | 除诊断包外补充 |
| --- | --- |
| 新模组兼容、驱动识别或 USB 不出现 | 运行零隐私探测命令 `nsim probe --active --json`（Docker 下 `docker exec nsim /app/nsim probe --active --json`），附上输出 JSON，见[用 `nsim probe` 探测硬件](/reference/supported-modems/#用-nsim-probe-探测硬件) |
| 界面异常、手机显示错位 | 启用开发者选项后，在出问题的设备上打开「诊断 › 前端记录」，点「导出为文件」。同时写上手机型号、系统版本、打开方式和输入法 |
| 打不开界面、启动失败 | `docker compose logs --tail 200`（或 `journalctl -u nsim -n 200`）的输出，以及 `curl -i http://127.0.0.1:7575/ready` 的返回 |
| 复现时没报错但行为异常 | 先在「诊断 › 更多 › 现场记录」点「立即保存现场」，再导出覆盖该时刻的诊断包 |

## 写清现象

提交反馈时写清下面几项：

- 在「设置 › 关于」里抄下「版本」一行（安全摘要里已自动包含）。
- 做了什么、期望看到什么、实际看到什么；界面上的提示原文照抄。
- 涉及哪台设备（用界面上的设备 ID，不要用 `wwan0` 这类会变的网卡名）。
- 什么时间发生的，能不能复现。
- 卡来自哪个国家、属于哪家运营商、在不在漫游。卡的行为因运营商、套餐和所在地而异。

## 不要公开这些文件

:::danger
不要发出下面任何一种文件：

- 备份包和原始 `config.yaml`：包含全部短信、通话记录、主密钥、登录凭据和身份验证器密钥，拿到它们等于拿到整个账号。
- 「现场记录」里直接下载的 `.log` 文件：本机原文，未经脱敏。
- 诊断包的「一次性核对私钥」：仅供你本机验包，不要和诊断包一起上传。
:::

如果手动截图或复制了「信令」「审计」或原始日志文本，截图前先打开「设置 › 外观」的「隐藏号码与卡号」，文字则逐行抹去手机号码、短信正文、IMSI、ICCID、EID、IMEI、公网 IP 地址、API Key 与各类密钥。

## 求助渠道

- 问题报告与兼容反馈（推荐）：在「设置 › 诊断与反馈」生成诊断包后点「在 GitHub 创建 Issue」，或直接前往 [GitHub Issues](https://github.com/nsim-project/nsim-release/issues/new/choose)。
- 安全漏洞私密报告：通过 [GitHub Private Vulnerability Reporting](https://github.com/nsim-project/nsim-release/security/advisories/new) 提交，不要在公开 Issue 中披露细节。
- 下载发布物与查看文档源码：[nsim-release](https://github.com/nsim-project/nsim-release) · [nsim-docs](https://github.com/nsim-project/nsim-docs)。
- 用户交流群与公告频道：Telegram 交流群 [t.me/nSIMGroup](https://t.me/nSIMGroup)、公告频道 [t.me/nSIMcc](https://t.me/nSIMcc)（管理界面的「设置 › 关于」也提供入口）。
