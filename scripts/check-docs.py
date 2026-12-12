#!/usr/bin/env python3
"""文档一致性与渲染回归检查（在 astro build 之后执行）。

检查项：
1. 所有 .md 文件不含未转义的 MDX import 或 Starlight JSX 组件标签；
2. 构建产物 dist/**/*.html 不含未渲染的 Starlight import 或原始 <Tabs>/<TabItem> 标签；
3. 当存在双语目录（如 src/content/docs/en/）时，同名页面的 .md/.mdx 扩展名保持一致；
4. 通过 NSIM_DIR 指定或自动找到相邻 nsim 仓库时，核对（--require-nsim 禁止跳过）：
   - config/config.example.yaml 全部配置键已覆盖在 reference/config-file.md；
   - internal/server/openapi/operations.gen.go 的 KnownScopes 已覆盖在 reference/api-scopes.md；
   - deploy/docker/docker-compose.yml 的核心字段与 guides/deploy/install-docker.md 一致。
"""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import sys


REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS_ROOT = REPO_ROOT / "src" / "content" / "docs"
DIST_ROOT = REPO_ROOT / "dist"

STARLIGHT_JSX_RE = re.compile(
    r"<(?:Tabs|TabItem|Aside|Steps|Card|CardGrid|LinkCard|Badge)\b"
)
MDX_IMPORT_RE = re.compile(r"^\s*import\s+.*\s+from\s+['\"]")
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")


def strip_frontmatter_and_fences(text: str) -> list[tuple[int, str]]:
    """返回去除 YAML frontmatter 与围栏代码块后的 (行号, 行内容) 列表。"""
    lines = text.splitlines()
    out: list[tuple[int, str]] = []
    idx = 0
    if lines and lines[0].strip() == "---":
        idx = 1
        while idx < len(lines) and lines[idx].strip() != "---":
            idx += 1
        idx += 1

    fence_char = ""
    fence_len = 0
    while idx < len(lines):
        line = lines[idx]
        stripped = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})", stripped)
        if m:
            marker = m.group(1)
            if not fence_char:
                fence_char = marker[0]
                fence_len = len(marker)
                idx += 1
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and stripped[len(marker):].strip() == "":
                fence_char = ""
                fence_len = 0
                idx += 1
                continue
        if not fence_char:
            out.append((idx + 1, line))
        idx += 1
    return out


def check_md_no_mdx() -> list[str]:
    errors: list[str] = []
    md_files = sorted(DOCS_ROOT.rglob("*.md"))
    for path in md_files:
        rel = path.relative_to(REPO_ROOT)
        text = path.read_text(encoding="utf-8")
        for lineno, line in strip_frontmatter_and_fences(text):
            if MDX_IMPORT_RE.match(line):
                errors.append(
                    f"[mdx-in-md] {rel}:{lineno} 包含 MDX import 语句，请将扩展名改为 .mdx"
                )
            without_inline = INLINE_CODE_RE.sub("", line)
            m = STARLIGHT_JSX_RE.search(without_inline)
            if m:
                errors.append(
                    f"[mdx-in-md] {rel}:{lineno} 包含未渲染的 Starlight 标签 {m.group(0)}，请将扩展名改为 .mdx"
                )
    return errors


def check_dist_html() -> list[str]:
    errors: list[str] = []
    if not DIST_ROOT.is_dir():
        return ["[dist] 未找到 dist/ 目录，请先运行 npm run build"]
    html_files = sorted(DIST_ROOT.rglob("*.html"))
    if not html_files:
        return ["[dist] dist/ 中没有任何 HTML 文件，请先运行 npm run build"]

    raw_patterns = [
        ("import { Tabs", re.compile(r"import\s*\{\s*Tabs\b")),
        (
            "Starlight component import",
            re.compile(
                r"from\s+(?:&#39;|&apos;|&quot;|&#x2018;|&#8216;|['\"‘“])@astrojs/starlight/components(?:&#39;|&apos;|&quot;|&#x2019;|&#8217;|['\"’”])"
            ),
        ),
        ("raw <Tabs> / <TabItem> tag", re.compile(r"<(?:Tabs|TabItem)(?:\s|>)")),
    ]
    for path in html_files:
        rel = path.relative_to(REPO_ROOT)
        html = path.read_text(encoding="utf-8")
        for label, pat in raw_patterns:
            if pat.search(html):
                errors.append(f"[dist-mdx-leak] {rel} 含未渲染的 {label}")
    return errors


