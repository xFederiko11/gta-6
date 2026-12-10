"""GTA VI vehicles: source-checked location finder and individual articles.

Only externally documented zones, never invented pin coordinates, spawn
guarantees, car images, player earnings or duplicate SEO articles. A missing
position produces a clearly labeled noindex research card.
"""
from __future__ import annotations
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit
import json
import re
from garage_codes_v1 import CODES, code_field

PATH="veicoli/"
CATALOG=Path("data/vehicle_catalog_v1.json")
VERIFIED="Verificata"
STATUSES={VERIFIED,"In verifica","Community"}
KINDS={"Moses","Randy","Esplorazione"}
FIELDS={"name","slug","kind","category","area","where","visual","unlock","steps","check",
        "status","source_url","additional_source","spoiler","note"}
SOURCE_LABELS={"www.powerpyx.com":"PowerPyx","www.gtabase.com":"GTABase","gta6gps.com":"GTA6GPS","www.pushsquare.com":"Push Square","www.gtaboom.com":"GTA BOOM","solucemode.com":"Soluce Mode","gta6-japan.com":"GTA VI Cheats & Guides","getvicekeys.com":"Vice Keys","gta6.house":"GTA6.house","gtami.com":"GTAMI","www.gtabites.com":"GTA Bites"}
SOURCE_DOMAINS=set(SOURCE_LABELS)
BALLER_SLUG="gallivanter-baller-st-d"
BALLER_PHOTO_SOURCE="https://www.pushsquare.com/guides/gta-6-randys-wish-list-vehicle-locations#Gallivanter_Baller_STD_Locations"
BALLER_SECOND_SOURCE="https://www.pcgamer.com/games/grand-theft-auto/gta-6-gallivanter-baller-std-location/"

PENUMBRA_SLUG="maibatsu-penumbra-ff-verde"
PENUMBRA_RESTORE="https://www.gtaboom.com/how-to-get-paul-walkers-mitsubishi-eclipse-in-gta-6-36b8"
PENUMBRA_LA_PERLE="https://guided.news/en/guides/gta-6-paul-walker-fast-furious-car-location/"
PENUMBRA_RESTORE_VIDEO="https://www.youtube.com/watch?v=ZSr87yzdV8c&t=167s"
PENUMBRA_LA_PERLE_VIDEO="https://www.youtube.com/watch?v=e4q29_Qokk0&t=106s"

VANESSA_SLUG="pfister-vanessas-growler"
VANESSA_SCREENSHOT_SOURCE=(
    "https://alcasthq.com/gta-6-vanessas-growler/"
    "#:~:text=Auntie%E2%80%99s%20Place%20Garage%20Code%20and%20Location"
)


VANESSA_VIDEO_SOURCE="https://www.youtube.com/watch?v=4Sq6mZ-_zPI&t=628s"

def e(v):return escape(str(v),quote=True)
def href_safe(value):
    raw=str(value or "")
    p=urlsplit(raw)
    if (p.scheme!="https" or p.username or p.password or p.port not in (None,443)
            or p.hostname not in SOURCE_DOMAINS or p.fragment or not p.path.startswith("/")):
        raise ValueError("Source outside reviewed domains: "+raw)
    return raw

