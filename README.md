# nSIM 文档

nSIM 的用户文档站，发布在 <https://docs.nsim.cc>。用 [Starlight](https://starlight.astro.build)（Astro）构建。

```bash
npm install
npm run dev        # 本地预览，默认 http://localhost:4321
npm run build      # 产出 dist/，同时生成站内搜索索引
```

- 页面在 `src/content/docs/`，一篇一个 Markdown 文件，文件名即网址；截图在同目录的 `images/<章节>/`。
- 侧边栏的分组与顺序在 `astro.config.mjs`，新增页面要在那里登记。
- 站内链接写成 `/页面名/#标题`；提示块用 `:::note` / `:::tip` / `:::caution` / `:::danger`。
- 截图一律取自在线体验 <https://preview.nsim.cc> 的演示数据，不用真实设备的画面。
- 界面元素的名字与界面逐字一致，用「」括起来；尚未在真机上验证的功能要写明「实验性」。