def check_bilingual_extension_parity() -> tuple[list[str], int]:
    en_root = DOCS_ROOT / "en"
    if not en_root.is_dir():
        return [], 0

    primary: dict[str, str] = {}
    english: dict[str, str] = {}
    for path in DOCS_ROOT.rglob("*"):
        if not path.is_file() or path.suffix not in {".md", ".mdx"}:
            continue
        rel = path.relative_to(DOCS_ROOT)
        if rel.parts and rel.parts[0] == "en":
            sub = pathlib.Path(*rel.parts[1:])
            english[str(sub.with_suffix(""))] = path.suffix
        else:
            primary[str(rel.with_suffix(""))] = path.suffix

    shared = sorted(set(primary) & set(english))
    errors: list[str] = []
    for stem in shared:
        if primary[stem] != english[stem]:
            errors.append(
                f"[ext-parity] {stem}: 主文档为 {primary[stem]}，英文版 en/{stem} 为 {english[stem]}"
            )
    return errors, len(shared)


def find_nsim_repo() -> pathlib.Path | None:
    env_dir = os.environ.get("NSIM_DIR", "").strip()
    if env_dir:
        # 指定了路径就必须核对该版本，路径错误时不能回退到邻仓或跳过。
        return pathlib.Path(env_dir).expanduser()
    for cand in (REPO_ROOT.parent / "nsim", REPO_ROOT.parent.parent / "nsim"):
        if (cand / "config" / "config.example.yaml").is_file():
            return cand
    return None


def extract_example_config_keys(cfg_text: str) -> set[str]:
    """从 config.example.yaml 提取所有配置键（含注释中的示例条目）。"""
    keys: set[str] = set()
    for line in cfg_text.splitlines():
        m = re.match(r"^\s*([a-z][a-z0-9_]*)\s*:", line)
        if m:
            keys.add(m.group(1))

    in_example = False
    for line in cfg_text.splitlines():
        if "┌ 示例条目" in line:
            in_example = True
            continue
        if in_example:
            if not line.startswith("#"):
                in_example = False
                continue
            uncommented = line[2:] if line.startswith("# ") else line[1:]
            if uncommented.lstrip().startswith("#"):
                continue
            m = re.match(r"^\s*(?:-\s*)?([a-z][a-z0-9_]*)\s*:", uncommented)
            if m:
                keys.add(m.group(1))
    return keys


def extract_documented_code_tokens(md_text: str) -> set[str]:
    """提取 Markdown 中反引号与节标题中的配置键词元（支持 a.{b,c} 简写与点分层级）。"""
    tokens: set[str] = set()
    for heading in re.findall(r"^#{2,6}\s+(.+)$", md_text, re.M):
        for ident in re.findall(r"\b[a-z][a-z0-9_]*\b", heading):
            tokens.add(ident)
    for raw in re.findall(r"`([^`\n]+)`", md_text):
        item = raw.strip()
        tokens.add(item)
        brace = re.match(r"^([a-z0-9_.]+)\.\{([^}]+)\}$", item)
        if brace:
            prefix = brace.group(1)
            for part in brace.group(2).split(","):
                leaf = part.strip()
                if leaf:
                    tokens.add(f"{prefix}.{leaf}")
                    tokens.add(leaf)
            for seg in prefix.split("."):
                if seg:
                    tokens.add(seg)
            continue
        for seg in re.split(r"[./\s,]+", item):
            if seg:
                tokens.add(seg)
    return tokens


