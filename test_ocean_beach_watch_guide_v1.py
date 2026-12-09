"""Contract checks for the two-stop Ocean Beach Community draft."""
from datetime import date
from unittest import TestCase
from unittest.mock import patch

import daily_editorial as editorial
from editorial_originality_v1 import validate as validate_originality
from step_guide_maps_v1 import registry


ID = "gta-vi-orologi-lusso-ocean-beach"
ROUTE = editorial.path_for({"id": ID})
DATE = date(2026, 12, 9)


class OceanBeachWatchTests(TestCase):
    def setUp(self):
        self.row = next(r for r in editorial.snapshot(editorial.QUEUE) if r["id"] == ID)

    def test_candidate_has_reviewed_independent_evidence_and_no_fake_media(self):
        row = self.row
        editorial.review(row, DATE)
        validate_originality(row, [source["evidence"] for source in row["sources"]])
        self.assertEqual(row["status"], "Community")
        self.assertIsNone(row["cover"])
        evidence, = row["reliability"]
        self.assertNotIn("test", evidence)
        self.assertEqual(len({r["origin_id"] for r in evidence["reports"]}), 2)
        self.assertGreaterEqual(evidence["signal"]["value"], 50)
        self.assertIn(evidence["signal"]["url"], evidence["sources"])

    def test_both_pins_match_the_buildings_not_the_sofa(self):
        routes, revision = registry()
        self.assertEqual(revision, "912310a6f6d29a2c3e7480da03c0372f0767b1e3")
        rows = routes[ROUTE]
        self.assertEqual(list(rows), [1, 2])
        self.assertEqual([(i["id"], i["x"], i["y"], i["precision"]) for i in rows.values()], [
            ("luxury-watch-017", 557.3125, 508.5625, "place"),
            ("luxury-watch-034", 562.84375, 517.5625, "place")])
        self.assertTrue(all("indica l’edificio" in i["note"] for i in rows.values()))

    def test_existing_article_renderer_places_maps_and_video_under_the_right_steps(self):
        row = {**self.row, "published": DATE.isoformat(), "release_slot": "2026-12-09T12:00:00+01:00"}
        history = [r for r in editorial.releases() if r["id"] != ID]
        texts = {}
        def layout(title, desc, route, body, section, card, *, structured):
            self.assertEqual(structured["url"], editorial.BASE + route)
            if route == ROUTE:
                self.assertEqual(structured["datePublished"], DATE.isoformat())
            return body
        with patch.object(editorial, "releases", return_value=[*history, row]):
            paths = editorial.build(
                lambda p, body: texts.update({str(p): body}), layout,
                lambda path="": editorial.BASE + path,
                lambda crumbs: "",
            )
        self.assertIn(ROUTE, paths)
        body = texts[ROUTE + "index.html"]
        self.assertIn("Community", body)
        one, two = body.split('data-editorial-step="1"', 1)[1].split('data-editorial-step="2"', 1)
        self.assertIn("luxury-watch-017", one)
        self.assertIn("5jycXM-xi4g&amp;t=695s", one)
        self.assertNotIn("luxury-watch-034", one)
        self.assertIn("luxury-watch-034", two)
        self.assertIn("5jycXM-xi4g&amp;t=743s", two)
        self.assertNotIn("luxury-watch-017", two)
        self.assertNotIn("<iframe", body)
        self.assertNotIn("<img", body)
        for link in self.row["related"]:
            self.assertIn('href="' + editorial.BASE + link + '"', body)
