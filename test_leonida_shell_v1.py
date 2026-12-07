"""QA for the shared design: route integrity, keyboard, touch and local state."""
from pathlib import Path
import json
import os
import re
import sys
import unittest

import leonida_shell_v1 as shell


class ShellTests(unittest.TestCase):
    def test_presentation_is_idempotent_and_preserves_metadata(self):
        doc = ('<!doctype html><html lang="it"><head>'
               '<link rel="canonical" href="'+shell.BASE+'guide-e-tutorial/">'
               '<meta property="og:image" content="cover.jpg">'
               '<script type="application/ld+json">{"@type":"Article"}</script></head>'
               '<body data-design-version="test"><main><h1>Titolo</h1></main></body></html>')
        changed = shell.inject(doc, "guide-e-tutorial/", "test")
        self.assertIn(shell.MARKER, changed)
        self.assertEqual(changed.count('aria-current="page"'), 1)
        self.assertEqual(shell.inject(changed,"guide-e-tutorial/","test"),changed)
        for tag in ('<link rel="canonical" href="'+shell.BASE+'guide-e-tutorial/">',
                    '<meta property="og:image" content="cover.jpg">',
                    '<script type="application/ld+json">{"@type":"Article"}</script>',
                    '<main><h1>Titolo</h1></main>'):
            self.assertIn(tag, changed)
        self.assertEqual(shell.inject(doc.replace(' data-design-version="test"',''), '', 'test'),
                         doc.replace(' data-design-version="test"',''))

    def test_production_home_and_gallery(self):
        root=Path("_site")
        home=(root/"index.html").read_text()
        self.assertIn(shell.MARKER,home)
        raw=re.search(r'<script type="application/json" data-le-scenes>(.*?)</script>',home)[1]
        slides=json.loads(raw)
        self.assertEqual(len(slides),32)
        self.assertEqual(len({s["src"] for s in slides}),32)
        for slide in slides:
            self.assertTrue((root/slide["src"].removeprefix(shell.BASE)).is_file())
        self.assertEqual(home.count("data-le-hero-image"),1)
        self.assertIn("fetchpriority=\"high\"",home)
        self.assertEqual(home.count('class="le-bento-card"'),6)
        data=json.loads(Path("data/collectible_routes_v4.json").read_text())
        self.assertIn(f'{len(data["points"])} checkpoint documentati', home)
        gallery=(root/"immagini-ufficiali/index.html").read_text()
        manifest=json.loads(Path("site/assets/rockstar/gta-vi/manifest.json").read_text())
        self.assertEqual(gallery.count(" data-le-photo"),len(manifest["assets"]))
        self.assertIn("data-le-lightbox",gallery)
        self.assertNotIn("data-le-lightbox",home)
        self.assertNotIn("/gta-6/assets/rockstar/gta-vi/originals/",gallery)


