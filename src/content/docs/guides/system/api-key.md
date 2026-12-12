---
title: 用 API Key 调用接口
description: 为脚本、AI 工具或监控系统创建按需授权的 API Key，并用它调用 nSIM 的 HTTP 接口。
sidebar:
  order: 3
---

需要让脚本、AI 工具或 Prometheus 监控读取短信、查看设备状态或触发操作时，可以在界面里创建一把按需授权的 API Key，不必把登录密码写进脚本，随时可以单独吊销。

## 创建 API Key

按实际用途勾选权限。设备读取可能返回对外 IMEI，短信写入可把正文发给外部 AI 服务并产生费用。软件更新有独立权限，普通系统写入权限不能安装更新。

![添加 API Key 的表单：名称、有效天数与按功能分组的权限](./images/api-key/new-api-key-form.png)

1. 打开「设置 › API 与监控」，点「添加 API Key」。
2. 填一个便于识别用途的「名称」（例如 `sms-bot`，审计日志用它标明是哪把 Key 做的操作），按需填写「有效天数」（留空表示不过期）。
3. 展开「权限」里需要的分组，勾选对应权限。默认已勾选全部「读取」，用不到的可以取消；各分组对应的接口范围见 [API 权限范围](/reference/api-scopes/)。
4. 点「创建」。页面会显示以 `nsk_` 开头的明文密钥——**明文只显示这一次**，点「复制」存好后再点「已保存」。如果遗失，只能吊销后重新创建一把。

完成后，「API Key」列表里会多出一行，显示 Key 前缀、权限摘要、最近使用时间和过期时间。

## 调用接口

请求头带上 `X-API-Key`（也支持 `Authorization: Bearer`）。下面示例里的 `192.168.1.10:7575` 与 Key 均为占位值，请替换成你自己的地址和密钥。

查看设备列表（响应里每台设备的 `id` 字段，就是后面接口要用的 `<设备ID>`）：

```bash
curl -fsS -H 'X-API-Key: nsk_xxxxxxxx.xxxxxxxx' \
     http://192.168.1.10:7575/api/devices
```

搜索或读取最近短信（需要 `sms:read`）：

```bash
curl -fsS -H 'X-API-Key: nsk_xxxxxxxx.xxxxxxxx' \
     'http://192.168.1.10:7575/api/sms/search?limit=10'
```

接口返回 JSON，常规接口的业务数据在 `data` 字段里，出错原因在 `error` 字段里。权限不足时返回 `403`，响应中会写明缺少哪个权限。

想查全部接口、请求参数和所需权限，可以在「设置 › API 与监控」里点「API 文档」（对应 `/api/docs`）。给 AI 工具或代码生成器接入时，可以直接拉取机器可读的 OpenAPI 规格 `/api/openapi.json` 或 `/api/openapi.yaml`（需要 `system:read` 权限）。

当前 OpenAPI 文档标注的 API 版本为 4.1.0。安装和回退需要危险操作确认及幂等键，返回 202 后继续查看状态。正式版缺少验签公钥时，即使授权也无法自更新。

### 调用会产生费用或不可撤销的接口

发短信、拨号、切换 eSIM、换 IP 这类接口会产生真实资费或中断网络。为了防止脚本和 AI 误触发，也避免网络重试导致重复发短信或重复扣费，调用它们时必须额外带上两个请求头：

- `X-NSIM-Confirm`：填被操作对象的标识符。按设备操作的接口填 `<设备ID>`，发短信这类路径里没有设备 ID 的接口填操作名（如 `sendSms`）。不带或填错会返回 `409`，并在响应的 `confirm_with` 里写明该填什么。
- `Idempotency-Key`：每次操作生成一个新的唯一字符串（至少 8 个字符，例如 `uuidgen`）。24 小时内带同一个键重发相同请求，nSIM 会直接返回第一次的结果，不会重复执行。

发送一条短信（需要 `sms:send`；多台设备时在请求体里指定 `device_id` 或 `imsi`）：

```bash
curl -fsS -X POST http://192.168.1.10:7575/api/sms/send \
     -H 'X-API-Key: nsk_xxxxxxxx.xxxxxxxx' \
     -H 'Content-Type: application/json' \
     -H 'X-NSIM-Confirm: sendSms' \
     -H "Idempotency-Key: $(uuidgen)" \
     -d '{"device_id":"<设备ID>","phone":"+8613800138000","message":"测试短信"}'
```

给指定设备换 IP（需要 `network:write`，`<设备ID>` 从 `/api/devices` 中获取）：

```bash
curl -fsS -X POST http://192.168.1.10:7575/api/devices/<设备ID>/actions/rotate-ip \
     -H 'X-API-Key: nsk_xxxxxxxx.xxxxxxxx' \
     -H 'X-NSIM-Confirm: <设备ID>' \
     -H "Idempotency-Key: $(uuidgen)"
```

哪些接口需要这两个请求头及完整错误码说明，见 [API 权限范围](/reference/api-scopes/#危险操作)。

## 接入 Prometheus 监控

1. 按上面的步骤建一把 Key，只勾选「系统」里的「读取」。
2. 打开「设置 › API 与监控」，在「监控指标」里展开并复制「prometheus.yml」生成的抓取片段，把 `credentials` 里的占位值换成刚建的 Key，加入 Prometheus 配置后重载即可：

   ```yaml
   scrape_configs:
     - job_name: nsim
       scheme: http
       metrics_path: /api/system/metrics
       authorization:
         type: Bearer
         credentials: nsk_xxxxxxxx.xxxxxxxx
       static_configs:
         - targets: ['192.168.1.10:7575']
   ```

完成后，Prometheus 的 Targets 页中 `nsim` 会显示为 UP。如果想提前看有哪些指标，可以在「监控指标」的「当前指标」一行点「查看」。

## 吊销 API Key

不再使用或怀疑泄露时，在「API Key」列表里点那一行的删除按钮，按提示输入它的名称并点「吊销 API Key」。吊销后该 Key 立即失效；后续需要继续使用，重新创建一把即可。
