"""One index for all evidenced GTA VI story-mode garage paths."""
from html import escape

PATH = "articoli/tutti-i-garage-gta-6/"
TITLE = "Tutti i garage di GTA 6: acquisti, missioni e garage nascosti"
DESCRIPTION = "Dove trovare i garage di GTA VI, come sbloccarli, quanti posti hanno e quali servono per Posto riservato."
PUBLISHED = "2026-12-06"
APP = "https://leonidamotorclub.com/gta-6/cars/how-to-get-more-garages/"
POWER = "https://www.powerpyx.com/gta-6-all-garage-locations/"
VIDEO = "https://www.youtube.com/watch?v=4Sq6mZ-_zPI"
MAP = "https://fbritoferreira.github.io/gta6/?id=garage-"
MAP_DATA = "https://github.com/fbritoferreira/gta6/blob/b57d65c20db2596eb33043724b7246745adc1aa3/public/data/locations.json"
VINTAGE = "https://www.rockstargames.com/VI/add-ons/vintage-vice-city"
ULTIMATE = "https://www.rockstargames.com/VI/editions/ultimate-edition"
PLUS = "https://www.rockstargames.com/VI/gta-plus"
DEL_RIO_GUIDE = "veicoli/pfister-vanessas-growler/"
SOUTHSIDE_GUIDE = "garage-gratuiti/southside-storage/"
DEL_RIO_SOURCE = "https://rarethief.com/gta-vi-vanessas-pink-growler-and-laptop-password-guide/"
SOUTHSIDE_SOURCE = "https://rarethief.com/gta-vi-1010-murals-and-free-grotti-cheetah-guide/"

# Slug, named pin suffix, label, base price, BuckMe Gold price, visual context, original video second.
BUY = (
    ("mitchel-auto-center","002","Mitchel Auto Center",5000,4000,"A est di Port Gellhorn, lungo la Historic Route 628.",60),
    ("persistence-road","005","Persistence Road Garage",9500,7600,"A Belville, nella parte occidentale della cittadina.",93),
    ("7th-avenue","003","7th Avenue Garage",15000,12000,"A Salton, a est dell’aeroporto internazionale di Vice City.",115),
    ("store-n-bolt","009","Store n’ Bolt",21000,16800,"Ad Ambrosia nord: a ovest della centrale di polizia e a nord-ovest di Wyatt Motors. Se manca dopo Daily Driver, ricontrolla dopo Dubious Provenance nel Capitolo 3.",671),
    ("wyatt-motors","006","Wyatt Motors",27000,21600,"Ad Ambrosia, lungo la Route 35, accanto al Pay ’n’ Spray.",139),
    ("vela-rota-drive","004","Vela Rota Drive Garage",30000,24000,"A Capri, in Mariana County.",164),
    ("bonita-court","007","Bonita Court Garage",42500,34000,"A Bay Harbor su Washington Island, a nord di Washington Beach.",189),
    ("atlantic-court","008","Atlantic Court Garage",50000,40000,"A Ocean Beach, a sud dello Y Hotel.",211),
)

