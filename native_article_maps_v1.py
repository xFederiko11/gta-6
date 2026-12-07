"""Reviewed native map data/markup. Geometry for the diagram is not geography."""
from functools import lru_cache
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import json
import re

DATA = Path("data/article_maps.json")
ASSETS = Path("data/article_map_assets_v1.json")
MEDIA = Path("site/assets/rockstar/gta-vi")
VENDOR = "assets/vendor/leaflet-1.9.4/"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*", re.ASCII)
ROUTE = re.compile(r"(?:[a-z0-9-]+/)+", re.ASCII)
PREVIEW = re.compile(r"previews/[0-9a-f]{20}-480[.]webp", re.ASCII)
WEBP = re.compile(r"assets/maps/[a-z0-9-]+[.]webp", re.ASCII)
DIGEST = re.compile(r"[0-9a-f]{64}", re.ASCII)
PRECISION = {"region":"Macro-area", "area":"Area indicativa", "exact":"Punto documentato"}
CARD_SOURCE = "https://www.rockstargames.com/VI/media/screenshots"
LICENSES={"CC0-1.0","CC-BY-4.0","CC-BY-SA-4.0","GTA6Italia-owner-authorized"}


def read(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"{path}: duplicate key {key}")
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def e(value):
    return escape(str(value), quote=True)


def slug(value):
    return isinstance(value, str) and 1 <= len(value) <= 100 and SLUG.fullmatch(value)


def text(value, limit=280):
    return isinstance(value, str) and 0 < len(value.strip()) <= limit and not any(ord(c)<32 for c in value)


def safe_https(value, hosts=None):
    if not isinstance(value, str) or not text(value, 350) or "\\" in value:
        return False
    u = urlsplit(value)
    try:
        return (u.scheme == "https" and bool(u.hostname) and not u.username and not u.password
                and u.port in (None, 443) and (hosts is None or u.hostname in hosts))
    except ValueError:
        return False


def related(value):
    if not isinstance(value, str) or len(value)>180:
        return False
    u = urlsplit(value)
    return (not u.scheme and not u.netloc and not u.query and ROUTE.fullmatch(u.path)
            and (not u.fragment or slug(u.fragment)))


def coordinate(p, w, h):
    return (isinstance(p, list) and len(p)==2 and all(type(n) is int for n in p)
            and 0 <= p[0] <= w and 0 <= p[1] <= h)


def polygon(shape, w, h):
    return (isinstance(shape, list) and 3<=len(shape)<=32 and all(coordinate(p,w,h) for p in shape)
            and len({tuple(p) for p in shape})==len(shape)
            and abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(shape,shape[1:]+shape[:1])))>=400)


def check_webp(item, site, budget):
    require(isinstance(item["path"],str) and WEBP.fullmatch(item["path"]), "Only reviewed local map WebP")
    require(isinstance(item["sha256"],str) and DIGEST.fullmatch(item["sha256"]), "Missing map asset digest")
    path=site/item["path"]
    require(path.is_file() and path.resolve().is_relative_to((site/"assets/maps").resolve()),"Missing/nonlocal map asset")
    require(12 <= path.stat().st_size <= budget, "Map raster exceeds budget")
    data=path.read_bytes()
    require(data[:4]==b"RIFF" and data[8:12]==b"WEBP" and sha256(data).hexdigest()==item["sha256"],"Map asset bytes do not match review")


