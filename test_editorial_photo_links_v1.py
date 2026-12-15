from copy import deepcopy
import unittest

import article_tags_v1 as tags
import daily_editorial as daily
import editorial_photo_links_v1 as photos
import wyman_reader_v1 as wyman


class EditorialPhotoLinksTests(unittest.TestCase):
    def test_exact_step_links_keep_promo_separate_from_gameplay(self):
        sections = photos.load([wyman.enrich(row) for row in daily.releases()])
        self.assertEqual(len(sections), 10)
        self.assertEqual(sum(map(len, sections.values())), 16)
        row = sections["squalo-ultimate-washington-beach"]
        self.assertEqual(set(row), {3})
        self.assertEqual(row[3][0], "previews/26eb04acf6d23a1f1067-480.webp")
        markup = photos.render(row[3], lambda path: "/gta-6/" + path)
        self.assertIn("Immagine promozionale", markup)
        self.assertIn("non mostra dove ritirare", markup)
        self.assertNotIn("<img", markup)
        self.assertNotIn("data-visual-proof", markup)
        self.assertEqual(photos.render(None, lambda path: path), "")

    def test_second_batch_appears_only_at_matching_step_or_section(self):
        pages = {}
        daily.build(pages.__setitem__, lambda title, summary, path, body, *args, **kw: body,
                    lambda path="": "/gta-6/" + path, lambda _: "")
        targets = {
            "wyman-transgressor": ("Quando arriva la richiesta di pagamento", "a4d092758e2da4e95ef9"),
            "wyman-riata": ("Ritirare il Survivor Riata", "dc4fc4dd9d041d8ce426"),
            "wyman-kit-car": (wyman.DEVIANT, "ed2935572d9f00711e82"),
        }
        for slug, (title, asset_id) in targets.items():
            page = pages[f"articoli/{slug}/index.html"]
            with self.subTest(slug=slug):
                self.assertEqual(page.count(asset_id), 1)
                self.assertIn(asset_id, page.split(f"<h2>{title}</h2>", 1)[1].split("</section>", 1)[0])
                self.assertNotIn(asset_id, page.split("</ol>", 1)[0])
                self.assertIn("Archivio fotografico Rockstar Games", page)
        page = pages["articoli/ultimate-varianti-armi-armadietto/index.html"]
        steps = page.split("<h2>Passaggi</h2>", 1)[1].split("</ol>", 1)[0].split("</li>")
        self.assertIn("e46d7ed748d2f445bf28", steps[1])
        self.assertIn("7527e2e576849c80d2e1", steps[2])

    def test_section_link_fails_closed_when_title_is_missing_or_ambiguous(self):
        for rename in (True, False):
            with self.subTest(rename=rename):
                rows = deepcopy(daily.releases())
                row = next(row for row in rows if row["id"] == "wyman-transgressor")
                section = row["sections"][0]
                if rename:
                    section["title"] = "Una nuova intestazione"
                else:
                    row["sections"].append(deepcopy(section))
                with self.assertRaisesRegex(ValueError, "unique step or section"):
                    photos.load([wyman.enrich(row) for row in rows])

    def test_topic_tags_only_on_explicit_article_signals(self):
        title = "Dove trovare lo Squalo della Ultimate Edition a Washington Beach nel Capitolo 4"
        item = {"title": title, "group": "veicoli"}
        expected = {"capitolo-4", "ultimate-edition", "washington-beach", "auto-e-veicoli"}
        self.assertTrue(expected.issubset(tags.tag_ids_for(item)))
        enriched = tags.enrich_item(item, tag_ids=["gta-vi"])
        self.assertEqual({tag["id"] for tag in enriched["tags"]},
                         (expected - {"auto-e-veicoli"}) | {"gta-vi"})
        self.assertFalse(expected.intersection(tags.tag_ids_for({"title": "Una guida a Leonida"})))


