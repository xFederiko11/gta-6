"""Reviewed reach, status changes, and unchanged article identity."""
from datetime import date
import unittest
from unittest.mock import patch

import article_chronology_v1 as archive
import article_reliability_v1 as reliability
import daily_editorial as editorial
from editorial_originality_v1 import signature
import site_info

A = "https://x.com/first/status/111"
B = "https://www.reddit.com/r/gta6/comments/a1b2/guide/"
ROUTE = "articoli/ps5-aggiornamento-26-08-14-40-00/"
DAY = date(2026, 12, 8)
OFFICIAL = "https://support.rockstargames.com/articles/fixture"
CLAIM = "fixture-test-claim"


def community():
    return {"state": "community", "date": "2026-12-07",
            "note": "Le due persone descrivono lo stesso risultato. Non lo abbiamo ancora provato.",
            "sources": [A, B], "claim_id": CLAIM,
            "reports": [
                {"url": A, "author_id": "first", "origin_id": "clip-a", "claim_id": CLAIM, "firsthand": True},
                {"url": B, "author_id": "second", "origin_id": "clip-b", "claim_id": CLAIM, "firsthand": True}],
            "signal": {"kind": "comments", "value": 10, "observed_utc": "2026-12-07T08:30:00Z", "url": B}}


def working():
    return {"state": "working", "date": "2026-12-08", "note": "Prova ripetuta su un salvataggio di controllo.",
            "sources": [B], "test": {"platform": "PS5", "version": "930.087.001",
                                    "steps": ["Carica il salvataggio di controllo.", "Controlla il risultato indicato."],
                                    "outcome": "Il risultato è ripetibile nelle condizioni indicate.", "evidence_url": B}}


