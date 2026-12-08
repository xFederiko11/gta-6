"""Reviewed original media references for the published masks guide only."""
from html import escape
from html.parser import HTMLParser

PATH = "articoli/gta-vi-maschere-ps5-come-indossarle/"
CLIPS = (
    ("6n_NmMcxu-8", 88), ("6n_NmMcxu-8", 28), ("06Syk3Ymxdg", 0),
    ("FDb7ZiBc_TQ", 0), ("9qpu1Wh1SVo", 417), ("9qpu1Wh1SVo", 643),
    ("HJ-pW1mAuZA", 405), ("RpjKt66qS2o", 75), ("9qpu1Wh1SVo", 717),
)
GALLERY = "https://fbritoferreira.github.io/gta6/screenshots/"
SCREENSHOTS = {
    1: ("gta6-clothing-pickups-009.webp", "il banco rosso della mascherina chirurgica a Caruso Quay"),
    2: ("gta6-clothing-pickups-006.webp", "il banco di legno dietro la casa dipinta di Capri"),
}


def render(step, index):
    video = step["video_ref"]
    identifier, start = CLIPS[index - 1]
    if (video["id"], video["start"]) != (identifier, start):
        raise ValueError("Mask video source or timestamp was not reviewed for this step")
    time = f"{start//60}:{start%60:02d}"
    url = f"https://www.youtube.com/watch?v={identifier}&t={start}s"
    # Match the uploader returned by YouTube for these two public IDs.
    uploader_labels = {
        "06Syk3Ymxdg": "Boss Fight Database · ring, incontro e maschera",
        "FDb7ZiBc_TQ": "GTA 6 Fast Facts · insegna e reparto Sports Masks",
    }
    label = escape(uploader_labels.get(identifier, video["label"]))
    screenshot = SCREENSHOTS.get(index)
    return (
        f'<div class="v-step-video" data-mask-step-video="{index}" data-step-video-id="{identifier}" '
        f'data-step-video-seconds="{start}">'
        f'<strong>Riferimento video · <time datetime="PT{start}S">{time}</time></strong>'
        '<button type="button" class="v-step-video-open" data-step-video-open hidden>'
        '<span class="v-step-video-play" aria-hidden="true">▶</span>'
        f'<span><strong>Guarda da {time}</strong><small>{label} · si carica solo al tocco</small></span></button>'
        '<div class="v-step-video-slot" data-step-video-slot aria-live="polite"></div>'
        f'<p class="v-step-video-note"><a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">'
        f'Apri su YouTube da {time} ↗</a></p></div>'
        + (f'<p class="ed-photo-link"><a href="{GALLERY}{screenshot[0]}" target="_blank" rel="noopener noreferrer">'
           f'Apri lo screenshot di gioco: {escape(screenshot[1])} ↗</a><br>'
           '<small>Riferimento esterno · Open GTA 6 Map · immagine non ripubblicata.</small></p>' if screenshot else "")
    )


def validate_page(page, canonical):
    class Players(HTMLParser):
        def __init__(self):
            super().__init__()
            self.refs = []
            self.canonical = []
            self.eager = False

        def handle_starttag(self, tag, attrs):
            values = dict(attrs)
            if tag == "link" and values.get("rel") == "canonical":
                self.canonical.append(values.get("href"))
            if tag == "iframe":
                self.eager = True
            if 'data-step-video-id' in values or 'data-step-video-seconds' in values:
                if (tag != "div" or len(values) != len(attrs)
                        or "v-step-video" not in (values.get("class") or "").split()):
                    raise ValueError("Unexpected video markup in masks guide")
                self.refs.append(tuple(values.get(k) for k in (
                    "data-mask-step-video", "data-step-video-id", "data-step-video-seconds")))

    parsed = Players()
    parsed.feed(page)
    parsed.close()
    expected = [(str(i), identifier, str(start)) for i, (identifier, start) in enumerate(CLIPS, 1)]
    if parsed.canonical != [canonical] or parsed.eager or parsed.refs != expected:
        raise ValueError("Unexpected player count, identity, order or timestamp for masks guide")
