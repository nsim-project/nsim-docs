"""npm run test:scripts 可独立运行。设置 NSIM_DIR 后还会核对真实主仓。"""

from pathlib import Path
import re
from runpy import run_path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch


def load_checker(name):
    return SimpleNamespace(**run_path(str(Path(__file__).with_name(name + ".py"))))


docs = load_checker("check-docs")
links = load_checker("check-links")


class SyntheticContracts(unittest.TestCase):
    """公开 CI 无需主仓也要证明错误的默认值会被拦截。"""

    config = """
server:
  port: 6746
  debug: false
backup:
  interval_hours: 24
carrier_config:
  refresh_hours: 168
sip_gateway:
  rtp_port_min: 31000
  rtp_port_max: 31999
"""
    reference = """
## server

| 键 | 默认值 |
| --- | --- |
| port | 6746 |
| debug | false |

## backup

| 键 | 作用 | 默认值 |
| --- | --- | --- |
| interval_hours | 备份间隔（小时） | 24 |

## carrier_config

| 键 | 作用 | 默认值 |
| --- | --- | --- |
| refresh_hours | 更新周期（小时） | 168（7 天） |

## sip_gateway

| 键 | 默认值 |
| --- | --- |
| rtp_port_min、rtp_port_max | 31000、31999 |
"""

    def test_config_defaults(self):
        expected = docs.example_values(self.config)
        self.assertEqual(docs.check_config_reference(expected, self.reference), [])
        for before, after, key in [
            ("6746", "6789", "server.port"),
            ("false", "true", "server.debug"),
            ("备份间隔（小时）", "备份间隔（分钟）", "backup.interval_hours"),
            ("24", "24 分钟", "backup.interval_hours"),
            ("7 天", "8 天", "carrier_config.refresh_hours"),
            ("31000、31999", "31999、31000", "sip_gateway.rtp_port_min"),
        ]:
            with self.subTest(change=after):
                errors = docs.check_config_reference(expected, self.reference.replace(before, after))
                self.assertIn(key, "\n".join(errors))

    def test_default_from_yaml(self):
        expected = docs.example_values(self.config.replace("6746", "7000"))
        self.assertEqual(docs.check_config_reference(expected, self.reference.replace("6746", "7000")), [])
        self.assertIn("server.port", "\n".join(docs.check_config_reference(expected, self.reference)))

    def test_english_port(self):
        text = "## server\n\n| Key | Default |\n| --- | --- |\n| port | 6746 |"
        expected = {"server.port": 6746}
        self.assertEqual(docs.check_config_reference(expected, text, english=True), [])
        errors = docs.check_config_reference(expected, text.replace("6746", "6789"), english=True)
        self.assertIn("server.port", "\n".join(errors))


class Contracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nsim = docs.find_nsim_repo()
        if cls.nsim is None:
            raise unittest.SkipTest("跨仓回归测试需要设置 NSIM_DIR")
        cls.config = cls.nsim / "config/config.example.yaml"
        cls.reference = docs.DOCS_ROOT / "reference/config-file.md"
        cls.scopes = docs.DOCS_ROOT / "reference/api-scopes.md"

    def check(self, check, path, original, replacement):
        # 只替换检查器读到的内容，两个仓库中的示例和文档均保持原样。
        read = Path.read_text
        text = read(path, encoding="utf-8")
        self.assertIn(original, text)
        changed = text.replace(original, replacement, 1)
        with patch.object(Path, "read_text", lambda p, **kw: changed if p == path else read(p, **kw)):
            return "\n".join(check(self.nsim))

    def test_yaml_quoted_key(self):
        self.assertFalse(self.check(docs.check_config_keys, self.config, "  port:", '  "port":'))

    def test_changed_port_in_default_column(self):
        defaults = docs.example_values(self.config.read_text(encoding="utf-8"))
        port = defaults["server.port"]
        wrong = 6789 if port != 6789 else 6790
        for path in (self.reference, docs.DOCS_ROOT / "en/reference/config-file.md"):
            with self.subTest(path=path):
                errors = self.check(docs.check_config_keys, path, f"| `{port}` |", f"| `{wrong}` |")
                self.assertIn("[config-default] server.port", errors)
                errors = self.check(docs.check_config_keys, path, f"`{port}`", f"`{wrong}`")
                self.assertIn("[config-default] server.port 速查表", errors)

    def test_yaml_new_quoted_key(self):
        errors = self.check(docs.check_config_keys, self.config, "  port:", '  "extra_key": true\n  port:')
        self.assertIn("遗漏 server.extra_key", errors)

    def test_yaml_comment_blank_lines(self):
        for name in ("devices", "readers"):
            header = f"# {name}:\n"
            self.assertFalse(self.check(docs.check_config_keys, self.config, header, header + "\n#\n"))
        errors = self.check(docs.check_config_keys, self.config, "#     parity:",
                            "\n#     'new_field': true\n#     parity:")
        self.assertIn("遗漏 devices[].new_field", errors)

    def test_optional_table_pipes(self):
        for path, checker in [(self.reference, docs.check_config_keys), (self.scopes, docs.check_api_scopes),
                              (self.reference, docs.check_installation)]:
            text = path.read_text(encoding="utf-8")
            changed = re.sub(r"^\| (.*) \|$", r"\1", text, flags=re.M)
            self.assertNotEqual(changed, text)
            self.assertFalse(self.check(checker, path, text, changed))

    def test_headers(self):
        self.assertFalse(self.check(docs.check_api_scopes, self.scopes, "| scope |", "| `scope` |"))
        self.assertFalse(self.check(docs.check_config_keys, self.reference, "| 键 |", "| `键` |"))
        errors = self.check(docs.check_api_scopes, self.scopes, "| operationId |", "| 操作 |")
        self.assertEqual(len(errors.splitlines()), 1)
        self.assertIn("契约表", errors)

    def test_examples(self):
        row = "| `sendSms` | `sms:send` | 是 |"
        valid = "| sendSms | sms:send | 是 |"
        self.assertFalse(self.check(docs.check_api_scopes, self.scopes, row, valid))
        for invalid in (row.replace("`sendSms`", "sendSms").replace("是", "否"), valid.replace("sms:send", "sms:read"),
                        valid.replace("sendSms", ""), valid.replace("是", ""), valid.replace("sms:send", "")):
            with self.subTest(row=invalid):
                self.assertIn("[api-example]", self.check(docs.check_api_scopes, self.scopes, row, invalid))

    def test_recording_and_call_confirmation(self):
        for operation, flag in (("deleteRecording", "否"), ("deleteCallContent", "是")):
            row = f"| `{operation}` | `voice:write` | {flag} |"
            wrong = row.replace(flag, "是" if flag == "否" else "否")
            self.assertIn(f"[api-example] {operation}", self.check(docs.check_api_scopes, self.scopes, row, wrong))

    def test_scope_groups(self):
        device, card = "`device:read` / `device:write`", "`card:read` / `card:write`"
        text = self.scopes.read_text(encoding="utf-8")
        swapped = text.replace(device, "PLACEHOLDER").replace(card, device).replace("PLACEHOLDER", card)
        self.assertEqual(self.check(docs.check_api_scopes, self.scopes, text, swapped).count("权限域"), 2)

    def test_prose(self):
        heading = "## 审计"
        address = heading + "\n\n地址示例为 `host:port`，也可用 `server:port`。"
        self.assertFalse(self.check(docs.check_api_scopes, self.scopes, heading, address))
        errors = self.check(docs.check_api_scopes, self.scopes, heading, heading + "\n\n需要 `sms:obsolete` 权限。")
        self.assertIn("未知权限 sms:obsolete", errors)

    def test_compose_diagnostics(self):
        path = docs.DOCS_ROOT / "guides/deploy/install-docker.md"
        errors = self.check(docs.check_compose_alignment, path, "TZ=Asia/Shanghai", "TZ=example_value")
        self.assertIn("TZ", errors)
        self.assertNotIn("example_value", errors)
        self.assertNotIn("Asia/Shanghai", errors)

    def test_required_files(self):
        missing = {"nsim.service", "main.go", "probe.go", "install-binary.md"}
        is_file = Path.is_file
        with patch.object(Path, "is_file", lambda p: p.name not in missing and is_file(p)):
            errors = "\n".join(docs.check_installation(self.nsim, required=True))
        for name in missing:
            self.assertIn(name, errors)