# Slug, pin, display name, slots, how to unlock, local guide, source fallback.
STORY = (
    ("port-gellhorn","010","Port Gellhorn Station",1,"Capitolo 2: completa Daily Driver per Moses. Il garage è a nord della stazione.","garage-gratuiti/garage-storia/port-gellhorn/",VIDEO+"&t=37s"),
    ("thompson-court","011","Thompson Court",2,"Capitolo 4: finisci Company Cars. Segui il riferimento di Ocean Beach.","garage-gratuiti/garage-storia/thompson-court/",VIDEO+"&t=699s"),
    ("ne-15th-street","012","NE 15th Street",2,"Capitolo 5: completa Operation Savage Glory. Cerca Stockyard, vicino a Stock 305.","garage-gratuiti/garage-storia/ne-15th-street/",VIDEO),
    ("pegassi-residences","013","Pegassi Residences",3,"Capitolo 5: completa Operation Savage Glory. Il garage è nel complesso di Tequesta Retreat.","garage-gratuiti/garage-storia/pegassi-residences/",VIDEO+"&t=769s"),
)
EXTRAS = (
    ("scuttlebutt-drive","015","Scuttlebutt Drive",1,"Con Jason, batti i record di pesca di Cal. Ritira la ’77 Phoenix da Joey a Coastal Auto Care, poi usa il messaggio per il garage dietro il noleggio di kayak.","articoli/scuttlebutt-drive-garage-extra/",VIDEO+"&t=13s"),
    ("del-rio-boulevard","016","Del Rio Boulevard",1,"Nel Capitolo 3, prima di The Cartel Heist, segui gli indizi del portatile di Vanessa. Il garage accanto ad Auntie’s Place contiene la Growler rosa.",DEL_RIO_GUIDE,VIDEO),
    ("southside-storage","017","Southside Storage",1,"Nel Capitolo 3 apri il post 1010 su Snapmatic prima di scattare. Completa i cinque murales per il garage e la Cheetah.",SOUTHSIDE_GUIDE,VIDEO),
    ("domestic-timbers","018","Domestic Timbers",1,"Completa la catena di Randy e segui il suo messaggio per ritirare la Tempesta a Balsero.","garage-gratuiti/domestic-timbers/",VIDEO),
    ("mcclane","021","McClane Garage",1,"Dopo il finale, torna con Jason nel vicolo accanto a Big Shots, a Hamlet est. Verifica separatamente pickup e garage; la guida dedicata spiega il ramo del finale sotto spoiler.","articoli/mcclane-garage-extra/",VIDEO+"&t=832s"),
)
BONUS = (
    ("paradise","001","Paradise Garage",1,"Ultimate Edition. Dopo Thrillbillies nel Capitolo 2, segui il contatto di Wyman e il pin viola a Watson Bay per il ’67 Dominator Buggy.","articoli/gta-vi-ultimate-edition-auto-garage/",ULTIMATE,246),
    ("shore-court","014","Shore Court",1,"Vintage Vice City Pack, anche da preordine idoneo. Nel Capitolo 3 controlla l’Ocean View Hotel per la ’55 Stanier e poi Shore Drive a Ocean Beach.",None,VINTAGE,517),
    ("caledonia-boulevard","019","Caledonia Boulevard",1,"GTA+ attivo: dal Capitolo 3 puoi riscattare il garage di Crosstown e la ’90 Annis Venturas BLVD Elegy. Non è un bonus di GTA Online.",None,PLUS,550),
)


def e(v):
    return escape(str(v),quote=True)


def a(url, label, *, external=False):
    return '<a href="'+e(url)+'"'+(' target="_blank" rel="noopener noreferrer"' if external else '')+'>'+e(label)+'</a>'


def external(url,label):
    return a(url,label,external=True)


def money(n):
    return f"{n:,}".replace(",",".")


def card(slug, category, name, spots, body, links):
    return ('<div class="vc-card" role="listitem" id="'+e(slug)+'" data-atlas-kind="'+e(category)+'"><h3>'+
            e(name)+'</h3><p><strong>'+str(spots)+(' posto auto' if spots==1 else ' posti auto')+
            '</strong></p><p>'+body+'</p><p>'+' · '.join(links)+'</p></div>')


def _map_links(base, route, pin, available):
    """Reuse the reviewed garage objective, never a precursor point."""
    original = external(MAP + pin, "Apri il pin nella mappa originale")
    if route not in available:
        return [original]

    from open_gta_guide_map import DEL_RIO_ID
    from southside_step_maps_v1 import SOUTH_POINTS
    from step_guide_maps_v1 import registry

    reviewed, _ = registry()
    point_id = "garage-" + pin
    anchor = next((point["anchor"] for point in reviewed.get(route, {}).values()
                   if point["id"] == point_id), None)
    if route == DEL_RIO_GUIDE and point_id == DEL_RIO_ID:
        anchor = "mappa-garage-del-rio"
    elif route == SOUTHSIDE_GUIDE:
        anchor = next(("mappa-southside-" + str(step) for step, point in SOUTH_POINTS.items()
                       if point[0] == point_id), None)
    return [a(base + route + "#" + anchor, "Mappa nel passaggio"), original] if anchor else [original]


def _rows(base, group, category, available):
    result=[]
    for slug,pin,name,slots,hint,route,source in group:
        refs=_map_links(base,route,pin,available)
        refs.append(a(base+route,"Guida passo per passo") if route in available else external(source,"Riferimento in gioco"))
        result.append(card(slug,category,name,slots,e(hint),refs))
    return ''.join(result)


def gateway(base):
    return ('<p class="v-guide-video-crosslink"><strong>Vuoi confrontare tutti i garage?</strong> '+
            a(base+PATH,"Apri l’indice: acquisti, missioni, nascosti e bonus →")+'</p>')


