"""Contextual links to the existing promo archive, never inline evidence or covers."""
from html import escape
import json
from pathlib import Path
import re

ARCHIVE = Path("site/assets/rockstar/gta-vi")
SELECTION = Path("data/editorial_photo_links_v1.json")
GALLERY = "immagini-ufficiali/"

def load(releases):
    manifest = json.loads((ARCHIVE / "manifest.json").read_text(encoding="utf-8"))
    rows = {r["id"]: r for r in releases}
    images = {}
    for asset in manifest["assets"]:
        preview = asset.get("preview", "")
        match = re.fullmatch(r"previews/([0-9a-f]{20})-480\.webp", preview)
        if match and asset["credit"] == "Rockstar Games" and asset["collection"] == "Ultimate Edition":
            if match[1] in images:
                raise ValueError("Duplicate archive photo")
            images[match[1]] = preview
    chosen = json.loads(SELECTION.read_text(encoding="utf-8"))
    result = {}
    used = set()
    for article_id, references in chosen.items():
        row = rows[article_id]
        steps = (row.get("procedure") or {}).get("steps", [])
        titles = [section["title"] for section in row["sections"]]
        by_target = {}
        for target, asset_id, label, context in references:
            step_match = (type(target) is int and row["kind"] == "evergreen"
                          and row["category"] != "Approfondimenti" and 1 <= target <= len(steps))
            section_match = isinstance(target, str) and titles.count(target) == 1
            if not (step_match or section_match) or target in by_target:
                raise ValueError("Archive link must match a unique step or section")
            if asset_id in used or asset_id not in images or not (ARCHIVE / images[asset_id]).is_file():
                raise ValueError("Archive link must point to a unique existing preview")
            if not isinstance(label, str) or not label.strip() or not isinstance(context, str):
                raise ValueError("Archive link requires an accessible label")
            used.add(asset_id)
            by_target[target] = (images[asset_id], label, context)
        result[article_id] = by_target
    return result

def render(reference, url):
    if reference is None:
        return ""
    preview, label, context = reference
    link = escape(url("assets/rockstar/gta-vi/" + preview), quote=True)
    return ('<p class="ed-photo-link"><a href="'+link+'">'+escape(label)+' ↗</a><br>'
            '<small>Immagine promozionale · © Rockstar Games.'
            +(' '+escape(context) if context else "")+'</small></p>')

def source(url):
    return '<li><a href="'+escape(url(GALLERY), quote=True)+'">Archivio fotografico Rockstar Games</a> · immagini promozionali</li>'
