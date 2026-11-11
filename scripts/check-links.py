#!/usr/bin/env python3
"""检查 dist/ 里的站内链接与锚点（npm run build 之后跑）。有坏链接时退出码 1。"""
import glob, os, re, sys, urllib.parse
pages = {}
for f in glob.glob('dist/**/index.html', recursive=True):
    d = os.path.dirname(f)[len('dist'):]
    route = (d or '') + '/'
    h = open(f, encoding='utf-8').read()
    pages[route] = (set(re.findall(r'\sid="([^"]+)"', h)), re.findall(r'<a[^>]+href="([^"]+)"', h))
bad = []
for r, (ids, links) in pages.items():
    for l in links:
        if l.startswith(('http', 'mailto', '/_astro', '/pagefind', '/sitemap', '/favicon')):
            continue
        p, _, a = l.partition('#')
        p = p or r
        a = urllib.parse.unquote(a)
        if p not in pages:
            bad.append(f'{r} → {l}（没有这一页）')
        elif a and a not in pages[p][0]:
            bad.append(f'{r} → {p}#{a}（没有这个锚点）')
for b in sorted(set(bad)):
    print(b)
print(f'{len(pages)} 页，{len(set(bad))} 个坏链接')
sys.exit(1 if bad else 0)
