"""Check source-only garage content and canonical production output."""
import re
import unittest
from pathlib import Path
from garage_guides_v1 import PATH,SOUTH,DOMESTIC,STORY,VANESSA,BUY,pages,SOUTH_MEDIA,MEDIA_REGISTRY
from garage_guides_v1 import PEGASSI, PEGASSI_PHOTO, PEGASSI_PICKUP, PEGASSI_B1, PEGASSI_RAMP, HONEST_ABE, ULTIMATE_EDITION
from garage_orientation_v1 import STOCK_305_PATH, render_stock_305
BASE="https://xfederiko11.github.io/gta-6/"
ROOT=Path("_site")
class GarageGuidesTests(unittest.TestCase):
    def test_southside_has_one_map_and_legend_inside_each_location_step(self):
        from southside_step_maps_v1 import SOUTH_POINTS
        south=next(body for path,_,_,body,_ in pages(BASE) if path==SOUTH)
        steps=re.split(r'<li data-garage-step="(\d+)">',south)[1:]
        actual={}
        for n,body in zip(steps[::2],steps[1::2]):
            points=re.findall(r'data-open-gta-guide-map="([^"]+)"',body)
            if points:
                self.assertEqual(len(points),1)
                self.assertEqual(body.count('class="ogm-legend"'),1)
                self.assertIn(f'id="mappa-southside-{n}"',body)
                self.assertIn(f'href="https://fbritoferreira.github.io/gta6/?id={points[0]}"',body)
                actual[int(n)]=points[0]
        self.assertEqual(actual,{n:v[0] for n,v in SOUTH_POINTS.items()})
        self.assertEqual(actual,{2:"mural-003",3:"mural-005",4:"mural-004",
                                 5:"mural-001",6:"mural-002",7:"garage-017"})
        self.assertIn('id="mappa-interattiva"',south)
        self.assertNotIn('data-vi-map',south)
        self.assertNotIn('data-ogm-key="shop"',south)
        for path,_,_,body,_ in pages(BASE):
            if path!=SOUTH:
                self.assertNotIn("data-southside-map-pin",body)

    def test_southside_community_claim_is_scoped_and_original_sources_stay_links(self):
        from garage_guides_v1 import SOUTH_COMMUNITY_FEED, SOUTH_COMMUNITY_PS5, SOUTH_RARE
        result={path:body for path,_,_,body,_ in pages(BASE)}
        south=result[SOUTH]
        main, sources=south.split('id="fonti"',1)
        scoped=main.split('id="southside-post-mancante"',1)[1].split('</div>',1)[0]
        self.assertIn('href="#southside-post-mancante"',main)
        self.assertIn('href="#mappa-interattiva"',main)
        self.assertIn('href="#mappa-southside-7"',main)
        self.assertIn('Community · 8 dicembre 2026',scoped)
        self.assertIn('uno',scoped.lower())
        self.assertIn('Capitolo 3 su PS5, dopo l’aggiornamento del 30 novembre, secondo l’autore',scoped)
        self.assertNotIn('930.087.001',scoped)
        self.assertIn('href="#mappa-southside-5">murale di Barlow Street (passo 5)',scoped)
        self.assertEqual(main.count('id="mappa-southside-5"'),1)
        self.assertLess(scoped.index('0/5'),scoped.index('href="#mappa-southside-5"'))
        self.assertLess(scoped.index('in un altro slot'),scoped.index('Crosstown Traffic'))
        self.assertIn('Hidden Charges',scoped)
        self.assertIn('non una conferma Rockstar',scoped)
        self.assertLess(scoped.index('0/5'),scoped.index('salva prima la partita attuale'))
        self.assertIn('in un altro slot',scoped)
        self.assertIn('Non è una soluzione garantita',scoped)
        self.assertNotRegex(scoped,r'\d\s*%')
        self.assertNotIn('<img',scoped)
        self.assertNotIn('<iframe',scoped)
        for link in (SOUTH_COMMUNITY_FEED,SOUTH_COMMUNITY_PS5,SOUTH_RARE):
            self.assertNotIn(link,main)
            source_id=re.search(r'<li id="(garage-source-\d+)"><a href="'+re.escape(link)+r'"',sources)
            self.assertIsNotNone(source_id,link)
            self.assertIn('href="#'+source_id[1]+'"',scoped)
            self.assertEqual(sources.count(link),1)
        for path, body in result.items():
            if path!=SOUTH:
                self.assertNotIn('southside-post-mancante',body)
                self.assertNotIn(SOUTH_COMMUNITY_FEED,body)

    def test_source_only_and_distinct_unlocks(self):
        result={path:body for path,_,_,body,_ in pages(BASE)}
        self.assertEqual(len(result),11)
        from garage_guides_v1 import STORY_ROWS
        for ident,*_ in STORY_ROWS:
            self.assertIn('https://www.gtabase.com/gta-6/properties/',result[STORY+ident+'/'])
        self.assertEqual(result[PATH].count('data-garage-entry'),7)
        self.assertEqual(result[SOUTH].count('data-garage-step='),8)
        self.assertEqual(result[SOUTH].count('data-southside-map-pin='),6)
        self.assertEqual(result[SOUTH].count('data-youtube-id="mu_VCQKeXvM"'),6)
        self.assertEqual(result[SOUTH].count('class="v-video-reference" open'),6)
        self.assertIn('data-youtube-start="294"',result[SOUTH])
        self.assertIn('data-youtube-start="255"',result[SOUTH])
        self.assertIn('data-youtube-start="323"',result[SOUTH])
        self.assertIn("Dealer’s Choice",result[SOUTH])
        self.assertIn("0/5",result[SOUTH])
        self.assertIn("treno dipinto fermo",result[SOUTH])
        self.assertIn('id="southside-non-si-sblocca"',result[SOUTH])
        self.assertIn("32.750",result[SOUTH])
        self.assertNotIn("Il capitolo minimo non è documentato",result[SOUTH])
        self.assertEqual(MEDIA_REGISTRY["schema"],"gta6-editorial-media-rights-v1")
        self.assertEqual(SOUTH_MEDIA["southside-powerpyx-video"]["rights_status"],"youtube_platform_embed_only")
        self.assertEqual(sum(x["kind"]=="community_map_location_link" for x in MEDIA_REGISTRY["items"]),6)
        self.assertEqual(result[DOMESTIC].count('data-garage-step='),7)
        self.assertEqual(result[STORY].count('data-story-garage='),4)
        self.assertIn("1010",result[SOUTH])
        self.assertIn("11.600",result[DOMESTIC])
        self.assertIn("27.150",result[DOMESTIC])
        self.assertIn("Supply &amp; Demand",result[DOMESTIC])
        self.assertIn("25.000 GTA$",result[DOMESTIC])
        self.assertIn("Little Boxes",result[DOMESTIC])
        self.assertIn("non garantito per tutte le progressioni",result[DOMESTIC])
        self.assertIn("proprietà non confermata",result[PATH])
        self.assertIn(BASE+VANESSA,result[PATH])
        self.assertIn(BASE+BUY,result[PATH])
        self.assertIn("The Cartel Heist",result[PATH])
        for path,body in result.items():
            self.assertEqual(body.count("<h1>"),1)
            if path==STORY+PEGASSI+"/":
                self.assertEqual(body.count("<img"),1)
                self.assertIn('src="'+BASE+PEGASSI_PHOTO+'"',body)
            else:
                self.assertNotIn("<img",body)
            self.assertNotIn("<iframe",body)
            self.assertNotIn("data-pin-lat",body)
    def test_pegassi_story_reward_is_separate_from_the_ultimate_pickup(self):
        import json
        result={path:body for path,_,_,body,_ in pages(BASE)}
        pegassi=STORY+PEGASSI+"/"
        wrapper, sources=result[pegassi].split('id="fonti"',1)
        story, cheetah=wrapper.split('id="'+PEGASSI_PICKUP+'"',1)
        self.assertIn('href="#'+PEGASSI_PICKUP+'"',story)
        self.assertIn("Operation Savage Glory",story)
        self.assertIn("I tre posti sono il premio della missione",story)
        self.assertIn("Honest Abe",cheetah)
        self.assertIn("segnaposto viola",cheetah)
        self.assertIn("Parking B1",cheetah)
        self.assertIn("ascensore di fronte all’ingresso",cheetah)
        self.assertIn("rampa a sinistra",cheetah)
        self.assertIn("non mostra l’ascensore né il posto auto al B1",cheetah)
        self.assertIn('href="'+BASE+SOUTH+'"',cheetah)
        self.assertIn("non il premio di Operation Savage Glory",cheetah)
        self.assertEqual(re.findall(r'data-pegassi-pickup-step="(\d)"',cheetah),["1","2","3"])
        for url in (PEGASSI_B1,PEGASSI_RAMP,HONEST_ABE,ULTIMATE_EDITION):
            self.assertEqual(sources.count(url),1)
        for path,body in result.items():
            if path!=pegassi:
                self.assertNotIn(PEGASSI_PICKUP,body)
        root=Path("site/assets/rockstar/gta-vi")
        manifest=json.loads((root/"manifest.json").read_text())
        asset=next(row for row in manifest["assets"] if row["preview"]==PEGASSI_PHOTO.split("/gta-vi/",1)[1])
        self.assertEqual(asset["original_entry"],"ULTIMATE_EDITION_GROTTI_CHEETAH_01.jpg")
        from PIL import Image
        with Image.open(root/asset["preview"]) as image:
            self.assertEqual(image.size,(480,270))

    def test_full_atlas_counts_only_usable_or_identified_garages(self):
        import garage_atlas_v1 as atlas
        html=atlas.render(BASE,{atlas.STORY[0][5],atlas.EXTRAS[0][5]})
        expected={"acquisto":8,"storia":4,"extra":5,"bonus":3}
        for kind,n in expected.items():
            self.assertEqual(html.count('data-atlas-kind="'+kind+'"'),n)
        self.assertEqual(len(set(re.findall(r"gta6/\?id=garage-(\d+)",html))),20)
        self.assertIn("Diablo Roofing",html.split('id="da-verificare"')[1])
        self.assertNotIn("?id=garage-020",html)
        self.assertEqual(sum(r[3] for r in atlas.BUY),200000)
        self.assertEqual(sum(r[4] for r in atlas.BUY),160000)
        self.assertIn('href="'+BASE+atlas.EXTRAS[0][5]+'"',html)
        self.assertNotIn('href="'+BASE+atlas.EXTRAS[-1][5]+'"',html)
        self.assertNotIn("<iframe",html)

    def test_atlas_surfaces_the_two_different_chapter_three_priorities(self):
        import garage_atlas_v1 as atlas
        html=atlas.render(BASE,{VANESSA,SOUTH})
        section='id="garage-capitolo-3"'
        self.assertLess(html.index(section),html.index('id="acquistabili"'))
        priority=html.split(section,1)[1].split('</aside>',1)[0]
        self.assertIn('aria-labelledby="garage-capitolo-3-title"',priority)
        self.assertIn('href="'+BASE+VANESSA+'#procedura"',priority)
        self.assertIn('href="'+BASE+SOUTH+'#southside-post-mancante"',priority)
        self.assertIn("prima di avviare <strong>The Cartel Heist</strong>",priority)
        self.assertIn("apri i commenti appena compare",priority)
        self.assertIn("anche a 0/5",priority)
        self.assertIn("non c’è una scadenza precisa confermata",priority)
        self.assertNotIn("%",priority)
        self.assertIn(atlas.SOUTHSIDE_SOURCE,html.split('id="fonti"',1)[1])
        fallback=atlas.render(BASE,set()).split(section,1)[1].split('</aside>',1)[0]
        for ident in ("del-rio-boulevard","southside-storage"):
            self.assertIn(f'href="#{ident}"',fallback)
            self.assertIn(f'id="{ident}"',html)

    def test_del_rio_laptop_steps_show_the_actual_clues_and_preserve_maps(self):
        import vehicle_catalog_v1 as vehicles
        doc=vehicles.validate(vehicles.load())
        car=next(item for item in doc["items"] if item["slug"]==vehicles.VANESSA_SLUG)
        body=vehicles.article_body(car,BASE,doc["items"])
        self.assertIn('id="procedura"',body)
        self.assertIn('data-open-gta-guide-map="safehouse-002"',body)
        self.assertIn('id="mappa-garage-del-rio"',body)
        steps=body.split('id="procedura"',1)[1].split('</section>',1)[0]
        self.assertIn("foto del cane sul tavolino rotondo",steps)
        self.assertIn("il taccuino sulla toeletta",steps)
        self.assertIn("Muffins, Queen e 15",steps)
        self.assertIn("messaggio di Unknown",steps)
        self.assertIn("codice 92665 nelle Note del telefono",steps)

    def test_atlas_missing_icon_links_to_existing_garage_objective(self):
        import garage_atlas_v1 as atlas
        from html.parser import HTMLParser
        from open_gta_guide_map import render as del_rio_map

        class MapElements(HTMLParser):
            def __init__(self):
                super().__init__()
                self.targets = {}

            def handle_starttag(self, tag, attrs):
                attributes = dict(attrs)
                if attributes.get("data-open-gta-guide-map") and attributes.get("id"):
                    self.targets[attributes["id"]] = attributes["data-open-gta-guide-map"]

        guides = {route: body for route, _, _, body, _ in pages(BASE)}
        guides[VANESSA] = del_rio_map()
        html = atlas.render(BASE, set(guides))
        anchors = re.findall(r'href="' + re.escape(BASE) + r'([^"#]+)#([^"]+)">Mappa nel passaggio</a>', html)
        self.assertEqual(len(anchors), 10)
        self.assertEqual(len(set(anchors)), 10)
        wanted = {
            route: "garage-" + pin
            for _, pin, _, _, _, route, _ in atlas.STORY + atlas.EXTRAS
        }
        wanted["articoli/store-n-bolt-garage-extra/"] = "garage-009"
        self.assertEqual({route for route, _ in anchors}, set(wanted))
        for route, anchor in anchors:
            with self.subTest(route=route):
                parsed = MapElements()
                parsed.feed(guides[route])
                self.assertEqual(parsed.targets.get(anchor), wanted[route])
        self.assertIn('id="garage-pin-mancante"', html)
        self.assertIn("non fa ricomparire l’icona, non sblocca il garage", html)
        self.assertEqual(len(re.findall(r"gta6/\?id=garage-\d+", html)), 20)
        self.assertNotIn(">Mappa nel passaggio</a>", atlas.render(BASE, set()))

    def test_codes_preserve_digits_and_work_without_javascript(self):
        from garage_codes_v1 import CODES, code_field
        result={path:body for path,_,_,body,_ in pages(BASE)}
        self.assertIn('value="1010"',result[SOUTH])
        self.assertIn('value="92665"',result[PATH])
        self.assertEqual(CODES["invetero-spiderweb-coquette"],"092319")
        field=code_field("092319","Party House")
        self.assertIn('readonly',field)
        self.assertIn('value="092319"',field)
        self.assertIn('data-vc-copy-code hidden',field)
        self.assertIn('role="status"',field)
        with self.assertRaises(ValueError):code_field("invalid","Garage")
    def test_generated_pages_canonical_and_discoverable(self):
        self.assertTrue((ROOT/"sitemap.xml").exists())
        sitemap=(ROOT/"sitemap.xml").read_text()
        for path,_,_,_,kind in pages(BASE):
            html=(ROOT/path/"index.html").read_text()
            self.assertIn(BASE+path,sitemap)
            self.assertIn('rel="canonical" href="'+BASE+path+'"',html)
            self.assertEqual(html.count('<h1'),1)
            self.assertIn('vehicle-finder-v1.css?v=',html)
            self.assertIn('data-sunset-layout="right-blog"',html)
            if kind=="Article":
                self.assertIn('data-article-cover="shared-social"',html)
        for path,code in ((VANESSA,"92665"),("veicoli/declasse-applesauce-bobcat/","360782"),("veicoli/invetero-spiderweb-coquette/","092319")):
            self.assertIn('value="'+code+'"',(ROOT/path/"index.html").read_text())
        for path in ("salvare-auto/","guide-e-tutorial/","auto-speciali/","veicoli/",VANESSA,BUY):
            self.assertIn(BASE+PATH,(ROOT/path/"index.html").read_text())
    def test_store_n_bolt_is_paid_and_has_one_contextual_pin(self):
        from garage_guides_v1 import STORE, STORE_PIN, STORE_VIDEO
        result={path:body for path,_,_,body,_ in pages(BASE)}
        story=result[STORE]
        lead=story.split('id="procedura"',1)[0]
        self.assertIn("21.000 GTA$",lead)
        self.assertIn("16.800 GTA$ con BuckMe Gold",lead)
        self.assertIn("Acquistabile, non gratuito",lead)
        self.assertIn("0 proprietà disponibili",lead)
        self.assertNotIn("data-open-gta-guide-map=",lead)
        third=story.split('<li data-garage-step="3">',1)[1].split('</li>',1)[0]
        self.assertEqual(re.findall(r'data-open-gta-guide-map="([^"]+)"',third),["garage-009"])
        self.assertIn('id="mappa"',third)
        self.assertIn('id="store-map-title"',third)
        self.assertIn('aria-label="Legenda della mappa"',third)
        self.assertIn('href="#mappa"',lead)
        for text in ("centrale di polizia","Wyatt Motors",STORE_PIN):
            self.assertIn(text,third)
        self.assertIn(STORE_VIDEO.replace("&","&amp;"),story)
        self.assertNotIn("data-map-pin=",story)
        self.assertNotIn("<iframe",story)
        self.assertNotIn("<img",story)
        self.assertEqual(story.count('data-garage-step='),3)
        for text in ("Daily Driver","Dubious Provenance","Posseduta","ultimo degli otto","Scuttlebutt","McClane","Diablo Roofing","non è verificato direttamente"):
            self.assertIn(text,story)
        refs=story.split('id="fonti"',1)[1]
        self.assertEqual(len(re.findall(r'id="garage-source-\d+"',refs)),8)
        self.assertIn("pizzafria.ig.com.br",refs)
        self.assertIn("reddit.com/r/GTA/comments/1y67x41/",refs)
        self.assertIn('id="store-n-bolt-non-compare"',story)
        self.assertIn("Solo se vedi il cartello di vendita con il QR",story)
        self.assertIn('<details class="vc-source"><summary>Spoiler Capitolo 3',story)
        self.assertIn(BASE+STORE,result[PATH])

    def test_hidden_routes_distinguish_ownership_and_destinations(self):
        from garage_extra_routes_v1 import SCUTTLE,MCCLANE
        result={path:body for path,_,_,body,_ in pages(BASE)}
        for path,targets in ((SCUTTLE,{2:"vehicle-mod-shop-006",3:"garage-015"}),(MCCLANE,{2:"garage-021"})):
            page=result[path]
            parts=re.split(r'<li data-garage-step="(\d+)">',page)
            self.assertNotIn("data-open-gta-guide-map=",parts[0])
            self.assertEqual(page.count('data-garage-step='),3)
            for n,body in zip(parts[1::2],parts[2::2],strict=True):
                expected=[targets[int(n)]] if int(n) in targets else []
                step=body.split('</li>',1)[0]
                self.assertEqual(re.findall(r'data-open-gta-guide-map="([^"]+)"',step),expected)
            self.assertEqual(page.count('id="mappa"'),1)
            self.assertEqual(page.count('id="extra-map-title"'),1)
            self.assertNotIn("data-map-pin=",page)
            self.assertNotIn("<iframe",page)
            self.assertIn(BASE+path,result[PATH])
        self.assertIn("Coastal Auto Care",result[SCUTTLE])
        self.assertIn("?id=vehicle-mod-shop-006",result[SCUTTLE])
        self.assertIn("t=148s",result[SCUTTLE])
        self.assertIn("t=832s",result[MCCLANE])
        self.assertIn('<details class="vc-source" id="scelta-finale">',result[MCCLANE])
        self.assertIn("Non è chiaro se l’altra scelta",result[MCCLANE])

    def test_scuttlebutt_fishing_records_are_strict_and_source_linked(self):
        from garage_extra_routes_v1 import SCUTTLE, MCCLANE
        result={path:body for path,_,_,body,_ in pages(BASE)}
        page=result[SCUTTLE]
        first=page.split('<li data-garage-step="1">',1)[1].split('<li data-garage-step="2">',1)[0]
        self.assertIn('id="record-pesca-cal" class="cal-records"',first)
        self.assertIn('href="#record-pesca-cal"',page)
        self.assertIn('Batti tutti e 5 i record di Cal',first)
        self.assertEqual(first.count('<li class="cal-record">'),5)
        self.assertIn('<summary>Bloccato sull’esca della prova 2?</summary>',first)
        self.assertNotIn('id="record-pesca-cal"',result[MCCLANE])
        self.assertNotIn("<iframe",first)
        self.assertNotIn("<img",first)
        self.assertNotIn("data-open-gta-guide-map=",first)
        rows=(
            ("Stoplight Parrotfish","2 lb","piccola da mare",10,"0:10"),
            ("Atlantic Spadefish","6 lb","media da mare",150,"2:30"),
            ("Channel Catfish","6 lb 2 oz","media da acqua dolce",218,"3:38"),
            ("Permit","20 lb 2 oz","grande da mare",282,"4:42"),
            ("Cobia","21 lb 1 oz","grande da mare",325,"5:25"),
        )
        self.assertEqual(first.count("youtube.com/watch?v=uVTDfFXzUoI&amp;t="),len(rows))
        for number,(fish,weight,lure,seconds,stamp) in enumerate(rows,1):
            with self.subTest(fish=fish):
                row=first.split(f'<h5>{number}. {fish}</h5>',1)[1].split('</li>',1)[0]
                self.assertIn(f'oltre <strong>{weight}</strong>',row)
                self.assertIn(f'<strong>Esca:</strong> {lure}',row)
                self.assertIn(f'https://www.youtube.com/watch?v=uVTDfFXzUoI&amp;t={seconds}s',row)
                self.assertIn(f'Video {fish} ({stamp})',row)
        self.assertIn("superiore</strong> al record, non uguale",first)
        self.assertIn("segnalino viola della prova attiva",first)
        self.assertIn("Take Photo for Cal",first)
        self.assertIn("Non è confermato un rimedio.",first)
        self.assertIn("TroubleChute Basics · capitoli",page.split('id="fonti"',1)[1])
        for citation in re.findall(r'href="#(garage-source-\d+)"',first):
            self.assertEqual(page.count(f'id="{citation}"'),1)
        self.assertIn("19sxlnuc1u3wj",page)
        self.assertIn("1y75112",page)

    def test_thompson_map_stays_inside_the_destination_step(self):
        path=STORY+"thompson-court/"
        rendered=next(body for page,_,_,body,_ in pages(BASE) if page==path)
        top=rendered.split('id="procedura"',1)[0]
        third=rendered.split('<li data-garage-step="3">',1)[1].split('</li>',1)[0]
        self.assertIn("Ocean Beach, Vice Beach",top)
        self.assertIn("messaggio di Valentina",top)
        self.assertIn("Thompson Court Garage»",top)
        self.assertIn('href="#thompson-court-map-title"',top)
        self.assertNotIn("data-open-gta-guide-map=",top)
        for anchor in ("thompson-court-map","thompson-court-map-title"):
            self.assertEqual(rendered.count(f'id="{anchor}"'),1)
            self.assertIn(f'id="{anchor}"',third)
        steps = {1:"safehouse-004",2:"car-dealership-001",3:"garage-011"}
        self.assertEqual(re.findall(r'data-open-gta-guide-map="([^"]+)"',rendered),list(steps.values()))
        for n,pin in steps.items():
            step=rendered.split(f'<li data-garage-step="{n}">',1)[1].split('</li>',1)[0]
            self.assertEqual(re.findall(r'data-open-gta-guide-map="([^"]+)"',step),[pin])
        self.assertIn('data-open-gta-guide-map="garage-011"',third)
        self.assertIn('data-map-precision="place"',third)
        self.assertIn('data-start-zoom="2"',third)
        self.assertIn("Atlantico",third)
        self.assertIn("Ocean Beach Liquor",third)
        self.assertIn("CC BY 4.0",third)
        self.assertIn("non la serranda esatta",third)
        self.assertNotIn("data-map-pin=",rendered)
        self.assertNotIn("thompson-ocean-beach-context.svg",rendered)
        self.assertNotIn("Foto originale",rendered)
        self.assertNotIn('data-vc-code-value',rendered)
        self.assertIn("Status Auto Imports",rendered)
        self.assertIn("Santino",rendered)
        refs=rendered.split('id="fonti"',1)[1]
        self.assertIn("https://fbritoferreira.github.io/gta6/?id=garage-011",third)
        self.assertIn("https://github.com/fbritoferreira/gta6",refs)
        self.assertEqual(third.count("https://fbritoferreira.github.io/gta6/?id="),1)
        self.assertIn("https://alcasthq.com/gta-6-garages/#thompson-court-garage",refs)
        self.assertIn("https://www.gtabase.com/gta-6/missions/company-cars",refs)
        self.assertIn("watch?v=jlSCwbYUfpM&amp;t=810s",refs)
        self.assertIn("Vedi l’ingresso nel gioco, 11:44",third)
        self.assertIn("watch?v=4Sq6mZ-_zPI&amp;t=704s",refs)
        self.assertNotIn("<iframe",rendered)
        self.assertNotIn("embed=1",rendered)

    def test_thompson_basemap_has_no_external_resources_or_points_of_interest(self):
        import xml.etree.ElementTree as ET
        source=Path('site/assets/thompson-ocean-beach-context.svg')
        self.assertLess(source.stat().st_size,240_000)
        svg=ET.parse(source).getroot()
        self.assertEqual(svg.attrib['viewBox'],'0 0 78 52')
        self.assertGreater(len(list(svg)),10)
        for node in svg:
            self.assertIn(node.tag.rsplit('}',1)[-1],{'rect','path'})
            self.assertFalse(any('href' in key for key in node.attrib))

    def test_each_story_garage_map_has_one_destination_and_preserves_old_anchors(self):
        from garage_orientation_v1 import MAPS
        parts={path:body for path,_,_,body,_ in pages(BASE)}
        for slug,(pin,*_) in MAPS.items():
            path=DOMESTIC if slug=="domestic-timbers" else STORY+slug+"/"
            with self.subTest(path=path):
                page=parts[path]
                target=6 if path==DOMESTIC else 2
                step=page.split(f'<li data-garage-step="{target}">',1)[1].split('</li>',1)[0]
                self.assertEqual(re.findall(r'data-open-gta-guide-map="([^"]+)"',page),[pin])
                self.assertIn(f'data-open-gta-guide-map="{pin}"',step)
                self.assertIn('data-map-precision="place"',step)
                self.assertIn('data-start-zoom="2"',step)
                for anchor in (slug+"-orientation",slug+"-orientation-title"):
                    self.assertIn(f'id="{anchor}"',step)
                    self.assertEqual(page.count(f'id="{anchor}"'),1)
                self.assertIn('aria-label="Legenda della mappa"',step)
                self.assertNotIn('assets/garage-orientation/',page)
                self.assertNotIn('data-map-pin=',page)
                self.assertNotIn('<iframe',page)
                self.assertNotIn('data-vi-map ',page)

    def test_sources_are_single_deduplicated_and_numbered_with_valid_targets(self):
        for path,_,_,body,kind in pages(BASE):
            if path==SOUTH or kind!="Article":
                continue
            with self.subTest(path=path):
                self.assertEqual(body.count('id="fonti"'),1)
                content,sources=body.split('id="fonti"',1)
                self.assertNotIn("Fonte e dettagli originali",content)
                self.assertEqual(sources.count('class="vc-source-list"'),1)
                urls=re.findall(r'<li id="garage-source-[0-9]+"><a href="([^"]+)',sources)
                self.assertEqual(len(urls),len(set(urls)))
                for ref in re.findall(r'href="#(garage-source-[0-9]+)"',content):
                    self.assertEqual(sources.count('id="'+ref+'"'),1)
        south=next(body for path,_,_,body,_ in pages(BASE) if path==SOUTH)
        for key,row in SOUTH_MEDIA.items():
            if row["kind"]=="community_map_location_link":
                self.assertIn('data-southside-map-pin="'+key+'"',south)
                self.assertIn('href="'+row["source_url"]+'"',south)
        self.assertEqual(set(re.findall(r'data-youtube-start="([0-9]+)"',south)),{"6","70","172","294","255","323"})