def licensed_backdrops(registry, site=Path("site")):
    require(registry.get("schema")=="gta6-native-map-assets-v1","Unreviewed map asset registry")
    require(isinstance(registry.get("approved"),list),"Missing approved map assets")
    assets={}
    for item in registry["approved"]:
        core={"id","path","sha256","license","source_url","rights_url","credit","exact_places","area_shapes"}
        require(set(item) in (core,core|{"frame","preview","changes"},core|{"frame","preview","changes","landmarks"}), "Invalid map asset fields")
        key=item["id"]
        require(slug(key) and key not in assets,"Duplicate map asset")
        require(isinstance(item["license"],str) and item["license"] in LICENSES and text(item["credit"],140)
                and safe_https(item["source_url"]) and safe_https(item["rights_url"]), "Map asset needs actual license/proof and attribution")
        check_webp(item,site,1_500_000)
        if "frame" in item:
            require(coordinate(item["frame"],4096,4096) and min(item["frame"])>=200, "Broken cartographic frame")
            require(isinstance(item["preview"],dict) and set(item["preview"])=={"path","sha256"}
                    and text(item["changes"],200), "Missing map preview or attribution")
            require(item["preview"]["path"]!=item["path"], "Preview must be separately budgeted")
            check_webp(item["preview"],site,75_000)
            landmarks=item.get("landmarks",[])
            require(isinstance(landmarks,list) and len(landmarks)<=8, "Invalid map landmarks")
            for ref in landmarks:
                require(isinstance(ref,dict) and set(ref)=={"name","coords","evidence_url"}
                        and text(ref["name"],60) and coordinate(ref["coords"],*item["frame"])
                        and safe_https(ref["evidence_url"]), "Landmark requires reviewed coordinate and source")
        require(isinstance(item["exact_places"],dict),"Exact places must have separate reviewed evidence")
        for place, proof in item["exact_places"].items():
            require(slug(place) and isinstance(proof,dict) and set(proof)=={"coords","evidence_url"}
                    and safe_https(proof["evidence_url"]),"Exact point not properly reviewed")
        require(isinstance(item["area_shapes"],dict),"Raster areas must have separate reviewed evidence")
        for place, proof in item["area_shapes"].items():
            require(slug(place) and isinstance(proof,dict) and set(proof)=={"shape","evidence_url"}
                    and safe_https(proof["evidence_url"]),"Raster area not properly reviewed")
        assets[key]=item
    return assets


