"""Contract checks and real browser QA for native article maps."""
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
from unittest import TestCase
import json
import re
import sys
import unittest

import native_article_maps_v1 as native
import open_gta_guide_map as original
from interactive_article_maps_v1 import EXTERNAL_ALLOWED
# unittest also discovers this focused suite through the existing CI entry point.
from test_step_guide_maps_v1 import ReviewedStepTests

PILOT="articoli/gta-vi-leonida-sei-luoghi/"
BASE="https://xfederiko11.github.io/gta-6/"
DEL_RIO="veicoli/pfister-vanessas-growler/"
SOUTHSIDE="garage-gratuiti/southside-storage/"
IDS=("vice-city","leonida-keys","grassrivers","port-gellhorn","ambrosia","mount-kalaga")


class Markup(HTMLParser):
    def __init__(self, value):
        super().__init__(convert_charrefs=True)
        self.tags=[]
        self.feed(value)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag,dict(attrs)))


class NativeMapTests(TestCase):
    def setUp(self):
        self.doc=native.read(native.DATA)
        self.articles=native.read(Path("data/articles.json"))["articles"]
        self.manifest=native.read(native.MEDIA/"manifest.json")
        self.external=native.read(Path("data/map_external_permalinks_v1.json"))
        self.assets=native.read(native.ASSETS)

    def validate(self, value=None, assets=None):
        return native.validate(self.doc if value is None else value,self.articles,self.manifest,
                               self.external,EXTERNAL_ALLOWED,self.assets if assets is None else assets)

    def test_six_regions_match_the_article_and_manifest_without_points(self):
        row=self.validate()[PILOT]
        self.assertEqual(tuple(p["id"] for p in row["places"]),IDS)
        self.assertTrue(all(p["precision"]=="region" and "coords" not in p["geometry"] for p in row["places"]))
        original=next(a for a in self.articles if a["id"]==row["article_id"])
        self.assertEqual({p["section_id"]:p["image_ref"] for p in row["places"]},
                         {p["id"]:p["image"] for p in original["sections"]})
        self.assertEqual(row["backdrop"]["id"],"leonida-geografia")
        self.assertEqual(row["frame"],(416,584))

    def test_approximate_point_is_rejected(self):
        self.doc["maps"][0]["places"][0]["coords"]=[555,401]
        with self.assertRaisesRegex(ValueError,"cannot contain point coordinates"):
            self.validate()

    def test_exact_place_requires_approved_backdrop_and_matching_proof(self):
        p=self.doc["maps"][0]["places"][0]
        p.pop("schematic_slot")
        p.update(precision="exact",coords=[555,401])
        with self.assertRaisesRegex(ValueError,"separately reviewed"):
            self.validate()

    def test_raster_is_deny_by_default(self):
        self.doc["maps"][0]["backdrop_id"]="unreviewed-raster"
        with self.assertRaisesRegex(ValueError,"backdrop still needs review"):
            self.validate()
        a=deepcopy(self.assets)
        a["approved"]=[dict(id="unreviewed-raster",path="https://example.org/map.webp",sha256="0"*64,
                           license="CC-BY-4.0",source_url="https://example.org/source",rights_url="https://example.org/license",
                           credit="Fixture",exact_places={},area_shapes={})]
        with self.assertRaisesRegex(ValueError,"local map"):
            self.validate(assets=a)

    def test_reviewed_raster_requires_consistent_point_and_area_proofs(self):
        # Synthetic review record and tmp asset: never catalogue this as real game evidence.
        from hashlib import sha256
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as d:
            site=Path(d)
            raster=site/"assets/maps/fixture.webp"
            raster.parent.mkdir(parents=True)
            data=(native.MEDIA/self.manifest["assets"][0]["preview"]).read_bytes()
            raster.write_bytes(data)
            row=self.doc["maps"][0]
            self.doc["maps"]=[row]
            row["backdrop_id"]="fixture"
            point=row["places"][0]
            point.pop("schematic_slot")
            point.update(precision="exact",coords=[555,401])
            evidence="https://example.org/review"
            areas={p["id"]:dict(shape=self.doc["schematic"]["slots"][p["schematic_slot"]]["shape"],evidence_url=evidence)
                   for p in row["places"][1:]}
            self.assets["approved"]=[dict(id="fixture",path="assets/maps/fixture.webp",sha256=sha256(data).hexdigest(),
                                         source_url=evidence,rights_url=evidence,credit="Fixture",license="CC0-1.0",
                                         exact_places={point["id"]:dict(coords=[555,401],evidence_url=evidence)},
                                         area_shapes=areas)]
            verify=lambda: native.validate(self.doc,self.articles,self.manifest,self.external,EXTERNAL_ALLOWED,
                                           self.assets,site=site)[PILOT]
            self.assertEqual(verify()["places"][0]["geometry"]["coords"],[555,401])
            point["coords"]=[555,402]
            with self.assertRaisesRegex(ValueError,"separately reviewed"):verify()
            point["coords"]=[555,401]
            areas.pop(row["places"][1]["id"])
            with self.assertRaisesRegex(ValueError,"cannot be overlaid"):verify()

    def test_wrong_photo_external_and_route_are_rejected(self):
        for key,value,error in [("image_ref","Leonida_Keys_01.jpg","photo must match"),
                                ("image_ref","../../orig.webp","unauthorized map photo"),
                                ("related_guide_url","//example.org/","Unsafe related guide"),
                                ("external_ref_id","unknown-source","verified link registry"),
                                ("section_id","new-unverified-section","article section")]:
            with self.subTest(key=key,value=value):
                d=deepcopy(self.doc)
                d["maps"][0]["places"][0][key]=value
                with self.assertRaisesRegex(ValueError,error):self.validate(d)

    def test_duplicate_identity_and_invalid_shape_are_rejected(self):
        d=deepcopy(self.doc)
        d["maps"][0]["places"][1]["id"]=d["maps"][0]["places"][0]["id"]
        with self.assertRaisesRegex(ValueError,"Duplicate place"): self.validate(d)
        d=deepcopy(self.doc)
        d["schematic"]["slots"]["vice-city"]["shape"]=[[1,1],[2,2],[3,3]]
        with self.assertRaisesRegex(ValueError,"Invalid schematic polygon"):self.validate(d)

    def test_markup_has_static_cards_and_preview_but_no_external_loader(self):
        row=self.validate()[PILOT]
        html=native.render(row,lambda p:BASE+p)
        p=Markup(html)
        self.assertEqual(sum("data-vim-native-card" in a for _,a in p.tags),6)
        self.assertEqual(sum("data-vim-native-preview-place" in a for _,a in p.tags),6)
        self.assertTrue(any("data-vim-native-canvas" in a and "hidden" in a for _,a in p.tags))
        self.assertIn("data-vim-native-fallback",html)
        self.assertIn("I nomi servono a orientarsi",html)
        self.assertNotIn('<polygon data-vim-native-preview-place',html)
        self.assertIn("Open GTA 6 Map",html)
        self.assertIn("data-vim-native-preview-img",html)
        self.assertNotIn("<iframe",html)
        self.assertFalse(any(t=="script" and "src" in a for t,a in p.tags))
        images=[x for t,x in p.tags if t=="img" and x.get("data-promotional-media")=="rockstar"]
        self.assertEqual(len(images),6)
        self.assertTrue(all(x["loading"]=="lazy" and "/previews/" in x["src"] and x["data-promotional-media"]=="rockstar" for x in images))
        payload=json.loads(re.search(r'<script type="application/json" data-vim-native-data>(.*?)</script>',html)[1])
        self.assertTrue(payload["backdrop"]["overview"].endswith("-anteprima.webp"))
        self.assertEqual(payload["backdrop"]["bounds"],[0,0,416,584])
        self.assertTrue(all("coords" not in place and len(place["shape"])>=3 for place in payload["places"]))
        self.assertEqual({a["href"] for t,a in p.tags if t=="a" and "gtamap.io" in a["href"]},
                         {EXTERNAL_ALLOWED["key-lento"],EXTERNAL_ALLOWED["port-gellhorn-garages"]})

    def test_vendored_leaflet_integrity_on_checkout_and_build(self):
        from hashlib import sha256
        expected={
            "leaflet.js":"db49d009c841f5ca34a888c96511ae936fd9f5533e90d8b2c4d57596f4e5641a",
            "leaflet.css":"a7837102824184820dfa198d1ebcd109ff6d0ff9a2672a074b9a1b4d147d04c6",
        }
        for root in (Path("site"),Path("_site")):
            if root.name=="_site" and not (root/"index.html").is_file(): continue
            for name,digest in expected.items():
                with self.subTest(root=root,name=name):
                    self.assertEqual(sha256((root/"assets/vendor/leaflet-1.9.4"/name).read_bytes()).hexdigest(),digest)

    def test_del_rio_uses_unmodified_tiles_and_reviewed_coordinates(self):
        self.assertNotIn(DEL_RIO,self.validate())
        html=original.render()
        section=Markup(html).tags[0][1]
        self.assertEqual(section["data-open-gta-guide-map"],"garage-016")
        self.assertEqual((float(section["data-x"]),float(section["data-y"])),(481.4375,468.875))
        self.assertEqual(section["data-tile-url"],"https://fbritoferreira.github.io/gta6/tiles/night/{z}/{z},{y},{x}.webp")
        self.assertIn("Il nostro segnaposto indica il cortile, non il tastierino.",html)
        self.assertIn('aria-label="Legenda della mappa"',html)
        self.assertNotIn("Usa due dita",html)
        self.assertIn("CC BY 4.0",html)
        self.assertIn("Centra",html)
        self.assertEqual(int(section["data-start-zoom"]),2)
        references=json.loads(section["data-landmarks"])
        self.assertEqual({p["icon"] for p in references},{"home","garage"})
        self.assertEqual({p["id"] for p in references},{
            "safehouse-001","safehouse-002","safehouse-003","safehouse-005","safehouse-006",
            "garage-010","garage-011","garage-012","garage-013",
        })
        bayside=next(p for p in references if p["id"]=="safehouse-002")
        self.assertEqual((bayside["x"],bayside["y"]),(497.2,473.9))
        self.assertNotIn("<iframe",html)
        self.assertNotIn("leonida-la-perle",html)

    def test_geographic_preview_cannot_bypass_review(self):
        for key in ("sha256","path"):
            assets=deepcopy(self.assets)
            assets["approved"][0]["preview"][key]="x"
            with self.subTest(key=key),self.assertRaises(ValueError):
                self.validate(assets=assets)

    def test_built_article_selectively_loads_local_map_assets(self):
        root=Path("_site")
        if not (root/PILOT/"index.html").exists(): self.skipTest("Run the visual build first")
        native.verify_output(root)
        article=(root/PILOT/"index.html").read_text()
        self.assertIn('<link rel="canonical" href="'+BASE+PILOT+'"',article)
        self.assertIn("native-leonida-map-v1.css?v=",article)
        self.assertRegex(article,r'<script src="[^"]+/native-leonida-map-v1[.]js[?]v=[^"]+" defer>')
        self.assertNotRegex(article,r'<script src="[^"]+vendor/leaflet')
        map_html=article.split('data-vim-native="leonida-sei-regioni"',1)[1].split('</section>',1)[0]
        self.assertNotIn("/rockstar/gta-vi/originals/",map_html)
        self.assertFalse((root/"assets/rockstar/gta-vi/originals").exists())
        self.assertTrue((root/"assets/vendor/leaflet-1.9.4/LICENSE").is_file())
        guide=(root/DEL_RIO/"index.html").read_text()
        self.assertEqual(guide.count('data-open-gta-guide-map="'),2)
        apartment=guide.split('<li data-vehicle-step="1">',1)[1].split('</li>',1)[0]
        self.assertIn('data-open-gta-guide-map="safehouse-002"',apartment)
        self.assertIn("Il pin indica il complesso",apartment)
        step = guide.split('id="passo-garage-del-rio"',1)[1].split('</li>',1)[0]
        self.assertIn('data-open-gta-guide-map="garage-016"',step)
        self.assertIn('id="mappa-garage-del-rio"',step)
        self.assertIn('aria-label="Legenda della mappa"',step)
        self.assertIn("open-gta-guide-map.js?v=",guide)
        self.assertNotIn("native-leonida-map-v1.js",guide)
        self.assertIn("Vedi il cortile sulla mappa",guide)
        self.assertNotIn('data-vi-map',guide)
        for path in ("","trofei/","mappe-guide/","veicoli/pfister-growler/"):
            other=(root/path/"index.html").read_text()
            self.assertNotIn("native-leonida-map-v1.js",other)
            self.assertNotIn("open-gta-guide-map.js",other)
            self.assertNotIn("data-vim-leaflet-js",other)


