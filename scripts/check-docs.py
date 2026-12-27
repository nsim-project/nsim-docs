#!/usr/bin/env python3
"""离线检查源文档、渲染结果及可选的 nSIM 跨仓契约。"""

from __future__ import annotations

import argparse
from functools import lru_cache
from html import unescape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit


REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_ROOT = REPO_ROOT / "src" / "content" / "docs"
DIST_ROOT = REPO_ROOT / "dist"

INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", re.S)
COMPONENT = re.compile(r"</?(?:[A-Z][a-zA-Z0-9]*[a-z][a-zA-Z0-9.]*|SVGIcon)(?=[\s/>])")
IMPORT = re.compile(
    r"(?:^|\s)import\s+(?:[^;'\"]*?\s+from\s+)?['\"‘“](?:@astrojs/starlight|[./])"
    r"|(?:^|\s)import\s*\{[^}]*\}\s*from\s*['\"‘“]"
)
BAD_TEXT = {
    "隐私措辞": "零" + "隐私",
    "不适用的示例地址": "192.0.2." + "10",
    "私钥片段": "AGE-" + "SECRET-KEY-",
}


# 复用当前 Astro 安装中的解析器。只传入文本，不执行 MDX 或读取外部配置。
# 批量解析全站，避免每篇文档单独启动 Node。
PARSE = """
import {readFileSync} from 'node:fs'
import {markdownToMdast, mdxToMdast} from 'satteri'
import {parse} from 'yaml'

const parsers = {md: markdownToMdast, mdx: mdxToMdast, yaml: text => parse(text)}
const result = JSON.parse(readFileSync(0, 'utf8')).map(([type, text], i) => {
  try {
    return parsers[type](text, {position: false})
  } catch {
    // 异常消息可能含 YAML 原文，不回显。
    console.error(i)
    process.exit(1)
  }
})
process.stdout.write(JSON.stringify(result))
"""


def parse_batch(sources):
    try:
        result = subprocess.run(
            ["node", "--input-type=module", "-e", PARSE], cwd=REPO_ROOT,
            input=json.dumps(list(sources.values()), ensure_ascii=False),
            capture_output=True, encoding="utf-8",
        )
    except OSError as exc:
        raise ValueError("无法运行 Node，请检查本地构建环境") from exc
    if result.returncode:
        index = result.stderr.strip()
        if index.isdigit() and int(index) < len(sources):
            raise ValueError(f"无法解析 {list(sources)[int(index)]}")
        raise ValueError("无法启动 YAML / Markdown 解析器，请检查本地 npm 依赖")
    return dict(zip(sources, json.loads(result.stdout), strict=True))


@lru_cache(maxsize=16)
def parse_text(text, kind="md"):
    return parse_batch({kind: (kind, text)})[kind]


def nodes(tree):
    yield tree
    for child in tree.get("children", []):
        yield from nodes(child)


def plain_text(node):
    """取可见文字，忽略行内代码、加粗等排版差异。"""
    return "".join(n["value"] for n in nodes(node) if n["type"] in {"text", "inlineCode"}).strip()


def tables(tree):
    """用二级标题定位配置段，用表头定位列。保留缺列的行，交给各项检查报错。"""
    section = ""
    for node in nodes(tree):
        if node["type"] == "heading" and node["depth"] == 2:
            section = plain_text(node)
        elif node["type"] == "table":
            header, *rows = node["children"]
            columns = [plain_text(c).casefold() for c in header["children"]]
            yield section, columns, [
                dict(zip(columns, map(plain_text, row["children"]))) for row in rows
            ]


def documents():
    return sorted(p for p in DOCS_ROOT.rglob("*.md*") if p.suffix in {".md", ".mdx"} and p.is_file())


def prose(text):
    """屏蔽 frontmatter、围栏、独立缩进代码及行内代码，保留行号。"""
    lines = text.splitlines()
    out = []
    front = bool(lines and lines[0].strip() == "---")
    fence = ""
    indented = False
    for i, line in enumerate(lines):
        part = re.sub(r"^(?:\s*>\s?)+", "", line).lstrip()
        if front:
            if i and line.strip() == "---":
                front = False
        elif fence:
            if re.fullmatch(re.escape(fence) + fence[0] + r"*\s*", part):
                fence = ""
        elif match := re.match(r"`{3,}|~{3,}", part):
            fence = match.group()
        else:
            indented = line.startswith(("    ", "\t")) and (
                indented or not i or not lines[i - 1].strip()
            )
            if not indented:
                out.append(line)
                continue
        out.append("")
    return INLINE_CODE.sub(lambda m: "\n" * m.group().count("\n"), "\n".join(out))


