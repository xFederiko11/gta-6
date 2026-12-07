"""Presentation-only shell for the production Pages output."""
from hashlib import sha256
from pathlib import Path
import re

BASE = "https://xfederiko11.github.io/gta-6/"
MARKER = 'data-leonida-shell="v1"'
ASSETS = ("design-system.css", "ui-core.js")
SEARCH = "articoli/#cerca-nel-sito"
NAV = (
    ("Home", "", "M3 11 12 3l9 8v9h-6v-6H9v6H3z"),
    ("Trofei", "trofei/", "M8 3h8v6a4 4 0 0 1-8 0zM8 5H4v2a4 4 0 0 0 4 4m8-6h4v2a4 4 0 0 1-4 4m-4 2v6m-4 2h8"),
    ("Guide", "guide-e-tutorial/", "M3 5.5C6 4 9 4.4 12 6v14c-3-1.6-6-2-9-.5zM21 5.5C18 4 15 4.4 12 6v14c3-1.6 6-2 9-.5z"),
    ("Trucchi", "trucchi/", "M7 8h10c3 0 4 3 4 6 0 4-2 5-4 2l-1-1H8l-1 1c-2 3-4 2-4-2 0-3 1-6 4-6zm0 2v4m-2-2h4m6 0h.01m3 1h.01"),
)
LENS = "M16 16l5 5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0Z"


def icon(d):
    return ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true" focusable="false"><path d="' + d + '"/></svg>')


def dock(path):
    links = []
    for label, to, glyph in NAV:
        current = (' aria-current="page"' if path == to else
                   ' aria-current="location"' if to and path.startswith(to) else '')
        links.append(f'<a href="{BASE}{to}"{current}>{icon(glyph)}<span>{label}</span></a>')
    return ('<nav class="le-bottom-dock" aria-label="Navigazione rapida">'
            + ''.join(links) + f'<a href="{BASE}{SEARCH}" data-le-search-open>{icon(LENS)}'
            '<span>Cerca</span></a></nav>')


def command():
    shortcuts = ''.join(f'<a href="{BASE}{target}">{name}</a>' for name,target,_ in NAV)
    return (
        f'<dialog class="le-command" data-le-command data-le-search-url="{BASE}articoli/catalogo.json" '
        f'data-le-search-base="{BASE}" aria-labelledby="le-command-title">'
        '<div class="le-command-panel"><div class="le-command-head">'
        '<div><span class="le-eyebrow">LEONIDA / RICERCA</span><h2 id="le-command-title">Cerca nel sito</h2></div>'
        '<button type="button" class="le-close" data-le-close aria-label="Chiudi ricerca">×</button></div>'
        f'<form class="le-command-form" action="{BASE}articoli/" method="get" role="search">'
        '<label for="le-command-input">Titolo, missione, veicolo o trofeo</label>'
        '<div><input class="le-command-input" id="le-command-input" data-le-command-input '
        'type="search" name="q" minlength="2" maxlength="80" placeholder="Es. Southside Storage" autocomplete="off">'
        '<button type="submit">Cerca</button></div></form>'
        '<nav class="le-command-shortcuts" data-le-command-shortcuts aria-label="Destinazioni rapide">'+shortcuts+'</nav>'
        '<p data-le-command-status role="status" aria-live="polite"></p>'
        '<ul class="le-command-results" data-le-command-results></ul>'
        '</div></dialog>')


def gallery_dialog():
    return (
        '<dialog class="le-lightbox" data-le-lightbox aria-labelledby="le-lightbox-title">'
        '<div class="le-lightbox-panel"><div class="le-command-head">'
        '<div><span class="le-eyebrow">ARCHIVIO ROCKSTAR / PROMOZIONALE</span><h2 id="le-lightbox-title">Immagine ufficiale</h2></div>'
        '<button type="button" class="le-close" data-le-close aria-label="Chiudi immagine">×</button></div>'
        '<div class="le-lightbox-stage" data-le-lightbox-stage><img data-le-lightbox-img alt="" width="1600" height="900"></div>'
        '<p data-le-lightbox-caption aria-live="polite"></p>'
        '<div class="le-lightbox-controls"><button type="button" data-le-prev>Indietro</button>'
        '<a href="https://www.rockstargames.com/VI/media" target="_blank" rel="noopener noreferrer">Archivio ufficiale ↗</a>'
        '<a data-le-lightbox-original hidden>Scarica originale</a><button type="button" data-le-next>Avanti</button></div>'
        '</div></dialog>')


def digest():
    root = Path("site/assets")
    return sha256(b"".join((root / p).read_bytes() for p in ASSETS)).hexdigest()[:12]


def inject(page, path, version):
    if MARKER in page or "data-design-version=" not in page or '<link rel="canonical"' not in page:
        return page
    page, count = re.subn(r'<html(?=[\s>])', f'<html class="le-shell" {MARKER}', page, count=1)
    if count != 1:
        raise ValueError(f"No root document for {path}")
    page = page.replace('content="width=device-width,initial-scale=1"',
                        'content="width=device-width,initial-scale=1,viewport-fit=cover"', 1)
    page = re.sub(
        r'(<a class="ed-nav-search"[^>]*>)(.*?)(</a>)',
        lambda m: (m[1].replace('ed-nav-search"', 'ed-nav-search le-command-trigger" data-le-search-open '
                                'aria-keyshortcuts="Control+K Meta+K /"')+
                   m[2]+'<kbd aria-hidden="true">/</kbd>'+m[3]), page, count=1, flags=re.S)
    page = re.sub(r'(<img\b[^>]*class="views-badge"[^>]*?)loading="eager"',
                  r'\1loading="lazy"', page, count=1)
    sheet = f'<link rel="stylesheet" href="{BASE}assets/design-system.css?v={version}">'
    script = f'<script src="{BASE}assets/ui-core.js?v={version}" defer></script>'
    page = page.replace('</head>', sheet + '</head>', 1)
    body = dock(path) + command() + (gallery_dialog() if path == "immagini-ufficiali/" else "")
    return page.replace('</body>', body + script + '</body>', 1)
