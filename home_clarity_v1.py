"""Simple, image-free homepage for GTA VI Italia.

It uses only existing guide records. Promotional Rockstar media is deliberately
excluded while reuse permission is undocumented.
"""
from html import escape


TRAILER_URL = "https://www.rockstargames.com/VI/launch-trailer"
SOCIAL_URL = "https://x.com/xFederiko11"


def render(guides, url, article_cards=""):
    cards = []
    for guide in guides:
        title = guide.get("safe_title") or guide["title"]
        summary = guide.get("seo_description") or guide.get("summary", "")
        tag = guide.get("tag") or "Guida"
        path = url(guide["canonical_path"])
        search = " ".join((title, guide["title"], summary, tag))
        spoiler = (
            '<span class="hc-spoiler">Avviso spoiler</span>'
            if guide.get("spoiler") else ""
        )
        cards.append(
            '<li class="hc-card" data-guide-card data-search="'
            + escape(search, quote=True) + '">'
            '<article><div class="hc-card-meta"><span>' + escape(tag) + '</span>'
            + spoiler + '</div><h3><a href="' + escape(path, quote=True) + '">'
            + escape(title) + '</a></h3><p>' + escape(summary) + '</p>'
            '<a class="hc-card-link" href="' + escape(path, quote=True)
            + '">Apri la guida <span aria-hidden="true">↗</span></a></article></li>'
        )

    categories = [
        ("Missioni e attività", "guide-e-tutorial/"),
        ("Veicoli", "veicoli/"),
        ("Collezionabili", "collezionabili/percorsi/"),
        ("Trofei", "trofei/roadmap-platino/"),
        ("100%", "trofei/100-percento/"),
    ]
    category_links = "".join(
        '<a class="hc-chip" href="' + escape(url(path), quote=True) + '">'
        + escape(label) + '<span aria-hidden="true">→</span></a>'
        for label, path in categories
    )

    return (
        '<div class="home-clarity" data-home-clarity>'
        '<section class="hc-hero" aria-labelledby="hc-hero-title">'
        '<div class="hc-shell hc-hero-inner"><div>'
        '<p class="hc-eyebrow">GTA VI · GUIDE PER PS5</p>'
        '<h1 id="hc-hero-title">Leonida, un passo alla volta.</h1>'
        '<p class="hc-hero-text">Scegli cosa vuoi fare. Trova la guida giusta e segui i passaggi con calma.</p>'
        '<a class="hc-trailer" href="' + TRAILER_URL + '" target="_blank" '
        'rel="noopener noreferrer">Pagina ufficiale del Launch Trailer <span aria-hidden="true">↗</span></a>'
        '</div><span class="hc-hero-mark" aria-hidden="true">VI</span></div></section>'
        '<section class="hc-actions hc-shell" id="hc-actions" aria-labelledby="focus-title">'
        '<p class="hc-eyebrow">UN SOLO GIOCO · TANTI OBIETTIVI</p>'
        '<h2 id="focus-title">Cosa vuoi fare?</h2>'
        '<p class="hc-intro">Cerca una guida oppure scegli un percorso.</p>'
        '<div class="hc-search-wrap"><form class="hc-search" role="search" id="hc-search-form">'
        '<label class="hc-sr-only" for="hc-query">Cerca tra le guide</label>'
        '<input id="hc-query" type="search" autocomplete="off" placeholder="Es. trovare un’auto o un trofeo" '
        'aria-autocomplete="list" aria-controls="hc-suggestions" aria-expanded="false">'
        '<button type="submit">Cerca</button></form>'
        '<ul class="hc-suggestions" id="hc-suggestions" role="listbox" '
        'aria-label="Suggerimenti di ricerca" hidden></ul></div>'
        '<p class="hc-results" id="hc-results" aria-live="polite"></p>'
        '<nav class="hc-shortcuts" aria-label="Percorsi principali">' + category_links + '</nav>'
        '</section>'
        '<section class="hc-guides hc-shell" id="hc-guide-list" aria-labelledby="hc-guides-title">'
        '<div class="hc-section-head"><div><p class="hc-eyebrow">PASSI CHIARI, FONTI INDICATE</p>'
        '<h2 id="hc-guides-title" tabindex="-1">Scegli una guida</h2></div>'
        '<a href="' + escape(url("guide-e-tutorial/"), quote=True)
        + '" class="hc-all-guides">Apri l’indice completo <span aria-hidden="true">↗</span></a></div>'
        '<ol class="hc-grid" id="hc-grid">' + "".join(cards) + '</ol>'
        '<p class="hc-empty" id="hc-empty" hidden>Non trovo una guida con queste parole. Prova un’altra ricerca o scegli un percorso qui sopra.</p>'
        '<nav class="hc-pagination" id="hc-pagination" aria-label="Pagine delle guide" hidden></nav>'
        '</section>'
        + article_cards +
        '<section class="hc-note hc-shell" aria-label="Informazioni sul sito">'
        '<p>Ogni guida indica le proprie fonti. Per seguire gli aggiornamenti, visita <a href="' + SOCIAL_URL
        + '" target="_blank" rel="noopener noreferrer">X @xFederiko11 ↗</a>.</p>'
        '</section></div>'
    )
