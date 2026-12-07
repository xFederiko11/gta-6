"""Garage guides: original Italian, reviewed public references, no copied gameplay."""
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import json
from garage_codes_v1 import code_field
from garage_orientation_v1 import MAPS, render as render_orientation
from interactive_article_maps_v1 import render as render_interactive_map
import garage_extra_routes_v1 as garage_extra

PATH="garage-gratuiti/"
SOUTH=PATH+"southside-storage/"
DOMESTIC=PATH+"domestic-timbers/"
STORY=PATH+"garage-storia/"
STORE="articoli/store-n-bolt-garage-extra/"
STORE_PUBLISHED="2026-12-06"
STORE_TITLE="Store n’ Bolt in GTA 6: il garage EXTRA di Ambrosia"
STORE_DESC="Dove trovare Store n’ Bolt, quando appare nell’app, quanto costa e perché serve per il trofeo Posto riservato."
STORE_VIDEO="https://www.youtube.com/watch?v=4Sq6mZ-_zPI&t=671s"
STORE_PIN="https://fbritoferreira.github.io/gta6/?id=garage-009"
STORE_DATA="https://github.com/fbritoferreira/gta6/blob/b57d65c20db2596eb33043724b7246745adc1aa3/public/data/locations.json"
STORE_MISSION="https://www.powerpyx.com/gta-6-dubious-provenance-visit-the-antique-store-walkthrough/"
STORE_PRICES="https://leonidamotorclub.com/gta-6/cars/how-to-get-more-garages/"
STORE_TRIGGER="https://www.truetrophies.com/t1155356/little-boxes-trophy"
SCUTTLEBUTT_VIDEO="https://www.youtube.com/watch?v=4Sq6mZ-_zPI&t=13s"
MCCLANE_VIDEO="https://www.youtube.com/watch?v=4Sq6mZ-_zPI&t=832s"
DIABLO_ART="https://www.powerpyx.com/gta-6-all-ahol-street-art-locations-geographies-of-trash/"
VANESSA="veicoli/pfister-vanessas-growler/"
BOBCAT="veicoli/declasse-applesauce-bobcat/"
COQUETTE="veicoli/invetero-spiderweb-coquette/"
BUY="trofei/trofeo-54-posto-riservato/"
RANDY="guide-e-tutorial/sportive-randy-posizioni/"
REGISTER="salvare-auto/"
GARAGES="https://www.powerpyx.com/gta-6-all-garage-locations/"
PROPERTIES="https://www.gtabase.com/gta-6/articles/how-to-unlock-garages-in-gta-6"
MURALS="https://www.powerpyx.com/gta-6-all-1010-mural-locations"
MURALS_ALT="https://www.gta-companion.com/guides/1010-murals"
SOUTH_MAP="https://www.gtabase.com/gta-6/properties/southside-storage"
COLLECT="https://www.powerpyx.com/gta-6-collect-the-tempesta-walkthrough/"
TEMP_MAP="https://www.gtabase.com/gta-6/properties/domestic-timbers"
WISH="https://www.powerpyx.com/gta-6-randys-wish-list-car-locations-walkthrough/"
MAMBA="https://www.powerpyx.com/gta-6-dale-mamba-steal-the-declasse-mamba-gt-walkthrough/"
THRAX="https://www.powerpyx.com/gta-6-mansion-thrax-steal-the-truffade-thrax-walkthrough/"
DELIVERY="https://www.powerpyx.com/gta-6-delivery-day-meet-randy-walkthrough/"
CLONER="https://www.powerpyx.com/gta-6-how-to-get-key-cloner/"
MISSED="https://www.vice.com/en/article/gta-6-pink-porsche-location-garage-code/"
CODES="https://www.gta-companion.com/guides/garage-codes"
PEGASSI="pegassi-residences"
PEGASSI_PICKUP="cheetah-ultimate-b1"
PEGASSI_PHOTO="assets/rockstar/gta-vi/previews/1a4f55bea72fb2c1e7c3-480.webp"
PEGASSI_ART="https://www.rockstargames.com/VI/media"
ULTIMATE_EDITION="https://www.rockstargames.com/VI/editions/ultimate-edition"
HONEST_ABE="https://www.powerpyx.com/gta-6-honest-abe-negotiate-a-deal-with-abe-walkthrough"
PEGASSI_RAMP="https://www.powerpyx.com/gta-6-how-to-get-ultimate-edition-rewards/"
PEGASSI_B1="https://www.pushsquare.com/guides/gta-6-how-to-get-ultimate-edition-items-and-pre-order-bonuses#95-grotti-cheetah-location"