class Stock305OrientationTests(unittest.TestCase):
    def test_map_starts_wide_and_has_only_the_store_pin(self):
        html = render_stock_305("/gta-6/")
        self.assertIn('viewBox="0 0 640 420"', html)
        self.assertIn('data-detail-view="128 84 384 252"', html)
        self.assertEqual(html.count('data-map-pin='), 1)
        self.assertIn('data-map-pin="clothing-001"', html)
        self.assertIn("NE 15th Street", html)
        self.assertIn("Vicino al negozio", html)
        self.assertIn("https://fbritoferreira.github.io/gta6/?id=clothing-001", html)
        self.assertIn("CC BY 4.0", html)
        self.assertNotIn("<iframe", html)

    def test_map_asset_contains_no_proprietary_tiles_or_own_markers(self):
        raw = Path("site/assets/garage-orientation/stock-305.svg").read_text()
        self.assertIn("Open GTA 6 Map", raw)
        self.assertIn('viewBox="0 0 64 42"', raw)
        self.assertNotIn("<image", raw)
        self.assertNotIn("<circle", raw)

    def test_only_stock_page_has_storefront_widget_in_build(self):
        root = Path("_site")
        path = root / STOCK_305_PATH / "index.html"
        if not path.exists():
            self.skipTest("build not generated")
        html = path.read_text()
        self.assertIn('data-open-gta-guide-map="clothing-001"', html)
        self.assertGreater(html.index('data-open-gta-guide-map="clothing-001"'), html.index('<li data-editorial-step="3">'))
        self.assertIn('open-gta-guide-map.js?v=', html)
        self.assertIn('open-gta-guide-map.css?v=', html)
        self.assertIn('class="ed-photo-link"', html)
        self.assertNotIn('clothing-001', (root/"articoli/squalo-ultimate-washington-beach/index.html").read_text())


