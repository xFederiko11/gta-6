"""Navigation between published watch guides and the Bowling trophy.

These are route-level reading links, not new daily editorial releases or
changes to a published article's reviewed procedure.
"""
from html import escape

CAPRI = "articoli/gta-vi-orologi-lusso-capri/"
RIALTO = "articoli/gta-vi-orologi-lusso-isole-rialto/"
BOWLING = "trofei/trofeo-46-giochiamo-a-bowling/"
BOWLING_WATCH_ID = "orologio-kingpin"

RELATED_START = '<nav class="ed-related" aria-label="Articoli correlati">'


def _link(url, path, title):
    return f'<a href="{escape(url(path), quote=True)}">{escape(title)}</a>'


def add_to_watch_guide(path, body, url):
    if path not in (CAPRI, RIALTO):
        return body
    if body.count(RELATED_START) != 1 or 'data-daily-editorial="' not in body:
        raise ValueError(f"{path}: published related navigation not found exactly once")
    link = _link(url, BOWLING + "#" + BOWLING_WATCH_ID, "Orologio del trofeo Giochiamo a bowling →")
    panel = ('<aside class="ed-section" data-watch-crosslink aria-label="Altro orologio da collezione">'
             '<p><strong>Cerchi un altro orologio?</strong> A Port Gellhorn, il Crowex Octane ‘Orca’ '
             'conta sia per la collezione sia per il trofeo del Kingpin Bowling. ' + link + '</p></aside>')
    return body.replace(RELATED_START, panel + RELATED_START, 1)


def more_watches(url):
    return ('<p data-watch-crosslink><strong>Continua la collezione:</strong> '
            + _link(url, CAPRI, "4 orologi a Capri") + ' · '
            + _link(url, RIALTO, "3 orologi a Rialto") + '</p>')
