"""Presentation-only enrichment of sourced guides; never invent gameplay steps."""
from copy import deepcopy

SAFE_TITLES = {
    'soldi-facili-capitolo-1': 'Soldi GTA VI: 4 luoghi del Capitolo 1',
    'soldi-2500-three-sheets-liquor': 'Denaro nascosto nel negozio: il percorso',
    'scansionare-veicoli': 'WAiNK: scanner veicoli, tracker e 100%',
    'studiare-animali': 'Studiare gli animali senza cacciarli',
    '70-sfide-100-percento': 'Le sfide da scegliere per il 100%',
    'meditazione-capitolo-1': '18 meditazioni GTA VI: checklist e platino',
    'viaggio-rapido-taxi': 'Viaggiare più in fretta con il taxi',
    'poligoni-concentrazione': 'Poligoni: allenamento e medaglie Oro',
    'registrare-auto-personale': 'Come salvare e registrare un’auto in GTA 6',
    'sportive-randy-posizioni': 'Sportive ricercate: dove cercarle',
    'prima-persona-glitch-ps5': 'Glitch prima persona GTA VI: come attivarlo',
    'jack-of-hearts-36-cards': 'GTA 6: guida alle 36 carte Jack of Hearts',
}
HERO = {
    'soldi-facili-capitolo-1': 'bank-deposit',
    'soldi-2500-three-sheets-liquor': 'bank-phone',
    'scansionare-veicoli': 'traffic',
    'studiare-animali': 'leonida',
    '70-sfide-100-percento': 'vice-city',
    'meditazione-capitolo-1': 'leonida',
    'viaggio-rapido-taxi': 'taxi-phone',
    'poligoni-concentrazione': 'vice-city',
    'registrare-auto-personale': 'save-car',
    'sportive-randy-posizioni': 'register-car',
    'prima-persona-glitch-ps5': 'traffic',
}
# Only step-specific screenshots approved in data/tutorial_photo_review.json
# may appear in a numbered tutorial. Other media remains in source records only.
STEP_MEDIA = {
    # No third-party gameplay photograph may appear inline without a documented
    # reuse permission. This guide links to original photos and video instead.
}

