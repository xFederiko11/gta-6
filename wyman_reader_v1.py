"""Reader-only Wyman checklist and guide navigation; release records stay immutable."""

from html import escape

START = "Prima dei relitti: ritira il Dominator Buggy"
REYNOLDS = "Ritirare la Reynolds Kit Car"
DEVIANT = "La proposta per la Deviant"
SERIES = (
    ("wyman-transgressor", "Transgressor"),
    ("wyman-riata", "Riata"),
    ("wyman-mamba-gt", "Mamba GT"),
    ("wyman-kit-car", "Reynolds e Deviant"),
)
START_SOURCES = (
    {"url": "https://www.rockstargames.com/VI/editions/ultimate-edition",
     "name": "Rockstar Games · bonus Ultimate Edition", "date": ""},
    {"url": "https://www.powerpyx.com/gta-6-all-garage-locations/",
     "name": "PowerPyx · ritiro al Paradise Garage", "date": ""},
)


RIATA_SOURCE = {
    "url": ("https://rarethief.com/gta-vi-find-cars-for-wyman-guide/"
            "#do-you-have-to-wait-for-wyman-to-text-you-about-the-next-car"),
    "name": "Rare Thief · prova di scansione senza il messaggio",
    "date": "consultata il 2026-12-15",
}


TRANS_SOURCE = {
    "url": "https://www.gamesradar.com/games/grand-theft-auto/gta-6-transgressor-locations-wyman/",
    "name": "GamesRadar+ · schermate dei tre relitti (© Rockstar Games)",
    "date": "consultata il 2026-12-06",
}
# Site route is south to north; the source guide numbers the same stops in reverse.
TRANS_REFS = (
    ("Dirt Merchants", "XUyCcyRm6PYEdUdXtspuPC", "Vedi il relitto accanto alla recinzione"),
    ("Sarena’s Bargain Store", "Z8WCKeKwe36ZhYDxLD2cJC", "Vedi il relitto sulla piazzola tra le roulotte"),
    ("Kolt & Associates", "5fkNUt7TRE8gGpLKDFVW3C", "Vedi il relitto nel garage aperto"),
)


def with_transgressor_references(row):
    procedure = row["procedure"]
    steps = procedure["steps"]
    refs = {landmark: (asset, label) for landmark, asset, label in TRANS_REFS}
    matched = [[landmark for landmark in refs if landmark in step["action"]] for step in steps]
    if len(matched) != len(refs) or any(len(m) != 1 for m in matched) or {m[0] for m in matched} != refs.keys():
        return row
    return {**row, "procedure": {**procedure, "steps": [
        {**step, "wyman_screenshot": refs[m[0]]} for step, m in zip(steps, matched, strict=True)
    ]}, "sources": [*row["sources"], TRANS_SOURCE]}


def render_step_reference(step):
    reference = step.get("wyman_screenshot")
    if reference is None:
        return ""
    asset, label = reference
    link = "https://cdn.mos.cms.futurecdn.net/" + asset + ".jpg"
    return ('<p class="ed-photo-link"><a href="' + escape(link, quote=True) + '">'
            + escape(label) + ' ↗</a><br><small>Schermata di gioco · GamesRadar+</small></p>')


def enrich(row):
    slug = row["id"]
    if slug == "wyman-transgressor":
        intro = {
            "title": START,
            "text": ("Con la Ultimate Edition, completa Thrillbillies nel Capitolo 2. Quando Wyman ti scrive su WhatUp, "
                     "apri Mappa → Esplorazione e cerca la voce per ritirare il Dominator Buggy. Segui l’indicatore "
                     "al Paradise Garage, vicino al Paradise RV Park a est di Watson Bay. Ritira il buggy e aspetta "
                     "il messaggio di Wyman prima di cercare i relitti."),
        }
        return with_transgressor_references({**row, "sections": [intro, *row["sections"]],
                                            "sources": [*row["sources"], *START_SOURCES]})
    if slug == "wyman-riata":
        return {
            **row,
            "procedure": {
                **row["procedure"],
                "requirements": ("Ultimate Edition e Transgressor già ritirato. Se il messaggio di Wyman "
                                 "non arriva, prova a scansionare il primo relitto a Key Lento con WAiNK. "
                                 "In una prova di Rare Thief la scansione ha fatto comparire "
                                 "«Cerca i Riata» in Mappa → Esplorazione anche senza il messaggio."),
            },
            "sources": [*row["sources"], RIATA_SOURCE],
        }
    if slug == "wyman-kit-car":
        shared = "Due pagamenti per due auto diverse"
        if sum(s["title"] == shared for s in row["sections"]) != 1:
            raise ValueError("Missing or ambiguous Wyman reward section")
        rewards = [
            {"title": REYNOLDS,
             "text": "Dopo aver scansionato i cinque telai, paga 1.500 dollari a Wyman e ritira la Reynolds allo sfasciacarrozze."},
            {"title": DEVIANT,
             "text": "In una chiamata successiva Wyman ti propone la Deviant per altri 1.000 dollari. Puoi ritirarla senza altre scansioni."},
        ]
        return {**row, "sections": [section for item in row["sections"]
                                    for section in (rewards if item["title"] == shared else [item])]}
    return row


def navigation(slug, url):
    if slug not in {item[0] for item in SERIES}:
        return ""
    return ('<nav class="ed-related" aria-label="Percorso Wyman">'
            + "".join(f'<span aria-current="page">{i}. {label}</span>' if target == slug
                      else '<a href="' + escape(url(f"articoli/{target}/"), quote=True) +
                      f'">{i}. {label}</a>'
                      for i, (target, label) in enumerate(SERIES, 1)) + '</nav>')
