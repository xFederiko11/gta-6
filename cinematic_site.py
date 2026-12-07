"""Photo-led discovery for GTA VI Italia, using the owner's Rockstar originals.

Promotional media remains separate from the evidence used by tutorial steps.
Responsive copies are generated locally; the original archive never ships to Pages.
"""
from __future__ import annotations

from html import escape
from pathlib import Path
import hashlib
import json

VERSION = 'cinematic-v3-20261124'
ROOT = Path('site/assets/rockstar/gta-vi')
DEST = Path('site/assets/cinematic')
ARTICLE = 'articoli/gta-vi-leonida-sei-luoghi/'
BASE = 'https://xfederiko11.github.io/gta-6/'
ROWS = {Path(row['file']).name: row for row in json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))['assets']}
HERO = 'Port_Gellhorn_06.jpg'
# Curated environmental shots, deliberately avoiding the familiar protagonist portraits.
HERO_SLIDES = [
    ('Vice_City_08.jpg','Vice City · Il molo dopo il tramonto','65% 50%'),
    ('Vice_City_10.jpg','Vice City · La città sull’acqua','60% 50%'),
    ('Vice_City_11.jpg','Vice City · L’ultima luce del giorno','58% 45%'),
    ('Vice_City_15.jpg','Vice City · La marina','60% 50%'),
    ('Vice_City_17.jpg','Vice City · Strade e cielo della sera','60% 45%'),
    ('Vice_City_22.jpg','Vice City · Luci al distributore','55% 55%'),
    ('Vice_City_26.jpg','Vice City · Uno sguardo dall’alto','52% 50%'),
    ('Leonida_Keys_04.jpg','Leonida Keys · Sotto la superficie','55% 50%'),
    ('Leonida_Keys_05.jpg','Leonida Keys · Una giornata sull’acqua','62% 50%'),
    ('Leonida_Keys_06.jpg','Leonida Keys · Incontri fra le isole','65% 50%'),
    ('Leonida_Keys_07.jpg','Leonida Keys · Luce fra i fondali','58% 50%'),
    ('Grassrivers_04.jpg','Grassrivers · Acqua e strade sterrate','55% 50%'),
    ('Grassrivers_05.jpg','Grassrivers · Ai margini della città','60% 50%'),
    ('Grassrivers_08.jpg','Grassrivers · Un’altra vita, di notte','60% 55%'),
    ('Port_Gellhorn_04.jpg','Port Gellhorn · Insegne nella notte','65% 50%'),
    ('Port_Gellhorn_06.jpg','Port Gellhorn · Il cielo si accende','62% 45%'),
    ('Ambrosia_04.jpg','Ambrosia · L’orizzonte industriale','60% 45%'),
    ('Mount_Kalaga_National_Park_04.jpg','Mount Kalaga · La strada nella valle','60% 50%'),
    ('Mount_Kalaga_National_Park_05.jpg','Mount Kalaga · La vita nel bosco','65% 50%'),
    ('Mount_Kalaga_National_Park_06.jpg','Mount Kalaga · Il fiume, da vicino','53% 55%'),
    ('Vice_City_12.jpg','Vice City · Dalla raccolta ufficiale','58% 50%'),
    ('Vice_City_21.jpg','Vice City · Un’altra prospettiva','52% 50%'),
    ('Leonida_Keys_02.jpg','Leonida Keys · Dalla raccolta ufficiale','58% 50%'),
    ('Leonida_Keys_03.jpg','Leonida Keys · Un’altra prospettiva','62% 50%'),
    ('Grassrivers_01.jpg','Grassrivers · Dalla raccolta ufficiale','60% 50%'),
    ('Grassrivers_06.jpg','Grassrivers · Un’altra prospettiva','56% 50%'),
    ('Port_Gellhorn_02.jpg','Port Gellhorn · Dalla raccolta ufficiale','60% 50%'),
    ('Port_Gellhorn_05.jpg','Port Gellhorn · Un’altra prospettiva','58% 50%'),
    ('Ambrosia_02.jpg','Ambrosia · Dalla raccolta ufficiale','58% 50%'),
    ('Ambrosia_03.jpg','Ambrosia · Un’altra prospettiva','61% 50%'),
    ('Ambrosia_06.jpg','Ambrosia · Un altro scorcio','58% 50%'),
    ('Mount_Kalaga_National_Park_02.jpg','Mount Kalaga · Dalla raccolta ufficiale','58% 50%'),
]
GUIDES = {
    'registrare-auto-personale': 'Jason_and_Lucia_11.jpg',
    'veicoli-per-moses': 'Vice_City_24.jpg',
    'soldi-facili-capitolo-1': 'Jason_and_Lucia_15.jpg',
}
CATEGORY_IMAGES = {'soldi':'Jason_and_Lucia_15.jpg', 'auto':'Vice_City_24.jpg',
                   'garage':'Jason_and_Lucia_11.jpg', 'inizio':'Jason_and_Lucia_09.jpg'}
