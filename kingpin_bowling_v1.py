"""Kingpin Bowling trophy walkthrough; published playthrough references, not an in-game test."""
from html import escape

from step_guide_maps_v1 import render_for as render_step_map
from watch_guide_links_v1 import BOWLING, BOWLING_WATCH_ID, more_watches


PATH = BOWLING
POWERPYX = "https://www.powerpyx.com/gta-6-hit-kingpin-bowling-walkthrough/"
PUSH_SQUARE = "https://www.pushsquare.com/guides/gta-6-lets-go-bowling-trophy-walkthrough"
VIDEO_CONTEXT = "https://vicecity.forum/en/guides/kingpin-bowling-three-valuables"
WATCH_VIDEO = "https://www.youtube.com/watch?v=-GkijbKtHGU&t=76s"

STEPS = (
    ("Raggiungi il Kingpin Bowling",
     "A Port Gellhorn, cerca Kingpin Bowling sul lungomare, poco a sud dell’officina di Moses. "
     "L’incarico facoltativo si apre nel Capitolo 2, dopo Coffee Break.",
     "Prima di entrare, verifica che sulla mappa sia disponibile l’operazione Hit Kingpin Bowling."),
    ("Prendi l’orologio sul tavolino",
     "Dentro il bowling, entra nell’ufficio a sud-est e cerca sul tavolino il Crowex Octane ‘Orca’. "
     "È sia un orologio di lusso da collezione sia uno dei tre preziosi del trofeo.",
     "Verifica il nome dell’orologio e che aumenti il contatore dei preziosi."),
    ("Raccogli il Gutterball Moreland 850",
     "Sul lato est della sala, cerca il tavolo da biliardo verde e raccogli il Gutterball Moreland 850.",
     "Aspetta la notifica di raccolta: avvicinarsi al tavolo non basta."),
    ("Svuota la cassaforte",
     "In fondo alla sala, passa dalla porta Staff Only sul lato est e cerca la cassaforte nella stanzetta a sinistra. "
     "Aprila seguendo le indicazioni del gioco e raccogli il contenuto.",
     "Prima di uscire, verifica di aver preso tutti e tre i preziosi."),
    ("Allontanati e controlla il trofeo",
     "Esci dal bowling e semina la polizia. Il trofeo può apparire solo dopo che ti sei allontanato, "
     "non subito al terzo oggetto.",
     "Se avevi saltato un prezioso, ricontrolla la mappa nel Capitolo 3: secondo PowerPyx l’operazione "
     "può ricomparire dopo un’attesa in gioco. Quando torna disponibile, cerca soltanto ciò che ti manca."),
)


def link(url, label):
    return f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'


def render(url):
    parts = ['<div class="tg-guidance" id="kingpin-tutorial" data-kingpin-tutorial>',
             '<strong>COME FARLO · CONSIGLIO DOCUMENTATO</strong>',
             '<p>Recupera tre preziosi e poi scappa: l’orologio da solo non sblocca il trofeo.</p>',
             '<ol class="tg-linear-steps">']
    for number, (title, action, check) in enumerate(STEPS, 1):
        anchor = f' id="{BOWLING_WATCH_ID}"' if number == 2 else ""
        parts.append(f'<li data-trophy-step="{number}"{anchor}><h3>{escape(title)}</h3><p>{escape(action)}</p>')
        parts.append(render_step_map(PATH, number, action))
        if number == 2:
            parts.append('<p>' + link(WATCH_VIDEO, "Guarda il ritiro dell’orologio a 1:16 · 360GameTV ↗") + '</p>')
        parts.append(f'<p><b>Controllo:</b> {escape(check)}</p>')
        if number == 2:
            parts.append(more_watches(url))
        parts.append('</li>')
    parts.append('</ol></div>')
    return "".join(parts)


def sources():
    return ('<ul><li>' + link(POWERPYX, "PowerPyx · missione, tre preziosi e recupero nel Capitolo 3 ↗")
            + '</li><li>' + link(PUSH_SQUARE, "Push Square · schermate del tavolino, del biliardo e della cassaforte ↗")
            + '</li><li>' + link(VIDEO_CONTEXT, "Vice City Forum · fotogrammi e capitoli del video originale di 360GameTV ↗")
            + '</li></ul>')