def leaks(text, path, kind):
    errors = []
    for regex, label in [(IMPORT, "MDX import"), (COMPONENT, "未渲染的组件")]:
        match = regex.search(text)
        if match:
            line = text.count("\n", 0, match.start()) + 1
            errors.append(f"[{kind}] {path}:{line} {label}")
    return errors


def check_md_no_mdx():
    errors = []
    for path in documents():
        rel = path.relative_to(DOCS_ROOT)
        text = path.read_text(encoding="utf-8")
        for label, pattern in BAD_TEXT.items():
            for i, line in enumerate(text.splitlines(), 1):
                if pattern in line:
                    errors.append(f"[public] {rel}:{i} {label}")
        if path.suffix == ".md":
            errors.extend(leaks(unescape(prose(text)), rel, "mdx-in-md"))
    return errors


class VisibleContent(HTMLParser):
    """HTMLParser 会把标签转成小写，用原始起始标签识别 JSX。"""
    skipped = {"pre", "code", "script", "style", "textarea", "template"}

    def __init__(self):
        super().__init__()
        self.hidden = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if not self.hidden:
            raw = self.get_starttag_text()
            self.parts.append(raw if COMPONENT.match(raw) else " ")
        if tag in self.skipped:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in self.skipped and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def check_dist_html():
    files = sorted(DIST_ROOT.rglob("*.html"))
    if not files:
        return ["[dist] 未找到 HTML 文件，请先运行 npm run build"]
    errors = []
    for path in files:
        page = VisibleContent()
        page.feed(path.read_text(encoding="utf-8"))
        page.close()
        errors.extend(leaks(unescape("".join(page.parts)), path.relative_to(DIST_ROOT), "dist-mdx-leak"))
    return errors


def check_bilingual_extension_parity():
    errors, routes = [], {}
    primary, english = {}, {}
    for path in documents():
        rel = path.relative_to(DOCS_ROOT)
        stem = rel.with_suffix("")
        route = stem.parent if stem.name == "index" else stem
        if route in routes:
            errors.append(f"[duplicate-page] {rel} 与 {routes[route]} 路由相同")
        routes[route] = rel
        if rel.parts[0] == "en":
            english[stem.relative_to("en")] = path.suffix
        else:
            primary[stem] = path.suffix
    shared = primary.keys() & english.keys()
    for stem in sorted(shared):
        if primary[stem] != english[stem]:
            errors.append(f"[ext-parity] {stem} 主文档 {primary[stem]}，英文版 {english[stem]}")
    return errors, len(shared)


IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".avif"}


def image_attributes(tag, attrs):
    if tag.lower() not in {"img", "image", "source"}:
        return
    for name, value in attrs:
        if not isinstance(value, str):
            continue
        if name.lower() == "src":
            yield value
        elif name.lower() == "srcset" and not value.startswith("data:"):
            for part in value.split(","):
                if part.strip():
                    yield part.split()[0]


class HtmlImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls.extend(image_attributes(tag, attrs))


def image_urls(tree):
    """只检查实际图片节点、HTML/JSX 静态属性以及 MDX 中的图片导入。"""
    definitions = {}
    for node in nodes(tree):
        if node["type"] == "definition":
            definitions.setdefault(node["identifier"], node["url"])
    for node in nodes(tree):
        kind = node["type"]
        if kind == "image":
            yield node["url"]
        elif kind == "imageReference":
            yield definitions.get(node["identifier"], "")
        elif kind == "html":
            parser = HtmlImages()
            parser.feed(node["value"])
            parser.close()
            yield from parser.urls
        elif kind in {"mdxJsxFlowElement", "mdxJsxTextElement"} and node.get("name"):
            attrs = {}
            for attr in node["attributes"]:
                value = attr.get("value")
                if isinstance(value, dict):  # src={'./example.png'}
                    literal = re.fullmatch(r"""(['"])(.*?)\1""", value["value"].strip())
                    value = literal[2] if literal else None
                if attr.get("name"):
                    attrs[attr["name"]] = value
            yield from image_attributes(node["name"], attrs.items())
        elif kind == "mdxjsEsm":
            imports = r"""(?m)^\s*import\s+(?:[^;'"]*?\s+from\s+)?['"]([^'"]+)['"]"""
            for url in re.findall(imports, node["value"]):
                if Path(urlsplit(url).path).suffix.lower() in IMAGE_SUFFIXES:
                    yield url


