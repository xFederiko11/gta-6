"""Phase one GTA VI Italia redesign: calm entry points, no broken flow."""
from pathlib import Path
import re
import unittest

SITE=Path("_site")

class SimpleHomeTests(unittest.TestCase):
    def test_four_immediate_destinations_without_public_operations(self):
        page=(SITE/"index.html").read_text(encoding="utf-8")
        self.assertIn('id="mag-title"',page)
        self.assertIn('data-magazine-hero',page)
        self.assertEqual(len(re.findall(r"<h1(?:\s|>)",page)),1)
        self.assertEqual(page.count('class="focus-choice"'),3)
        routes=page.split('class="mag-routes"',1)[1].split('</nav>',1)[0]
        self.assertEqual(routes.count('<a '),4)
        for label,target in (("Guide","guide-e-tutorial/"),("Garage","garage-gratuiti/"),
                             ("Collezionabili","collezionabili/percorsi/"),("Trofei","trofei/")):
            self.assertIn(">"+label+"</span>",routes)
            self.assertIn('/gta-6/'+target,routes)
        self.assertIn("data-hero-manual",page)
        self.assertIn("Scoperte community",page)
        self.assertIn("/gta-6/guide-e-tutorial/",page)
        self.assertIn("/gta-6/trofei/",page)
        self.assertIn("/gta-6/scoperte/",page)
        self.assertIn("Fonti chiare, curiosità accesa.",page)
        self.assertIn('https://www.rockstargames.com/newswire',page)
        self.assertEqual(page.count('class="focus-quick"'),1)
        self.assertIn('guide-e-tutorial/veicoli-per-moses/',page)
        self.assertIn('site-focus-v1.css?v=',page)
        self.assertNotIn('class="social-home-rail"',page)
        self.assertNotIn('class="v-photo-hub-invite"',page)
        self.assertNotIn('class="v-promo',page)
        self.assertNotIn('class="v-spoilerbar"',page)
        self.assertNotIn("data-visual-image",page)
        self.assertNotIn("gta-v142-publication-global",page)
        self.assertNotIn("REDDIT-LEAD",page)
        self.assertNotIn("data-admin",page)
        self.assertIn("rel=\"canonical\"",page)

    def test_task_navigation_and_search_on_home_and_articles(self):
        from navigation_v3 import MENU, SEARCH
        for path in ("index.html", "articoli/index.html", "guide-e-tutorial/index.html"):
            page = (SITE / path).read_text(encoding="utf-8")
            self.assertEqual(page.count('id="ed-site-menu"'), 1)
            self.assertIn(f'href="https://xfederiko11.github.io/gta-6/{SEARCH}"', page)
            self.assertIn('aria-label="Cerca una guida"', page)
            self.assertIn('class="r-theme-control"', page)
            self.assertNotIn('data-ed-appearance', page)
            self.assertNotIn('aria-label="Navigazione mobile"', page)
            for title, items in MENU:
                self.assertIn(title, page)
                for _, target in items:
                    self.assertIn(f'href="https://xfederiko11.github.io/gta-6/{target}"', page)
        index = (SITE / "articoli/index.html").read_text(encoding="utf-8")
        self.assertEqual(index.count('id="cerca-nel-sito"'), 1)

    def test_context_index_only_links_to_existing_sections(self):
        from sunset_blog_v1 import section_jumps
        self.assertEqual(section_jumps('<section data-id="procedura"></section>'),())
        html='<h2 id="port-gellhorn-orientation-title"></h2><section id="procedura"></section><section id="fonti"></section>'
        self.assertEqual(section_jumps(html),(("port-gellhorn-orientation-title","Dove andare"),("procedura","Passaggi"),("fonti","Fonti")))
        for route in ("garage-gratuiti/garage-storia/port-gellhorn/","garage-gratuiti/domestic-timbers/","veicoli/pfister-vanessas-growler/"):
            page=(SITE/route/"index.html").read_text(encoding="utf-8")
            self.assertIn('aria-label="Indice della guida"',page)
            nav=page.split('aria-label="Indice della guida">',1)[1].split('</nav>',1)[0]
            for ref in re.findall(r'href="#([^"]+)"',nav):
                self.assertEqual(page.count('id="'+ref+'"'),1,(route,ref))

    def test_chronology_and_strict_glitch_archive(self):
        from article_chronology_v1 import inventory,GLITCH,PAGE_SIZE,specs,tree,taxonomy,BASE,CATALOG
        rows=inventory()
        dated=[r for r in rows if r[3]]
        self.assertEqual([r[3] for r in dated],sorted([r[3] for r in dated],reverse=True))
        home=(SITE/"index.html").read_text(encoding="utf-8")
        index=(SITE/"articoli/index.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'data-chronology-path="([^"]+)"',home),[r[0] for r in rows[:PAGE_SIZE]])
        self.assertEqual(re.findall(r'data-chronology-path="([^"]+)"',index),[r[0] for r in rows[:PAGE_SIZE]])
        import json,xml.etree.ElementTree as ET
        sitemap={n.text for n in ET.parse(SITE/"sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
        catalog=json.loads((SITE/CATALOG).read_text(encoding="utf-8"))
        self.assertEqual(catalog["page_size"],25)
        self.assertEqual([x["path"] for x in catalog["items"]],[r[0] for r in rows])
        self.assertEqual(catalog["groups"],tree(rows))
        self.assertEqual(len(tree(rows)),8)
        self.assertEqual(sum(g["count"] for g in tree(rows)),len(rows))
        self.assertEqual(sum(s["count"] for g in tree(rows) for s in g["children"]),len(rows))
        self.assertEqual({taxonomy(r)[0] for r in rows if r[2]=="Glitch"},{"glitch"})
        self.assertEqual({taxonomy(r)[0] for r in rows if r[2]=="Trucchi"},{"trucchi"})
        all_archive=[]
        for group,sub,n,path,indexable,selected in specs(rows):
            page=(SITE/path/"index.html").read_text(encoding="utf-8")
            expected=selected[(n-1)*PAGE_SIZE:n*PAGE_SIZE]
            actual=re.findall(r'data-chronology-path="([^"]+)"',page)
            self.assertEqual(actual,[r[0] for r in expected],path)
            self.assertLessEqual(len(actual),PAGE_SIZE)
            self.assertIn('rel="canonical" href="'+BASE+path+'"',page)
            self.assertEqual(BASE+path in sitemap,indexable,path)
            self.assertIn('data-archive-pager',page)
            if not group:all_archive.extend(actual)
            if n*PAGE_SIZE<len(selected):
                self.assertIn("Avanti",page)
            if not indexable:self.assertIn('name="robots" content="noindex,follow"',page)
        self.assertEqual(all_archive,[r[0] for r in rows])
        for item in catalog["items"]:
            self.assertTrue(item["summary"],item["path"])
            if item["secret"]:self.assertFalse(item["image"])
            if item["image"]:
                self.assertTrue((SITE/item["image"]).is_file(),item["image"])
                self.assertEqual(item["credit"],"Screenshot autorizzato · crediti nella guida")
                from PIL import Image
                with Image.open(SITE/item["image"]) as img:
                    self.assertEqual(img.size,(480,252) if item["image"].endswith(".webp") else (1200,630))
        self.assertEqual(re.findall(r'data-chronology-path="([^"]+)"',(SITE/"glitch/index.html").read_text(encoding="utf-8")),[GLITCH])
        for path,*_ in rows:self.assertTrue((SITE/path/"index.html").is_file(),path)
        self.assertEqual(len({r[0] for r in rows}),len(rows))
        self.assertGreater(len(rows),120)
        self.assertEqual({r[2] for r in rows if r[2]=="Glitch"},{"Glitch"})
        self.assertIn('data-chronology-filters hidden',index)
        self.assertIn('article-chronology-v1.js?v=',index)
        self.assertIn('data-chronology-search',index)
        self.assertIn('data-chronology-filter',index)

    def test_magazine_seo_titles_and_priority_links(self):
        from html import unescape
        from article_chronology_v1 import archive_metadata,specs,BASE
        titles=set()
        descriptions=set()
        for group,sub,n,path,indexable,rows in specs():
            page=(SITE/path/"index.html").read_text(encoding="utf-8")
            title,desc=archive_metadata(group,sub,n)
            self.assertEqual(unescape(re.search(r"<title>(.*?)</title>",page,re.S).group(1)),title)
            self.assertEqual(unescape(re.search(r'<meta name="description" content="([^"]+)">',page).group(1)),desc)
            self.assertNotIn(title,titles,path)
            self.assertNotIn(desc,descriptions,path)
            titles.add(title);descriptions.add(desc)
            self.assertEqual(len(re.findall(r"<h1(?:\s|>)",page)),1)
            if group and n==1:
                self.assertIn('aria-label="Percorsi consigliati"',page,path)
        guide=(SITE/"guide-e-tutorial/index.html").read_text(encoding="utf-8")
        self.assertIn('data-editorial-route="salvare-auto"',guide)
        self.assertIn('href="'+BASE+'salvare-auto/"',guide)
        self.assertIn('href="'+BASE+'articoli/categoria/veicoli/"',guide)
        print("MAGAZINE_SEO_METADATA_OK",len(titles))

    def test_indexed_guide_hub_exposes_contextual_vehicle_links_without_js(self):
        from internal_link_graph_v1 import BASE, sitemap_urls
        guide=(SITE/"guide-e-tutorial/index.html").read_text(encoding="utf-8")
        block=guide.split('id="percorsi-auto-garage"',1)[1].split('</aside>',1)[0]
        self.assertIn('id="percorsi-auto-garage-title"',block)
        self.assertNotIn('<details',block)
        self.assertNotIn('<script',block)
        self.assertIn('Cerca il post @1010',block)
        self.assertIn('ritirare la Tempesta',block)
        expected=(
            'auto-speciali/', 'articoli/tutti-i-garage-gta-6/', 'garage-gratuiti/',
            'garage-gratuiti/southside-storage/', 'garage-gratuiti/domestic-timbers/',
            'veicoli/maibatsu-penumbra-ff-verde/',
        )
        self.assertEqual(re.findall(r'href="([^"]+)"',block),[BASE+path for path in expected])
        sitemap=sitemap_urls(SITE)
        for path in expected:
            self.assertIn(BASE+path,sitemap)
            target=(SITE/path/"index.html").read_text(encoding="utf-8")
            self.assertIn(f'<link rel="canonical" href="{BASE+path}">',target)
            self.assertNotIn('content="noindex',target)

    def test_saving_a_car_has_its_own_search_landing_page(self):
        from article_chronology_v1 import BASE
        target = BASE+"salvare-auto/"
        home = (SITE/"index.html").read_text(encoding="utf-8")
        auto = (SITE/"auto-speciali/index.html").read_text(encoding="utf-8")
        guide = (SITE/"salvare-auto/index.html").read_text(encoding="utf-8")
        for html in (home,auto):
            self.assertIn('href="'+target+'"', html)
        self.assertIn('href="'+target+'">Come salvare e registrare un’auto in GTA 6', auto)
        self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)"',guide),[target])
        self.assertIn('<meta name="robots" content="index,follow">',guide)
        description=lambda page: re.search(r'<meta name="description" content="([^"]+)">',page).group(1).casefold()
        self.assertNotIn('salvare',description(home))
        self.assertIn('salvare auto',description(guide))
        self.assertEqual((SITE/"sitemap.xml").read_text(encoding="utf-8").count('<loc>'+target+'</loc>'),1)

    def test_real_popularity_and_photo_first_layout(self):
        from datetime import date
        from magazine_popular_v1 import validate, popular_panel
        from unittest.mock import patch
        today=date(2026,11,27)
        catalog={"salvare-auto/":{"secret":False},"garage-gratuiti/":{"secret":False},"trofei/test/":{"secret":True}}
        snapshot={"schema":"magazine-pageviews-v1","source":"Umami dashboard export","metric":"pageviews","start":"2026-11-21","end":"2026-11-27","items":[{"path":"salvare-auto/","pageviews":4},{"path":"garage-gratuiti/","pageviews":9},{"path":"trofei/test/","pageviews":15},{"path":"","pageviews":99}]}
        self.assertEqual(validate(snapshot,today,catalog)[2],[("garage-gratuiti/",9),("salvare-auto/",4)])
        with self.assertRaises(ValueError):validate(snapshot,date(2026,12,10),catalog)
        with patch("magazine_popular_v1.ranked",return_value=(None,None,[])):
            markup=popular_panel()
            self.assertIn('data-magazine-popular="unavailable"',markup)
            self.assertIn("scelte dalla redazione",markup)
            self.assertNotIn('class="sb-rank"',markup)
        with patch("magazine_popular_v1.ranked",return_value=(today,today,[("Garage","garage-gratuiti/",9)])):
            markup=popular_panel()
            self.assertIn('data-magazine-popular="measured"',markup)
            self.assertIn("9 visualizzazioni",markup)
        home=(SITE/"index.html").read_text(encoding="utf-8")
        self.assertIn("data-magazine-photo-nav",home)
        self.assertLess(home.index("data-magazine-photo-nav"),home.index('id="ultimi-articoli"'))
        self.assertLess(home.index("data-magazine-search"),home.index("data-magazine-popular"))
        self.assertLess(home.index("data-magazine-popular"),home.index('class="sb-categories"'))
        self.assertIn('method="get" action="https://xfederiko11.github.io/gta-6/articoli/"',home)
        self.assertIn('name="q" maxlength="100"',home)
        self.assertIn('magazine-quick-search-v1.js?v=',home)
        self.assertTrue((SITE/"assets/magazine-quick-search-v1.js").is_file())
        self.assertNotIn('class="archive-tile"',home)
        self.assertNotIn('Grafica editoriale · non gameplay',home)
        print("MAGAZINE_REAL_POPULARITY_AND_PHOTO_LAYOUT_OK")

    def test_documented_publication_history(self):
        import json
        from article_chronology_v1 import inventory
        registry=json.loads(Path("data/publication_dates_v1.json").read_text(encoding="utf-8"))
        dated=registry["published"]
        evidence={p:g["publication_day_rome"] for g in registry["evidence"] for p in g["paths"]}
        self.assertEqual(dated,evidence)
        self.assertEqual(len(dated),sum(len(g["paths"]) for g in registry["evidence"]))
        self.assertGreaterEqual(len(dated),150)
        self.assertEqual(dated["trofei/medaglie-oro/"],"2026-11-18")
        self.assertEqual(dated["garage-gratuiti/garage-storia/port-gellhorn/"],"2026-11-27")
        rows=inventory()
        self.assertEqual({p:d for p,t,c,d in rows if p in dated},dated)

    def test_does_not_break_published_deep_links_or_source_labels(self):
        for path in ("guide-e-tutorial/veicoli-per-moses/",
                     "salvare-auto/","trofei/","scoperte/",
                     "collezionabili/percorsi/","hdr-oled/"):
            with self.subTest(path=path):
                page=(SITE/path/"index.html").read_text(encoding="utf-8")
                self.assertIn("<h1",page)
                self.assertIn('rel="canonical"',page)
        moses=(SITE/"guide-e-tutorial/veicoli-per-moses/index.html").read_text(encoding="utf-8")
        self.assertEqual(moses.count('data-mo-real-gameplay='),6)
        self.assertIn('Fonte video: IGN su YouTube',moses)
        self.assertIn('Guarda anche le foto sulla guida PowerPyx',moses)
        community=(SITE/"scoperte/index.html").read_text(encoding="utf-8")
        self.assertIn("segnalazioni",community.lower())

    def test_private_material_is_excluded_by_release_gate(self):
        # The staged _site still holds QA reports. The release firewall
        # removes them immediately before publishing, not before unit tests.
        from public_release_gate import PRIVATE_PREFIXES, PRIVATE_FILES
        self.assertIn('crescita-x/',PRIVATE_PREFIXES)
        self.assertIn('photo-backlog-v5.json',PRIVATE_FILES)
        home=(SITE/'index.html').read_text(encoding='utf-8')
        for private in (*PRIVATE_PREFIXES,*PRIVATE_FILES):
            self.assertNotIn(private,home)
        self.assertNotIn('data-admin',home)




class VerifiedGuideDateTests(unittest.TestCase):
    def test_car_guide_keeps_page_specific_editorial_update_across_rebuilds(self):
        import json
        from unittest.mock import patch
        from build_site import layout, schema_article, url
        from site_info import last_modified_at

        path = "salvare-auto/"
        canonical = url(path)
        stamp = "2026-12-07T20:21:04+00:00"
        last_modified_at.cache_clear()
        try:
            # Even a new shared file commit must not replace the guide's date.
            with patch("site_info.subprocess.run", side_effect=AssertionError("shared git date")):
                schema = schema_article("Salvare un’auto", "Guida GTA VI", canonical)
                markup = layout("Salvare un’auto", "Guida GTA VI", path, "<h1>Guida</h1>",
                                structured=schema)
        finally:
            last_modified_at.cache_clear()
        raw = re.search(r'<script type="application/ld\+json">(.*?)</script>', markup).group(1)
        dates = json.loads(raw)
        self.assertEqual(dates["datePublished"], "2026-11-20")
        self.assertEqual(dates["dateModified"], stamp)
        self.assertIn(f'<meta property="article:modified_time" content="{stamp}">', markup)
        self.assertIn('Aggiornata il <time datetime="2026-12-07">7 dicembre 2026</time>', markup)
        self.assertIn(f'<link rel="canonical" href="{canonical}">', markup)
        self.assertIn('<meta name="robots" content="index,follow">', markup)

    def test_production_guide_keeps_date_after_visual_transform(self):
        markup = (SITE / "salvare-auto/index.html").read_text(encoding="utf-8")
        self.assertIn('Aggiornata il <time datetime="2026-12-07">7 dicembre 2026</time>', markup)
        self.assertIn('"datePublished":"2026-11-20"', markup)
        self.assertIn('"dateModified":"2026-12-07T20:21:04+00:00"', markup)


class EditorialSitemapDatesTests(unittest.TestCase):
    def test_only_reviewed_paths_get_dates_without_changing_urls(self):
        from unittest.mock import patch
        from xml.etree import ElementTree as ET
        from build_visual_site import add_editorial_sitemap_dates, url
        NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
        root = ET.Element(NS + "urlset")
        paths = ("", "salvare-auto/", "articoli/not-a-daily/", "articoli/reviewed/")
        for path in paths:
            row = ET.SubElement(root, NS + "url")
            ET.SubElement(row, NS + "loc").text = url(path)
        # Replace documented dates in place; unknown routes must stay undated.
        for i in (1, 3):
            ET.SubElement(root[i], NS + "lastmod").text = "2026-12-01"
        article_stamp = "2026-12-08T10:00:00+00:00"
        guide_stamp = "2026-12-07T20:21:04+00:00"
        from site_info import iso_modified
        with patch("build_visual_site.site_info.iso_modified",
                   side_effect=lambda path: article_stamp if path == paths[3] else iso_modified(path)) as date:
            add_editorial_sitemap_dates(root, NS, [paths[3], "articoli/not-in-sitemap/"])
        self.assertEqual([call.args[0] for call in date.call_args_list], [paths[1], paths[3]])
        self.assertEqual([row.findtext(NS + "loc") for row in root], [url(p) for p in paths])
        self.assertEqual([row.findtext(NS + "lastmod") for row in root], [None, guide_stamp, None, article_stamp])
        self.assertEqual([len(row.findall(NS + "lastmod")) for row in root], [0, 1, 0, 1])

    def test_public_sitemap_dates_the_verified_car_guide_but_not_home(self):
        from xml.etree import ElementTree as ET
        from build_visual_site import url
        from site_info import VERIFIED_GUIDE_UPDATES
        sitemap=SITE/"sitemap.xml"
        if not sitemap.exists():
            self.skipTest("Generate the production site first")
        ns="{http://www.sitemaps.org/schemas/sitemap/0.9}"
        root=ET.parse(sitemap).getroot()
        for path, expected in (("", []), ("salvare-auto/", [VERIFIED_GUIDE_UPDATES["salvare-auto/"]])):
            with self.subTest(path=path):
                rows=[row for row in root.findall(ns+"url") if row.findtext(ns+"loc")==url(path)]
                self.assertEqual(len(rows),1)
                self.assertEqual([item.text for item in rows[0].findall(ns+"lastmod")],expected)


if __name__=="__main__":
    unittest.main()
