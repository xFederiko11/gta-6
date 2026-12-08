# Contratto operativo CODEX 01 / CODEX 02 — v1

Europe/Rome. Questo contratto coordina file e prove esistenti, non crea un secondo CMS.

## Proprietà di scrittura

| Proprietario | File / responsabilità |
| --- | --- |
| CODEX 01, branch `codex01/*` | Sito: `data/daily_editorial_queue.json`, testi/guide, `editorial/reviews/production-v1.json`, media originali e relative prove. Bot: `daily-article-social-review-v1.json`, registri specifici di diritti/foto/infografiche, dossier e ricerca. |
| CODEX 02, branch `codex02/*` | Workflow, selezione, distribuzione, `data/publishing-policy-v1.json`, codice publisher e contratto; nessuna modifica editoriale ai fatti di CODEX01. |
| Automazione sito, mantenuta da CODEX 02 | `data/daily_editorial_releases.json` (registrazione dopo QA, non prova pubblica); `data/publication-events-v1.json` (solo dopo verifica HTTP/SEO/media). |
| Automazione bot, mantenuta da CODEX 02 | `.state/editorial-buffer-slots-v1.json` con `entries` e fallback `pending`; `data/publishing-performance-v1.json`. Nessun reset di tentativi/rifiuti/incerti. |

Entrambi possono aggiungere note a BOTX-STATE.md, con fetch tecnico immediatamente prima della scrittura, SHA concorrente e prepend preservando lo storico. Non modificare la sezione dell'altro CODEX. PR separati, QA verde; niente force-push su main. Se il push di prenotazione fallisce, nessuna mutazione Buffer.

## Stati e compatibilità

DISCOVERED = lead/Bozza senza verifica; VERIFYING = In revisione; BLOCKED = prove mancanti/gate fallito/errore/uncertain/rejected, con motivo. READY = contenuto revisionato con fingerprint, fonti e media approvati; la semplice presenza in coda non basta. PUBLISHED_SITE richiede HTTP200, canonical, metadati, copertina e sitemap verificati; il solo registro release non basta. QUEUED_X richiede ID Buffer, stato Scheduled e dueAt coincidente. PUBLISHED_X richiede ricevuta Sent e permalink verificato pubblicamente. `SENT_X_UNVERIFIED` conserva il vecchio Sent senza trasformarlo in visibilità online. Non cambiare i campi legacy, aggiungere la proiezione e le prove.

## Handoff e consumo

CODEX01 prepara le due PR (contenuto sito e approvazione social bot) con lo stesso ID/revisione. Per articoli quotidiani usa gli schemi esistenti: classificazione, revisione originale legata al contenuto, fonte/evidence, copertina JPEG1200×630 e review social con `article_sha256`, `cover_sha256`, `channels:[site,x]`, copy originale senza URL aggiuntivi, finestra di validità e prova specifica dei diritti. Il publisher aggiunge solo un'emoji se il budget lo permette e il link canonico. Mai presupporre licenza da un credito o da una pagina pubblica.

