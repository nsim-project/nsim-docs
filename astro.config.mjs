// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

// 侧边栏按「先装起来 → 日常使用 → 系统与排查」排；条目写 slug，标题取各页的 title。
export default defineConfig({
	site: 'https://docs.nsim.cc',
	integrations: [
		starlight({
			title: 'nSIM 文档',
			logo: { src: './src/assets/logo.svg', alt: '' },
			// 目前只有简体中文。以后加英文：把 en 加进 locales，页面一篇篇放到 src/content/docs/en/ 下，
			// 没翻译的页面 Starlight 会自动回落到中文。
			defaultLocale: 'root',
			locales: { root: { label: '简体中文', lang: 'zh-CN' } },
			customCss: ['./src/styles/custom.css'],
			lastUpdated: true,
			sidebar: [
				{
					label: '部署',
					items: ['deployment', 'deployment-first-run', 'deployment-operations'],
				},
				{
					label: '使用',
					items: ['devices-and-sim', 'devices-and-sim-esim', 'sms', 'voice', 'voice-settings', 'voice-experimental', 'proxy'],
				},
				{
					label: '系统',
					items: ['settings', 'automation', 'diagnostics'],
				},
				{
					label: '排查',
					items: ['troubleshooting'],
				},
			],
		}),
	],
});
