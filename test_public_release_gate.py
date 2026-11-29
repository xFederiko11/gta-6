"""Publishing-contract regressions: source-side editorial reports never reach Pages."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from public_release_gate import BASE, apply, verify


def page(text="Hello", canonical=BASE, robots="index,follow"):
    return ('<!doctype html><html lang="it"><head><title>Guide</title>'
            '<meta name="robots" content="' + robots + '">'
            '<link rel="canonical" href="' + canonical + '">'
            '</head><body>' + text + '</body></html>')


def fixture(root: Path):
    (root / "index.html").write_text(page('<a href="' + BASE + 'salvare-auto/">Guida</a>'), encoding="utf-8")
    (root / "salvare-auto").mkdir(parents=True)
    (root / "salvare-auto/index.html").write_text(page(
        '<ol class="v-steps"><li class="v-step"><figure><img data-visual-kind="screenshot" src="/gta-6/assets/real.webp"></figure>'
        '<p class="v-step-photo-gap" data-step-photo-status="missing">Segnaposto fotografico</p></li></ol>'
        '<aside id="contributi-foto" data-visual-request-id="registrare-auto-personale">'
        '<p class="v-visual-coverage" data-visual-screenshot-count="0">0/5 screenshot</p>'
        '<details><summary>55 richieste editoriali</summary></details></aside>',
        canonical=BASE + "salvare-auto/"),
        encoding="utf-8")
    (root / "crescita-x").mkdir()
    (root / "crescita-x/index.html").write_text(page("Staff dashboard"), encoding="utf-8")
    (root / "screenshot-ps5/verifica").mkdir(parents=True)
    (root / "screenshot-ps5/verifica/index.html").write_text(page("Editorial ledger"), encoding="utf-8")
    (root / "growth-evidence-v1.json").write_text('{"internal": true}', encoding="utf-8")
    (root / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        '<url><loc>' + BASE + '</loc></url>'
        '<url><loc>' + BASE + 'salvare-auto/</loc></url>'
        '<url><loc>' + BASE + 'crescita-x/</loc></url>'
        '<url><loc>' + BASE + 'screenshot-ps5/verifica/</loc></url>'
        '</urlset>', encoding="utf-8")
    (root / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + BASE + "sitemap.xml\n",
        encoding="utf-8")


class PublicReleaseGateTests(unittest.TestCase):

    def test_sitemap_rejects_wrong_canonical_noindex_and_wrong_robots_path(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root)
            apply(root)
            guide = root / "salvare-auto/index.html"
            guide.write_text(page("Guide", canonical=BASE), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "single canonical"):
                verify(root)
            guide.write_text(page("Guide", canonical=BASE + "salvare-auto/",
                                  robots="noindex,follow"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "noindex"):
                verify(root)
            guide.write_text(page("Guide", canonical=BASE + "salvare-auto/"),
                             encoding="utf-8")
            (root / "robots.txt").write_text(
                "User-agent: *\nAllow: /\nSitemap: https://xfederiko11.github.io/sitemap.xml\n",
                encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "project sitemap URL"):
                verify(root)

    def test_sitemap_rejects_duplicates_and_missing_pages(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root)
            apply(root)
            sitemap_path = root / "sitemap.xml"
            original = sitemap_path.read_text(encoding="utf-8")
            duplicate = '<url><loc>' + BASE + 'salvare-auto/</loc></url>'
            sitemap_path.write_text(original.replace("</urlset>", duplicate + "</urlset>"),
                                    encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                verify(root)
            sitemap_path.write_text(original.replace(BASE + "salvare-auto/",
                                                     BASE + "pagina-mancante/"),
                                    encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no built HTML page"):
                verify(root)

    def test_removes_operations_preserves_real_tutorial_screenshots(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root)
            report = apply(root)
            self.assertIn("crescita-x/", report["removed_artifacts"])
            self.assertFalse((root / "crescita-x").exists())
            self.assertFalse((root / "screenshot-ps5/verifica").exists())
            self.assertFalse((root / "growth-evidence-v1.json").exists())
            html = (root / "salvare-auto/index.html").read_text(encoding="utf-8")
            self.assertIn('data-visual-kind="screenshot"', html)
            self.assertIn('id="contributi-foto"', html)
            self.assertIn('screenshot-ps5/invia/?guida=registrare-auto-personale', html)
            self.assertNotIn("0/5 screenshot", html)
            self.assertNotIn("Segnaposto fotografico", html)
            self.assertNotIn("55 richieste editoriali", html)
            sitemap = (root / "sitemap.xml").read_text(encoding="utf-8")
            self.assertIn(BASE + 'salvare-auto/', sitemap)
            self.assertNotIn(BASE + 'crescita-x/', sitemap)
            verify(root)
            self.assertEqual(apply(root)["updated_reader_pages"], 0)

    def test_rejects_leaked_operational_url_and_credential(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root)
            apply(root)
            home = root / "index.html"
            home.write_text(page('<a href="' + BASE + 'crescita-x/">Interno</a>'), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "internal material"):
                verify(root)
            home.write_text(page('ghp_' + 'X' * 40), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Credential-like"):
                verify(root)

    def test_rejects_cached_unlicensed_editorial_derivatives_and_references(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            fixture(root)
            apply(root)
            target=root/"assets/visual/liquor-store-960.webp"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"fixture")
            with self.assertRaisesRegex(ValueError,"Uncleared editorial screenshot derivative"):
                verify(root)
            target.unlink()
            (root/"index.html").write_text(page('<img src="/gta-6/assets/visual/liquor-store-960.webp">'),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Uncleared editorial screenshot reference"):
                verify(root)

    def test_rejects_missing_public_home(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "Missing public homepage"):
                verify(Path(tmp))


if __name__ == "__main__":
    unittest.main()
