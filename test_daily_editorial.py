"""Exercise the release boundaries of the scheduled publisher with isolated fixtures."""
from copy import deepcopy
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from PIL import Image

import daily_editorial as editorial

DAY = date(2026, 11, 29)


def candidate(slug="guida-di-test"):
    return {
        "id": slug, "topic": "orientamento", "kind": "evergreen", "category": "Approfondimenti",
        "status": "Verificata", "verified": "2026-11-28", "reviewer": "QA",
        "title": "Come verificare una pagina di prova su PS5 Pro",
        "description": "Una pagina di prova per controllare le fonti, i collegamenti e il risultato della pubblicazione.",
        "answer": "Questa risposta serve soltanto a validare il rendering e la selezione di una scheda.",
        "value": "Verifica il comportamento della pipeline in ambiente di test.",
        "sections": [
            {"title": "Controllo del risultato", "text": "Il primo controllo verifica che la pagina utilizzi la struttura editoriale prevista."},
            {"title": "Controllo dei riferimenti", "text": "Il secondo controllo verifica la presenza dei collegamenti alla documentazione."},
        ],
        "sources": [
            {"url": "https://www.playstation.com/it-it/support/", "name": "PlayStation",
             "date": "2026-11-24", "evidence": "Passaggio dimostrativo della prima fonte."},
            {"url": "https://www.powerpyx.com/qa-fixture/", "name": "PowerPyx",
             "date": "2026-11-24", "evidence": "Passaggio dimostrativo della seconda fonte."},
        ],
        "related": ["guide-e-tutorial/comandi-nascosti-ps5/"], "tags": ["ps5-pro"],
        "cover": {"alt": "Immagine temporanea di verifica", "credit": "Test automatico",
                  "rights": "Dati sintetici creati per il test e cancellati a fine esecuzione.",
                  "scope": "site-ongoing", "kind": "original_illustration", "review_by": "2026-12-15",
                  "source": "https://example.com/fixture", "sha256": ""},
    }


def test_cover(path):
    rng = Random(74)
    small = Image.frombytes("RGB", (240, 126), rng.randbytes(240 * 126 * 3))
    small.resize((1200, 630)).save(path, "JPEG", quality=85)
    return sha256(path.read_bytes()).hexdigest()


