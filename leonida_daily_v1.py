"""One spoiler-light, actionable pick a day, backed by an existing guide."""
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

ROME = ZoneInfo("Europe/Rome")
# Monday–Sunday; each item has a different action and a permanent guide.
PICKS = (
    ("Esplorazione", "Fermati alla prossima meditazione",
     "Prima della prossima missione, scegli un luogo sulla mappa e spuntalo nella checklist quando l’hai visitato.",
     "guide-e-tutorial/meditazione-capitolo-1/", "Apri la checklist"),
    ("Collezionabili", "Scopri quante carte ti mancano",
     "Scegli una collezione, conta le carte che possiedi e confronta il totale con la checklist.",
     "collezionabili/percorsi/", "Confronta le carte"),
    ("Veicoli", "Fai la tua prima scansione WAiNK",
     "Apri il tutorial, inquadra il veicolo che ti interessa e controlla che la scansione sia registrata.",
     "guide-e-tutorial/scansionare-veicoli/", "Guarda i passaggi"),
    ("Garage", "Punta al garage Southside",
     "Se sei nel Capitolo 3, usa la guida per fare il giro dei cinque murales. Controlla la ricompensa prima di cambiare zona.",
     "garage-gratuiti/southside-storage/", "Vedi percorso e video"),
    ("Veicoli", "Controlla se puoi tenere la tua auto",
     "Prima di modificarla, verifica se puoi registrarla e in quale garage puoi conservarla.",
     "salvare-auto/", "Controlla la procedura"),
    ("Attività", "Trova un’auto per Moses",
     "Scegli un solo modello tra i sei richiesti, poi apri il riferimento alla posizione e alla consegna.",
     "guide-e-tutorial/veicoli-per-moses/", "Scegli un modello"),
    ("Trofei", "Pianifica il prossimo trofeo senza spoiler",
     "Controlla prima i trofei mancabili sulla roadmap. Scegline uno adatto al capitolo in cui sei.",
     "trofei/roadmap-platino/", "Apri la roadmap"),
)


def render(url, now=None):
    """Provide one immediately usable card, even when JavaScript is unavailable."""
    if now is not None and (now.tzinfo is None or now.utcoffset() is None):
        raise ValueError("A timezone-aware time is required")
    weekday = (now or datetime.now(ROME)).astimezone(ROME).weekday()
    cards, choices = [], []
    for index, (category, title, action, path, cta) in enumerate(PICKS):
        href = escape(url(path), quote=True)
        hidden = "" if index == weekday else " hidden"
        cards.append(
            f'<div class="leonida-daily-card" data-leonida-weekday="{index}"{hidden}>'
            f'<span class="leonida-daily-tag">{escape(category)}</span>'
            f'<h3>{escape(title)}</h3><p>{escape(action)}</p>'
            f'<a class="leonida-daily-cta" href="{href}" data-umami-event="daily-pick-open" '
            f'data-umami-event-guide="{escape(path, quote=True)}">{escape(cta)} <span aria-hidden="true">→</span></a></div>'
        )
        choices.append(
            f'<li><a href="{href}" data-umami-event="daily-archive-open" '
            f'data-umami-event-guide="{escape(path, quote=True)}">{escape(title)}</a></li>'
        )
    return (
        '<section class="leonida-daily" data-leonida-daily aria-labelledby="leonida-daily-title">'
        '<div class="leonida-daily-header"><div><p class="leonida-daily-kicker">GTA VI ITALIA · DA PROVARE</p>'
        '<h2 id="leonida-daily-title">Un’idea per la prossima partita</h2></div>'
        '<span class="leonida-daily-badge">La dritta del giorno</span></div>'
        + "".join(cards)
        + '<details class="leonida-daily-library"><summary>Preferisci un’altra idea?</summary><ul>'
        + "".join(choices)
        + '</ul></details></section>'
    )
