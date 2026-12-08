from pathlib import Path
import unittest

import mask_step_media_v1 as media
from reader_experience import BASE, transform


class MasksStepMediaTests(unittest.TestCase):
    def page(self, clips=media.CLIPS):
        players = ''.join(media.render({"video_ref": {"id": own[0], "start": own[1], "label": "Fonte originale"}}, n)
                          for n, own in enumerate(clips, 1))
        return f'<html lang="it"><head><link rel="canonical" href="{BASE}{media.PATH}"></head><body>{players}</body></html>'

    def test_exact_timestamps_and_privacy(self):
        html = transform(self.page(), version="fixture")
        self.assertEqual(html.count("data-mask-step-video="), 9)
        self.assertIn('data-step-video-id="6n_NmMcxu-8" data-step-video-seconds="88"', html)
        self.assertIn("Guarda da 1:28", html)
        self.assertIn("watch?v=6n_NmMcxu-8&amp;t=88s", html)
        self.assertEqual(html.count("step-video-opt-in-v1.js"), 1)
        self.assertEqual(html.count("step-video-opt-in-v1.css"), 1)
        self.assertNotIn("<iframe", html)
        self.assertNotRegex(html, r'<img[^>]+(?:youtube|fbritoferreira)')
        self.assertEqual(html.count("Apri lo screenshot di gioco"), 2)

    def test_wrong_timestamp_missing_player_and_eager_iframe_are_rejected(self):
        html = self.page()
        for bad in (html.replace('data-step-video-seconds="88"', 'data-step-video-seconds="89"', 1),
                    self.page(media.CLIPS[:-1]), html.replace('</body>', '<iframe></iframe></body>')):
            with self.subTest(page=bad[:130]), self.assertRaises(ValueError):
                transform(bad, version="fixture")

    def test_built_article_retains_maps_and_video_under_its_step(self):
        path = Path("_site") / media.PATH / "index.html"
        if not path.exists():
            self.skipTest("build public guide first")
        html = path.read_text()
        self.assertEqual(html.count("data-reviewed-step-map="), 8)
        self.assertEqual(html.count("data-mask-step-video="), 9)
        for n in range(1,10):
            step = html.split(f'data-editorial-step="{n}"', 1)[1]
            next_step = step.find(f'data-editorial-step="{n+1}"')
            self.assertIn(f'data-mask-step-video="{n}"', step if next_step == -1 else step[:next_step])
        self.assertNotIn("youtube-nocookie.com/embed/", html)