class WymanReaderTests(unittest.TestCase):
    def setUp(self):
        self.rows = {row["id"]: row for row in daily.releases()}
        self.pages = {}
        daily.build(self.pages.__setitem__, lambda title, summary, path, body, *args, **kw: body,
                    lambda path="": "/gta-6/" + path, lambda _: "")

    def page(self, slug):
        return self.pages[f"articoli/{slug}/index.html"]

    def section(self, slug, heading):
        return self.page(slug).split(f"<h2>{heading}</h2>", 1)[1].split("</section>", 1)[0]

    def test_buggy_is_before_scans_and_sourced(self):
        slug = "wyman-transgressor"
        page = self.page(slug)
        self.assertLess(page.index(wyman.START), page.index("<h2>Passaggi</h2>"))
        section = self.section(slug, wyman.START)
        for text in ("Thrillbillies", "WhatUp", "Mappa → Esplorazione", "Paradise Garage", "922b73fa87411ed0e0c4"):
            self.assertIn(text, section)
        self.assertIn("https://www.powerpyx.com/gta-6-all-garage-locations/", page)

    def test_transgressor_screenshots_are_click_only_and_in_site_route_order(self):
        slug = "wyman-transgressor"
        page = self.page(slug)
        steps_html = page.split("<h2>Passaggi</h2>", 1)[1].split("</ol>", 1)[0]
        self.assertNotIn("<img", steps_html)
        steps = steps_html.split("</li>")[:-1]
        screenshots = ("XUyCcyRm6PYEdUdXtspuPC", "Z8WCKeKwe36ZhYDxLD2cJC", "5fkNUt7TRE8gGpLKDFVW3C")
        self.assertEqual(len(steps), 3)
        for step, asset in zip(steps, screenshots, strict=True):
            with self.subTest(asset=asset):
                self.assertIn(f'href="https://cdn.mos.cms.futurecdn.net/{asset}.jpg"', step)
                self.assertEqual(step.count("cdn.mos.cms.futurecdn.net"), 1)
                self.assertEqual(page.count(asset), 1)
        self.assertEqual(page.count(wyman.TRANS_SOURCE["url"]), 1)
        self.assertIn(wyman.TRANS_SOURCE["url"], page.split('class="ed-sources"', 1)[1])
        self.assertIn("a4d092758e2da4e95ef9", self.section(slug, "Quando arriva la richiesta di pagamento"))
        self.assertNotIn("cdn.mos.cms.futurecdn.net", self.page("wyman-riata"))
        row = deepcopy(self.rows[slug])
        row["procedure"]["steps"][0]["action"] = "Una tappa diversa"
        self.assertTrue(all("wyman_screenshot" not in step for step in wyman.enrich(row)["procedure"]["steps"]))
        self.assertNotIn(wyman.TRANS_SOURCE, wyman.enrich(row)["sources"])

    def test_riata_message_is_optional_without_changing_original_steps(self):
        slug = "wyman-riata"
        row = self.rows[slug]
        original = deepcopy(row)
        updated = wyman.enrich(row)
        self.assertEqual(row, original)
        self.assertEqual(updated["procedure"]["steps"], original["procedure"]["steps"])
        self.assertEqual(updated["sections"], original["sections"])
        page = self.page(slug)
        requirements = page.split("<dt>Prerequisiti</dt><dd>", 1)[1].split("</dd>", 1)[0]
        self.assertNotIn(original["procedure"]["requirements"], page)
        self.assertIn("Transgressor già ritirato", requirements)
        self.assertIn("«Cerca i Riata» in Mappa → Esplorazione", requirements)
        self.assertIn("In una prova di Rare Thief", requirements)
        source = wyman.RIATA_SOURCE["url"]
        self.assertEqual(page.count(source), 1)
        self.assertIn(source, page.split('class="ed-sources"', 1)[1])
        self.assertNotIn(source, self.page("wyman-transgressor"))

    def test_photos_and_prices_are_not_mixed(self):
        self.assertIn("e25367246ca5d2957173", self.section("wyman-mamba-gt", "Dalla scansione alla Endurance Mamba GT"))
        reynolds = self.section("wyman-kit-car", wyman.REYNOLDS)
        deviant = self.section("wyman-kit-car", wyman.DEVIANT)
        self.assertIn("26c92c849d6a4d2090d9", reynolds)
        self.assertIn("1.500 dollari", reynolds)
        self.assertNotIn("ed2935572d9f00711e82", reynolds)
        self.assertIn("ed2935572d9f00711e82", deviant)
        self.assertIn("1.000 dollari", deviant)
        self.assertNotIn("26c92c849d6a4d2090d9", deviant)

    def test_navigation_connects_canonical_pages_without_rewriting_history(self):
        for slug, _ in wyman.SERIES:
            with self.subTest(slug=slug):
                row = self.rows[slug]
                original = deepcopy(row)
                wyman.enrich(row)
                self.assertEqual(row, original)
                page = self.page(slug)
                nav = page.split('aria-label="Percorso Wyman">', 1)[1].split("</nav>", 1)[0]
                self.assertEqual(nav.count('aria-current="page"'), 1)
                for target, _ in wyman.SERIES:
                    self.assertEqual(f"/gta-6/articoli/{target}/" in nav, slug != target)
                self.assertIn(f'data-daily-editorial="{daily.fingerprint(original)}"', page)

        self.assertNotIn('aria-label="Percorso Wyman"', self.page("squalo-ultimate-washington-beach"))