def validate(document, articles, manifest, external, allowed_external, asset_registry, *, media=MEDIA, site=Path("site")):
    require(set(document)=={"schema","schematic","maps"} and document["schema"]=="gta6-native-article-maps-v1","Invalid native map schema")
    schema=document["schematic"]
    require(set(schema)=={"width","height","basis","slots"} and text(schema["basis"]), "Missing schematic disclosure")
    require((schema["width"],schema["height"])==(1000,620), "Diagram visual frame must remain 1000 × 620")
    w,h=schema["width"],schema["height"]
    slots=schema["slots"]
    require(isinstance(slots,dict) and 0<len(slots)<=24,"Missing schematic layout slots")
    for key,item in slots.items():
        require(slug(key) and set(item)=={"label","shape"} and coordinate(item["label"],w,h)
                and polygon(item["shape"],w,h),"Invalid schematic polygon or label slot")
    image_rows=manifest["assets"]
    by_photo={Path(x["file"]).name:x for x in image_rows}
    require(len(by_photo)==len(image_rows),"Ambiguous map photographs")
    by_article={a["id"]:a for a in articles}
    by_ref={ref["id"]:ref for ref in external["items"]}
    require(len(by_ref)==len(external["items"]), "Ambiguous external map reference")
    assets=licensed_backdrops(asset_registry,site)
    require(isinstance(document["maps"],list) and document["maps"],"Missing map records")
    routes,maps={},set()
    for row in document["maps"]:
        require(set(row)=={"map_id","article_id","route","title","source_url","source_label","center","zoom","backdrop_id","places"},"Unexpected map fields")
        ident, route=row["map_id"],row["route"]
        require(slug(ident) and ident not in maps and isinstance(route,str) and ROUTE.fullmatch(route)
                and route not in routes,"Duplicate or invalid map route/id")
        maps.add(ident)
        require(text(row["title"],120) and text(row["source_label"],140) and
                safe_https(row["source_url"],{"www.rockstargames.com","gtamap.io","leonidamotorclub.com"}), "Missing reviewed source")
        entry=None
        if row["article_id"] is not None:
            require(slug(row["article_id"]),"Invalid article ID")
            entry=by_article.get(row["article_id"])
            require(entry and entry["path"]==route,"Map must match an existing editorial article and route")
        else:
            require(not route.startswith("articoli/"),"Article registration requires its stable ID")
        sections={part["id"]:part for part in entry["sections"]} if entry else {}
        backdrop_id=row["backdrop_id"]
        require(backdrop_id is None or (slug(backdrop_id) and backdrop_id in assets),"Map backdrop still needs review")
        backdrop=assets.get(backdrop_id)
        fw,fh=backdrop.get("frame",(w,h)) if backdrop else (w,h)
        require(coordinate(row["center"],fw,fh) and type(row["zoom"]) is int and -2<=row["zoom"]<=2, "Invalid map camera")
        require(isinstance(row["places"],list) and 1<=len(row["places"])<=24,"Invalid place list")
        places=[]
        place_ids=set()
        section_ids=set()
        for place in row["places"]:
            expected={"id","name","region","precision","summary","section_id","image_ref","related_guide_url","external_ref_id"}
            precision=place.get("precision")
            require(precision in PRECISION,"Unsupported map precision")
            require(set(place)==expected | ({"coords"} if precision=="exact" else {"schematic_slot"}), "Approximate places cannot contain point coordinates")
            key=place["id"]
            require(slug(key) and key not in place_ids,"Duplicate place")
            place_ids.add(key)
            require(all(text(place[k],n) for k,n in (("name",100),("region",100),("summary",260))),"Incomplete place description")
            section_id=place["section_id"]
            if entry:
                require(slug(section_id) and section_id in sections and section_id not in section_ids,
                        "Map place must resolve its article section once")
                section_ids.add(section_id)
            else:
                require(section_id is None,"Section links only allowed against source-backed article anchors")
            image=place["image_ref"]
            photo=None
            if image is not None:
                photo=by_photo.get(image) if isinstance(image,str) else None
                require(photo and photo["credit"]=="Rockstar Games" and PREVIEW.fullmatch(photo["preview"])
                        and (media/photo["preview"]).is_file(), "Unknown or unauthorized map photo")
                if entry:
                    require(sections[section_id]["image"]==image,"Map photo must match the reviewed section")
            guide=place["related_guide_url"]
            require(guide is None or related(guide),"Unsafe related guide URL")
            ref_id=place["external_ref_id"]
            ref=by_ref.get(ref_id) if slug(ref_id) else None
            if ref_id is not None:
                require(ref and ref["url"]==allowed_external.get(ref_id)
                        and ref["in_game_coordinate_verified"] is False
                        and safe_https(ref["url"],{"gtamap.io"}),"External map must use the verified link registry")
            diagram=None
            if precision=="exact":
                proof=backdrop["exact_places"].get(key) if backdrop else None
                require(proof and coordinate(place["coords"],fw,fh) and place["coords"]==proof["coords"],
                        "Exact marker requires a matching, separately reviewed backdrop and coordinate proof")
                geometry={"coords":place["coords"]}
            else:
                require(slug(place["schematic_slot"]) and place["schematic_slot"] in slots,"Missing reviewed schematic slot")
                diagram={"shape":slots[place["schematic_slot"]]["shape"],"label":slots[place["schematic_slot"]]["label"]}
                if backdrop:
                    area=backdrop["area_shapes"].get(key)
                    require(area and polygon(area["shape"],fw,fh),"Schematic area cannot be overlaid on geographical raster")
                    geometry={"shape":area["shape"]}
                else:
                    geometry=diagram
            places.append(dict(place,geometry=geometry,diagram=diagram,photo=photo,external=ref))
        routes[route]=dict(row,places=places,schematic=schema,backdrop=backdrop,frame=(fw,fh))
    return routes


@lru_cache(maxsize=1)
def registry():
    from interactive_article_maps_v1 import EXTERNAL_ALLOWED
    return validate(read(DATA),read(Path("data/articles.json"))["articles"],read(MEDIA/"manifest.json"),
                    read(Path("data/map_external_permalinks_v1.json")),EXTERNAL_ALLOWED,read(ASSETS))


def shortcut(row, section_id):
    place=next((x for x in row["places"] if x["section_id"]==section_id),None)
    if not place:
        return ""
    mid=e(row["map_id"])
    key=e(place["id"])
    return (f'<p class="vnm-inline"><a href="#{mid}-card-{key}" data-map-target="{mid}" '
            f'data-map-focus="{key}">Mostra {e(place["name"])} sulla mappa ↑</a></p>')


