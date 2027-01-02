"""The two interfaces: the new one and the classic one (web-classic holds only the files that differ)."""
import json
import re
import unittest
from unittest import mock

from wtftd import server
from wtftd.paths import CLASSIC, WEB


def serve(ui, rel):
    with mock.patch.object(server.STATE, "settings", lambda: {"ui": ui} if ui else {}):
        return server.page_file(rel)


class Interface(unittest.TestCase):
    def test_each_choice_gets_its_page(self):
        self.assertEqual(serve("classic", "index.html"), CLASSIC / "index.html")
        self.assertEqual(serve("new", "index.html"), WEB / "index.html")
        for ui in (None, "other"):
            self.assertEqual(serve(ui, "index.html"), (WEB if server.UIS[0] == "new" else CLASSIC) / "index.html")

    def test_shared_files_come_from_web(self):
        self.assertEqual(serve("classic", "ui-switch.js"), WEB / "ui-switch.js")
        self.assertIsNone(serve("classic", "../wtftd/server.py"))

    def test_every_file_of_both_pages_exists(self):
        for ui in server.UIS:
            page = serve(ui, "index.html").read_text(encoding="utf-8")
            for src in re.findall(r'(?:src|href)="([\w./-]+\.(?:js|css|svg|png|ico|webmanifest))(?:\?[^"]*)?"', page):
                self.assertTrue(serve(ui, src).is_file(), f"{ui}: {src}")
            self.assertIsNone(re.search(r"<script(?![^>]*\bsrc=)|\son\w+=", page), ui)  # the CSP would block it

    def test_both_lead_to_the_other_one(self):
        for ui, other in (("new", "classic"), ("classic", "new")):
            self.assertIn(f'data-ui="{other}"', serve(ui, "index.html").read_text(encoding="utf-8"))
            words = json.loads(serve(ui, "locales/en.json").read_text(encoding="utf-8"))
            self.assertIn(f"ui.to.{other}", words)

    def test_the_classic_one_announces_the_new_one_in_every_language(self):
        self.assertIn("uiNews();", (CLASSIC / "app.js").read_text(encoding="utf-8"))
        for f in (CLASSIC / "locales").glob("??.json"):
            words = json.loads(f.read_text(encoding="utf-8"))
            for k in ("title", "sub", "try", "later"):
                self.assertTrue(words.get(f"ui.news.{k}"), f"{f.name}: {k}")

    def test_the_apps_carry_both(self):
        for name in ("build_exe.bat", "build_app.sh", "build_linux.sh"):
            self.assertIn("web-classic", (WEB.parent / name).read_text(encoding="utf-8"), name)


if __name__ == "__main__":
    unittest.main()