def _chapter_three_priority(base, available):
    del_rio = base + DEL_RIO_GUIDE + "#procedura" if DEL_RIO_GUIDE in available else "#del-rio-boulevard"
    southside = base + SOUTHSIDE_GUIDE + "#southside-post-mancante" if SOUTHSIDE_GUIDE in available else "#southside-storage"
    return (
        '<aside class="vc-facts" id="garage-capitolo-3" aria-labelledby="garage-capitolo-3-title">'
        '<h2 id="garage-capitolo-3-title">Capitolo 3: quali garage fare prima?</h2><dl>'
        '<div><dt>Del Rio Boulevard</dt><dd>Risolvi il portatile e ritira la Growler prima di avviare '
        '<strong>The Cartel Heist</strong>. '+a(del_rio,"Indizi e passaggi per Del Rio")+'</dd></div>'
        '<div><dt>Southside Storage</dt><dd>Cerca <strong>@1010</strong> su Snapmatic già dopo Dealer’s Choice '
        'e apri i commenti appena compare. Se vedi i murales in <strong>Mappa → Esplorazione</strong>, anche a 0/5, '
        'la caccia è già attiva. Non aspettare il colpo: non c’è una scadenza precisa confermata. '+
        a(southside,"Controlli per Southside")+'</dd></div></dl></aside>')


def render(base, available):
    from garage_guides_v1 import BUY as trophy, PATH as free, REGISTER, STORE
    return _render(base,available,trophy,free,REGISTER,STORE)