class DailyEditorialTest(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.addCleanup(patch.stopall)
        patch.multiple(editorial, MEDIA=self.root,
                       QUEUE=self.root / "queue.json", LEDGER=self.root / "ledger.json").start()
        self.row = candidate()
        self.row["cover"]["sha256"] = test_cover(self.root / (self.row["id"] + ".jpg"))
        self.known = {self.row["related"][0]: "Titolo originale già pubblicato"}
        editorial.write_snapshot(editorial.LEDGER, [])

    def test_tries_next_candidate_and_blocks_duplicate_or_same_day(self):
        expired = deepcopy(self.row)
        expired["id"] = "a-scaduto"
        expired["verified"] = "2026-07-01"
        forbidden = deepcopy(self.row)
        forbidden["id"] = "b-rumor"
        forbidden["status"] = "Rumor"
        selected, blocks = editorial.select([self.row, expired, forbidden], [], self.known, set(),
                                             DAY, check=lambda row: None)
        self.assertEqual(selected["id"], self.row["id"])
        self.assertEqual(len(blocks), 2)
        duplicate = {**self.known, "articoli/una-guida-esistente/": self.row["title"]}
        blocked, _ = editorial.select([self.row], [], duplicate, set(), DAY, check=lambda row: None)
        self.assertIsNone(blocked)
        repeat, _ = editorial.select([self.row], [selected], self.known, set(), DAY, check=lambda row: None)
        self.assertIsNone(repeat)

    def test_large_inbox_does_not_starve_a_valid_candidate(self):
        pending = [{"id": f"a-incompleto-{i}"} for i in range(40)]
        selected, blocks = editorial.select(pending + [self.row], [], self.known, set(),
                                            DAY, check=lambda row: None)
        self.assertEqual(selected["id"], self.row["id"])
        self.assertEqual(len(blocks), 40)
        with self.assertRaisesRegex(ValueError, "duplicate candidate"):
            editorial.select(pending + [self.row, self.row], [], self.known, set(), DAY)

    def test_rejects_changed_source_and_cover(self):
        with patch.object(editorial, "get", return_value=b"<script>Passaggio dimostrativo della prima fonte.</script>"):
            selected, reasons = editorial.select([self.row], [], self.known, set(), DAY)
        self.assertIsNone(selected)
        self.assertIn("passage unavailable", reasons[0])
        self.row["cover"]["sha256"] = "0" * 64
        selected, reasons = editorial.select([self.row], [], self.known, set(), DAY, check=lambda row: None)
        self.assertIsNone(selected)
        self.assertIn("digest", reasons[0])

    def test_persists_only_the_exact_approved_record(self):
        editorial.write_snapshot(editorial.QUEUE, [self.row])
        approved = {**self.row, "published": DAY.isoformat()}
        with self.assertRaisesRegex(ValueError, "QA candidate"):
            editorial.persist(self.row["id"], DAY.isoformat(), "invalid")
        self.assertEqual(editorial.releases(), [])
        editorial.persist(self.row["id"], DAY.isoformat(), editorial.fingerprint(approved))
        self.assertEqual(editorial.releases(), [approved])
        with self.assertRaisesRegex(ValueError, "no longer matches"):
            editorial.persist(self.row["id"], DAY.isoformat(), editorial.fingerprint(approved))

    def test_stage_reports_consumed_queue_even_after_todays_release(self):
        editorial.write_snapshot(editorial.QUEUE, [self.row])
        editorial.write_snapshot(editorial.LEDGER, [{**self.row, "published": "2026-11-30"}])
        summary = self.root / "summary.md"
        with patch("article_chronology_v1.inventory", return_value=[]), \
             patch.object(editorial, "datetime") as clock, \
             patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": str(summary)}), \
             redirect_stdout(StringIO()) as log:
            clock.now.return_value = datetime(2026,11,30,12,tzinfo=editorial.ROME)
            editorial.stage()
        self.assertIn("DAILY_EDITORIAL_QUEUE_PENDING 0", log.getvalue())
        self.assertIn("Coda esaurita", summary.read_text())
        self.assertEqual(len(editorial.releases()), 1)

    def test_stage_does_not_describe_unreviewed_candidate_as_eligible(self):
        editorial.write_snapshot(editorial.QUEUE, [self.row])
        summary = self.root / "summary.md"
        with patch("article_chronology_v1.inventory", return_value=[]), \
             patch.object(editorial, "select", return_value=(None, ["source not available"])), \
             patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": str(summary)}), \
             redirect_stdout(StringIO()) as log:
            editorial.stage()
        self.assertIn("DAILY_EDITORIAL_QUEUE_PENDING 1", log.getvalue())
        self.assertIn("restano da verificare", summary.read_text())
        self.assertEqual(editorial.releases(), [])



    def render_reader(self, row):
        def layout(title, description, path, body, section, card, *, structured):
            self.assertEqual(structured["image"], card)
            return ('<html><head><link rel="canonical" href="' + editorial.BASE + path + '">'
                    '<meta property="og:image" content="' + card + '">'
                    '<meta name="twitter:image" content="' + card + '">'
                    '<meta name="robots" content="index,follow"></head><body>'
                    + body + 'datePublished ' + editorial.escape(description) + '</body></html>')

        pages = {}
        with patch.object(editorial, "releases", return_value=[row]):
            self.assertEqual(editorial.build(pages.__setitem__, layout,
                                            lambda path="": editorial.BASE + path, lambda _: ""),
                             [editorial.path_for(row)])
        return next(iter(pages.values()))

    def test_mobile_reader_structure_and_single_shared_cover(self):
        from social_cards_v2 import insert_article_cover
        row = {**self.row, "published": DAY.isoformat(), "category": "Guide legittime",
               "procedure": {"where": "Controlla nella Home di PS5.", "requirements": "Una PS5.",
                             "result": "Trovi la voce corretta.", "warnings": "Non cancellare i dati.",
                             "steps": [{"action": "Apri Impostazioni.", "check": "Vedi le voci della console."},
                                       {"action": "Apri Giochi e app.", "check": "Vedi l’elenco dei giochi."}],
                             "done": "Vedi il gioco nell’elenco."}}
        path = editorial.path_for(row)
        cover = editorial.BASE + "assets/social-cards/" + editorial.cover_name(path)
        page, inserted = insert_article_cover(self.render_reader(row), path, cover, "Schema originale",
                                               "Illustrazione della redazione", row["cover"]["source"])
        self.assertTrue(inserted)
        self.assertIn('</h1><figure class="article-cover" data-article-cover="shared-social">', page)
        self.assertEqual(page.count('data-article-cover='), 1)
        self.assertIn('<strong>In breve</strong>', page)
        self.assertIn('<h2 id="daily-start-title">Prima di iniziare</h2>', page)
        self.assertIn('<dt>Cosa ti serve</dt><dd>Una PS5.</dd>', page)
        self.assertEqual(page.count('<li><div class="ed-daily-step">'), 2)
        self.assertEqual(page.count('<span>Controlla:</span>'), 2)
        self.assertIn('Come capisci se hai finito?', page)
        self.assertLess(page.index('aria-label="Articoli correlati"'), page.index('id="daily-sources-title"'))
        self.assertIn(row["sources"][0]["url"], page)
        editorial.verify_page(page, row)

    def test_news_keeps_short_answer_and_sources_without_inventing_steps(self):
        row = {**self.row, "published": DAY.isoformat(), "kind": "news", "category": "News e patch"}
        page = self.render_reader(row)
        self.assertIn('<strong>In breve</strong>', page)
        self.assertIn('<h2 id="daily-sources-title">Fonti</h2>', page)
        self.assertNotIn('ed-daily-steps', page)
        self.assertNotIn('daily-start-title', page)


if __name__ == "__main__":
    unittest.main()