STORY_ROWS=(
 ("port-gellhorn","Port Gellhorn Station","2","Daily Driver","Port Gellhorn, Kelly County",1),
 ("thompson-court","Thompson Court","4","Company Cars","Ocean Beach, Vice Beach",2),
 ("ne-15th-street","NE 15th Street","5","Operation Savage Glory","Stockyard, Vice City",2),
 ("pegassi-residences","Pegassi Residences","5","Operation Savage Glory","Tequesta Retreat, Vice City",3),
)
SOUTH_STEPS=(
 ("Attiva la caccia prima di scattare","All’inizio del Capitolo 3, appena finita Dealer’s Choice, apri Snapmatic, scheda con l’occhio. Cerca New 1010 X Grotti Collab di @1010, apri i commenti e leggi le istruzioni dell’autore. Salva in uno slot separato quando la caccia compare.","In Esplorazione compare la voce dei murales con 0/5. Un like o un segno a terra non bastano a dimostrare lo sblocco.",MURALS),
 ("Rockridge — Loophole Architecture","Il murale è sul tetto del Rockridge Blood Center. Raggiungi il tetto di fronte, indicato come Parlor Apartments; cerca il cerchio 1010, fermati sul segno, guarda la grafica circolare sul tetto opposto e scatta con la fotocamera del telefono.","La voce Loophole Architecture risulta acquisita nel registro 1010 Murals.",MURALS),
 ("Downtown — Compliance Theater","Raggiungi il grattacielo vicino a SE 2nd Ave. Sali sul tetto con ascensore e scala di manutenzione; raggiungi l’antenna del palazzo accanto. Cerca il cerchio 1010 e, dal segno, inquadra il tetto dipinto sottostante.","La voce Compliance Theater è registrata. Usa il segno sul tetto come punto di scatto, non il tetto dipinto come punto di partenza.",MURALS),
 ("Downtown — Extraction Service","Vai al tetto dell’edificio residenziale vicino al parco, in zona SE 1st Ave. Il punto di scatto è sul tetto adiacente: cerca il cerchio 1010 presso l’angolo nord-ovest e guarda verso la grafica sul tetto della torre accanto.","La voce Extraction Service compare nel registro. La mappa esterna marca il murale; il punto di scatto è sul tetto vicino.",MURALS),
 ("Ocean Beach — Privatized Pains Socialized Gains","Il murale è dipinto sul fianco del parcheggio pubblico nella zona nord-occidentale di Ocean Beach/Vice Beach. Raggiungi il marciapiede di Barlow St, individua il cerchio 1010 a livello strada e, dal segno, punta verso il murale sul lato del garage.","La voce Privatized Pains Socialized Gains è registrata. Il pin esterno indica il murale; non sostituisce il punto di scatto sul marciapiede.",MURALS),
 ("Crosstown — You Signed the Terms & Conditions","Vai sul marciapiede a sud della stazione della Mule City Line, su NE 2nd Ave. Fermati sul segno di 1010 vicino alla recinzione. Inquadra la stazione con il treno dipinto fermo al binario: la stazione vuota non basta.","La foto viene inviata a 1010 e il contatore avanza. Se non succede, aspetta che si fermi la carrozza dipinta e riprova dallo stesso segno.",MURALS),
 ("Apri Southside Storage","Dopo aver fotografato tutti e cinque i murales, guida fino alla punta meridionale di Salton, a nord di Slator Towing. Il garage è una rimessa con serranda. Interagisci con il tastierino montato sulla parete e inserisci 1010; entra e prendi la ’95 Grotti Cheetah.","La serranda si apre e la Cheetah è disponibile all’interno. Il garage gratuito e il veicolo sono due ricompense distinte.",SOUTH_MAP),
 ("Registra la Cheetah","La Cheetah non diventa automaticamente un veicolo personale registrato quando entri nel garage. Se vuoi conservarla, portala a un servizio di registrazione auto disponibile nel gioco e conferma il prezzo mostrato prima di procedere.","Controlla separatamente il garage di proprietà e la Cheetah nella lista dei veicoli personali; non confermare un acquisto se vuoi solo sbloccare il garage.",MURALS),
)
DOMESTIC_STEPS=(
 ("Sblocca Key Cloner","Nel Capitolo 3 raggiungi Clonin’ Keys, Makin’ GS e segui l'installazione sul telefono. Concludi la missione di Randy.","Il Key Cloner è disponibile e si apre Randy’s Wish List.",CLONER),
 ("Randy’s Wish List","Apri la lista in Mappa → Rapine, cerca i modelli richiesti e verifica ciascuno con WAiNK. Consegna i veicoli secondo le richieste attive.","Il registro delle consegne avanza; non fermarti a un numero stimato.",WISH),
 ("Dale Mamba","PowerPyx indica il Capitolo 3, GTABase il Capitolo 4. Quando Randy ti contatta, vai a Leaf Links. Cerca la chiave della Mamba GT nel salotto della villa; recupera il veicolo e consegnalo.","La missione Dale Mamba risulta completata.",MAMBA),
 ("Mansion Thrax","Termina le consegne richieste e attendi il contatto. Vai a Dalton Island; cerca la Thrax nell'area del club, presso Spa Splendido, poi segui la destinazione di consegna.","Randy accetta la Thrax.",THRAX),
 ("Delivery Day","Torna al concessionario dopo il messaggio di Randy. Segui la missione fino al porto, proteggendo la consegna secondo gli obiettivi del gioco.","Verifica il trofeo Supply & Demand (Bronzo) e il premio di 25.000 GTA$ riportato da PowerPyx, separati dal ritiro dell’auto.",DELIVERY),
 ("Collect the Tempesta","Attendi un ulteriore messaggio di Randy e segui il nuovo indicatore verso il garage a Balsero. Recupera Raul’s Tempesta.","Domestic Timbers compare tra i garage utilizzabili, con un posto: è un garage premio, non uno degli otto acquisti Little Boxes.",COLLECT),
 ("Decidi se conservarla","Prima di pagare, controlla se la Tempesta è già nei veicoli personali. Push Square l’ha trovata già registrata; PowerPyx indica anche l’opzione a pagamento. Se risulta tua, non pagare di nuovo.","La Tempesta è registrata, oppure la vendita è confermata; il garage è un premio distinto.",TEMP_MAP),
)
def e(value):return escape(str(value),quote=True)
def ref(target,label):return '<a href="'+e(target)+'" target="_blank" rel="noopener noreferrer">'+e(label)+'</a>'
def internal(base,target,label):return '<a href="'+e(base+target)+'">'+e(label)+'</a>'
def _load_media_registry():
    path=Path(__file__).parent/"data"/"editorial_media_registry_v1.json"
    data=json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema")!="gta6-editorial-media-rights-v1":
        raise ValueError("Unknown editorial media rights registry")
    rows=data.get("items")
    if not isinstance(rows,list) or not rows:
        raise ValueError("Invalid editorial media registry")
    all_by_id={row.get("id"):row for row in rows}
    if len(all_by_id)!=len(rows):
        raise ValueError("Duplicate media registry ID")
    southside_rows=[row for row in rows if row.get("article_path")==SOUTH]
    if len(southside_rows)!=7:
        raise ValueError("Southside registry must contain six map pins and one video")
    by_id={row.get("id"):row for row in southside_rows}
    expected_map_steps={
        "southside-map-loophole":2,"southside-map-compliance":3,
        "southside-map-extraction":4,"southside-map-privatized":5,
        "southside-map-terms":6,"southside-map-garage":7}
    if {key:by_id.get(key,{}).get("step") for key in expected_map_steps}!=expected_map_steps:
        raise ValueError("Southside map pin step mapping changed")
    for ident,step in expected_map_steps.items():
        row=by_id[ident]
        parts=urlsplit(row.get("source_url",""))
        if (row.get("kind")!="community_map_location_link" or row.get("article_path")!=SOUTH or
            row.get("rights_status")!="external_link_only" or parts.scheme!="https" or
            parts.hostname!="gtatown.com" or row.get("allowed_channels")!=["site_external_link"]):
            raise ValueError("Map assets must remain source-linked and rights scoped")
    video=by_id.get("southside-powerpyx-video",{})
    seconds={"2":6,"3":70,"4":172,"5":294,"6":255,"7":323}
    if (video.get("kind")!="youtube_video" or video.get("video_id")!="mu_VCQKeXvM" or
        video.get("rights_status")!="youtube_platform_embed_only" or
        video.get("timestamps_seconds")!=seconds or
        video.get("allowed_channels")!=["site_opt_in_embed","site_external_link","x_link"] or
        video.get("embed_setting")!="creator-controlled; fall back to original link"):
        raise ValueError("Video reuse must stay opt-in and platform-hosted")
    return data,by_id


MEDIA_REGISTRY, SOUTH_MEDIA = _load_media_registry()


def map_reference(record_id, *, note):
    row=SOUTH_MEDIA[record_id]
    return ('<aside class="v-map-reference" data-southside-map-pin="'+e(record_id)+'" aria-label="Riferimento mappa: '+e(row["label"])+'">'
            '<span aria-hidden="true">⌖</span><div><strong>'+e(row["label"])+'</strong>'
            '<p>'+e(note)+'</p>'
            '<a href="'+e(row["source_url"])+'" target="_blank" rel="noopener noreferrer">'
            'Apri il riferimento sulla mappa community ↗</a>'
            '<small>Fonte: GTA Town; dati base Open GTA 6 Map (fbritoferreira), CC BY 4.0. Link alla fonte, nessuna mappa o schermata copiata.</small>'
            '</div></aside>')


