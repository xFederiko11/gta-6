"""One set of task-based navigation groups, shared by every visual page."""
from html import escape

SEARCH = "articoli/#cerca-nel-sito"
MENU = (
    ("Inizia a giocare", (
        ("Tutte le guide", "guide-e-tutorial/"),
        ("Fare soldi", "soldi-facili/"),
        ("Seguire un video", "video-tutorial/"),
        ("Impostare l’HDR", "hdr-oled/"),
    )),
    ("Auto e garage", (
        ("Trovare un’auto", "veicoli/"),
        ("Vedere le auto speciali", "auto-speciali/"),
        ("Tenere un’auto", "salvare-auto/"),
        ("Trovare un garage gratis", "garage-gratuiti/"),
    )),
    ("Trofei e collezioni", (
        ("Tutti i trofei", "trofei/"),
        ("Puntare al platino", "trofei/roadmap-platino/"),
        ("Trovare i collezionabili", "collezionabili/percorsi/"),
        ("Aprire le mappe", "mappe-guide/"),
    )),
    ("Novità e community", (
        ("Ultimi articoli", "articoli/"),
        ("Note delle patch", "patch/"),
        ("Scoperte dei giocatori", "scoperte/"),
        ("Glitch segnalati", "glitch/"),
        ("Immagini di Rockstar", "immagini-ufficiali/"),
        ("Fonti e metodo", "fonti/"),
    )),
)
SHORTCUTS = (
    ("Guide", "guide-e-tutorial/"), ("Auto", "veicoli/"),
    ("Trofei", "trofei/"), ("Novità", "articoli/"),
)


def link(url, label, target, path):
    current = ' aria-current="page"' if path == target else ""
    return f'<a href="{escape(url(target), quote=True)}"{current}>{escape(label)}</a>'


def menu(url, path):
    sections = []
    for index, (title, items) in enumerate(MENU):
        sections.append(
            f'<section class="ed-menu-group" aria-labelledby="ed-menu-heading-{index}">'
            f'<h2 id="ed-menu-heading-{index}">{escape(title)}</h2><ul>'
            + "".join("<li>" + link(url, label, target, path) + "</li>" for label, target in items)
            + "</ul></section>"
        )
    return (
        '<details class="v-menu"><summary><svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M3 12h18M3 18h18"/>'
        '</svg><span>Menu</span></summary>'
        '<nav id="ed-site-menu" aria-label="Tutte le sezioni">'
        + "".join(sections)
        + '<div class="ed-menu-options"><div data-ed-appearance></div>'
        '<a class="v-x-link" href="https://x.com/intent/follow?screen_name=xFederiko11" '
        'target="_blank" rel="me noopener noreferrer" aria-label="Segui Federiko su X">'
        '<span aria-hidden="true">𝕏</span><span>Seguici su X</span></a></div></nav></details>'
    )


def header(url, path):
    brand = (
        f'<a class="v-brand" href="{escape(url(), quote=True)}"'
        + (' aria-current="page"' if not path else "")
        + '><span class="v-mark" aria-hidden="true">VI</span><strong>GTA VI ITALIA</strong></a>'
    )
    shortcuts = "".join(link(url, label, target, path) for label, target in SHORTCUTS)
    search = (
        f'<a class="ed-nav-search" href="{escape(url(SEARCH), quote=True)}" aria-label="Cerca una guida">'
        '<svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/>'
        '<path d="m16 16 4.5 4.5"/></svg><span>Cerca</span></a>'
    )
    return (
        '<header class="v-header ed-nav-v3" id="inizio"><div class="wrap v-header-inner">'
        + brand + '<nav class="v-nav ed-nav-shortcuts" aria-label="Scorciatoie">' + shortcuts + "</nav>"
        '<div class="ed-nav-tools">' + search + menu(url, path) + "</div></div></header>"
    )
