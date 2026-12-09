"""Contract coverage for the Thrax guide before and after editorial staging."""
from datetime import date
import unittest

import daily_editorial as editorial
from editorial_originality_v1 import validate as validate_originality
from step_guide_maps_v1 import render_for


IDENT = "gta-vi-thrax-andrew-node-no-flusher"


class ThraxEditorialTests(unittest.TestCase):
    def setUp(self):
        self.row = next(r for r in editorial.snapshot(editorial.QUEUE) if r["id"] == IDENT)
        self.route = editorial.path_for(self.row)

    def test_scoped_guide_and_independent_evidence(self):
        editorial.review(self.row, date.fromisoformat(self.row["verified"]))
        validate_originality(self.row, [s["evidence"] for s in self.row["sources"]])
        self.assertEqual(self.row["status"], "Community")
        self.assertIsNone(self.row["cover"])
        self.assertIn("10 tag", self.row["answer"])
        self.assertIn("70.000 GTA$", self.row["answer"])
        self.assertIn("15 tag", self.row["sections"][0]["text"])
        self.assertIn("The Final Flush", self.row["sections"][2]["title"])

    def test_original_video_links_and_property_map_only(self):
        steps = self.row["procedure"]["steps"]
        urls = {source["url"] for source in self.row["sources"]}
        for number, step in enumerate(steps, 1):
            self.assertIn("https://www.youtube.com/watch?v=" + step["video_ref"]["id"], urls)
            self.assertNotIn("<iframe", editorial.step_video(step))
            html = render_for(self.route, number, step["action"])
            if number == 5:
                self.assertIn('data-open-gta-guide-map="standout-vehicle-049"', html)
                self.assertIn('data-map-precision="place"', html)
                self.assertIn("Centra", html)
                self.assertNotIn("<iframe", html)
            else:
                self.assertEqual("", html)
        self.assertIn("t=498s", editorial.step_video(steps[-1]))

    def test_staged_article_static_contract(self):
        page = editorial.ROOT / self.route / "index.html"
        if not page.exists():
            self.skipTest("Stage the reviewed guide and build to verify the generated page")
        source = page.read_text(encoding="utf-8")
        self.assertIn(f'<link rel="canonical" href="{editorial.BASE}{self.route}"', source)
        self.assertIn(editorial.BASE + self.route, (editorial.ROOT / "sitemap.xml").read_text())
        self.assertIn('data-editorial-step="5"', source)
        self.assertEqual(source.count('data-open-gta-guide-map="standout-vehicle-049"'), 1)
        self.assertNotIn("<iframe", source)