def check_images():
    errors, used = [], set()
    sources = {p.relative_to(DOCS_ROOT): (p.suffix[1:], p.read_text(encoding="utf-8")) for p in documents()}
    try:
        trees = parse_batch(sources)
    except ValueError as error:
        return [f"[images] {error}"]
    for rel, tree in trees.items():
        path = DOCS_ROOT / rel
        for url in image_urls(tree):
            parsed = urlsplit(url)
            if parsed.scheme or parsed.netloc:
                continue
            name = unquote(parsed.path)
            base = REPO_ROOT / "public" if name.startswith("/") else path.parent
            target = (base / name.lstrip("/")).resolve()
            if not target.is_file():
                errors.append(f"[missing-image] {path.relative_to(DOCS_ROOT)} → {name or '图片定义缺失'}")
            used.add(target)
    for path in sorted(DOCS_ROOT.rglob("*")):
        if "images" in path.parts and path.suffix.lower() in IMAGE_SUFFIXES and path.is_file():
            if path.resolve() not in used:
                errors.append(f"[orphan-image] {path.relative_to(DOCS_ROOT)}")
    return errors


def find_nsim_repo() -> Path | None:
    env_dir = os.environ.get("NSIM_DIR", "").strip()
    if env_dir:
        # 指定了路径就必须核对该版本，路径错误时不能回退到邻仓或跳过。
        return Path(env_dir).expanduser()
    for cand in (REPO_ROOT.parent / "nsim", REPO_ROOT.parent.parent / "nsim"):
        if (cand / "config" / "config.example.yaml").is_file():
            return cand
    return None


ARRAYS = {"devices", "readers"}
KEY = r"[a-z][a-z0-9_]*"


def example_values(text):
    """按 YAML 结构展平配置。另读空数组下方的注释示例，不让示例掩盖缺失的顶层键。"""
    sources = {"示例配置": ("yaml", text)}
    lines = text.splitlines()
    for i, line in enumerate(lines):
        header = re.fullmatch(r"""#\s*(['"]?)(devices|readers)\1\s*:\s*(?:#.*)?""", line)
        if not header:
            continue
        block = []
        for raw in lines[i + 1:]:
            if not raw.strip() or raw.strip() == "#":
                block.append("")
                continue
            if not raw.startswith("#"):
                break
            item = raw[1:].removeprefix(" ")
            if not item.startswith(" ") and not item.startswith("- "):
                break
            block.append(item)
        sources[header[2]] = ("yaml", "\n".join(block))

    parsed = parse_batch(sources)
    values = {}

    def collect(mapping, prefix=""):
        if not isinstance(mapping, dict):
            raise ValueError("示例配置应为键值映射")
        for key, value in mapping.items():
            path = prefix + key
            if isinstance(value, dict) and value:
                collect(value, path + ".")
            else:
                values[path] = value
                if isinstance(value, list):
                    for entry in value:
                        if isinstance(entry, dict):
                            collect(entry, path + "[].")

    collect(parsed.pop("示例配置"))
    for name, items in parsed.items():
        if not isinstance(items, list) or not items:
            raise ValueError(f"无法解析 {name} 注释列表")
        for item in items:
            collect(item, name + "[].")
    return values


def expand_key(name):
    group = re.fullmatch(r"(.+)\.\{([^{}]+)\}", name)
    if group:
        for item in group[2].split(","):
            yield group[1] + "." + item.strip()
    else:
        yield name


def config_row_keys(cell, sections):
    """展开合并行，兼容英文表格在后续键中省略相同前缀的写法。"""
    prefix = sections[0] if len(sections) == 1 else ""
    for span in re.split(r"\s*(?:、|/|,(?![^{}]*\}))\s*", cell):
        if span.split(".")[0].removesuffix("[]") not in sections:
            span = prefix + "." + span
        for key in expand_key(span):
            key = re.sub(r"^(devices|readers)\.", r"\1[].", key)
            prefix = key.rpartition(".")[0]
            yield key


UNITS = {
    "ms": r"毫秒|\b(?:ms|milliseconds?)\b",
    "seconds": r"(?<!毫)秒|\bseconds?\b",
    "minutes": r"分钟|\bminutes?\b",
    "hours": r"小时|\bhours?\b",
    "days": r"天|\bdays?\b",
}


