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
STRATEGY = "strategia-jason-lucia"
# This timed link adds the interior view without replacing the existing exterior reference.
SUPPLEMENTAL_VISUALS = {
    ("mushroom-trip-lago-tallaloko", 2): "https://www.youtube.com/watch?v=rhwfYZfsmFc&t=45s",
}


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
        players = row["players"]
        if set(players) != {"who", "recipient", "repeat"} or not all(
                isinstance(value, str) and value.strip() for value in players.values()):
            raise ValueError(f"Missing player or reward information: {ident}")
        urls = set()
        for source in row["sources"]:
            loc = urlsplit(source["url"])
            if loc.scheme != "https" or not loc.hostname or loc.username or source["url"] in urls:
                raise ValueError(f"Invalid or duplicate source: {ident}")
            urls.add(source["url"])
        if len(urls) < 2:
            raise ValueError(f"Insufficient sourcing: {ident}")
        for number, step in enumerate(row["steps"], 1):
            if not all(step[field].strip() for field in ("title", "text")):
                raise ValueError(f"Empty step: {ident}")
            if "visual" in step and step["visual"]["url"] not in urls:
                raise ValueError(f"Unattributed visual link: {ident}")
            if "supplemental_visual" in step:
                extra = step["supplemental_visual"]
                if ("visual" not in step or not isinstance(extra, dict)
                        or set(extra) != {"label", "url"}
                        or not isinstance(extra["label"], str) or not extra["label"].strip()
                        or not isinstance(extra["url"], str) or extra["url"] not in urls
                        or extra["url"] != SUPPLEMENTAL_VISUALS.get((ident, number))):
                    raise ValueError(f"Unreviewed supplemental visual link: {ident}, step {number}")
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


def strategy(url):
    """One spoiler-light route; the existing eight articles retain their URLs."""
    def link(route, label):
        return '<a href="' + e(url(route)) + '">' + e(label) + '</a>'

    return (
        '<div class="ed-section" id="' + STRATEGY + '">'
        '<h3>Strategia: come portare al massimo Jason e Lucia</h3>'
        '<p><strong>Per l’UFO, guida con chi ha più bisogno dei tre bonus. Porta l’altro se puoi.</strong> '
        'Il bonus UFO aumenta tutte e tre le barre: non significa «un livello in più» né «tutto al massimo».</p>'
        '<ol>'
        '<li><strong>Prima dell’UFO: guarda entrambi.</strong> Apri Fitness sul telefono di Jason, poi su quello di Lucia. '
        'Annota Forza (salute), Cardio (resistenza) e Concentrazione. '
        'Se incontri prima un bonus che rischi di perdere, assegnalo a chi è più indietro in quella statistica, '
        'se puoi scegliere il personaggio. Non rifiutare quello di Kyle solo per aspettare l’UFO.</li>'
        '<li><strong>Primo incontro da solo, finale in due.</strong> Dal Capitolo 2 avvia la '
        + link("articoli/quest-alieni-ufo/", "missione UFO") +
        ' con il personaggio a cui mancano più progressi e dormi con lui. Al bunker finale porta anche l’altro, se disponibile. '
        'Alcune guide vedono il bonus su entrambi, altre solo su chi guida. Confronta le barre dei due prima e dopo, fino alla tacca verticale: il livello Fitness può non cambiare. Se migliora solo chi guida, usa le altre attività per l’altro.</li>'
        '<li><strong>Usa le altre missioni dove servono.</strong> Salute: Mill Station o Circles of Hell. '
        'Resistenza: Tallaloko, The Final Flush o Kyle. Concentrazione: iguane o Project Rumba. '
        'Per esempio, se Lucia è indietro in Cardio e Jason in Concentrazione, '
        'prova Tallaloko con Lucia e tieni Rumba per Jason, se disponibili. '
        'Non dare per scontato che l’altro riceva il bonus o che la missione sia ripetibile.</li>'
        '<li><strong>Completa e mantieni i livelli.</strong> Fai pesi e cardio in palestra insieme quando puoi. '
        'Segui le finestre di allenamento nell’app per non perdere Forza o Cardio. '
        'Per la Concentrazione, completa i '
        + link("guide-e-tutorial/poligoni-concentrazione/", "poligoni") + ' o prova le '
        + link("guide-e-tutorial/meditazione-capitolo-1/", "meditazioni") +
        ' con il personaggio che ne ha bisogno. Il controllo finale è il livello più alto mostrato in Fitness '
        'per ciascuna delle tre voci, su entrambi i telefoni. '
        'Le ricompense permanenti delle missioni sono un controllo a parte: il livello massimo non prova di averle tutte.</li>'
        '</ol>'
        '<details><summary>Eccezione per Lucia (spoiler leggero del Capitolo 4)</summary>'
        '<p>La scelta in Making Gainz può sbloccare il livello 5 di Forza per Lucia. '
        'Non cambia Cardio o Concentrazione. Dopo Making Gainz non possono stare insieme in pubblico fino a VCIA Takedown: in quel tratto allenali separatamente o rimanda il finale UFO in coppia.</p></details>'
        '<p><strong>Fonti della strategia:</strong> '
        '<a href="https://www.pushsquare.com/guides/gta-6-ufo-walkthrough">Push Square: finale UFO</a> · '
        '<a href="https://www.pushsquare.com/guides/gta-6-workouts-explained-and-why-to-do-them">Push Square: app Fitness</a> · '
        '<a href="https://www.powerpyx.com/gta-6-how-to-increase-character-stats-health-cardio-focus/">PowerPyx: allenamento</a> · '
        '<a href="https://alcasthq.com/gta-6-permanent-upgrades/">AlcastHQ: destinatari e livelli</a> · '
        '<a href="https://www.gtaboss.gg/gta-6/guides/gta-6-ufo-abduction">GTA Boss: riscontro sul compagno</a> · '
        '<a href="https://www.keengamer.com/articles/guides/gta-6-alien-dreams-walkthrough-ufo-abduction/">KeenGamer: come leggere le barre</a> · '
        '<a href="https://www.powerpyx.com/gta-6-making-gainz-walkthrough/">PowerPyx: limite del Capitolo 4</a> · '
        '<a href="https://insider-gaming.com/gta-6-permanent-stat-boost/">Insider Gaming: ricompense delle missioni</a></p>'
        '</div>'
    )


