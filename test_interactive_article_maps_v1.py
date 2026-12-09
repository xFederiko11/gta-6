"""No-network verification of consent-first external panels and local garage maps."""
from __future__ import annotations
from copy import deepcopy
import json
from pathlib import Path
import unittest

from interactive_article_maps_v1 import (
    validate,article_paths,render,guide_points,trophy_points,collectible_points,
    as_json,SCHEMA,PRIMARY,SECONDARY,VEHICLE_MAP_ARTICLES,render_vehicle_map
)
from visual_guide_content import enrich

BASE="https://xfederiko11.github.io/gta-6/"
ROOT=Path("_site")


def fixture():
    read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
    guides=enrich(read("data/guide.json")["guides"]+read("data/visual_guides.json")["guides"])
    return (guides,read("data/trofei.json")["trophies"],
            read("data/guide_locations_v2.json"),read("data/collectible_routes_v4.json"),
            read("data/meditation_checklist_v1.json"))


class EmbedMapTests(unittest.TestCase):
    def test_directory_has_six_local_map_shortcuts_and_preserves_legacy_references(self):
        from guide_location_atlas_v2 import AREA_MAPS
        directory = ROOT / "mappe-guide/index.html"
        if not directory.is_file():
            self.skipTest("Generated site not available")
        page = directory.read_text(encoding="utf-8")
        section = page.split('aria-labelledby="mappe-della-zona"', 1)[1].split('</section>', 1)[0]
        self.assertEqual(len(AREA_MAPS), 6)
        self.assertEqual(section.count('<li>'), 6)
        self.assertNotIn('<iframe', section)
        self.assertNotIn('<img', section)
        self.assertEqual(page.count('data-location-guide='), 12)
        for _, _, link in AREA_MAPS:
            path, anchor = link.split('#')
            self.assertEqual(section.count('href="'+BASE+link+'"'), 1)
            target = (ROOT / path / "index.html").read_text(encoding="utf-8")
            self.assertEqual(target.count('id="'+anchor+'"'), 1)

    def test_12_guides_55_trophies_157_checkpoints_counted_without_fake_pins(self):
        guides,trophies,loc,points,med=fixture()
        report=validate(guides,trophies,loc,points)
        self.assertEqual(report["schema"],SCHEMA)
        self.assertEqual(report["guide_articles"],12)
        self.assertEqual(report["trophy_articles"],55)
        self.assertEqual(report["garage_guide_articles_with_map"],6)
        self.assertEqual(report["local_focused_garage_maps"],5)
        self.assertEqual(report["pages_with_external_map_panel"],70)
        self.assertEqual(report["articles_with_map"],74)
        self.assertEqual(report["pages_with_interactive_map"],76)
        self.assertEqual(report["guide_location_descriptions"],19)
        self.assertEqual(report["collectible_descriptions"],157)
        self.assertEqual(report["exact_gameplay_coordinate_pairs_verified"],0)
        self.assertFalse(report["external_maps_loaded_automatically"])
        self.assertFalse(report["named_place_search_is_exact_pin"])
        self.assertEqual([x["embed"] for x in report["providers"]],[PRIMARY,SECONDARY])
        g,t=article_paths(guides,trophies)
        self.assertEqual(len(g),12)
        self.assertNotIn("guide-e-tutorial/comandi-nascosti-ps5/",g)
        self.assertIn("guide-e-tutorial/jack-of-hearts-36-cards/", g)
        self.assertEqual(len(t),55)
        self.assertTrue(all(x.startswith("trofei/") for x in t))
        self.assertEqual(len(collectible_points(points)),12)
        shown=render("Tutti i checkpoint",collectible_points(points),id_suffix="collectibles")
        self.assertIn("Vice Map",shown)
        self.assertIn("GTA6.city",shown)
        self.assertIn("data-vim-load",shown)
        self.assertIn('data-vim-provider="vice"',shown)
        self.assertIn('data-vim-provider="city"',shown)
        self.assertIn('href="'+PRIMARY.replace("/embed/map","/map")+'"',shown)
        self.assertIn('role="status" aria-live="polite"',shown)
        self.assertNotIn("<iframe",shown)
        self.assertNotIn("lat=",shown)
        self.assertNotIn("data-vim-lat",shown)
        self.assertNotIn("iframe src=",shown)
        self.assertNotIn("onload=",shown)
        self.assertIn("non è un pin esatto verificato",shown)

    def test_vehicle_locations_preserve_source_and_remain_closed_without_iframes(self):
        from vehicle_progression_guides_v1 import CLONER,cloner_body
        from garage_guides_v1 import DOMESTIC,domestic_body
        for path,body in ((CLONER,cloner_body(BASE)),):
            item=VEHICLE_MAP_ARTICLES[path]
            self.assertIn(item["source"],body)
            self.assertIn('data-vim-seek="'+item["point"]["name"]+'"',body)
            self.assertIn('<details class="v-map-spoiler" data-vehicle-map-disclosure>',body)
            self.assertNotIn('data-vehicle-map-disclosure open',body)
            self.assertEqual(body.count('data-vi-map '),1)
            self.assertNotIn('<iframe',body)
            self.assertNotIn('data-vim-lat',body)
            self.assertIn('non è un pin esatto verificato',body)
        domestic=domestic_body(BASE)
        self.assertIn(VEHICLE_MAP_ARTICLES[DOMESTIC]["source"],domestic)
        self.assertIn('data-open-gta-guide-map="garage-018"',domestic)
        self.assertNotIn('data-vi-map ',domestic)
        self.assertNotIn('<iframe',domestic)
        with self.assertRaises(KeyError):
            render_vehicle_map('guide-e-tutorial/unverified/')

    def test_no_fixed_location_and_spoiler_guides_are_labeled_truthfully(self):
        guides,trophies,loc,points,med=fixture()
        by={x["id"]:x for x in guides}
        meditation=guide_points(by["meditazione-capitolo-1"],loc,med)
        self.assertEqual(len(meditation),11)
        txt=render("Meditazioni",meditation,id_suffix="meditazione-capitolo-1")
        self.assertIn("Jason",txt)
        self.assertEqual(txt.count("data-vim-seek="),11)
        abstract=guide_points(by["prima-persona-glitch-ps5"],loc,med)
        text=render("Glitch visuale",abstract,id_suffix="glitch")
        self.assertIn("Non ha una posizione fissa",text)
        self.assertEqual(text.count("data-vim-seek="),0)
        self.assertIn("non certifica",text)
        t=render("Platino",trophy_points(1,{"group":"finale"},points),id_suffix="trofeo-1")
        self.assertIn("Nessun punto fisso verificato",t)
        with self.assertRaises(ValueError):
            render("Invalid",[{"name":"Fake","where":"...","precision":"exact"}],id_suffix="fake")
        with self.assertRaises(ValueError):
            render("Invalid",id_suffix="../malicious")

    def test_invalid_source_data_fails_closed(self):
        guides,trophies,loc,points,med=fixture()
        broken=deepcopy(loc)
        mapped_guide=next(g for g in guides if not g.get("commands"))
        broken["guides"][mapped_guide["id"]][0]["precision"]="exact"
        with self.assertRaises(ValueError):
            validate(guides,trophies,broken,points)
        broken=deepcopy(points)
        broken["points"][0]["id"]=broken["points"][1]["id"]
        with self.assertRaises(ValueError):
            validate(guides,trophies,loc,broken)
        broken=deepcopy(points)
        broken["points"].pop()
        with self.assertRaises(ValueError):
            validate(guides,trophies,loc,broken)

    def test_export_contract_matches_validated_inventory_and_rejects_unsafe_rollout(self):
        guides,trophies,loc,points,_=fixture()
        report=validate(guides,trophies,loc,points)
        self.assertEqual(json.loads(as_json(report)),report)
        for key,value in (
                ("schema","wrong"),
                ("pages_with_interactive_map",71),
                ("articles_with_map",69),
                ("guide_location_descriptions",18),
                ("collectible_descriptions",156),
                ("exact_gameplay_coordinate_pairs_verified",1),
                ("external_maps_loaded_automatically",True),
                ("named_place_search_is_exact_pin",True),
                ("providers",[])):
            with self.subTest(key=key):
                broken=deepcopy(report)
                broken[key]=value
                with self.assertRaises(ValueError):
                    as_json(broken)

    def test_js_has_no_autoload_no_third_party_code_executed_without_click(self):
        js=Path("site/assets/interactive-map-v1.js").read_text(encoding="utf-8")
        self.assertIn('load.addEventListener("click"',js)
        self.assertIn('frame=document.createElement("iframe")',js)
        self.assertIn('frame.src=url',js)
        self.assertIn("https://vice-map.com/embed/map",js)
        self.assertIn("https://gta6.city/embed/map",js)
        self.assertIn("game-map-load-intent",js)
        self.assertIn("game-map-named-search-intent",js)
        self.assertNotIn("localStorage",js)
        self.assertNotIn("fetch(",js)
        self.assertNotIn("postMessage(",js)
        self.assertNotIn("window.PSN",js)
        self.assertNotIn("psn_api",js)
        self.assertNotIn("autoplay",js)

    def test_exported_public_build_has_external_and_local_map_panels(self):
        if not (ROOT/"index.html").exists():
            self.skipTest("Production site not built yet")
        from interactive_article_maps_v1 import LEGACY_MAP_ARTICLES, LOCAL_GARAGE_ARTICLES, TROPHY_STEP_MAP_ROUTES
        guides,trophies,_,_,_=fixture()
        report=json.loads((ROOT/"map-rollout-v1.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(as_json(report)),report)
        self.assertEqual(report["pages_with_interactive_map"],76)
        g,t=article_paths(guides,trophies)
        for path in [*g,*sorted(t-TROPHY_STEP_MAP_ROUTES),"collezionabili/percorsi/","mappe-guide/",*LEGACY_MAP_ARTICLES]:
            html=(ROOT/path/"index.html").read_text(encoding="utf-8")
            self.assertEqual(html.count("data-vi-map "),1,path)
            self.assertIn("interactive-map-v1.css?v=",html)
            self.assertIn("interactive-map-v1.js?v=",html)
            self.assertNotIn("<iframe src=",html)
            self.assertIn('href="https://vice-map.com/"',html)
            self.assertIn('data-vim-load',html)
            self.assertIn("mappa-interattiva",html)
        for path in TROPHY_STEP_MAP_ROUTES:
            html=(ROOT/path/"index.html").read_text(encoding="utf-8")
            self.assertEqual(html.count('id="mappa-interattiva"'),1)
            self.assertEqual(html.count('data-open-gta-guide-map="gang-operation-004"'),1)
            self.assertNotIn("data-vi-map ",html)
            self.assertNotIn("interactive-map-v1.js?v=",html)
        for path in LOCAL_GARAGE_ARTICLES:
            html=(ROOT/path/"index.html").read_text(encoding="utf-8")
            self.assertEqual(html.count("data-open-gta-guide-map="),3 if path.endswith("/thompson-court/") else 1,path)
            self.assertIn("open-gta-guide-map.js?v=",html)
            self.assertNotIn("data-map-pin=",html)
            self.assertNotIn("data-vi-map ",html)
            self.assertNotIn("<iframe src=",html)
        south=(ROOT/"garage-gratuiti/southside-storage/index.html").read_text(encoding="utf-8")
        self.assertNotIn("data-vi-map ",south)
        self.assertEqual(south.count("data-open-gta-guide-map="),6)
        self.assertEqual(south.count("data-southside-map-pin="),6)
        self.assertNotIn("Zoom con due dita",south)
        self.assertEqual(south.count('data-youtube-id="mu_VCQKeXvM"'),6)
        self.assertIn("open-gta-guide-map.js?v=",south)
        self.assertNotIn("interactive-map-v1.js?v=",south)
        collect=(ROOT/"collezionabili/percorsi/index.html").read_text(encoding="utf-8")
        self.assertEqual(collect.count('data-vim-map-search='),157)
        self.assertIn("Kenton",collect)
        self.assertIn("157 checkpoint",collect)
        guide=(ROOT/"guide-e-tutorial/soldi-facili-capitolo-1/index.html").read_text(encoding="utf-8")
        self.assertIn("Cerca nome nella mappa",guide)
        self.assertIn("data-vim-map-search",guide)
        spoiler=(ROOT/"guide-e-tutorial/meditazione-capitolo-1/index.html").read_text(encoding="utf-8")
        self.assertIn('class="v-map-spoiler"',spoiler)
        self.assertIn("Mostra la mappa interattiva",spoiler)
        self.assertNotIn("interactive-map-v1.js?v=",(ROOT/"index.html").read_text(encoding="utf-8"))
        self.assertTrue((ROOT/"assets/interactive-map-v1.js").is_file())
        self.assertTrue((ROOT/"assets/interactive-map-v1.css").is_file())
        self.assertIn(BASE+"mappe-guide/",(ROOT/"sitemap.xml").read_text(encoding="utf-8"))


if __name__=="__main__": unittest.main()