def browser():
    from functools import partial
    from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
    from threading import Thread
    from urllib.parse import unquote,urlsplit
    from playwright.sync_api import sync_playwright
    from browser_qa_helpers import select_reader_theme
    root=Path("_site").resolve()
    class Serve(SimpleHTTPRequestHandler):
        def log_message(self,*args): pass
        def translate_path(self,path):
            result=(root/unquote(urlsplit(path).path).removeprefix("/gta-6/").lstrip("/")).resolve()
            return str(result if result.is_relative_to(root) else root/"missing")
        def do_GET(self):
            path=Path(self.translate_path(self.path))
            if path.is_dir(): path=path/"index.html"
            if path.is_file() and path.suffix==".html":
                raw=path.read_text().replace(shell.BASE,origin).encode()
                self.send_response(200)
                self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("Content-Length",str(len(raw)))
                self.end_headers(); self.wfile.write(raw)
            else: super().do_GET()
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Serve,directory=root))
    origin=f"http://127.0.0.1:{server.server_port}/gta-6/"
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as pw:
            engine=os.environ.get("LEONIDA_ENGINE","chromium")
            binary=os.environ.get("LEONIDA_CHROMIUM") if engine=="chromium" else None
            app=getattr(pw,engine).launch(**({"executable_path":binary} if binary else {}))
            for width in (320,390,1024,1440):
                mobile=width<1024
                context=app.new_context(viewport={"width":width,"height":880},has_touch=mobile,reduced_motion="reduce")
                context.route("**/*",lambda req:req.continue_() if req.request.url.startswith(origin) else req.abort())
                context.add_init_script('''(() => {
                    localStorage.setItem("gta6-italia:trophies:v1",JSON.stringify(["1","2","999"]));
                    window.__leShifts=[];
                    if ('PerformanceObserver' in window && PerformanceObserver.supportedEntryTypes?.includes('layout-shift')) {
                      new PerformanceObserver(e=>window.__leShifts.push(...e.getEntries().filter(x=>!x.hadRecentInput).map(x=>x.value))).observe({type:'layout-shift',buffered:true});
                    }
                })();''')
                page=context.new_page()
                errors=[]
                page.on("pageerror",lambda e: errors.append(str(e)))
                assert page.goto(origin).status==200
                page.locator("img[data-le-hero-image]").evaluate("img=>img.decode()")
                source=page.locator("img[data-le-hero-image]").evaluate("img=>img.currentSrc")
                assert not source.endswith("-480.webp"),(width,source)
                assert not page.locator("[data-le-hero-next]").is_hidden()
                assert page.locator("[data-le-trophy-count]").inner_text()=="2 / 55"
                assert page.locator(".le-bottom-dock").is_visible()==mobile
                if mobile:
                    def check_dock():
                        boxes=page.locator(".le-bottom-dock a").evaluate_all("""links=>links.map(a=>{
                          const b=a.getBoundingClientRect();
                          const hit=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);
                          return [b.width,b.height,b.left,b.right,hit===a||a.contains(hit)];
                        })""")
                        assert len(boxes)==5 and all(w>=44 and h>=44 and l>=-1 and r<=width+1 and hit
                                                      for w,h,l,r,hit in boxes),(engine,width,boxes)
                    check_dock()
                    rail=page.locator("#ultimi-articoli .archive-grid")
                    rail.scroll_into_view_if_needed()
                    cards=rail.locator("a[data-chronology-path]")
                    assert cards.count()>=10
                    assert cards.first.bounding_box()["width"]>=180,(engine,width,cards.first.bounding_box())
                    for idx in (0,1,cards.count()-1):
                        assert cards.nth(idx).bounding_box()["width"]>=180,(engine,width,idx)
                    assert rail.evaluate("e=>e.scrollWidth>e.clientWidth"),(engine,width)
                    cards.last.scroll_into_view_if_needed()
                    assert rail.evaluate("e=>e.scrollLeft>0"),(engine,width)
                    check_dock()
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(engine,width)
                    page.evaluate("scrollTo(0,0)")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),width
                assert page.evaluate("window.__leShifts.reduce((a,b)=>a+b,0)") == 0, (width,page.evaluate("window.__leShifts"))
                if width in (390,1440):
                    shots=Path("reader-qa");shots.mkdir(exist_ok=True)
                    page.screenshot(path=str(shots/f"leonida-home-{width}.png"),animations="disabled")
                page.locator("[data-le-hero-next]").click()
                page.wait_for_function("document.querySelector('[data-le-hero-progress]').value===2")
                trigger=page.locator(".le-bottom-dock [data-le-search-open]" if mobile else ".ed-nav-search[data-le-search-open]")
                if mobile:
                    trigger.click()
                else:
                    trigger.focus()
                    page.keyboard.press("Control+k")
                dialog=page.locator("[data-le-command]")
                assert dialog.is_visible()
                field=dialog.locator("[data-le-command-input]")
                field.fill("Southside Storage")
                dialog.locator('[data-le-command-results] a[href$="/garage-gratuiti/southside-storage/"]').first.wait_for()
                page.keyboard.press("Escape")
                assert dialog.is_hidden()
                for path in ("","trofei/","trofei/roadmap-platino/","guide-e-tutorial/","mappe-guide/",
                             "collezionabili/percorsi/","trucchi/","hdr-oled/","scoperte/","fonti/","crescita-x/"):
                    if path: assert page.goto(origin+path).status==200,path
                    for theme in ("dark","light"):
                        select_reader_theme(page, theme)
                        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,path,theme)
                page.goto(origin+"immagini-ufficiali/")
                page.locator("[data-le-photo]").first.click()
                light=page.locator("[data-le-lightbox]")
                assert light.is_visible()
                before=light.locator("img").get_attribute("src")
                page.keyboard.press("ArrowRight")
                page.wait_for_function("(before)=>document.querySelector('[data-le-lightbox-img]').getAttribute('src')!==before",arg=before)
                if mobile:
                    stage=light.locator("[data-le-lightbox-stage]")
                    stage.evaluate("""e=>{
                      const ev=(type,x,y)=>new PointerEvent(type,{bubbles:true,pointerType:'touch',pointerId:8,clientX:x,clientY:y,isPrimary:true});
                      e.dispatchEvent(ev('pointerdown',60,25)); e.dispatchEvent(ev('pointerup',62,180));
                    }""")
                    assert light.is_hidden()
                else:
                    page.keyboard.press("Escape")
                    assert light.is_hidden()
                assert not errors, (width,errors)
                context.close()
                print("LEONIDA_BROWSER_OK",engine,width,"dark/light, search, media, readable rail and dock",flush=True)
            # Exercise playback separately from the other tests' reduced-motion default.
            from time import monotonic
            from urllib.parse import urlsplit
            home=(root/"index.html").read_text()
            scenes=json.loads(re.search(r'<script type="application/json" data-le-scenes>(.*?)</script>',home)[1])
            keys=[{urlsplit(v.split()[0]).path for v in row["srcset"].split(",")} for row in scenes]
            context=app.new_context(viewport={"width":390,"height":880},has_touch=True,reduced_motion="no-preference")
            context.route("**/*",lambda req:req.continue_() if req.request.url.startswith(origin) else req.abort())
            # HTML images elsewhere on the page may reuse a hero asset. Count
            # detached hero images separately from normal editorial image requests.
            context.add_init_script("""(() => {
                const OriginalImage = window.Image;
                window.__leAllocatedImages = [];
                window.Image = new Proxy(OriginalImage, {
                    construct(target, args, newTarget) {
                        const image = Reflect.construct(target, args, newTarget);
                        window.__leAllocatedImages.push(image);
                        return image;
                    }
                });
            })();""")
            page=context.new_page()
            loaded=set()
            def record(request):
                path=urlsplit(request.url).path
                if request.resource_type=="image":
                    loaded.update(i for i,variants in enumerate(keys) if path in variants)
            page.on("request",record)
            begun=monotonic()
            assert page.goto(origin,wait_until="domcontentloaded").status==200
            page.wait_for_function("document.querySelector('[data-le-hero]').dataset.leRotating==='true'")
            # This includes the first speculative image budget, not the complete carousel.
            page.wait_for_timeout(1600)
            assert page.locator("[data-le-hero-progress]").evaluate("p=>p.value")==1
            assert {0,1}<=loaded,(engine,loaded)
            allocated=page.evaluate("""window.__leAllocatedImages
                .filter(img=>img.classList.contains('le-hero-image'))
                .map(img=>({src:new URL(img.src).pathname, priority:img.fetchPriority}))""")
            assert allocated==[{"src":urlsplit(scenes[1]["src"]).path,"priority":"low"}],(engine,allocated)
            page.wait_for_function("document.querySelector('[data-le-hero-progress]').value===2",timeout=6000)
            print("LEONIDA_AUTOPLAY_OK",engine,"1 initial + 1 ahead; first advance in",round(monotonic()-begun,2),"s",flush=True)
            context.close()
            app.close()
    finally:
        server.shutdown();server.server_close()


if __name__=="__main__":
    if "--browser" in sys.argv: browser()
    else: unittest.main()