def video_reference(title,seconds,source):
    video=SOUTH_MEDIA["southside-powerpyx-video"]
    if seconds not in video["timestamps_seconds"].values():
        raise ValueError("Unreviewed video timestamp")
    stamp=f"{seconds//60}:{seconds%60:02d}"
    youtube="https://www.youtube.com/watch?v="+video["video_id"]+"&t="+str(seconds)+"s"
    return ('<details class="v-video-reference" open><summary>Gameplay originale PowerPyx · '+e(title)+' · '+stamp+'</summary>'
            '<div class="v-video-copy"><strong>Riferimento visivo per questo passaggio</strong>'
            '<p>Il video resta su YouTube. Premi il pulsante per caricare il player qui, dal minuto indicato.</p>'
            '<div class="v-video-shell" data-youtube-id="'+e(video["video_id"])+'" data-youtube-start="'+str(seconds)+'">'
            '<div class="v-video-embed" data-youtube-holder>'
            '<span class="v-video-play-art" aria-hidden="true">▶</span>'
            '<button type="button" data-load-youtube>Riproduci da '+stamp+'</button>'
            '<small>Player YouTube privacy-enhanced; nessun iframe o richiesta a YouTube prima del clic.</small></div></div>'
            '<p class="v-video-links"><a href="'+e(youtube)+'" target="_blank" rel="noopener noreferrer">Apri il video PowerPyx da '+stamp+' ↗</a></p>'
            '<p class="v-caption"><small>Capitolo e posizione indicati da GTA Town: '+
            ref(source,"scheda del luogo e timestamp ↗")+
            '. L’embed dipende dall’impostazione del creator; se non disponibile, usa il link YouTube. Il filmato non è stato registrato dal nostro team.</small></p>'
            '</div></details>')
def banner(base):
    return '<p class="v-guide-video-crosslink"><strong>Garage gratis e segreti:</strong> '+internal(base,PATH,"scopri tutti gli sblocchi, i codici e le ricompense →")+'</p>'
def start(base,title,desc,verified='27 novembre 2026'):
    return '<article class="vc-article garage-guide" data-garage-guide><nav class="vc-crumb" aria-label="Percorso">'+internal(base,PATH,"Garage gratuiti")+'</nav><section class="vc-article-hero"><span class="vc-eyebrow">GTA VI · PS5 / PS5 PRO</span><h1>'+e(title)+'</h1><p>'+e(desc)+'</p><p>Verifica delle fonti: '+e(verified)+'. Patch di gioco non verificata direttamente; possibili spoiler.</p></section>'
def facts(rows):
    return '<section class="vc-facts"><h2>Risposta immediata</h2><dl>'+''.join('<div><dt>'+e(k)+'</dt><dd>'+e(v)+'</dd></div>' for k,v in rows)+'</dl></section>'
def steps(rows,video_chapters=None,map_refs=None):
    result=['<section class="vc-instructions" id="procedura"><h2>Come sbloccarlo: '+str(len(rows))+' passaggi</h2><ol>']
    for n,(title,action,check,source) in enumerate(rows,1):
        video=video_reference(title,*video_chapters[n]) if video_chapters and n in video_chapters else ""
        map_card=map_reference(map_refs[n],note="Pin cartografico del luogo; il punto da cui fotografare è descritto separatamente nel passaggio.") if map_refs and n in map_refs else ""
        source_card="" if map_refs and n in map_refs else '<p>'+ref(source,"Fonte e dettagli originali ↗")+'</p>'
        result.append('<li data-garage-step="'+str(n)+'"><span aria-hidden="true">'+str(n)+'</span><div><h3>'+e(title)+'</h3><p>'+e(action)+'</p><p><strong>Controllo:</strong> '+e(check)+'</p>'+map_card+source_card+video+'</div></li>')
    return ''.join(result)+'</ol></section>'
def end(base,refs,extra=""):
    return ('<section class="vc-source" id="fonti"><h2>Fonti e verifica</h2>'+''.join(ref(u,n) for n,u in refs)+
            '<p>Guide indipendenti, non prova diretta nella nostra partita. Le immagini originali restano presso gli autori; non abbiamo copiato screenshot. Le posizioni sono riferimenti descritti, non coordinate inventate.</p>'+extra+
            '</section><nav class="vc-related" aria-label="Guide correlate"><h2>Continua con</h2>'+internal(base,PATH,"Garage gratuiti")+internal(base,REGISTER,"Registrare e conservare auto")+internal(base,BUY,"Trofeo Little Boxes")+'</nav></article>')

def source_index(refs):
    return {link:(number,label) for number,(link,label) in
            enumerate(dict((link,label) for label,link in refs).items(),1)}


def citation(index, link, label=None):
    number,name=index[link]
    return ('<a class="vc-source-ref" href="#garage-source-'+str(number)+'" aria-label="'+
            e((label+"; " if label else "")+'Fonte '+str(number)+': '+name)+'">'+
            (e(label)+' ' if label else '')+'['+str(number)+']</a>')


def steps_with_sources(rows,sources):
    index=source_index(sources)
    result=['<section class="vc-instructions" id="procedura"><h2>Come sbloccarlo: '+str(len(rows))+' passaggi</h2><ol>']
    for n,(title,action,check,source) in enumerate(rows,1):
        source_note=citation(index,source)
        result.append('<li data-garage-step="'+str(n)+'"><span aria-hidden="true">'+str(n)+'</span><div><h3>'+e(title)+'</h3><p>'+e(action)+'</p><p><strong>Controllo:</strong> '+e(check)+' '+source_note+'</p></div></li>')
    return ''.join(result)+'</ol></section>'


def end_with_sources(base,refs,extra=""):
    links=''.join('<li id="garage-source-'+str(number)+'">'+ref(link,label)+'</li>'
                  for link,(number,label) in source_index(refs).items())
    return ('<section class="vc-source" id="fonti"><h2>Fonti e verifica</h2><ol class="vc-source-list">'+links+'</ol>'+
            '<p>Guide indipendenti, non prova diretta nella nostra partita. Immagini e mappe originali restano presso gli autori.</p>'+extra+
            '</section><nav class="vc-related" aria-label="Guide correlate"><h2>Continua con</h2>'+internal(base,PATH,"Garage gratuiti")+internal(base,REGISTER,"Registrare e conservare auto")+internal(base,BUY,"Trofeo Little Boxes")+'</nav></article>')