def load(path=CATALOG):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def validate(doc):
    if doc.get("schema")!="botx-vehicle-catalog-v1" or not isinstance(doc.get("items"),list):
        raise ValueError("Invalid vehicle catalog")
    if len(doc["items"])<20:
        raise ValueError("Missing source-confirmed model inventory")
    seen=set()
    for car in doc["items"]:
        if not FIELDS.issubset(car):
            raise ValueError("Missing fields in vehicle article")
        slug=car["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug) or slug in seen:
            raise ValueError("Unsafe or duplicated vehicle slug")
        seen.add(slug)
        if (car["status"] not in STATUSES or car["kind"] not in KINDS
                or not 5<=len(car["name"])<=65 or not 3<=len(car["where"])<=195):
            raise ValueError("Unreviewed vehicle classification")
        steps=car["steps"]
        if (not isinstance(steps,list) or not 3<=len(steps)<=6 or any(
                not isinstance(v,str) or not 19<=len(v)<=220 for v in steps)):
            raise ValueError("Every article needs individual, actionable steps")
        if not 12<=len(car["check"])<=250 or not 15<=len(car["note"])<=330:
            raise ValueError("Unclear player confirmation")
        href_safe(car["source_url"])
        href_safe(car["additional_source"])
        if car.get("map_url"):
            href_safe(car["map_url"])
            if urlsplit(car["map_url"]).hostname!="www.gtabase.com":
                raise ValueError("Map must use reviewed GTABase location reference")
        if car.get("video_url"):
            v=urlsplit(car["video_url"])
            seconds=v.query.removeprefix("v=UyxxY0A_kow&t=").removesuffix("s")
            if (v.scheme!="https" or v.hostname!="www.youtube.com"
                    or v.path!="/watch" or not v.query.startswith("v=UyxxY0A_kow&t=")
                    or not seconds.isdigit() or not 10<=int(seconds)<=900):
                raise ValueError("Unverified video embed or unsupported source")
        if car.get("reward") and (car["kind"]!="Moses" or car["status"]!=VERIFIED):
            raise ValueError("Payment cannot be claimed on unverified records")
        if car["status"]!="Verificata" and car.get("reward"):
            raise ValueError("No rewards for uncertain models")
    if any(car["name"] in str(doc.get("origin_lead",{}).get("status","")) for car in doc["items"]):
        raise ValueError("Unverified social post cannot claim vehicle identity")
    return doc

def index_body(doc,base):
    validate(doc)
    rows=doc["items"]
    verified=sum(x["status"]==VERIFIED for x in rows)
    cards=[]
    for car in rows:
        slug=car["slug"]
        target=base+PATH+slug+"/"
        terms=e(" ".join(str(car[k]) for k in ("name","area","kind","category")).casefold())
        cards.append(
            f'<article class="vc-card" data-vc-card data-vc-slug="{e(slug)}" '
            f'data-vc-owner="{e(car["kind"])}" data-vc-status="{e(car["status"])}" '
            f'data-vc-terms="{terms}">'
            f'<div class="vc-card-top"><span class="vc-tag">{e(car["kind"])} · '
            f'{e(car["category"])}</span><small class="vc-confidence">'
            f'{e(car["status"])}</small></div>'
            f'<h2><a href="{e(target)}">{e(car["name"])}</a></h2>'
            f'<p><strong>Zona:</strong> {e(car["area"])}</p>'
            f'<p class="vc-hint">{e(car["where"])}</p>'
            f'<div class="vc-card-end"><a class="vc-read" href="{e(target)}">'
            f'Dove e come trovarla →</a><button type="button" data-vc-found="{e(slug)}" '
            f'aria-pressed="false" aria-label="Segna {e(car["name"])} come trovata">'
            f'□ Da trovare</button></div></article>'
        )
    return "".join([
        '<section class="vc-hero"><span class="vc-eyebrow">GTA VI · ENCICLOPEDIA VEICOLI</span>',
        '<h1>Trova un veicolo in GTA VI</h1>',
        '<p>Cerca il modello, leggi il punto di ricerca e segui i passaggi per ottenerlo. ',
        'Ogni auto ha una scheda separata con fonte, prerequisiti e risultato da verificare. ',
        'Le posizioni riportate sono <strong>zone documentate, non spawn garantiti</strong>.</p>',
        f'<div class="vc-summary"><strong>{len(rows)} schede</strong>'
        f'<span>{verified} verificate · {len(rows)-verified} da approfondire</span></div>',
        '</section><section class="vc-index" data-vc-finder aria-label="Catalogo veicoli">',
        '<div class="vc-toolbar">',
        '<label for="vc-search">Cerca modello o zona<input id="vc-search" type="search" ',
        'data-vc-search placeholder="Es. Futo, Hellion, Vice Beach" autocomplete="off"></label>',
        '<label for="vc-owner">Tipo<select id="vc-owner" data-vc-filter-owner>',
        '<option value="Tutti">Tutti</option><option value="Moses">Moses</option>',
        '<option value="Randy">Randy</option><option value="Esplorazione">Esplorazione</option></select></label>',
        '<label for="vc-confidence">Verifica<select id="vc-confidence" data-vc-filter-status>',
        '<option value="Tutte">Tutte</option><option value="Verificata">Verificata</option>',
        '<option value="In verifica">In verifica</option>',
        '<option value="Community">Community</option></select></label>',
        '<label class="vc-todo" for="vc-todo"><input id="vc-todo" data-vc-todo type="checkbox">',
        'Nascondi già trovate</label></div>',
        f'<p class="vc-count" role="status" data-vc-count aria-live="polite">'
        f'{len(rows)} veicoli nella raccolta</p><div class="vc-grid">',
        "".join(cards),
        '</div><p class="vc-empty" data-vc-empty hidden>Nessuna scheda con questi filtri.</p>',
        '<div class="vc-more"><button type="button" data-vc-more hidden>'
        'Mostra altri veicoli</button></div>',
        '</section><section class="vc-method"><h2>Come funzionano i dati</h2>',
        '<p><strong>Verificata</strong>: modello documentato e istruzioni basate su walkthrough ',
        'o mappe di riferimento; non assicura che lo spawn sia sempre disponibile. ',
        '<strong>In verifica</strong>: modello indicato nella lista ma senza posizione ',
        'specifica confermata. <strong>Community</strong>: fonti discordanti, non ',
        'utilizzare come requisito del trofeo senza controllare nel gioco.</p>',
        '<p><strong>Conservare un veicolo:</strong> prenderlo o consegnarlo non equivale ',
        f'a registrarlo come personale. Consulta la <a href="{e(base+"salvare-auto/")}">'
        'guida sulla registrazione</a> ',
        f'e <a href="{e(base+"guide-e-tutorial/scansionare-veicoli/")}">'
        'controlla i tracker con WAiNK</a> prima di partire.</p>',
        '<p class="vc-lead">Segnalazione X da verificare: ',
        f'<a href="{e(doc["origin_lead"]["url"])}" target="_blank" rel="noopener noreferrer">'
        'post di @murciaconlimon ↗</a>. Il suo contenuto non è ancora leggibile da ',
        'fonti verificabili: non attribuiamo a quel post auto di altre raccolte.</p>',
        '<p class="vc-privacy">La checklist “Trovata” resta soltanto in questo browser; ',
        'non viene inviata a X, GitHub o a un server.</p></section>'
    ])

def social_text(car,base):
    if car["status"]!=VERIFIED or car["kind"]=="Esplorazione":return None
    path=base+PATH+car["slug"]+"/"
    desc=("Vicino a "+car["area"] if car["area"]!="Da verificare" else "Cerca gli indizi nel gioco")
    text="🚘 GTA VI | "+car["name"]+"\n"+desc+".\nPassaggi, requisiti e fonti in italiano:\n"+path+"\n#GTAVI"
    # URLs will count differently on X; stay well below 280 chars.
    if len(text)>250:raise ValueError("Long social draft")
    return text

def article_body(car,base,all_cars):
    validate({"schema":"botx-vehicle-catalog-v1","items":all_cars,
              "origin_lead":{"status":""}})
    title=car["name"]
    slug=car["slug"]
    intro=("Nel punto indicato cerca il modello, verifica tracker e requisiti con WAiNK. "
           "Una consegna a Moses o Randy non implica che il veicolo diventi di tua proprietà.")
    if car["kind"]=="Esplorazione":
        intro="Cerca questa variante nel mondo libero e confronta il riferimento visivo con la fonte. La posizione è documentata da guide esterne, non verificata da noi direttamente nel gioco."
    vanessa=slug==VANESSA_SLUG
    from open_gta_guide_map import render as render_open_gta_map
    from step_guide_maps_v1 import render_for
    native_map=render_open_gta_map() if vanessa else ""

    original=SOURCE_LABELS[urlsplit(car["source_url"]).hostname]
    second=SOURCE_LABELS[urlsplit(car["additional_source"]).hostname]
    source_rows=[(car["source_url"],"Fonte della procedura: "+original),
                 (car["additional_source"],"Verifica o mappa: "+second)]
    map_url=car.get("map_url")
    if map_url:
        source_rows.append((map_url,"Riferimento mappa: GTABase"))
    if slug==BALLER_SLUG:
        source_rows.extend([
            (BALLER_PHOTO_SOURCE,"Push Square: mappa e foto di gioco della fila di SUV a Southside"),
            (BALLER_SECOND_SOURCE,"PC Gamer: dove cercare la Baller ST-D a Southside"),
        ])
    dolphin_drive = slug == "invetero-spiderweb-coquette"
    party_watch_video = "https://www.youtube.com/watch?v=cPIYgQblfag"
    party_magazine_map = "https://fbritoferreira.github.io/gta6/?id=magazine-025"
    if dolphin_drive:
        source_rows.extend([
            (party_watch_video, "Postmode: gameplay della casa e raccolta dell’Alcázar"),
            (party_magazine_map, "Open GTA 6 Map: Pêche 2 nella camera al piano di sopra"),
        ])
    if vanessa:
        source_rows.extend([
            (VANESSA_SCREENSHOT_SOURCE,"AlcastHQ: schermata dell’ingresso e del tastierino"),
            (VANESSA_VIDEO_SOURCE,"CROWNED: ingresso del garage, dal minuto 10:28"),
            ("https://leonidamotorclub.com/gta-6/map/del-rio-boulevard-garage/",
             "Leonida Motor Club: strada, varco e tenda rossa (gameplay)"),
        ])
    if slug==PENUMBRA_SLUG:
        source_rows.extend([
            (PENUMBRA_RESTORE,"GTA BOOM: schermata del ripristino a Vice Vinyl"),
            (PENUMBRA_LA_PERLE,"Guided.news: schermata del preventivo a La Perle"),
            (PENUMBRA_RESTORE_VIDEO,"GTA BOOM: video originale, 2:47"),
            (PENUMBRA_LA_PERLE_VIDEO,"Jay Dunna: video originale, 1:46"),
        ])
    source_list={}
    for url,label in source_rows:
        if url not in source_list:
            source_list[url]=(len(source_list)+1,label)

    def cite(url,label=""):
        number,source_label=source_list[url]
        title=(label+"; " if label else "")+f"Fonte {number}: {source_label}"
        return (f'<a href="#fonte-veicolo-{number}" aria-label="{e(title)}">'
                f'{e(label+" " if label else "")}[{number}]</a>')

    registration=""
    if slug==PENUMBRA_SLUG:
        registration=(
            '<h3>Prima registrazione gratis da Moses</h3>'
            '<p>Se non hai ancora usato la sua offerta, puoi registrarla gratis, '
            'ma la missione richiede di riverniciare l’auto. Per rimettere la livrea verde, '
            'passa da Vice Vinyl a Stockyard e cerca <strong>Ripristina verniciatura</strong>. '
            'Nella prova costava <strong>185 GTA$</strong>, riparazioni escluse. '
            'Se la voce non compare, il ripristino non è garantito. '
            +cite(PENUMBRA_RESTORE,"Vedi la schermata del ripristino")+' · '
            +cite(PENUMBRA_RESTORE_VIDEO,"Video, 2:47")+'</p>'
            '<h3>Registrazione diretta a La Perle</h3>'
            '<p>Dal Capitolo 3, con un posto libero, cerca <strong>Registra</strong> al '
            'Pay ’n’ Spray di La Perle. Nel menu della prova l’auto è ancora verde e '
            'il prezzo indicato è <strong>6.750 GTA$</strong>. Controlla il tuo preventivo '
            'prima di pagare e non confondere la livrea con la targa: il menu avverte '
            'che registrando l’auto si sostituisce la targa HAD YOU. '
            +cite(PENUMBRA_LA_PERLE,"Vedi la schermata del preventivo")+' · '
            +cite(PENUMBRA_LA_PERLE_VIDEO,"Video, 1:46")+'</p>'
            '<p><strong>Prima di uscire:</strong> cerca la Penumbra tra i veicoli '
            'registrati. Salire a bordo o parcheggiarla non basta.</p>'
        )

    def step_content(n,step):
        if not (vanessa and n==4):
            map_card=render_for(PATH+slug+"/",n,step)
            visual_reference = (
                '<p class="vc-map">' + cite(BALLER_PHOTO_SOURCE, "Vedi mappa e foto di gioco della fila di SUV") + '</p>'
                if slug==BALLER_SLUG and n==2 else ""
            )
            if dolphin_drive and n == 3:
                visual_reference = (
                    '<p><strong>Già che sei al piano di sopra:</strong> prima di scendere '
                    'al garage, entra nella prima camera a sinistra. Cerca l’orologio '
                    '<strong>Novak Laurent Alcázar</strong> e la rivista <strong>Pêche 2</strong>. '
                    'Vanno raccolti separatamente. '
                    + cite(party_watch_video, "Video della casa") + ' · '
                    + cite(party_magazine_map, "Mappa della rivista") + '</p>'
                )
            paragraph = f'<p>{e(step)}</p>'
            if visual_reference:
                paragraph = f'<div>{paragraph}{visual_reference}</div>'
            return (f'<li data-vehicle-step="{n}"><span aria-hidden="true">{n:02d}</span>'
                    f'{paragraph}{map_card}</li>')
        step="Metti il waypoint su Twa Ponya Tattoo, sul lato ovest di Del Rio Boulevard. Attraversa il viale verso est ed entra nel varco tra i negozi, prima di Aline’s. Nel cortile cerca la tenda rossa di Auntie’s Place: la serranda grigia è sulla destra. Sul tastierino sotto il fiocco rosa inserisci 92665."
        note=(cite(VANESSA_SCREENSHOT_SOURCE,"Schermata della serranda e del tastierino")+' · '+
              cite(VANESSA_VIDEO_SOURCE,"Video dell’ingresso, 10:28"))
        return (f'<li data-vehicle-step="{n}" id="passo-garage-del-rio"><span aria-hidden="true">{n:02d}</span>'
                f'<div><p>{e(step)}</p><p>{note}</p></div>{native_map}</li>')


    steps="".join(step_content(n,step) for n,step in enumerate(car["steps"],1))
    sources="".join(
        f'<li id="fonte-veicolo-{number}"><a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(label)} ↗</a></li>'
        for url,(number,label) in source_list.items()
    )
    related=[x for x in all_cars if x["slug"]!=slug and x["kind"]==car["kind"]][:4]
    related_html="".join(
        f'<a href="{e(base+PATH+x["slug"]+"/")}">{e(x["name"])} →</a>'
        for x in related
    )
    reward=(
        f'<div><dt>Pagamento base</dt><dd>{e(car["reward"])} '
        '(bonus condizioni variabile)</dd></div>'
        if car.get("reward") else ""
    )
    warning=("Regalo finale di Moses: contiene uno spoiler."
             if car.get("spoiler") else
             "La zona di ricerca può cambiare con il progresso di storia e i controlli delle missioni.")
    video=(
        '<div class="vc-video">'
        '<button type="button" data-vc-load-video '
        'data-vc-start-seconds="'+e(car["video_url"].split("&t=")[-1].removesuffix("s"))+'" '
        'aria-label="Carica video IGN del veicolo '+e(title)+'">'
        '▶ Guarda il modello nel gameplay dal '+e(car["video_stamp"])+'</button>'
        '<div class="vc-video-slot" data-vc-video-slot></div>'
        '<p><a href="'+e(car["video_url"])+'" target="_blank" '
        'rel="noopener noreferrer">Fonte video IGN su YouTube ↗</a> · '
        'Player ufficiale incorporato su richiesta, nessuno screenshot copiato.</p>'
        '</div>'
        if car.get("video_url") else ""
    )
    draft=social_text(car,base)
    share=(
        '<section class="vc-social" aria-labelledby="vc-social-title">'
        '<h2 id="vc-social-title">Post originale per X (bozza)</h2>'
        '<p>Da pubblicare soltanto con una foto pertinente utilizzabile '
        'e dopo controllo editoriale. Nessun invio automatico da questa pagina.</p>'
        f'<blockquote>{e(draft).replace(chr(10),"<span class=vc-line-break></span>")}</blockquote>'
        f'<a href="https://x.com/intent/tweet?text={quote(draft,safe="")}" target="_blank" '
        'rel="noopener noreferrer">Apri la bozza su X ↗</a></section>'
        if draft else (
        '<p class="vc-social-pending">Post X non disponibile: '+(
            'fotografia pertinente con diritti di riutilizzo da documentare.'
            if car["kind"]=="Esplorazione" else 'dati da verificare prima della promozione.')+'</p>')
    )
    parts=[
        f'<nav class="vc-crumb" aria-label="Percorso"><a href="{e(base+PATH)}">'
        f'Tutti i veicoli</a><span aria-hidden="true"> › </span>{e(title)}</nav>',
        f'<article class="vc-article" data-vc-detail="{e(slug)}">',
        f'<section class="vc-article-hero"><span class="vc-eyebrow">'
        f'{e(car["kind"])} · {e(car["category"])}</span>',
        f'<h1>{e(title)}: dove trovarla in GTA VI</h1>',
        f'<p>{e(intro)}</p><span class="vc-confidence">Stato: '
        f'{e(car["status"])}</span></section>',
        '<section class="vc-facts" aria-label="Risposta immediata">',
        '<h2>Dove, quando, cosa ottenere</h2><dl>',
        f'<div><dt>Zona</dt><dd>{e(car["area"])}</dd></div>',
        f'<div><dt>Dove cercare</dt><dd>{e(car["where"])}'
        + (' ' + cite(car["source_url"], "Fonte per Casanova") if slug==BALLER_SLUG else '')
        + '</dd></div>',
        f'<div><dt>Quando</dt><dd>{e(car["unlock"])}</dd></div>',
        f'<div><dt>Cosa cercare</dt><dd>{e(car["visual"])} {cite(BALLER_PHOTO_SOURCE if slug==BALLER_SLUG else car["source_url"])}</dd></div>',
        reward,
        '</dl>',
        code_field(CODES[slug],"Codice garage") if slug in CODES else "",
        ('<p class="vc-map"><a href="#mappa-garage-del-rio">Vedi il cortile sulla mappa ↓</a></p>' if native_map else
         f'<p class="vc-map">{cite(map_url,"Riferimento mappa GTABase")}</p>' if map_url else ''),
        '<p class="vc-safety"><strong>Attenzione:</strong> ',
        e(warning if car["kind"]!="Esplorazione" else "Posizione documentata, non spawn garantito. Controlla disponibilità e requisiti nel gioco."),'</p></section>',
        '<section class="vc-instructions" id="procedura">',
        f'<h2>Come ottenerla: {len(car["steps"])} passaggi</h2><ol>',
        steps,'</ol><p class="vc-check"><strong>✓ Controllo finale:</strong> ',
        e(car["check"]),'</p></section>',
        '<section class="vc-context"><h2>Come conservarla</h2>',
        (f'<p>{e(car.get("tracker") or "Scansiona con WAiNK prima di tentare il furto.")}</p>'
         if not vanessa or car.get("tracker") else ""),
        '<p>',e(car["note"]),'</p>',
        registration,
        '<p>Vuoi tenerla invece di consegnarla? Verifica prima ',
        f'<a href="{e(base+"salvare-auto/")}">come registrare un’auto personale</a>. ',
        'Controlla tracker, garage e limiti nel gioco: non tutte le auto ',
        'si possono registrare nello stesso momento della storia.</p></section>',
        '<section class="vc-source" id="fonti-veicolo"><h2>Fonti e posizione sulla mappa</h2>',
        '<ol>',sources,'</ol>',
        '<p>La fonte descrive un luogo: non tutte le schede corrispondono a un segnaposto preciso.</p>',
        video,'</section>',share,
        '<nav class="vc-related" aria-label="Altri veicoli da cercare">',
        '<h2>Altre schede</h2>',related_html,'</nav></article>'
    ]
    return "".join(parts)

def pages(doc,base):
    validate(doc)
    for car in doc["items"]:
        yield car,PATH+car["slug"]+"/",article_body(car,base,doc["items"])
