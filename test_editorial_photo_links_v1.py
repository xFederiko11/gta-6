import unittest

import article_tags_v1 as tags
import daily_editorial as daily
import editorial_photo_links_v1 as photos


class EditorialPhotoLinksTests(unittest.TestCase):
    def test_exact_step_links_keep_promo_separate_from_gameplay(self):
        sections = photos.load(daily.releases())
        self.assertEqual(len(sections), 5)
        self.assertEqual(sum(map(len, sections.values())), 8)
        row = sections["squalo-ultimate-washington-beach"]
        self.assertEqual(set(row), {3})
        self.assertEqual(row[3][0], "previews/26eb04acf6d23a1f1067-480.webp")
        markup = photos.render(row[3], lambda path: "/gta-6/" + path)
        self.assertIn("Immagine promozionale", markup)
        self.assertIn("non mostra dove ritirare", markup)
        self.assertNotIn("<img", markup)
        self.assertNotIn("data-visual-proof", markup)
        self.assertEqual(photos.render(None, lambda path: path), "")

    def test_topic_tags_only_on_explicit_article_signals(self):
        title = "Dove trovare lo Squalo della Ultimate Edition a Washington Beach nel Capitolo 4"
        item = {"title": title, "group": "veicoli"}
        expected = {"capitolo-4", "ultimate-edition", "washington-beach", "auto-e-veicoli"}
        self.assertTrue(expected.issubset(tags.tag_ids_for(item)))
        enriched = tags.enrich_item(item, tag_ids=["gta-vi"])
        self.assertEqual({tag["id"] for tag in enriched["tags"]},
                         (expected - {"auto-e-veicoli"}) | {"gta-vi"})
        self.assertFalse(expected.intersection(tags.tag_ids_for({"title": "Una guida a Leonida"})))
