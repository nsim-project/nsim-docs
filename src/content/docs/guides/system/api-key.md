---
title: 用 API Key 调用接口
description: 为脚本、AI 工具或监控系统创建按需授权的 API Key，并用它调用 nSIM 的 HTTP 接口。
sidebar:
  order: 3
---

需要让脚本、AI 工具或 Prometheus 监控读取短信、查看设备状态或触发操作时，可以在界面里创建一把按需授权的 API Key，不必把登录密码写进脚本，随时可以单独吊销。

如果只允许脚本访问指定设备，请直接按下方的[限定设备](#限定设备)创建。网页表单创建的 Key 在所选权限内可以访问所有设备。

## 创建 API Key

按实际用途勾选权限。设备读取可能返回对外 IMEI，短信写入可把正文发给外部 AI 服务并产生费用。软件更新有独立权限，普通系统写入权限不能安装更新。

![添加 API Key 表单，当前权限按组提供「读取」，系统组另有「管理软件更新」](./images/api-key/new-api-key-form.png)

*在「添加 API Key」里按组选择「读取」。软件更新权限在「系统」组。*

1. 打开「设置 › API 与监控」，点「添加 API Key」。
2. 填一个便于识别用途的「名称」（例如 `sms-bot`，审计日志用它标明是哪把 Key 做的操作），按需填写「有效天数」（留空表示不过期）。
3. 展开「权限」里需要的分组，勾选对应权限。默认已勾选全部「读取」，用不到的可以取消；各分组对应的接口范围见 [API 权限范围](/reference/api-scopes/)。
4. **密钥明文只显示一次**，遗失后只能吊销重建。先选好保存位置，再点「创建」，点「复制」存好以 `nsk_` 开头的密钥后再点「完成」。

完成后，「API Key」列表里会多出一行，显示 Key 前缀、权限摘要、最近使用时间和过期时间。

## 限定设备

用管理员权限调用 `POST /api/system/api-keys`，在请求体的 `device_ids` 中填入从 `GET /api/devices` 查到的设备 `id`（最多 256 个）。先准备好保存位置，创建响应中的 `data.secret` 只返回一次。

例如，只让脚本读取一台设备的短信，把下面的占位符换成该设备的 ID。

```json
{"name":"sms-reader","scopes":["sms:read"],"device_ids":["<device-id>"]}
```

**省略 `device_ids` 或传 `[]` 都表示不限设备。** 非空名单对 REST 和 MCP 同时生效。访问时会核对卡当前所在的设备。卡移到未授权设备后，原 Key 的查询和导出可能看不到该卡的记录。受限 Key 不能订阅整机短信流 `/api/sms/events` 或通话流 `/api/voice/events`，也不能抓取监控指标或访问软件更新接口。创建后用新 Key 查询短信列表，核对范围。

## 调用接口

先用只读请求验证。把 `base` 设为实际服务地址，在当前终端设置好私有变量 `key`。使用 `X-API-Key` 或 `Authorization: Bearer`，不要把密钥写进共享脚本。

查看设备列表需要 `device:read`。请求成功后，在返回的 JSON 对象中找到 `devices` 数组，读取目标设备的 `id`。

```bash
base='http://192.168.1.10:6746'
curl -sS -H "X-API-Key: ${key:?}" "$base/api/devices"
```

搜索最近短信需要 `sms:read`。成功时从 `data.messages` 读取短信列表，`data.total` 是匹配总数。

```bash
curl -sS -H "X-API-Key: ${key:?}" "${base:?}/api/sms/search?limit=10"
```

先看 HTTP 状态码。鉴权或操作确认失败时可能先收到带 `error` 的错误响应。遇到 `403` 时，核对所需权限和设备白名单。

想查全部接口、请求参数和所需权限，可以在「设置 › API 与监控」里点「API 文档」（对应 `/api/docs`）。给 AI 工具或代码生成器接入时，可以直接拉取机器可读的 OpenAPI 规格 `/api/openapi.json` 或 `/api/openapi.yaml`（需要 `system:read` 权限）。

当前 OpenAPI 文档标注的 API 版本为 5.4.0。安装和回退需要危险操作确认及幂等键，返回 202 后继续查看状态或订阅事件。容器部署或目录权限不满足自更新条件时，即使持有 `system:update` 权限也会拒绝安装。

### 调用会产生费用或不可撤销的接口

:::caution
下例会实际发短信并可能计费。换 IP 则会断开代理。先核对目标、正文和费用。对标为危险的操作，同时提供确认头和幂等键。只有特定条件下要求确认的接口请看[危险操作](/reference/api-scopes/#危险操作)。
:::

发信需 `sms:send`。先给 `device` 和 `phone` 分别赋实际设备 ID 和目标号码。在同一终端只运行一次准备命令，用 `jq` 构造正文，并妥善保存这次的键与正文。

```bash
request_id=$(uuidgen) &&
body=$(jq -cn --arg d "${device:?}" --arg p "${phone:?}" \
  '{device_id:$d,phone:$p,message:"测试短信"}') &&
printf '%s\n' "$request_id" "$body"
```

确认无误后再发送。返回 `409 confirmation_required` 时，核对 `error.confirm_with` 与原意一致才填写 `X-NSIM-Confirm`。没有路径参数的发信请求用 `sendSms`。

```bash
curl -sS -i -X POST "${base:?}/api/sms/send" \
  -H "X-API-Key: ${key:?}" -H 'Content-Type: application/json' \
  -H 'X-NSIM-Confirm: sendSms' -H "Idempotency-Key: ${request_id:?}" \
  --data-binary "${body:?}"
```

发信结果在 JSON 顶层。读取 `status`、`message`，适用时还会返回 `message_id` 和 `delivery_state`。没有 `data` 字段不代表发送失败。

超时先查发件记录。重试同一次操作时只重跑发送段，复用第一次保存的键、地址与正文。重新运行 `uuidgen` 可能重复发信。

## 连接 MCP

HTTP 客户端连接 `POST /api/mcp`。默认按权限选档，无法归入单一业务时使用含 8 个工具的 `core`。例如只处理短信时可指定 `/api/mcp?profile=sms-comms`。可选档位有 `core`、`keepalive`、`proxy-network`、`sms-comms`、`esim-card` 和 `read-only`。切换档位不会增加权限或扩展设备范围。

使用独立的 `nsim-mcp` 时，在客户端设置 `NSIM_BASE_URL`（站点地址，不带 `/api`）、`NSIM_API_KEY` 和可选的 `NSIM_MCP_PROFILE`。

## 接入 Prometheus 监控

填入 `credentials` 后，`prometheus.yml` 会保存明文密钥。请限制文件读取权限，分享配置前先删掉密钥。

1. 创建一把不限设备的 Key，只勾选「系统」里的「读取」。
2. 打开「设置 › API 与监控」，在「监控指标」里点「复制 prometheus.yml」，把 `credentials` 里的占位值换成刚建的 Key，加入 Prometheus 配置后重载即可：

   ```yaml
   scrape_configs:
     - job_name: nsim
       scheme: http
       metrics_path: /api/system/metrics
       authorization:
         type: Bearer
         credentials: nsk_xxxxxxxx.xxxxxxxx
       static_configs:
         - targets: ['192.168.1.10:6746']
   ```

完成后，Prometheus 的 Targets 页中 `nsim` 会显示为 UP。如果想提前看有哪些指标，可以在「监控指标」点「查看当前指标」。

## 吊销 API Key

吊销后该 Key 立即失效，依赖它的脚本和监控会停止获取数据。不再使用或怀疑泄露时，在「API Key」列表里点那一行的删除按钮，按提示输入它的名称并点「吊销 API Key」。后续需要继续使用，重新创建一把即可。
