"""Check the generated landing page on a disposable architecture checkout."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

OUTPUT = Path(__file__).resolve().parents[1] / "output"


class Home(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
        self.routes = {}
        self.commands = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for name, prefix in (("data-page", "tab-"), ("data-task", "task-")):
            if name in attrs:
                self.routes[attrs[name]] = prefix + attrs[name]
        if tag == "div" and attrs.get("class") == "snippet":
            self.commands.append("")

    def handle_data(self, data):
        if "runner/air.py run " in data:
            self.commands[-1] = data


class GuideTest(unittest.TestCase):
    def setUp(self):
        self.home = Home()
        self.home.feed((OUTPUT / "index.html").read_text(encoding="utf-8"))

    def test_navigation(self):
        self.assertTrue({"guide", "runner", "wip", "now"} <= self.home.routes.keys())
        self.assertTrue(set(self.home.routes.values()) <= self.home.ids)
        for href in self.home.links:
            if href.startswith("#"):
                self.assertIn(href[1:], self.home.routes)
            else:
                self.assertTrue((OUTPUT / href.split("#")[0]).is_file(), href)

    def test_local_examples(self):
        examples = [cmd for cmd in self.home.commands if cmd]
        self.assertEqual(len(set(examples)), 6)
        for cmd in examples:
            self.assertIn("run journeys/", cmd)
            self.assertTrue(cmd.endswith("--env env/eval-synthetic.json"))


if __name__ == "__main__":
    unittest.main()
