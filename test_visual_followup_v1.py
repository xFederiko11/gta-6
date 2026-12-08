"""Regression checks for route-scoped visual references."""
import unittest

from daily_editorial import PS5_LICENSE_ID, PS5_LICENSE_SOURCE, build, fingerprint, releases
from vehicle_catalog_v1 import BALLER_PHOTO_SOURCE, article_body, load


BASE = "https://xfederiko11.github.io/gta-6/"


class VisualFollowupTests(unittest.TestCase):
    def test_license_shortcut_uses_current_italian_label_at_step_one(self):
        pages = {}
        build(pages.__setitem__, lambda _t, _d, _p, body, *a, **k: body,
              lambda path="": BASE + path, lambda _: "")
        target = pages["articoli/" + PS5_LICENSE_ID + "/index.html"]
        first = target.split('data-editorial-step="1"')[1].split("</li>", 1)[0]
        self.assertIn("<kbd>OPTIONS</kbd>", first)
        self.assertIn("Ripristina licenza", first)
        self.assertIn("non uno screenshot", first)
        self.assertIn(PS5_LICENSE_SOURCE, target)
        row = next(item for item in releases() if item["id"] == PS5_LICENSE_ID)
        self.assertIn(f'data-daily-editorial="{fingerprint(row)}"', target)
        self.assertEqual(sum("<kbd>OPTIONS</kbd>" in other for other in pages.values()), 1)

    def test_baller_visual_is_in_search_step_and_links_original(self):
        cars = load()["items"]
        car = next(item for item in cars if item["slug"] == "gallivanter-baller-st-d")
        page = article_body(car, BASE, cars)
        step = page.split('data-vehicle-step="2"')[1].split("</li>", 1)[0]
        self.assertIn("El Joven Blvd", step)
        self.assertIn("foto di gioco", step)
        self.assertIn('href="#fonte-veicolo-3"', step)
        self.assertIn(BALLER_PHOTO_SOURCE, page)
        self.assertIn("Casanova Island", page)
        self.assertIn("Big Shot", page)
        self.assertNotIn("<img", page)
        self.assertNotIn("<iframe", page)