class ReliabilityTest(unittest.TestCase):
    def validate(self, history, citations=None):
        return reliability.validate(history, citations=citations or {A, B}, published=None,
                                    today=DAY, path="articoli/fixture/")

    def test_each_individual_signal_can_qualify(self):
        for kind, floor in {"views": 50, "reposts": 10, "comments": 10, "likes": 10}.items():
            with self.subTest(kind=kind):
                data = community()
                data["signal"].update(kind=kind, value=floor)
                self.assertEqual(self.validate([data])["state"], "community")
                data["signal"]["value"] -= 1
                with self.assertRaisesRegex(ValueError, "no qualifying"):
                    self.validate([data])

    def test_mixed_interactions_same_post_and_no_views_in_the_total(self):
        for issue in (None, "other_post", "duplicate_metric", "views", "tampered_total", "lower_bound_lost"):
            with self.subTest(issue=issue):
                data = community()
                signal = data["signal"]
                signal.update(kind="interactions", value=10, count_type="at_least")
                signal["components"] = [
                    {"kind": key, "value": value, "url": B, "observed_utc": signal["observed_utc"]}
                    for key,value in (("reposts",3),("comments",5),("likes",2))
                ]
                signal["components"][1]["count_type"] = "at_least"
                last = signal["components"][-1]
                if issue == "other_post":
                    last["url"] = A
                elif issue == "duplicate_metric":
                    last["kind"] = "comments"
                elif issue == "views":
                    last["kind"] = "views"
                elif issue == "tampered_total":
                    signal["value"] = 12
                elif issue == "lower_bound_lost":
                    del signal["count_type"]
                if issue is None:
                    self.assertEqual(self.validate([data])["state"], "community")
                else:
                    with self.assertRaisesRegex(ValueError, "no qualifying"):
                        self.validate([data])

    def test_signal_cannot_belong_to_another_source_or_date(self):
        for change in ({"url": "https://x.com/other/status/999"}, {"value": True},
                       {"observed_utc": "2026-11-25T18:00:00Z"},
                       {"observed_utc": "2026-12-09T08:00:00Z"}, {"observed_utc": "unknown"}):
            with self.subTest(change=change):
                data = community()
                data["signal"].update(change)
                with self.assertRaisesRegex(ValueError, "no qualifying"):
                    self.validate([data])

    def test_same_author_origin_claim_and_derivatives_do_not_qualify(self):
        for change in ({"author_id": "FIRST"}, {"origin_id": "clip-a"}, {"firsthand": False},
                       {"claim_id": "other-claim"}):
            with self.subTest(change=change):
                data = community()
                data["reports"][1].update(change)
                with self.assertRaises(ValueError):
                    self.validate([data])
        self.assertEqual(reliability.social_url("https://www.youtube.com/watch?v=abcdefghijk"),
                         reliability.social_url("https://www.youtube.com/shorts/abcdefghijk"))
        self.assertEqual(reliability.social_url(A), reliability.social_url(A.replace("first", "other") + "?s=20"))

    def test_working_recheck_and_official_have_distinct_criteria(self):
        self.assertEqual(self.validate([community(), working()])["state"], "working")
        incomplete = working()
        incomplete["test"]["version"] = "fino alla patch 930"
        with self.assertRaisesRegex(ValueError, "version"):
            self.validate([community(), incomplete])
        official = {"state": "official", "date": DAY.isoformat(), "note": "Fonte primaria di prova.",
                    "sources": [A]}
        with self.assertRaisesRegex(ValueError, "official source"):
            self.validate([official])
        official["sources"] = [OFFICIAL]
        self.assertEqual(self.validate([official], {OFFICIAL})["state"], "official")

    def test_only_a_later_relevant_game_patch_reopens_working(self):
        prior = working()
        prior["date"] = "2026-12-02"
        doc = {"date": "2026-12-04", "reviewed": "2026-12-05", "platforms": ["PS5"],
               "official_source": OFFICIAL}
        history = reliability.presented([prior], today=DAY, patches=[doc])
        self.assertEqual(history[-1]["state"], "recheck")
        self.assertEqual(history[-1]["date"], doc["reviewed"])
        self.assertIn("La prova precedente", reliability.render(history))
        self.assertNotIn("<ol>", reliability.render(history))
        self.assertEqual([prior], reliability.presented([prior], today=DAY, patches=[
            {**doc, "platforms": ["Xbox Series X|S"]}, {**doc, "date": "2026-12-01"}]))
        self.assertEqual([prior, working()], reliability.presented([prior, working()], today=DAY, patches=[doc]))

    def test_real_pilot_reuses_original_release_key_and_archive_badge(self):
        row = editorial.release_at(ROUTE)
        initial = editorial.fingerprint(row)
        content = {}
        def layout(title, desc, path, body, *args, **kwargs):
            content[path] = (body, kwargs["structured"])
            return body

        editorial.build(lambda path, body: None, layout, lambda p="": editorial.BASE + p, lambda items: "")
        body, schema = content[ROUTE]
        self.assertIn(f'data-daily-editorial="{initial}"', body)
        self.assertIn('data-article-reliability="official"', body)
        self.assertIn('href="#fonti-articolo"', body)
        self.assertIn('id="fonti-articolo"', body)
        self.assertIn('Aggiornamenti precedenti', body)
        self.assertEqual(schema["datePublished"], row["published"])
        self.assertEqual(schema["url"], editorial.BASE + ROUTE)
        self.assertEqual(site_info.local_modified(ROUTE)[0], "2026-12-08")
        self.assertEqual(archive.record(next(r for r in archive.inventory() if r[0] == ROUTE))["badge"],
                         "Ufficiale")


    def test_samsung_cloud_update_preserves_release_and_remote_play_media(self):
        from xbox_cloud_tv_v1 import PATH, WIRE_TV, enrich

        released = editorial.release_at(PATH)
        fingerprint = editorial.fingerprint(released)
        self.assertNotIn("Samsung", released["answer"])
        updated = enrich(released)
        self.assertEqual(editorial.fingerprint(released), fingerprint)
        self.assertEqual(updated["procedure"]["steps"][:3], released["procedure"]["steps"])
        self.assertEqual(updated["published"], released["published"])
        self.assertEqual(updated["cover"], released["cover"])
        content = {}

        def layout(title, desc, path, body, *args, **kwargs):
            content[path] = (body, kwargs["structured"])
            return body

        editorial.build(lambda path, body: None, layout, lambda p="": editorial.BASE + p, lambda items: "")
        body, schema = content[PATH]
        self.assertIn(f'data-daily-editorial="{fingerprint}"', body)
        self.assertIn('data-article-reliability="official"', body)
        for text in ("Samsung dal 2021", "controller Bluetooth", "20 Mbps", "Wi‑Fi a 5 GHz",
                     "tempo cloud", "ore acquistabili", "non rende gratuito il gioco"):
            self.assertIn(text, body)
        self.assertIn(WIRE_TV, schema["citation"])
        self.assertEqual(schema["datePublished"], released["published"])
        self.assertEqual(schema["url"], editorial.BASE + PATH)
        self.assertEqual(site_info.local_modified(PATH)[0], "2026-12-09")
        second = body.split('data-editorial-step="2"', 1)[1].split('data-editorial-step="3"', 1)[0]
        self.assertIn("xbox-series-s-asmodean.webp", second)
        self.assertNotIn("Samsung", second)

    def test_xbox_wire_official_exception_only_accepts_reviewed_url_and_route(self):
        from xbox_cloud_tv_v1 import PATH, WIRE_TV

        history = {"state": "official", "date": "2026-12-09", "note": "Annuncio Xbox TV Samsung verificato.",
                   "sources": [WIRE_TV]}
        for route, ref, allowed in ((PATH, WIRE_TV, True), (ROUTE, WIRE_TV, False),
                                    (PATH, WIRE_TV + "?x=1", False)):
            with self.subTest(route=route, ref=ref):
                row = {**history, "sources": [ref]}
                kwargs = dict(citations={ref}, published=None, today=date(2026, 12, 9), path=route)
                if allowed:
                    self.assertEqual(reliability.validate([row], **kwargs), row)
                else:
                    with self.assertRaisesRegex(ValueError, "official source required"):
                        reliability.validate([row], **kwargs)