def garage_extras(base):
    return (
        '<section class="vc-instructions" id="altri-garage-extra"><h2>Altri Garage EXTRA</h2><ul>'
        '<li><strong>Scuttlebutt Drive, Key Lento:</strong> ricompensa delle sfide di pesca di Cal con Jason. '
        'Ritira prima la ’77 Phoenix da Joey a Coastal Auto Care; quando riparti, Cal ti manda l’indirizzo del garage. '
        +ref("https://www.youtube.com/watch?v=f7z7Vet_j3A&t=148s","Messaggio di Cal nel gameplay originale (2:28)")+'. '
        'La scheda mostra un posto, occupato se ci lasci la Phoenix. '+ref(SCUTTLEBUTT_VIDEO,"Scheda nel gameplay originale (0:13)")+" · "+internal(base,garage_extra.SCUTTLE,"Guida Scuttlebutt →")+'.</li>'
        '<li><strong>McClane, Hamlet:</strong> il garage è mostrato dopo il finale. PowerPyx indica che la serranda '
        'si può aprire già nel Capitolo 2; non dare per scontato che l’apertura anticipata assegni anche il posto. '
        +ref(MCCLANE_VIDEO,"Scheda nel gameplay originale (13:52)")+" · "+internal(base,garage_extra.MCCLANE,"Guida McClane →")+'.</li>'
        '<li><strong>Diablo Roofing, Vice City:</strong> PowerPyx lo indica come premio per aver scansionato tutta '
        'la street art di Ahol. Il posto di proprietà non è verificato direttamente qui. '
        +ref(DIABLO_ART,"Percorso della raccolta Ahol")+'.</li>'
        '</ul><p>Già sul sito: '+internal(base,VANESSA,"Del Rio Boulevard e la Growler rosa")+' · '
        +internal(base,SOUTH,"Southside Storage e la 1010 Cheetah")+' · '+internal(base,DOMESTIC,"Domestic Timbers e la Tempesta")+
        '.</p><p>Un garage che contiene un’auto rara non è per forza tuo: '
        'controlla che il gioco mostri un posto di proprietà prima di lasciarci un’altra auto.</p></section>'
    )


def store_body(base):
    sources=[
        ("PowerPyx · missione del Capitolo 3",STORE_MISSION),
        ("Guida trofeo · sblocco dopo Dubious Provenance",STORE_TRIGGER),
        ("Leonida Motor Club · confronto prezzi e listino BuckMe Gold",STORE_PRICES),
        ("CROWNED · mappa nel gameplay (11:11)",STORE_VIDEO),
        ("Open GTA 6 Map · dati originali dei tre riferimenti (CC BY 4.0)",STORE_DATA),
        ("PowerPyx · garage acquistabili e requisito trofeo",GARAGES),
        ("Pizza Fria · tentativo con la targa QR","https://pizzafria.ig.com.br/artigos/gta-vi-garagem-secreta-halifax-ambrosia/"),
        ("r/GTA · prove dei giocatori dopo la missione","https://www.reddit.com/r/GTA/comments/1y67x41/has_anyone_had_trouble_buying_the_store_n_bolt/"),
    ]
    body=('<article class="vc-article garage-guide" data-garage-guide><nav class="vc-crumb" aria-label="Percorso">'
          +internal(base,PATH,"Garage gratuiti e segreti")+' › <span>Garage EXTRA</span></nav>'
          '<header class="vc-article-hero"><span class="vc-eyebrow">GTA VI · GARAGE EXTRA</span><h1>'+e(STORE_TITLE)+'</h1>'
          '<p>Se vedi 0 proprietà disponibili ma non hai ancora <strong>Posto riservato</strong>, potresti avere '
          'comprato tutto ciò che è in vendita in quel momento. Store n’ Bolt è l’acquisto di Ambrosia da ricontrollare nel Capitolo 3.</p></header>')
    body+=facts([("Zona","Ambrosia nord, Kelly County"),("Tipo","Acquistabile, non gratuito"),("Capienza","1 posto auto"),
                 ("Prezzo","21.000 GTA$ a listino; 16.800 GTA$ con BuckMe Gold"),("Trofeo","Conta per Posto riservato (Little Boxes)")])
    body+=(
        '<section class="vc-garage-map" id="mappa" aria-labelledby="store-map-title"><h2 id="store-map-title">Dove andare: Ambrosia nord</h2>'
        '<p>Cerca l’insegna Store n’ Bolt sopra le serrande. Sulla mappa il deposito è a ovest della centrale di polizia e a nord-ovest di Wyatt Motors. Seleziona la scheda del garage per impostare il percorso.</p>'
        '<div class="vc-focused-map-view"><svg viewBox="0 0 640 330" role="img" aria-labelledby="store-plot-title store-plot-desc">'
        '<title id="store-plot-title">Store n’ Bolt a nord-ovest di Wyatt Motors</title>'
        '<desc id="store-plot-desc">Schema di orientamento: un pin sul garage e due riferimenti, la centrale e Wyatt Motors. Il nord è in alto.</desc>'
        '<rect width="640" height="330" rx="18" fill="#222b3c"/>'
        '<path d="M56 100V53M45 67l11-14 11 14" fill="none" stroke="#fff" stroke-width="4"/>'
        '<g fill="#fff" font-family="system-ui,sans-serif" font-weight="600"><text x="56" y="40" font-size="26" text-anchor="middle">N</text>'
        '<path d="M195 130L281 76M195 130L461 284" stroke="#a8bacd" fill="none" stroke-width="2" stroke-dasharray="6 8"/>'
        '<path d="M274 70h14v14h-14zM454 277h14v14h-14z" fill="#a8bacd"/>'
        '<text x="298" y="68" font-size="27">Centrale di polizia</text>'
        '<text x="478" y="293" font-size="24">Wyatt Motors</text>'
        '<g data-map-pin="garage-009" transform="translate(195 130)">'
        '<path d="M0 0c-8-12-19-24-19-37a19 19 0 0 1 38 0C19-24 8-12 0 0Z" fill="#ff75bd" stroke="#181925" stroke-width="3"/>'
        '<circle cy="-36" r="6.5" fill="#181925"/></g><text x="134" y="161" font-size="30">Store n’ Bolt</text></g></svg></div>'
        '<p>'+ref(STORE_PIN,"Apri la mappa interattiva sul garage ↗")+' · '+ref(STORE_VIDEO,"Guarda il punto nel gioco (CROWNED, 11:11) ↗")+'</p>'
        '<small>Schema di orientamento, non percorso stradale. Dati: '+ref(STORE_DATA,"Open GTA 6 Map (CC BY 4.0)")+
        '. Le linee collegano i riferimenti in linea d’aria.</small></section>')
    body+=steps_with_sources((
        ("Apri l’app immobiliare","Completa Daily Driver per Moses nel Capitolo 2. Quando compare Vice City Real Estate sul telefono di gioco, aprila. Se non trovi subito Store n’ Bolt, non cercare un codice: è un garage da acquistare.","L’app immobiliare è disponibile sul telefono.",GARAGES),
        ("Finisci Dubious Provenance","Nel Capitolo 3 completa la storia di Halifax fino all’ultima parte, non solo il primo incontro al negozio di antiquariato. Poi riapri l’app e cerca la scheda di Ambrosia.","La scheda Store n’ Bolt mostra il prezzo e 1 posto auto.",STORE_TRIGGER),
        ("Compra e controlla i due risultati","Acquista Store n’ Bolt nell’app. Per usarlo, controlla il posto disponibile e registra separatamente il veicolo che vuoi conservare.","La scheda mostra «Posseduta». Se era l’ultimo degli otto acquisti, scatta «Posto riservato». I garage premio non contano.",GARAGES),
    ),sources)
    body+='<section id="store-n-bolt-non-compare"><h2>Store n’ Bolt non compare?</h2>'
    body+='<p>Se hai già completato tutte e tre le parti di Dubious Provenance, prova a dormire fino al mattino e riapri Vice City Real Estate. Ha funzionato in alcune partite, non in tutte.</p>'
    body+='<p>Se manca ancora, torna alla serranda in Ambrosia. Solo se vedi il cartello di vendita con il QR, scansionalo con WAiNK: può portarti alla scheda di acquisto. Controlla che la scheda sia Store n’ Bolt, non Wyatt Motors. Senza il cartello, questo tentativo non è disponibile.</p>'
    body+='<details class="vc-source"><summary>Spoiler Capitolo 3: come continuare con Halifax</summary>'
    body+='<p>Se all’inizio hai rifiutato di consegnargli la statua, l’obiettivo facoltativo per richiamarlo scade a fine Capitolo 3. Nella seconda parte, al motel, fidarti di Halifax è la scelta che nel percorso documentato fa proseguire alla terza parte. Se devi provare un salvataggio vecchio, prima salva quello attuale in un altro slot.</p></details></section>'
    body+=garage_extras(base)
    return body+end_with_sources(base,sources,
        '<p>Le guide generali parlano del Capitolo 2 per l’app; la verifica specifica di Store n’ Bolt indica il Capitolo 3. '
        'Il prezzo da pagare è quello che vedi sulla scheda prima di confermare.</p>')


