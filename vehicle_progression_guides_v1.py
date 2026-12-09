"""Two independent, source-reviewed legitimate gameplay articles."""
from html import escape
from garage_guides_v1 import facts, steps, internal, ref
from interactive_article_maps_v1 import render_vehicle_map

CLONER="guide-e-tutorial/key-cloner/"
SELL="guide-e-tutorial/vendere-veicoli/"
P_CLONER="https://www.powerpyx.com/gta-6-how-to-get-key-cloner/"
P_MISSION="https://www.powerpyx.com/gta-6-clonin-keys-makin-gs-steal-the-zorrusso-for-randy-walkthrough"
G_CLONER="https://www.gtabase.com/gta-6/articles/how-to-get-key-cloner-in-gta-6-to-steal-keyless-cars"
G_SELL="https://www.gtabase.com/gta-6/articles/how-to-sell-cars-and-other-vehicles-in-gta-6"
P_MONEY="https://www.powerpyx.com/gta-6-money-guide-how-to-get-money-fast/"
STANIER_PS5="https://howtovideogame.com/gta-6-sell-55-stanier/"
VINTAGE_ROCKSTAR="https://www.rockstargames.com/VI/add-ons/vintage-vice-city"
G_MISSION="https://www.gtabase.com/gta-6/missions/steal-the-zorrusso-for-randy"
G_COMPANION="https://www.gta-companion.com/guides/key-cloner"
# Public indexed creator description checked 28 November 2026.
# Source-hosted player only; no frame, thumbnail or timestamp claim.
CLONER_VIDEO_ID="9yBG8atjQs0"
CLONER_VIDEO="https://www.youtube.com/watch?v="+CLONER_VIDEO_ID

def cloner_video():
    return ('<aside class="v-step-video" data-cloner-video="perfect-score" '
            'data-step-video-id="'+CLONER_VIDEO_ID+'" data-step-video-seconds="0">'
            '<button type="button" class="v-step-video-open" data-step-video-open hidden>'
            '<span class="v-step-video-play" aria-hidden="true">▶</span>'
            '<span><strong>Guarda la missione nel video originale</strong>'
            '<small>Perfect Score · Key Cloner · spoiler Capitolo 3</small></span></button>'
            '<div class="v-step-video-slot" data-step-video-slot aria-live="polite"></div>'
            '<p class="v-step-video-note">'+ref(CLONER_VIDEO,"Apri il video originale su YouTube ↗")+
            '<br>La descrizione del creator presenta la missione completa. Riproduzione e singoli '
            'fotogrammi non verificati indipendentemente; nessun minuto specifico accertato. '
            'Per il modello del veicolo fa fede l’obiettivo nel gioco. Il player si carica solo su richiesta.</p></aside>')

ARTICLES=(
 (CLONER,"Key Cloner GTA 6: come sbloccarlo e rubare auto senza chiave",
  "Nel Capitolo 3 completa la missione di Randy: installazione sul telefono, Granforma Zorrusso, minigioco e consegna."),
 (SELL,"Come vendere auto e veicoli in GTA 6: Moses, Randy e Pay ’n’ Spray",
  "Quando si sblocca la vendita, dove andare e quali tracker impediscono di vendere un veicolo: guida legittima per PS5."),
)
def start(base,title,desc):
    return ('<article class="vc-article" data-legit-guide><nav class="vc-crumb" aria-label="Percorso">'+
            internal(base,"guide-e-tutorial/","Guide e tutorial")+'</nav><section class="vc-article-hero"><span class="vc-eyebrow">GTA VI · GUIDA LEGITTIMA · PS5 / PS5 PRO</span><h1>'+escape(title)+'</h1><p>'+escape(desc)+'</p><p>Fonti indipendenti consultate il 27 novembre 2026. Possibili spoiler di missione; versione della patch e prova diretta non accertate.</p></section>')
def finish(base,refs,related):
    return ('<section class="vc-source"><h2>Fonti e immagini originali</h2>'+''.join(ref(u,n+" ↗") for n,u in refs)+
            '<p>Le schermate e le mappe delle guide sono consultabili presso i rispettivi autori. Nessuna copia di screenshot, video o coordinate non verificate.</p></section><nav class="vc-related" aria-label="Guide correlate"><h2>Continua con</h2>'+
            ''.join(internal(base,p,n) for n,p in related)+'</nav></article>')
def cloner_body(base):
    body=start(base,*ARTICLES[0][1:])
    body+=facts([("Prerequisito","Capitolo 3, dopo Crosstown Traffic"),("Missione","Clonin’ Keys, Makin’ GS"),("Luogo","Hathaway Apartments, Ocean Beach"),("Risultato","Key Cloner sul telefono e lista di Randy"),("Ricompensa documentata","21.250 GTA$ + 10.000 GTA$ se l’auto è in buone condizioni (PowerPyx)")])
    body+=render_vehicle_map(CLONER)
    body+=cloner_video()
    body+=steps((
      ("Raggiungi il parcheggio","Segui il segnale della missione fino agli Hathaway Apartments ed entra nell’area di parcheggio indicata.","Inizia l’incarico per Randy.",P_MISSION),
      ("Installa Key Cloner","Chiama Randy quando il gioco lo richiede. Apri il telefono, scegli l’installazione del Key Cloner e attendi la conferma.","L’app è disponibile; lo sblocco riguarda Jason e Lucia.",P_CLONER),
      ("Trova la Granforma Zorrusso","Cerca l’auto indicata al piano terra, sul lato est del parcheggio.","Il modello corrisponde all’obiettivo.",G_MISSION),
      ("Clona la chiave","Avvicinati all’auto, attiva il Key Cloner e segui il minigioco con lo stick destro quando il segnale è rosa.","Il gioco conferma l’apertura; puoi entrare.",G_CLONER),
      ("Consegna la Zorrusso","Segui la destinazione del concessionario. Se il simbolo rosso del tracker si riempie, il gioco segnala la tua posizione alla polizia; il simbolo diventa grigio vicino alla consegna. Completa l’obiettivo senza danneggiare l’auto.","Randy accetta la consegna.",P_MISSION),
      ("Controlla la lista","Parla con Randy e verifica la disponibilità delle richieste successive nel menu.","Key Cloner resta disponibile e puoi consultare Randy’s Wish List.",G_COMPANION),
    ))
    body+='<p class="vc-check">Lo sblocco del Key Cloner è previsto dalla storia. Il trofeo Supply &amp; Demand richiede la successiva catena di Randy, non la sola installazione. Non confondere accesso all’auto con registrazione o vendita.</p>'
    return body+finish(base,[("PowerPyx — Key Cloner",P_CLONER),("PowerPyx — missione",P_MISSION),("GTABase — sblocco",G_CLONER),("GTA Companion",G_COMPANION),("Perfect Score — video originale",CLONER_VIDEO)],[("Vendere veicoli",SELL),("Lista di Randy","guide-e-tutorial/sportive-randy-posizioni/"),("Domestic Timbers","garage-gratuiti/domestic-timbers/"),("Scanner WAiNK","guide-e-tutorial/scansionare-veicoli/")])