class CommunityPublisherTest(unittest.TestCase):
    def setUp(self):
        # Reuse the production publisher's image fixture without collecting its tests twice.
        from test_daily_editorial import candidate, test_cover
        from pathlib import Path
        from tempfile import TemporaryDirectory
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.enterContext(patch.object(editorial, "MEDIA", root))
        self.row = candidate()
        self.row["cover"]["sha256"] = test_cover(root / (self.row["id"] + ".jpg"))
        self.row.update(status="Community", verified="2026-12-07", reliability=[community()])
        self.row["sources"] = [{**s, "url": url} for s, url in zip(self.row["sources"], (A, B), strict=True)]

    def test_eligible_pilot_passes_existing_media_and_editorial_gates(self):
        self.row["cover"]["review_by"] = "2026-12-15"
        editorial.review(self.row, DAY)
        from editorial_originality_v1 import validate
        approval = {k: "Attestazione completa per il test" for k in (
            "reviewer", "independent_structure", "value_added", "platform", "game_version", "verification_method")}
        approval["fingerprint"] = signature(self.row)
        test_review = {"items": {self.row["id"]: approval}}
        def attest(row, sources):
            validate(row, sources, registry=test_review)
        with patch("editorial_originality_v1.validate", side_effect=attest), patch.object(editorial, "get") as get:
            selected, _ = editorial.select([self.row], [], {self.row["related"][0]: "Esistente"}, set(), DAY)
            self.assertEqual(selected["status"], "Community")
            get.assert_not_called()
            self.row["answer"] += " Modifica non revisionata."
            selected, blocked = editorial.select([self.row], [], {self.row["related"][0]: "Esistente"}, set(), DAY)
            self.assertIsNone(selected)
            self.assertIn("review missing or stale", blocked[0])

    def test_missing_proof_cannot_enter_the_daily_queue(self):
        del self.row["reliability"]
        with self.assertRaisesRegex(ValueError, "reliability history"):
            editorial.review(self.row, DAY)


if __name__ == "__main__":
    unittest.main()
