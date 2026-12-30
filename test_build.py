import tempfile
import unittest
from pathlib import Path
from build import plan


class TestPlan(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "input.csv"
        for name in ("a", "b"):
            (self.root / name).mkdir()
            (self.root / name / "index.html").write_text(name)

    def run_plan(self, body, permanent=False):
        self.src.write_text("source,target,kind\n" + body, encoding="utf-8-sig")
        return plan(self.src, self.root, permanent)

    def test_example(self):
        self.assertEqual(len(plan("routes.csv", "public")), 2)

    def test_many_to_one(self):
        rules = self.run_plan("/one/,/a/,revised\n/two/,/a/,archive")
        self.assertEqual([r["type"] for r in rules], [302, 302])

    def test_permanent(self):
        self.assertEqual(self.run_plan("/one/,/a/,archive", True)[0]["type"], 301)

    def test_reject(self):
        for body in ("", "/x/,/missing/,archive", "/a/,/a/,archive",
                     "/x/,/a/,archive\n/x/,/b/,archive",
                     "/x/,/a/,archive\n/a/,/b/,archive",
                     "/?p=1,/a/,archive", "/x/,https://example.org/,archive",
                     "/x/,/../a/,archive", "/**,/a/,archive", "/x/,/a/,typo"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                self.run_plan(body)


if __name__ == "__main__":
    unittest.main()