class UltimateStyleOrientationTests(unittest.TestCase):
    def test_style_panels_have_independent_single_pins_and_licensed_local_geometry(self):
        import xml.etree.ElementTree as ET
        from garage_orientation_v1 import STYLE_PLACES, render_style_step, style_map_source
        for n, (slug, (pin,*_), label) in STYLE_PLACES.items():
            body=render_style_step(BASE,n)
            self.assertIn(f'<h3 id="{slug}-orientation-title"',body)
            self.assertEqual(re.findall(r'data-map-pin="([^"]+)"',body),[pin])
            self.assertIn(f'aria-controls="{slug}-orientation"',body)
            self.assertIn('viewBox="0 0 640 420"',body)
            self.assertIn('data-detail-view="128 84 384 252"',body)
            self.assertIn(label,body)
            self.assertIn(f'https://fbritoferreira.github.io/gta6/?id={pin}',body)
            self.assertIn('CC BY 4.0',body)
            self.assertNotIn('<iframe',body)
            svg=Path('site/assets/garage-orientation',slug+'.svg')
            self.assertLess(svg.stat().st_size,185_000)
            self.assertIn('Adapted geometry: Open GTA 6 Map',svg.read_text())
            element=ET.parse(svg).getroot()
            self.assertEqual(element.attrib['viewBox'],'0 0 64 42')
            for node in element:
                self.assertIn(node.tag.rsplit('}',1)[-1],{'rect','path'})
                self.assertFalse(any('href' in key for key in node.attrib))
        self.assertEqual(render_style_step(BASE,2),"")
        self.assertIn('b57d65c20db2596eb33043724b7246745adc1aa3',style_map_source())

    def test_generated_style_maps_precede_existing_photos_and_crosslink_stock(self):
        import daily_editorial as editorial
        from garage_orientation_v1 import STYLE_PLACES_PATH
        paths=(STYLE_PLACES_PATH, STOCK_305_PATH)
        if not all((ROOT/path/'index.html').is_file() for path in paths):
            self.skipTest("build not generated")
        sara, stock=[(ROOT/path/'index.html').read_text() for path in paths]
        for path,body in zip(paths,(sara,stock),strict=True):
            editorial.verify_page(body,editorial.release_at(path))
            editorial.verify_sitemap((ROOT/'sitemap.xml').read_text(),editorial.release_at(path))
        self.assertIn('open-gta-guide-map.js?v=',sara)
        self.assertIn('open-gta-guide-map.css?v=',sara)
        steps=sara.split('data-style-places>',1)[1].split('</ol>',1)[0].split('</li>')
        self.assertLess(steps[0].index('data-open-gta-guide-map="haircut-001"'),steps[0].index('ed-photo-link'))
        self.assertNotIn('data-open-gta-guide-map',steps[1])
        self.assertLess(steps[2].index('data-open-gta-guide-map="tattoo-001"'),steps[2].index('ed-photo-link'))
        self.assertIn(BASE+STOCK_305_PATH+'#stock-305-orientation-title',steps[2])
        self.assertIn(BASE+STYLE_PLACES_PATH+'#electric-fang-orientation-title',stock)
        self.assertEqual(stock.count('data-open-gta-guide-map='),1)
        footer=sara.split('class="ed-sources"',1)[1].split('</ul>',1)[0]
        self.assertEqual(footer.count('Open GTA 6 Map'),1)
        self.assertIn('Archivio fotografico Rockstar Games',footer)


if __name__=="__main__":unittest.main()
