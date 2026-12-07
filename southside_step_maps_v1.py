"""One reviewed Open GTA 6 Map location per physical step of the Southside guide."""

from html import escape
import json

from open_gta_guide_map import (
    DEL_RIO_LANDMARKS, DEL_RIO_ZOOM, PROJECT, TILE_ROOT, TILE_URL, _viewport,
)

# Matched by name, not upstream order, against the PowerPyx route.
# Coordinate source: fbritoferreira/gta6 locations.json @ 912310a6f6d29a2c3e7480da03c0372f0767b1e3.
SOUTH_POINTS = {
    2: ("mural-003", "Loophole Architecture", 470.6, 488.9),
    3: ("mural-005", "Compliance Theater", 496.7, 526.9),
    4: ("mural-004", "Extraction Service", 497.1, 515.9),
    5: ("mural-001", "Privatized Pains Socialized Gains", 555.6, 469.3),
    6: ("mural-002", "You Signed the Terms & Conditions", 491.5, 481.7),
    7: ("garage-017", "Southside Storage", 468.08125, 552.084375),
}

_GLYPHS = {
    "home": '<path d="m3 11 9-7 9 7M5 10v10h14V10m-9 10v-6h4v6"/>',
    "garage": '<path d="m3 9 9-5 9 5v11H3Zm4 11v-8h10v8M7 16h10"/>',
    "mural": '<path d="m4 20 2-6 10-10 4 4-10 10-6 2Zm2-6 4 4M14 6l4 4"/>',
}

def _icon(kind):
    return ('<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + _GLYPHS[kind] + '</svg>')

def render_step(number, media_id, community_url):
    upstream_id, name, x, y = SOUTH_POINTS[number]
    objective = "garage" if number == 7 else "mural"
    # At panorama scale keep only nearby story homes/garages; never ask for the POI catalog.
    nearby = [
        ref for ref in DEL_RIO_LANDMARKS
        if not ref.get("minZoom") and abs(ref["x"]-x) <= 23 and abs(ref["y"]-y) <= 23
    ]
    data = escape(json.dumps(nearby, ensure_ascii=False))
    entries = [("objective", objective, "Garage da raggiungere" if objective == "garage" else "Tappa del murale")]
    for kind, label in (("home", "Alloggio di storia"), ("garage", "Garage di storia")):
        if any(ref["icon"] == kind for ref in nearby):
            entries.append(("reference", kind, label))
    legend = ''.join(
        f'<b class="ogm-key ogm-key--{style}" data-ogm-key="{kind}">{_icon(kind)} {label}</b>'
        for style, kind, label in entries
    )
    note = ("Il pin indica il garage, non il tastierino." if number == 7 else
            "Il pin indica la tappa, non il punto esatto da cui scattare. Cerca il segno 1010 seguendo le istruzioni.")
    return (
        f'<section class="ogm-guide ogm-guide--step" id="mappa-southside-{number}" '
        f'data-open-gta-guide-map="{upstream_id}" data-southside-map-pin="{escape(media_id)}" '
        f'data-x="{x}" data-y="{y}" data-tile-url="{escape(TILE_URL)}" '
        f'data-start-zoom="{DEL_RIO_ZOOM}" data-landmarks="{data}" data-pin-icon="{objective}" '
        f'data-pin-title="{escape(name)}" aria-label="Mappa: {escape(name)}">'
        + _viewport("Mappa di " + name, inline=True) +
        f'<div class="ogm-legend" aria-label="Legenda della mappa">{legend}</div>'
        '<p class="ogm-hint" data-ogm-hint inert>'
        '<b class="ogm-touch-tip">Zoom con due dita o + e −.</b>'
        '<b class="ogm-mouse-tip">Clic sulla mappa, poi rotellina per zoomare.</b></p>'
        f'<p class="ogm-step-note">{note}</p>'
        f'<p class="ogm-links"><a href="{TILE_ROOT}?id={upstream_id}" target="_blank" rel="noopener noreferrer">'
        'Apri la mappa originale ↗</a>'
        f'<a href="{escape(community_url)}" target="_blank" rel="noopener noreferrer">Scheda GTA Town ↗</a></p>'
        f'<small class="ogm-credit">Tessere originali: <a href="{PROJECT}">Open GTA 6 Map</a> · '
        '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></small></section>'
    )