def check_row_unit(keys, purpose, english):
    # 混合配额与多种时长的合并行只在键名中标单位，默认值仍逐个核对。
    units = {key.rpartition("_")[2] for key in keys}
    if len(units) != 1:
        return
    unit = units.pop()
    if unit not in UNITS or "[]" in keys[0]:
        return
    stated = {name for name, pattern in UNITS.items() if re.search(pattern, purpose, re.I)}
    # 中文自动更新间隔只写范围，单位由键名给出。
    if not english and keys == ["auto_update.check_interval_hours"] and not stated:
        return
    if stated != {unit}:
        raise ValueError(f"{keys[0]} 的说明与键名单位不一致")


def documented_values(text, english=False):
    """读取配置表的默认值列，按键顺序拆分合并行。"""
    tree = parse_text(text)
    values = {}
    key_col, default_col = ("key", "default") if english else ("键", "默认值")
    separator = r"\s+and\s+" if english else r"\s+与\s+"
    for node in nodes(tree):
        if node["type"] == "heading" and node["depth"] == 2:
            for key in re.split(separator, plain_text(node)):
                if key in ARRAYS or key.startswith("ignored_"):
                    values[key] = ""

    found = False
    for section, columns, rows in tables(tree):
        sections = re.split(separator, section)
        if not all(re.fullmatch(KEY, name) for name in sections):
            continue
        # 英文 devices 下另有事件等待状态表。数组下的字段来自注释示例，
        # 仅以中文完整键表核对，英文会用 esim_switch.* 合并展示。
        if english and section in ARRAYS:
            continue
        if columns.count(key_col) != 1 or columns.count(default_col) != 1 or not rows:
            raise ValueError(f"{section} 配置表缺少键、默认值列或内容")
        found = True
        for row in rows:
            if not row.get(key_col):
                raise ValueError(f"{section} 配置表有空键")
            keys = list(config_row_keys(row[key_col], sections))
            check_row_unit(keys, row.get("作用") or row.get("purpose") or row.get("effect", ""), english)
            cell = row.get(default_col, "")
            parts = re.split(r"\s*[、,]\s*|\s+/\s+", cell) if len(keys) > 1 else [cell]
            if len(parts) == 1:  # 例如自定义机型的四项共用一个「空」
                parts *= len(keys)
            if len(parts) != len(keys):
                raise ValueError(f"{keys[0]} 合并行的键与默认值数量不一致")
            for key, part in zip(keys, parts):
                if key in values:
                    raise ValueError(f"{key} 重复配置键")
                values[key] = part
    if not found:
        raise ValueError("未识别到配置键表")
    return values


def differences(label, expected, actual):
    errors = []
    for title, names in [("遗漏", expected - actual), ("多余或过期", actual - expected)]:
        if names:
            errors.append(f"[{label}] {title} {'、'.join(sorted(names))}")
    return errors


def matches_default(key, value, cell):
    # 设备与忽略列表的空数组只用标题说明。
    if key in ARRAYS or key.startswith("ignored_"):
        return value == [] and cell == ""
    if value == "" or value == []:
        return (value == [] and cell == "[]") or bool(re.fullmatch(r"空(?:（.+）)?|Empty(?: \(.+\))?", cell))
    if key == "carrier_config.refresh_hours" and isinstance(value, int) and value % 24 == 0:
        days = value // 24
        if cell in (f"{value}（{days} 天）", f"{value} ({days} days)"):
            return True
    return cell == (str(value).lower() if isinstance(value, bool) else str(value))


def check_config_reference(expected, text, english=False):
    if english:
        expected = {key: val for key, val in expected.items() if "[]" not in key}
    try:
        actual = documented_values(text, english)
    except ValueError as error:
        return [f"[config-keys] {error}"]
    errors = differences("config-keys", expected.keys(), actual.keys())
    for key, value in expected.items():
        # 设备及读卡器的字段来自注释示例，不能将示例身份等当作默认值。
        if key in actual and "[]" not in key and not matches_default(key, value, actual[key]):
            # 默认值可能涉及凭据，不在日志中回显。
            errors.append(f"[config-default] {key} 默认值不一致")
    # 速查表只核对明确写出的默认值，不拿「示例」列当默认值或补齐缺键。
    for _, columns, rows in tables(parse_text(text)):
        if "示例" not in columns and "example" not in columns:
            continue
        for row in rows:
            key = row.get("配置项") or row.get("key")
            purpose = row.get("作用") or row.get("purpose", "")
            match = re.search(r"(?:默认(?:为)?|defaults? to)\s+([^\s（。，；]+)", purpose)
            if key in expected and match and not matches_default(key, expected[key], match[1].rstrip(".")):
                errors.append(f"[config-default] {key} 速查表默认值不一致")
    return errors