def check_config_keys(nsim_dir: pathlib.Path) -> list[str]:
    cfg_path = nsim_dir / "config" / "config.example.yaml"
    doc_path = DOCS_ROOT / "reference" / "config-file.md"
    if not cfg_path.is_file():
        return ["[config-keys] nsim 仓库缺少 config/config.example.yaml"]
    if not doc_path.is_file():
        return ["[config-keys] 缺少 src/content/docs/reference/config-file.md"]

    cfg_text = cfg_path.read_text(encoding="utf-8")
    cfg_keys = extract_example_config_keys(cfg_text)
    if not cfg_keys:
        return ["[config-keys] 无法从 config.example.yaml 解析配置键"]
    doc_text = doc_path.read_text(encoding="utf-8")
    missing = cfg_keys - extract_documented_code_tokens(doc_text)

    # 有独立二级标题的配置段还需在本节覆盖子键，避免用 recovery.disabled 抵掉 auto_update.disabled。
    sections = {}
    for section in re.split(r"^## ", doc_text, flags=re.M)[1:]:
        title, _, body = section.partition("\n")
        sections[title.strip()] = extract_documented_code_tokens(body)
    for block in re.split(r"(?=^[a-z][a-z0-9_]*:)", cfg_text, flags=re.M):
        name = block.partition(":")[0]
        if name in sections:
            absent = extract_example_config_keys(block) - {name} - sections[name] - missing
            missing.update(f"{name}.{key}" for key in absent)
    if not missing:
        return []
    return [
        f"[config-keys] reference/config-file.md 缺少 config.example.yaml 中的配置键：{', '.join(sorted(missing))}"
    ]


def check_api_scopes(nsim_dir: pathlib.Path) -> list[str]:
    ops_path = nsim_dir / "internal" / "server" / "openapi" / "operations.gen.go"
    doc_path = DOCS_ROOT / "reference" / "api-scopes.md"
    if not ops_path.is_file():
        return ["[api-scopes] nsim 仓库缺少 internal/server/openapi/operations.gen.go"]
    if not doc_path.is_file():
        return ["[api-scopes] 缺少 src/content/docs/reference/api-scopes.md"]

    ops_text = ops_path.read_text(encoding="utf-8")
    m = re.search(r"var\s+KnownScopes\s*=\s*\[\]string\{([^}]+)\}", ops_text)
    scopes = re.findall(r'"([^"]+)"', m.group(1)) if m else []
    if not scopes:
        return ["[api-scopes] 无法从 operations.gen.go 解析 KnownScopes"]
    doc_text = doc_path.read_text(encoding="utf-8")
    doc_code_spans = {s.strip() for s in re.findall(r"`([^`\n]+)`", doc_text)}
    missing = [s for s in scopes if s not in doc_code_spans]
    if not missing:
        return []
    return [
        f"[api-scopes] reference/api-scopes.md 缺少 KnownScopes 中的权限：{', '.join(missing)}"
    ]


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
        "network_mode": "",
        "cap_add": set(),
        "device_cgroup_rules": set(),
        "volumes": set(),
        "env_keys": set(),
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
                env_name = item.split("=", 1)[0].strip()
                if env_name:
                    result["env_keys"].add(env_name)  # type: ignore[union-attr]
            else:
                result[current_list].add(item)  # type: ignore[union-attr]
            continue

        current_list = None
        m = re.match(r"^([a-z_]+):\s*(.*)$", stripped)
        if not m:
            continue
        key, val = m.group(1), m.group(2)
        if key in {"image", "network_mode"}:
            result[key] = _normalize_compose_scalar(val)
        elif key in {"cap_add", "device_cgroup_rules", "volumes", "environment"}:
            current_list = key
            list_indent = indent
    return result


def check_compose_alignment(nsim_dir: pathlib.Path) -> list[str]:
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
    for key in ("image", "network_mode", "cap_add", "device_cgroup_rules", "volumes", "env_keys"):
        if truth[key] != doc_spec[key]:
            errors.append(
                f"[compose] install-docker.md 的 {key} 与 deploy/docker/docker-compose.yml 不一致："
                f"文档={doc_spec[key]!r}，真源={truth[key]!r}"
            )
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
        errors.extend(cross_errors)
        extra = (
            f"跨仓对账失败（{nsim_dir}）"
            if cross_errors
            else "跨仓对账已执行（配置键、API 权限、Docker Compose 均通过）"
        )

    for err in errors:
        print(err, file=sys.stderr)

    status = "通过" if not errors else f"失败（{len(errors)} 项问题）"
    print(f"文档检查{status}（双语扩展名比对 {shared_count} 页；{extra}）")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
