"""Sourced location / screenshot coverage panels for the 12 GTA VI guides.

No invented map coordinates or rehosted video. Photo counts use the same
verified, locally optimized evidence logic as the existing screenshot hub.
"""
from __future__ import annotations

from html import escape
from urllib.parse import urlsplit
import re

from photo_request_hub_v1 import screenshot_count

BASE="https://xfederiko11.github.io/gta-6/"
HUB_PATH="mappe-guide/"
HOSTS={"www.gtabase.com","www.powerpyx.com","insider-gaming.com",
       "www.videogameschronicle.com"}
KINDS={"map-category","source-guide"}
PRECISION={"category","described","no-fixed-location"}


def e(value):
    return escape(str(value), quote=True)


def validate(guides, locations, meditations):
    # Reference-only command guides have no fixed place entries in the location atlas.
    guides=[g for g in guides if not g.get("commands")]
    ids={g["id"] for g in guides}
    if locations.get("schema")!="gta6-verified-location-references-v2":
        raise ValueError("Unsupported location reference schema")
    items=locations.get("guides",{})
    if ids!=set(items) or len(ids)!=12:
        raise ValueError("Location atlas must cover exactly all published guides")
    for ident,entries in items.items():
        if not isinstance(entries,list) or not 1<=len(entries)<=12:
            raise ValueError("Guide locations must have documented entries")
        for item in entries:
            if item.get("kind") not in KINDS or item.get("precision") not in PRECISION:
                raise ValueError("Unknown map reference kind or precision")
            for key in ("name","where","note"):
                content=item.get(key)
                if not isinstance(content,str) or len(content)<12 and key!="name" or len(content)>340:
                    raise ValueError("Invalid map reference description")
            target=urlsplit(item.get("url",""))
            if (target.scheme!="https" or target.hostname not in HOSTS
                or target.username or target.password or target.port not in (None,443)
                or target.fragment):
                raise ValueError("Map source must be a supported direct HTTPS URL")
            if item["kind"]=="map-category" and target.hostname!="www.gtabase.com":
                raise ValueError("Map category requires GTABase")
            if item["precision"]=="category" and item["kind"]!="map-category":
                raise ValueError("Category precision requires a map link")
    if meditations.get("total_locations")!=10 or len(meditations.get("spots",[]))!=10:
        raise ValueError("Ten meditation places required")
    return True


def entry_html(item):
    kind="Mappa filtrata esterna" if item["kind"]=="map-category" else "Fonte con descrizione del luogo"
    precision={"category":"Categoria, non un pin esatto",
               "described":"Orientamento testuale, non coordinate",
               "no-fixed-location":"Non è previsto un punto fisso"}[item["precision"]]
    return ('<li class="g-loc-item"><div class="g-loc-icon" aria-hidden="true">⌖</div>'
            '<div><strong>'+e(item["name"])+'</strong><p>'+e(item["where"])+'</p>'
            '<small>'+e(precision)+' · '+e(item["note"])+'</small>'
            + ('<button class="g-loc-map-find" type="button" data-vim-map-search="'+e(item["name"])+'">Cerca nome nella mappa ↗</button> '
               if item["precision"]!="no-fixed-location" else '')+
            '<a href="'+e(item["url"])+'" target="_blank" rel="noopener noreferrer">'
            +e(kind)+' ↗</a></div></li>')


def meditate_landmarks(meditations):
    rows=[]
    for n,spot in enumerate(meditations["spots"],1):
        label="⚠️ Capitolo 1" if spot.get("phase")=="chapter1" else (
            "🏁 Ultima tappa" if spot.get("phase")=="final" else
            "Jason + Lucia")
        rows.append(
            '<li><span class="g-loc-number">'+str(n).zfill(2)+'</span>'
            '<div><strong>'+e(spot["name"])+'</strong>'
            '<p>'+e(spot["region"])+' · '+e(spot["landmark"])+'</p>'
            '<small>'+e(label)+'</small></div></li>')
    return ('<div class="g-meditation-map"><h3>10 punti di orientamento per 18 sessioni</h3>'
            '<p>Landmark descritti nelle guide PowerPyx e Push Square: '
            'non sono pin geolocalizzati. Per spuntare le singole sessioni '
            '<a href="#meditazioni-checklist">usa la checklist dedicata ↓</a>.</p>'
            '<ol>'+''.join(rows)+'</ol></div>')


