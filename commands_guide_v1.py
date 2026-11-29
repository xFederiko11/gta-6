"""Accessible, data-driven rendering for the verified GTA VI hidden-controls guide."""
from collections import Counter
from html import escape
from urllib.parse import urlsplit

GROUPS = ("Veicoli", "Combattimento", "Esplorazione", "Interazioni")
TONE_CLASSES = {"triangle", "circle", "cross", "square", "shoulder", "dpad", "stick", "neutral"}
APPROVED_SOURCE_HOSTS = {
    "pushsquare.com", "www.pushsquare.com",
    "howtovideogame.com", "www.howtovideogame.com",
    "as.com", "www.as.com",
    "support.rockstargames.com",
    "x.com", "www.x.com",
}


def validate_catalog(guide):
    commands = guide.get("commands")
    sources = guide.get("sources")
    if not isinstance(commands, list) or len(commands) < 20:
        raise ValueError("The hidden-controls catalog must contain at least 20 entries")
    if not isinstance(sources, list):
        raise ValueError("The hidden-controls guide needs a source registry")
    source_ids = [item.get("id") for item in sources]
    if len(source_ids) != len(set(source_ids)) or not all(source_ids):
        raise ValueError("Duplicate or missing command-source IDs")
    for source in sources:
        parsed = urlsplit(source.get("url", ""))
        if (parsed.scheme != "https" or parsed.hostname not in APPROVED_SOURCE_HOSTS
                or parsed.username is not None or parsed.password is not None
                or parsed.query or parsed.fragment or not parsed.path.startswith("/")):
            raise ValueError("Unapproved command-source URL")
    command_ids = [item.get("id") for item in commands]
    dedupe_keys = [item.get("dedupe_key") for item in commands]
    if (len(command_ids) != len(set(command_ids)) or not all(command_ids)
            or len(dedupe_keys) != len(set(dedupe_keys)) or not all(dedupe_keys)):
        raise ValueError("Duplicate or missing hidden-control IDs")
    counts = Counter(item.get("group") for item in commands)
    if set(counts) != set(GROUPS) or any(counts[group] < 3 for group in GROUPS):
        raise ValueError("Each guide category needs at least three controls")
    original_items = [command.get("poster_item") for command in commands if command.get("poster_item") is not None]
    if original_items[:20] != list(range(1, 21)) or len(original_items) != len(set(original_items)):
        raise ValueError("The 20 numbered X-post entries must remain distinct in the catalog")
    for command in commands:
        if not all(isinstance(command.get(key), str) and command[key].strip()
                   for key in ("title", "function", "context")):
            raise ValueError("Each control needs a title, function, and context")
        if not command.get("input_steps") or not command.get("source_ids"):
            raise ValueError("Each control needs at least one input and cited source")
        if not set(command["source_ids"]).issubset(set(source_ids)):
            raise ValueError("A control refers to a missing source ID")
        for step in command["input_steps"]:
            if not step.get("verb") or not isinstance(step.get("keys"), list):
                raise ValueError("Every input step needs a verb and a key list")
            for key in step["keys"]:
                if key.get("tone") not in TONE_CLASSES or not key.get("label") or not key.get("name"):
                    raise ValueError("Invalid DualSense glyph metadata")
    return counts


def _key(glyph):
    tone = escape(glyph["tone"], quote=True)
    label = escape(glyph["label"])
    name = escape(glyph["name"], quote=True)
    return f'<kbd class="command-key command-key--{tone}" aria-label="{name}">{label}</kbd>'


