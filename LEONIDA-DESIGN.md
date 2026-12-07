# Leonida Editorial & Neo-Noir

## Build e verifica

Eseguire dalla radice del repository con Python 3.12. I nuovi generatori di interfaccia usano la libreria standard; Pillow resta un prerequisito della pipeline media già in uso.

```sh
python -m pip install Pillow
python build_site.py --production
node --check site/assets/ui-core.js
node test_hero_slideshow.js
python -m unittest -q test_leonida_shell_v1 test_cinematic_site test_rockstar_gallery_v1 test_reader_experience test_public_cover_contract_v1 test_internal_link_graph_v1
python -m pip install playwright
python -m playwright install chromium
python test_leonida_shell_v1.py --browser
```

`python build_site.py` senza opzioni mantiene la build di compatibilità. `--production` compone i generatori esistenti, le copertine, gli archivi e il layout finale in `_site/`; non pubblica, non chiama X e non richiede token. Il workflow Pages riusa gli stessi stadi anziché eseguire un secondo build.

## Struttura

- `site/assets/design-system.css`: token chiaro/scuro, shell condivisa, home cinematografica, bento, navigazione mobile, dialoghi e regole responsive di base.
- `site/assets/ui-core.js`: ricerca sul catalogo pubblico già esistente, ricerca da tastiera, navigazione della galleria, hero e conteggio trofei in sola lettura.
- `leonida_shell_v1.py` viene applicato da `sunset_blog_v1.py` a valle di SEO, feed, cover e catalogo. Non aggiunge percorsi né riscrive il sitemap. Non applica la shell ai redirect.
- `cinematic_site.py` usa 32 immagini promozionali ufficiali, con la prima visibile anche senza JS e le successive richieste al bisogno. Il cambio scena attende circa 4,2 secondi, e solo dopo la prima foto visibile può preparare una singola immagine successiva; niente prefetch su risparmio dati. Il conteggio collezionabili e il totale trofei vengono dai dati correnti.
- `rockstar_gallery_v1.py`: le schede restano utilizzabili senza JS. Il lightbox mostra la più grande derivata locale disponibile e rimanda alla raccolta ufficiale per gli originali. Gli originali grezzi non sono replicati o inclusi nel deploy.
- Nessuna migrazione di salvataggi: rimangono i temi, le chiavi e i tracker esistenti. I numeri dei trofei non vengono dedotti dalle card o scritti dal nuovo JS.

Il primo rilascio copre shell, home, raccolta fotografica e stili comuni; le interazioni specialistiche già attive nelle sezioni interne rimangono disponibili. Non attribuisce nuovi preset, ricompense o risultati ai giochi.