def _svg(row):
    # Organic shapes and horizon grid are original explanatory diagram elements;
    # neither the outlines nor their layout are a traced map or navigation data.
    labels=[]; shapes=[]
    for p in row["places"]:
        g=p["diagram"]
        if not g:
            # Without JS/raster we never display an exact point on a schematic.
            continue
        coords=" ".join(f"{x},{y}" for x,y in g["shape"])
        x,y=g["label"]
        shapes.append(f'<polygon class="vnm-zone" data-vim-native-preview-place data-place-id="{e(p["id"])}" points="{coords}"/>')
        # A long zone name wraps to two short, centered labels at mobile scale.
        name=p["name"]
        words=name.rsplit(" ",1)
        if len(name)>18 and len(words)>1:
            labels.append(f'<text x="{x}" y="{y-11}" text-anchor="middle" class="vnm-schematic-label">'
                          f'<tspan x="{x}" dy="0">{e(words[0])}</tspan><tspan x="{x}" dy="28">{e(words[1])}</tspan></text>')
        else:
            labels.append(f'<text x="{x}" y="{y}" text-anchor="middle" class="vnm-schematic-label">{e(name)}</text>')
    grid=" ".join([f"M{x} 0v620" for x in range(50,1000,50)]+[f"M0 {y}h1000" for y in range(50,620,50)])
    # Illustrative seams communicate orientation without geographic boundaries.
    return ('<svg class="vnm-schematic" data-vim-native-schematic role="img" '
            'aria-label="Schema orientativo di Leonida, non in scala" viewBox="0 0 1000 620" width="1000" height="620">'
            '<rect class="vnm-land" width="1000" height="620"/>'
            f'<path class="vnm-grid" d="{grid}"/>'
            '<path class="vnm-seam" d="M56 415 149 395 259 411 314 471M612 114 695 137 771 191M878 477 973 536"/>'
            + "".join(shapes) +"".join(labels)+
            '<text x="34" y="46" class="vnm-schematic-label vnm-schematic-kicker">LEONIDA / ATLANTE</text></svg>')


def geographic_preview(row,url):
    asset=row["backdrop"]
    w,h=row["frame"]
    marks=[]
    size=round(w/35)
    for p in row["places"]:
        g=p["geometry"]
        if points:=g.get("shape"):
            x=round((min(q[0] for q in points)+max(q[0] for q in points))/2)
            y=round((min(q[1] for q in points)+max(q[1] for q in points))/2)
            marks.append(f'<text data-vim-native-preview-place data-place-id="{e(p["id"])}" '
                         f'x="{x}" y="{y}" text-anchor="middle" style="font-size:{size}px">{e(p["name"])}</text>')
        elif pnt:=g.get("coords"):
            x,y=pnt
            marks.append(f'<path class="vnm-route-pin" data-vim-native-preview-place data-place-id="{e(p["id"])}" '
                         f'transform="translate({x} {y}) scale({w/260:.3f})" '
                         'd="M0 0C-2 -3 -12 -12 -12 -19a12 12 0 1 1 24 0C12 -12 2 -3 0 0Z"/>')
    for i,point in enumerate(asset.get("landmarks",[])):
        x,y=point["coords"]
        anchor="middle" if i%2 else "end"
        x=x if i%2 else x-size//3
        marks.append(f'<text class="vnm-static-landmark" x="{x}" y="{y-size//2}" text-anchor="{anchor}" '
                     f'style="font-size:{size*.88:.1f}px">{e(point["name"])}</text>')
    return (f'<img class="vnm-geography-preview" data-vim-native-preview-img src="{e(url(asset["preview"]["path"]))}" '
            f'width="{w}" height="{h}" alt="Carta stradale locale, con i riferimenti descritti nel testo" loading="lazy" decoding="async">'
            f'<svg class="vnm-schematic vnm-geographic-zones" data-vim-native-schematic aria-hidden="true" '
            f'viewBox="0 0 {w} {h}">{"".join(marks)}</svg>')