def _infographic(counts, total):
    labels = (
        ("Veicoli", "VEICOLI", "#ff9b68"),
        ("Combattimento", "COMBATTIMENTO", "#ff67a9"),
        ("Esplorazione", "ESPLORAZIONE", "#a58aff"),
        ("Interazioni", "INTERAZIONI", "#48dcca"),
    )
    cards = []
    for index, (group, label, color) in enumerate(labels):
        column = index % 2
        row = index // 2
        x = 36 + column * 352
        y = 156 + row * 116
        cards.append(
            f'<g><rect x="{x}" y="{y}" width="330" height="96" rx="18" '
            f'fill="#222536" stroke="{color}" stroke-opacity=".7"/>'
            f'<text x="{x + 18}" y="{y + 38}" class="infographic-label">{label}</text>'
            f'<text x="{x + 18}" y="{y + 70}" class="infographic-count">{counts[group]} schede</text></g>'
        )
    return (
        '<figure class="commands-infographic" aria-labelledby="commands-graphic-title">'
        '<svg viewBox="0 0 720 390" role="img" aria-labelledby="commands-graphic-title commands-graphic-desc">'
        '<title id="commands-graphic-title">Infografica: i comandi DualSense di GTA 6</title>'
        '<desc id="commands-graphic-desc">Quattro categorie organizzano '
        + str(total) + ' schede. I colori distinguono i quattro simboli PlayStation.</desc>'
        '<defs><linearGradient id="commands-sunset" x1="0" x2="1">'
        '<stop offset="0" stop-color="#ff9b68"/><stop offset=".36" stop-color="#ff67a9"/>'
        '<stop offset=".7" stop-color="#a58aff"/><stop offset="1" stop-color="#48dcca"/>'
        '</linearGradient></defs>'
        '<rect x="2" y="2" width="716" height="386" rx="26" fill="#191c2a" stroke="url(#commands-sunset)" stroke-width="3"/>'
        '<text x="36" y="53" class="infographic-kicker">DUALSENSE · SCHEMA DEFAULT</text>'
        f'<text x="36" y="111" class="infographic-title">{total} COMANDI · 4 CATEGORIE</text>'
        '<g aria-hidden="true">'
        '<circle cx="475" cy="73" r="24" fill="#222536" stroke="#74d9aa" stroke-width="3"/>'
        '<text x="475" y="82" text-anchor="middle" class="infographic-glyph" fill="#74d9aa">△</text>'
        '<circle cx="535" cy="73" r="24" fill="#222536" stroke="#ff737b" stroke-width="3"/>'
        '<text x="535" y="82" text-anchor="middle" class="infographic-glyph" fill="#ff737b">○</text>'
        '<circle cx="595" cy="73" r="24" fill="#222536" stroke="#8abaff" stroke-width="3"/>'
        '<text x="595" y="82" text-anchor="middle" class="infographic-glyph" fill="#8abaff">×</text>'
        '<circle cx="655" cy="73" r="24" fill="#222536" stroke="#ff8cc8" stroke-width="3"/>'
        '<text x="655" y="82" text-anchor="middle" class="infographic-glyph" fill="#ff8cc8">□</text>'
        '</g>'
        + "".join(cards)
        + '<figcaption>Infografica vettoriale editoriale: categorie e simboli dei tasti, non una schermata di gioco.</figcaption></figure>'
    )

def _card(command, number, source_map):
    source_links = " · ".join(
        f'<a href="#fonte-{escape(source_id, quote=True)}">{escape(source_map[source_id]["name"])}</a>'
        for source_id in command["source_ids"]
    )
    input_html = []
    for index, step in enumerate(command["input_steps"]):
        keys = '<span class="command-key-sequence">' + ' + '.join(_key(item) for item in step["keys"]) + '</span>'
        if index:
            input_html.append('<span class="command-then" aria-hidden="true">' + escape(step.get("connector", "poi")) + '</span>')
        input_html.append(
            f'<span class="command-input-step"><span class="command-input-verb">'
            f'{escape(step["verb"])}</span>{keys}</span>'
        )
    display_number = command.get("poster_item") or number
    label = escape(f'Scheda {display_number}: {command["title"]}', quote=True)
    return (
        '<li><label class="command-card">'
        f'<input type="checkbox" data-guide-step="{number}" aria-label="{label}">'
        f'<span class="command-number" aria-hidden="true">{display_number:02d}</span>'
        '<span class="command-card-body">'
        f'<span class="command-card-group">{escape(command["group"])}</span>'
        f'<strong class="command-card-title">{escape(command["title"])}</strong>'
        f'<span class="command-controls" aria-label="Combinazione: {label}">'
        + "".join(input_html)
        + '</span>'
        + f'<span class="guide-step-text"><strong>Funzione:</strong> {escape(command["function"])}</span>'
        + f'<span class="command-context"><strong>Quando usarlo:</strong> {escape(command["context"])}</span>'
        + f'<span class="command-card-sources">Fonti: {source_links}</span>'
        + '</span></label></li>'
    )


