#!/usr/bin/env python3
"""离线检查生成的站点、内部链接和锚点。"""

from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit

SITE = "https://docs.nsim.cc"
DIST_ROOT = Path(__file__).resolve().parents[1] / "dist"


def srcset_urls(value):
    """先读到空白，再跳过宽度或像素密度描述符。URL（尤其 data:）内部可有逗号。"""
    pos = 0
    while pos < len(value):
        if value[pos] in " \t\n\r\f,":
            pos += 1
            continue
        start = pos
        while pos < len(value) and value[pos] not in " \t\n\r\f":
            pos += 1
        url = value[start:pos]
        yield url.rstrip(",")
        if not url.endswith(","):
            comma = value.find(",", pos)
            if comma < 0:
                break
            pos = comma + 1


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.base = None
        self.links = []
        self.empty_src = False
        self.anchors = set()
        self.duplicates = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        href = attrs.get("href")
        if href is not None:
            if tag == "base" and self.base is None:
                self.base = href
            elif tag in {"a", "area"} or (
                tag == "link" and attrs.get("rel") not in {"canonical", "alternate"}
            ):
                self.links.append(href.strip())
        if "src" in attrs:
            src = (attrs["src"] or "").strip()
            if src:
                self.links.append(src)
            else:
                self.empty_src = True
        if attrs.get("srcset"):
            self.links.extend(srcset_urls(attrs["srcset"]))
        # 一个元素可以同时用相同的 id 和旧式 name 标记同一个位置。
        names = {attrs.get("id")}
        if tag == "a":
            names.add(attrs.get("name"))
        for name in filter(None, names):
            if name in self.anchors:
                self.duplicates.add(name)
            self.anchors.add(name)


def decode(value):
    if re.search(r"%(?![0-9a-fA-F]{2})", value):
        raise ValueError("无效的百分号编码")
    return unquote(value, errors="strict")


def check_links(root):
    pages, files, errors = {}, set(), set()
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        route = "/" + path.relative_to(root).as_posix()
        files.add(route)
        if path.suffix != ".html":
            continue
        if path.name == "index.html":
            route = route[:-len("index.html")]
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        page.close()
        pages[route] = page
        if page.empty_src:
            errors.add(f"{route} 资源 src 为空")
        for name in page.duplicates:
            errors.add(f"{route} 重复锚点 #{name}")

    if not any(route.endswith("/") for route in pages):
        errors.add("dist/ 没有站点页面，请先运行 npm run build")
    for route, page in pages.items():
        for href in page.links:
            try:
                base = urljoin(SITE + route, page.base or "")
                url = urlsplit(urljoin(base, href))
                if url.scheme not in ("http", "https") or url.hostname != urlsplit(SITE).hostname:
                    continue
                target = decode(url.path or "/")
                # 文本片段由浏览器匹配。若前面另有元素锚点，仍须核对该锚点。
                fragment = decode(url.fragment.partition(":~:text=")[0])
            except ValueError as error:
                errors.add(f"{route} → {href}（地址错误，{error}）")
                continue
            if target.endswith("/index.html"):
                target = target[:-len("index.html")]
            if target not in pages and target not in files and target + "/" in pages:
                target += "/"
            if target not in pages:
                if target not in files:
                    errors.add(f"{route} → {href}（缺少页面或文件）")
            elif fragment and fragment.lower() != "top" and fragment not in pages[target].anchors:
                errors.add(f"{route} → {href}（缺少锚点 #{fragment}）")
    return len(pages), sorted(errors)


def main():
    count, errors = check_links(DIST_ROOT)
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{count} 个 HTML 页面，{len(errors)} 个链接、资源或锚点问题")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
