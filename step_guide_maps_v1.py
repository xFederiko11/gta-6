"""Reviewed map destinations in the numbered steps of published guides.

Only explicit, source-checked coordinates are accepted. A building or dock
marker is not an entrance, trigger or exact collectible location.
"""

from functools import lru_cache
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from open_gta_guide_map import (
    DEL_RIO_LANDMARKS, DEL_RIO_ZOOM, LICENSE, PROJECT, TILE_ROOT, TILE_URL, _viewport,
)

DATA = Path(__file__).with_name("data") / "step_map_points_v1.json"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
GLYPHS = {
    "home": '<path d="m3 11 9-7 9 7M5 10v10h14V10m-9 10v-6h4v6"/>',
    "garage": '<path d="m3 9 9-5 9 5v11H3Zm4 11v-8h10v8M7 16h10"/>',
    "wreck": '<path d="m4 13 3-6h10l3 6v5H4Zm0 1h16M8 16h1m6 0h1m-9 2v2m10-2v2"/>',
    "shop": '<path d="M4 10l2-5h12l2 5v2H4Zm2 2v8h12v-8m-8 8v-6h4v6"/>',
    "place": '<path d="M12 3v18M3 12h18"/><circle cx="12" cy="12" r="6"/>',
    "dock": '<path d="M4 15h16l-3 4H7Zm8-9v9m0-8 5 5h-5M4 22h3m3 0h4m3 0h3"/>',
}
LABELS = {
    "home": "Alloggio da raggiungere",
    "garage": "Garage da raggiungere",
    "wreck": "Relitto da scansionare",
    "shop": "Attività da raggiungere",
    "place": "Luogo da raggiungere",
    "dock": "Pontile da raggiungere",
}
REQUIRED = {"step", "id", "match", "name", "x", "y", "icon", "precision", "source"}


def validate(raw):
    if (raw.get("schema") != "gta6-reviewed-step-map-points-v1"
            or not re.fullmatch(r"[a-f0-9]{40}", raw.get("revision", ""))
            or not isinstance(raw.get("routes"), dict)):
        raise ValueError("Invalid reviewed step map registry")
    result = {}
    for route, rows in raw["routes"].items():
        if not route.endswith("/") or not all(SLUG.fullmatch(part) for part in route[:-1].split("/")):
            raise ValueError(f"Invalid step map route: {route}")
        steps = {}
        anchors = set()
        for row in rows:
            step = row.get("step")
            ident = row.get("id")
            anchor = row.get("anchor", f"mappa-passo-{step}")
            uri = urlsplit(row.get("source", ""))
            if (not REQUIRED <= row.keys() or row.keys() - (REQUIRED | {"anchor", "note"})
                    or type(step) is not int or step < 1 or step in steps
                    or not isinstance(ident, str) or not SLUG.fullmatch(ident)
                    or not isinstance(anchor, str) or not SLUG.fullmatch(anchor) or anchor in anchors
                    or row["precision"] not in {"exact", "place"} or row["icon"] not in GLYPHS
                    or not all(isinstance(row[k], str) and row[k].strip() for k in ("match", "name"))
                    or ("note" in row and not (isinstance(row["note"], str) and row["note"].strip()))
                    or uri.scheme != "https" or not uri.hostname or uri.username or uri.password
                    or not all(type(row[k]) in (int, float) and 170 < row[k] < high
                               for k, high in (("x", 820), ("y", 795)))):
                raise ValueError(f"Invalid or ambiguous step map: {route} step {step}")
            if row["icon"] == "wreck" and row["precision"] != "exact":
                raise ValueError(f"A wreck pin must identify the wreck: {route} step {step}")
            anchors.add(anchor)
            steps[step] = {**row, "anchor": anchor}
        if not steps:
            raise ValueError(f"Empty map route: {route}")
        result[route] = steps
    return result


@lru_cache(maxsize=1)
def registry():
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    return validate(raw), raw["revision"]


def _icon(kind):
    return ('<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + GLYPHS[kind] + '</svg>')


def _references(row):
    # Source zoom 2 has 4 px per map unit. Never obscure the objective with a
    # story landmark at the initial view, duplicate it or include catalog POIs.
    x, y = row["x"], row["y"]
    return [
        ref for ref in DEL_RIO_LANDMARKS
        if not ref.get("minZoom") and ref["id"] != row["id"]
        and 13 ** 2 <= (ref["x"] - x) ** 2 + (ref["y"] - y) ** 2 <= 23 ** 2
    ]


def _legend(objective, nearby):
    items = [("objective", objective, LABELS[objective])]
    for icon, label in (("home", "Alloggio di storia"), ("garage", "Garage di storia")):
        if any(ref["icon"] == icon for ref in nearby):
            items.append(("reference", icon, label))
    return "".join(
        f'<b class="ogm-key ogm-key--{style}" data-ogm-key="{icon}">{_icon(icon)} {label}</b>'
        for style, icon, label in items
    )


def render_for(route, step, action):
    routes, revision = registry()
    row = routes.get(route, {}).get(step)
    # Text guard keeps a map attached to its physical action if someone reorders
    # steps. The build contract checks that every reviewed row still renders.
    if row is None or row["match"].casefold() not in action.casefold():
        return ""
    e = escape
    refs = _references(row)
    landmarks = e(json.dumps(refs, ensure_ascii=False))
    ident, title, icon = row["id"], e(row["name"]), row["icon"]
    note = row.get("note", "Il pin indica il luogo, non l’ingresso esatto."
                   if row["precision"] == "place" else "")
    attribution = f"{PROJECT}/blob/{revision}/public/data/locations.json"
    return (
        f'<aside class="ogm-guide ogm-guide--step" id="{e(row["anchor"])}" '
        f'data-open-gta-guide-map="{ident}" data-reviewed-step-map="{step}" '
        f'data-map-precision="{row["precision"]}" '
        f'data-x="{row["x"]}" data-y="{row["y"]}" data-tile-url="{e(TILE_URL)}" '
        f'data-start-zoom="{DEL_RIO_ZOOM}" data-landmarks="{landmarks}" data-pin-icon="{icon}" '
        f'data-pin-title="{title}" aria-label="Mappa: {title}">'
        f'<p class="ogm-step-place"><strong>{title}</strong></p>'
        + _viewport("Mappa di " + row["name"], inline=True)
        + f'<div class="ogm-legend" role="group" aria-label="Legenda della mappa">{_legend(icon,refs)}</div>'
        '<p class="ogm-hint" data-ogm-hint inert>'
        '<b class="ogm-mouse-tip">Clic sulla mappa, poi rotellina per zoomare.</b></p>'
        + (f'<p class="ogm-step-note">{e(note)}</p>' if note else "")
        + f'<p class="ogm-links"><a href="{TILE_ROOT}?id={ident}" target="_blank" rel="noopener noreferrer">'
        'Apri il punto nella mappa originale ↗</a></p>'
        f'<small class="ogm-credit">Tessere originali e <a href="{attribution}">dati Open GTA 6 Map</a> · '
        f'<a href="{LICENSE}">CC BY 4.0</a></small></aside>'
    )
