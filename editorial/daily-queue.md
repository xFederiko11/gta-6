# Coda editoriale del sito

Il workflow Pages legge `data/daily_editorial_queue.json` durante le esecuzioni pianificate. Seleziona al massimo un articolo al giorno, con data Europe/Rome, privilegiando argomenti diversi da quelli appena pubblicati e le domande della community. I push ricostruiscono gli articoli già registrati. Le PR interne con modifiche al selettore o alla coda generano un’anteprima CI senza scritture o deploy. La coda e le prove sono consultabili nel repository pubblico e non entrano in Pages.

## Dati richiesti

| Campo | Dato |
| --- | --- |
| `id`, `topic` | Slug distintivo dell'articolo e slug stabile del tema |
| `kind`, `category`, `status` | `news` per News e patch, `evergreen` per guide e approfondimenti. Solo `Ufficiale` e `Verificata` accedono alla pubblicazione |
| `title`, `description`, `answer`, `value` | Testo originale in italiano, risposta immediata e utilità specifica rispetto agli articoli esistenti |
| `reviewer`, `verified` | Revisore e data ISO della verifica editoriale |
| `sections` | Almeno due oggetti con `title` e `text` in testo semplice |
| `procedure` | Per i tutorial, `where`, `requirements`, `result`, `warnings`, `done` e `steps`. Ogni passaggio contiene `action` e `check` |
| `sources` | URL HTTPS finale senza redirect, `name`, `date` della fonte (null per documentazione senza data) e breve `evidence` riscontrabile nell'HTML. Il primo URL identifica la notizia. I contenuti verificati richiedono due fonti indipendenti |
| `community` | Facoltativo. URL del post pubblico originale e testo della `question` riscontrabile direttamente. Una domanda è un segnale d'interesse, non una conferma |
| `related`, `tags` | Percorsi canonici del catalogo e ID dei tag già definiti sul sito |
| `cover` | `alt`, `credit`, `source`, `rights` con riferimento alla prova, `scope: site-ongoing`, `kind` originale o gameplay approvato, `review_by`, `sha256`. I byte esatti si trovano in `editorial/media/<id>.jpg`, JPEG 1200 × 630 |

Un record senza verifica rimane in coda. L'esecuzione registra il motivo del blocco e prova il candidato successivo. I passaggi nelle fonti e l'integrità della copertina sono controllati di nuovo alla selezione. Le verifiche non sostituiscono la revisione del testo o del diritto di riuso. L'importazione diretta dei segnali di ricerca resta separata dalla coda revisionata.

Quando il browser e i controlli Pages passano, la pipeline registra la versione esatta del candidato in `data/daily_editorial_releases.json` con un commit fast-forward. Il deploy usa l'artefatto già verificato. Se il deploy fallisce dopo il commit, il successivo build ricostruisce l'articolo dal registro. L'esito di pubblicazione richiede pagina e sitemap via HTTPS e copertina pubblica con SHA-256 coincidente. Una coda vuota lascia operativi i deploy ordinari.
