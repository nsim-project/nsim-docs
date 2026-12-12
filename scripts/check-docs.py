#!/usr/bin/env python3
"""离线检查源文档、渲染结果及可选的 nSIM 跨仓契约。"""

from __future__ import annotations

import argparse
from html import unescape
from html.parser import HTMLParser
import os
from pathlib import Path
import re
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


def image_urls(text):
    """解析正文里的行内及引用式图片、MDX 导入和 HTML 图片属性。"""
    definitions = {k.casefold(): v for k, v in re.findall(r"(?m)^\s*\[([^\]]+)\]:\s*<?([^>\s]+)", text)}
    for match in re.finditer(r"!\[([^\]]*)\](?:\(\s*(?:<([^>]+)>|([^\s)]+))|\[([^\]]*)\])?", text):
        alt, angled, inline, label = match.groups()
        ref = angled or inline or definitions.get((label or alt).casefold())
        if ref:
            yield ref
        elif label is not None:
            yield ""
    for url in re.findall(r"""(?m)^\s*import\s+(?:[^;'\"]*?\s+from\s+)?['"]([^'"]+)['"]""", text):
        if Path(urlsplit(url).path).suffix.lower() in IMAGE_SUFFIXES:
            yield url
    for tag in re.findall(r"<(?:img|image|source)\b[^>]*>", text, re.I):
        for name, _, value in re.findall(r"""\b(src|srcset)\s*=\s*\{?\s*(['"])(.*?)\2""", tag, re.I | re.S):
            if name.lower() == "src":
                yield value
            elif not value.startswith("data:"):
                for part in value.split(","):
                    if part.strip():
                        yield part.split()[0]


def check_images():
    errors, used = [], set()
    for path in documents():
        for url in image_urls(prose(path.read_text(encoding="utf-8"))):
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
    """读取示例使用的块映射、空列表及注释中的列表条目，不依赖注释标题。"""
    values = {}
    parents = []
    example = False
    for line in text.splitlines():
        if line.startswith("#"):
            line = line.removeprefix("#").removeprefix(" ")
            if re.fullmatch(r"(devices|readers):\s*", line):
                example = True
            elif not example or not line.startswith(" "):
                continue
        else:
            example = False
        match = re.match(rf"^( *)(?:- +)?({KEY}):(?:\s+(.*))?$", line.rstrip())
        if not match:
            continue
        indent = match.start(2)
        while parents and parents[-1][0] >= indent:
            parents.pop()
        key = match[2]
        path = ".".join([name for _, name in parents] + [key])
        value = (match[3] or "").partition("#")[0].strip()
        if value or path in ARRAYS:
            values[path] = value.strip("\"'")
        if not value or path in ARRAYS:
            parents.append((indent, key + "[]" if path in ARRAYS else key))
    return values


def expand_key(name):
    group = re.fullmatch(r"(.+)\.\{([^{}]+)\}", name)
    if group:
        for item in group[2].split(","):
            yield group[1] + "." + item.strip()
    else:
        yield name


def documented_values(text):
    """章节提供命名空间，只读取键列。速查、正文、默认值中的同名词不能抵消漏项。"""
    values = {}
    sections = []
    for line in text.splitlines():
        if line.startswith("## "):
            sections = re.split(r"\s+与\s+", line[3:].strip().strip("`"))
            if not all(re.fullmatch(KEY, name) for name in sections):
                sections = []
            for name in sections:
                if name in ARRAYS or name.startswith("ignored_"):
                    values[name] = ""
            continue
        if not sections or not line.startswith("|"):
            continue
        cells = line.split("|")
        for span in re.findall(r"`([^`]+)`", cells[1]):
            for key in expand_key(span):
                if len(sections) == 1 and key.split(".")[0].removesuffix("[]") not in sections:
                    key = sections[0] + "." + key
                key = re.sub(r"^(devices|readers)\.", r"\1[].", key)
                values[key] = cells[3].strip(" `") if len(cells) > 3 else ""
    return values


def differences(label, expected, actual):
    errors = []
    for title, names in [("遗漏", expected - actual), ("多余或过期", actual - expected)]:
        if names:
            errors.append(f"[{label}] {title} {'、'.join(sorted(names))}")
    return errors


def check_config_keys(nsim_dir):
    cfg = nsim_dir / "config/config.example.yaml"
    doc = DOCS_ROOT / "reference/config-file.md"
    if not cfg.is_file() or not doc.is_file():
        return ["[config-keys] 缺少 config.example.yaml 或 reference/config-file.md"]
    expected = example_values(cfg.read_text(encoding="utf-8"))
    actual = documented_values(doc.read_text(encoding="utf-8"))
    if not expected:
        return ["[config-keys] 无法解析示例配置"]
    errors = differences("config-keys", expected.keys(), actual.keys())
    profile = "vowifi.device_profile.profile"
    if profile in expected and expected[profile] != actual.get(profile):
        errors.append(f"[config-default] {profile} 默认机型不一致")
    return errors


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
    text = doc.read_text(encoding="utf-8")
    table = set()
    errors = []
    # operationId 由生成代码中的常量映射到各接口，不能从方法名猜危险位。
    ids = dict(re.findall(r'^\s*(Op\w+)\s*=\s*"([^"]+)"', source, re.M))
    operations = {}
    for op, scopes, danger in re.findall(
        r'ID: (Op\w+), [^\n]*?Scopes: \[\]string\{([^}]*)\}, Danger: (true|false)', source
    ):
        if op in ids:
            operations[ids[op]] = (set(re.findall(r'"([^"]+)"', scopes)), danger == "true")
    scope_table = examples = False
    for line in text.splitlines():
        if not line.startswith("|"):
            scope_table = examples = False
            continue
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) < 4:
            continue
        if cells[2] == "scope" or cells[1] == "operationId":
            scope_table = cells[2] == "scope"
            examples = cells[1] == "operationId"
            continue
        if examples and cells[1].startswith("`"):
            op = cells[1].strip("`")
            grants = set(re.findall(r"`([^`]+)`", cells[2]))
            if cells[3] not in {"是", "否"} or operations.get(op) != (grants, cells[3] == "是"):
                errors.append(f"[api-example] {op} 的权限或危险标记不一致")
        if not scope_table:
            continue
        names = re.findall(r"`([^`]+)`", cells[2])
        if len({name.partition(":")[0] for name in names}) > 1:
            errors.append(f"[api-scopes] {cells[1]} 的权限域不一致")
        table.update(names)
    errors.extend(differences("api-scopes", expected, table))
    # 权限表之外的调用示例也不能引用已删除的 scope。
    for name in sorted(set(re.findall(rf"`({KEY}:{KEY})`", text)) - expected - table):
        errors.append(f"[api-scopes] 正文引用了未知权限 {name}")
    return errors