HEADINGS = {
    'soldi-facili-capitolo-1': ['Three Sheets Liquor · Key Lento','Manatee Motel · vicino a Hamlet','Casa su palafitte · Corsair Key','Magazzino · South Vice-Dale'],
    'soldi-2500-three-sheets-liquor': ['Completa il favore di Shirley','Torna con il segnale giallo','Ottieni l’indizio dal pappagallo','Controlla il nascondiglio','Completa l’esplorazione'],
    'registrare-auto-personale': ['Raggiungi Moses a Port Gellhorn','Scansiona le auto con WAiNK','Apri la Montagne XL con lo Slim Jim','Scegli un’auto senza tracker, se necessario','Rivernicia l’auto da Moses','Registra gratis la prima auto','Richiama il mezzo con Scooter Bros'],
    'sportive-randy-posizioni': ['Apri la lista delle richieste','Scegli un modello','Cerca e identifica il veicolo','Consegna da Randy','Sblocca la registrazione Advanced Tracker'],
    'prima-persona-glitch-ps5': ['Proteggi prima i tuoi progressi','Imposta Camera sul touchpad','Entra nell’auto','Apri il telefono','Chiudi e premi il touchpad','Conferma l’effetto e torna alla visuale normale'],
    'scansionare-veicoli': ['Apri WAiNK','Inquadra il mezzo','Scansiona con R1','Leggi il tipo di tracker','Controlla il catalogo'],
    'studiare-animali': ['Seleziona il binocolo','Avvicina l’inquadratura','Studia la specie','Controlla il contatore'],
    '70-sfide-100-percento': ['Apri le sfide','Controlla ciò che manca','Completa prima le altre attività','Raggiungi le due soglie'],
    'meditazione-capitolo-1': ['Prima del Capitolo 2','Segui Lucia sul balcone','Completa il minigioco','Sblocca entrambi i personaggi','Completa gli otto luoghi doppi','Raggiungi la meditazione finale'],
    'viaggio-rapido-taxi': ['Chiama il taxi','Scegli la destinazione','Sali come passeggero','Salta il tragitto'],
    'poligoni-concentrazione': ['Raggiungi un poligono','Acquista il pass','Avvia la prova','Allena la Concentrazione','Completa le medaglie Oro'],
    'jack-of-hearts-36-cards': ['Trova il numero mancante','Segui le cinque sezioni della fonte','Leggi landmark e indizio','Prepara un mezzo solo se richiesto','Conferma i progressi nel menu'],
}
REQUIREMENTS = {
    'soldi-facili-capitolo-1': 'Accesso alle zone del Capitolo 1. Per il luogo sull’acqua serve una barca. Prevedi possibili scontri.',
    'soldi-2500-three-sheets-liquor': 'Completa il favore del rum, poi attendi il segnale giallo dell’indagine. Conserva un salvataggio manuale.',
    'scansionare-veicoli': 'App WAiNK disponibile; ↑ della croce direzionale e R1 sul DualSense. Il Key Cloner per alcune auto arriva nel Capitolo 3.',
    'studiare-animali': 'Binocolo disponibile nella ruota degli oggetti.',
    '70-sfide-100-percento': 'Menu Progressi e sezione Sfide accessibili.',
    'meditazione-capitolo-1': 'Prima occasione a casa di Jason nel Capitolo 1. Dal Capitolo 2, dopo Coffee Break, usa entrambi i personaggi per gli altri luoghi.',
    'viaggio-rapido-taxi': 'Gone Fishing completata, servizio nei Contatti, denaro contante e strada accessibile.',
    'poligoni-concentrazione': 'Accesso a un poligono e pass da 5 GTA$. Le medaglie vanno controllate separatamente dall’allenamento.',
    'jack-of-hearts-36-cards': 'Capitolo minimo e prerequisiti complessivi non documentati. Apri Progressi → Collezioni e verifica la disponibilità nella tua partita.',
}
LOCATIONS = {
    'soldi-facili-capitolo-1': 'Quattro luoghi distinti del Capitolo 1. Le fonti descrivono le zone, senza coordinate GPS esatte verificate.',
    'soldi-2500-three-sheets-liquor': 'Il negozio dell’incarico. Le schermate e i riferimenti sono nel percorso protetto qui sotto.',
    'scansionare-veicoli': 'Davanti al veicolo che vuoi registrare nel catalogo. Non serve una posizione di spawn specifica.',
    'studiare-animali': 'Vicino a un animale visibile attraverso il binocolo.',
    '70-sfide-100-percento': 'Menu Progressi → Sfide, poi l’attività scelta sulla mappa.',
    'meditazione-capitolo-1': 'Primo luogo: balcone della casa di Jason a Key Lento. Gli altri nove luoghi sono elencati nella checklist, con riferimenti geografici verificati.',
    'viaggio-rapido-taxi': 'Telefono → Contatti → Tutti i contatti → Paradise Taxi.',
    'poligoni-concentrazione': 'Griffin Shooting Range oppure Rodgers Ranch. La fonte completa è in fondo.',
    'jack-of-hearts-36-cards': 'Cinque contee. Ogni tappa riporta il landmark e l’indizio della fonte; non abbiamo coordinate GPS verificate.',
}
SUMMARIES = {
    'soldi-facili-capitolo-1': 'Quattro luoghi segnalati da Insider Gaming, con azioni e controlli per ciascuno. Non perdere i soldi passando al Capitolo 2: leggi prima l’avviso.',
    'soldi-2500-three-sheets-liquor': 'Un percorso breve: incarico, retro del negozio e nascondiglio. Passi numerati e fonti consultabili senza immagini fuori contesto.',
    'meditazione-capitolo-1': '18 sessioni in 10 luoghi: 15 bastano per il 100%. Le fonti recenti indicano la prima sessione facoltativa per il trofeo. Video con i minuti e checklist per ogni luogo.',
    'prima-persona-glitch-ps5': 'Chiudi il telefono e premi rapidamente il touchpad impostato su Camera. Community: procedura precedente non riconfermata dopo la patch del 30 novembre; trofei non verificati.',
    'sportive-randy-posizioni': 'Sedici modelli richiesti da Randy: distingui indizi attivati, ricerca libera e registrazione Advanced Tracker dopo Dale Mamba. Nessuno spawn garantito.',
    'registrare-auto-personale': 'Dopo Girl’s Trip, registra gratis la prima auto senza tracker da Moses. Per le auto Standard e Advanced consulta gli sblocchi successivi qui sotto.',
    'jack-of-hearts-36-cards': 'GTA 6: tutte le 36 carte Jack of Hearts in cinque contee, con numero del menu, landmark e indizio per ogni tappa.',
}


