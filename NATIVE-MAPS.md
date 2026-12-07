# Atlante nativo di Leonida (fase pilota)

## File e flusso

| File | Responsabilità |
| --- | --- |
| `data/article_maps.json` | Profili della mappa con ID dell'articolo, inquadratura, luoghi, precisione, fonte, foto e link. Le forme sono in un riquadro di disegno separato, non in uno spazio di coordinate GTA VI. |
| `data/article_map_assets_v1.json` | Registro dei fondali WebP locali e delle eventuali coordinate o forme revisionate. Inizia vuoto: oggi non serve un raster. |
| `native_article_maps_v1.py` | Validazione, schema SVG non in scala, elenco utile anche senza JS, payload JSON e verifica dei permalink emessi. |
| `interactive_article_maps_v1.py` | Facciata comune: continua a offrire i pannelli esterni su consenso dove usati, e aggiunge le mappe native registrate. |
| `editorial_articles.py`, `build_visual_site.py`, `build_site.py` | Inseriscono il componente una volta sulla rotta registrata. Nell'articolo è dopo l'introduzione e l'indice, con link dalle tappe. Gli asset partono solo nelle pagine con il componente. |
| `site/assets/native-leonida-map-v1.css`, `site/assets/native-leonida-map-v1.js` | 65/35 a schermo grande; mappa e lista a scorrimento su mobile; SVG stabile, focus bidirezionale, zoom e fallback. Foglio e script Leaflet arrivano quando la mappa entra in vista o al primo gesto. |
| `site/assets/vendor/leaflet-1.9.4/` | Leaflet 1.9.4 distribuzione ufficiale, BSD-2-Clause, source map e asset del pacchetto. Nessun CDN a runtime. |
| `test_interactive_article_maps.py`, workflow Pages, contratto | Controlli su precisione, asset, link, lazy loading, focus, layout e fallback. |

Per aggiungere un articolo illustrato, usa il suo `id` esatto in `data/articles.json`, la rotta canonica e, per ogni tappa, il relativo `section_id` e lo stesso nome file del manifest. Una mappa per una guida o scheda luogo già costruita ha `article_id: null` e `section_id: null`; aggiungi la sua rotta e verifica il build. Se c'è già un pannello mappa, migralo esplicitamente invece di sovrapporre i due.

Il diagramma della prima mappa non misura distanze, confini o posizione dello scatto. La coppia `center` centra il disegno; `coords` è vietato per macro-aree. Il raster opzionale richiede un file sotto `site/assets/maps/`, SHA-256, licenza collegata e prova per ciascun punto preciso o poligono su raster. La CSS e Leaflet non trasformano una foto in prova cartografica.

