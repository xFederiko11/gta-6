"""Source-backed optional story garages; location and ownership are separate."""
from html import escape

SCUTTLE = "articoli/scuttlebutt-drive-garage-extra/"
MCCLANE = "articoli/mcclane-garage-extra/"
PUBLISHED = "2026-12-06"
SCUTTLE_TITLE = "Scuttlebutt Drive in GTA 6: garage gratis e Blazin’ Phoenix"
MCCLANE_TITLE = "McClane Garage in GTA 6: dove recuperare la Ganado di Jason"
SCUTTLE_DESC = "Completa le sfide di Cal con Jason, ritira la Phoenix da Joey e segui il messaggio fino al garage gratuito di Key Lento."
MCCLANE_DESC = "Dopo il finale, torna a Hamlet con Jason. Trova la serranda accanto a Big Shots e controlla se il garage è diventato tuo."
ROUTES = (SCUTTLE, MCCLANE)
ARCHIVE = ((SCUTTLE, SCUTTLE_TITLE), (MCCLANE, MCCLANE_TITLE))
OPEN_MAP = "https://fbritoferreira.github.io/gta6/?id="
DATA = "https://github.com/fbritoferreira/gta6/blob/b57d65c20db2596eb33043724b7246745adc1aa3/public/data/locations.json"
FISH = "https://etalongame.com/en/gta-6-cal-fishing-challenges/"
FISH_FIRST = "https://www.powerpyx.com/gta-6-catch-a-bigger-fish-walkthrough/"
FISH_ALL = "https://gtavillage.com/gta-6/guides/9786-cals-five-fishing-challenges-blazin-phoenix"
FISH_VIDEO = "https://www.youtube.com/watch?v=uVTDfFXzUoI"
FISH_EARLY = "https://www.reddit.com/r/GTA6/comments/1y169al/comment/19sxlnuc1u3wj/"
FISH_ELSEWHERE = "https://www.reddit.com/r/GTA6unmoderated/comments/1y75112/stuck_on_cals_fishing_challenge/"
# Original chapter positions published by TroubleChute Basics. In-game weights below are not rounded kg.
FISH_RECORDS = (
    ("Stoplight Parrotfish", "Gambit Bay, a ovest di Key Lento", "2 lb", "piccola da mare", 10),
    ("Atlantic Spadefish", "Leonida Straits, vicino alla piattaforma al largo", "6 lb", "media da mare", 150),
    ("Channel Catfish", "Buckskin Swamp, dalla riva fangosa accanto al guado", "6 lb 2 oz", "media da acqua dolce", 218),
    ("Permit", "A est della punta sud di Catalan Key", "20 lb 2 oz", "grande da mare", 282),
    ("Cobia", "Al largo di Ocean Beach", "21 lb 1 oz", "grande da mare", 325),
)
PHOENIX = "https://leonidamotorclub.com/gta-6/cars/blazin-phoenix/"
KEEN = "https://www.keengamer.com/articles/guides/gta-6-all-garage-locations-and-prices/"
VICE = "https://www.vice.com/en/article/gta-6-jasons-vapid-ganado-after-chapter-1/"
HTR = "https://holdtoreset.com/how-to-get-jasons-70-ganado-and-brians-1922-pistol-in-gta-6/"
DEAL = "https://gta6-japan.com/en/guides/jasons-ganado-mcclane-garage-post-game/"
ENDINGS = "https://www.powerpyx.com/gta-6-all-endings-guide/"
CROWNED = "https://www.youtube.com/watch?v=4Sq6mZ-_zPI&t="
MONKEY = "https://www.youtube.com/watch?v=f7z7Vet_j3A&t="


def e(value):
    return escape(str(value), quote=True)


def link(url, label):
    return '<a href="'+e(url)+'" target="_blank" rel="noopener noreferrer">'+e(label)+'</a>'


