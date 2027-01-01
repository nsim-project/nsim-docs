# nSIM 文档

nSIM 的用户文档站，发布在 <https://docs.nsim.cc>。用 [Starlight](https://starlight.astro.build)（Astro）构建。

```bash
npm install
npm run dev        # 本地预览，默认 http://localhost:4321
npm run build      # 产出 dist/，同时生成站内搜索索引
npm run check      # 构建并检查链接、文档一致性和排版
```

- 页面在 `src/content/docs/`，一篇一个 Markdown 文件，文件名即网址；截图在同目录的 `images/<章节>/`。
- 侧边栏的分组与顺序在 `astro.config.mjs`，新增页面要在那里登记。
- 站内链接写成 `/页面名/#标题`；提示块用 `:::note` / `:::tip` / `:::caution` / `:::danger`。
- 截图一律取自在线体验 <https://preview.nsim.cc> 的演示数据，不用真实设备的画面。
- 界面元素的名字与界面逐字一致，用「」括起来；尚未在真机上验证的功能要写明「实验性」。

## 跨仓对账

`npm run check` 会查找相邻的 nSIM 主仓，核对配置键、API 权限和 Docker Compose 示例。单独检出文档仓库时，默认跳过这三项。

跨仓任务请先检出匹配版本的主仓，用 `NSIM_DIR` 指向它。显式指定的目录无效或缺少对账文件时，检查会失败。

```bash
NSIM_DIR=/path/to/nsim npm run check
```

已有构建产物时，可运行 `python3 -I scripts/check-docs.py --require-nsim` 单独检查文档。即使没有设置 `NSIM_DIR`，此模式也会在找不到相邻主仓时返回非零退出码。

## 部署

推送到 `main` 分支后，由 Cloudflare Workers Builds 按 `wrangler.jsonc` 自动执行 `npm run build` 与 `npx wrangler deploy` 发布至 <https://docs.nsim.cc>。
