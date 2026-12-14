import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS_DIR = ROOT / "static" / "js"

EXPECTED_FILES = [
    "bookmarks.js",
    "header.js",
    "saved.js",
    "share.js",
    "progress.js",
    "author-space.js",
    "checklist.js",
]

FORBIDDEN_PATTERNS = [
    (re.compile(r"\binnerHTML\b"), "innerHTML"),
    (re.compile(r"\bouterHTML\b"), "outerHTML"),
    (re.compile(r"\binsertAdjacentHTML\b"), "insertAdjacentHTML"),
    (re.compile(r"\bdocument\.write\b"), "document.write"),
    (re.compile(r"\beval\s*\("), "eval("),
    (re.compile(r"\bnew\s+Function\b"), "new Function"),
    (re.compile(r"\bfetch\s*\("), "fetch("),
    (re.compile(r"\bXMLHttpRequest\b"), "XMLHttpRequest"),
    (re.compile(r"""on(?:click|load|error|change|submit|input)\s*="""), "inline handler"),
]

URL_RE = re.compile(r"""https?://[^\s'"`]+""")
ALLOWED_XMLNS = {"http://www.w3.org/2000/svg"}


class StaticJsTestCase(unittest.TestCase):
    def test_expected_js_files_exist(self) -> None:
        for name in EXPECTED_FILES:
            path = JS_DIR / name
            self.assertTrue(path.is_file(), f"Missing JS module: {path}")

    def test_no_forbidden_patterns_or_external_urls(self) -> None:
        for name in EXPECTED_FILES:
            path = JS_DIR / name
            text = path.read_text(encoding="utf-8")
            for pattern, label in FORBIDDEN_PATTERNS:
                self.assertIsNone(
                    pattern.search(text),
                    f"Forbidden pattern '{label}' found in {name}",
                )
            for match in URL_RE.finditer(text):
                url = match.group(0)
                self.assertIn(
                    url,
                    ALLOWED_XMLNS,
                    f"Unexpected external URL '{url}' found in {name}",
                )

    def test_local_storage_wrapped_in_try_catch(self) -> None:
        for name in EXPECTED_FILES:
            path = JS_DIR / name
            text = path.read_text(encoding="utf-8")
            if "localStorage" in text:
                self.assertRegex(
                    text,
                    re.compile(r"try\s*\{[^}]*localStorage", re.DOTALL),
                    f"localStorage in {name} must be wrapped in try/catch",
                )


if __name__ == "__main__":
    unittest.main()
