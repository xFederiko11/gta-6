from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import re
import unittest
from unittest.mock import patch

from leonida_daily_v1 import PICKS, render
from growth_tracking_v1 import enhance


class DailyPickTests(unittest.TestCase):
    def html_at(self, instant):
        return render(lambda s: "/gta-6/" + s, instant)

    def test_one_distinct_pick_for_each_day(self):
        monday = datetime(2026, 12, 7, 12, tzinfo=timezone.utc)
        identities = []
        for offset in range(7):
            html = self.html_at(monday + timedelta(days=offset))
            self.assertEqual(len(re.findall(r'data-leonida-weekday="\d" hidden', html)), 6)
            self.assertIn(f'data-leonida-weekday="{offset}">', html)
            identities.append(PICKS[offset][3])
            self.assertEqual(html.count('<summary>'), 1)
        self.assertEqual(len(set(identities)), 7)

    def test_thursday_and_archive_point_to_southside_with_the_trigger(self):
        html = self.html_at(datetime(2026, 12, 10, 12, tzinfo=timezone.utc))
        card = html.split('data-leonida-weekday="3">', 1)[1].split('</div>', 1)[0]
        archive = html.split('<details class="leonida-daily-library">', 1)[1]
        self.assertIn("apri il post 1010 su Snapmatic prima di fotografare", card)
        for surface in (card, archive):
            self.assertIn("Apri il post 1010 per Southside", surface)
            self.assertIn('href="/gta-6/garage-gratuiti/southside-storage/"', surface)

    def test_privacy_discloses_daily_click_types_and_path_only_with_umami(self):
        import build_site
        for config in ("", "12345678-1234-1234-1234-123456789abc"):
            with (patch.dict("os.environ", {"UMAMI_WEBSITE_ID": config}),
                  patch.object(build_site, "crumbs", return_value=""),
                  patch.object(build_site, "layout", side_effect=lambda title, desc, path, body, **kwargs: body),
                  patch.object(build_site, "write") as write):
                build_site.privacy_page()
            name, page = write.call_args.args
            self.assertEqual(name, "privacy/index.html")
            for marker in ('<code>daily-pick-open</code>', '<code>daily-archive-open</code>',
                           'anche il percorso della guida aperta'):
                if config:
                    self.assertIn(marker, page)
                else:
                    self.assertNotIn(marker, page)

    def test_rolls_over_at_rome_midnight_in_winter_and_summer(self):
        for old, new in ((datetime(2026, 12, 6, 22, 59, tzinfo=timezone.utc),
                          datetime(2026, 12, 6, 23, tzinfo=timezone.utc)),
                         (datetime(2026, 7, 5, 21, 59, tzinfo=timezone.utc),
                          datetime(2026, 7, 5, 22, tzinfo=timezone.utc))):
            self.assertIn('data-leonida-weekday="6">', self.html_at(old))
            self.assertIn('data-leonida-weekday="0">', self.html_at(new))

    def test_only_local_guides_no_copy_of_media_or_new_article_markers(self):
        class Links(HTMLParser):
            hrefs = []
            def handle_starttag(self, tag, attrs):
                if tag == 'a':
                    self.hrefs.append(dict(attrs)['href'])
        parser = Links()
        html = self.html_at(datetime(2026, 12, 7, tzinfo=timezone.utc))
        parser.feed(html)
        self.assertEqual(set(parser.hrefs), {'/gta-6/' + x[3] for x in PICKS})
        self.assertTrue(all(re.fullmatch(r'/gta-6/(?:[a-z0-9-]+/)+', x) for x in parser.hrefs))
        for marker in ('<iframe', '<img', 'data-chronology-path', 'data-daily-editorial'):
            self.assertNotIn(marker, html)
        self.assertNotIn('data-umami-event', html)

    def test_analytics_only_when_configured_and_for_known_public_guides(self):
        day = datetime(2026, 12, 7, tzinfo=timezone.utc)
        html = render(lambda s: "https://xfederiko11.github.io/gta-6/" + s, day)
        html = "<head></head>" + html + (
            '<a href="https://other.example/gta-6/salvare-auto/" data-leonida-link="pick">Offsite</a>'
            '<a href="https://xfederiko11.github.io/gta-6/unknown/" data-leonida-link="pick">Unknown</a>'
        )
        self.assertEqual(enhance(html, None), html)
        self.assertNotIn('data-umami-event', html)
        tracked = enhance(html, "12345678-1234-1234-1234-123456789abc")
        self.assertEqual(tracked.count('data-umami-event="daily-pick-open"'), 7)
        self.assertEqual(tracked.count('data-umami-event="daily-archive-open"'), 7)
        self.assertIn('data-umami-event-guide="salvare-auto/"', tracked)
        for event in ("daily-pick-open", "daily-archive-open"):
            self.assertIn(f'data-umami-event="{event}" data-umami-event-guide="garage-gratuiti/southside-storage/"', tracked)


if __name__ == "__main__":
    unittest.main()
