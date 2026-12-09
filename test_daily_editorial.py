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
from urllib.error import HTTPError
from unittest.mock import patch

from PIL import Image

import daily_editorial as editorial
import editorial_originality_v1 as originality
from step_guide_maps_v1 import render_for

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

    def test_review_distinguishes_youtube_videos_but_rejects_repeated_id(self):
        day = date(2026, 12, 8)
        row = deepcopy(self.row)
        row.update(status="Community", verified=day.isoformat())
        one = "https://www.youtube.com/watch?v=NomZIgsnB-Q"
        two = "https://www.youtube.com/watch?v=RpjKt66qS2o"
        claim = "two-different-originals"
        row["sources"] = [
            {"url": url, "name": label, "date": None, "evidence": "Representative firsthand test passage."}
            for url, label in ((one, "First original"), (two, "Second original"))
        ]
        row["reliability"] = [{
            "state": "community", "date": day.isoformat(), "note": "Second independent gameplay report.",
            "sources": [one, two], "claim_id": claim,
            "reports": [
                {"url": url, "author_id": label, "origin_id": label, "claim_id": claim, "firsthand": True}
                for url, label in ((one, "creator-one"), (two, "creator-two"))
            ],
            "signal": {"kind": "views", "value": 50, "observed_utc": "2026-12-08T11:00:00Z", "url": one}
        }]
        editorial.review(row, day)
        row["sources"].append({**row["sources"][0], "url": "https://www.youtube.com/shorts/NomZIgsnB-Q"})
        with self.assertRaisesRegex(ValueError, "duplicate source"):
            editorial.review(row, day)

    def test_step_video_is_click_only_and_accepts_only_reviewed_id_and_timestamp(self):
        ref = {"id": "NomZIgsnB-Q", "start": 75, "label": "Guarda il furgone"}
        rendered = editorial.step_video({"video_ref": ref})
        self.assertIn("https://www.youtube.com/watch?v=NomZIgsnB-Q&amp;t=75s", rendered)
        self.assertNotIn("iframe", rendered)
        for changes in ({"id": "//evil.test"}, {"start": True}, {"start": -1}, {"start": 21601}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                editorial.step_video({"video_ref": {**ref, **changes}})

    def test_verified_text_can_publish_without_cover(self):
        row = deepcopy(self.row)
        row.pop("cover")
        selected, _ = editorial.select([row], [], self.known, set(), DAY, check=lambda row: None)
        self.assertEqual(selected["id"], row["id"])
        row["sources"] = []
        selected, _ = editorial.select([row], [], self.known, set(), DAY, check=lambda row: None)
        self.assertIsNone(selected)

    def test_xbox_wire_admission_is_exact_and_allows_text_only(self):
        row = deepcopy(self.row)
        row.pop("cover")
        row["status"] = "Ufficiale"
        approved = "https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/"
        row["sources"] = [{**row["sources"][0], "url": approved}]
        editorial.review(row, DAY)
        for url in (approved.rstrip("/"), approved+"?ref=test", "https://news.xbox.com/en-us/other/"):
            row["sources"][0]["url"] = url
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "allowed sources"):
                editorial.review(row, DAY)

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


if __name__ == "__main__":
    unittest.main()


class InlineEditorialMediaTests(unittest.TestCase):
    def test_scoped_webp_has_visible_license_and_does_not_change_fingerprint(self):
        import hashlib
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import editorial_inline_media_v1 as inline

        row = {"id": "test", "kind": "evergreen", "category": "Guide legittime",
               "cover": None, "procedure": {"steps": [{}, {}]}}
        fingerprint = editorial.fingerprint(row)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            asset = root / inline.PUBLIC_DIR / "foto.webp"
            asset.parent.mkdir(parents=True)
            asset.write_bytes(b"fixture")
            item = {"article": "test", "step": 2, "asset": asset.name,
                    "sha256": hashlib.sha256(b"fixture").hexdigest(), "width": 720, "height": 720,
                    "alt": "Console bianca", "caption": "Foto della console", "credit": "Autore",
                    "source": "https://commons.wikimedia.org/wiki/File:Example.jpg",
                    "basis": "open_license", "terms": "https://creativecommons.org/licenses/by-sa/4.0/",
                    "label": "CC BY-SA 4.0", "changes": "Ridimensionata"}
            registry = root / "registry.json"
            registry.write_text(json.dumps([item]))
            refs = inline.load([row], registry=registry, site_root=root)
            self.assertEqual(list(refs["test"]), [2])
            html = inline.render(refs["test"][2], lambda path: "/" + path)
            self.assertIn('width="720" height="720" loading="lazy"', html)
            self.assertIn('alt="Console bianca"', html)
            self.assertIn("CC BY-SA 4.0", html)
            self.assertIn(item["source"], html)
            self.assertNotIn("data-article-cover", html)
            self.assertEqual(inline.render(None, lambda path: path), "")
            self.assertEqual(editorial.fingerprint(row), fingerprint)
            for change in ({"step": 3}, {"basis": "credit_only"}, {"asset": "../foto.webp"},
                           {"sha256": "0"*64}, {"terms": "javascript:alert(1)"}):
                registry.write_text(json.dumps([{**item, **change}]))
                with self.assertRaises(ValueError):
                    inline.load([row], registry=registry, site_root=root)