def check_config_keys(nsim_dir):
    cfg = nsim_dir / "config/config.example.yaml"
    if not cfg.is_file():
        return ["[config-keys] 缺少 config.example.yaml"]
    try:
        expected = example_values(cfg.read_text(encoding="utf-8"))
    except ValueError as error:
        return [f"[config-keys] {error}"]
    if not expected:
        return ["[config-keys] 无法解析示例配置"]
    errors = []
    for rel in ("reference/config-file.md", "en/reference/config-file.md"):
        doc = DOCS_ROOT / rel
        if not doc.is_file():
            errors.append(f"[config-keys] 缺少 {rel}")
            continue
        issues = check_config_reference(expected, doc.read_text(encoding="utf-8"), english=rel.startswith("en/"))
        errors.extend(f"{rel} {issue}" for issue in issues)
    return errors


# 界面分组对应的权限域。仅对账 KnownScopes 的并集无法发现整组互换。
SCOPE_GROUPS = {
    "设备": "device", "卡与 eSIM": "card", "网络（含换 IP）": "network",
    "代理": "proxy", "短信": "sms", "语音": "voice", "自动化": "automation",
    "系统": "system", "完整管理权限（界面不提供勾选）": "admin",
}
SCOPE_COLUMNS = ("「权限」分组", "scope")
EXAMPLE_COLUMNS = ("operationid", "可用权限", "固定要求双请求头")
SCOPE_NAME = rf"{KEY}:{KEY}"


def scope_names(cell):
    return {name for name in re.split(r"\s*(?:/|、|,|，|或)\s*", cell) if name}


def declared_scopes(tree, expected):
    """只在权限声明附近或建议授权列提取名称，普通地址占位符也可能形如 host:port。"""
    domains = {scope.partition(":")[0] for scope in expected}
    declaration = re.compile(
        rf"(权限(?:范围)?|\bscopes?\b|授予|勾选|持有|需要|需|要求|包含|可用|仅用)"
        rf"\s*(?:为|是|包括|示例)?\s*[：:]?\s*[(（]?\s*"
        rf"({SCOPE_NAME}(?:\s*(?:或|和|与|/|、|,|，)\s*{SCOPE_NAME})*)", re.I
    )
    for node in nodes(tree):
        if node["type"] == "paragraph":
            line = plain_text(node)
            for label, group in declaration.findall(line):
                for scope in re.findall(SCOPE_NAME, group):
                    # “需要 / 可用”也可引出地址。没有明确权限词时仅核对已知域。
                    if label in {"需要", "需", "要求", "包含", "可用", "仅用"} and scope.partition(":")[0] not in domains:
                        continue
                    yield scope
            yield from re.findall(rf"({SCOPE_NAME})\s*(?:权限|scope\b)", line)
    for _, _, rows in tables(tree):
        for row in rows:
            yield from re.findall(SCOPE_NAME, row.get("建议勾选", ""))


def contract_rows(tree, required):
    matches = [rows for _, columns, rows in tables(tree)
               if all(columns.count(name) == 1 for name in required)]
    if len(matches) != 1 or not any(any(row.values()) for row in matches[0]):
        raise ValueError(f"未识别到唯一且非空的契约表（{'、'.join(required)}）")
    return matches[0]