Per aggiornamenti sostanziali di guide già online la review social ha un ID di revisione nuovo, `publication_type:substantial_update`, `substantial_update:true`, `public_path`, `content_selector` semplice (article/main/.classe/#id), `content_sha256` = SHA256 UTF8 di `' '.join(element.stripped_strings)` nel contenuto pubblico approvato, titolo/copy, date e hash cover. I media devono passare il registro foto già esistente o `approved_media_entry` esatto verificabile dal gate infografiche. Una correzione cosmetica non è una revisione sostanziale. Nessun permesso media nuovo deriva da questo schema.

CODEX02 seleziona TUTTI i candidati dovuti che superano i gate, news prima degli evergreen; batch atomico dopo QA, nessun massimo giornaliero. Gli embarghi espliciti `publish_after` restano rispettati. Solo le due vecchie attese introdotte da CODEX02 per i candidati PS5 già revisionati sono rimosse tramite override dei fingerprint esatti nella policy, senza alterare testi o approvazioni. CODEX01 non modifica quella policy: segnala un vero embargo nella sua review/PR.

Dopo deploy, il sito emette eventi nel registro pubblico verificato. Il bot reagisce automaticamente al completamento della QA su push dei suoi handoff (workflow_run, solo main dello stesso repository); attende il registro sito fino a9 minuti, fuori dal lock globale, poi rivalida pagina/media/fonti prima di Buffer. Il ricevitore `repository_dispatch:site-published-v1` è disponibile ma non è una notifica cross-repository già configurata: il GITHUB_TOKEN di un repo non concede scrittura sull'altro. L'accesso a secrets/variables è risultato403 nella sessione. Nessuna nuova credenziale creata o presunta; un eventuale collegamento diretto richiede un'autorizzazione già disponibile, da verificare. Payload di notifica mai fidato come contenuto: si rileggono sempre prove pubbliche e review.

Se l'evento arriva tardi o manca, il ciclo editoriale esistente ogni15 minuti recupera dal registro persistente. GitHub Actions può ritardare: nessun SLA. Il controllo4-orario già esistente resta attivo. Gli slot12/20 diventano obiettivi base, non attese obbligatorie per un nuovo articolo approvato.

## Cadenza e ricevute

Obiettivo5–15 minuti dalla verifica pubblica al Sent quando le condizioni lo consentono. La pianificazione usa customScheduled alla prima opportunità verificata, con granularità5 minuti. Mantiene07–23 Roma, gap globale120 minuti, limiti mobili configurati e evergreen20 ore, comprese prenotazioni future di tutti i publisher e lettura Buffer completa entro i limiti tecnici. Se i gate impediscono la pubblicazione, salva il motivo e lascia il contenuto nel fallback; nessun invio forzato.

Prenotazione/tentativo sono salvati e pushati PRIMA di createPost. Scheduled, Sent, permalink e visibilità sono prove distinte. Nessuna ricreazione dopo attempted/uncertain/rejected; riconciliazione periodica per lo stesso ID. La verifica pubblica usa oEmbed positivo su ID, autore e URL dell'articolo, senza browser o API X a pagamento; un fallimento lascia SENT_X_UNVERIFIED, mai zero post dedotto.

Le metriche in `data/publishing-performance-v1.json` sono perimetro del consumer, non totali dell'account. Il ritardo usa primo controllo pubblico osservato e Buffer sentAt, non il timestamp di inserimento in coda. Valori null = non disponibili. CODEX01 legge queste prove per la selezione; non scrive i ricevimenti o i contatori. Nessuna stima di follower, impressioni, clic o sessioni.

## Mappe native nelle guide e negli articoli

`data/article_maps.json` collega un `map_id` stabile a un articolo e alle sue sezioni, oppure a un permalink di guida/luogo già esistente. `center` e `zoom` sono impostazioni della vista; nella modalità schematica non sono coordinate di gioco. Le aree di Leonida sono un diagramma originale dichiarato non in scala, non confini ufficiali. Le voci `area` e `region` non accettano `coords`: usano aree leggibili, non pin. Un futuro punto `exact` richiede un fondale locale autorizzato nel registro `data/article_map_assets_v1.json`, hash dei byte e prova separata che confermi **proprio** la coppia di coordinate. Anche le aree su raster richiedono un poligono revisionato per quel fondale; le forme illustrative non si sovrappongono a cartografia come fossero misurazioni.

Usare per le miniature solo le derivate del manifest Rockstar già approvate per la sezione: sono promozionali e non provano il punto in gioco. Nessuna licenza deriva automaticamente dall'attribuzione. Le mappe esterne aperte dal lettore devono usare voci verificate di `data/map_external_permalinks_v1.json` e riportare la loro precisione e il credito. Nessun iframe, tile remoto, API a pagamento o richiesta a provider cartografici nel componente nativo. Il vecchio pannello esterno resta facoltativo ove già presente. Per migrare una pagina con mappa esistente, togliere il pannello precedente nella stessa PR: il build non accetta due mappe sovrapposte per una nuova registrazione.

Prima della merge: costruire il sito, eseguire `python -m unittest -q test_interactive_article_maps test_interactive_article_maps_v1 test_curated_map_permalinks_v1` e la prova Chromium `python test_interactive_article_maps.py --browser`. Verificare che i nuovi asset si carichino solo nell'articolo registrato, che lista e link funzionino senza JS o senza Leaflet, che i link interni esistano nell'output e che i consueti gate SEO/media restino verdi. Una mappa non autorizza o accoda un post X.

## Articoli Community e Working

Il radar del bot propone piste, non pubblica. Per un articolo nuovo si usa la coda esistente: stato `Community` o `Working`, campo `reliability` con una lista di verifiche, revisione di originalità sull'esatto candidato, fonti e media approvati come sempre. Non serve un comunicato ufficiale per questi due stati. Per i post social ammessi il revisore registra permalink, data e passaggio controllato; il deploy non tenta di aggirare login o limiti delle piattaforme.

- `community`: `date`, `note`, `sources`, `claim_id`, due `reports` con `url`, `author_id`, `origin_id`, `claim_id` e `firsthand:true`, più `signal` con `kind`, `value`, `observed_utc`, `url`. Portare solo le due fonti indipendenti scelte per lo stesso fatto e un contatore osservato su uno di quei permalink. Soglie: **50 visualizzazioni oppure 10 interazioni** sullo stesso post originale. Si sommano solo repost, commenti e like, una volta per tipo (3 + 5 + 2 è valido). Il segnale aggregato usa `kind:interactions` e include `components` con tipo, valore, URL e data di ogni dato osservato; la data del totale è la più vecchia inclusa. `count_type:at_least` distingue un minimo osservato da un conteggio esatto. Non si sommano post o visualizzazioni. Le metriche mancanti restano sconosciute.
- `working`: `date`, `note`, `sources` e `test` con `platform`, `version` numerica esatta del gioco, `steps`, `outcome`, `evidence_url`. Senza prova documentata non etichettare il metodo come funzionante. Una patch GTA VI successiva documentata per la stessa console fa apparire **Da ricontrollare**, non “Corretto”. L'aggiornamento firmware PS5 non è una patch del gioco.
- `official`: citare una fonte primaria che confermi **proprio** il fatto indicato. Riscontri discordanti vanno in `recheck` con una nota; non si sceglie la testimonianza più popolare.

Per aggiornare un articolo quotidiano già online, aggiungere una riga di verifica sotto il suo percorso in `data/article-reliability-v1.json`. Le nuove citazioni devono essere dichiarate in `source_labels` (URL → nome) e in `sources`; appaiono tra le fonti della pagina. Nel testo della nota spiegare che cosa cambia e quali limiti restano; se una procedura del testo è superata, correggerla nello stesso intervento. Il badge, l'archivio e la data di modifica si aggiornano, ma URL, data di pubblicazione, copertina e ricevute rimangono invariati. Nessun aggiornamento scatena da solo un post X: è ancora necessaria la revisione social dedicata.

## Media editoriali nelle guide

- La ricerca dei media deve partire da ciò che aiuta a capire il passaggio, non dal dominio del sito: press kit e asset ufficiali (Xbox, PlayStation, Rockstar e gli altri editori), licenze aperte o pubblico dominio, catture proprie o autorizzate. Un'immagine esterna non si scarta solo perché esterna. Non trattare però il credito o l'assenza di monetizzazione come permesso automaticamente esteso a tutto un sito.
- Registra il permesso pertinente alla singola risorsa. Se un'immagine non è chiaramente riutilizzabile, conserva il collegamento o il player ufficiale dove consentito e cerca un'alternativa; la guida verificata esce anche senza foto. Non usare foto decorative al posto di un'indicazione visiva né materiale promozionale come prova di gioco.
- Per le immagini in linea delle guide quotidiane usa `data/editorial_inline_media_v1.json`: articolo, passo, file WebP locale e digest, dimensioni, alt, breve didascalia, autore, fonte, condizioni del riuso e modifiche. Un'immagine nel corpo non cambia la copertina, il fingerprint dell'articolo, il registro di pubblicazione o le approvazioni per X. Il primo esempio è la console nel passo Remote Play della guida Xbox; non è uno screenshot del menu.