def feature(url, *, index=False):
    if not index:
        return ('<section class="cv-home-link" aria-labelledby="boost-home-title">'
                '<h2 id="boost-home-title">Potenziamenti permanenti di GTA VI</h2>'
                '<p>Più salute, resistenza e concentrazione. Scopri cosa fare in coppia e quali missioni assegnare a Jason o Lucia.</p>'
                '<a href="' + e(url("guide-e-tutorial/") + "#potenziamenti-permanenti") +
                '">Strategia e otto guide →</a></section>')
    rows = read()
    groups = []
    for kind, label in BOOSTS.items():
        links = "".join('<li><a href="' + e(url(path(row))) + '">' + e(row["label"]) +
                        '</a> <span>· ' + e(row["teaser"]) + '</span>'
                        '<div><strong>Chi può farla:</strong> ' + e(row["players"]["who"]) +
                        '<br><strong>Chi riceve il bonus:</strong> ' + e(row["players"]["recipient"]) +
                        '</div></li>'
                        for row in rows if row["boost"] == kind)
        if links:
            groups.append("<div><h3>" + label + "</h3><ul>" + links + "</ul></div>")
    return ('<section class="v-chapter-routes" id="potenziamenti-permanenti" aria-labelledby="boost-title">'
            '<h2 id="boost-title">Potenziamenti permanenti</h2><p>Una guida per missione. '
            '«Jason o Lucia» indica chi può giocarla, non chi riceve il premio. '
            'Apri ogni guida per sapere se contare o no su un secondo bonus.</p>' +
            strategy(url) + "".join(groups) + "</section>")


def procedure(row):
    from step_guide_maps_v1 import render_for as step_map
    from reviewed_gameplay_v1 import CLIPS, render as gameplay
    players = row["players"]
    fields = (("Bonus", row["benefit"]), ("Quando", row["when"]), ("Dove", row["where"]),
              ("Chi può farla", players["who"]), ("Chi riceve il bonus", players["recipient"]),
              ("E per l’altro personaggio?", players["repeat"]))
    steps = []
    for i, step in enumerate(row["steps"]):
        visual = step.get("visual") if i and i+1 not in CLIPS.get(path(row), {}) else None
        supplemental = step.get("supplemental_visual")
        links = "".join('<p><a href="' + e(item["url"]) + '" target="_blank" rel="noopener noreferrer">' +
                        e(item["label"]) + ' ↗</a></p>' for item in (visual, supplemental) if item)
        steps.append(f'<li data-boost-step="{i+1}"><h3>' + e(step["title"]) + "</h3><p>"
                     + e(step["text"]) + "</p>" + step_map(path(row), i+1, step["title"]+" "+step["text"])
                     + gameplay(path(row), i+1, step["title"]) + links + "</li>")
    overview = "".join("<dt><strong>" + label + "</strong></dt><dd>" + e(value) + "</dd>" for label, value in fields)
    visual = row["steps"][0].get("visual")
    map_link = ('<p><a href="' + e(visual["url"]) + '" target="_blank" rel="noopener noreferrer">' +
                e(visual["label"]) + ' ↗</a></p>') if visual else ""
    return ('<section class="ed-section" id="procedura"><h2>Prima di iniziare</h2><dl>' + overview + '</dl>' + map_link
            + '<details><summary>Mostra il percorso passo per passo (spoiler)</summary><ol>' +
            "".join(steps) + '</ol></details><p><strong>Come verificare il bonus:</strong> ' +
            e(row["finish"]) + "</p></section>")