def render_guide(g, data, meditations):
    if g.get("commands"):
        return ""
    records=data["guides"].get(g["id"],[])
    if not records: raise ValueError("No map references for guide")
    inner=('<p>I collegamenti rimandano a <strong>mappe filtrate di terzi</strong> o '
           'a <strong>fonti descrittive</strong>. Non sono screenshot di gioco '
           'acquisiti dal nostro sito e non fingono di indicare coordinate precise.</p>'
           '<ul class="g-loc-list">'+''.join(entry_html(x) for x in records)+'</ul>')
    if g["id"]=="meditazione-capitolo-1":
        inner+=meditate_landmarks(meditations)
    if g.get("spoiler"):
        inner=('<details class="g-loc-spoiler"><summary>Apri luoghi e riferimenti '
               '(contiene spoiler)</summary>'+inner+'</details>')
    return ('<section class="g-location-panel" id="luoghi-mappe">'
            '<span class="v-kicker">⌖ LOCALIZZAZIONE E FONTI</span>'
            '<h2>Dove andare: luoghi e mappe</h2>'+inner+'</section>')


# Only already published, purpose-built orientation targets.
AREA_MAPS = (
    ("Thompson Court", "Ocean Beach", "garage-gratuiti/garage-storia/thompson-court/#thompson-court-map-title"),
    ("Port Gellhorn Station", "Kelly County", "garage-gratuiti/garage-storia/port-gellhorn/#port-gellhorn-orientation-title"),
    ("Garage NE 15th Street", "Stockyard", "garage-gratuiti/garage-storia/ne-15th-street/#ne-15th-street-orientation-title"),
    ("Pegassi Residences", "Tequesta Retreat", "garage-gratuiti/garage-storia/pegassi-residences/#pegassi-residences-orientation-title"),
    ("Domestic Timbers", "Balsero", "garage-gratuiti/domestic-timbers/#domestic-timbers-orientation-title"),
    ("Negozio Stock 305", "Stockyard", "articoli/stock-305-negozio-ultimate/#stock-305-orientation-title"),
)


def area_map_links():
    rows = ''.join(
        '<li><a href="'+e(BASE+target)+'">'+e(name)+'</a> · '+e(area)+'</li>'
        for name, area, target in AREA_MAPS
    )
    return ('<section class="g-map-card" aria-labelledby="mappe-della-zona">'
            '<h2 id="mappe-della-zona">Mappe della zona</h2>'
            '<p>Apri la guida direttamente sulla mappa. Vedrai un solo punto e i riferimenti per orientarti.</p>'
            '<ul class="g-loc-list">'+rows+'</ul></section>'
            '<section class="g-map-card" aria-labelledby="mappa-leonida-stampabile">'
            '<h2 id="mappa-leonida-stampabile">Mappa ufficiale di Leonida da stampare</h2>'
            '<p>La versione digitale è gratuita. Usala per orientarti tra le zone; '
            'per trovare un punto preciso, usa le mappe delle guide qui sopra.</p>'
            '<p>Su Rockstar, nel riquadro <strong>Leonida Map &amp; Cover Art Poster</strong>, '
            'seleziona <strong>View Options</strong> e poi <strong>Leonida Map - Printable</strong>.</p>'
            '<p><a href="https://www.rockstargames.com/VI/media">Apri la pagina Media di Rockstar →</a></p>'
            '</section>')


