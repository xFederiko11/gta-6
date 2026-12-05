from copy import deepcopy
import unittest

import article_tags_v1 as tags
import daily_editorial as daily
import editorial_photo_links_v1 as photos


class EditorialPhotoLinksTests(unittest.TestCase):
    def test_exact_step_links_keep_promo_separate_from_gameplay(self):
        sections = photos.load(daily.releases())
        self.assertEqual(len(sections), 9)
        self.assertEqual(sum(map(len, sections.values())), 13)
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
            "wyman-kit-car": ("Due pagamenti per due auto diverse", "ed2935572d9f00711e82"),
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
                    photos.load(rows)

    def test_topic_tags_only_on_explicit_article_signals(self):
        title = "Dove trovare lo Squalo della Ultimate Edition a Washington Beach nel Capitolo 4"
        item = {"title": title, "group": "veicoli"}
        expected = {"capitolo-4", "ultimate-edition", "washington-beach", "auto-e-veicoli"}
        self.assertTrue(expected.issubset(tags.tag_ids_for(item)))
        enriched = tags.enrich_item(item, tag_ids=["gta-vi"])
        self.assertEqual({tag["id"] for tag in enriched["tags"]},
                         (expected - {"auto-e-veicoli"}) | {"gta-vi"})
        self.assertFalse(expected.intersection(tags.tag_ids_for({"title": "Una guida a Leonida"})))