def render(row,url):
    mid=e(row["map_id"])
    head=f'{mid}-titolo'
    source=e(row["source_url"])
    shape=row["schematic"]
    w,h=row["frame"]
    geographic=bool(row["backdrop"] and "frame" in row["backdrop"])
    guide=geographic and all(p["precision"]=="exact" for p in row["places"])
    payload=dict(width=w,height=h,center=row["center"],zoom=row["zoom"],backdrop=None,
                 places=[dict({k:p[k] for k in ("id","name","region","precision","summary")},**p["geometry"])
                         for p in row["places"]])
    if row["backdrop"]:
        asset=row["backdrop"]
        payload["backdrop"]={"src":url(asset["path"]),"bounds":[0,0,w,h],"sourceLabel":asset["credit"]}
        if geographic:
            payload["backdrop"]["overview"]=url(asset["preview"]["path"])
        if guide:
            payload["landmarks"]=[{k:p[k] for k in ("name","coords")} for p in asset.get("landmarks",[])]
    raw=json.dumps(payload,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    cards=[];refs={}
    for p in row["places"]:
        key=e(p["id"]); current=f"{mid}-card-{key}"
        photo=p["photo"]
        thumb=""
        if photo:
            ratio=round(480*photo["height"]/photo["width"])
            thumb=(f'<img class="vnm-photo" src="{e(url("assets/rockstar/gta-vi/"+photo["preview"]))}" '
                   f'width="480" height="{ratio}" alt="" loading="lazy" decoding="async" data-promotional-media="rockstar">')
        card_links=[]
        if guide and row["map_id"]=="mappa-garage-del-rio":
            card_links.append('<a href="#passo-garage-del-rio">Vai al passaggio 4</a>')
        if p["section_id"]:
            card_links.append(f'<a href="#{e(p["section_id"])}">Leggi la tappa</a>')
        if p["related_guide_url"]:
            card_links.append(f'<a href="{e(url(p["related_guide_url"]))}">Guida correlata</a>')
        if ref:=p["external"]:
            refs[ref["id"]]=ref
        cards.append(f'<li class="vnm-card" data-vim-native-card id="{current}" data-place-id="{key}">'
                     f'{thumb}<div class="vnm-card-body"><h3><a href="#{current}" data-map-target="{mid}" '
                     f'data-map-focus="{key}">{e(p["name"])}</a></h3>'
                     f'<span class="vnm-precision" data-precision="{p["precision"]}">{PRECISION[p["precision"]]}</span>'
                     f'<p>{e(p["summary"])}</p>'
                     + ('<p class="vnm-links">'+' · '.join(card_links)+'</p>' if card_links else "")
                     +'</div></li>')
    external=('<details class="vnm-external"><summary>Apri mappe esterne verificate</summary><ul>'
              +''.join(f'<li><a href="{e(r["url"])}" target="_blank" rel="noopener noreferrer">{e(r["label"])} ↗</a>'
                       '<small>GTA Map · mappa community, non verifica del punto in gioco.</small></li>' for r in refs.values())
              +'</ul></details>') if refs else ""
    attribution=""
    if asset:=row["backdrop"]:
        attribution=(f' Base cartografica: <a href="{e(asset["source_url"])}" target="_blank" rel="noopener noreferrer">'
                     f'{e(asset["credit"])}</a> · <a href="{e(asset["rights_url"])}" target="_blank" rel="noopener noreferrer">'
                     f'{e(asset["license"])}</a>.')
    if geographic:
        attribution+=' '+e(row["backdrop"]["changes"])
    intro=("Carta di Leonida: ingrandisci strade e coste o scegli una tappa. I nomi servono a orientarsi."
           if geographic else shape["basis"])
    if guide:
        intro="Il segnaposto indica il cortile, non il tastierino. Usa i nomi dei negozi per riconoscere il varco."
    fallback=("La carta e l’elenco restano consultabili anche senza JavaScript." if geographic else
              "Puoi consultare lo schema e aprire i luoghi anche senza JavaScript.")
    search=('<div class="vnm-search" hidden data-vim-native-search><label>Cerca una tappa'
            '<input type="search" autocomplete="off" placeholder="Es. Vice City"></label>'
            '<span data-vim-native-results aria-live="polite"></span></div>') if geographic and not guide else ""
    service_links=('<p class="vnm-map-links"><span>Altre mappe complete:</span> '
                   '<a href="https://www.gtabase.com/gta-6/map/" target="_blank" rel="noopener noreferrer">GTABase ↗</a> · '
                   '<a href="https://www.ign.com/maps/gta-6/leonida" target="_blank" rel="noopener noreferrer">IGN ↗</a> · '
                   '<a href="https://map.stateofleonida.net/en/" target="_blank" rel="noopener noreferrer">State of Leonida ↗</a></p>') if geographic and not guide else ""
    variant=' data-vim-native-geographic' if geographic else ''
    if guide:
        variant+=' data-vim-native-guide'
    credit='Carta GTA VI Italia' if geographic else 'Schema originale GTA VI Italia'
    column='<div class="vnm-map-column">' if geographic else ''
    toolbar=('<div class="vnm-controls" data-vim-native-controls hidden aria-label="Comandi mappa">'
             '<button type="button" data-vim-native-zoom-in aria-label="Ingrandisci">+</button>'
             '<button type="button" data-vim-native-zoom-out aria-label="Riduci">−</button>'
             '<button type="button" data-vim-native-reset>Vista d’insieme</button>'
             '<button type="button" data-vim-native-touch aria-pressed="false">Gesti</button></div>')
    return (f'<section class="vnm-root" data-vim-native="{mid}"{variant} id="{mid}" aria-labelledby="{head}" '
            f'data-vim-leaflet-js="{e(url(VENDOR+"leaflet.js"))}" data-vim-leaflet-css="{e(url(VENDOR+"leaflet.css"))}">'
            '<header class="vnm-head"><span class="v-kicker">ATLANTE / LEONIDA</span>'
            f'<h2 id="{head}">{e(row["title"])}</h2><p>{e(intro)}</p></header>'
            +search+'<div class="vnm-split">'+column+'<div class="vnm-stage" data-vim-native-stage>'
            +(geographic_preview(row,url) if geographic else _svg(row))+
            '<div class="vnm-map" data-vim-native-canvas role="region" aria-label="Mappa interattiva locale" hidden></div>'
            +('</div>'+toolbar+'</div>' if geographic else toolbar+'</div>')+
            '<ul class="vnm-list" data-vim-native-list aria-label="Luoghi citati">'+''.join(cards)+'</ul></div>'
            '<p class="vnm-status" data-vim-native-status role="status" aria-live="polite"></p>'
            f'<p class="vnm-fallback-note" data-vim-native-fallback>{fallback}</p>'
            +external+service_links+f'<p class="vnm-credit">{credit} · <a href="{source}" target="_blank" rel="noopener noreferrer">'
            f'{e(row["source_label"])}</a>.'+('' if guide else ' Foto promozionali: © Rockstar Games.')+attribution+
            ' <a href="https://www.rockstargames.com/VI/media" target="_blank" rel="noopener noreferrer">Raccolta e mappa ufficiale Rockstar ↗</a></p>'
            f'<script type="application/json" data-vim-native-data>{raw}</script></section>')


def asset_tags(url):
    css,js="native-leonida-map-v1.css","native-leonida-map-v1.js"
    version=sha256(b"".join((Path("site/assets")/x).read_bytes() for x in (css,js))).hexdigest()[:12]
    return (f'<link rel="stylesheet" href="{e(url("assets/"+css))}?v={version}">',
            f'<script src="{e(url("assets/"+js))}?v={version}" defer></script>')


def verify_output(root=Path("_site")):
    for route,row in registry().items():
        page=root/route/"index.html"
        require(page.is_file(),f"Native map points to unpublished route: {route}")
        html=page.read_text(encoding="utf-8")
        require(html.count('data-vim-native="'+row["map_id"]+'"')==1,f"Missing or duplicate native map: {route}")
        if route=="veicoli/pfister-vanessas-growler/":
            require('id="passo-garage-del-rio"' in html,"Missing Del Rio guide step")
        for p in row["places"]:
            if guide:=p["related_guide_url"]:
                u=urlsplit(guide)
                dest=root/u.path/"index.html"
                require(dest.is_file(),f"Missing mapped-guide link: {guide}")
                if u.fragment:
                    require(f'id="{u.fragment}"' in dest.read_text(encoding="utf-8"),
                            f"Missing mapped-guide anchor: {guide}")
