// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

// 侧边栏按「先装起来 → 日常使用 → 系统与排查」排；条目写 slug，标题取各页的 title。
export default defineConfig({
	site: 'https://docs.nsim.cc',
	trailingSlash: 'always',
	integrations: [
		starlight({
			disable404Route: true, // 使用 src/pages/404.astro 提供中英文共用的错误页。
			title: {
				'zh-CN': 'nSIM 文档',
				en: 'nSIM Docs',
			},
			logo: { src: './src/assets/logo.svg', alt: '' },
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/nsim-project/nsim-release' },
				{ icon: 'telegram', label: 'Telegram', href: 'https://t.me/nSIMGroup' },
			],
			editLink: {
				baseUrl: 'https://github.com/nsim-project/nsim-docs/edit/main/',
			},
			// 简体中文作为默认根语言（/），英文在 /en/ 下；未翻译的页面 Starlight 会自动回落到中文。
			defaultLocale: 'root',
			locales: {
				root: { label: '简体中文', lang: 'zh-CN' },
				en: { label: 'English', lang: 'en' },
			},
			customCss: ['./src/styles/custom.css'],
			lastUpdated: true,
			sidebar: [
				// 按 Diátaxis 分组（见 AGENTS.md 第二节）；组内顺序由各页 frontmatter 的 sidebar.order 决定。
				{
					label: '入门',
					translations: { en: 'Getting Started' },
					items: [{ autogenerate: { directory: 'start' } }],
				},
				{
					label: '操作指南',
					translations: { en: 'Guides' },
					items: [
						{
							label: '安装与维护',
							translations: { en: 'Install & Maintain' },
							items: [{ autogenerate: { directory: 'guides/deploy' } }],
						},
						{
							label: '设备与卡',
							translations: { en: 'Devices & SIMs' },
							items: [{ autogenerate: { directory: 'guides/devices' } }],
						},
						{
							label: '短信',
							translations: { en: 'SMS' },
							items: [{ autogenerate: { directory: 'guides/sms' } }],
						},
						{
							label: '通话',
							translations: { en: 'Calls' },
							items: [{ autogenerate: { directory: 'guides/calls' } }],
						},
						{
							label: '代理',
							translations: { en: 'Proxy' },
							items: [{ autogenerate: { directory: 'guides/proxy' } }],
						},
						{
							label: '系统',
							translations: { en: 'System' },
							items: [{ autogenerate: { directory: 'guides/system' } }],
						},
					],
				},
				{
					label: '概念',
					translations: { en: 'Concepts' },
					items: [{ autogenerate: { directory: 'concepts' } }],
				},
				{
					label: '参考',
					translations: { en: 'Reference' },
					items: [{ autogenerate: { directory: 'reference' } }],
				},
				{
					label: '排查',
					translations: { en: 'Troubleshooting' },
					items: [{ autogenerate: { directory: 'troubleshooting' } }],
				},
			],
		}),
	],
});