def _article(base, route, title, lead, facts_data, steps_data, sources, more, spoiler="", *, step_links=None):
    from garage_guides_v1 import PATH, REGISTER, facts, internal, steps_with_sources, source_index
    credits=''.join('<li id="garage-source-'+str(n)+'">'+link(target,label)+'</li>'
                    for target,(n,label) in source_index(sources).items())
    map_step=3 if route==SCUTTLE else 2
    map_jump='<p class="vc-check"><a href="#mappa">Vai alla mappa del garage nel passaggio '+str(map_step)+' ↓</a></p>'
    article_class = "vc-article garage-guide" + (" scuttle-guide" if route == SCUTTLE else "")
    if route == SCUTTLE:
        map_jump = ('<nav class="cal-jumps" aria-label="Scorciatoie della guida">'
                    '<a href="#record-pesca-cal">I 5 record di pesca</a>'
                    '<a href="#mappa">Mappa del garage</a></nav>')
    return (
        '<article class="'+article_class+'" data-garage-guide><nav class="vc-crumb" aria-label="Percorso">'
        +internal(base,PATH+"#garage-extra","Garage EXTRA")+'</nav>'
        '<header class="vc-article-hero"><span class="vc-eyebrow">GTA VI · GARAGE EXTRA</span><h1>'+e(title)+'</h1>'
        '<p>'+e(lead)+'</p></header>'+facts(facts_data)+map_jump+spoiler+
        steps_with_sources(steps_data,sources,route=route,map_aliases={map_step:'extra-map-title'},step_links=step_links)+more+
        '<section class="vc-source" id="fonti"><h2>Fonti e verifica</h2><ol class="vc-source-list">'+credits+'</ol>'
        '<p>Gameplay originale presso gli autori, aperto solo su clic. Le illustrazioni e le mappe non provano lo sblocco.</p></section>'
        '<nav class="vc-related" aria-label="Guide correlate"><h2>Continua con</h2>'+
        internal(base,PATH+"#garage-extra","Tutti i Garage EXTRA")+
        internal(base,REGISTER,"Come conservare e registrare un’auto")+'</nav></article>')


def _fishing_records(sources):
    from garage_guides_v1 import citation, source_index

    index = source_index(sources)
    parts = ['<section id="record-pesca-cal" class="cal-records" aria-labelledby="titolo-record-pesca-cal">'
             '<h4 id="titolo-record-pesca-cal">I 5 record di Cal</h4>'
             '<p>Segui il segnalino viola della prova attiva. Il peso deve essere <strong>superiore</strong> al record, non uguale. '
             'Se giochi in kg, usa il valore indicato dal gioco.</p>'
             '<p><strong>Prima di rilasciare il pesce:</strong> scegli «Take Photo for Cal». Se manca il comando, '
             'controlla specie, peso e prova attiva. ' + citation(index, FISH_ALL) + '</p>'
             '<ol class="cal-record-list" role="list">']
    for number, (fish, area, weight, lure, seconds) in enumerate(FISH_RECORDS, 1):
        stamp = f"{seconds // 60}:{seconds % 60:02d}"
        parts.append(f'<li class="cal-record"><h5>{number}. {e(fish)}</h5>'
                     f'<p><strong>Dove:</strong> {e(area)}</p>'
                     f'<p><strong>Peso:</strong> oltre <strong>{e(weight)}</strong></p>'
                     f'<p><strong>Esca:</strong> {e(lure)}</p>' +
                     link(FISH_VIDEO + f"&t={seconds}s", f"Video {fish} ({stamp})") + '</li>')
    parts.append('</ol><details class="cal-help"><summary>Bloccato sull’esca della prova 2?</summary>'
                 '<p>Compra l’esca media da mare da Chuck’s Tackle &amp; Shot, a Key Lento, quando te la chiede Cal. '
                 'Poi avvisalo per ricevere il segnalino. Due giocatori hanno avuto problemi dopo un acquisto '
                 'anticipato o in un altro negozio. Non è confermato un rimedio. ' +
                 citation(index, FISH_EARLY) + ' ' + citation(index, FISH_ELSEWHERE) + '</p></details></section>')
    return ''.join(parts)


