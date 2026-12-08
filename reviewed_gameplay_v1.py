"""Reviewed guide-specific playback; no YouTube request before reader opt-in."""
from html import escape
from html.parser import HTMLParser

# Each timestamp is scoped to a named action and an observed gameplay reference.
CLIPS = {
    "articoli/circles-of-hell/": {
        2: ("Parla con Dave e Beelzebub", "hFyY5FSCG4g", 25,
            "FP Good Game · i due personaggi nel garage"),
    },
    "articoli/mill-station-radar-base/": {
        3: ("Distingui i due obiettivi del colpo", "pLGm-TSALdA", 280,
            "Maxemilio Gaming · capitolo dedicato alla cassaforte"),
        4: ("Cerca la poltrona nella stanza accanto al laboratorio", "pLGm-TSALdA", 350,
            "Maxemilio Gaming · capitolo dedicato al preparato"),
    },
    "articoli/quest-alieni-ufo/": {
        2: ("Segui gli indizi e poi torna a dormire", "ffKJWBXieXE", 624,
            "edepot · inizio del sogno con lo stesso protagonista"),
        6: ("Riporta l’alieno all’ascensore", "ffKJWBXieXE", 1948,
            "edepot · ritorno verso l’uscita, con spoiler"),
    },
    "articoli/the-final-flush-resistenza/": {
        1: ("Trova il poster nel bagno pubblico", "PuzqPPd3gF0", 88,
            "DonanımNET · capitolo dedicato al poster di The Final Flush"),
    },
    "articoli/vestiti-guardaroba-bagagliaio/": {
        2: ("Seleziona il tipo di abbigliamento", "VzIIbgwlbYg", 2095,
            "GamingWithOva · esempio di assortimento da Bargain World"),
    },
}
CAPTURES = {
    ("articoli/circles-of-hell/", 1): (
        "https://fbritoferreira.github.io/gta6/screenshots/random-event-032.webp",
        "Riconosci il garage illuminato di rosso e il divano",
    ),
}


def render(route, step, action):
    capture = CAPTURES.get((route, step))
    out = ""
    if capture and "riconosci il garage" in action.casefold():
        url, label = capture
        out = (f'<p class="ed-photo-link"><a href="{escape(url, quote=True)}">{escape(label)} ↗</a>'
               '<br><small>Schermata di gioco · Open GTA 6 Map, sul sito originale.</small></p>')
    clip = CLIPS.get(route, {}).get(step)
    if clip is None or clip[0].casefold() not in action.casefold():
        return out
    _, ident, start, label = clip
    stamp = f"{start//60}:{start%60:02d}"
    url = escape(f"https://www.youtube.com/watch?v={ident}&t={start}s", quote=True)
    return out + (
        f'<div class="v-step-video" data-reviewed-gameplay-step="{step}" data-step-video-id="{ident}" '
        f'data-step-video-seconds="{start}">'
        f'<strong>Gameplay · <time datetime="PT{start}S">{stamp}</time></strong>'
        '<button type="button" class="v-step-video-open" data-step-video-open hidden>'
        '<span class="v-step-video-play" aria-hidden="true">▶</span>'
        f'<span><strong>Guarda da {stamp}</strong><small>{escape(label)} · si carica al tocco</small></span></button>'
        '<div class="v-step-video-slot" data-step-video-slot aria-live="polite"></div>'
        f'<p class="v-step-video-note"><a href="{url}" target="_blank" rel="noopener noreferrer">'
        f'Apri su YouTube da {stamp} ↗</a></p></div>'
    )


def validate_page(page, canonical, base):
    route = canonical.removeprefix(base)
    class Review(HTMLParser):
        def __init__(self):
            super().__init__()
            self.refs = []
            self.canonicals = []
            self.eager = False

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag == "iframe":
                self.eager = True
            if tag == "link" and a.get("rel") == "canonical":
                self.canonicals.append(a.get("href"))
            if any(k in a for k in ("data-step-video-id", "data-step-video-seconds")):
                if tag != "div" or len(attrs) != len(a) or "v-step-video" not in a.get("class", "").split():
                    raise ValueError("Unexpected gameplay player markup")
                self.refs.append(tuple(a.get(key) for key in
                                       ("data-reviewed-gameplay-step", "data-step-video-id", "data-step-video-seconds")))
    review = Review()
    review.feed(page)
    review.close()
    expected = [(str(n), clip[1], str(clip[2])) for n, clip in CLIPS[route].items()]
    if review.eager or review.canonicals != [canonical] or review.refs != expected:
        raise ValueError("Unexpected gameplay video, route or timestamp")
