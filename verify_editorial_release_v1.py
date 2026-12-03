"""Public HTTP verification of exact reader contracts; never writes or publishes."""
import re,time
from creator_video_hub_v1 import CURATED as REVIEWED_VIDEOS
from urllib.request import Request,urlopen
BASE="https://xfederiko11.github.io/gta-6/"
CHECKS={
 "":('id="ultimi-articoli"','data-magazine-search','magazine-quick-search-v1.js?v='),
 "articoli/":('data-chronology-search','data-chronology-subfilter','data-archive-pager','archive-summary','data-umami-event="category-open"','<title>Articoli GTA 6: guide, news e aggiornamenti</title>'),
 "guide-e-tutorial/":('data-editorial-route="salvare-auto"','/gta-6/salvare-auto/'),
 "articoli/categoria/veicoli/":('data-archive-group="veicoli"','<title>Auto GTA 6: veicoli, garage e registrazione</title>','aria-label="Percorsi consigliati"'),
 "video-tutorial/":('id="video-southside-powerpyx-video"','id="video-waink-tutorial"','id="video-meditazione-capitolo-1"','"numberOfItems":'+str(len(REVIEWED_VIDEOS))),
 "articoli/pagina/2/":('data-archive-page="2"','data-archive-pager'),
 "articoli/tag/":('data-tag-directory','/articoli/tag/auto-e-veicoli/','reader-theme.css?v='),
 "articoli/tag/auto-e-veicoli/":('data-tag-id="auto-e-veicoli"','data-tag-pager','reader-theme.css?v='),
 "articoli/tag/glitch/":('data-tag-id="glitch"','name="robots" content="noindex,follow"'),
 "articoli/tag/codici-ps5/":('data-tag-id="codici-ps5"','name="robots" content="noindex,follow"'),
 "articoli/categoria/hdr/":('data-chronology-category="HDR OLED"','data-archive-group="hdr"'),
 "articoli/categoria/trucchi/":('data-chronology-category="Trucchi"','data-archive-group="trucchi"'),
 "articoli/categoria/veicoli/garage/":('data-archive-sub="garage"','data-sub="garage"'),
 "salvare-auto/":('Come salvare e registrare un’auto in GTA 6','data-editorial-next','"datePublished":"2026-11-20"','data-magazine-article="v1"','data-magazine-steps','data-magazine-related'),
 "guide-e-tutorial/meditazione-capitolo-1/":('data-meditation-map','www.gtabase.com/gta-6/map/?feature=meditation','Port Gellhorn','"datePublished":"2026-11-18"','data-magazine-article="v1"','data-magazine-steps','data-magazine-related'),
 "guide-e-tutorial/soldi-2500-three-sheets-liquor/":('data-magazine-article="v1"','data-magazine-steps','data-magazine-related'),
 "glitch/":('data-glitch-index','data-chronology-path="guide-e-tutorial/glitch-prima-persona-ps5/"'),
 "guide-e-tutorial/key-cloner/":("data-legit-guide","Key Cloner"),
 "guide-e-tutorial/vendere-veicoli/":("data-legit-guide","Photo/Shoot"),
 "garage-gratuiti/southside-storage/":('data-vc-code-value value="1010"',),
 "veicoli/pfister-vanessas-growler/":('data-vc-code-value value="92665"',),
 "veicoli/invetero-spiderweb-coquette/":('data-vc-code-value value="092319"',),
 "veicoli/declasse-applesauce-bobcat/":('data-vc-code-value value="360782"',),
}
for key in ("port-gellhorn","thompson-court","ne-15th-street","pegassi-residences"):
    CHECKS["garage-gratuiti/garage-storia/"+key+"/"]=("data-garage-guide","www.gtabase.com/gta-6/properties/")
def release_checks(paths):
    from article_chronology_v1 import PAGE_SIZE, page_path
    southside = "garage-gratuiti/southside-storage/"
    archive = page_path(page=1 + paths.index(southside) // PAGE_SIZE)
    checks = CHECKS.copy()
    checks[archive] = (*checks.get(archive, ()), f'data-chronology-path="{southside}"', f'href="{BASE}{southside}"')
    return checks

def verify():
    from article_chronology_v1 import PAGE_SIZE, inventory
    paths = [row[0] for row in inventory()]
    for path,markers in release_checks(paths).items():
        for attempt in range(4):
            try:
                with urlopen(Request(BASE+path,headers={"Cache-Control":"no-cache","User-Agent":"GTA6Italia-ReleaseQA/1.0"}),timeout=15) as response:
                    assert response.status==200 and response.geturl()==BASE+path
                    body=response.read(1500001).decode()
                assert len(body)<=1500000
                assert 'rel="canonical" href="'+BASE+path+'"' in body
                missing = [marker for marker in markers if marker not in body]
                assert not missing, (path or "/", missing)
                if path == "":
                    assert re.findall(r'data-chronology-path="([^"]+)"', body) == paths[:PAGE_SIZE], "Home chronology order"
                if path=="glitch/":assert len(re.findall(r'data-chronology-path="',body))==1
                if path in ("","articoli/","articoli/pagina/2/"):
                    assert len(re.findall(r'data-chronology-path="',body))==25,path
                if path.startswith("articoli/categoria/"):
                    assert 1<=len(re.findall(r'data-chronology-path="',body))<=25,path
                print("PUBLIC_EDITORIAL_RELEASE_OK",BASE+path)
                break
            except (OSError,AssertionError):
                if attempt==3:raise
                time.sleep(4*(attempt+1))
if __name__=="__main__":verify()
