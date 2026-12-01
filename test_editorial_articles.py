"""Verify the imported originals and real article/catalog output, offline."""
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from html.parser import HTMLParser
import hashlib
import json
import unittest
import editorial_articles as editorial

BASE='https://xfederiko11.github.io/gta-6/'


class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.steps=[];self.pager=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='nav' and 'data-archive-pager' in a:self.pager=True
        if tag=='a' and a.get('href'):
            self.links.append(a['href'])
            if self.pager:
                for direction in ('archive-next','archive-prev'):
                    if direction in a.get('class','').split():self.steps.append((a['href'],direction))
    def handle_endtag(self,tag):
        if tag=='nav':self.pager=False


def local_path(href,current=''):
    target=urlsplit(urljoin(BASE+current,href));base=urlsplit(BASE)
    if (target.scheme,target.netloc)!=(base.scheme,base.netloc) or target.query or target.fragment:
        return None
    return target.path.removeprefix(base.path) if target.path.startswith(base.path) else None


def archive_discovery(root):
    """Follow the reader's actual next/previous links, never filesystem globbing."""
    import re
    pending=['articoli/'];pages={};discovered=set()
    while pending:
        path=pending.pop()
        if path in pages:continue
        parser=Links();parser.feed((root/path/'index.html').read_text(encoding='utf-8'))
        discovered.update(filter(None,(local_path(href,path) for href in parser.links)))
        steps=[]
        for href,direction in parser.steps:
            target=local_path(href,path)
            assert target and re.fullmatch(r'articoli/(?:pagina/[1-9][0-9]*/)?',target), (path,href)
            steps.append((target,direction));pending.append(target)
        pages[path]=steps
    for path,steps in pages.items():
        for target,direction in steps:
            reverse='archive-prev' if direction=='archive-next' else 'archive-next'
            assert (path,reverse) in pages[target], (path,target,'missing return pagination link')
    return discovered,set(pages)


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images=[]
    def handle_starttag(self, tag, attrs):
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
        photos=[im for im in parser.images if '/assets/rockstar/' in im.get('src','')]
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
        home_links=Links();home_links.feed(home)
        self.assertIn('articoli/',{local_path(href) for href in home_links.links})
        discoverable,_=archive_discovery(root)
        for article in articles:
            with self.subTest(path=article['path']):
                page=(root/article['path']/'index.html').read_text(encoding='utf-8')
                parser=Images();parser.feed(page)
                photos=[im for im in parser.images if '/assets/rockstar/' in im.get('src','')]
                self.assertEqual(len(photos),len(article['sections']))
                self.assertEqual(len({im['src'] for im in photos}),len(photos))
                self.assertIn(article['path'],discoverable)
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

    def test_imported_article_remains_discoverable_after_pagination_boundary(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        import article_chronology_v1 as chronology
        original='articoli/gta-vi-leonida-sei-luoghi/'
        rows=[('articoli/earlier-'+str(i)+'/', 'Articolo '+str(i),'Approfondimenti','2026-11-25') for i in range(24)]
        rows.append((original,'Sei luoghi di Leonida','Approfondimenti','2026-11-24'))
        new=('articoli/gta-vi-ps5-remote-play-smartphone/','Remote Play su smartphone','Guide legittime','2026-12-01')
        with TemporaryDirectory() as temporary:
            root=Path(temporary)
            for inventory in (rows,[new,*rows]):
                with patch.object(chronology,'inventory',return_value=inventory):
                    for number in range(1,chronology.total_pages(inventory)+1):
                        path=root/chronology.page_path(page=number)/'index.html'
                        path.parent.mkdir(parents=True,exist_ok=True)
                        path.write_text(chronology.render(lambda p:BASE+p,archive=True,page=number),encoding='utf-8')
                discovered,visited=archive_discovery(root)
                self.assertIn(original,discovered)
                first=(root/'articoli/index.html').read_text()
                self.assertEqual(original in first,len(inventory)==25)
                if len(inventory)>25:self.assertIn('articoli/pagina/2/',visited)
            second=root/'articoli/pagina/2/index.html';complete=second.read_text()
            second.write_text(complete.replace('archive-prev','broken-prev'),encoding='utf-8')
            with self.assertRaisesRegex(AssertionError,'missing return pagination link'):archive_discovery(root)
            second.write_text(complete,encoding='utf-8')
            # A generated page2 or a numeric link alone cannot satisfy reachability.
            first=root/'articoli/index.html'
            first.write_text(first.read_text().replace('archive-next','broken-next'),encoding='utf-8')
            discovered,visited=archive_discovery(root)
            self.assertNotIn(original,discovered)
            self.assertNotIn('articoli/pagina/2/',visited)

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
