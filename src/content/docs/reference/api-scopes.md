---
title: API 权限范围
description: API Key 各项权限范围对应的接口能力、仅限网页界面执行的操作，以及危险操作所需请求头。
sidebar:
  order: 8
---

API Key 能调用哪些接口，由创建时勾选的权限范围（scope）决定。创建与调用步骤见[用 API Key 调用接口](/guides/system/api-key/)。

`nsk_<id>.<secret>` 是 API Key，优先读取 `X-API-Key`，也支持 Bearer。`nss_<id>.<secret>` 是浏览器会话。两者同时出现时，不能借网页会话提升密钥权限。

## 权限范围

添加 API Key 时，「权限」按功能分组，默认勾选全部「读取」。除「读取」「写入」外，短信与语音另设计费权限，系统另设「管理软件更新」。界面可选 19 项细分权限，加上 `admin` 共 20 项。创建接口省略 `scopes` 或提交空数组也会得到默认读取组。

读取单台设备的对外身份可能返回备用和生效的 IMEI，分享日志与截图前请遮住这些号码。短信写入权限可调用外部 AI 服务翻译正文，可能产生费用。

| 「权限」分组 | scope | 「读取」能力 | 「写入」与其他权限 |
| --- | --- | --- | --- |
| 「设备」 | `device:read` / `device:write` | 设备列表、硬件、驻网状态、信号、网络详情、单设备对外身份、SIM PIN 状态与 Windows WinUSB 候选接口 | 修改单设备对外身份、名称与本机号码、重新扫描 USB、忽略与取消忽略硬件、停止接管模组、重新开始自愈、重新检测 SIM 卡、验证/修改/开关 SIM PIN 锁与 PUK 解锁、绑定 Windows WinUSB 驱动、控制定位灯、设置补充业务 |
| 「卡与 eSIM」 | `card:read` / `card:write` | SIM 卡、eSIM Profile、卡策略、eSIM 活体容量预检、ODSA 资格和进度 | 管理运营商订阅迁移、申请令牌，切换/下载/停用/删除 eSIM Profile、重置 eUICC、切换卡槽、修改卡策略/彩信/RCS/语音信箱与短信中心号码、管理读卡器 |
| 「网络（含换 IP）」 | `network:read` / `network:write` | 选网与 IMS 承载查看 | 换 IP、开关飞行模式、修改 IP 类型与移动数据网络、扫描与选网、发起 USSD、开关 VoLTE IMS 承载、Windows 漫游数据临时放行与撤销 |
| 「代理」 | `proxy:read` / `proxy:write` | 入站代理实例、流量、出站节点 | 启停代理实例、修改流量额度、管理上游节点与订阅、设置 VoWiFi 出口 |
| 「短信」 | `sms:read` / `sms:write` / `sms:send` | 消息、会话、译文和翻译设置 | `write` 可标已读、设免打扰与置顶、管理模板、拦截规则和黄页标记、翻译单条短信、修改翻译和推送偏好、下载彩信附件和清空最近删除。`send` 发送短信、彩信、RCS、群发和定时短信（可能计费） |
| 「语音」 | `voice:read` / `voice:write` / `voice:call` | 通话记录、录音、转写文字、已生成的 AI 通话摘要与按卡来电筛选规则 | `write`：录音与转写开关、VoWiFi / VoLTE 开关、通话记录标已读、管理按卡来电筛选规则、删录音与通话内容、管理可视化语音信箱与补充业务（手动生成 AI 通话摘要仅限网页登录会话，API Key 无权调用）。`call`：拨号、接听、挂断、会议、实时文字、控制主机侧 VoLTE 会话（可能计费） |
| 「自动化」 | `automation:read` / `automation:write` | 自动化列表、运行记录、模拟运行与合成短信离线回放诊断 | 新建、修改、删除自动化、回滚历史版本、手动触发运行、重置计时 |
| 「系统」 | `system:read` / `system:write` / `system:update` | 系统信息、全局终端机型、监控指标、OpenAPI 规范、审计日志、软件更新状态与事件流 | `write` 允许订阅浏览器推送、修改全局终端机型和所在地区、开关开发者选项。`update` 允许主动检查更新、修改更新策略、跳过版本、取消更新、安装与回退 |
| 完整管理权限（界面不提供勾选） | `admin` | 包含上方全部读取权限 | 包含上方全部写入、计费及软件更新权限，以及下方要求 `admin` 权限的管理接口 |

