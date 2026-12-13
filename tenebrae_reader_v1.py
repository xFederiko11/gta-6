"""Reader-only follow-up for the released Tenebrae Lux guide."""

ARTICLE = "gta-vi-tenebrae-lux-primo-puzzle-feng-shui"
WALKTHROUGH = "https://www.youtube.com/watch?v=Nm_UBzpGg2g"
LAYOUTS = "https://www.gtaboom.com/gta-6-tenebrae-lux-guide-every-puzzle-solution-all-11-notes-and-the-secret-ending-7d73"


def enrich(row):
    """Add a spoiler-labelled reference without changing the historical release."""
    if row["id"] != ARTICLE:
        return row
    return {
        **row,
        "sections": [
            {
                "title": "Il tuo tabellone è diverso?",
                "text": "Se hai riaperto Tenebrae Lux dalla JoySystem di casa, puoi incontrare "
                        "schemi diversi. Confronta la posizione di tutti i pezzi, non solo il loro "
                        "numero, con le schermate mostrate da GTA Series Videos o GTA BOOM nelle fonti "
                        "qui sotto. Segui una soluzione solo se riconosci lo stesso schema. "
                        "Entrambi gli approfondimenti mostrano anche i finali: fermati al tuo schema "
                        "se vuoi evitare spoiler.",
            },
            *row["sections"],
        ],
        "sources": [
            *row["sources"],
            {"url": WALKTHROUGH, "name": "GTA Series Videos · schemi e soluzioni (spoiler)",
             "date": "2026-12-10"},
            {"url": LAYOUTS, "name": "GTA BOOM · schemi da confrontare (spoiler)",
             "date": "2026-12-09"},
        ],
    }
