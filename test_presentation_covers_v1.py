from hashlib import sha256
from pathlib import Path
import unittest

import daily_editorial as editorial
import presentation_covers_v1 as cover
from social_cards_v2 import cover_key


class PresentationCovers(unittest.TestCase):
    def test_exact_firmware_release_only(self):
        release = next(r for r in editorial.releases() if r["id"] == cover.ID)
        self.assertEqual(release["cover"]["sha256"], cover.ORIGINAL)
        self.assertEqual(editorial.displayed_cover_digest(release), cover.DIGEST)
        self.assertIsNone(cover.public_cover("articoli/another-update/", release))
        with self.assertRaises(ValueError):
            cover.public_cover(cover.ROUTE, {**release, "cover": {"sha256": "0"*64}})
        self.assertEqual(sha256(cover.approved_bytes(editorial.MEDIA)).hexdigest(), cover.DIGEST)
        self.assertTrue(editorial.cover_name(cover.ROUTE).endswith("-"+cover.DIGEST[:12]+".jpg"))

    def test_built_article_and_preview_share_the_new_url_but_old_bytes_are_retained(self):
        root = Path("_site")
        page = root / cover.ROUTE / "index.html"
        if not page.exists():
            self.skipTest("build production site first")
        html = page.read_text()
        release = next(r for r in editorial.releases() if r["id"] == cover.ID)
        editorial.verify_page(html, release)
        new = editorial.cover_name(cover.ROUTE)
        old = cover_key(cover.ROUTE)+".jpg"
        self.assertEqual(sha256((root/"assets/social-cards"/new).read_bytes()).hexdigest(),cover.DIGEST)
        self.assertEqual(sha256((root/"assets/social-cards"/old).read_bytes()).hexdigest(),cover.ORIGINAL)
        self.assertIn('src="'+editorial.BASE+'assets/social-cards/'+new+'"', html)