- 「写入」「发送短信（计费）」「拨打电话（计费）」和「管理软件更新」都包含同组的「读取」权限。除读取外，同组其他权限互不包含。接口列出多个范围时满足任一个即可，例如查询黄页可用 `sms:read` 或 `voice:read`。
- `admin` 隐含上述全部权限。网页登录会话始终持有 `admin`；为避免给日常脚本或 AI 工具授予无限制权限，网页「添加 API Key」界面不提供勾选 `admin`。如需创建带 `admin` 的 API Key，仅可通过 `POST /api/system/api-keys` 接口显式指定 `scopes: ["admin"]`（创建后在列表里显示为「全部权限」）。
- 列表里包含 `sms:send` 或 `voice:call` 的 Key 会标明「含计费」。其他写入也可能产生费用，例如外部翻译、下载彩信和发送信箱查询。
- 每个接口具体要求哪个 scope，可在「设置 › API 与监控 › API 文档」中查看。调用超出权限的接口时返回 `403`，响应中会标明缺少的 scope。能打开文档入口不代表有权下载机器可读的规范。

`sms:write` 允许把正文交给已配置的翻译服务，不能发短信。`sms:send` 也不包含 `sms:write`。请按脚本用途分别授权。

### 软件更新权限

只查看更新状态或订阅更新事件，用 `system:read` 即可。主动检查更新需要「系统」下的「管理软件更新」（`system:update`）。安装和回退会重启服务，回退还可能需要[恢复数据库快照](/guides/deploy/upgrade/#回退到升级前)。即使保留当前数据库，配置也可能因兼容性单独回退。

`system:update` 和 `system:write` 都包含 `system:read`，两者互不包含，可以同时勾选。例如只授予 `system:write` 不能安装更新，只授予 `system:update` 不能修改所在地区。

安装或回退接口返回 HTTP 202 只表示已受理，请继续查询状态或订阅更新事件。容器和未通过权限检查的安装目录不支持应用内安装。macOS 应用包还需满足[整包更新条件](/guides/deploy/upgrade/#macos-应用包更新)。

## 设备白名单与接口速查

创建 API Key 时，`device_ids` 最多填 256 个设备 ID。**省略或传空数组表示不限设备**，已有未设置白名单的 Key 也一样。非空时，REST 与 MCP 只能访问这些设备及其所属 SIM 卡，列表按权限过滤。访问范围外的目标或下表标注「整机」的接口会返回 `403`，即使已授予对应权限。

访问时会核对卡当前所在的设备。卡移到未授权设备后，原 Key 的查询和导出可能看不到该卡的记录。读取或删除通话内容、查看已生成的通话摘要（`GET /api/voice/calls/{call_id}/summary?record_id=…`，需 `voice:read`）、将通话记录标为已读时，同样会核对 API Key 的设备授权；手动生成 AI 通话摘要（`POST /api/voice/calls/{call_id}/summary`）仅限网页登录会话逐次确认，任何 API Key（含 `voice:write` 与 `admin`）均返回 `403`。管理按卡来电筛选规则（`/api/cards/{iccid}/call-screening/rules`）要求 `voice:read` 或 `voice:write`，且受限 Key 必须明确拥有该卡的当前归属授权（仅能查看旧设备历史话单不能管理该卡规则；管理员和不限设备的授权 Key 可凭原 ICCID 撤销离线规则）。受限 Key 不能订阅整机短信流 `/api/sms/events` 或通话流 `/api/voice/events`，也不能抓取监控指标或访问软件更新接口。

**不要自动重试 PIN 或 PUK。** PIN 输错次数过多需要 PUK，PUK 次数用尽会永久锁卡。以下请求中的 PIN 和 PUK 在日志和审计中自动脱敏。

| 请求 | 所需权限 | 用途 |
| --- | --- | --- |
| `GET /api/devices/{device_id}/sim/pin` | `device:read` | 锁定状态和可用的剩余次数 |
| `POST /api/devices/{device_id}/sim/pin/verify` | `device:write` | 验证 PIN 解锁 |
| `POST /api/devices/{device_id}/sim/pin/unblock` | `device:write` | 用 PUK 和新 PIN 解锁 |
| `POST /api/devices/{device_id}/sim/pin/lock` | `device:write` | 启用或停用 PIN 锁 |
| `POST /api/devices/{device_id}/sim/pin/change` | `device:write` | 修改 PIN |
| `GET /api/devices/winusb-candidates` | `device:read` | 整机，列出 WinUSB 候选接口 |
| `POST /api/devices/bind-winusb` | `device:write` | 整机，绑定并重扫，可带 `Idempotency-Key` |
| `GET /api/cards/{iccid}/call-screening/rules` | `voice:read` | 按卡查询来电筛选规则（`POST` 新增；修改与撤销需在路径追加 `/{id}`，使用 `voice:write`，并在 `PUT` 请求体或 `DELETE` 查询参数中携带最新 `revision`） |
| `GET /api/voice/calls/{call_id}/summary?record_id=…` | `voice:read` | 查看已生成的 AI 通话摘要（按设备授权校验；`POST` 生成摘要仅限网页登录会话，API Key 返回 `403`） |
| `POST /api/automation/scripts/{id}/diagnose` | `automation:read` | 合成短信离线回放诊断（受限 Key 按脚本快照核对设备归属） |
| `POST /api/devices/{device_id}/esim/actions/preflight` | `card:read` | eSIM 活体容量预检（不下载或启用 Profile） |
| `GET /api/sms/events` | `sms:read` | 整机，SSE 只通知短信有变化，不含号码、正文或验证码 |
| `GET /api/mcp/skills/nsim-control.zip` | 网页会话或任一业务读取权限 | 下载 MCP 使用说明和权限参考 |
| `GET /llms.txt` | 无需登录 | 站点根路径下的静态接口导航 |

### SSE 断线重连

设备概览、日志、RCS、短信、软件更新、语音、VoWiFi 信令和转写这 8 条事件流支持有限回放。重连时，把同一条流最后处理的完整事件 ID 原样放入 `Last-Event-ID` 请求头。收到 `resync` 时重新查询当前状态。短信事件只提示有变化，正文要另查短信列表。

## 需要 admin 权限的操作

下表中的管理接口需要 `admin` 权限。**查询当前账号、管理登录会话、解锁登录失败、绑定或解绑身份验证器（含恢复码），以及手动生成 AI 通话摘要（`POST /api/voice/calls/{call_id}/summary`，需传 `record_id` 与双请求头）**均仅限网页登录会话，即使 API Key 持有 `admin` 或 `voice:write` 权限也会返回 `403`。

| 类别 | 操作 |
| --- | --- |
| 账号与密钥 | 修改登录密码；查询当前账号、管理登录会话、解锁登录失败、绑定或解绑身份验证器（仅限网页登录会话）；添加、查看、吊销 API Key |
| 通知与访问地址 | 增删改通知渠道、发送测试通知、修改短信转发规则、配置通知渠道验证码、修改「访问地址」 |
| 底层硬件控制 | 发送 AT 命令、切换控制面、重启模组、修改模组底层配置（含「模组配置检查」写入与 USB 网络模式）、接管新模组 |
| 日志与诊断 | 查看实时与历史运行日志、开关调试域、开关原始信令抓取、修改运营商参数覆盖、保存与下载现场记录、预览与导出诊断包。现场和诊断包共五项均可由不限设备且具备 `admin` 权限 的 Key 调用 |
| 备份与数据 | 导出备份、上传与恢复备份、配置定时备份、修改数据保留期限、整理数据库 |
| 下载与组件 | 修改 GitHub 下载加速、安装或删除代理内核、启用/停用/删除 EVS 语音组件 |
| AI 服务 | 配置与测试通话转文字、字幕翻译的外部服务与密钥 |
| Linphone 与 E911 | 启停与配置 SIP 网关、测试推送唤醒、轮换配置令牌；启用 E911 紧急地址登记 |

## 选权限的建议

按脚本实际用途勾选最小权限即可：

| 常见场景 | 建议勾选 |
| --- | --- |
| 设备状态 / 查询短信 | 分别只授予 `device:read` / `sms:read` |
| 定时换 IP 脚本 | 「网络（含换 IP）」的「写入」 |
| 直接发信 / 立即运行已保存的自动化 | 分别为 `sms:send` / `automation:write` |
| Prometheus 抓取监控指标 | 不限设备，仅勾选「系统」的「读取」 |

## 危险操作

标有 `x-nsim-danger` 的操作需要同时提供以下请求头。先确认计费、断线、数据删除或覆盖的影响，只有新的操作才生成新键。

| 请求头 | 填什么 | 缺失或错误时 |
| --- | --- | --- |
| `X-NSIM-Confirm` | 被操作对象的标识符（路径最后一个参数，如设备 ID、ICCID。无路径参数的全局接口填对应 `operationId`），不能填 `true` | 返回 `409`，错误码 `confirmation_required`，响应中的 `error.confirm_with` 会直接给出该填的值 |
| `Idempotency-Key` | 每个新操作生成一个唯一字符串，至少 8 字节（如 `uuidgen` 输出） | 缺失或不足 8 字节返回 `400` |

下表仅举例，完整要求见「API 文档」。多项权限满足其中一项即可。「否」只表示没有固定的双请求头要求，操作仍可能计费或需要条件确认。

**单独删除一份录音（`deleteRecording`）不可撤销，调用方须在发请求前自行确认文件名。** 删除整通通话的内容（`deleteCallContent`）则固定要求双请求头。

| operationId | 可用权限 | 固定要求双请求头 |
| --- | --- | --- |
| `sendSms` | `sms:send` | 是 |
| `deleteRecording` | `voice:write` | 否 |
| `deleteCallContent` | `voice:write` | 是 |
| `generateCallSummary` | `voice:write` | 是 |
| `listCallScreeningRules` | `voice:read` | 否 |
| `createCallScreeningRule` | `voice:write` | 否 |
| `translateSmsMessage` | `sms:write` | 否 |
| `rotateDeviceIP` | `network:write` | 是 |
| `allowDeviceRoamingData` | `network:write` | 是 |
| `revokeDeviceRoamingData` | `network:write` | 否 |
| `refreshUpstreamProxySubscription` | `proxy:write` | 否 |
| `getSystemUpdateStatus` | `system:read` 或 `system:update` | 否 |
| `installSystemUpdate` | `system:update` | 是 |
| `rollbackSystemUpdate` | `system:update` | 是 |

注意：`generateCallSummary`（`POST /api/voice/calls/{call_id}/summary`）虽在 OpenAPI 规格中声明了 `voice:write` 与双请求头（并需传入 `record_id`），但鉴权中间件强制**仅限网页登录会话**逐次确认调用，任何 API Key 均会返回 `403`。

换 IP 会断开该设备上的代理连接。需要 `network:write`。在终端先设好服务地址 `base`、密钥 `key` 和设备 ID `device`，为这一次请求执行一次 `request_id=$(uuidgen)` 并保存结果。确认可中断后再执行以下请求。

```bash
curl -sS -i -X POST "${base:?}/api/devices/${device:?}/actions/rotate-ip" \
  -H "X-API-Key: ${key:?}" -H "X-NSIM-Confirm: $device" \
  -H "Idempotency-Key: ${request_id:?}"
```

超时先查结果。24 小时内同一调用者重试要复用首次保存的键，请求方法、实际路径（含查询串）和正文都要保持一致。

| 情况 | 结果 |
| --- | --- |
| 已保存完整结果 | 重放首次响应，可见 `Idempotency-Replayed: true` |
| 同键但请求方法、路径或请求体不同 | 返回 `422`，错误码 `idempotency_key_reused` |
| 同键的上一次请求仍在执行中 | 返回 `409`，错误码 `request_in_flight` |
| 原响应不可用或被截断 | 即使 HTTP 成功也可能收到 `replay_body_unavailable`。先核对结果，不要换新键再提交 |

以下按功能列举部分 API Key 可调用且固定要求双请求头的操作（不含仅限网页登录会话的 `generateCallSummary`）。

- **短信、彩信与 RCS**：发短信、重发、群发、定时发信、发彩信、发 RCS 消息与文件、创建 RCS 群组；下载彩信附件、永久删除最近删除的短信与拦截箱记录、退出或移除 RCS 群成员。
- **语音通话**：拨号（含测试呼叫、模组原生呼叫、WebRTC 语音/视频/实时文字通话）、接听视频或实时文字来电、创建多方会议与加人、遇忙回呼、启停主机侧 VoLTE 会话；修改 VoWiFi / VoLTE 开关、删除整通通话的内容、设置呼叫转移/等待/限制、操作可视化语音信箱（激活、查询、删留言）。
- **卡与 eSIM**：切换、下载、停用、删除 eSIM Profile，重置 eUICC，修改默认 SM-DP+，删除 eSIM 通知记录。切换 SIM 卡槽。修改卡策略、短信中心号码。停止接管读卡器。管理 ODSA 服务、变更订阅或申请短期令牌，触发 RCS 自动配置。
- **设备与网络**：换 IP、开关飞行模式、修改数据网络设置、Windows 放行本次漫游数据（`allowDeviceRoamingData`，需 `network:write` 与双请求头；撤销放行 `revokeDeviceRoamingData` 仅需 `network:write`，不要求双请求头）、手动/自动选网、发起 USSD、开关 VoLTE IMS 承载；停止接管模组；设置补充业务。
- **代理与自动化**：删除上游代理节点或订阅。手动运行、回滚历史版本、删除自动化脚本。
- **软件更新**中的安装与回退。确认值分别为 `installSystemUpdate` 和 `rollbackSystemUpdate`。
- **管理操作**包括重启设备、执行 AT、删除通知渠道、吊销密钥、整理数据库、上传和应用恢复等。拥有 `admin` 仍要确认。

**条件确认**另行判断。普通订阅刷新没有静态危险标记。预计移除至少两个且超过原有一半节点时先检查受影响的卡，强制刷新要确认，但不能仅据此推断幂等头也必填。其他接口以「API 文档」为准。

## 审计

可在「诊断 › 审计」按密钥名称核对操作记录，见[诊断页](/reference/diagnostics/#审计)。
