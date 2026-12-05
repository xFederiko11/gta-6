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
        return {**row, "sections": [intro, *row["sections"]], "sources": [*row["sources"], *START_SOURCES]}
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