def scuttle(base):
    from garage_guides_v1 import internal
    sources=[("EtalonGame · pesca e cinque record di Cal",FISH),
             ("Leonida Motor Club · ritiro della Phoenix e indirizzo di Cal",PHOENIX),
             ("KeenGamer · sblocco e posizione",KEEN),("Open GTA 6 Map · posizioni, CC BY 4.0",DATA),
             ("MonkeyKingHero · ingresso da Joey (0:29)",MONKEY+"29s"),
             ("MonkeyKingHero · messaggio di Cal (2:28)",MONKEY+"148s"),
             ("CROWNED · scheda del posto auto (0:13)",CROWNED+"13s"),
             ("PowerPyx · prima cattura dopo Feng Shui",FISH_FIRST),
             ("GTAVillage · confronto dei cinque record e delle esche",FISH_ALL),
             ("TroubleChute Basics · capitoli delle cinque catture",FISH_VIDEO),
             ("Reddit · acquisto anticipato, segnalazione originale",FISH_EARLY),
             ("Reddit · acquisto in un altro negozio, segnalazione originale",FISH_ELSEWHERE)]
    steps=(
        ("Batti tutti e 5 i record di Cal","Dopo Feng Shui (Capitolo 1), apri il messaggio di Cal con Jason. Per le prove al largo, entra nella zona con la barca e cala l’ancora.","Manda a Cal la foto della cobia, l’ultima cattura. Quando compare l’obiettivo «Parla con Joey», passa al punto 2. Il primo record sblocca il trofeo, non il garage.",FISH_FIRST),
        ("Ritira l’auto da Joey, non al garage","Segui «Talk to Joey» fino a Coastal Auto Care, nel sud-ovest di Key Lento. Entra a piedi dalla porta piccola a destra della serranda verde. Parla con Joey, esci nel cortile e sali sulla Phoenix rossa con l’uccello dorato sul cofano.","Hai la Blazin’ Phoenix e puoi partire dal cortile.",PHOENIX),
        ("Apri il messaggio e raggiungi Scuttlebutt Drive","Dopo essere ripartito, apri la scheda che Cal ti manda e imposta il percorso. Ti porta al deposito dietro il noleggio di kayak su Sunbelt, non all’officina di Joey.","La scheda di Scuttlebutt mostra il posto auto e, se ci lasci la Phoenix, risulta occupato.",CROWNED+"13s"),
    )
    more=('<section class="vc-instructions"><h2>Riferimenti visivi</h2><ul><li>'+
          link(OPEN_MAP+"vehicle-mod-shop-006","Prima tappa: mappa di Coastal Auto Care")+' · '+
          link(MONKEY+"29s","Porta di Joey (0:29)")+'</li><li>'+
          link(MONKEY+"148s","Seconda tappa: messaggio con il garage (2:28)")+' · '+
          link(CROWNED+"13s","Verifica del posto nel gioco (0:13)")+'</li></ul><p>'+
          internal(base,"trofei/trofeo-20-esca-preparata/","La prima vittoria vale il trofeo Esca preparata")+
          ', non il garage. Scuttlebutt è un premio: non conta tra gli otto acquisti di Posto riservato.</p></section>')
    return _article(base,SCUTTLE,SCUTTLE_TITLE,"Il garage è gratuito, ma l’auto si ritira altrove. Batti tutti e 5 i record di Cal con Jason, ritira la Phoenix da Joey e apri il messaggio con l’indirizzo del garage.",
        (("Personaggio","Jason"),("Sblocco","Sfide di Cal, a partire dal Capitolo 1"),("Capienza","1 posto auto"),("Ricompensa","’77 Imponte Blazin’ Phoenix"),("Acquisto","Nessuno")),steps,sources,more,
        step_links={1: _fishing_records(sources)})


