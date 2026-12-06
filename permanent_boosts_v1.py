"""Reviewed story-mode boost routes, grouped without duplicating articles."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

DATA = Path("data/permanent_boosts_v1.json")
BOOSTS = {"resistenza": "Resistenza", "salute": "Salute",
          "concentrazione": "Concentrazione", "tutte": "Tutte e tre"}
HUB = "guide-e-tutorial/#potenziamenti-permanenti"


def e(value):
    return escape(value, quote=True)


def read():
    rows = json.loads(DATA.read_text(encoding="utf-8"))["articles"]
    ids = set()
    for row in rows:
        ident = row["id"]
        if ident in ids or not re.fullmatch(r"[a-z0-9-]+", ident):
            raise ValueError(f"Duplicate or invalid boost ID: {ident}")
        ids.add(ident)
        if row["boost"] not in BOOSTS or not 4 <= len(row["steps"]) <= 12:
            raise ValueError(f"Invalid procedure: {ident}")
        for key in ("title", "description", "when", "where", "benefit", "finish", "caution"):
            if not row[key].strip():
                raise ValueError(f"Missing reader field {key}: {ident}")
        urls = set()
        for source in row["sources"]:
            loc = urlsplit(source["url"])
            if loc.scheme != "https" or not loc.hostname or loc.username or source["url"] in urls:
                raise ValueError(f"Invalid or duplicate source: {ident}")
            urls.add(source["url"])
        if len(urls) < 2:
            raise ValueError(f"Insufficient sourcing: {ident}")
        for step in row["steps"]:
            if not all(step[field].strip() for field in ("title", "text")):
                raise ValueError(f"Empty step: {ident}")
            if "visual" in step and step["visual"]["url"] not in urls:
                raise ValueError(f"Unattributed visual link: {ident}")
    return rows


def path(row):
    return "articoli/" + row["id"] + "/"


def archive_rows():
    return [(path(row), row["title"], "Missioni", row["published"]) for row in read()]


def editorial_rows():
    return [dict(row, path=path(row), intro=[row["description"]], closing=row["caution"],
                 sections=[dict(id="immagine-rockstar", title="Uno sguardo a Leonida",
                                image=row["hero"], paragraphs=[], alt=row["hero_alt"],
                                caption=row["hero_alt"] + " Immagine promozionale, non mostra la missione né il punto esatto.")],
                 related=[dict(path="guide-e-tutorial/", label="Tutte le guide ai potenziamenti")])
            for row in read()]


def feature(url, *, index=False):
    if not index:
        return ('<section class="cv-home-link" aria-labelledby="boost-home-title">'
                '<h2 id="boost-home-title">Potenziamenti permanenti di GTA VI</h2>'
                '<p>Più salute, resistenza e concentrazione. Scegli il bonus e apri la guida della missione.</p>'
                '<a href="' + e(url("guide-e-tutorial/") + "#potenziamenti-permanenti") +
                '">Trova il tuo potenziamento →</a></section>')
    rows = read()
    groups = []
    for kind, label in BOOSTS.items():
        links = "".join('<li><a href="' + e(url(path(row))) + '">' + e(row["label"]) +
                        '</a> <span>· ' + e(row["teaser"]) + '</span></li>'
                        for row in rows if row["boost"] == kind)
        if links:
            groups.append("<div><h3>" + label + "</h3><ul>" + links + "</ul></div>")
    return ('<section class="v-chapter-routes" id="potenziamenti-permanenti" aria-labelledby="boost-title">'
            '<h2 id="boost-title">Potenziamenti permanenti</h2><p>Una guida per missione. '
            'L’indice non svela gli enigmi; trovi le soluzioni dentro ogni articolo.</p>' +
            "".join(groups) + "</section>")


def procedure(row):
    fields = (("Bonus", row["benefit"]), ("Quando", row["when"]), ("Dove", row["where"]))
    steps = []
    for i, step in enumerate(row["steps"]):
        visual = step.get("visual") if i else None
        link = ('<p><a href="' + e(visual["url"]) + '" target="_blank" rel="noopener noreferrer">' +
                e(visual["label"]) + ' ↗</a></p>') if visual else ""
        steps.append("<li><h3>" + e(step["title"]) + "</h3><p>" + e(step["text"]) + "</p>" + link + "</li>")
    overview = "".join("<dt><strong>" + label + "</strong></dt><dd>" + e(value) + "</dd>" for label, value in fields)
    visual = row["steps"][0].get("visual")
    map_link = ('<p><a href="' + e(visual["url"]) + '" target="_blank" rel="noopener noreferrer">' +
                e(visual["label"]) + ' ↗</a></p>') if visual else ""
    return ('<section class="ed-section" id="procedura"><h2>Prima di iniziare</h2><dl>' + overview + '</dl>' + map_link
            + '<details><summary>Mostra il percorso passo per passo (spoiler)</summary><ol>' +
            "".join(steps) + '</ol></details><p><strong>Come verificare il bonus:</strong> ' +
            e(row["finish"]) + "</p></section>")
