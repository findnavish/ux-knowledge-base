from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

import build


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.add(attributes["id"])
        for key in ("href", "src"):
            if key in attributes:
                self.links.append(attributes[key])


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.notes = build.load_notes(build.ROOT / "content" / "notes")

    def test_build_keeps_links_inside_project_site(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            build.build(root)
            for path in root.rglob("*.html"):
                parser = Links()
                parser.feed(path.read_text(encoding="utf-8"))
                for link in parser.links:
                    parts = urlsplit(link)
                    if parts.scheme or parts.netloc:
                        continue
                    self.assertFalse(parts.path.startswith("/"), link)
                    target = (path.parent / unquote(parts.path)).resolve()
                    self.assertTrue(target.is_relative_to(root.resolve()), link)
                    if target.is_dir():
                        target = target / "index.html"
                    self.assertTrue(target.is_file(), f"{path}: {link}")
                    if parts.fragment:
                        destination = Links()
                        destination.feed(target.read_text(encoding="utf-8"))
                        self.assertIn(parts.fragment, destination.ids)

    def test_note_credits_source_and_labels_interpretation(self):
        for note in self.notes:
            html = build.render_note(note)
            self.assertIn(note["source"]["url"], html)
            self.assertIn("Source synthesis", html)
            self.assertIn("Our application", html)
            self.assertIn(note["reviewed"], html)

    def test_content_is_escaped_in_pages_and_search_attributes(self):
        note = deepcopy(self.notes[0])
        note["title"] = 'Unsafe <script>alert("x")</script>'
        note["sections"][0]["paragraphs"] = ["<img src=x onerror=alert(1)>"]
        for html in (build.render_note(note), build.render_index([note])):
            self.assertNotIn("<script>alert", html)
            self.assertNotIn("<img src=x", html)
            self.assertIn("&lt;script&gt;", html)

    def test_rejects_duplicate_slugs_unsafe_urls_and_unlabeled_sections(self):
        for mutation in ("duplicate", "url", "kind", "slug"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temporary:
                note = deepcopy(self.notes[0])
                if mutation == "url":
                    note["source"]["url"] = "javascript:alert(1)"
                elif mutation == "kind":
                    note["sections"][0]["kind"] = "unverified"
                elif mutation == "slug":
                    note["slug"] = "../../outside"
                folder = Path(temporary)
                (folder / "note.json").write_text(json.dumps(note), encoding="utf-8")
                if mutation == "duplicate":
                    (folder / "duplicate.json").write_text(json.dumps(note), encoding="utf-8")
                with self.assertRaises(ValueError):
                    build.load_notes(folder)


if __name__ == "__main__":
    unittest.main()