def index_body(base):
    cards=[
        ("Del Rio Boulevard · priorità Capitolo 3",VANESSA,"1 posto + Growler rosa · codice 92665","Recupera prima di The Cartel Heist: le fonti segnalano una finestra mancabile."),
        ("Southside Storage",SOUTH,"1 posto + 1010 Cheetah · codice 1010","Completa cinque murales. Garage gratuito, registrazione auto separata."),
        ("Domestic Timbers",DOMESTIC,"1 posto + Raul’s Tempesta","Termina la catena di Randy e ritira il premio a Balsero."),
    ]+[(name,STORY+ident+"/",str(spots)+" posti · Capitolo "+chapter,"Completa "+mission+"; sblocco di storia.") for ident,name,chapter,mission,area,spots in STORY_ROWS]
    body=start(base,"GTA VI: garage gratuiti e segreti","Sette garage documentati: tre bonus opzionali e quattro ricompense della storia. Non serve acquistare un garage per ottenere questi sblocchi.")
    body+='<section><h2>Quale sbloccare prima?</h2><p>Nel Capitolo 3, fai subito Del Rio se non l’hai già preso. Poi scegli i murales o la catena di Randy. I garage dei Capitoli 4 e 5 arrivano con la storia.</p><div class="vc-grid">'
    for name,target,reward,desc in cards:
        body+='<div class="vc-card" data-garage-entry><h3>'+internal(base,target,name)+'</h3><p><strong>'+e(reward)+'</strong></p><p>'+e(desc)+'</p></div>'
    body+='</div></section><section><h2>Codici dei garage</h2>'+code_field("1010","Southside Storage")+code_field("92665","Del Rio Boulevard")+'</section><section><h2>Garage con auto, proprietà non confermata</h2><p>'+internal(base,BOBCAT,"Red Apple Orchard — 360782, Applesauce Bobcat")+' · '+internal(base,COQUETTE,"Party House — 092319, Spiderweb Coquette")+'</p><p>Il recupero dell’auto non conferma uno slot di proprietà. Controlla il menu garage e la registrazione.</p></section>'
    body+=('<section id="garage-extra"><h2>Garage EXTRA: senza acquisto nell’app</h2><p>'+
        internal(base,garage_extra.SCUTTLE,"Scuttlebutt Drive: pesca con Cal e ritira la Phoenix")+
        ' · '+internal(base,garage_extra.MCCLANE,"McClane: recupera la Ganado a Hamlet")+
        '.</p><p>Questi due posti si aggiungono alle sette guide qui sopra. Diablo Roofing resta in verifica.</p></section>')
    body+='<section><h2>Platino: otto acquisti separati</h2><p>Little Boxes richiede tutti gli otto garage acquistabili tramite Vice City Real Estate. I bonus gratuiti, di storia o di edizione non li sostituiscono. Non sommare varianti di cataloghi discordanti come totale definitivo dei garage.</p>'+internal(base,BUY,"Requisito del trofeo →")+' · '+internal(base,STORE,"Garage EXTRA: Store n’ Bolt ad Ambrosia →")+'</section>'
    return body+end(base,[("PowerPyx — garage",GARAGES),("GTABase — sblocco garage",PROPERTIES),("GTABase — Southside",SOUTH_MAP),("GTABase — Domestic Timbers",TEMP_MAP),("PowerPyx — Tempesta",COLLECT),("VICE — Del Rio mancabile",MISSED),("GTA Companion — codici",CODES)])
