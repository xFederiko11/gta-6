"""Production contracts for the text-first, single-game homepage."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import re
import unittest

BASE = 'https://xfederiko11.github.io/gta-6/'

class HomeLinks(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.promotional=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='a' and attrs.get('href'): self.links.append(attrs['href'])
        if tag=='img' and 'data-promotional-media' in attrs: self.promotional.append(attrs)


class ClouxHomepageTests(unittest.TestCase):
    def setUp(self):
        self.root=Path('_site')
        self.page=(self.root/'index.html').read_text(encoding='utf-8')

    def test_home_is_text_first_and_respects_media_rights(self):
        parser=HomeLinks(); parser.feed(self.page)
        self.assertIn('data-home-clarity',self.page)
        self.assertNotIn('data-hero-slideshow',self.page)
        self.assertNotIn('id="hero-slides"',self.page)
        self.assertEqual(parser.promotional,[])
        self.assertIn('id="hc-query"',self.page)
        self.assertIn('id="hc-suggestions"',self.page)
        self.assertIn('role="listbox"',self.page)
        self.assertIn('Cosa vuoi fare?',self.page)
        for label in ('Missioni e attività','Veicoli','Collezionabili','Trofei','100%'):
            self.assertIn(label,self.page)
        self.assertIn('Articoli recenti',self.page)
        self.assertIn('https://www.rockstargames.com/VI/launch-trailer',self.page)
        self.assertIn('https://x.com/xFederiko11',self.page)
        self.assertNotIn('data-sunset-layout',self.page)
        self.assertNotIn('data-x-timeline-load',self.page)
        self.assertNotIn('class="twitter-timeline"',self.page)
        self.assertNotIn('magazine-quick-search-v1.js',self.page)

    def test_home_links_resolve_to_existing_pages(self):
        parser=HomeLinks(); parser.feed(self.page)
        for link in parser.links:
            if not link.startswith(BASE): continue
            path=unquote(urlsplit(link).path).removeprefix('/gta-6/')
            if path.endswith('/'):
                self.assertTrue((self.root/path/'index.html').is_file(),link)

    def test_search_and_keyboard_pagination_contract(self):
        script=Path('site/assets/home-clarity-v1.js').read_text(encoding='utf-8')
        self.assertIn('const pageSize = 8',script)
        self.assertIn('ArrowDown',script)
        self.assertIn('ArrowUp',script)
        self.assertIn('Escape',script)
        self.assertIn('Vai alla pagina successiva',script)
        self.assertIn('Continua →',script)
        self.assertIn('aria-expanded',script)

if __name__=='__main__': unittest.main()