def mcclane(base):
    from garage_guides_v1 import GARAGES
    sources=[("VICE · posizione fotografata e recupero dopo il finale",VICE),
             ("Hold To Reset · vicolo, ritiro e garage di proprietà",HTR),
             ("KeenGamer · garage ricevuto al recupero del veicolo",KEEN),
             ("PowerPyx · descrizione dell’apertura anticipata",GARAGES),
             ("GTA6 Japan · percorso documentato e scelta finale",DEAL),
             ("PowerPyx · rami del finale e ritorno al gioco libero",ENDINGS),
             ("CROWNED · scheda del garage (13:52)",CROWNED+"832s"),
             ("Open GTA 6 Map · posizioni, CC BY 4.0",DATA)]
    steps=(
        ("Torna a Hamlet dopo i titoli di coda","Dopo il Capitolo 5 entra in modalità libera e passa a Jason. Non fare il viaggio apposta nel Capitolo 2: aprire una serranda prima del finale non dimostra che il garage sia tuo.","Puoi girare liberamente con Jason dopo il finale.",HTR),
        ("Cerca la serranda accanto a Big Shots","Vai a Hamlet est, su Palmetto Avenue. Dal lato dell’ingresso di Big Shots imbocca il vicolo sulla sinistra. Interagisci con la serranda in fondo, presso McClane Ventilation.","La serranda si apre e puoi controllare se c’è la Ganado.",VICE),
        ("Porta fuori la Ganado e verifica due cose","Se trovi il pickup, sali e guidalo fuori con Jason. Controlla la Ganado nell’app Scooter Bros e, separatamente, la scheda di McClane nel menu Garage. Non pagare una nuova registrazione se il pickup risulta già tuo.","L’auto risulta di proprietà e McClane compare come garage. Se manca uno dei due, non considerare confermato lo sblocco.",KEEN),
    )
    spoiler=('<details class="vc-source" id="scelta-finale"><summary>Spoiler Capitolo 5: se trovi il garage chiuso o vuoto</summary>'
        '<p>Il percorso documentato per la Ganado passa dal rifiuto dell’accordo di Méndez in Protective Custody. '
        'Non è chiaro se l’altra scelta impedisca anche di ottenere il posto auto o solo il pickup. '
        'Prima di ricaricare un salvataggio, finisci il capitolo e fai la verifica nel gioco libero.</p></details>')
    more=('<section class="vc-instructions"><h2>Prima di andarci</h2><p>Non acquistarlo nell’app: non è uno degli otto garage del trofeo. '
        'Il kit Retro Build è il bonus dell’Ultimate Edition e non va confuso con il pickup base o con il posto auto. '
        'Le fonti non documentano tutte le combinazioni di edizione e finale.</p><p>'+
        link(CROWNED+"832s","Guarda la scheda del posto nel video di CROWNED (13:52)")+' · '+
        link(VICE,"Vedi la mappa e le foto originali di VICE")+'</p></section>')
    return _article(base,MCCLANE,MCCLANE_TITLE,"Il percorso documentato passa dal gioco libero dopo il finale. Cerca il vicolo a sinistra di Big Shots, recupera il pickup con Jason e verifica che compaia anche il posto auto.",
        (("Personaggio consigliato","Jason"),("Quando","Dopo il Capitolo 5"),("Capienza documentata","1 posto auto"),("Ricompensa","’70 Vapid Ganado, se disponibile"),("Acquisto","Nessuno")),steps,sources,more,spoiler)


def pages(base):
    return [(SCUTTLE,SCUTTLE_TITLE,SCUTTLE_DESC,scuttle(base),"Article"),
            (MCCLANE,MCCLANE_TITLE,MCCLANE_DESC,mcclane(base),"Article")]