def render_hub(guides, data, media, extras, get_local, approved=(), *, directory_map=""):
    # The hub lists only guides with documented geographic references.
    guides=[g for g in guides if not g.get("commands")]
    cards=[]
    for g in sorted(guides,key=lambda x:(0 if x["id"]=="meditazione-capitolo-1" else 1,
          x["safe_title"].casefold())):
        local=screenshot_count(g,media,extras,get_local,approved)
        links=''.join(entry_html(x) for x in data["guides"][g["id"]])
        # A gameplay-step screenshot is not automatically a photo of a map pin.
        # No location-specific screenshot approvals have yet been verified.
        # Keep text references; never imply a phone screen identifies a location.
        evidence=[]
        snapshots=[]
        for key in evidence:
            item=media.get(key)
            if not item or item.get("kind")!="screenshot":
                continue
            local_url=get_local(key)
            if not isinstance(local_url,str) or not local_url.startswith(BASE+"assets/visual/"):
                continue
            snapshots.append(
                '<figure><a href="'+e(local_url)+'" target="_blank" rel="noopener noreferrer">'
                '<img src="'+e(local_url)+'" alt="'+e(item["alt"])+'" loading="lazy" '
                'decoding="async" width="960" height="540" data-map-guide-screenshot="'+e(key)+'"></a>'
                '<figcaption>'+e(item["caption"])+' '
                '<a href="'+e(item["source"])+'" target="_blank" rel="noopener noreferrer">'
                +e(item["credit"])+' · fonte ↗</a></figcaption></figure>'
            )
            if len(snapshots)>=2: break
        previews=('<div class="g-map-preview">'+''.join(snapshots)+'</div>' if snapshots else '')
        if g.get("spoiler") and snapshots:
            previews=('<details class="g-map-photo-details"><summary>Apri screenshot '
                      '(possibili spoiler)</summary>'+previews+'</details>')
        cards.append(
            '<article class="g-map-card" data-location-guide="'+e(g["id"])+'" '
            'data-screenshot-count="'+str(local)+'">'
            '<span class="v-kicker">'+e(g["tag"])+' · RIFERIMENTI GEOGRAFICI</span>'
            '<h2>'+e(g["safe_title"])+'</h2>'
            '<p>'+e(g.get("location","Segui i riferimenti documentati nella guida."))+'</p>'
            +previews+
            '<details><summary>Apri i luoghi documentati ('+
            str(len(data["guides"][g["id"]]))+')</summary><ul class="g-loc-list">'+links+'</ul></details>'
            '<a class="g-map-guide" href="'+BASE+e(g["canonical_path"])+'#luoghi-mappe">'
            'Apri la guida con i riferimenti →</a></article>')
    return (
        '<section class="g-map-hub"><header class="g-map-hero">'
        '<span class="eyebrow">⌖ GTA VI ITALIA · MAPPE E POSIZIONI PS5</span>'
        '<h1>Mappe GTA 6: luoghi e riferimenti documentati</h1>'
        '<p>Trova l’area giusta prima di seguire una procedura. '
        'Ogni riferimento distingue <strong>categorie sulla mappa</strong> e '
        '<strong>descrizioni delle fonti</strong>. Non inventiamo pin, spawn o schermate.</p>'
        '<p class="g-map-hub-caution"><strong>Importante:</strong> una mappa di '
        'categoria non significa che tutti i punti elencati abbiano pin precisi. '
        'Le immagini generiche non dimostrano una posizione esatta.</p>'
        '<nav class="g-map-links" aria-label="Guide e checklist">'
        '<a class="v-button" href="'+BASE+'screenshot-ps5/">Contribuisci con screenshot PS5 →</a>'
        '<a class="v-button secondary" href="'+BASE+'trofei/roadmap-platino/#guida-55-trofei">'
        'Roadmap di tutti i 55 trofei →</a><a class="v-button secondary" href="'+BASE+'collezionabili/percorsi/">Percorsi collezionabili per area →</a></nav>'
        '</header>'+area_map_links()+directory_map+
        '<div class="g-map-cards">'+''.join(cards)+'</div></section>'
    )