def check_api_scopes(nsim_dir):
    ops = nsim_dir / "internal/server/openapi/operations.gen.go"
    doc = DOCS_ROOT / "reference/api-scopes.md"
    if not ops.is_file() or not doc.is_file():
        return ["[api-scopes] 缺少 operations.gen.go 或 reference/api-scopes.md"]
    source = ops.read_text(encoding="utf-8")
    match = re.search(r"var\s+KnownScopes\s*=\s*\[\]string\{([^}]+)\}", source)
    expected = set(re.findall(r'"([^"]+)"', match[1])) if match else set()
    if not expected:
        return ["[api-scopes] 无法解析 KnownScopes"]
    # operationId 由生成代码中的常量映射到各接口，不能从方法名猜危险位。
    ids = dict(re.findall(r'^\s*(Op\w+)\s*=\s*"([^"]+)"', source, re.M))
    operations = {}
    for op, scopes, danger in re.findall(
        r'ID: (Op\w+), [^\n]*?Scopes: \[\]string\{([^}]*)\}, Danger: (true|false)', source
    ):
        if op in ids:
            operations[ids[op]] = (set(re.findall(r'"([^"]+)"', scopes)), danger == "true")
    try:
        tree = parse_text(doc.read_text(encoding="utf-8"))
        groups = contract_rows(tree, SCOPE_COLUMNS)
        examples = contract_rows(tree, EXAMPLE_COLUMNS)
    except ValueError as error:
        return [f"[api-scopes] {error}"]

    table, errors = set(), []
    for row in groups:
        group = row.get(SCOPE_COLUMNS[0], "").strip("「」")
        names = scope_names(row.get("scope", ""))
        domain = SCOPE_GROUPS.get(group)
        if not domain or not names or any(name.partition(":")[0] != domain for name in names):
            errors.append(f"[api-scopes] {group} 的权限域不一致")
        table.update(names)
    errors.extend(differences("api-scopes", expected, table))

    for row in examples:
        if not any(row.values()):
            continue
        op, grants, danger = (row.get(col, "") for col in EXAMPLE_COLUMNS)
        if (not op or not grants or danger not in {"是", "否"} or
                operations.get(op) != (scope_names(grants), danger == "是")):
            errors.append(f"[api-example] {op or '缺少 operationId'} 的权限或危险标记不一致")

    for name in sorted(set(declared_scopes(tree, expected)) - expected - table):
        errors.append(f"[api-scopes] 正文引用了未知权限 {name}")
    return errors


def _normalize_compose_scalar(val):
    text = str(val)
    match = re.fullmatch(r"\$\{[A-Za-z0-9_]+:-([^}]+)\}", text)
    return match[1] if match else text


def parse_compose_nsim_service(yaml_text):
    """核对 services.nsim，支持列表和映射两种环境变量写法。"""
    data = parse_text(yaml_text, "yaml")
    try:
        service = data["services"]["nsim"]
        logging = service.get("logging", {})
        options = logging.get("options", {})
        result = {key: _normalize_compose_scalar(service.get(key, ""))
                  for key in ("image", "container_name", "restart", "network_mode")}
        result["driver"] = logging.get("driver", "")
        for key in ("max-size", "max-file"):
            result[key] = str(options.get(key, ""))
        for key in ("cap_add", "device_cgroup_rules", "volumes"):
            result[key] = set(service.get(key, []))

        env = service.get("environment", {})
        if isinstance(env, list):
            env = {name: value for name, _, value in (item.partition("=") for item in env)}
        if not all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key) for key in env):
            raise ValueError("环境变量名无效")
        result["environment"] = {k: _normalize_compose_scalar(v) for k, v in env.items()}
    except (AttributeError, KeyError, TypeError) as exc:
        raise ValueError("无法解析 services.nsim 的配置结构") from exc
    return result


def check_compose_alignment(nsim_dir: Path) -> list[str]:
    compose_path = nsim_dir / "deploy" / "docker" / "docker-compose.yml"
    doc_path = DOCS_ROOT / "guides" / "deploy" / "install-docker.md"
    if not compose_path.is_file():
        return ["[compose] nsim 仓库缺少 deploy/docker/docker-compose.yml"]
    if not doc_path.is_file():
        return ["[compose] 缺少 src/content/docs/guides/deploy/install-docker.md"]

    try:
        doc = parse_text(doc_path.read_text(encoding="utf-8"))
        for node in nodes(doc):
            if node["type"] != "code" or node.get("lang") not in {"yaml", "yml"}:
                continue
            data = parse_text(node["value"], "yaml")
            if isinstance(data, dict) and isinstance(data.get("services"), dict) and "nsim" in data["services"]:
                doc_spec = parse_compose_nsim_service(node["value"])
                break
        else:
            return ["[compose] guides/deploy/install-docker.md 未找到 services.nsim YAML 代码块"]
        truth = parse_compose_nsim_service(compose_path.read_text(encoding="utf-8"))
    except ValueError as error:
        return [f"[compose] {error}"]

    # 不向 CI 日志写入任一侧的环境变量值（包括默认值）。
    expected, actual = truth.pop("environment"), doc_spec.pop("environment")
    errors = differences("compose-env", expected.keys(), actual.keys())
    for name in sorted(expected.keys() & actual.keys()):
        if expected[name] != actual[name]:
            errors.append(f"[compose-env] {name} 的值不一致")
    for key in truth:
        if truth[key] != doc_spec[key]:
            errors.append(f"[compose] install-docker.md 的 {key} 与 deploy/docker/docker-compose.yml 不一致")
    return errors