def render(guide):
    counts = validate_catalog(guide)
    commands = guide["commands"]
    sources = {item["id"]: item for item in guide["sources"]}
    import hashlib
    import json
    version = hashlib.sha256(json.dumps(commands, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    guide_id = escape(guide["id"], quote=True)
    total = len(commands)
    groups = []
    number = 0
    for group in GROUPS:
        cards = []
        for command in commands:
            if command["group"] != group:
                continue
            number += 1
            cards.append(_card(command, number, sources))
        anchor = "comandi-" + group.casefold()
        groups.append(
            f'<section class="command-group" id="{escape(anchor, quote=True)}">'
            f'<div class="command-group-heading"><h3>{escape(group)}</h3>'
            f'<span>{counts[group]} schede</span></div>'
            '<ol class="command-card-list">' + "".join(cards) + '</ol></section>'
        )
    return (
        '<section id="passaggi" class="commands-guide-section">'
        '<div id="procedura" class="v-tutorial">'
        f'<div class="commands-guide" data-guide-steps="{guide_id}" data-guide-version="{version}">'
        f'<div class="guide-steps-header"><span class="eyebrow">{total} VOCI VERIFICATE</span>'
        f'<span class="guide-steps-count" data-guide-count aria-live="polite">0 / {total}</span></div>'
        '<h2>🎯 Procedura passo passo</h2>'
        + _infographic(counts, total)
        + '<nav class="command-category-nav" aria-label="Categorie dei comandi">'
        + "".join(f'<a href="#comandi-{group.casefold()}">{escape(group)} · {counts[group]}</a>' for group in GROUPS)
        + '</nav>'
        + "".join(groups)
        + '<progress class="guide-steps-progress" max="' + str(total) + '" value="0" aria-label="Comandi segnati come provati"></progress>'
        + '<div class="guide-steps-footer"><span data-guide-feedback role="status" aria-live="polite">'
        + '<strong>Solo su questo dispositivo</strong>: le spunte restano qui, senza collegamento PSN.</span>'
        + f'<button class="guide-copy" type="button" data-guide-copy>📋 Copia i {total} comandi</button></div>'
        + '</div></div></section>'
        + '<aside class="commands-maintenance"><strong>Aggiornamenti futuri</strong>'
        + '<p>Il catalogo separa combinazione, funzione, contesto, categoria e fonti per ogni scheda. '
        + 'Quando un nuovo comando è verificato, si aggiunge una voce con ID univoco e fonte; '
        + 'conteggio, infografica e indice si aggiornano dal catalogo. Se il totale supera 20, aggiorna anche titolo e riepilogo SEO.</p></aside>'
    )


def render_sources(guide):
    source_html = "".join(
        f'<li id="fonte-{escape(item["id"], quote=True)}"><a href="{escape(item["url"], quote=True)}" '
        f'target="_blank" rel="noopener noreferrer">{escape(item["name"])} ↗</a> '
        f'<span>{escape(item["scope"])}</span></li>'
        for item in guide["sources"]
    )
    return (
        '<details class="source-details commands-source-details" id="fonte-guida">'
        '<summary>🔎 Fonti e verifica delle 20 voci</summary>'
        '<p>Le venti voci dell’infografica sono state confrontate con fonti di gameplay e con la documentazione '
        'Rockstar sulle impostazioni. Le combinazioni si riferiscono allo schema Default; gli schemi alternativi '
        'e la resistenza DualSense si gestiscono in Impostazioni.</p>'
        '<ul class="command-source-list">' + source_html + '</ul>'
        '<p><strong>Correzioni applicate:</strong> la voce 4 descrive l’ispezione a piedi da fermi, non una visuale '
        'interna dell’auto. Per la mappa (voce 8), la fonte indica blu scuro per gli interni accessibili e blu '
        'chiaro per quelli non accessibili. Le armi dorate uniche (voce 19) si conservano riponendole nel bagagliaio '
        'o nell’armadietto del negozio d’armi. Le stesse icone possono avere funzioni diverse a seconda del contesto; '
        'la lista raggruppa le varianti della stessa azione per evitare doppioni.</p>'
        '<p>Il post X è il punto di partenza. Non viene copiata la sua immagine: l’infografica qui sopra è vettoriale '
        'e realizzata per questa guida.</p>'
        '</details>'
    )
