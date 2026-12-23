"""复审回归用例。设置 NSIM_DIR 后运行 python3 -I scripts/test_check_docs.py。"""

from pathlib import Path
import re
from runpy import run_path
from types import SimpleNamespace
import unittest
from unittest.mock import patch


def load_checker(name):
    return SimpleNamespace(**run_path(str(Path(__file__).with_name(name + ".py"))))


docs = load_checker("check-docs")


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


class Links(unittest.TestCase):
    def test_browser_fragments(self):
        links = load_checker("check-links")
        fragments = ["top", "TOP", ":~:text=match", "ok:~:text=match", "missing:~:text=match"]
        html = '<p id="ok">match</p>' + "".join(f'<a href="#{f}">link</a>' for f in fragments)
        root = Path("site")
        with patch.object(Path, "rglob", return_value=[root / "index.html"]), \
                patch.object(Path, "is_file", return_value=True), patch.object(Path, "read_text", return_value=html):
            count, errors = links.check_links(root)
        self.assertEqual(count, 1)
        self.assertEqual(len(errors), 1)
        self.assertIn("缺少锚点 #missing", errors[0])


if __name__ == "__main__":
    unittest.main()