def south_body(base):
    body=start(base,"Southside Storage: mappa dei cinque murales e codice 1010","Segui i cinque punti 1010, apri il garage gratuito a Southside e trova la ’95 Grotti Cheetah. Ogni tappa distingue posizione del murale, punto di scatto e verifica.","7 dicembre 2026")
    body+=facts([("Garage","Gratuito, 1 posto"),("Zona","Salton, a nord di Slator Towing"),("Codice tastierino","1010"),("Auto","’95 Grotti Cheetah: registrazione separata"),("Quando iniziare","Inizio Capitolo 3, dopo Dealer’s Choice")])
    body+='<section id="southside-non-si-sblocca"><h2>Non si sblocca? Controlla dove ti sei fermato</h2>'
    body+='<h3>Il post @1010 non c’è</h3><p>Se sei ancora nel Capitolo 3, prova a passare davanti a Southside Storage, a nord di Slator Towing, e ricontrolla la scheda con l’occhio. Ad alcuni giocatori è bastato, ad altri no. Non c’è una percentuale storia affidabile. Se non compare e hai un salvataggio di inizio capitolo, salva la partita attuale in un altro slot prima di provare quello vecchio. Non è confermato un recupero affidabile nei capitoli successivi.</p>'
    body+='<h3>La foto non conta</h3><p>Controlla prima il contatore in Esplorazione. Se la caccia è attiva, sali sul segno di 1010 e usa la Fotocamera del telefono, non WAiNK. Conta solo se arriva la conferma in WhatUp e il numero sale. A Crosstown aspetta il treno dipinto fermo. Se «Apri in Snapmatic» mostra un’immagine diversa, segui il nome ancora in Esplorazione e il punto sulla mappa: in una prova di Rare Thief quattro indizi su cinque rimandavano a un altro murale. Quando la foto conta, il nome sparisce dall’elenco.</p>'
    body+='<h3>Il tastierino non risponde</h3><p>Verifica 5/5 e apri il messaggio finale di 1010 in WhatUp. Poi cerca la serranda a nord di Slator Towing: il tastierino è a destra della porta. Il codice 1010 non sostituisce la caccia. Le note Rockstar della 930.087.001 non indicano una correzione specifica per questo blocco.</p>'
    body+='<h3>Lo slot c’è, ma l’auto non risulta tua</h3><p>Il garage è gratuito. La Cheetah va registrata a parte: nel test di Rare Thief costava 32.750 GTA$. Controlla il prezzo nella tua partita prima di pagare.</p></section>'
    map_points=[]
    for ident in ("southside-map-loophole","southside-map-compliance","southside-map-extraction","southside-map-privatized","southside-map-terms","southside-map-garage"):
        row=SOUTH_MEDIA[ident]
        map_points.append({"name":row["label"],"where":row["where"],"precision":"described"})
    body+=render_interactive_map("Southside Storage e i cinque murales 1010",map_points,
        id_suffix="southside-storage",page_label="guida")
    body+=code_field("1010","Codice Southside Storage")
    body+='<p class="vc-check">Ordine e verifica: usa la fotocamera del telefono, non WAiNK; riapri Progressi → Collezioni dopo ogni foto. Il completamento dei cinque murales dà l’indizio del garage, ma non è richiesto per il 100%.</p>'
    body+=steps(SOUTH_STEPS,
        {2:(6,"https://gtatown.com/locations/1010-mural-1-loophole-architecture-rockridge"),
         3:(70,"https://gtatown.com/locations/1010-mural-2-compliance-theater-downtown"),
         4:(172,"https://gtatown.com/locations/1010-mural-3-extraction-service-downtown"),
         5:(294,"https://gtatown.com/locations/1010-mural-5-privatized-pains-vice-beach-garage"),
         6:(255,"https://gtatown.com/locations/1010-mural-4-terms-and-conditions-crosstown-overpass"),
         7:(323,"https://gtatown.com/locations/1010-murals-reward-cheetah-southside-storage-garage")},
        {2:"southside-map-loophole",3:"southside-map-compliance",4:"southside-map-extraction",
         5:"southside-map-privatized",6:"southside-map-terms",7:"southside-map-garage"})
    sources=[("PowerPyx — guida dei cinque murales",MURALS),
        ("VICE — test del post e tentativi di recupero","https://www.vice.com/en/article/gta-6-1010-murals-locations/"),
        ("Rare Thief — conferme, treno e costo auto","https://rarethief.com/gta-vi-1010-murals-and-free-grotti-cheetah-guide/"),
        ("Rockstar — note 930.087.001","https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s"),
        ("GTA Town — mappa e raccolta 1010", "https://gtatown.com/collectibles/1010-murals"),
        ("GTA Town — Loophole Architecture","https://gtatown.com/locations/1010-mural-1-loophole-architecture-rockridge"),
        ("GTA Town — Compliance Theater","https://gtatown.com/locations/1010-mural-2-compliance-theater-downtown"),
        ("GTA Town — Extraction Service","https://gtatown.com/locations/1010-mural-3-extraction-service-downtown"),
        ("GTA Town — Terms & Conditions","https://gtatown.com/locations/1010-mural-4-terms-and-conditions-crosstown-overpass"),
        ("GTA Town — Privatized Pains","https://gtatown.com/locations/1010-mural-5-privatized-pains-vice-beach-garage"),
        ("GTA Town — Southside e Grotti Cheetah","https://gtatown.com/locations/1010-murals-reward-cheetah-southside-storage-garage"),
        ("GTA Town — licenze dei dati mappa","https://gtatown.com/credits"),
        ("YouTube Help — incorporare video", "https://support.google.com/youtube/answer/171780?hl=en")]
    return body+end(base,sources,
        '<p class="v-rights-note"><strong>Media:</strong> i video vengono caricati dal player YouTube solo su richiesta; non sono state copiate anteprime o schermate. I riferimenti mappa aprono la fonte e sono registrati con il relativo ambito d’uso in <code>editorial_media_registry_v1.json</code>.</p>')
def domestic_body(base):
    body=start(base,"Domestic Timbers: garage gratuito e Raul’s Tempesta","Avvia la catena di Randy nel Capitolo 3; prosegui fino a Collect the Tempesta. Le fonti divergono sul capitolo di sblocco di Dale Mamba.","7 dicembre 2026")
    body+=facts([("Garage","Gratuito, 1 posto"),("Zona","Balsero, Vice City"),("Prerequisito","Delivery Day conclusa, poi messaggio di Randy"),("Capitolo","PowerPyx: 3; non garantito per tutte le progressioni"),("Personaggi","Jason o Lucia"),("Veicolo","Raul’s Tempesta"),("Prezzi indicativi","11.600 GTA$ solo se il gioco propone la registrazione; circa 27.150 GTA$ vendita in buone condizioni")])
    sources=[
        ("PowerPyx · Key Cloner di Randy",CLONER),("PowerPyx · richieste e consegne di Randy",WISH),
        ("PowerPyx · missione Dale Mamba",MAMBA),("PowerPyx · missione Mansion Thrax",THRAX),
        ("PowerPyx · missione Delivery Day",DELIVERY),("PowerPyx · ritiro della Tempesta",COLLECT),
        ("GTABase · scheda e posizione di Domestic Timbers",TEMP_MAP),
        ("Push Square · ritiro e registrazione automatica nella sua prova","https://www.pushsquare.com/guides/gta-6-randys-wish-list-vehicle-locations")]
    body+=render_orientation(base,"domestic-timbers")
    body+='<p class="vc-check">Non vendere la variante speciale per sbaglio. Il trofeo arriva con Delivery Day, non con il ritiro successivo. Nessuna soglia di consegne garantita: segui i messaggi di Randy.</p>'+steps_with_sources(DOMESTIC_STEPS,sources)
    body+='<section><h2>Lista auto e Key Cloner</h2><p>'+internal(base,RANDY,"Posizioni delle auto di Randy e consegne →")+' · '+internal(base,"guide-e-tutorial/key-cloner/","Guida Key Cloner in italiano")+'</p></section>'
    return body+end_with_sources(base,sources)