def browser():
    """Exercise exact Pages artifact, local-only, with/no JS and a blocked vendor."""
    import os
    from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
    from threading import Thread
    from urllib.parse import urlsplit,unquote
    from urllib.request import urlopen
    from base64 import b64decode
    from playwright.sync_api import sync_playwright
    root=Path("_site").resolve()
    class Serve(SimpleHTTPRequestHandler):
        def log_message(self,*a): pass
        def translate_path(self,path):
            dest=(root/unquote(urlsplit(path).path).removeprefix("/gta-6/").lstrip("/")).resolve()
            return str(dest if dest.is_relative_to(root) else root/"missing")
        def do_GET(self):
            path=Path(self.translate_path(self.path))
            if path.is_dir(): path=path/"index.html"
            if path.is_file() and path.suffix==".html":
                raw=path.read_text().replace(BASE,origin).encode()
                self.send_response(200)
                self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("Content-Length",str(len(raw)))
                self.end_headers(); self.wfile.write(raw)
            else: super().do_GET()
    server=ThreadingHTTPServer(("127.0.0.1",0),Serve)
    origin=f"http://127.0.0.1:{server.server_port}/gta-6/"
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            binary=os.environ.get("LEONIDA_CHROMIUM")
            engine=os.environ.get("LEONIDA_ENGINE","chromium")
            app=getattr(pw,engine).launch(**({"executable_path":binary} if binary and engine=="chromium" else {}))
            def prepared(width, js=True, block=False, theme="dark", hold_guide=False):
                ctx=app.new_context(viewport={"width":width,"height":920},has_touch=width<1024,
                                    java_script_enabled=js,reduced_motion="reduce")
                def handle(r):
                    if r.request.url.startswith(origin) and not (block and "/vendor/leaflet-" in r.request.url):
                        r.continue_()
                    else: r.abort()
                ctx.route("**/*",handle)
                ctx.add_init_script(f'localStorage.setItem("gta6-theme-v1","{theme}");')
                ctx.add_init_script(f"window.__holdGuideMap={str(hold_guide).lower()};")
                # Keep the initial observer idle even on a tall viewport, then explicitly trigger it.
                ctx.add_init_script("""(() => {
                    const Native=window.IntersectionObserver;
                    window.__mapIntersection=[];
                    window.IntersectionObserver=class extends Native {
                      constructor(cb,opts) { super(cb,opts); this.cb=cb; }
                      observe(t) {
                        if (t.closest?.('[data-vim-native]') || (window.__holdGuideMap && t.closest?.('[data-open-gta-guide-map]'))) window.__mapIntersection.push(()=>this.cb([{isIntersecting:true,target:t,intersectionRatio:1}]));
                        else super.observe(t);
                      }
                    }
                })();""")
                return ctx,ctx.new_page()
            for width in (320,390,1024,1440):
                for theme in ("dark","light"):
                    ctx,page=prepared(width,theme=theme)
                    errors=[]; broken=[]; vendors=[]; map_images=[]
                    page.on("pageerror",lambda e: errors.append(str(e)))
                    def record(r):
                        if "/vendor/leaflet-" in r.url: vendors.append(r.url)
                        if "/assets/maps/leonida-geografia-" in r.url: map_images.append(r.url)
                    page.on("request", record)
                    page.on("response",lambda r: broken.append(r.url) if r.url.startswith(origin) and r.status>=400 else None)
                    assert page.goto(origin+PILOT).status==200
                    stage=page.locator("[data-vim-native-stage]")
                    assert stage.locator("[data-vim-native-schematic]").is_visible()
                    assert not vendors, (width,theme,vendors)
                    before=stage.bounding_box()["height"]
                    page.evaluate("window.__mapIntersection.forEach(f=>f())")
                    canvas=page.locator("[data-vim-native-canvas]")
                    canvas.wait_for()
                    page.locator("[data-vim-native-ready]").wait_for()
                    assert abs(stage.bounding_box()["height"]-before)<1
                    assert canvas.locator(".vnm-area").count()==6
                    assert canvas.locator(".vnm-area").evaluate_all(
                        "paths=>paths.every(p=>getComputedStyle(p).strokeOpacity==='0'&&getComputedStyle(p).fillOpacity==='0')")
                    assert canvas.locator(".vnm-marker--exact").count()==0
                    assert len(vendors)==2,vendors
                    assert stage.locator('[data-vim-native-preview-img]').is_hidden()
                    assert canvas.locator('.vnm-local-backdrop').count()==1
                    assert not any(url.endswith('912310a.webp') for url in map_images),map_images
                    if width==390 and theme=="dark":
                        shots=os.environ.get("LEONIDA_MAP_SCREENSHOTS")
                        if shots:
                            stage.screenshot(path=f"{shots}/leonida-carta-390.png",animations="disabled")
                        zoom=page.locator('[data-vim-native-zoom-in]')
                        for _ in range(3): zoom.click()
                        canvas.locator('img[src$="912310a.webp"]').wait_for()
                        assert any(url.endswith('912310a.webp') for url in map_images),map_images
                        page.locator('[data-vim-native-reset]').click()
                    query=page.locator('[data-vim-native-search] input')
                    query.fill('gellhorn')
                    assert page.locator('[data-vim-native-card]:visible').count()==1
                    assert canvas.locator('.vnm-area:visible').count()==1
                    query.fill('non-esiste')
                    assert page.locator('[data-vim-native-card]:visible').count()==0
                    query.fill('')
                    assert page.locator('[data-vim-native-card]:visible').count()==6
                    assert canvas.locator('.vnm-area').count()==6
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,theme)
                    # Card -> map popup and region-first list is still navigable after interaction.
                    card=page.locator("#leonida-sei-regioni-card-grassrivers [data-map-focus]")
                    card.click()
                    popup=canvas.locator(".leaflet-popup-content")
                    assert "Grassrivers" in popup.inner_text()
                    assert card.get_attribute("aria-current")=="location"
                    # Keyboard geometry -> synchronized card.
                    area=canvas.locator('.vnm-area[aria-label*="Vice City"]').first
                    area.press("Enter")
                    assert "Vice City" in popup.inner_text()
                    assert page.locator('#leonida-sei-regioni-card-vice-city [data-map-focus]').get_attribute("aria-current")=="location"
                    # Inline editorial jump uses the same component, not a second map.
                    page.locator('#mount-kalaga [data-map-focus]').click()
                    assert "Mount Kalaga" in popup.inner_text()
                    assert not errors and not broken,(width,theme,errors,broken)
                    ctx.close()
                print("NATIVE_LEONIDA_MAP_BROWSER_OK",width,"light/dark",flush=True)
            # CI is hermetic by default; local visual smoke tests can fetch untouched original bytes.
            tile_re=re.compile(r"https://fbritoferreira[.]github[.]io/gta6/tiles/night/(\d)/\1,\d+,\d+[.]webp$")
            fixture=b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII=")
            live=os.environ.get("OPEN_GTA_LIVE_TILES")=="1"
            cached={}
            def tile_route(route):
                url=route.request.url
                assert tile_re.fullmatch(url),url
                if live:
                    if url not in cached:
                        with urlopen(url,timeout=15) as result:
                            assert result.status==200 and result.headers.get_content_type()=="image/webp",url
                            cached[url]=result.read()
                    route.fulfill(status=200,content_type="image/webp",body=cached[url])
                else:
                    route.fulfill(status=200,content_type="image/png",body=fixture)
            for width in (320,390,1440):
                ctx,page=prepared(width)
                requested=[]
                page.on("request",lambda r: requested.append(r.url) if r.url.startswith(original.TILE_ROOT) else None)
                ctx.route(tile_re,tile_route)
                assert page.goto(origin+DEL_RIO).status==200
                section=page.locator("#mappa-garage-del-rio")
                section.scroll_into_view_if_needed()
                stage=section.locator("[data-ogm-stage][data-ogm-ready]")
                stage.wait_for(timeout=20000)
                canvas=stage.locator("[data-ogm-canvas]")
                pin=canvas.locator(".ogm-pin")
                assert pin.count()==1
                assert canvas.locator(".leaflet-marker-icon").count()==9
                landmarks=canvas.locator(".ogm-landmark")
                assert canvas.get_by_title("Appartamento a Bayside",exact=True).count()==1
                assert canvas.get_by_title("Garage Pegassi Residences",exact=True).count()==0
                assert len(requested)>1 and any(x.endswith("/2/2,7,7.webp") for x in requested),requested
                assert all(tile_re.fullmatch(x) for x in requested),requested
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),width
                shots=os.environ.get("LEONIDA_MAP_SCREENSHOTS")
                if shots and width==390:
                    stage.screenshot(path=f"{shots}/del-rio-original-390.png",animations="disabled")
                # Pin is anchored at the verified point on initial load and after zooming.
                assert abs(pin.bounding_box()["x"]+22-canvas.bounding_box()["x"]-canvas.bounding_box()["width"]/2)<=2
                pin.press("Enter")
                assert "Cortile del garage" in canvas.locator(".leaflet-popup-content").inner_text()
                pin.press("Escape")
                plus=section.locator('[data-ogm-action="in"]')
                minus=section.locator('[data-ogm-action="out"]')
                assert minus.is_disabled()
                assert plus.is_enabled()
                assert plus.bounding_box()["height"]>=44 and minus.bounding_box()["height"]>=44
                for _ in range(3): plus.click()
                assert canvas.get_by_title("Garage Pegassi Residences",exact=True).count()==1
                for _ in range(2): plus.click()
                assert plus.is_disabled()
                if width>=1024:
                    canvas.click(position={"x":75,"y":30})
                    page.mouse.wheel(0,260)
                    page.wait_for_function("!document.querySelector('#mappa-garage-del-rio [data-ogm-action=in]').disabled")
                    for _ in range(5):
                        if plus.is_disabled(): break
                        plus.click()
                    assert plus.is_disabled()
                canvas.press("ArrowRight")
                page.wait_for_function("""() => {
                    const pin=document.querySelector('#mappa-garage-del-rio .ogm-pin').getBoundingClientRect();
                    const map=document.querySelector('#mappa-garage-del-rio [data-ogm-canvas]').getBoundingClientRect();
                    return Math.abs(pin.x+22-map.x-map.width/2)>20;
                }""")
                recenter=stage.get_by_role("button",name="Centra",exact=True)
                assert recenter.is_visible()
                hit=recenter.bounding_box()
                assert hit["height"]>=44 and hit["width"]>=44
                if width<1024: recenter.tap()
                else: recenter.click()
                assert not section.locator('[data-ogm-action="in"]').is_disabled()
                assert abs(pin.bounding_box()["x"]+22-canvas.bounding_box()["x"]-canvas.bounding_box()["width"]/2)<=2
                assert not canvas.locator(".leaflet-popup-content").is_visible()
                assert minus.is_disabled() and landmarks.count()==8
                reference=canvas.get_by_title("Appartamento a Bayside",exact=True)
                if width<1024: reference.tap()
                else: reference.click()
                assert "Appartamento a Bayside" in canvas.locator(".leaflet-popup-content").inner_text()
                assert page.locator('a[href="#mappa-garage-del-rio"]').is_visible()
                ctx.close()
                print("OPEN_GTA_DEL_RIO_GUIDE_OK",width,"live" if live else "fixture",flush=True)
            # The six maps belong to their steps; do not activate any other map on zoom/reset.
            from southside_step_maps_v1 import SOUTH_POINTS
            for width in (320,390):
                ctx,page=prepared(width,hold_guide=True)
                tiles_seen=[]
                def observe_tiles(route):
                    tiles_seen.append(route.request.url)
                    tile_route(route)
                ctx.route(tile_re,observe_tiles)
                assert page.goto(origin+SOUTHSIDE).status==200
                assert page.evaluate("window.__mapIntersection.length")==6
                assert not tiles_seen
                all_stages=page.locator("[data-ogm-stage]")
                assert all_stages.count()==6
                assert page.locator('script[src*="vendor/leaflet-1.9.4/leaflet.js"]').count()==1
                for index,(n,(upstream_id,name,*_)) in enumerate(SOUTH_POINTS.items()):
                    section=page.locator(f'[data-garage-step="{n}"] [data-open-gta-guide-map="{upstream_id}"]')
                    section.scroll_into_view_if_needed()
                    before=page.locator("[data-ogm-stage][data-ogm-ready]").count()
                    page.evaluate("(i)=>window.__mapIntersection[i]()",index)
                    stage=section.locator("[data-ogm-stage][data-ogm-ready]")
                    stage.wait_for(timeout=20000)
                    assert page.locator("[data-ogm-stage][data-ogm-ready]").count()==before+1
                    assert section.locator('.ogm-pin').get_attribute('title')==name
                    assert section.locator('.ogm-pin').count()==1
                    assert section.locator('.ogm-legend b.ogm-key--objective').count()==1
                    legend=section.locator(".ogm-legend")
                    assert legend.is_visible() and not section.locator("[data-ogm-hint]").is_visible()
                    actual=set(legend.locator('[data-ogm-key]').evaluate_all("nodes => nodes.map(n => n.dataset.ogmKey)"))
                    nearby=json.loads(section.get_attribute("data-landmarks"))
                    expected={"garage" if n==7 else "mural"}|{p["icon"] for p in nearby}
                    assert actual==expected and "shop" not in actual,(n,actual,expected)
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),width
                    plus=section.get_by_role("button",name="Aumenta lo zoom")
                    minus=section.get_by_role("button",name="Riduci lo zoom")
                    assert minus.is_disabled()
                    plus.tap()
                    assert minus.is_enabled()
                    if index:
                        previous=page.locator(f'#mappa-southside-{n-1}').get_by_role("button",name="Riduci lo zoom")
                        assert previous.is_disabled()
                    section.get_by_role("button",name="Centra",exact=True).tap()
                    assert minus.is_disabled()
                    if width==390 and n==2 and (shots:=os.environ.get("LEONIDA_MAP_SCREENSHOTS")):
                        section.screenshot(path=f"{shots}/southside-step-390.png",animations="disabled")
                assert not page.locator('iframe').count()
                ctx.close()
                print("OPEN_GTA_SOUTHSIDE_STEPS_OK",width,"six independent maps/legends",flush=True)
            # A daily article uses the same component, inside its original
            # instructions, without mounting maps that are not in view.
            for width in (320,1440):
                ctx,page=prepared(width,hold_guide=True)
                observed=[]
                def record_step_tiles(route):
                    observed.append(route.request.url)
                    tile_route(route)
                ctx.route(tile_re,record_step_tiles)
                assert page.goto(origin+"articoli/wyman-transgressor/").status==200
                assert not observed
                assert page.evaluate("window.__mapIntersection.length")==3
                for n,ident in enumerate(("wyman-car-003","wyman-car-001","wyman-car-002"),1):
                    panel=page.locator(f'[data-editorial-step="{n}"] [data-open-gta-guide-map="{ident}"]')
                    panel.scroll_into_view_if_needed()
                    page.evaluate("(i)=>window.__mapIntersection[i]()",n-1)
                    panel.locator("[data-ogm-ready]").wait_for(timeout=15000)
                    assert page.locator("[data-ogm-ready]").count()==n
                    assert panel.locator(".ogm-pin").count()==1
                    assert panel.locator(".ogm-legend").get_by_text("Relitto da scansionare").is_visible()
                    assert panel.locator(".ogm-hint").is_visible()==(width==1440)
                    assert panel.get_by_role("button",name="Aumenta lo zoom").is_enabled()
                    assert panel.get_by_role("button",name="Centra",exact=True).is_visible()
                    assert panel.locator('a[href$="?id='+ident+'"]').is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),width
                ctx.close()
                print("OPEN_GTA_WYMAN_STEP_MAPS_OK",width,flush=True)
            ctx,page=prepared(390,hold_guide=True)
            def selective_tiles(route):
                if route.request.url.endswith("/2/2,7,8.webp"):
                    route.abort()
                else:
                    tile_route(route)
            ctx.route(tile_re,selective_tiles)
            page.goto(origin+SOUTHSIDE)
            first=page.locator("#mappa-southside-2")
            first.scroll_into_view_if_needed()
            page.evaluate("window.__mapIntersection[0]()")
            first.locator("[data-ogm-stage][data-ogm-ready]").wait_for()
            target=page.locator("#mappa-southside-5")
            target.scroll_into_view_if_needed()
            page.evaluate("window.__mapIntersection[3]()")
            target.get_by_text("La mappa non è disponibile",exact=False).wait_for(timeout=10000)
            assert target.get_by_role("link",name="Apri la mappa originale",exact=False).is_visible()
            assert first.locator("[data-ogm-stage][data-ogm-ready]").count()==1
            ctx.close()
            ctx,page=prepared(390,js=False)
            page.goto(origin+SOUTHSIDE)
            assert page.locator(".ogm-legend").count()==6
            assert page.get_by_role("link",name="Apri la mappa originale",exact=False).count()==6
            assert not page.locator(".leaflet-container").count()
            ctx.close()
            # Verify the linked instruction stands still on init and when delayed tiles arrive.
            for width in (320,390):
                ctx,page=prepared(width,hold_guide=True)
                delayed=[]
                ctx.route(tile_re,lambda request: delayed.append(request))
                assert page.goto(origin+DEL_RIO+"#passo-garage-del-rio").status==200
                step=page.locator("#passo-garage-del-rio")
                assert 0 <= step.bounding_box()["y"] < 920
                def position():
                    return step.evaluate("(el) => {const y=el.getBoundingClientRect().top; return [y, y+window.scrollY]}")
                before=position()
                section=page.locator("#mappa-garage-del-rio")
                assert page.evaluate("window.__mapIntersection.length")==2
                page.evaluate("window.__mapIntersection[1]()")
                page.wait_for_function("document.querySelector('#mappa-garage-del-rio [data-ogm-canvas]').classList.contains('leaflet-container')")
                loading=position()
                assert all(abs(a-b)<=1 for a,b in zip(before,loading)), (width,"init",before,loading)
                page.wait_for_function("document.querySelectorAll('#mappa-garage-del-rio .leaflet-tile').length > 0")
                central=section.locator('.leaflet-tile[src$="/2/2,7,7.webp"]').get_attribute("src")
                for _ in range(10):
                    if any(r.request.url==central for r in delayed):
                        break
                    page.wait_for_timeout(50)
                assert any(r.request.url==central for r in delayed),central
                for route in delayed: tile_route(route)
                section.locator("[data-ogm-stage][data-ogm-ready]").wait_for()
                after=position()
                assert all(abs(a-b)<=1 for a,b in zip(before,after)), (width,"tiles",before,after)
                assert section.locator("[data-ogm-controls] button").last.is_enabled()
                assert section.get_by_role("button",name="Centra",exact=True).is_visible()
                assert not page.locator("#mappa-passo-1 .leaflet-container").count()
                print("OPEN_GTA_DEL_RIO_STEP_STABLE",width,before,after,flush=True)
                ctx.close()
            ctx,page=prepared(390)
            page.goto(origin+DEL_RIO)
            section=page.locator("#mappa-garage-del-rio")
            section.scroll_into_view_if_needed()
            section.get_by_text("La mappa non è disponibile",exact=False).wait_for(timeout=5000)
            assert page.locator('a[href="#mappa-garage-del-rio"]').is_visible()
            assert section.get_by_role("link",name="Apri la mappa completa",exact=False).is_visible()
            ctx.close()
            ctx,page=prepared(390,js=False)
            page.goto(origin+DEL_RIO)
            section=page.locator("#mappa-garage-del-rio")
            assert section.locator("[data-ogm-stage]").is_visible()
            assert section.locator("[data-ogm-status]").is_visible()
            assert section.locator("[data-ogm-controls] button").last.is_hidden()
            assert section.locator("[data-ogm-center]").is_hidden()
            assert page.locator('a[href="#mappa-garage-del-rio"]').is_visible()
            ctx.close()
            ctx,page=prepared(390,js=False)
            page.goto(origin+PILOT)
            assert page.locator("[data-vim-native-schematic]").is_visible()
            assert page.locator("[data-vim-native-card]:visible").count()==6
            assert page.locator("[data-vim-native-canvas]").is_hidden()
            assert page.locator("[data-vim-native-preview-img]").is_visible()
            assert not page.locator("[data-vim-native-search]").is_visible()
            assert page.locator("[data-vim-native-fallback]").is_visible()
            ctx.close()
            ctx,page=prepared(390,block=True)
            page.goto(origin+PILOT)
            page.evaluate("window.__mapIntersection.forEach(f=>f())")
            page.wait_for_function("document.querySelector('[data-vim-native]').dataset.vimNativeState==='error'")
            assert page.locator("[data-vim-native-card]:visible").count()==6
            assert page.locator("[data-vim-native-schematic]").is_visible()
            ctx.close()
            app.close()
            print("NATIVE_LEONIDA_MAP_FALLBACK_OK no JS / vendor blocked",flush=True)
    finally:
        server.shutdown();server.server_close()


if __name__=="__main__":
    if "--browser" in sys.argv:browser()
    else:unittest.main()
