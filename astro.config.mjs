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
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/nsim-project/nsim-release' },
				{ icon: 'telegram', label: 'Telegram', href: 'https://t.me/nSIMGroup' },
			],
			editLink: {
				baseUrl: 'https://github.com/nsim-project/nsim-docs/edit/main/',
			},
			// 目前只有简体中文。以后加英文：把 en 加进 locales，页面一篇篇放到 src/content/docs/en/ 下，
			// 没翻译的页面 Starlight 会自动回落到中文。
			defaultLocale: 'root',
			locales: { root: { label: '简体中文', lang: 'zh-CN' } },
			customCss: ['./src/styles/custom.css'],
			lastUpdated: true,
			sidebar: [
				// 按 Diátaxis 分组（见 AGENTS.md 第一节）；组内顺序由各页 frontmatter 的 sidebar.order 决定。
				{ label: '入门', items: [{ autogenerate: { directory: 'start' } }] },
				{
					label: '操作指南',
					items: [
						{ label: '安装与维护', items: [{ autogenerate: { directory: 'guides/deploy' } }] },
						{ label: '设备与卡', items: [{ autogenerate: { directory: 'guides/devices' } }] },
						{ label: '短信', items: [{ autogenerate: { directory: 'guides/sms' } }] },
						{ label: '通话', items: [{ autogenerate: { directory: 'guides/calls' } }] },
						{ label: '代理', items: [{ autogenerate: { directory: 'guides/proxy' } }] },
						{ label: '系统', items: [{ autogenerate: { directory: 'guides/system' } }] },
					],
				},
				{ label: '概念', items: [{ autogenerate: { directory: 'concepts' } }] },
				{ label: '参考', items: [{ autogenerate: { directory: 'reference' } }] },
				{ label: '排查', items: [{ autogenerate: { directory: 'troubleshooting' } }] },
			],
		}),
	],
});