def check_installation(nsim_dir, required=False):
    """核对部署示例中的 systemd 指令及公开的主程序、probe 选项。"""
    errors = []
    service = nsim_dir / "deploy/systemd/nsim.service"
    binary_doc = DOCS_ROOT / "guides/deploy/install-binary.md"
    if service.is_file() and binary_doc.is_file():
        # 文档简写 Description 并额外指定示例时区。
        fields = r"^(?!Description=|Environment=TZ=)[A-Za-z][A-Za-z0-9]*=.+$"
        expected = set(re.findall(fields, service.read_text(encoding="utf-8"), re.M))
        ini = re.findall(r"```ini\n(.*?)```", binary_doc.read_text(encoding="utf-8"), re.S)
        actual = set(re.findall(fields, "\n".join(ini), re.M))
        errors.extend(differences("systemd", expected, actual))
    elif required:
        for path in (service, binary_doc):
            if not path.is_file():
                errors.append(f"[systemd] 缺少 {path.name}")

    doc = DOCS_ROOT / "reference/config-file.md"
    if not doc.is_file():
        return errors  # 配置检查已报告缺页
    try:
        rows = contract_rows(parse_text(doc.read_text(encoding="utf-8")), ("命令或参数",))
        flags = {flag for row in rows for flag in re.findall(r"-+[\w-]+", row.get("命令或参数", ""))}
    except ValueError as error:
        return errors + [f"[cli] {error}"]
    for name, receiver, prefix in [("main", "flag", "-"), ("probe", "fs", "--")]:
        source = nsim_dir / f"cmd/nsim/{name}.go"
        if source.is_file():
            pattern = rf'^\s*{receiver}\.\w+Var\([^,]+,\s*"([^"]+)"'
            names = re.findall(pattern, source.read_text(encoding="utf-8"), re.M)
            actual = {item for item in flags if item.startswith("--") == (prefix == "--")}
            errors.extend(differences(name + "-flags", {prefix + item for item in names}, actual))
        elif required:
            errors.append(f"[{name}-flags] 缺少 cmd/nsim/{name}.go")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="在 astro build 后检查文档与跨仓一致性")
    parser.add_argument(
        "--require-nsim",
        action="store_true",
        help="必须执行跨仓对账。用 NSIM_DIR 指定 nsim 仓库，未指定时自动查找相邻仓库",
    )
    args = parser.parse_args()

    errors: list[str] = []
    errors.extend(check_md_no_mdx())
    errors.extend(check_images())
    errors.extend(check_dist_html())

    parity_errors, shared_count = check_bilingual_extension_parity()
    errors.extend(parity_errors)

    nsim_dir = find_nsim_repo()
    if nsim_dir is None:
        if args.require_nsim:
            errors.append("[nsim] --require-nsim 要求跨仓对账，请用 NSIM_DIR 指定 nsim 仓库")
            extra = "未找到 nsim 仓库，无法执行跨仓对账"
        else:
            extra = "未检测到相邻 nsim 仓库，已跳过跨仓对账"
    else:
        cross_errors = check_config_keys(nsim_dir)
        cross_errors.extend(check_api_scopes(nsim_dir))
        cross_errors.extend(check_compose_alignment(nsim_dir))
        required = args.require_nsim or bool(os.environ.get("NSIM_DIR", "").strip())
        cross_errors.extend(check_installation(nsim_dir, required=required))
        errors.extend(cross_errors)
        extra = (
            f"跨仓对账失败（{nsim_dir}）"
            if cross_errors
            else "跨仓对账已执行（双语配置键与默认值、API 权限、Docker Compose 与安装示例均通过）"
        )

    for err in errors:
        print(err, file=sys.stderr)

    status = "通过" if not errors else f"失败（{len(errors)} 项问题）"
    print(f"文档检查{status}（双语扩展名比对 {shared_count} 页；{extra}）")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