def story_body(base):
    body=start(base,"Garage gratuiti della storia: Capitoli 2, 4 e 5","Quattro garage assegnati automaticamente dalle missioni principali, per otto posti complessivi secondo le fonti.")
    for ident,name,chapter,mission,area,spots in STORY_ROWS:
        body+='<section class="vc-instructions" id="'+e(ident)+'" data-story-garage="'+e(ident)+'"><h2>'+internal(base,STORY+ident+"/",name)+'</h2><p><strong>'+e(area)+' · '+str(spots)+' '+('posto' if spots==1 else 'posti')+'</strong></p><ol><li><span aria-hidden="true">1</span><div>Completa '+e(mission)+' nel Capitolo '+e(chapter)+'.</div></li><li><span aria-hidden="true">2</span><div>Controlla la nuova proprietà e gli slot disponibili nel menu garage.</div></li></ol><p class="vc-check">Non acquistarlo: è un premio della storia. Nessuna auto speciale inclusa confermata.</p></section>'
    return body+end_with_sources(base,[("PowerPyx — garage storia",GARAGES),("GTABase — proprietà",PROPERTIES)],'<p>Gli otto posti di storia non equivalgono agli otto garage acquistabili del trofeo Little Boxes.</p>')

def pegassi_cheetah(base,sources):
    index=source_index(sources)
    rows=(
        ("Trova il segnaposto viola","Finisci Honest Abe. Poi apri la mappa, seleziona il segnaposto viola della Cheetah e segui il percorso fino a Pegassi Residences, a Tequesta Retreat.",PEGASSI_RAMP),
        ("Scendi a Parking B1","Entra dalla porta principale e prendi l’ascensore di fronte all’ingresso. Se sei in auto, puoi scendere dalla rampa a sinistra dell’ingresso della hall.",None),
        ("Riconosci e ritira l’auto","Al B1 cerca la Grotti Cheetah bianca con le strisce rosse e sali a bordo.",PEGASSI_B1),
    )
    items=[]
    for n,(title,instruction,source) in enumerate(rows,1):
        proof=citation(index,source) if source else citation(index,PEGASSI_B1,"Ascensore")+" "+citation(index,PEGASSI_RAMP,"Rampa")
        items.append('<li data-pegassi-pickup-step="'+str(n)+'"><span aria-hidden="true">'+str(n)+'</span>'
                     '<div><h3>'+e(title)+'</h3><p>'+e(instruction)+' '+proof+'</p></div></li>')
    return ('<section class="vc-instructions" id="'+PEGASSI_PICKUP+'" aria-labelledby="pegassi-pickup-title">'
            '<h2 id="pegassi-pickup-title">Ultimate Edition: come ritirare la Grotti Cheetah al B1</h2>'
            '<p>La ’95 Grotti Cheetah è un bonus dell’Ultimate Edition, non il premio di Operation Savage Glory. '
            +citation(index,ULTIMATE_EDITION)+' Nel Capitolo 5, Honest Abe parte quando esci per la prima volta dall’attico dopo Operation Savage Glory. '
            +citation(index,HONEST_ABE)+'</p><ol>'+''.join(items)+'</ol>'
            '<figure class="g-map-preview" data-pegassi-cheetah-photo style="max-width:480px;margin:1rem 0">'
            '<img src="'+e(base+PEGASSI_PHOTO)+'" width="480" height="270" loading="lazy" decoding="async" '
            'alt="Grotti Cheetah bianca con strisce rosse davanti all’insegna Pegassi South Tower">'
            '<figcaption>Immagine promozionale: © Rockstar Games / Take-Two Interactive. '
            'L’insegna Pegassi South Tower aiuta a riconoscere il complesso; la foto non mostra l’ascensore né il posto auto al B1. '
            +ref(PEGASSI_ART,"Immagini ufficiali Rockstar")+'</figcaption></figure>'
            '<p>Non è la 1010 Cheetah: quella si ottiene con i cinque murales e il codice 1010 a '
            +internal(base,SOUTH,"Southside Storage")+'.</p></section>')


