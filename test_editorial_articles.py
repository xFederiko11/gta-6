"""Verify the imported originals and real article/catalog output, offline."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
from html.parser import HTMLParser
import hashlib
import json
import unittest
from article_chronology_v1 import PAGE_SIZE, inventory
import editorial_articles as editorial


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images=[]
        self.card_links=[]
    def handle_starttag(self, tag, attrs):
        if tag == 'a' and 'data-chronology-path' in dict(attrs):
            self.card_links.append(dict(attrs)['href'])
        if tag == 'img':
            self.images.append(dict(attrs))


class EditorialTests(unittest.TestCase):
    def test_all_originals_match_the_supplied_archive_hashes(self):
        library, articles, images=editorial.load()
        self.assertEqual(len(images),189)
        for row in library['assets']:
            data=(editorial.LIBRARY/row['file']).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(),row['sha256'],row['file'])
            self.assertEqual(len(data),row['bytes'])
        self.assertNotIn('/Users/',json.dumps(library))

    def test_article_and_gallery_use_real_local_photographs(self):
        root=Path('_site')
        if not (root/'articoli').is_dir():
            self.skipTest('Generated site not available')
        _,articles,_=editorial.load()
        article=articles[0]
        page=(root/article['path']/'index.html').read_text(encoding='utf-8')
        parser=Images();parser.feed(page)
        photos=[im for im in parser.images if '/assets/rockstar/' in im.get('src','') and
                im.get('data-promotional-media')!='rockstar']
        self.assertEqual(len(photos),6)
        self.assertEqual(len({p['src'] for p in photos}),6)
        self.assertEqual(page.count('<h1'),1)
        self.assertIn('"datePublished":"2026-11-24"',page)
        for image in photos:
            rel=unquote(urlsplit(image['src']).path.removeprefix('/gta-6/'))
            self.assertTrue((root/rel).is_file(),rel)
            self.assertIn('Rockstar',image['alt'])
            self.assertIn('srcset',image)
        gallery=(root/editorial.GALLERY_PATH/'index.html').read_text(encoding='utf-8')
        self.assertEqual(gallery.count('data-rg-card '),189)
        self.assertIn('Rockstar Games',gallery)
        sitemap=(root/'sitemap.xml').read_text(encoding='utf-8')
        self.assertIn(article['path'],sitemap)
        home=(root/'index.html').read_text(encoding='utf-8')
        home_links=Images();home_links.feed(home)
        catalog=inventory()
        expected=[row[0] for row in catalog[:PAGE_SIZE]]
        self.assertEqual([urlsplit(link).path for link in home_links.card_links], ['/gta-6/'+path for path in expected])
        index=(root/'articoli/index.html').read_text(encoding='utf-8')
        archive_pages=[root/'articoli/index.html',*sorted((root/'articoli/pagina').glob('*/index.html'))]
        archive={p:p.read_text(encoding='utf-8') for p in archive_pages}
        for p in archive_pages[1:]:
            self.assertIn(p.parent.relative_to(root).as_posix()+'/',index)
        for article in articles:
            with self.subTest(path=article['path']):
                page=(root/article['path']/'index.html').read_text(encoding='utf-8')
                parser=Images();parser.feed(page)
                photos=[im for im in parser.images if '/assets/rockstar/' in im.get('src','') and
                        im.get('data-promotional-media') != 'rockstar']
                self.assertEqual(len(photos),len(article['sections']))
                self.assertEqual(len({im['src'] for im in photos}),len(photos))
                self.assertTrue(any(article['path'] in html for html in archive.values()),article['path'])
                position=[row[0] for row in catalog].index(article['path'])
                archive_number=position//PAGE_SIZE+1
                archive_path=root/('articoli/index.html' if archive_number==1 else f'articoli/pagina/{archive_number}/index.html')
                self.assertIn('/gta-6/'+article['path'],archive[archive_path])
                self.assertIn(article['path'],sitemap)
                self.assertIn('"datePublished":"'+article['published']+'"',page)
                for section in article.get('related',[]):
                    self.assertIn('/gta-6/'+section['path'],page)
                    self.assertTrue((root/section['path']/'index.html').is_file())
                for im in photos:
                    self.assertIn('Rockstar',im['alt'])
                    self.assertTrue((root/unquote(urlsplit(im['src']).path.removeprefix('/gta-6/'))).is_file())
                    from PIL import Image
                    for variant in im['srcset'].split(', '):
                        url,width=variant.rsplit(' ',1)
                        derivative=root/unquote(urlsplit(url).path.removeprefix('/gta-6/'))
                        self.assertTrue(derivative.is_file())
                        with Image.open(derivative) as photo:
                            self.assertEqual(photo.width,int(width.removesuffix('w')))

    def test_tallaloko_step_two_preserves_exterior_and_adds_link_only_workbench(self):
        import permanent_boosts_v1 as boosts
        photo = 'https://img.gtaboss.gg/articles/gta-6-mushroom-trip-hero-camp.webp'
        video = 'https://www.youtube.com/watch?v=rhwfYZfsmFc&amp;t=45s'
        owner = 'mushroom-trip-lago-tallaloko'
        uses = []
        for row in boosts.read():
            markup = boosts.procedure(row)
            for number in range(1, len(row['steps']) + 1):
                step = markup.split(f'<li data-boost-step="{number}">', 1)[1].split('</li>', 1)[0]
                if video in step:
                    uses.append((row['id'], number))
                    self.assertLess(step.index(photo), step.index(video))
                    self.assertEqual(step.count(video), 1)
                    self.assertIn('scatola con un occhio dipinto', step)
                    self.assertIn('Postmode (0:45)', step)
                    self.assertEqual(step.count('rel="noopener noreferrer"'), 2)
                    for tag in ('<iframe', '<img', 'data-step-video-id', 'data-load-youtube'):
                        self.assertNotIn(tag, step)
        self.assertEqual(uses, [(owner, 2)])

    def test_tallaloko_rejects_unreviewed_side_links(self):
        from copy import deepcopy
        from unittest.mock import patch
        import permanent_boosts_v1 as boosts
        data = json.loads(boosts.DATA.read_text(encoding="utf-8"))
        original = next(row for row in data['articles'] if row['id'] == 'mushroom-trip-lago-tallaloko')
        for change in ('wrong step', 'wrong timestamp', 'missing exterior'):
            modified = deepcopy(original)
            second = modified['steps'][1]
            if change == 'wrong step':
                modified['steps'][2]['supplemental_visual'] = second.pop('supplemental_visual')
            elif change == 'wrong timestamp':
                wrong = second['supplemental_visual']['url'] = second['supplemental_visual']['url'].replace('45s', '46s')
                modified['sources'].append({'title': 'Timestamp non verificato', 'url': wrong})
            else:
                second.pop('visual')
            with self.subTest(change=change), patch.object(boosts, 'DATA') as mocked:
                mocked.read_text.return_value = json.dumps({'articles': [modified]})
                with self.assertRaisesRegex(ValueError, 'Unreviewed supplemental visual link'):
                    boosts.read()

    def test_generated_tallaloko_preserves_canonical_and_links_both_sources(self):
        path = 'articoli/mushroom-trip-lago-tallaloko/'
        canonical = 'https://xfederiko11.github.io/gta-6/' + path
        root = Path('_site')
        target = root / path / 'index.html'
        if not target.is_file():
            self.skipTest('Generated site not available')
        html = target.read_text(encoding='utf-8')
        self.assertIn(f'<link rel="canonical" href="{canonical}">', html)
        self.assertEqual((root / 'sitemap.xml').read_text(encoding='utf-8').count('<loc>'+canonical+'</loc>'), 1)
        second = html.split('<li data-boost-step="2">', 1)[1].split('</li>', 1)[0]
        self.assertIn('https://img.gtaboss.gg/articles/gta-6-mushroom-trip-hero-camp.webp', second)
        self.assertIn('https://www.youtube.com/watch?v=rhwfYZfsmFc&amp;t=45s', second)
        self.assertNotIn('<iframe', html)
        self.assertNotIn('youtube-nocookie.com/embed/', html)

    def test_eight_distinct_boost_guides_and_hub(self):
        import permanent_boosts_v1 as boosts
        from collections import Counter
        import re
        rows=boosts.read()
        self.assertEqual(Counter(row['boost'] for row in rows),
                         dict(resistenza=3,salute=2,concentrazione=2,tutte=1))
        self.assertEqual(len({row['hero'] for row in rows}),8)
        root=Path('_site')
        if not (root/'sitemap.xml').exists():
            self.skipTest('Generated site not available')
        page=lambda path: (root/path/'index.html').read_text(encoding='utf-8')
        self.assertIn('guide-e-tutorial/#potenziamenti-permanenti"',page(''))
        hub=page('guide-e-tutorial').split('id="potenziamenti-permanenti"',1)[1].split('</section>',1)[0]
        self.assertEqual(hub.count('<li><a href='),8)
        self.assertIn('id="strategia-jason-lucia"',hub)
        self.assertIn('Primo incontro da solo, finale in due',hub)
        self.assertIn('non significa «un livello in più» né «tutto al massimo»',hub)
        self.assertIn('Rumba per Jason',hub)
        self.assertIn('livello 5 di Forza per Lucia',hub)
        self.assertIn('fino a VCIA Takedown',hub)
        self.assertIn('livello Fitness può non cambiare',hub)
        self.assertEqual(hub.count('<strong>Chi può farla:</strong>'),8)
        self.assertEqual(hub.count('<strong>Chi riceve il bonus:</strong>'),8)
        self.assertIn('Il bonus al compagno presente è riportato da alcune guide, ma non è garantito.',hub)
        self.assertIn('a chi mangia la fragola offerta da Kyle',hub)
        for live_path in ('guide-e-tutorial/poligoni-concentrazione/',
                          'guide-e-tutorial/meditazione-capitolo-1/'):
            self.assertIn('/gta-6/'+live_path+'"',hub)
            self.assertTrue((root/live_path/'index.html').is_file())
        sitemap=(root/'sitemap.xml').read_text(encoding='utf-8')
        for row in rows:
            path=boosts.path(row)
            with self.subTest(path=path):
                article=page(path)
                self.assertEqual(article.count('<h1'),1)
                self.assertRegex(article,r'<link rel="canonical" href="[^"]*'+re.escape(path)+r'"')
                procedure=article.split('id="procedura"',1)[1].split('</section>',1)[0]
                self.assertEqual(procedure.count('data-boost-step='),len(row['steps']))
                self.assertIn('<details><summary>',procedure)
                from html import escape
                for field in ('who','recipient','repeat'):
                    self.assertIn(escape(row['players'][field]),procedure)
                self.assertLess(procedure.index('Chi riceve il bonus'),procedure.index('<details>'))
                self.assertIn('/gta-6/guide-e-tutorial/#strategia-jason-lucia"',article)
                if row['id']=='quest-alieni-ufo':
                    self.assertIn('riunisci Jason e Lucia',procedure)
                    self.assertIn('Una barra piena o un trofeo non provano',procedure)
                    self.assertIn('tacca verticale',procedure)
                    self.assertIn('non è garantito',procedure)
                sources=article.split('class="ed-sources"',1)[1].split('</section>',1)[0]
                self.assertEqual(sources.count('<li>'),len(row['sources']))
                self.assertIn('/gta-6/'+path+'"',hub)
                self.assertIn(path,sitemap)

    def test_key_lento_uses_existing_preview_assets_not_step_evidence(self):
        root=Path('_site')
        if not (root/'articoli').is_dir():
            self.skipTest('Generated site not available')
        path='articoli/gta-vi-ultimate-edition-auto-garage/'
        page=(root/path/'index.html').read_text(encoding='utf-8')
        self.assertIn('href="#key-lento-capitolo-1"',page)
        self.assertEqual(page.count('id="key-lento-capitolo-1"'),1)
        self.assertLess(page.index('A casa di Jason, dopo la prima missione'),
                        page.index('Da Joey con il Ganado, durante Just a Scratch'))
        self.assertIn('Pro Builds → Full Kits → Retro Build – Ultimate Edition',page)
        self.assertIn('https://fbritoferreira.github.io/gta6/?id=safehouse-001',page)
        self.assertIn('https://fbritoferreira.github.io/gta6/?id=vehicle-mod-shop-006',page)
        self.assertIn('non verificano il punto sulla mappa',page)
        parser=Images();parser.feed(page)
        photos=[im for im in parser.images if im.get('data-promotional-media')=='rockstar']
        self.assertEqual(len(photos),3)
        self.assertEqual({im['src'].rsplit('/',1)[1] for im in photos}, {
            'b51017c4fd8cb6045f91-480.webp','757f16540da983d22da4-480.webp','00af6e58787bb545029f-480.webp',
        })
        for im in photos:
            self.assertIn('Rockstar Games',im['alt'])
            self.assertNotIn('srcset',im)
            self.assertTrue((root/urlsplit(im['src']).path.removeprefix('/gta-6/')).is_file())
        self.assertEqual(page.count('Immagine promozionale: © Rockstar Games'),3)
        self.assertIn('rel="canonical" href="https://xfederiko11.github.io/gta-6/'+path+'"',page)
        self.assertIn('<meta property="og:image" content="https://xfederiko11.github.io/gta-6/'
                      'assets/social-cards/171022947079bb0c.jpg">',page)
        self.assertIn('<meta name="gta6:share-summary" content="Rideout Customs, interni, collezione Wyman '
                      'e veicoli del rifugio: quattro immagini ufficiali. Non sono istruzioni di sblocco.">',page)

    def test_x_draft_uses_four_distinct_originals_and_stays_a_draft(self):
        draft=json.loads(Path('editorial/x/gta-vi-leonida-sei-luoghi.json').read_text(encoding='utf-8'))
        self.assertEqual(draft['status'],'draft')
        self.assertEqual(len(draft['images']),4)
        self.assertEqual(len({im['file'] for im in draft['images']}),4)
        import re
        weighted=re.sub(r'https?://\S+','x'*23,draft['text'])
        self.assertLessEqual(len(weighted)+1,280)
        for image in draft['images']:
            self.assertTrue(Path(image['file']).is_file())
            self.assertTrue(image['alt'])


if __name__=='__main__':
    unittest.main()
