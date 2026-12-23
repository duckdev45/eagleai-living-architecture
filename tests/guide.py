"""Check the generated front page: both tabs are there and every link resolves."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

OUTPUT = Path(__file__).resolve().parents[1] / "output"


class Home(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if "id" in attrs:
            self.ids.add(attrs["id"])


class FrontPageTest(unittest.TestCase):
    def test_front_page(self):
        home = Home()
        home.feed((OUTPUT / "index.html").read_text(encoding="utf-8"))
        self.assertTrue({"edt", "agent-core", "tab-edt", "tab-agent-core"} <= home.ids)
        for href in home.links:
            page, _, anchor = href.partition("#")
            self.assertTrue(not page or (OUTPUT / page).is_file(), href)
            self.assertTrue(page or anchor in home.ids, href)


if __name__ == "__main__":
    unittest.main()