def story_detail(base,row):
    ident,name,chapter,mission,area,spots=row
    map_url="https://www.gtabase.com/gta-6/properties/"+ident+("-station-garage" if ident=="port-gellhorn" else "-garage")
    title=name+" Garage: come sbloccarlo in GTA 6"
    body=start(base,title,"Garage gratuito della storia: "+area+", "+str(spots)+(" posto" if spots==1 else " posti")+".")
    body+=facts([("Capitolo",chapter),("Missione",mission),("Zona",area),("Capienza",str(spots)),("Prezzo","Gratuito: premio della storia")])
    sources=[("PowerPyx · garage gratuiti della storia",GARAGES),("GTABase · posizione del garage",map_url)]
    if ident==PEGASSI:
        body+='<p class="vc-check">Cerchi l’auto bianca e rossa? <a href="#'+PEGASSI_PICKUP+'">Vai al ritiro della Cheetah Ultimate al B1</a>.</p>'
        sources += [("Rockstar Games · bonus Ultimate Edition",ULTIMATE_EDITION),
                    ("PowerPyx · quando inizia Honest Abe",HONEST_ABE),
                    ("PowerPyx · segnaposto viola e rampa",PEGASSI_RAMP),
                    ("Push Square · ingresso, ascensore e parcheggio B1",PEGASSI_B1)]
    result="Compare "+name+" con "+str(spots)+(" posto." if spots==1 else " posti.")
    if ident=="thompson-court":
        mission_ref="https://www.gtabase.com/gta-6/missions/company-cars"
        pin_ref="https://allthings.how/gta-6-company-cars-walkthrough/#how-you-know-company-cars-is-complete"
        map_link="https://fbritoferreira.github.io/gta6/?id=garage-011"
        map_ref="https://github.com/fbritoferreira/gta6"
        capture_ref="https://alcasthq.com/gta-6-garages/#thompson-court-garage"
        walkthrough_ref="https://www.youtube.com/watch?v=jlSCwbYUfpM&t=810s"
        entrance_ref="https://www.youtube.com/watch?v=4Sq6mZ-_zPI&t=704s"
        sources += [("GTABase · passaggi di Company Cars",mission_ref),
                    ("All Things How · messaggio di Valentina e segnaposto del garage",pin_ref),
                    ("Open GTA 6 Maps · progetto e licenza dei dati",map_ref),
                    ("AlcastHQ · schermata del segnaposto nel gioco",capture_ref),
                    ("SNIR · sblocco del garage, 13:30 (in francese)",walkthrough_ref),
                    ("CROWNED · accesso al garage dal vicolo, 11:44",entrance_ref)]
        index=source_index(sources)
        body+='<p class="vc-check"><strong>Sulla mappa:</strong> dopo Company Cars, apri il messaggio di Valentina. Il segnaposto «Thompson Court Garage» indica il garage a Ocean Beach. '+citation(index,pin_ref)+'</p>'
        body+=('<section class="vc-garage-map" data-focused-garage-map="thompson-court" aria-labelledby="thompson-court-map-title">'
               '<h2 id="thompson-court-map-title">Dov’è Thompson Court</h2>'
               '<p><strong>Prima trova Vice Beach:</strong> è la striscia di terra tra la baia e l’Atlantico. '
               'In Ocean Beach, il garage è all’interno, non sul lungomare: circa a nord-ovest di Ocean Beach Liquor secondo la mappa community. '
               +citation(index,map_ref)+'</p>'
               '<div class="vc-focused-map-view">'
               '<svg id="thompson-court-map" viewBox="0 0 780 520" role="img" aria-labelledby="thompson-map-label thompson-map-desc">'
               '<title id="thompson-map-label">Thompson Court Garage nella zona di Ocean Beach</title>'
               '<desc id="thompson-map-desc">A sinistra la baia e i ponti verso Vice Beach; a destra la spiaggia e l’Atlantico. '
               'L’unico pin indica il garage nell’entroterra di Ocean Beach.</desc>'
               '<image width="780" height="520" href="'+e(base+'assets/thompson-ocean-beach-context.svg')+'"/>'
               '<g class="vc-map-geography" aria-hidden="true">'
               '<text x="284" y="185" text-anchor="middle" class="vc-map-water-label">Baia</text>'
               '<text x="626" y="216" class="vc-map-water-label">Atlantico</text>'
               '<text x="437" y="115" text-anchor="middle">Vice Beach</text>'
               '<text x="455" y="401" text-anchor="middle">Ocean Beach</text>'
               '<path d="M75 111v-43m-12 15 12-15 12 15" fill="none" stroke="#fff" stroke-width="4"/>'
               '<text x="75" y="54" text-anchor="middle">N</text></g>'
               '<g data-map-pin="garage-011" transform="translate(470 310)" aria-hidden="true">'
               '<circle r="21" fill="#181925" fill-opacity=".52"/>'
               '<path d="M0 0c-8-12-19-24-19-37a19 19 0 0 1 38 0C19-24 8-12 0 0Z" fill="#ff75bd" stroke="#181925" stroke-width="3"/>'
               '<circle cy="-36" r="6.5" fill="#181925"/></g></svg>'
               '</div><p class="vc-map-place"><span aria-hidden="true"></span> Thompson Court Garage</p>'
               '<div class="vc-map-controls" role="group" aria-label="Vista della mappa di Thompson Court" data-focus-controls hidden>'
               '<button type="button" data-map-view="area" aria-controls="thompson-court-map" aria-pressed="true">Vista zona</button>'
               '<button type="button" data-map-view="detail" aria-controls="thompson-court-map" aria-pressed="false">Vicino al garage</button></div>'
               '<p><strong>Per arrivare:</strong> apri il messaggio di Valentina e imposta il percorso sul pin nel gioco. '
               'La mappa indica l’isolato, non la serranda esatta. '+citation(index,pin_ref)+'</p>'
               '<p>'+ref(map_link,"Apri la mappa completa sul sito originale")+' · '+citation(index,capture_ref,"Vedi il segnaposto nel gioco")+' · '+
               citation(index,entrance_ref,"Vedi l’ingresso nel gioco, 11:44")+'</p>'
               '<small>Dati di Open GTA 6 Map (fbritoferreira), ritagliati e ridisegnati; '
               '<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>. '
               +citation(index,map_ref)+'</small></section>')
        rows=(
            ("Inizia al Y Hotel","Quando compare l’obiettivo di parlare al concierge nel Capitolo 4, vai nella hall e parla con Santino.","Parte la missione Company Cars.",mission_ref),
            ("Scegli le due auto","Da Status Auto Imports scegli un’auto per Lucia e una per Jason. Poi torna al Y Hotel.","La missione si chiude al ritorno in hotel.",mission_ref),
            ("Segui il segnaposto del garage","Apri il messaggio di Valentina e segui il pin Thompson Court Garage. Il garage è un premio della missione, non devi acquistarlo.",result,pin_ref),
        )
    else:
        if ident in MAPS:
            body+=render_orientation(base,ident)
        sources.append(("GTABase · guida allo sblocco dei garage",PROPERTIES))
        index=source_index(sources)
        body+='<p class="vc-check"><strong>Sulla mappa:</strong> a missione conclusa, cerca «'+e(name)+'» tra le proprietà. Per orientarti, confronta la zona con la '+citation(index,map_url,"scheda della posizione")+'.</p>'
        rows=(
            ("Completa la missione","Prosegui la storia fino a "+mission+" nel Capitolo "+chapter+". Completa gli obiettivi indicati dal gioco.","La missione è conclusa.",GARAGES),
            ("Controlla il nuovo garage","Dopo la missione, controlla le proprietà e i posti disponibili. Non acquistare un secondo garage per questo sblocco.",result,map_url),
            ("Conserva i veicoli","Prima di lasciare un’auto speciale, verifica che sia registrata e che esista un posto libero.","Il veicolo risulta registrato e il garage utilizzabile.",PROPERTIES),
        )
    body+=steps_with_sources(rows,sources)
    if ident==PEGASSI:
        body+='<p class="vc-check">I tre posti sono il premio della missione. Questo garage non sostituisce gli otto acquisti del trofeo Little Boxes.</p>'
        body+=pegassi_cheetah(base,sources)
    else:
        body+='<p class="vc-check">Questo garage non sostituisce gli otto acquisti del trofeo Little Boxes. Nessun veicolo speciale incluso risulta confermato dalle fonti consultate.</p>'
    return body+end_with_sources(base,sources,'<p>'+internal(base,STORY,"Tutti i quattro garage della storia")+'</p>')
def pages(base):
    result=[(PATH,"Garage gratuiti GTA VI: sette sblocchi, codici e ricompense","Guida ai garage gratuiti GTA VI: Southside Storage, Domestic Timbers, Del Rio e ricompense della storia. Distinzione Little Boxes.",index_body(base),"CollectionPage"),
            (SOUTH,"Southside Storage GTA VI: 5 murales e 1010 Cheetah","Sblocca il garage di Salton e la 1010 Cheetah: cinque posizioni, codice 1010 e registrazione del veicolo.",south_body(base),"Article"),
            (DOMESTIC,"Domestic Timbers GTA VI: garage e Tempesta di Randy","Catena di Randy dal Key Cloner a Collect the Tempesta: garage gratuito, trofeo e costi indicativi.",domestic_body(base),"Article"),
            (STORY,"Garage gratuiti GTA VI: tutti gli sblocchi della storia","Port Gellhorn, Thompson Court, NE 15th Street e Pegassi Residences: missioni di sblocco e posti.",story_body(base),"Article")]
    result.append((STORE,STORE_TITLE,STORE_DESC,store_body(base),"Article"))
    for row in STORY_ROWS:
        ident,name,chapter,mission,area,spots=row
        result.append((STORY+ident+"/",name+" Garage GTA 6: posizione e sblocco","Garage gratuito in "+area+": completa "+mission+" nel Capitolo "+chapter+". Capienza: "+str(spots)+".",story_detail(base,row),"Article"))
    return result+garage_extra.pages(base)