def _normalize_compose_scalar(val: str) -> str:
    val = val.split("#", 1)[0].strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in {"'", '"'}:
        val = val[1:-1]
    m = re.match(r"^\$\{[A-Za-z0-9_]+:-([^}]+)\}$", val)
    if m:
        return m.group(1)
    return val


def parse_compose_nsim_service(yaml_text: str) -> dict[str, object]:
    """无第三方依赖解析 docker-compose.yml 中 services.nsim 的关键字段。"""
    result: dict[str, object] = {
        "image": "",
        "container_name": "",
        "restart": "",
        "driver": "",
        "max-size": "",
        "max-file": "",
        "network_mode": "",
        "cap_add": set(),
        "device_cgroup_rules": set(),
        "volumes": set(),
        "environment": set(),
    }
    in_nsim = False
    nsim_indent = -1
    current_list: str | None = None
    list_indent = -1

    for raw_line in yaml_text.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        stripped = raw_line.strip()

        if not in_nsim:
            if stripped == "nsim:":
                in_nsim = True
                nsim_indent = indent
            continue

        if indent <= nsim_indent:
            break

        if current_list and indent > list_indent and stripped.startswith("- "):
            item = _normalize_compose_scalar(stripped[2:])
            if current_list == "environment":
                name, _, value = item.partition("=")
                if name:
                    result["environment"].add((name, _normalize_compose_scalar(value)))  # type: ignore[union-attr]
            else:
                result[current_list].add(item)  # type: ignore[union-attr]
            continue

        current_list = None
        m = re.match(r"^([a-z_-]+):\s*(.*)$", stripped)
        if not m:
            continue
        key, val = m.group(1), m.group(2)
        if key in result and isinstance(result[key], str):
            result[key] = _normalize_compose_scalar(val)
        elif key in {"cap_add", "device_cgroup_rules", "volumes", "environment"}:
            current_list = key
            list_indent = indent
    return result


def check_compose_alignment(nsim_dir: Path) -> list[str]:
    compose_path = nsim_dir / "deploy" / "docker" / "docker-compose.yml"
    doc_path = DOCS_ROOT / "guides" / "deploy" / "install-docker.md"
    if not compose_path.is_file():
        return ["[compose] nsim 仓库缺少 deploy/docker/docker-compose.yml"]
    if not doc_path.is_file():
        return ["[compose] 缺少 src/content/docs/guides/deploy/install-docker.md"]

    doc_text = doc_path.read_text(encoding="utf-8")
    blocks = re.findall(r"```yaml\n(.*?)```", doc_text, re.S)
    doc_compose_raw = next((b for b in blocks if "services:" in b and "nsim:" in b), None)
    if not doc_compose_raw:
        return ["[compose] guides/deploy/install-docker.md 未找到 services.nsim YAML 代码块"]

    truth = parse_compose_nsim_service(compose_path.read_text(encoding="utf-8"))
    doc_spec = parse_compose_nsim_service(doc_compose_raw)

    errors: list[str] = []
    for key in truth:
        if truth[key] != doc_spec[key]:
            errors.append(
                f"[compose] install-docker.md 的 {key} 与 deploy/docker/docker-compose.yml 不一致："
                f"文档={doc_spec[key]!r}，真源={truth[key]!r}"
            )
    return errors


def check_installation(nsim_dir):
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

    doc = DOCS_ROOT / "reference/config-file.md"
    if not doc.is_file():
        return errors  # 配置检查已报告缺页
    rows = re.findall(r"^\|\s*(`-+[^|]+)\|", doc.read_text(encoding="utf-8"), re.M)
    flags = set(re.findall(r"`(-+[\w-]+)", "\n".join(rows)))
    for name, receiver, prefix in [("main", "flag", "-"), ("probe", "fs", "--")]:
        source = nsim_dir / f"cmd/nsim/{name}.go"
        if source.is_file():
            pattern = rf'^\s*{receiver}\.\w+Var\([^,]+,\s*"([^"]+)"'
            names = re.findall(pattern, source.read_text(encoding="utf-8"), re.M)
            actual = {item for item in flags if item.startswith("--") == (prefix == "--")}
            errors.extend(differences(name + "-flags", {prefix + item for item in names}, actual))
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
        cross_errors.extend(check_installation(nsim_dir))
        errors.extend(cross_errors)
        extra = (
            f"跨仓对账失败（{nsim_dir}）"
            if cross_errors
            else "跨仓对账已执行（配置键、API 权限、Docker Compose 与安装示例均通过）"
        )

    for err in errors:
        print(err, file=sys.stderr)

    status = "通过" if not errors else f"失败（{len(errors)} 项问题）"
    print(f"文档检查{status}（双语扩展名比对 {shared_count} 页；{extra}）")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
