import re
"""Vehicle index, one-model tutorials, search and source-rights regression."""
import copy
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from vehicle_catalog_v1 import (
    PATH, VERIFIED, load, validate, index_body, article_body, social_text
)
from moses_vehicle_jobs_v1 import TASKS

ROOT=Path("_site")
BASE="https://xfederiko11.github.io/gta-6/"
ITEMS=load()["items"]

class VehicleCatalogTests(unittest.TestCase):
    def test_32_unique_source_linked_entries(self):
        doc=validate(load())
        self.assertEqual(len(doc["items"]),32)
        self.assertEqual(len({x["slug"] for x in doc["items"]}),32)
        self.assertEqual(sum(x["kind"]=="Moses" for x in doc["items"]),8)
        self.assertEqual(sum(x["kind"]=="Randy" for x in doc["items"]),17)
        self.assertEqual(sum(x["kind"]=="Esplorazione" for x in doc["items"]),7)
        self.assertEqual(sum(x["status"]==VERIFIED for x in doc["items"]),31)
        self.assertEqual(sum(x["status"]=="In verifica" for x in doc["items"]),0)
        self.assertEqual(sum(x["status"]=="Community" for x in doc["items"]),1)
        expected={"pegassi-vitello":"Waning Sands","pegassi-infernus":"Crosstown","pegassi-tempesta":"Vespucci Island","buckingham-windsor-drop":"Bayside","pegassi-toros":"Southside","ocelot-jagular":"Belville","buckingham-jubilee":"Bayside","grotti-itali-rsx":"Bayside","pfister-growler":"Southside","gallivanter-baller-st-d":"Southside / Casanova Island","ascot-paragon":"Bayside","bravado-gauntlet-hellfire":"Capri","piccia-furia":"Vespucci Island","benefactor-dubsta":"Bayside","bravado-banshee":"Southside"}
        for slug,area in expected.items():
            car=next(x for x in doc["items"] if x["slug"]==slug)
            self.assertEqual(car["area"],area)
            self.assertEqual(car["status"],VERIFIED)
            self.assertIn("randys-wish-list-car-locations-walkthrough",car["source_url"])
            self.assertEqual(len(car["steps"]),5)
        jag=next(x for x in doc["items"] if x["slug"]=="ocelot-jagular")
        self.assertIn("Jagular",jag["note"])
        self.assertIn("Jugular",jag["note"])
        self.assertIn("Push Square",article_body(jag,BASE,doc["items"]))
        self.assertEqual(next(x for x in doc["items"] if x["slug"]=="invetero-coquette-d10")["status"],"Community")
        names={x["name"] for x in doc["items"]}
        self.assertTrue({x[0] for x in TASKS[:6]}.issubset(names))
        # Moses guide appends a spoiler description to the Sultan gift;
        # the SEO catalog must keep the actual car name as its own title.
        self.assertTrue(TASKS[6][0].startswith("Moses’ Sultan"))
        self.assertIn("Moses’ Sultan",names)
        self.assertIn("Canis Crawler",names)
        self.assertIn("Granforma Zorrusso",names)
        self.assertIn("Moses’ Sultan",names)
        self.assertIn("Invetero Coquette D10",names)
        self.assertIn("Nessuna associazione",doc["origin_lead"]["status"])

    def test_vanessa_door_screenshot_is_step_specific_and_link_only(self):
        car=next(x for x in ITEMS if x["slug"]=="pfister-vanessas-growler")
        body=article_body(car,BASE,ITEMS)
        procedure=body.split('id="procedura"')[1].split("Controllo finale")[0]
        self.assertIn('href="#fonte-veicolo-4"',procedure)
        self.assertIn('href="#fonte-veicolo-5"',procedure)
        self.assertIn("la serranda grigia è sulla destra",procedure)
        self.assertIn("fiocco rosa",procedure)
        self.assertIn("Twa Ponya Tattoo",procedure)
        self.assertIn("92665",procedure)
        end=body.split("Fonti e posizione sulla mappa")[1]
        self.assertIn('id="fonte-veicolo-4"',end)
        self.assertEqual(body.count("https://alcasthq.com/"),1)
        self.assertIn('https://www.youtube.com/watch?v=4Sq6mZ-_zPI&amp;t=628s',end)
        self.assertNotIn("prima di tentare il furto",body)
        self.assertNotIn("<img ",body)
        self.assertIn('data-open-gta-guide-map="garage-016"',body)
        self.assertNotIn("<iframe",body)
        other=next(x for x in ITEMS if x["slug"]=="pfister-growler")
        self.assertNotIn("4Sq6mZ-_zPI",article_body(other,BASE,ITEMS))

    def test_dolphin_drive_pickups_are_optional_and_sourced_in_the_upstairs_step(self):
        car=next(x for x in ITEMS if x["slug"]=="invetero-spiderweb-coquette")
        body=article_body(car,BASE,ITEMS)
        upstairs=body.split('data-vehicle-step="3">',1)[1].split('</li>',1)[0]
        self.assertIn("prima camera a sinistra",upstairs)
        self.assertIn("Novak Laurent Alcázar",upstairs)
        self.assertIn("Pêche 2",upstairs)
        self.assertIn("Vanno raccolti separatamente",upstairs)
        self.assertNotIn("data-reviewed-step-map",upstairs)
        self.assertEqual(body.count('data-reviewed-step-map='),1)
        self.assertLess(body.index("Pêche 2"),body.index('data-vehicle-step="4">'))
        sources=body.split("Fonti e posizione sulla mappa",1)[1]
        for fragment in ('cPIYgQblfag', 'id=magazine-025'):
            self.assertEqual(body.count(fragment),1)
            self.assertIn(fragment,sources)
        self.assertNotIn("<iframe",body)
        other=next(x for x in ITEMS if x["slug"]=="pfister-growler")
        self.assertNotIn("Pêche 2",article_body(other,BASE,ITEMS))

    def test_reviewed_vehicle_maps_render_only_inside_the_location_step(self):
        from step_guide_maps_v1 import registry

        routes,_=registry()
        checked=0
        for car in ITEMS:
            route="veicoli/"+car["slug"]+"/"
            points=routes.get(route,{})
            if not points:
                continue
            with self.subTest(route=route):
                body=article_body(car,BASE,ITEMS)
                self.assertEqual(body.count('data-reviewed-step-map='),len(points))
                self.assertNotIn('data-open-gta-guide-map=',body.split('id="procedura"',1)[0])
                for n,point in points.items():
                    step=body.split(f'<li data-vehicle-step="{n}">',1)[1].split('</li>',1)[0]
                    self.assertIn(f'data-open-gta-guide-map="{point["id"]}"',step)
                    self.assertIn('data-map-precision="place"',step)
                    self.assertIn('aria-label="Legenda della mappa"',step)
                self.assertNotIn('<iframe',body)
                checked+=1
        self.assertGreaterEqual(checked,8)

    def test_orientation_before_steps_and_one_link_per_source(self):
        for car in ITEMS:
            with self.subTest(slug=car["slug"]):
                body=article_body(car,BASE,ITEMS)
                start=body.split('id="procedura"')[0]
                self.assertIn("<dt>Cosa cercare</dt>",start)
                self.assertIn('href="#fonte-veicolo-1"',start)
                self.assertIn('<li id="fonte-veicolo-1">',body)
                urls={car["source_url"],car["additional_source"],car.get("map_url")}-{None}
                for url in urls:
                    self.assertEqual(body.count('href="'+url.replace("&","&amp;")+'"'),1)

    def test_vehicle_progression_articles_are_distinct_and_sourced(self):
        from vehicle_progression_guides_v1 import pages,CLONER,SELL
        from article_chronology_v1 import inventory, PAGE_SIZE, page_path
        catalog_paths=[row[0] for row in inventory()]
        rows=list(pages(BASE))
        self.assertEqual([row[0] for row in rows],[CLONER,SELL])
        sitemap=(ROOT/"sitemap.xml").read_text()
        for path,title,desc,body in rows:
            self.assertEqual(body.count("<h1>"),1)
            self.assertIn("GUIDA LEGITTIMA",body)
            self.assertIn("prova diretta non accertate",body)
            self.assertIn("www.gtabase.com",body)
            self.assertIn("www.powerpyx.com",body)
            self.assertNotIn("<img",body)
            self.assertNotIn("<iframe",body)
            rendered=(ROOT/path/"index.html").read_text()
            self.assertIn(BASE+path,sitemap)
            self.assertIn('rel="canonical" href="'+BASE+path+'"',rendered)
            self.assertIn('vehicle-finder-v1.css?v=',rendered)
            self.assertIn(BASE+path,(ROOT/"guide-e-tutorial/index.html").read_text())
            archive=page_path(page=catalog_paths.index(path)//PAGE_SIZE+1)
            self.assertIn(f'href="{BASE}{path}"',(ROOT/archive/"index.html").read_text())
            self.assertIn('data-sunset-layout="right-blog"',rendered)
    def test_cloner_original_video_is_opt_in_and_rewards_are_sourced(self):
        from vehicle_progression_guides_v1 import cloner_body, sell_body
        body=cloner_body(BASE)
        self.assertEqual(body.count('data-garage-step='),6)
        self.assertEqual(body.count('data-cloner-video="perfect-score"'),1)
        self.assertIn('data-step-video-id="9yBG8atjQs0"',body)
        self.assertIn('data-step-video-seconds="0"',body)
        self.assertIn('https://www.youtube.com/watch?v=9yBG8atjQs0',body)
        self.assertIn("21.250 GTA$",body)
        self.assertIn("10.000 GTA$",body)
        self.assertIn("non verificati indipendentemente",body)
        self.assertNotIn("<iframe",body)
        self.assertNotIn("ytimg.com",body)
        self.assertNotIn("data-cloner-video",sell_body(BASE))
        generated=(ROOT/"guide-e-tutorial/key-cloner/index.html").read_text()
        self.assertIn('step-video-opt-in-v1.js?v=',generated)
        self.assertIn('data-cloner-video="perfect-score"',generated)

    def test_evidence_gate_fail_closed(self):
        original=load()
        for field,value in (
            ("slug","../../secrets"),
            ("source_url","http://malicious.example/photo.png"),
            ("status","Ufficiale"),
            ("steps",["Vai"]),
        ):
            bad=copy.deepcopy(original)
            bad["items"][0][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):
                validate(bad)
        bad=copy.deepcopy(original)
        bad["items"][0]["slug"]=bad["items"][1]["slug"]
        with self.assertRaises(ValueError):validate(bad)
        self.assertFalse(any("post di murciaconlimon" in x["note"].casefold() for x in ITEMS))

    def test_index_and_articles_use_no_fake_gameplay(self):
        doc=load()
        text=index_body(doc,BASE)
        self.assertEqual(text.count('class="vc-card"'),32)
        self.assertIn("data-vc-finder",text)
        self.assertIn("data-vc-todo",text)
        self.assertIn("non spawn garantiti",text.lower())
        self.assertNotIn("data-pin-lat",text)
        for car in doc["items"]:
            with self.subTest(car=car["slug"]):
                html=article_body(car,BASE,doc["items"])
                self.assertEqual(html.count("<h1>"),1)
                procedure=html.split('id="procedura"')[1].split("</ol>")[0]
                self.assertEqual(len(re.findall(r"<li(?:\s[^>]*)?>",procedure)),len(car["steps"]))
                self.assertIn(car["source_url"],html.replace("&amp;","&"))
                self.assertIn(car["additional_source"],html.replace("&amp;","&"))
                self.assertIn("Controllo finale",html)
                self.assertIn(BASE+"salvare-auto/",html)
                self.assertNotIn("<img ",html)
                self.assertEqual('data-open-gta-guide-map="garage-016"' in html,
                                 car["slug"]=="pfister-vanessas-growler")
                self.assertNotIn("<iframe",html)
                if car.get("video_url"):
                    self.assertIn('data-vc-load-video',html)
                    self.assertIn('https://www.youtube.com/watch?',html.replace('&amp;','&'))
                self.assertNotIn("data-gameplay-image",html)
                self.assertNotIn("data-pin-lat",html)
                if car["status"]==VERIFIED and car["kind"]!="Esplorazione":
                    self.assertIsNotNone(social_text(car,BASE))
                    self.assertIn('https://x.com/intent/tweet?text=',html)
                else:
                    self.assertIsNone(social_text(car,BASE))
                    self.assertNotIn('https://x.com/intent/tweet?text=',html)
                    self.assertIn("Post X non disponibile",html)

    def test_exploration_articles_have_two_sources_and_no_unlicensed_promotion(self):
        for car in [x for x in ITEMS if x["kind"]=="Esplorazione"]:
            self.assertNotEqual(car["source_url"],car["additional_source"])
            self.assertFalse(car["spoiler"])
            self.assertNotIn("reward",car)
            html=article_body(car,BASE,ITEMS)
            self.assertIn("non verificata da noi direttamente",html)
            self.assertIn("diritti di riutilizzo da documentare",html)
            self.assertNotIn("intent/tweet",html)
            self.assertNotIn("<img ",html)
            self.assertEqual('data-open-gta-guide-map="garage-016"' in html,
                             car["slug"]=="pfister-vanessas-growler")

    def test_penumbra_registration_distinguishes_paint_plate_and_ownership(self):
        car=next(x for x in ITEMS if x["slug"]=="maibatsu-penumbra-ff-verde")
        body=article_body(car,BASE,ITEMS)
        section=body.split("Come conservarla</h2>",1)[1].split("</section>",1)[0]
        self.assertIn("Prima registrazione gratis da Moses",section)
        for clue in ("riverniciare", "185 GTA$", "6.750 GTA$", "Capitolo 3",
                     "sostituisce la targa HAD YOU", "veicoli registrati"):
            self.assertIn(clue,section)
        self.assertIn("ZSr87yzdV8c&amp;t=167s",body)
        self.assertIn("e4q29_Qokk0&amp;t=106s",body)
        self.assertNotIn("<iframe",body)
        self.assertIsNone(social_text(car,BASE))
        other=next(x for x in ITEMS if x["slug"]=="invetero-spiderweb-coquette")
        self.assertNotIn("6.750 GTA$",article_body(other,BASE,ITEMS))

    def test_new_hidden_cars_map_and_source_distinctions(self):
        for slug,clue in (("invetero-spiderweb-coquette","092319"),("declasse-applesauce-bobcat","360782"),("pfister-vanessas-growler","92665"),("maibatsu-penumbra-ff-verde","Vespucci Island")):
            car=next(x for x in ITEMS if x["slug"]==slug)
            html=article_body(car,BASE,ITEMS)
            self.assertIn(clue,html)
            self.assertIn('class="vc-map"',html)
            self.assertIn(car["map_url"].replace("&","&amp;"),html)
            self.assertIsNone(social_text(car,BASE))
        car=next(x for x in ITEMS if x["slug"]=="declasse-applesauce-bobcat")
        self.assertIn("Rancher",car["note"])
        bad=load();bad["items"][-1]["map_url"]="https://example.org/evil"
        with self.assertRaises(ValueError):validate(bad)

    def test_generated_pages_sitemap_and_robots(self):
        directory=ROOT/PATH/"index.html"
        if not directory.exists():self.skipTest("Build artifact is created in CI")
        page=directory.read_text(encoding="utf-8")
        self.assertIn('rel="canonical" href="'+BASE+PATH+'"',page)
        self.assertIn('name="robots" content="index,follow"',page)
        self.assertEqual(page.count('class="vc-card"'),32)
        self.assertIn('vehicle-finder-v1.js?v=',page)
        self.assertIn('vehicle-finder-v1.css?v=',page)
        self.assertEqual(page.count('<h1'),1)
        sitemap=(ROOT/"sitemap.xml").read_text(encoding="utf-8")
        self.assertIn(BASE+PATH,sitemap)
        verified=0
        pending=0
        for car in ITEMS:
            relative=PATH+car["slug"]+"/"
            article=ROOT/relative/"index.html"
            self.assertTrue(article.is_file(),relative)
            html=article.read_text(encoding="utf-8")
            self.assertIn('rel="canonical" href="'+BASE+relative+'"',html)
            self.assertEqual(html.count('<h1'),1,relative)
            if car["status"]==VERIFIED:
                verified+=1
                self.assertIn('name="robots" content="index,follow"',html)
                self.assertIn(BASE+relative,sitemap)
                self.assertIn('type="application/ld+json"',html)
            else:
                pending+=1
                self.assertIn('name="robots" content="noindex,follow"',html)
                self.assertNotIn(BASE+relative,sitemap)
                self.assertNotIn('https://x.com/intent/tweet?text=',html)
        self.assertEqual((verified,pending),(31,1))
        js=(ROOT/"assets/vehicle-finder-v1.js").read_text(encoding="utf-8")
        self.assertIn("localStorage",js)
        self.assertIn("botx-vehicle-finder-found-v1",js)
        self.assertIn("const STEP=12",js)
        self.assertIn("youtube-nocookie.com",js)
        self.assertIn("data-vc-load-video",js)
        self.assertIn("data-vc-more",js)
        self.assertNotIn("fetch(",js)
        self.assertNotIn("XMLHttpRequest",js)

if __name__=="__main__":
    unittest.main()
