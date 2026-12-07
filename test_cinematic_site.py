"""Photo delivery, navigation and evidence boundaries for the new visual site."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import unittest
from PIL import Image
import cinematic_site as c


class Images(HTMLParser):
    def __init__(self):
        super().__init__();self.images=[];self.anchors=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='img' and 'data-promotional-media' in a:self.images.append(a)
        if tag=='a' and a.get('href'):self.anchors.append(a['href'])


class CinematicTests(unittest.TestCase):
    def test_home_photos_are_light_local_attributed_and_distinct(self):
        root=Path('_site');page=(root/'index.html').read_text(encoding='utf-8')
        parser=Images();parser.feed(page)
        self.assertEqual(len(parser.images),16)
        self.assertGreaterEqual(len({i['src'] for i in parser.images}),12)
        self.assertEqual(sum(i['loading']=='eager' for i in parser.images),1)
        self.assertEqual(parser.images[0]['fetchpriority'],'high')
        self.assertIn(c.media_name('Vice_City_27.jpg',960),parser.images[0]['src'])
        self.assertIn('Immagine promozionale: © Rockstar Games / Take-Two Interactive',page)
        self.assertIn(c.MAGAZINE_SOURCE,parser.anchors)
        self.assertLess(page.index('data-magazine-hero'),page.index('data-hero-slideshow'))
        self.assertIn('data-hero-manual',page)
        for image in parser.images:
            self.assertIn('Rockstar Games',image['alt'])
            self.assertIn('srcset',image)
            self.assertNotIn('data-visual-image',image)
            rel=unquote(urlsplit(image['src']).path.removeprefix('/gta-6/'))
            file=root/rel
            self.assertTrue(file.is_file(),rel)
            self.assertLess(file.stat().st_size,350_000)
        self.assertFalse((root/'assets/rockstar/gta-vi/originals').exists())

    def test_every_discovery_destination_exists(self):
        root=Path('_site');page=(root/'index.html').read_text(encoding='utf-8')
        parser=Images();parser.feed(page)
        for link in parser.anchors:
            if not link.startswith(c.BASE):continue
            path=urlsplit(link).path.removeprefix('/gta-6/')
            if path.endswith('/'):
                self.assertTrue((root/path/'index.html').is_file(),link)
        for slug,*_ in c.PLACES:
            self.assertIn('id="place-'+slug+'"',page)
            self.assertIn('aria-controls="place-'+slug+'"',page)
        self.assertIn('prefers-reduced-motion',Path('site/assets/cinematic-v3.css').read_text())

    def test_first_screen_links_to_indexable_car_save_guide(self):
        """GSC car-saving queries should reach the precise article in one click."""
        import xml.etree.ElementTree as ET
        root=Path('_site')
        page=(root/'index.html').read_text(encoding='utf-8')
        target='https://xfederiko11.github.io/gta-6/salvare-auto/'
        self.assertIn('href="'+target+'">Come salvare un’auto in GTA 6</a>',page)
        self.assertIn('Come salvare le auto in GTA VI',page)
        self.assertEqual(page.count('class="focus-choice"'),3)
        self.assertTrue((root/'salvare-auto/index.html').exists())
        body=(root/'salvare-auto/index.html').read_text(encoding='utf-8')
        self.assertIn('<link rel="canonical" href="'+target+'"',body)
        self.assertNotIn('name="robots" content="noindex',body)
        sitemap=ET.parse(root/'sitemap.xml')
        self.assertIn(target,[x.text for x in sitemap.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')])

    def test_mobile_routes_and_home_assets_are_scoped(self):
        page=Path('_site/index.html').read_text(encoding='utf-8')
        routes=page.split('class="mag-routes"',1)[1].split('</nav>',1)[0]
        self.assertEqual(routes.count('<a '),4)
        for label,target,_ in c.TASKS:
            self.assertIn(c.BASE+target,routes,label)
        self.assertIn('home-magazine-v1.css?v=',page)
        self.assertNotIn('home-magazine-v1.css?v=',(Path('_site')/'salvare-auto/index.html').read_text())
        self.assertIn('data-magazine-photo-nav',page)
        self.assertIn('data-magazine-search',page)
        self.assertIn('id="ultimi-articoli"',page)

    def test_landing_pages_have_contextual_covers(self):
        for path in c.COVERS:
            page=(Path('_site')/path/'index.html').read_text(encoding='utf-8')
            from social_cards_v2 import is_article
            if is_article(page,path):
                self.assertNotIn('class="ci-section-cover"',page,path)
                self.assertEqual(page.count('data-article-cover="shared-social"'),1,path)
            else:
                self.assertIn('class="ci-section-cover"',page,path)
                self.assertIn('Immagine promozionale ufficiale',page,path)

    def test_slideshow_has_thirty_two_real_responsive_originals(self):
        import json,re
        page=Path('_site/index.html').read_text(encoding='utf-8')
        raw=re.search(r'<script type="application/json" id="hero-slides">(.*?)</script>',page).group(1)
        slides=json.loads(raw)
        self.assertEqual(len(slides),32)
        self.assertEqual(len({s['name'] for s in slides}),32)
        self.assertNotIn('Jason_and_Lucia_03.jpg',{s['name'] for s in slides})
        for slide in slides:
            rel=unquote(urlsplit(slide['src']).path.removeprefix('/gta-6/'))
            self.assertTrue((Path('_site')/rel).is_file())
            self.assertIn('Rockstar Games',slide['alt'])
        self.assertIn('data-hero-toggle',page)
        self.assertIn('data-hero-prev',page)
        self.assertIn('data-hero-next',page)


if __name__=='__main__':unittest.main()
