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


def orientation(title, pin, district, hint, target, refs, scale, center):
    """Project only validated points, not fictional street geometry."""
    x0,y0=target
    cx,cy=center
    landmarks=[]
    for label,x,y,side in refs:
        px,py=round(cx+(x-x0)*scale),round(cy+(y-y0)*scale)
        anchor="end" if side=="left" else "start"
        lx=px-13 if side=="left" else px+13
        landmarks.append(f'<path d="M{cx} {cy}L{px} {py}" stroke="#a8bacd" stroke-width="2" stroke-dasharray="6 8"/>'
                         f'<rect x="{px-5}" y="{py-5}" width="10" height="10" fill="#a8bacd"/>'
                         f'<text x="{lx}" y="{py+7}" text-anchor="{anchor}">{e(label)}</text>')
    return (
        '<section class="vc-garage-map" id="mappa" aria-labelledby="extra-map-title">'
        '<h2 id="extra-map-title">Dove andare: '+e(title)+'</h2><p><strong>'+e(district)+'</strong>. '+e(hint)+'</p>'
        '<div class="vc-focused-map-view"><svg viewBox="0 0 640 290" role="img" aria-labelledby="extra-plot-title extra-plot-desc">'
        '<title id="extra-plot-title">'+e(title)+'</title><desc id="extra-plot-desc">'
        'Schema orientato a nord con il solo pin del garage e un riferimento vicino. '+e(hint)+'</desc>'
        '<rect width="640" height="290" rx="18" fill="#222b3c"/>'
        '<path d="M52 93V53M42 67l10-14 10 14" stroke="#fff" stroke-width="4" fill="none"/>'
        '<g fill="#fff" font-family="system-ui,sans-serif" font-size="24" font-weight="600">'
        '<text x="52" y="40" text-anchor="middle">N</text>'+''.join(landmarks)+
        f'<g data-map-pin="{e(pin)}" transform="translate({cx} {cy})">'
        '<path d="M0 0c-8-12-19-24-19-37a19 19 0 0 1 38 0C19-24 8-12 0 0Z" fill="#ff75bd" stroke="#181925" stroke-width="3"/>'
        '<circle cy="-36" r="6.5" fill="#181925"/></g>'
        f'<text x="{cx}" y="{cy+40}" text-anchor="middle">{e(title)}</text></g></svg></div>'
        '<p>'+link(OPEN_MAP+pin,"Apri il pin nella mappa interattiva ↗")+'</p><small>Schema di orientamento, non percorso stradale. '
        'Dati: '+link(DATA,"Open GTA 6 Map (CC BY 4.0)")+'. Il pin indica il garage, non l’ingresso esatto.</small></section>')


def _article(base, title, lead, facts_data, area, steps_data, sources, more, spoiler=""):
    from garage_guides_v1 import PATH, REGISTER, facts, internal, steps_with_sources, source_index
    credits=''.join('<li id="garage-source-'+str(n)+'">'+link(target,label)+'</li>'
                    for target,(n,label) in source_index(sources).items())
    return (
        '<article class="vc-article garage-guide" data-garage-guide><nav class="vc-crumb" aria-label="Percorso">'
        +internal(base,PATH+"#garage-extra","Garage EXTRA")+'</nav>'
        '<header class="vc-article-hero"><span class="vc-eyebrow">GTA VI · GARAGE EXTRA</span><h1>'+e(title)+'</h1>'
        '<p>'+e(lead)+'</p></header>'+facts(facts_data)+area+spoiler+steps_with_sources(steps_data,sources)+more+
        '<section class="vc-source" id="fonti"><h2>Fonti e verifica</h2><ol class="vc-source-list">'+credits+'</ol>'
        '<p>Gameplay originale presso gli autori, aperto solo su clic. Le illustrazioni e le mappe non provano lo sblocco.</p></section>'
        '<nav class="vc-related" aria-label="Guide correlate"><h2>Continua con</h2>'+
        internal(base,PATH+"#garage-extra","Tutti i Garage EXTRA")+
        internal(base,REGISTER,"Come conservare e registrare un’auto")+'</nav></article>')


def scuttle(base):
    from garage_guides_v1 import internal
    area=orientation("Scuttlebutt Drive", "garage-015", "Key Lento · Sunbelt",
        "Cerca il garage dietro il noleggio di canoe e kayak. Non andare qui per il primo ritiro: l’auto ti aspetta da Joey, più a sud-ovest.",
        (436.4375,693.625), (("Noleggio kayak",439.3,691.2,"right"),), 31, (250,185))
    sources=[("EtalonGame · pesca e cinque record di Cal",FISH),
             ("Leonida Motor Club · ritiro della Phoenix e indirizzo di Cal",PHOENIX),
             ("KeenGamer · sblocco e posizione",KEEN),("Open GTA 6 Map · posizioni, CC BY 4.0",DATA),
             ("MonkeyKingHero · ingresso da Joey (0:29)",MONKEY+"29s"),
             ("MonkeyKingHero · messaggio di Cal (2:28)",MONKEY+"148s"),
             ("CROWNED · scheda del posto auto (0:13)",CROWNED+"13s")]
    steps=(
        ("Batti i record di Cal con Jason","Dopo Feng Shui apri i messaggi di Cal. Nelle cinque prove cerca pesce pappagallo, spadefish, pesce gatto, permit e cobia. Per ciascuno, usa la zona e l’esca indicate nel messaggio e invia la foto solo dopo aver battuto il peso. La cobia finale è al largo di Ocean Beach: porta l’esca grande da acqua salata.","Cal accetta la cobia e compare l’obiettivo per parlare con Joey. La prima vittoria di pesca da sola non basta.",FISH),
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
    return _article(base,SCUTTLE_TITLE,"Il garage è gratuito, ma l’auto si ritira altrove. Vinci le sfide di Cal con Jason, passa da Joey e segui il messaggio che arriva dopo il ritiro.",
        (("Personaggio","Jason"),("Sblocco","Sfide di Cal, a partire dal Capitolo 1"),("Capienza","1 posto auto"),("Ricompensa","’77 Imponte Blazin’ Phoenix"),("Acquisto","Nessuno")),area,steps,sources,more)


def mcclane(base):
    from garage_guides_v1 import GARAGES
    area=orientation("McClane Garage", "garage-021", "Hamlet est · Palmetto Avenue",
        "Usa Big Shots come riferimento. Guardando l’ingresso del negozio dalla strada, prendi il vicolo sulla sinistra e cerca la serranda in fondo.",
        (438.71875,619.15625), (("Big Shots",439.8,618.3,"right"),), 51, (264,185))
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
    return _article(base,MCCLANE_TITLE,"Il percorso documentato passa dal gioco libero dopo il finale. Cerca il vicolo a sinistra di Big Shots, recupera il pickup con Jason e verifica che compaia anche il posto auto.",
        (("Personaggio consigliato","Jason"),("Quando","Dopo il Capitolo 5"),("Capienza documentata","1 posto auto"),("Ricompensa","’70 Vapid Ganado, se disponibile"),("Acquisto","Nessuno")),area,steps,sources,more,spoiler)


def pages(base):
    return [(SCUTTLE,SCUTTLE_TITLE,SCUTTLE_DESC,scuttle(base),"Article"),
            (MCCLANE,MCCLANE_TITLE,MCCLANE_DESC,mcclane(base),"Article")]
