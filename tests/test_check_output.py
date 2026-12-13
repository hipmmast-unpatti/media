import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_output  # noqa: E402


def _write_minimal_valid_site(out_dir: pathlib.Path, base_url: str = "https://example.test/sub/") -> None:
    (out_dir / "robots.txt").write_text(
        "User-agent: *\nDisallow: /admin/\nDisallow: /tulis/\n", encoding="utf-8"
    )
    (out_dir / "sitemap.xml").write_text(
        f"<urlset><url><loc>{base_url}</loc></url></urlset>", encoding="utf-8"
    )
    (out_dir / "index.html").write_text(
        f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>HIPMMAST Media</title>
  <meta name="description" content="Media mahasiswa">
</head>
<body>
  <h1>Beranda</h1>
  <a href="{base_url}">Beranda</a>
</body>
</html>
""",
        encoding="utf-8",
    )


class CheckOutputTestCase(unittest.TestCase):
    def test_valid_subpath_site_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            _write_minimal_valid_site(out)
            errors = check_output.check_output_dir(out, "https://example.test/sub/")
            self.assertEqual(errors, [])

    def test_rejects_forbidden_markers_broken_links_and_escaping_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            _write_minimal_valid_site(out)
            (out / "bad.html").write_text(
                """<!DOCTYPE html>
<html lang="en">
<head>
  <title>Bad</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body>
  <a href="/outside">Root</a>
  <a href="#">Empty</a>
  <img src="https://example.test/sub/missing.png">
  <script>el.innerHTML = 'x'; fetch('/x');</script>
</body>
</html>
""",
                encoding="utf-8",
            )
            errors = check_output.check_output_dir(out, "https://example.test/sub/")
            joined = "\n".join(errors)
            self.assertIn("cdn.tailwindcss.com", joined)
            self.assertIn("innerHTML", joined)
            self.assertIn("fetch(", joined)
            self.assertIn("href='#'", joined)
            self.assertIn("keluar dari base path", joined)
            self.assertIn("lang=\"id\"", joined)
            self.assertIn("tepat 1 <h1>", joined)
            self.assertIn("tanpa alt", joined)

    def test_excludes_admin_and_tulis_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            _write_minimal_valid_site(out)
            for name in ("admin", "tulis"):
                directory = out / name
                directory.mkdir()
                (directory / "index.html").write_text(
                    "<script>fetch('https://api.github.com')</script>", encoding="utf-8"
                )
            errors = check_output.check_output_dir(out, "https://example.test/sub/")
            self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
