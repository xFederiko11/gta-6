"""Contract checks for the reviewed inline destination registry."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest

from step_guide_maps_v1 import DATA, registry, render_for, validate

BASE = "https://xfederiko11.github.io/gta-6/"


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.maps = []
        self.ids = []
        self.list_items = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "li":
            self.list_items.append(a)
        if "data-reviewed-step-map" in a:
            self.maps.append((tag, a, self.list_items[-1] if self.list_items else {}))

    def handle_endtag(self, tag):
        if tag == "li" and self.list_items:
            self.list_items.pop()


class ReviewedStepTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads(DATA.read_text())

    def test_no_point_from_approximate_data_or_untrusted_link(self):
        for key, value in (("x", True), ("y", 999), ("precision", "area"),
                           ("source", "javascript:void(0)"), ("step", 0), ("anchor", "x#y")):
            specimen = deepcopy(self.raw)
            specimen["routes"]["articoli/wyman-transgressor/"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(specimen)

    def test_reviewed_association_and_fallback(self):
        path = "articoli/wyman-transgressor/"
        for step, ident, text in ((1,"wyman-car-003","Dirt Merchants"),
                                  (2,"wyman-car-001","Sarena’s Bargain Store"),
                                  (3,"wyman-car-002","Kolt & Associates")):
            rendered = render_for(path, step, text)
            self.assertIn(f'data-open-gta-guide-map="{ident}"', rendered)
            self.assertIn("Relitto da scansionare", rendered)
            self.assertIn("Tessere originali", rendered)
            self.assertIn("CC BY 4.0", rendered)
            self.assertIn(f'https://fbritoferreira.github.io/gta6/?id={ident}', rendered)
            self.assertIn("Centra", rendered)
            self.assertNotIn("Zoom con due dita", rendered)
            self.assertNotIn("<iframe", rendered)
            self.assertEqual(render_for(path, step, "Altro passaggio"), "")

    def test_all_registry_entries_render_in_their_step_with_shared_assets_once(self):
        root = Path("_site")
        if not (root/"articoli/wyman-transgressor/index.html").exists():
            self.skipTest("Generate the production site first")
        routes, rev = registry()
        sitemap = (root/"sitemap.xml").read_text()
        from daily_editorial import QUEUE, path_for, releases, snapshot
        pending = {path_for(row): row for row in snapshot(QUEUE)}
        for row in releases():
            pending.pop(path_for(row), None)
        for route, expected in routes.items():
            with self.subTest(route=route):
                page_file = root/route/"index.html"
                if route in pending and not page_file.exists():
                    row = pending[route]
                    self.assertNotIn(BASE+route, sitemap)
                    for n, point in expected.items():
                        action = row["procedure"]["steps"][n-1]["action"]
                        html = render_for(route, n, action)
                        self.assertIn(f'data-open-gta-guide-map="{point["id"]}"', html)
                        self.assertIn("Centra", html)
                    continue
                html = page_file.read_text()
                page = Page(html)
                self.assertIn(f'<link rel="canonical" href="{BASE}{route}"', html)
                self.assertIn(BASE+route, sitemap)
                self.assertEqual(html.count('/vendor/leaflet-1.9.4/leaflet.js'),1)
                self.assertEqual(html.count('/open-gta-guide-map.js?v='),1)
                self.assertEqual(len(page.maps), len(expected))
                for tag, attrs, li in page.maps:
                    self.assertEqual(tag,"aside")
                    n = int(attrs["data-reviewed-step-map"])
                    self.assertIn(str(n), {li.get(k) for k in (
                        "data-garage-step","data-editorial-step","data-boost-step","data-field-step","data-vehicle-step","data-trophy-step"
                    )} | {li.get("id","").removeprefix("passaggio-")})
                    row = expected[n]
                    self.assertEqual(page.ids.count(row["anchor"]),1)
                    self.assertEqual(attrs["data-open-gta-guide-map"],row["id"])
                    self.assertEqual(attrs["data-map-precision"],row["precision"])
                    self.assertEqual(attrs["data-start-zoom"],"2")
                    self.assertEqual((float(attrs["data-x"]),float(attrs["data-y"])),(row["x"],row["y"]))
                    refs = json.loads(attrs["data-landmarks"])
                    self.assertTrue(all(x["icon"] in {"home","garage"} for x in refs))
                    self.assertNotIn(row["id"], {p["id"] for p in refs})
                self.assertIn(f"/blob/{rev}/public/data/locations.json", html)
                self.assertNotIn("open-gta-guide-map.js?v=", (root/"trofei/index.html").read_text())