PLACES = [
    ('vice-city','Vice City','Vice_City_27.jpg','La città dopo il tramonto.','Grattacieli, quartieri e luci della sera: guarda da vicino il volto urbano di Leonida.'),
    ('leonida-keys','Leonida Keys','Leonida_Keys_01.jpg','L’orizzonte si apre.','Isole, ponti e acqua turchese. Un altro ritmo, a pochi scatti dalla città.'),
    ('grassrivers','Grassrivers','Grassrivers_03.jpg','Fuori dalle strade battute.','Acqua scura e vegetazione fitta: osserva i dettagli della raccolta fotografica ufficiale.'),
    ('port-gellhorn','Port Gellhorn','Port_Gellhorn_01.jpg','Un’insegna nella sera.','Lo Starlet Motel, le palme e una luce diversa: il viaggio fotografico continua.'),
    ('ambrosia','Ambrosia','Ambrosia_01.jpg','La strada prende vita.','Motociclette, insegne e sole basso. Esplora un altro paesaggio di GTA VI.'),
    ('mount-kalaga','Mount Kalaga','Mount_Kalaga_National_Park_03.jpg','Respira, poi riparti.','Alberi, erba alta e luce che filtra: l’ultima tappa del nostro itinerario per immagini.'),
]
COVERS = {
    'guide-e-tutorial/':'Jason_and_Lucia_17.jpg', 'trofei/':'Jason_and_Lucia_09.jpg',
    'soldi-facili/':'Jason_and_Lucia_15.jpg', 'auto-speciali/':'Vice_City_24.jpg',
    'salvare-auto/':'Jason_and_Lucia_11.jpg', 'veicoli/':'Vice_City_24.jpg',
    'hdr-oled/':'Vice_City_22.jpg', 'mappe-guide/':'Leonida_Keys_01.jpg',
    'collezionabili/percorsi/':'Mount_Kalaga_National_Park_03.jpg',
    'scoperte/':'Vice_City_06.jpg', 'trucchi/':'Jason_and_Lucia_04.jpg',
}
SELECTED = {HERO, 'Jason_and_Lucia_01.jpg','Jason_and_Lucia_16.jpg','Vice_City_06.jpg',
            'Vice_City_03.jpg', *GUIDES.values(), *CATEGORY_IMAGES.values(),
            *COVERS.values(), *(p[2] for p in PLACES), *(p[0] for p in HERO_SLIDES)}


def media_name(name, width):
    return ROWS[name]['sha256'][:20]+'-'+str(width)+'.webp'