class Images(unittest.TestCase):
    def test_markdown(self):
        text = """- 图片

    ![列表](images/a(b).png)

<!-- ![](hidden.png) <img src="hidden.png" /> -->

`![示例](ignored.png)`

![引用][pic]

[pic]: images/image.png
"""
        self.assertEqual(list(docs.image_urls(docs.parse_text(text))), ["images/a(b).png", "images/image.png"])

    def test_mdx(self):
        text = """import screen from './images/shot.png'

{/* ![](hidden.png) */}

<img src={'./images/page.png'} />
"""
        self.assertEqual(list(docs.image_urls(docs.parse_text(text, "mdx"))),
                         ["./images/shot.png", "./images/page.png"])


class Typography(unittest.TestCase):
    def test_md_and_mdx(self):
        cli = docs.REPO_ROOT / "node_modules/.bin/autocorrect"
        for ext in ("md", "mdx"):
            with self.subTest(extension=ext), TemporaryDirectory() as tmp:
                path = Path(tmp) / f"spacing.{ext}"
                for line, code in [("中文 English 混排", 0), ("中文English混排", 1)]:
                    path.write_text(line + "\n", encoding="utf-8")
                    result = subprocess.run([cli, "--lint", tmp], cwd=docs.REPO_ROOT,
                                            capture_output=True, encoding="utf-8")
                    output = result.stdout + result.stderr
                    self.assertEqual(result.returncode, code, output)
                    if code:
                        self.assertIn(path.name, output)


class Links(unittest.TestCase):
    def check_page(self, html):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index.html").write_text(html, encoding="utf-8")
            (root / "ok.webp").touch()
            count, errors = links.check_links(root)
        self.assertEqual(count, 1)
        return errors

    def test_browser_fragments(self):
        fragments = ["top", "TOP", ":~:text=match", "ok:~:text=match", "missing:~:text=match"]
        html = '<p id="ok">match</p>' + "".join(f'<a href="#{f}">link</a>' for f in fragments)
        errors = self.check_page(html)
        self.assertEqual(len(errors), 1)
        self.assertIn("缺少锚点 #missing", errors[0])

    def test_src(self):
        html = '<img src="./ok.webp?v=2"><script src="/missing.js"></script><img src="//example.org/a">'
        errors = self.check_page(html)
        self.assertEqual(len(errors), 1)
        self.assertIn("/missing.js", errors[0])
        self.assertIn("src 为空", self.check_page('<img src="">')[0])

    def test_srcset(self):
        for candidates in ("missing.webp", "ok.webp 1x,missing.webp 2x",
                           "data:image/png;base64,AAAA 1x, missing.webp 2x, /ok.webp 3x",
                           "ok.webp, missing.webp 640w"):
            with self.subTest(candidates=candidates):
                errors = self.check_page(f'<source srcset="{candidates}"><img src="/ok.webp">')
                self.assertEqual(len(errors), 1)
                self.assertIn("missing.webp", errors[0])

    def test_duplicate_anchors(self):
        anchor = '<a id="same" name="same"></a>'
        self.assertEqual(self.check_page(anchor), [])
        self.assertIn("重复锚点 #same", self.check_page(anchor + '<p id="same"></p>')[0])

    def test_invalid_encoding(self):
        for attr in ('src="bad%ZZ"', 'srcset="bad%FF 1x"', 'href="#bad%"'):
            with self.subTest(attr=attr):
                self.assertIn("地址错误", self.check_page(f"<a {attr}></a>")[0])


if __name__ == "__main__":
    unittest.main()