# SEO snippets are separate from human-readable guide summaries. Reuse only
# verified guide facts; do not turn an uncertain trophy status into a promise.
SEO_DESCRIPTIONS = {
    'soldi-facili-capitolo-1': 'GTA VI PS5: dove trovare denaro e oggetti in 4 luoghi del Capitolo 1, rischi e precauzioni per non perdere i soldi.',
    'registrare-auto-personale': 'Come salvare auto e veicoli in GTA 6 su PS5: prima registrazione gratis da Moses, Scooter Bros, garage e sblocchi per tracker Standard e Advanced.',
    'scansionare-veicoli': 'GTA VI PS5: scanner WAiNK, tracker No Tracker, Standard e Advanced, comandi DualSense e 200 modelli base da registrare per il 100%.',
    'studiare-animali': 'GTA VI PS5: studia le specie con il binocolo per il completamento al 100%. Scopri i comandi, il controllo dei progressi e le fonti della guida.',
    '70-sfide-100-percento': 'GTA VI 100% su PS5: completa 70 sfide su 80 scegliendo quelle più rapide. Checklist e consigli per ridurre il tempo necessario al platino.',
    'meditazione-capitolo-1': 'GTA 6 PS5: 18 meditazioni in 10 luoghi, checklist per Jason e Lucia, lezione alternativa se salti la prima sessione e requisiti per il 100% e il trofeo.',
    'viaggio-rapido-taxi': 'GTA 6 su PS5: chiama Paradise Taxi, scegli la destinazione e salta i tragitti tra missioni. Procedura, pulsanti e costi documentati.',
    'poligoni-concentrazione': 'GTA VI PS5: allenati ai poligoni di tiro e distingui Concentrazione e medaglie Oro. Controlla le prove richieste per il platino.',
    'prima-persona-glitch-ps5': 'GTA VI PS5: attiva la visuale in prima persona con telefono e touchpad. Procedura DualSense, ripristino e stato trofei incerto.',
    'jack-of-hearts-36-cards': 'GTA 6: guida a tutte le 36 carte Jack of Hearts. Cinque contee, numeri del menu e indizi dei luoghi, con link all’atlante regionale e video opt-in.',
}


def enrich(records):
    result=[]
    for original in records:
        g=deepcopy(original)
        ident=g['id']
        g['safe_title']=SAFE_TITLES.get(ident,g.get('safe_title',g['title']))
        g['hero_media']=HERO.get(ident,'vice-city')
        g['step_media']=STEP_MEDIA.get(ident,{})
        g['step_headings']=HEADINGS.get(ident,[])
        g['requirements']=g.get('requirements') or REQUIREMENTS.get(ident,'Controlla i requisiti nella procedura e nella fonte.')
        g['location']=g.get('location') or LOCATIONS.get(ident,'Segui i riferimenti documentati nella procedura.')
        g['summary']=SUMMARIES.get(ident,g['summary'])
        g['seo_description']=SEO_DESCRIPTIONS.get(ident,g['summary'])
        if not 70 <= len(g['seo_description']) <= 160:
            raise ValueError('Guide SEO description needs a sourced, readable 70-160 char snippet: '+ident)
        g['spoiler']=g.get('spoiler',ident in {'soldi-facili-capitolo-1','soldi-2500-three-sheets-liquor','meditazione-capitolo-1'})
        g['category']=('soldi' if g['tag']=='Soldi' else 'garage' if g['tag']=='Garage' else 'auto' if ident in {'sportive-randy-posizioni','scansionare-veicoli'} else 'inizio')
        g['canonical_path']=g.get('canonical_path') or 'guide-e-tutorial/'+ident+'/'
        if ident in {'soldi-facili-capitolo-1','soldi-2500-three-sheets-liquor'}:
            g['extra_sources']=list(dict.fromkeys([*g.get('extra_sources',[]),
                'https://www.gtabase.com/gta-6/articles/how-to-keep-your-money-safe-in-gta-6',
                'https://gta.tech4gamers.com/gta-6/guides/money-end-of-chapter-1/',
                'https://www.powerpyx.com/gta-6-all-strangers-freaks-side-missions/']))
        if ident=='registrare-auto-personale':
            # The current guide source already covers Moses in Chapter 2.
            # Never overwrite its researched steps and checks with outdated
            # all-Pay-n-Spray instructions from an earlier presentation layer.
            g['extra_sources']=list(dict.fromkeys([*g.get('extra_sources',[]),
                'https://www.powerpyx.com/gta-6-moses-take-a-vehicle-to-moses-walkthrough/',
                'https://www.gtabase.com/gta-6/articles/how-to-unlock-garages-in-gta-6',
                'https://www.gamesradar.com/games/grand-theft-auto/gta-6-personal-vehicles-how-to-register-switch-recover-car/']))
            if len(g.get('steps',[]))<7 or len(g.get('checks',[]))!=len(g['steps']):
                raise ValueError('Car registration steps/checks must include Moses Chapter 2 and later unlocks')
        result.append(g)
    return result