def sell_body(base):
    body=start(base,*ARTICLES[1][1:])
    body+=facts([("Capitolo 2","Moses, dopo Girls’ Trip: veicoli senza tracker"),("Capitolo 3","Pay ’n’ Spray dopo Welcome to Vice City: tracker standard"),("Auto avanzate","Randy, dopo Key Cloner; vendita generica dopo Dale Mamba e notifica; capitolo discusso"),("Ricavo","Dipende dal veicolo e dalle condizioni; controlla il prezzo in gioco")])
    body+=steps((
      ("Scansiona il veicolo","Apri WAiNK e controlla il tipo di tracker prima di scegliere il punto vendita.","Sai se il veicolo è senza tracker, standard o avanzato.",G_SELL),
      ("Vendi a Moses","Dopo lo sblocco nel Capitolo 2, porta un veicolo senza tracker da Moses e usa la voce di vendita nel dialogo.","Verifica che il pagamento sia accreditato.",G_SELL),
      ("Usa Pay ’n’ Spray","Dopo Welcome to Vice City, cerca il servizio Vendita nell’officina. Per i tracker standard controlla che l’opzione sia disponibile.","Il menu propone il prezzo; conferma soltanto se vuoi cedere l’auto.",G_SELL),
      ("Segui Randy per le auto di fascia alta","Sblocca Key Cloner e consegna le auto richieste. Per vendere genericamente quelle con tracker avanzato, PowerPyx colloca Dale Mamba nel Capitolo 3 dopo alcune consegne, mentre GTABase indica Photo/Shoot nel Capitolo 4. Segui il contatto effettivo di Randy e, dopo la consegna della Mamba GT, aspetta la notifica di sblocco. Non garantiamo il capitolo.","Il servizio di vendita accetta la categoria; non dare per scontato un numero fisso di consegne.",G_SELL),
      ("Gestisci il limite e la collezione","Se il gioco blocca ulteriori vendite, attendi un nuovo giorno di gioco. Conserva prima le varianti rare che desideri registrare.","Controlla saldo, garage e disponibilità del servizio prima di ripetere.",P_MONEY),
    )).replace("Come sbloccarlo:","Come vendere:").replace('data-garage-step=','data-legit-step=')
    body+=(
        '<section class="vc-source" id="stanier-bonus"><h2>Perché non riesci a vendere la ’55 Stanier?</h2>'
        '<p>Se stai usando la <strong>’55 Vapid Stanier del Vintage Vice City Pack</strong>, non è il tracker: '
        'nelle catture PS5 di How to Video Game, al Pay ’n’ Spray di Ocean Beach, la voce Vendita ha il lucchetto. '
        'Anche nella scheda Veicoli in deposito compare «Can’t sell bonus vehicles».</p>'
        '<p>Se ti serve spazio, controlla il '+internal(base,"articoli/tutti-i-garage-gta-6/#shore-court","garage Shore Court del pacchetto")+
        '. Non cercare di liberare un posto vendendo questa Stanier. Il riscontro non riguarda le Stanier normali '
        'né dimostra cosa succede su una patch successiva.</p>'+ref(STANIER_PS5,"Guarda i due menu nelle schermate originali ↗")+'</section>')
    body+='<p class="vc-check">Non vendere auto speciali potenzialmente mancabili se vuoi collezionarle. La vendita non equivale a registrare un’auto. Aerei e imbarcazioni non rientrano nel servizio descritto. Nessun glitch o ricavo garantito.</p>'
    return body+finish(base,[("GTABase — vendita e tracker",G_SELL),("PowerPyx — guadagni",P_MONEY),("How to Video Game — verifica della Stanier su PS5",STANIER_PS5),("Rockstar — Stanier e garage Shore Court",VINTAGE_ROCKSTAR)],[("Sbloccare Key Cloner",CLONER),("Scanner WAiNK","guide-e-tutorial/scansionare-veicoli/"),("Registrare un veicolo","salvare-auto/"),("Garage gratuiti","garage-gratuiti/")])
def pages(base):
    for (path,title,desc),renderer in zip(ARTICLES,(cloner_body,sell_body)):
        yield path,title,desc,renderer(base)

def links(base):
    return '<section class="vc-related" aria-label="Guide per auto e guadagni"><h2>Altre guide legittime</h2>'+''.join(internal(base,path,title) for path,title,_ in ARTICLES)+'</section>'
