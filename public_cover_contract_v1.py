"""Verify the exact public social-cover contract; never authorize X publishing.

Keep the existing photographic checks for the original five routes. Permit
original illustrations only for the explicitly reviewed original diagrams,
and only when their guide snapshot, HTML and independently rendered JPEG agree.
"""
import argparse
import hashlib
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
import time
from urllib.request import Request, urlopen

import infographic_cards_v1 as inf

BASE=inf.BASE
PHOTO_PATHS=("salvare-auto/","guide-e-tutorial/scansionare-veicoli/",
             "guide-e-tutorial/studiare-animali/","articoli/gta-vi-leonida-sei-luoghi/",
             "articoli/gta-vi-ultimate-edition-auto-garage/")
PILOT={"guide-e-tutorial/scansionare-veicoli/":"waink-tracker-check-v1",
       "guide-e-tutorial/70-sfide-100-percento/":"sfide-due-traguardi-v1",
       "guide-e-tutorial/meditazione-capitolo-1/":"meditazione-progressi-v1",
       "guide-e-tutorial/viaggio-rapido-taxi/":"taxi-supplemento-v1",
       "guide-e-tutorial/poligoni-concentrazione/":"poligoni-conteggio-ori-v1"}
PATHS=tuple(dict.fromkeys(PHOTO_PATHS+tuple(PILOT)))
PHOTO_KINDS=(["official_game_photo"],["approved_gameplay"])


def cover_for(path):
    if path not in PATHS:
        raise ValueError("Unexpected public cover route")
    return BASE+"assets/social-cards/"+hashlib.sha256(path.encode()).hexdigest()[:16]+".jpg"


def reviewed_cards():
    cards=inf.load()
    guides=json.loads(Path("data/guide.json").read_text(encoding="utf-8"))["guides"]
    result={}
    for path,card_id in PILOT.items():
        card=cards.get(path)
        if not card or card["id"]!=card_id or not inf.reviewed_guide(card,guides):
            raise ValueError("Pilot diagram requires renewed editorial review: "+path)
        result[path]=(card,inf.jpeg_digest(card))
    return result


class DiagramPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical=[]
        self.meta={}
        self.h1=0
        self.covers=[]
        self.active=None
        self.after_h1=False
        self.in_caption=False
        self.banner=False

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="link" and a.get("rel")=="canonical":
            self.canonical.append(a.get("href"))
        if tag=="meta":
            for key in ("name","property"):
                if key in a:
                    self.meta.setdefault(a[key],[]).append(a.get("content"))
        if tag=="h1":
            self.h1+=1
        if tag=="figure" and "ci-section-cover" in a.get("class","").split():
            self.banner=True
        if tag=="figure" and a.get("data-article-cover")=="shared-social":
            self.active={"after_h1":self.after_h1,"images":[],"captions":[]}
            self.covers.append(self.active)
        elif self.active is not None and tag=="img":
            self.active["images"].append((a.get("src"),a.get("width"),a.get("height"),a.get("alt")))
        elif self.active is not None and tag=="figcaption":
            self.in_caption=True
            self.active["captions"].append("")
        self.after_h1=False

    def handle_endtag(self,tag):
        if tag=="h1":
            self.after_h1=True
        if tag=="figcaption":
            self.in_caption=False
        if tag=="figure":
            self.active=None
            self.in_caption=False
            self.after_h1=False

    def handle_data(self,data):
        if self.active is not None and self.in_caption:
            self.active["captions"][-1]+=data
        if data.strip():
            self.after_h1=False


def verify(path,html,data,mime,reviewed):
    """Old photographic checks remain; only the narrow pilot may use diagrams."""
    cover=cover_for(path)
    kinds=re.findall(r'<meta name="gta6:cover-kind" content="([^"]+)">',html)
    hashes=re.findall(r'<meta name="gta6:cover-sha256" content="([a-f0-9]{64})">',html)
    assert len(hashes)==1, (path,"cover hash metadata")
    assert html.count('<meta property="og:image" content="'+cover+'">')==1, path
    assert html.count('<meta name="twitter:image" content="'+cover+'">')==1, path
    figure=html.split('data-article-cover="shared-social"',1)[1].split('</figure>',1)[0]
    assert 'src="'+cover+'"' in figure, path
    assert len(data)<=1600000 and mime=="image/jpeg", path
    assert data.startswith(bytes.fromhex("ffd8ff")) and data.endswith(bytes.fromhex("ffd9")), path
    actual=hashlib.sha256(data).hexdigest()
    assert actual==hashes[0], (path,"public JPEG digest")
    if kinds in PHOTO_KINDS:
        # Approved gameplay retains the generator's precedence. A photo is
        # never evidence that the original diagram is available for X.
        if path in PILOT:
            assert kinds==["approved_gameplay"], (path,"expected diagram or approved screenshot")
            assert 'gta6:infographic-id' not in html and 'gta6:infographic-revision' not in html, path
        return ("PUBLIC_GAME_PHOTO_SHA256_OK",actual)
    assert path in PILOT and path in reviewed and kinds==["original_illustration"], (path,"cover kind")
    card,digest=reviewed[path]
    assert card["id"]==PILOT[path] and actual==digest, (path,"reviewed renderer digest")
    alt=inf.LABEL+": "+card["headline"]+". Non screenshot di gameplay."
    parser=DiagramPage()
    parser.feed(html)
    expected={"gta6:cover-kind":"original_illustration","gta6:cover-sha256":digest,
              "gta6:infographic-id":card["id"],"gta6:infographic-revision":inf.revision(card),
              "og:image":cover,"twitter:image":cover,"og:image:alt":alt,"twitter:image:alt":alt}
    assert parser.canonical==[BASE+path] and parser.h1==1 and not parser.banner, (path,"canonical/H1")
    assert all(parser.meta.get(k)==[v] for k,v in expected.items()), (path,"reviewed diagram metadata")
    assert parser.covers==[{"after_h1":True,"images":[(cover,"1200","630",alt)],
                            "captions":[inf.LABEL+" · fonti nella guida"]}], (path,"shared cover")
    from PIL import Image
    with Image.open(BytesIO(data)) as opened:
        assert opened.format=="JPEG" and opened.size==(1200,630),path
        opened.verify()
    return ("PUBLIC_ORIGINAL_INFOGRAPHIC_SHA256_OK",actual)


def fetch(url,limit):
    req=Request(url,headers={"Cache-Control":"no-cache","User-Agent":"GTA6Italia-PublicQA/1.0"})
    with urlopen(req,timeout=10) as response:
        assert response.status==200 and response.geturl()==url
        data=response.read(limit+1)
        assert len(data)<=limit
        return data,response.headers.get_content_type()


def run(local=False):
    reviewed=reviewed_cards()
    for path in PATHS:
        cover=cover_for(path)
        for attempt in range(1 if local else 4):
            try:
                if local:
                    html=(Path("_site")/path/"index.html").read_text(encoding="utf-8")
                    data=(Path("_site")/cover.removeprefix(BASE)).read_bytes()
                    mime="image/jpeg"
                else:
                    raw,_=fetch(BASE+path,1500000)
                    html=raw.decode("utf-8")
                    data,mime=fetch(cover,1600000)
                marker,digest=verify(path,html,data,mime,reviewed)
                if local:
                    marker=marker.replace("PUBLIC_","BUILD_",1)
                print(marker,BASE+path,digest,flush=True)
                break
            except Exception:
                if local or attempt==3:raise
                time.sleep(4*(attempt+1))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--local",action="store_true")
    run(parser.parse_args().local)