def _render(base, available, trophy, free, register, store):
    rows=[]
    for slug,pin,name,regular,gold,hint,second in BUY:
        refs=_map_links(base,store if slug=="store-n-bolt" else None,pin,available)
        refs.append(external(VIDEO+"&t="+str(second)+"s","Scheda di CROWNED"))
        if slug=="store-n-bolt":
            refs.append(a(base+store,"Guida allo sblocco tardivo"))
        rows.append(card(slug,"acquisto",name,1,e(hint)+' <strong>'+money(regular)+
                         ' GTA$</strong> a listino · <strong>'+money(gold)+' GTA$</strong> con BuckMe Gold.',refs))
    bonuses=[]
    for slug,pin,name,slots,hint,route,source,second in BONUS:
        refs=_map_links(base,route,pin,available)
        refs.extend([external(VIDEO+"&t="+str(second)+"s","Guarda la scheda"),external(source,"Dettagli Rockstar")])
        if route in available:
            refs.append(a(base+route,"Guida al bonus"))
        bonuses.append(card(slug,"bonus",name,slots,e(hint),refs))
    return (
        '<article class="vc-article garage-guide" data-garage-atlas><header class="vc-article-hero">'
        '<span class="vc-eyebrow">GTA VI · MODALITÀ STORIA</span><h1>'+e(TITLE)+'</h1>'
        '<p>Se vuoi un posto subito, completa Daily Driver: Moses ti dà il primo garage e sblocca l’app immobiliare. '
        'Se invece punti al trofeo <strong>Posto riservato</strong>, contano solo gli otto acquisti.</p></header>'
        +_chapter_three_priority(base,available)+
        '<nav class="vc-related" aria-label="Tipi di garage"><a href="#acquistabili">8 Acquistabili</a>'
        '<a href="#missioni">4 Missioni principali</a><a href="#nascosti">5 Nascosti o opzionali</a>'
        '<a href="#bonus">3 Bonus</a><a href="#da-verificare">Da verificare</a></nav>'
        '<aside class="vc-facts" id="garage-pin-mancante" aria-labelledby="garage-pin-mancante-title">'
        '<h2 id="garage-pin-mancante-title">Il garage è tuo ma non vedi l’icona?</h2>'
        '<p>Cerca qui sotto il garage per nome. Apri <strong>Mappa nel passaggio</strong>, se presente, '
        'oppure il pin nella mappa originale. Confronta le strade e metti un segnalino a mano nel gioco.</p>'
        '<p>La mappa ti aiuta ad arrivare al posto: non fa ricomparire l’icona, non sblocca il garage '
        'e non recupera i veicoli.</p></aside>'
        '<section id="acquistabili"><h2>Acquistabili: dove spendere meno</h2>'
        '<ol><li><div><h3>Sblocca l’app</h3><p>Completa Daily Driver per Moses nel Capitolo 2. '
        'Apri Vice City Real Estate sul telefono di gioco. Il garage regalato da Moses è separato dagli acquisti.</p></div></li>'
        '<li><div><h3>Controlla prezzo e posto</h3><p>Se ti serve un solo slot, parti da Mitchel Auto Center. '
        'Tutti e otto hanno un posto ciascuno, anche il più costoso. Il prezzo valido è quello della tua scheda prima di confermare.</p></div></li>'
        '<li><div><h3>Verifica la proprietà</h3><p>Cerca «Posseduta» e controlla i posti dal menu Garage. '
        'Se l’app dice «0 proprietà disponibili» senza il trofeo, ricontrolla Store n’ Bolt dopo Dubious Provenance.</p></div></li></ol>'
        '<p>Per tutti e otto: <strong>200.000 GTA$</strong> a listino o <strong>160.000 GTA$</strong> se tutti gli acquisti beneficiano dello sconto BuckMe Gold. '
        +a(base+trophy,"Guida al trofeo Posto riservato")+'.</p><div class="vc-grid" role="list">'+''.join(rows)+'</div></section>'
        '<section id="missioni"><h2>Garage delle missioni principali</h2>'
        '<p>Non paghi e non devi cercare un codice. Dopo la missione indicata, controlla il messaggio ricevuto e la scheda sulla mappa.</p>'
        '<div class="vc-grid" role="list">'+_rows(base,STORY,"storia",available)+'</div></section>'
        '<section id="nascosti"><h2>Garage EXTRA: nascosti o ricompense opzionali</h2>'
        '<p>Non li compri nell’app. Per Del Rio e Southside conviene leggere le guide mentre sei ancora nel Capitolo 3.</p>'
        '<div class="vc-grid" role="list">'+_rows(base,EXTRAS,"extra",available)+'</div></section>'
        '<section id="garage-non-si-sblocca"><h2>Se un garage non si sblocca</h2>'
        '<p><strong>Southside Storage:</strong> cerca 0/5 in Esplorazione prima di fare il giro. Il codice non basta. '
        +a(base+"garage-gratuiti/southside-storage/#southside-non-si-sblocca","Controlli per post, foto e tastierino")+'.</p>'
        '<p><strong>Del Rio Boulevard:</strong> nel Capitolo 3, prima di The Cartel Heist, esamina gli indizi, accedi al portatile di Vanessa e salva il messaggio con il codice. '
        'Se il tastierino non risponde, torna al portatile: conoscere 92665 non basta. Prima di uscire, verifica sia il garage sia il veicolo.</p>'
        '<p><strong>Domestic Timbers e Scuttlebutt Drive:</strong> fai l’ultimo passaggio, non solo il primo incarico. Per Randy aspetta Collect the Tempesta dopo Delivery Day. '
        'Per Cal verifica tutti e cinque i record e ritira la Phoenix da Joey prima di cercare il messaggio del garage.</p>'
        '<p><strong>Store n’ Bolt:</strong> se manca nell’app dopo Dubious Provenance, verifica il cartello di vendita o riprova al mattino. '
        +a(base+store+"#store-n-bolt-non-compare","Controlli per Store n’ Bolt")+'. '
        '<strong>McClane:</strong> torna con Jason dopo il finale e verifica il posto separatamente dalla Ganado.</p>'
        '<p>Per i quattro garage della storia non serve un post Snapmatic. Controlla la missione indicata, il messaggio e la scheda nella mappa. '
        'I bonus non servono per il trofeo.</p>'
        '<p><strong>Paradise:</strong> se non vedi la W di Wyman, cerca Check out the Mud Club (Thrillbillies) tra le missioni facoltative dopo Coffee Break. Nella prova di Rare Thief la W è tornata nel Capitolo 3 quando Port Gellhorn non era più in rosso. Se avevi già finito la gara, cerca invece il messaggio del buggy e la voce di ritiro in Esplorazione.</p>'
        '<p><strong>Bonus assente?</strong> Controlla prima Pausa → Store e la descrizione del beneficio nella sezione Ultimate Edition, Vintage Vice City Pack o GTA+. Verifica di possedere il contenuto o di avere l’abbonamento attivo prima di ripetere una missione.</p></section>'
        '<section id="bonus"><h2>Garage inclusi in bonus</h2>'
        '<p>Controlla i contenuti che possiedi già. Nessuno di questi serve per il trofeo.</p>'
        '<div class="vc-grid" role="list">'+''.join(bonuses)+'</div></section>'
        '<section id="garage-ritiro-refurtiva"><h2>Posso far ritirare la refurtiva dal garage?</h2>'
        '<p>Nel Capitolo 3, prima di ripetere incarichi, controlla il telefono di gioco: cerca il messaggio di '
        '<strong>Nico</strong> per Yasmani o di <strong>Dook</strong> per Tyrone. Guarda anche la scheda del ricettatore sulla mappa. '
        'Il messaggio e l’avviso di gioco indicano che ti è stato offerto il ritiro. '
        'Se non li vedi, non dare per scontato che l’opzione sia già attiva nel tuo salvataggio.</p>'
        '<p>Il ritiro costa una parte del ricavato in più rispetto alla consegna di persona. '
        'Vendere a Yasmani al negozio di Tropik Haze è una consegna di persona, non un ritiro dal garage. '
        'Non abbiamo verificato quali garage siano compatibili né una percentuale fissa.</p>'
        '<p>In una prova su PS5, l’offerta di Nico è arrivata dopo la vendita della collana Donovan Banks &amp; Co. '
        'Non è un requisito confermato per tutti. <a href="#fonti-ritiro-refurtiva">Fonti del ritiro</a>.</p></section>'
        '<section id="da-verificare"><h2>Da verificare: non contarli come posti tuoi</h2>'
        '<p><strong>Diablo Roofing:</strong> PowerPyx lo segnala come premio della street art di Ahol; '
        'manca una prova indipendente del posto utilizzabile. Non è incluso nelle quattro categorie sopra.</p>'
        '<p>Altri depositi contengono auto speciali, ma entrare o portare via l’auto non prova che il posto sia tuo. '
        +a(base+free,"Distingui i depositi dai garage veri")+' · '+a(base+register,"Come registrare e conservare un’auto")+'.</p></section>'
        '<section class="vc-source" id="fonti"><h2>Fonti e verifica</h2><ul class="vc-source-list"><li>'+
        external(VIDEO,"CROWNED · video di gameplay e schede dei garage")+'</li><li>'+
        external(APP,"Leonida Motor Club · raffronto fra app, prezzi e sblocchi")+'</li><li>'+
        external(POWER,"PowerPyx · requisiti e ricompense")+'</li><li>'+
        external("https://rarethief.com/gta-vi-find-cars-for-wyman-guide/","Rare Thief · prove di sblocco di Wyman")+' · '+
        external("https://support.rockstargames.com/articles/1tnvcdbUMG0v1yJ1SVn0WU/claiming-ultimate-edition-bonuses-in-grand-theft-auto-vi","Rockstar · verifica bonus Ultimate Edition")+' · '+
        external("https://support.rockstargames.com/articles/6jNu7A4boeV6E2GHuEuNuv/claiming-vintage-vice-city-pack-pre-order-bonuses-in-grand-theft-auto-vi","Rockstar · bonus Vintage Vice City")+' · '+
        external("https://support.rockstargames.com/articles/xnog5TdRlbJNQosdltLFS/claiming-gta-benefits-in-grand-theft-auto-vi","Rockstar · bonus GTA+")+'</li><li>'+
        external(DEL_RIO_SOURCE,"Rare Thief · passaggi del portatile di Vanessa")+' · '+
        external(SOUTHSIDE_SOURCE,"Rare Thief · verifica del post 1010 in tre salvataggi")+'</li><li>'+
        external(MAP_DATA,"Open GTA 6 Map · pin (CC BY 4.0)")+
        '. I pin indicano la posizione; le etichette della community non provano proprietà o sblocco.</li><li id="fonti-ritiro-refurtiva">'+
        external("https://theleonida.com/guides/gta-6-where-to-sell-stolen-goods",
                 "The Leonida · messaggi di Nico e Dook")+' · '+
        external("https://theleonida.com/guides/gta-6-yasmanis-jewelry-jobs-walkthrough#after-the-mission",
                 "The Leonida · prova su PS5 dopo la vendita")+' · '+
        external("https://allthings.how/gta-6-robberies-list/#tyrone-and-yasmani-garage-pick-up-for-an-extra-cut",
                 "All Things How · schede dei ricettatori")+'</li><li>'+
        external(ULTIMATE,"Rockstar · Ultimate Edition")+' · '+external(VINTAGE,"Rockstar · Vintage Vice City Pack")+
        ' · '+external(PLUS,"Rockstar · GTA+")+'</li></ul></section></article>')