DREQUAN_ID = "moto-drequan-kds-sfb-1000"
DREQUAN_REVIEW_DAY = date(2026, 12, 9)


class DrequanGiftEditorialTests(unittest.TestCase):
    def setUp(self):
        self.row = next(row for row in editorial.snapshot(editorial.QUEUE) if row["id"] == DREQUAN_ID)
        self.sources = self.row["sources"]

    def test_scoped_source_and_independent_community_evidence(self):
        editorial.review(self.row, DREQUAN_REVIEW_DAY)
        self.assertEqual(self.row["status"], "Community")
        self.assertIsNone(self.row["cover"])
        for article_id, url in (
            (DREQUAN_ID, self.sources[0]["url"] + "?another=page"),
            ("altra-guida", self.sources[0]["url"]),
        ):
            with self.subTest(article_id=article_id, url=url):
                row = deepcopy(self.row)
                row["id"], row["sources"][0]["url"] = article_id, url
                with self.assertRaisesRegex(ValueError, "allowed sources"):
                    editorial.review(row, DREQUAN_REVIEW_DAY)

    def test_fee_and_name_before_steps_then_shop_point_and_click_only_video(self):
        path = editorial.path_for(self.row)
        steps = self.row["procedure"]["steps"]
        self.assertIn("3.150 GTA$", self.row["answer"])
        self.assertIn("perderai il nome unico KD’S", self.row["answer"])
        self.assertIn("non un salvataggio permanente", self.row["answer"])
        marker = render_for(path, 2, steps[1]["action"])
        self.assertIn('data-open-gta-guide-map="pay-n-spray-010"', marker)
        self.assertIn('data-map-precision="place"', marker)
        self.assertIn("non la moto", marker)
        self.assertEqual(marker.count("data-open-gta-guide-map="), 1)
        self.assertEqual(render_for(path, 2, "Un altro posto"), "")
        video = editorial.step_video(steps[2])
        self.assertIn("https://www.youtube.com/watch?v=J8dpbb1NPUU", video)
        self.assertNotIn("&amp;t=", video)
        self.assertNotIn("<iframe", video)

    def test_source_rows_and_original_review_are_required_at_selection(self):
        approved = editorial.snapshot(originality.REVIEWS)
        self.assertEqual(approved["items"][DREQUAN_ID]["fingerprint"], originality.signature(self.row))
        from article_chronology_v1 import inventory as article_inventory

        # Pages preview writes the candidate into a synthetic release ledger
        # before running tests. Exercise pre-publication selection independently.
        history = [row for row in editorial.releases() if row["id"] != DREQUAN_ID]
        with patch("article_chronology_v1.releases", return_value=history):
            inventory = {route: title for route, title, _, _ in article_inventory()}
        self.assertTrue(set(self.row["related"]) <= inventory.keys())
        self.assertNotIn(editorial.path_for(self.row), inventory)
        written = {source["url"]: ("<p>" + source["evidence"] + "</p>").encode()
                   for source in self.sources[:2]}
        with patch.object(editorial, "get", side_effect=lambda url, _: written[url]) as fetch:
            candidate, blocks = editorial.select([self.row], history, inventory, set(), DREQUAN_REVIEW_DAY)
        self.assertEqual(candidate["id"], DREQUAN_ID)
        self.assertFalse(blocks)
        self.assertEqual(fetch.call_count, 2)

        forbidden = HTTPError(self.sources[0]["url"], 403, "Forbidden", {}, None)
        with patch.object(editorial, "get", side_effect=forbidden):
            candidate, blocks = editorial.select([self.row], history, inventory, set(), DREQUAN_REVIEW_DAY)
        self.assertIsNone(candidate)
        self.assertEqual(blocks, [DREQUAN_ID + ": HTTPError"])
