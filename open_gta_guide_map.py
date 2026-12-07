"""Guide maps for reviewed points on the unmodified Open GTA 6 Map tiles."""

from hashlib import sha256
from html import escape
from pathlib import Path
import json

TILE_ROOT = "https://fbritoferreira.github.io/gta6/"
TILE_URL = TILE_ROOT + "tiles/night/{z}/{z},{y},{x}.webp"
PROJECT = "https://github.com/fbritoferreira/gta6"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
REVIEWED_COORDINATES = PROJECT + "/blob/912310a6f6d29a2c3e7480da03c0372f0767b1e3/public/data/locations.json"
DEL_RIO_ID = "garage-016"
# The reviewed source entry points to the courtyard property, not the keypad.
DEL_RIO_XY = (481.4375, 468.875)
DEL_RIO_ZOOM = 2
# Story residences and story-unlocked garages, not purchased/edition bonuses.
# Pegassi's two points share a complex; show the garage separately at street zoom.
DEL_RIO_LANDMARKS = (
    {"id": "safehouse-001", "name": "Casa di Jason", "icon": "home", "x": 438.4, "y": 684.9},
    {"id": "safehouse-003", "name": "Starlet Motel", "icon": "home", "x": 344.7, "y": 403.8},
    {"id": "safehouse-002", "name": "Appartamento a Bayside", "icon": "home", "x": 497.2, "y": 473.9},
    {"id": "safehouse-005", "name": "Alloggio al The Y Hotel", "icon": "home", "x": 574.5, "y": 462.5},
    {"id": "safehouse-006", "name": "Alloggio al Pegassi Residences", "icon": "home", "x": 511.40625, "y": 541.125},
    {"id": "garage-010", "name": "Garage di Port Gellhorn Station", "icon": "garage", "x": 304.9, "y": 397.8},
    {"id": "garage-011", "name": "Garage Thompson Court", "icon": "garage", "x": 564.1, "y": 498.2},
    {"id": "garage-012", "name": "Garage NE 15th Street", "icon": "garage", "x": 501.5, "y": 458.6},
    {"id": "garage-013", "name": "Garage Pegassi Residences", "icon": "garage", "x": 512.1, "y": 543.3, "minZoom": 5},
)

def _viewport(label, *, inline=False):
    caption = "<b>Centra</b>" if inline else "<span>Centra</span>"
    status_tag = "div" if inline else "p"
    return (
        '<div class="ogm-stage" data-ogm-stage>'
        f'<div class="ogm-canvas" data-ogm-canvas inert role="region" aria-label="{escape(label)}"></div>'
        f'<{status_tag} class="ogm-status" data-ogm-status role="status">'
        f'Se la mappa non compare, usa le indicazioni qui sotto o aprila sul sito originale.</{status_tag}>'
        '<button class="ogm-center" type="button" data-ogm-center hidden>'
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" aria-hidden="true">'
        '<circle cx="12" cy="12" r="6"/><path d="M12 2v4m0 12v4M2 12h4m12 0h4"/>'
        '<circle cx="12" cy="12" r="1" fill="currentColor"/></svg>'
        f'{caption}</button>'
        '<div class="ogm-controls" data-ogm-controls inert aria-label="Controlli della mappa">'
        '<button type="button" data-ogm-action="out" aria-label="Riduci lo zoom">−</button>'
        '<button type="button" data-ogm-action="in" aria-label="Aumenta lo zoom">+</button>'
        '</div>'
        '</div>'
    )


def render():
    x, y = DEL_RIO_XY
    landmarks = escape(json.dumps(DEL_RIO_LANDMARKS, ensure_ascii=False))
    return (
        '<section class="ogm-guide" data-open-gta-guide-map="garage-016" '
        f'data-x="{x}" data-y="{y}" data-tile-url="{escape(TILE_URL)}" '
        f'data-start-zoom="{DEL_RIO_ZOOM}" data-landmarks="{landmarks}" '
        'id="mappa-garage-del-rio" aria-labelledby="titolo-mappa-del-rio">'
        '<h2 id="titolo-mappa-del-rio">Dove entrare: garage di Del Rio Boulevard</h2>'
        '<p><strong>La Perle, Vice City.</strong> Il nostro segnaposto indica il cortile, non il tastierino.</p>'
        + _viewport("Mappa interattiva del cortile") +
        '<p class="ogm-hint" data-ogm-hint inert>'
        '<span class="ogm-touch-tip">Usa due dita oppure + e − per lo zoom.</span>'
        '<span class="ogm-mouse-tip">Clicca sulla mappa, poi usa la rotellina per lo zoom.</span>'
        ' Il garage da raggiungere è in azzurro. Le icone chiare indicano solo alloggi e garage di Jason e Lucia nella storia.</p>'
        '<p>Da <strong>Twa Ponya Tattoo</strong>, attraversa il viale verso est ed entra nel varco prima di '
        '<strong>Aline’s</strong>. Nel cortile cerca la tenda rossa di Auntie’s Place; la serranda con il fiocco è sulla destra.</p>'
        '<p class="ogm-links"><a href="#passo-garage-del-rio">Vai al passaggio 4 ↓</a>'
        f'<a href="{TILE_ROOT}?id={DEL_RIO_ID}" target="_blank" rel="noopener noreferrer">Apri la mappa completa ↗</a></p>'
        f'<p class="ogm-credit">Base originale: <a href="{PROJECT}">Open GTA 6 Map (fbritoferreira e contributori)</a> · '
        f'<a href="{LICENSE}">CC BY 4.0</a>. Tessere inalterate; '
        f'<a href="{REVIEWED_COORDINATES}">posizione della fonte</a> con icone di GTA VI Italia per l’obiettivo e le proprietà di storia.</p>'
        '</section>'
    )

def asset_tags(url):
    css = "open-gta-guide-map.css"
    js = "open-gta-guide-map.js"
    version = sha256(b"".join((Path("site/assets")/x).read_bytes() for x in (css, js))).hexdigest()[:12]
    vendor = "assets/vendor/leaflet-1.9.4/"
    return (
        f'<link rel="stylesheet" href="{escape(url(vendor+"leaflet.css"))}">'
        f'<link rel="stylesheet" href="{escape(url("assets/"+css))}?v={version}">',
        f'<script src="{escape(url(vendor+"leaflet.js"))}" defer></script>'
        f'<script src="{escape(url("assets/"+js))}?v={version}" defer></script>',
    )