Leaflet upstream: [tag v1.9.4](https://github.com/Leaflet/Leaflet/releases/tag/v1.9.4) e [CRS.Simple](https://leafletjs.com/examples-v1/crs-simple/crs-simple.html). Tarball npm SHA-256 `84c65a256e50657896f54c33bd857b6849ebe94c817803be818bf32a3dde0b77`; `leaflet.js` SHA-256 `db49d009c841f5ca34a888c96511ae936fd9f5533e90d8b2c4d57596f4e5641a`; `leaflet.css` SHA-256 `a7837102824184820dfa198d1ebcd109ff6d0ff9a2672a074b9a1b4d147d04c6`. Il loader verifica l'integrità dei due asset runtime. Non cambiare la versione o le impronte senza rinnovare la verifica. Il CSS ufficiale usa CRLF: conserva i byte originali con gli attributi Git e con upload binario. Il test confronta entrambe le impronte nel checkout e nell’output.

## Comandi

Dalla radice del repository, con Python 3.12:

```sh
python -m pip install Pillow
python build_site.py                        # build base di compatibilità
python reader_experience.py --build          # build visivo con articoli e mappe
GTA6_FETCH_ROCKSTAR_ART=false python social_cards_v2.py
python editorial_feed_v1.py
python article_chronology_v1.py
python sunset_blog_v1.py build
python media_quality_v1.py
python -m unittest -q test_interactive_article_maps test_interactive_article_maps_v1 test_curated_map_permalinks_v1 test_editorial_articles test_public_cover_contract_v1 test_internal_link_graph_v1
node --check site/assets/native-leonida-map-v1.js
python -m pip install playwright
python -m playwright install chromium
python test_interactive_article_maps.py --browser
```

Dopo l'integrazione del redesign, `python build_site.py --production` esegue il build completo in un solo passo. Le dipendenze documentate sono di build/test: la mappa dell’atlante non contatta servizi esterni. Le mappe operative caricano le tessere dall’host del progetto originale, separatamente dalla carta panoramica.

I test controllano asset condizionali, assenza di 404 locali nel percorso testato, geometria stabile, lettura senza JS, e fallimento gestito del vendor. Non sono un punteggio Lighthouse o una garanzia per tutti i dispositivi.

## Carta geografica di Leonida

L'articolo pilota ora mostra costa, isole e strade, non il diagramma
originale. Le zone sono finestre di orientamento: tre inviluppi ricavati
dagli anelli dei distretti e tre aree ampie intorno a un luogo denominato
nella fonte. Non sono confini ufficiali, né prove della posizione delle foto.
La ricerca locale filtra le sei tappe dell'articolo, non l'intero mondo di gioco.
Le mappe complete citate dal lettore sono link, non vengono incorporate.

La carta originale di GTA VI Italia è disegnata con i dati cartografici aperti
di [Open GTA 6 Map](https://github.com/fbritoferreira/gta6/tree/912310a6f6d29a2c3e7480da03c0372f0767b1e3)
(fbritoferreira e contributori, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
Usiamo le geometrie vettoriali di costa e strade, non il poster Rockstar, immagini
estratte dal gioco o tile delle mappe di altri siti. Le geometrie sono ritagliate
e ridisegnate nei nostri colori. Licenza, versione e impronte sono nel registro asset.
La preview leggera funziona senza script; il dettaglio viene chiesto quando si
ingrandisce (mai se il browser dichiara il risparmio dati).

Per rigenerare gli asset con Pillow, da un checkout Git della fonte aperta
che contenga lo SHA documentato: `python tools/render_leonida_geography.py /path/to/gta6-open`.
La normale build non scarica asset e non dipende da Pillow per la nuova mappa.

### Pilota nella guida: Del Rio Boulevard

Nella scheda della Growler, la base carica direttamente le
[tessere originali documentate](https://github.com/fbritoferreira/gta6#use-the-data)
di Open GTA 6 Map, senza copie, ritagli o ridisegni. La richiesta non
scarica le categorie o le icone del progetto. Il nostro SVG azzurro indica
il cortile di garage-016 (481.4375, 468.875), non la serranda o il tastierino.
Le icone chiare sono riservate agli alloggi e ai garage di Jason e Lucia
ottenuti nella storia. Non compaiono negozi, garage da comprare o bonus di
edizione; il garage-obiettivo resta azzurro. Pegassi è un solo riferimento
nel panorama: il garage ha un suo punto quando ci si avvicina. Coordinate
come da revisione indicata, in CRS.Simple (latitudine = -y). All’apertura e
con «Centra» si torna allo zoom minimo. I tasti +/− sono sulla mappa; su
touch funziona anche il gesto a due dita e con il mouse la rotellina parte
dopo un clic. Le indicazioni e il link originale restano disponibili anche
senza tessere.
La mappa non invia il referrer alle richieste delle tessere. Il test CI
usa una fixture per le richieste esterne; usa OPEN_GTA_LIVE_TILES=1 per provarle
con immagini originali. Nessun'altra guida cambia.

### Pilota con una mappa per passaggio: Southside Storage

La guida conserva le istruzioni e i filmati originali. I cinque murales e il
garage hanno ognuno una mappa inline, con dati dal registro
`southside_step_maps_v1.py` e ID di ancoraggio propri; l’indice punta alle tappe.
Non ci sono mappe per l’attivazione in Snapmatic o per la registrazione auto.
Il pin del murale orienta ma non pretende di segnare il punto di scatto.
Ogni mappa conserva il link originale anche senza JavaScript, parte allo
zoom minimo e viene inizializzata quando entra vicino alla finestra. Leaflet
e gli asset comuni vengono inclusi una volta per pagina. La legenda indica
solo l’obiettivo e i tipi di riferimenti di storia mostrati nella tappa.

## Mappe nei passaggi delle guide

Il registro `data/step_map_points_v1.json` collega permalink, numero del
passaggio, testo di conferma e ID nella revisione dichiarata di Open GTA 6 Map.
Ogni scheda conserva le direzioni e il link originale. Il componente
`step_guide_maps_v1.py` non accetta zone o coordinate approssimate come pin:
`exact` identifica un oggetto o luogo puntuale, `place` identifica un edificio,
complesso o pontile documentato, non la porta, l'oggetto o il punto di spawn.
Ogni riga deve avere una fonte indipendente per la corrispondenza con l’azione.
Le verifiche sul build segnalano tappe spostate, ID doppi e assenza di asset.

Si riusano le tessere originali senza scaricare il catalogo dei POI a runtime.
Si parte a zoom 2 e si torna lì con **Centra**; ogni mappa si attiva vicino
alla vista, ha un solo obiettivo, eventuali riferimenti di storia non
sovrapposti, e una legenda coerente. Su touch non compare la riga di aiuto
desktop. Fonti e indicazioni restano usabili anche se le tessere non arrivano.
Nei percorsi con spoiler la mappa resta dentro il pannello che li protegge.

Non applicare questo registro indiscriminatamente a news, checklist,
macro-regioni, spawn variabili o a un percorso che ha solo un link di categoria.
Sul Transgressor l’ordine sud → nord della guida è 003, 001, 002, non
l'ordine del catalogo. Non aggiungere un pin per il ripristino dell'auto senza
riscontro sul luogo preciso. Nei quattro luoghi facili del Capitolo 1, Three
Sheets e Manatee sono punti dell'edificio; le altre due tappe restano
descritte finché non si può verificare un pin specifico.