def prepare():
    from PIL import Image
    DEST.mkdir(parents=True, exist_ok=True)
    generated = 0
    for name in sorted(SELECTED):
        for width in (960,1600):
            out = DEST/media_name(name,width)
            if out.is_file():
                continue
            with Image.open(ROOT/ROWS[name]['file']) as source:
                image=source.convert('RGB')
                image.thumbnail((width,width*9//16))
                image.save(out,'WEBP',quality=82,method=4)
            generated += 1
    print('CINEMATIC_MEDIA_READY',len(SELECTED),'selected originals',generated,'new responsive files')


def image(name, url, *, eager=False, css='', sizes='(max-width: 700px) 100vw, 50vw'):
    row=ROWS[name]
    small=url('assets/rockstar/gta-vi/'+row['preview'])
    medium=url('assets/cinematic/'+media_name(name,960))
    large=url('assets/cinematic/'+media_name(name,1600))
    alt='GTA VI: '+row['title'].title()+' — immagine ufficiale Rockstar Games'
    return (f'<img class="{css}" src="{medium}" srcset="{small} 480w, {medium} 960w, {large} 1600w" '
            f'sizes="{sizes}" width="1600" height="900" alt="{escape(alt,quote=True)}" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async"'+
            (' fetchpriority="high"' if eager else '')+' data-promotional-media="rockstar">')


def card_image(guide, url):
    if guide['id']=='jack-of-hearts-36-cards':
        # No static gameplay image has been cleared for this article.
        return ('<div class="ci-card-photo ci-card-route-cover" aria-label="Jack of Hearts: 36 carte in cinque regioni">'
                '<strong>36</strong><span>Jack of Hearts</span><small>5 regioni · guida con fonti</small></div>')
    name=GUIDES.get(guide['id'],CATEGORY_IMAGES.get(guide['category'],'Jason_and_Lucia_09.jpg'))
    return '<div class="ci-card-photo">'+image(name,url)+'<span>Immagine illustrativa · Rockstar Games</span></div>'


def slideshow_data(url):
    slides=[]
    for name,label,position in HERO_SLIDES:
        row=ROWS[name]
        slides.append({'name':name, 'label':label, 'position':position,
                       'src':url('assets/cinematic/'+media_name(name,1600)),
                       'srcset':', '.join(url('assets/cinematic/'+media_name(name,w))+' '+str(w)+'w' for w in (960,1600)),
                       'alt':label+' — immagine ufficiale Rockstar Games'})
    return json.dumps(slides,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')


# Existing responsive Rockstar original, not a purported gameplay screenshot.
MAGAZINE_HERO = 'Vice_City_27.jpg'
MAGAZINE_SOURCE = 'https://www.rockstargames.com/VI/media'

TASKS = (
    ('Guide','guide-e-tutorial/','M3 5.5C6 4 9 4.4 12 6v14c-3-1.6-6-2-9-.5z M21 5.5C18 4 15 4.4 12 6v14c3-1.6 6-2 9-.5z'),
    ('Garage','garage-gratuiti/','M3 10l9-6 9 6v10H3z M6 20v-7h12v7 M6 16h12'),
    ('Collezionabili','collezionabili/percorsi/','M12 3l2.4 5.8 6.3.6-4.8 4.1 1.5 6.2L12 16.4l-5.4 3.3 1.5-6.2-4.8-4.1 6.3-.6z'),
    ('Trofei','trofei/','M8 3h8v6a4 4 0 0 1-8 0z M8 5H4v2a4 4 0 0 0 4 4 M16 5h4v2a4 4 0 0 1-4 4 M12 13v5 M8 21h8 M9 18h6'),
)


def magazine_hero(url, first_guide):
    route_links = ''.join(
        '<a href="'+escape(url(path),quote=True)+'"><svg aria-hidden="true" focusable="false" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="'+icon+'"/></svg>'
        '<span>'+label+'</span><span class="mag-route-arrow" aria-hidden="true">↗</span></a>'
        for label,path,icon in TASKS)
    initial=(MAGAZINE_HERO, "Vice City dopo il tramonto", "58% 50%")
    # Alternate places; widening the list does not create eager DOM images.
    from itertools import zip_longest
    groups={}
    for scene in HERO_SLIDES[1:]:
        groups.setdefault(scene[0].rsplit('_',1)[0],[]).append(scene)
    rotate=list(groups.values())[1:]+list(groups.values())[:1]
    featured=[initial,*(scene for ring in zip_longest(*rotate) for scene in ring if scene)]
    assert len(featured)==len({scene[0] for scene in featured})==len(HERO_SLIDES)
    slides=json.dumps([{
        "src":url("assets/cinematic/"+media_name(name,960)),
        "srcset":", ".join((url("assets/rockstar/gta-vi/"+ROWS[name]["preview"])+" 480w",
                            url("assets/cinematic/"+media_name(name,960))+" 960w",
                            url("assets/cinematic/"+media_name(name,1600))+" 1600w")),
        "alt":label+" — immagine ufficiale Rockstar Games",
        "label":label,"position":position,
    } for name,label,position in featured],ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    return (
        '<section class="le-hero" data-le-hero data-magazine-hero aria-labelledby="mag-title">'
        '<div class="le-hero-media">'+image(MAGAZINE_HERO,url,eager=True,css='le-hero-image',
                                          sizes='max(100vw, 178svh)').replace('<img ', '<img data-le-hero-image ', 1)+'</div>'
        '<div class="le-hero-copy"><span class="le-eyebrow">LEONIDA / GUIDA INDIPENDENTE</span>'
        '<h1 id="mag-title">GTA VI Italia<span>Gioca a modo tuo.</span></h1>'
        '<p>La prossima partita inizia qui. Guide in italiano, mappe e trofei, spiegati passo per passo.</p>'
        '<div class="le-hero-actions"><a href="'+url('guide-e-tutorial/')+'">Esplora le guide</a>'
        '<a href="#ultimi-articoli">Leggi le novità <span aria-hidden="true">↓</span></a></div></div>'
        '<div class="le-hero-controls" aria-label="Comandi delle immagini di apertura">'
        '<div class="le-hero-credit"><span data-le-hero-label>'+escape(initial[1])+'</span>'
        '<a href="'+MAGAZINE_SOURCE+'" rel="noopener noreferrer">Immagine promozionale: © Rockstar Games / Take-Two Interactive</a></div>'
        '<div class="le-hero-buttons" data-le-hero-buttons hidden><button type="button" data-le-hero-prev aria-label="Scena precedente">←</button>'
        '<progress class="le-hero-progress" data-le-hero-progress value="1" max="'+str(len(featured))+'" aria-label="Scena corrente"></progress>'
        '<button type="button" data-le-hero-toggle aria-label="Metti in pausa la rotazione" aria-pressed="false">Pausa</button>'
        '<button type="button" data-le-hero-next aria-label="Scena successiva">→</button></div></div>'
        '<script type="application/json" data-le-scenes>'+slides+'</script></section>'
        + hub(url) +
        '<section class="mag-start ci-shell" aria-label="Vai dritto al punto">'
        '<p>VAI DRITTO AL PUNTO</p><nav class="mag-routes" aria-label="Scorciatoie per giocare">'
        +route_links+'</nav><div class="mag-first-guide">Una delle guide più utili: '
        '<a href="'+url(first_guide)+'">Come salvare un’auto in GTA 6</a></div></section>')


def hub(url):
    trophies=json.loads(Path("data/trofei.json").read_text(encoding="utf-8"))["trophies"]
    points=json.loads(Path("data/collectible_routes_v4.json").read_text(encoding="utf-8"))["points"]
    ids=json.dumps([row["number"] for row in trophies],separators=(",",":"))
    n=len(trophies)
    routes=(
        ("01", "Trofei", "Segna quelli ottenuti e trova quello che ti manca.", "trofei/", "pink"),
        ("02", "Roadmap Platino", "Segui un ordine di gioco e tieni d’occhio cosa puoi perdere.", "trofei/roadmap-platino/", "amber"),
        ("03", "Guide pratiche", "Garage, veicoli e missioni con passaggi numerati.", "guide-e-tutorial/", "cyan"),
        ("04", "Trucchi PS5", "Sequenze DualSense e avvisi prima di usarle.", "trucchi/", "pink"),
        ("05", "HDR OLED", "Impostazioni spiegate per il tuo schermo.", "hdr-oled/", "amber"),
        ("06", "Atlante collezionabili", f"{len(points)} checkpoint documentati, divisi per regione.", "collezionabili/percorsi/", "cyan"),
    )
    cards=[]
    for number,title,desc,path,accent in routes:
        progress=(f'<span class="le-bento-progress"><strong data-le-trophy-count>0 / {n}</strong> · in questo browser</span>'
                  f'<progress data-le-trophy-progress value="0" max="{n}" aria-label="Trofei ottenuti"></progress>') if number=="01" else ""
        cards.append(f'<a class="le-bento-card" data-accent="{accent}" href="{url(path)}">'
                     f'<span class="le-eyebrow">{number} / LEONIDA</span><strong>{title}</strong>'
                     f'<span>{desc}</span>{progress}<span class="le-bento-arrow" aria-hidden="true">↗</span></a>')
    return ('<section class="le-bento-section ci-shell" aria-labelledby="le-bento-title">'
            '<span class="le-eyebrow">INDICE RAPIDO</span><h2 id="le-bento-title">Scegli cosa fare</h2>'
            '<nav class="le-bento" aria-label="Sezioni principali">'+''.join(cards)+'</nav>'
            '<script type="application/json" data-le-trophy-ids>'+ids+'</script></section>')



def photo_gallery(url):
    initial=next(slide for slide in HERO_SLIDES if slide[0] == HERO)
    return (
        '<section class="mag-gallery ci-shell" aria-labelledby="mag-gallery-title"><div class="ci-heading">'
        '<div><span class="ci-eyebrow">DENTRO LEONIDA</span><h2 id="mag-gallery-title">L’album di Rockstar</h2></div>'
        '<a href="'+url('immagini-ufficiali/')+'">Sfoglia tutte le immagini ufficiali</a></div>'
        '<div class="focus-hero" data-hero-slideshow data-hero-manual data-hero-initial="'+HERO+'" '
        'role="group" aria-labelledby="mag-gallery-title" aria-roledescription="carosello fotografico">'+
        image(HERO,url,css='ci-hero-image',sizes='(max-width: 700px) 100vw, 80vw')
          .replace('data-promotional-media=', 'data-hero-active="true" data-promotional-media=')+
        '<script type="application/json" id="hero-slides">'+slideshow_data(url)+'</script>'+
        '<div class="ci-hero-shade"></div><div class="mag-gallery-caption ci-hero-bottom">'
        '<div class="ci-slideshow-caption"><span data-hero-caption>'+escape(initial[1])+'</span>'
        '<small>Immagini promozionali © Rockstar Games / Take-Two Interactive</small></div>'
        '<div class="ci-slide-controls" data-hero-controls hidden aria-label="Comandi della presentazione">'
        '<button type="button" data-hero-prev aria-label="Foto precedente">Indietro</button>'
        '<span class="ci-slide-count" data-hero-count aria-live="off">'+str(HERO_SLIDES.index(initial)+1)+' / '+str(len(HERO_SLIDES))+'</span>'
        '<button type="button" data-hero-next aria-label="Foto successiva">Avanti</button>'
        '<button type="button" data-hero-toggle aria-label="Avvia la presentazione" aria-pressed="true">Avvia</button>'
        '</div></div></div></section>')


def home(guides, url):
    by={g['id']:g for g in guides}
    first=by['registrare-auto-personale']['canonical_path']
    cash=by['soldi-facili-capitolo-1']['canonical_path']
    out = ('<div class="cinema-home" data-cinematic-home>'+magazine_hero(url,first)+
           '<section class="ci-section ci-shell" id="scegli"><div class="ci-heading">'
           '<div><span class="ci-eyebrow">SCEGLI LA TUA DIREZIONE</span><h2>Cosa vuoi fare in GTA VI?</h2></div>'
           '<p>Tre modi per iniziare la prossima partita.</p></div>'
           '<nav class="focus-choice-grid" aria-label="Scegli cosa cercare">')
    for tag,title,desc,path,name in [
        ('CON FONTI','Non perdere la tua auto','Come capire se puoi tenerla e dove parcheggiarla.', 'salvare-auto/','Vice_City_24.jpg'),
        ('VIDEO ORIGINALI','Segui un tutorial','Guarda i passaggi nel video originale del creator.', 'video-tutorial/','Jason_and_Lucia_09.jpg'),
        ('ESPLORARE','Scoperte community','Scopri cosa hanno trovato altri giocatori e quali prove ci sono.', 'scoperte/','Vice_City_06.jpg')]:
        out+=('<a class="focus-choice" href="'+url(path)+'"><div class="ci-choice-image">'+image(name,url)+
              '</div><div class="ci-choice-copy"><small>'+tag+'</small><strong>'+title+'</strong><span>'+desc+'</span></div></a>')
    out+=('</nav><p class="ci-credit">Immagini promozionali Rockstar Games, usate per illustrare i percorsi.</p></section>'
          '<section class="ci-feature ci-shell" aria-labelledby="ci-feature-title"><a class="ci-feature-art" href="'+url(ARTICLE)+'">'+
          image('Leonida_Keys_01.jpg',url)+'<span class="ci-photo-label">VIAGGIO FOTOGRAFICO · ROCKSTAR GAMES</span></a>'
          '<div class="ci-feature-copy"><span class="ci-eyebrow">DENTRO LEONIDA</span>'
          '<h2 id="ci-feature-title">VICE CITY È<br>SOLO L’INIZIO.</h2>'
          '<p>Dalle luci della città ai ponti delle Keys, fino alla vegetazione di Grassrivers. '
          'Sei luoghi, sei immagini ufficiali e un viaggio da guardare con calma.</p>'
          '<a class="ci-button" href="'+url(ARTICLE)+'">Leggi l’articolo</a></div></section>'
          '<section class="focus-content ci-section ci-shell" aria-labelledby="focus-guide-title">'
          '<div class="ci-heading"><div><span class="ci-eyebrow">METTITI IN MOTO</span>'
          '<h2 id="focus-guide-title">Il prossimo passo è qui.</h2></div><a class="ci-text-link" href="'+url('guide-e-tutorial/')+'">Tutte le guide</a></div>'
          '<ol class="focus-quick">')
    for label,title,desc,path,name in [
        ('AUTO & GARAGE','Come salvare le auto in GTA VI','Registrazione, garage e controllo del salvataggio: apri la guida passo passo.',first,'Jason_and_Lucia_11.jpg'),
        ('VEICOLI','Le 6 auto per Moses','Modelli da trovare, riferimenti ai luoghi e fonti gameplay.', 'guide-e-tutorial/veicoli-per-moses/','Vice_City_24.jpg'),
        ('SOLDI','Parti con il piede giusto.','Il Capitolo 1: percorsi e precauzioni prima di accumulare denaro.',cash,'Jason_and_Lucia_15.jpg')]:
        out+=('<li><a href="'+url(path)+'"><div class="ci-guide-image">'+image(name,url)+'</div>'
              '<div class="ci-guide-copy"><small>'+label+'</small><strong>'+title+'</strong><span>'+desc+'</span>'
              '<b>Apri la guida</b></div></a></li>')
    out+=('</ol><a class="ci-catalog-link" href="'+url('veicoli/')+'"><span>Cerchi un modello preciso?</span>'
          '<strong>Trova un veicolo per nome, zona o richiesta.</strong><b>Apri il catalogo veicoli</b></a></section>'
          '<section class="ci-explore" id="esplora"><div class="ci-shell"><div class="ci-heading">'
          '<div><span class="ci-eyebrow">CAMBIA PROSPETTIVA</span><h2>Un mondo da guardare.<br>E da scoprire.</h2></div>'
          '<p>Scegli un luogo e lasciati portare dalle immagini ufficiali.</p></div>'
          '<div class="ci-place-tabs" role="tablist" aria-label="Scegli un luogo" data-place-tabs>')
    for i,(slug,title,name,kicker,desc) in enumerate(PLACES):
        out+=(f'<button type="button" role="tab" id="place-tab-{slug}" aria-controls="place-{slug}" '
              f'aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}" data-place-tab="{slug}">{title}</button>')
    out+='</div><div class="ci-place-panels">'
    for i,(slug,title,name,kicker,desc) in enumerate(PLACES):
        out+=(f'<section class="ci-place-panel" id="place-{slug}" role="tabpanel" aria-labelledby="place-tab-{slug}" data-place-panel="{slug}">'+
              image(name,url,sizes='(max-width: 700px) 100vw, 85vw')+
              '<div class="ci-place-shade"></div><div class="ci-place-copy"><span>'+escape(kicker)+'</span><h3>'+title+'</h3>'
              '<p>'+escape(desc)+'</p><a class="ci-button ci-button-ghost" href="'+url(ARTICLE)+'#'+slug+'">Scopri '+title+'</a></div>'
              '<small class="ci-photo-label">Immagine ufficiale © Rockstar Games</small></section>')
    out+=('</div></div></section>'+photo_gallery(url)+'<section class="ci-follow ci-shell">'+image('Jason_and_Lucia_16.jpg',url)+
          '<div class="ci-follow-shade"></div><div class="focus-x"><span class="ci-eyebrow">IL VIAGGIO CONTINUA</span>'
          '<h2>Una scoperta tira l’altra.</h2><p>Nuove guide, percorsi da provare e dettagli da condividere. '
          'Ritroviamoci anche su X.</p><a class="ci-button" href="https://x.com/xFederiko11" target="_blank" rel="noopener noreferrer">'
          'Segui @xFederiko11</a></div><small class="ci-photo-label">Immagine promozionale © Rockstar Games</small></section>'
          '<section class="focus-news ci-source-note ci-shell"><strong>Fonti chiare, curiosità accesa.</strong>'
          '<p>Le guide riportano le proprie fonti; le segnalazioni community conservano il loro stato di verifica.</p>'
          '<a href="https://www.rockstargames.com/newswire" target="_blank" rel="noopener noreferrer">Newswire Rockstar</a>'
          '<a href="'+url('fonti/')+'">Il nostro metodo</a></section></div>')
    return out


def enhance(page, path):
    digest=hashlib.sha256(Path('site/assets/cinematic-v3.css').read_bytes()+Path('site/assets/cinematic-v3.js').read_bytes()).hexdigest()[:12]
    css=f'<meta name="cinematic-version" content="{VERSION}"><link rel="stylesheet" href="{BASE}assets/cinematic-v3.css?v={digest}">'
    page=page.replace('</head>',css+'</head>',1)
    if path == '':
        slide_version=hashlib.sha256(Path('site/assets/hero-slideshow.js').read_bytes()+Path('site/assets/hero-slideshow.css').read_bytes()).hexdigest()[:12]
        magazine=hashlib.sha256(Path('site/assets/home-magazine-v1.css').read_bytes()).hexdigest()[:12]
        page=page.replace('</head>',f'<link rel="stylesheet" href="{BASE}assets/hero-slideshow.css?v={slide_version}">'
                          f'<link rel="stylesheet" href="{BASE}assets/home-magazine-v1.css?v={magazine}"></head>',1)
        page=page.replace('</body>',f'<script src="{BASE}assets/cinematic-v3.js?v={digest}" defer></script>'
                          f'<script src="{BASE}assets/hero-slideshow.js?v={slide_version}" defer></script></body>',1)
    elif path in COVERS:
        cover=('<figure class="ci-section-cover">'+image(COVERS[path],lambda p:BASE+p,sizes='100vw')+
               '<figcaption>Immagine promozionale ufficiale © Rockstar Games</figcaption></figure>')
        # Visual introduction only; tutorial evidence and numbered steps remain intact.
        import re
        page,count=re.subn(r'(<nav class="breadcrumbs"[^>]*>.*?</nav>)',lambda m:m.group(0)+cover,page,count=1,flags=re.S)
        if not count:
            page=re.sub(r'(<main\b[^>]*>)',lambda m:m.group(0)+cover,page,count=1)
    return page
