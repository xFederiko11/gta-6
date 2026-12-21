"""Select, build and verify one source-reviewed article in the scheduled Pages run."""
import editorial_claim_labels as claims
import argparse
from datetime import date, datetime, time, timedelta
from difflib import SequenceMatcher
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from time import sleep
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import xml.etree.ElementTree as ET
import article_reliability_v1 as reliability
from zoneinfo import ZoneInfo

BASE = "https://xfederiko11.github.io/gta-6/"
ROOT = Path("_site")
QUEUE = Path("data/daily_editorial_queue.json")
LEDGER = Path("data/daily_editorial_releases.json")
MEDIA = Path("editorial/media")
ROME = ZoneInfo("Europe/Rome")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
OFFICIAL = {"www.rockstargames.com", "support.rockstargames.com", "www.playstation.com"}
OFFICIAL_REVIEWED_XBOX = {
    "https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/",
    "https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/",
}
INDEPENDENT = {"www.powerpyx.com", "www.gtabase.com", "www.pcgamer.com", "gtaseries.com",
               "www.ign.com", "insider-gaming.com"}
COMMUNITY = {"www.reddit.com", "x.com", "gtaforums.com", "gta.fandom.com"}
CATEGORIES = {"News e patch", "Approfondimenti", "Guide legittime", "Missioni", "Veicoli",
              "Garage", "Trofei", "Collezionabili", "Trucchi", "Glitch"}
PUBLISHABLE = {"Ufficiale", "Verificata", "Community", "Working", "Per affermazione"}


class FixedHost(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get(url, maximum, *, opener=None):
    opener = opener or build_opener(FixedHost()).open
    request = Request(url, headers={"User-Agent": "GTA-VI-Italia-editorial/1.0",
                                    "Cache-Control": "no-cache"})
    with opener(request, timeout=8) as response:
        if response.status != 200 or response.url != url:
            raise ValueError("HTTP response did not match the reviewed URL")
        payload = response.read(maximum + 1)
    if len(payload) > maximum:
        raise ValueError("HTTP response exceeds limit")
    return payload


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.chunks = []
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip = True

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.skip = False

    def handle_data(self, value):
        if not self.skip:
            self.chunks.append(value)


def normalized(value):
    return " ".join(re.findall(r"\w+", value.casefold()))


def snapshot(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_snapshot(path, rows):
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def status_label(row):
    return "Fonti ufficiali" if row["status"] == "Ufficiale" else row["status"]


def path_for(row):
    return "articoli/" + row["id"] + "/"


def releases():
    return snapshot(LEDGER)


def release_at(path):
    return next((row for row in releases() if path_for(row) == path), None)


def publication_time(row):
    return datetime.combine(date.fromisoformat(row["published"]), time.min, ROME)


def field(value, minimum, maximum):
    if not isinstance(value, str) or not minimum <= len(value.strip()) <= maximum:
        raise ValueError("missing or invalid editorial text")


def web_url(value, hosts=None):
    parts = urlsplit(value)
    if (parts.scheme != "https" or not parts.hostname or parts.netloc != parts.hostname
            or parts.fragment or any(c.isspace() for c in value)
            or (hosts is not None and parts.hostname not in hosts)):
        raise ValueError("URL outside the allowed sources")
    return parts.hostname


def step_video(step):
    video = step.get("video_ref")
    if video is None:
        return ""
    if (not isinstance(video, dict) or set(video) != {"id", "start", "label"}
            or not isinstance(video["id"], str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video["id"])
            or type(video["start"]) is not int or not 0 <= video["start"] <= 21600):
        raise ValueError("Invalid reviewed step video")
    field(video["label"], 8, 105)
    link = f"https://www.youtube.com/watch?v={video['id']}"
    if video["start"]:
        link += f"&t={video['start']}s"
    return ('<p class="ed-photo-link"><a href="'+escape(link, quote=True)+'">'
            'Guarda il passaggio: '+escape(video["label"])+' ↗</a></p>')


def source_key(url):
    parts = urlsplit(url)
    return (parts.hostname.removeprefix("www."), parts.path.rstrip("/"))


def review(row, today):
    from PIL import Image
    from article_tags_v1 import TAG_DEFINITIONS

    if not SLUG.fullmatch(row["id"]) or not SLUG.fullmatch(row["topic"]):
        raise ValueError("invalid article or topic slug")
    if row["status"] not in PUBLISHABLE or row["category"] not in CATEGORIES:
        raise ValueError("source classification is not publishable")
    claims.validate(row, OFFICIAL)
    if row["status"] in {"Community", "Working"}:
        state = reliability.validate(row.get("reliability"),
                                     citations={source["url"] for source in row["sources"]},
                                     published=None, today=today, path=path_for(row))
        if state["state"] != row["status"].lower() or state["date"] != row["verified"]:
            raise ValueError("Editorial badge must match the current reviewed evidence")
    elif row.get("reliability"):
        raise ValueError("New reliability history requires a Community or Working candidate")
    if row["kind"] not in {"news", "evergreen"}:
        raise ValueError("invalid editorial format")
    if (row["kind"] == "news") != (row["category"] == "News e patch"):
        raise ValueError("news and guides require distinct categories")
    age = today - date.fromisoformat(row["verified"])
    if not timedelta(0) <= age <= timedelta(days=7 if row["kind"] == "news" else 45):
        raise ValueError("editorial verification has expired")
    field(row["title"], 18, 100)
    field(row["description"], 60, 165)
    field(row["answer"], 40, 440)
    field(row["value"], 24, 360)
    field(row["reviewer"], 2, 100)
    if not 2 <= len(row["sections"]) <= 8 or not 1 <= len(row["related"]) <= 4:
        raise ValueError("incomplete article or related pages")
    if row["kind"] == "evergreen" and row["category"] != "Approfondimenti" and not (row.get("claim_labels") and "procedure" not in row):
        guide = row["procedure"]
        for key in ("where", "requirements", "result", "warnings", "done"):
            field(guide[key], 6, 280)
        if not 2 <= len(guide["steps"]) <= 12:
            raise ValueError("incomplete tutorial steps")
        for step in guide["steps"]:
            field(step["action"], 10, 180)
            field(step["check"], 12, 220)
            step_video(step)
        from step_guide_maps_v1 import registry as map_registry
        mapped = map_registry()[0].get(path_for(row), {})
        for n, point in mapped.items():
            if n > len(guide["steps"]) or point["match"].casefold() not in guide["steps"][n-1]["action"].casefold():
                raise ValueError("Reviewed map must match the candidate step")
    for section in row["sections"]:
        field(section["title"], 8, 100)
        field(section["text"], 55, 900)
    if not 1 <= len(row["tags"]) <= 5 or len(set(row["tags"])) != len(row["tags"]):
        raise ValueError("missing or duplicate article tags")
    for tag in row["tags"]:
        if tag not in TAG_DEFINITIONS:
            raise ValueError("tag must be in the existing site taxonomy")
    for path in row["related"]:
        if not re.fullmatch(r"(?:[a-z0-9-]+/)+", path):
            raise ValueError("invalid internal link")
    if question := row.get("community"):
        field(question["question"], 12, 260)
        web_url(question["url"], COMMUNITY)
        if not re.search(r"/(?:status|comments|topic|threads?)/", urlsplit(question["url"]).path):
            raise ValueError("community URL must identify the original discussion")
    hosts = set()
    urls = set()
    if not 1 <= len(row["sources"]) <= 4:
        raise ValueError("missing or too many sources")
    evidence_hosts = set(reliability.SOCIAL_ROUTES) if row["status"] in {"Community", "Working", "Per affermazione"} else set()
    for source in row["sources"]:
        source_url = source["url"]
        host = web_url(source_url, None if source_url in OFFICIAL_REVIEWED_XBOX
                       else OFFICIAL | INDEPENDENT | evidence_hosts)
        key = (reliability.social_url(source["url"]) if host in evidence_hosts
               else source_key(source["url"]))
        field(source["name"], 3, 90)
        field(source["evidence"], 20, 165)
        published = date.fromisoformat(source["date"]) if source["date"] else None
        if published and published > date.fromisoformat(row["verified"]):
            raise ValueError("source date follows verification")
        hosts.add(host)
        urls.add(key)
    if len(urls) != len(row["sources"]):
        raise ValueError("duplicate source")
    if (row["status"] == "Ufficiale" and not hosts & OFFICIAL
            and not any(source["url"] in OFFICIAL_REVIEWED_XBOX for source in row["sources"])):
        raise ValueError("official article requires a primary official source")
    if row["status"] == "Verificata" and len({host.removeprefix("www.").removeprefix("support.") for host in hosts}) < 2:
        raise ValueError("verified article requires two independent sources")
    if row["kind"] == "news":
        stamp = row["sources"][0]["date"]
        if not stamp or today - date.fromisoformat(stamp) > timedelta(days=7):
            raise ValueError("news source has no current publication date")
    media = row.get("cover")
    if media is None:
        return  # Editorially verified text is publishable without a reviewed image.
    field(media["alt"], 18, 170)
    field(media["credit"], 3, 130)
    field(media["rights"], 20, 280)
    web_url(media["source"])
    if media["scope"] != "site-ongoing" or media["kind"] not in {"original_illustration", "approved_gameplay"}:
        raise ValueError("cover reuse was not approved for this site")
    if date.fromisoformat(media["review_by"]) < today:
        raise ValueError("media approval has expired")
    path = MEDIA / (row["id"] + ".jpg")
    data = path.read_bytes()
    if not 8_000 <= len(data) <= 1_600_000 or sha256(data).hexdigest() != media["sha256"]:
        raise ValueError("cover digest or file size mismatch")
    with Image.open(path) as image:
        if image.format != "JPEG" or image.size != (1200, 630):
            raise ValueError("cover must be a 1200 × 630 JPEG")
        image.verify()


def corroborate(row):
    source_texts = []
    for source in row["sources"]:
        # Social platforms may hide content and counters from anonymous requests.
        # The original permalink, firsthand status and metric/test were checked in
        # the evidence review; require reviewed excerpts and the exact signed row.
        if (row["status"] in {"Community", "Working"}
                and urlsplit(source["url"]).hostname in reliability.SOCIAL_ROUTES):
            source_texts.append(source["evidence"])
            continue
        page = VisibleText()
        page.feed(get(source["url"], 3_000_000).decode("utf-8", errors="replace"))
        source_texts.append(" ".join(page.chunks))
        if normalized(source["evidence"]) not in normalized(" ".join(page.chunks)):
            raise ValueError("reviewed source passage unavailable")
    if question := row.get("community"):
        page = VisibleText()
        page.feed(get(question["url"], 3_000_000).decode("utf-8", errors="replace"))
        if normalized(question["question"]) not in normalized(" ".join(page.chunks)):
            raise ValueError("community question unavailable")

    from editorial_originality_v1 import validate as review_originality
    review_originality(row, source_texts)


def duplicate(row, inventory, history, legacy_sources):
    path = path_for(row)
    title = normalized(row["title"])
    if path in inventory or any(SequenceMatcher(None, title, normalized(other)).ratio() >= .88
                                for other in inventory.values()):
        return True
    if row["kind"] == "news" and (source_key(row["sources"][0]["url"]) in legacy_sources or any(
            item["kind"] == "news" and source_key(item["sources"][0]["url"]) == source_key(row["sources"][0]["url"])
            for item in history)):
        return True
    content = normalized(" ".join(section["text"] for section in row["sections"]))
    return any(SequenceMatcher(None, content, normalized(
        " ".join(section["text"] for section in item["sections"]))).ratio() >= .85
        for item in history)


def select(queue, history, inventory, legacy_sources, today, check=corroborate):
    recent = sorted(history, key=lambda row: row["published"], reverse=True)[:3]
    recent_topics = {row["topic"] for row in recent}
    recent_categories = {row["category"] for row in recent[:1]}
    if not isinstance(queue, list) or any(not isinstance(row, dict) for row in queue):
        raise ValueError("invalid editorial queue")
    if len({str(row.get("id")) for row in queue}) != len(queue):
        raise ValueError("duplicate candidate id in editorial queue")
    ordered = sorted(queue, key=lambda row: (row.get("kind") != "news", str(row.get("topic")) in recent_topics,
                     not bool(row.get("community")), str(row.get("category")) in recent_categories,
                     row.get("kind") != "news", str(row.get("id", ""))))
    blocked = []
    for row in ordered:
        try:
            review(row, today)
            if duplicate(row, inventory, history, legacy_sources):
                raise ValueError("duplicates a published article")
            if not set(row["related"]) <= inventory.keys():
                raise ValueError("related article missing from inventory")
            check(row)
            return {**row, "published": today.isoformat()}, blocked
        except (KeyError, TypeError, OSError, ValueError) as error:
            slug = row.get("id", "")
            code = slug if isinstance(slug, str) and SLUG.fullmatch(slug) else "invalid-candidate"
            reason = str(error) if type(error) is ValueError and error.args else type(error).__name__
            blocked.append(f"{code}: {reason.replace(chr(10), ' ')}")
    return None, blocked or ["editorial queue is empty"]


def fingerprint(row):
    return sha256(json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def output(**values):
    if path := os.environ.get("GITHUB_OUTPUT"):
        with open(path, "a", encoding="utf-8") as file:
            for key, value in values.items():
                print(f"{key}={value}", file=file)


def stage():
    from article_chronology_v1 import inventory

    now = datetime.now(ROME)
    today = now.date()
    history = releases()
    known = {path: title for path, title, _, _ in inventory()}
    sources = {source_key(source["url"]) for item in snapshot(Path("data/articles.json"))["articles"]
               for source in item["sources"]}
    queue = snapshot(QUEUE)
    registered = {row["id"] for row in history}
    pending = {row.get("id") for row in (queue if isinstance(queue, list) else []) if isinstance(row, dict)
               and isinstance(row.get("id"), str) and row["id"] not in registered
               and path_for(row) not in known}
    from editorial_slots_v1 import candidates
    available, slots = candidates(queue, history, now)
    row, blocked = select(available, history, known, sources, today)
    if row:
        row["release_slot"] = slots[row["id"]]
    if row:
        pending.discard(row["id"])
    print("DAILY_EDITORIAL_QUEUE_PENDING", len(pending))
    coverage = (f"Candidati restanti dopo questo ciclo: {len(pending)}. "
                "Fonti e qualità restano da verificare al ciclo di selezione; i media mancanti non bloccano la pubblicazione.")
    if not pending:
        coverage = "Coda esaurita: nessun articolo futuro pronto alla selezione."
    for entry in blocked:
        print("EDITORIAL_BLOCK", entry)
    status = "NO RELEASE (quality, source or available slot)"
    if row:
        write_snapshot(LEDGER, [*history, row])
        status = "CANDIDATE " + row["id"]
        output(candidate=row["id"], date=row["published"], fingerprint=fingerprint(row), slot=row["release_slot"])
    print("DAILY_EDITORIAL", status)
    if path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(path, "a", encoding="utf-8") as file:
            print("### Redazione quotidiana del sito\n", status, sep="", file=file)
            print("\n" + coverage, file=file)
            for entry in blocked:
                print("- " + escape(entry), file=file)


def persist(candidate, published, expected, slot=""):
    from editorial_slots_v1 import aware
    if slot and aware(slot).date().isoformat() > published:
        raise ValueError("slot follows release date")
    matching = [row for row in snapshot(QUEUE) if row["id"] == candidate]
    history = releases()
    if len(matching) != 1 or any(row["id"] == candidate or (slot and row.get("release_slot") == slot) for row in history):
        raise ValueError("release no longer matches the queue or day")
    row = {**matching[0], "published": published}
    if slot:
        row["release_slot"] = aware(slot).isoformat()
    if fingerprint(row) != expected:
        raise ValueError("release does not match the QA candidate")
    write_snapshot(LEDGER, [*history, row])


PS5_LICENSE_ID = "gta-vi-ps5-lucchetto-ripristino-licenze"
PS5_LICENSE_SOURCE = "https://www.playstation.com/it-it/support/games/gta-vi-game/"


def ps5_license_shortcut(article_id, step):
    if article_id != PS5_LICENSE_ID or step != 1:
        return ""
    return (
        '<aside class="ed-photo-link" aria-label="Scorciatoia per ripristinare la licenza">'
        '<p><strong>Prova prima dalla scheda del gioco</strong></p>'
        '<p>Evidenzia GTA VI nella Home o nella Raccolta giochi, senza avviarlo. '
        'Premi <kbd>OPTIONS</kbd> e scegli <strong>Ripristina licenza</strong>.</p>'
        '<p><small>Schema del menu, non uno screenshot. Se la voce non compare, '
        'segui il percorso dalle Impostazioni descritto qui sopra. '
        '<a href="#fonte-ps5-licenza-rapida">Fonte: PlayStation</a>.</small></p></aside>'
    )


def build(write, layout, url, crumbs):
    from article_tags_v1 import with_visual_topics
    from editorial_photo_links_v1 import load as photo_links, render as photo_link, source as photo_source
    from editorial_inline_media_v1 import load as inline_media, render as inline_image
    from reviewed_gameplay_v1 import render as gameplay
    from garage_orientation_v1 import STOCK_305_PATH, STYLE_PLACES_PATH, stock_305_style_link, style_map_source
    from step_guide_maps_v1 import render_for as step_map
    from mask_step_media_v1 import PATH as MASKS, render as mask_media
    from wyman_reader_v1 import START, enrich, navigation, render_step_reference
    from xbox_cloud_tv_v1 import enrich as xbox_tv_update
    paths = []
    history = releases()
    unknown = set(reliability.registered()) - {path_for(row) for row in history}
    if unknown:
        raise ValueError("Unknown reviewed daily article path: " + ", ".join(sorted(unknown)))
    presented = [xbox_tv_update(enrich(row)) for row in history]
    references = photo_links(presented)
    inline = inline_media(presented)
    for released, row in zip(history, presented, strict=True):
        path = path_for(row)
        published = escape(row["published"])
        title = escape(row["title"])
        visuals = references.get(row["id"], {})
        inline_steps = inline.get(row["id"], {})
        checks = reliability.history_for(path, row.get("reliability"))
        cited = reliability.add_review_sources(checks, row["sources"])
        if checks is not None:
            reliability.validate(checks, citations={source["url"] for source in cited},
                                 published=None, today=datetime.now(ROME).date(), path=path)
            if any(reliability.day(item["date"]) < reliability.day(row["published"])
                   for item in reliability.registered().get(path, [])):
                raise ValueError(f"{path}: an update predates publication")
            checks = reliability.presented(checks)
            cited = reliability.add_review_sources(checks, row["sources"])
        body = (crumbs([("Articoli", "articoli/"), (row["title"], path)])
                + '<article class="ed-article" data-daily-editorial="' + fingerprint(released) + '">'
                + '<header class="ed-intro"><h1>' + title + '</h1>'
                + '<p class="ed-byline"><time datetime="' + published + '">' + published
                + '</time> · ' + ('' if checks else escape(status_label(row)) + ' · ') + escape(row["category"]) + '</p>'
                + reliability.render(checks) + claims.badge(row,'answer') + '<p>' + escape(row["answer"]) + '</p></header>')
        if row.get("cover") is None and not inline_steps:
            body += '<p class="ed-photo-link"><small>Supporto visivo in aggiornamento: la guida è già consultabile.</small></p>'
        def render_section(section):
            return ('<section class="ed-section"><h2>' + escape(section["title"]) + '</h2><p>'
                    + claims.badge(row,'section-'+str(row['sections'].index(section)+1)) + escape(section["text"]) + '</p>'
                    + photo_link(visuals.get(section["title"]), url) + '</section>')

        sections = row["sections"]
        if row["id"] == "wyman-transgressor" and sections[0]["title"] == START:
            body += render_section(sections[0])
            sections = sections[1:]
        if row["kind"] == "evergreen" and row["category"] != "Approfondimenti" and not (row.get("claim_labels") and "procedure" not in row):
            guide = row["procedure"]
            body += '<dl class="ed-section">' + "".join(
                "<dt>" + label + "</dt><dd>" + claims.badge(row,key) + escape(guide[key]) + "</dd>"
                for label, key in (("Posizione", "where"), ("Prerequisiti", "requirements"),
                                   ("Risultato", "result"), ("Avvisi", "warnings"))) + "</dl>"
            step_scope = ' data-style-places' if path == STYLE_PLACES_PATH else ''
            body += '<h2>Passaggi</h2><ol class="ed-section"'+step_scope+'>' + "".join(
                f'<li data-editorial-step="{i}">' + claims.badge(row,f'step-{i}') + '<strong>' + escape(step["action"]) + "</strong><p>"
                + escape(step["check"]) + "</p>"
                + step_map(path, i, step["action"])
                + inline_image(inline_steps.get(i), url)
                + gameplay(path, i, step["action"])
                + ps5_license_shortcut(row["id"], i)
                + (stock_305_style_link(url()) if path == STOCK_305_PATH and i == 3 else "")
                + ('<p>Se cerchi i vestiti, <a href="' + escape(url(STOCK_305_PATH)+"#stock-305-orientation-title")
                   + '">apri la mappa di Stock 305</a>.</p>' if path == STYLE_PLACES_PATH and i == 3 else "")
                + (mask_media(step, i) if path == MASKS else step_video(step)) + render_step_reference(step) + photo_link(visuals.get(i), url) + "</li>"
                for i, step in enumerate(guide["steps"], 1)) + "</ol><p>" + claims.badge(row,"done") + escape(guide["done"]) + "</p>"
        body += "".join(render_section(section) for section in sections)
        body += navigation(row["id"], url)
        body += ('<section class="ed-sources" id="fonti-articolo"><h2>Fonti e approfondimenti</h2><ul>'
                 + "".join('<li><a href="' + escape(source["url"], quote=True) + '">'
                           + escape(source["name"]) + '</a> · ' + (escape(source["date"]) if source["date"] else
                             ('fonte di verifica' if source not in row["sources"] else 'consultata il ' + escape(row["verified"]))) + '</li>'
                           for source in cited) + (photo_source(url) if visuals else "")
                 + (('<li id="fonte-ps5-licenza-rapida"><a href="' + PS5_LICENSE_SOURCE
                     + '">PlayStation: scorciatoia dalla scheda di GTA VI</a></li>')
                    if row["id"] == PS5_LICENSE_ID else "")
                 + (style_map_source(original_tiles=True) if path == STYLE_PLACES_PATH else "") + '</ul></section>'
                 + '<nav class="ed-related" aria-label="Articoli correlati">'
                 + "".join('<a href="' + url(target) + '">' + escape(target.rstrip("/").split("/")[-1].replace("-", " ").capitalize())
                           + '</a>' for target in row["related"]) + '</nav></article>')
        card = url("assets/social-cards/" + cover_name(path))
        schema = {"@context": "https://schema.org", "@type": "NewsArticle" if row["kind"] == "news" else "Article",
                  "headline": row["title"], "description": row["description"], "url": url(path),
                  "datePublished": published, "inLanguage": "it-IT", "image": card, "keywords": with_visual_topics({
                      "title": row["title"], "summary": row["description"], "path": path
                  }, row["tags"]),
                  "author": {"@type": "Organization", "name": "GTA VI Italia", "url": url()},
                  "citation": [source["url"] for source in cited] + ([PS5_LICENSE_SOURCE]
                               if row["id"] == PS5_LICENSE_ID else [])}
        page = layout(row["title"], row["description"], path, body, "articles", card, structured=schema)
        write(path + "index.html", page)
        paths.append(path)
    return paths


def cover_name(path):
    from social_cards_v2 import cover_key
    from presentation_covers_v1 import public_name
    return public_name(path, cover_key(path))


def displayed_cover_digest(row):
    from presentation_covers_v1 import public_cover

    return (public_cover(path_for(row), row) or row["cover"])["sha256"]


def verify_page(page, row):
    card = BASE + "assets/social-cards/" + cover_name(path_for(row))
    expected = [f'<link rel="canonical" href="{BASE + path_for(row)}"',
                f'<meta property="og:image" content="{card}"',
                f'<meta name="twitter:image" content="{card}"',
                f'data-daily-editorial="{fingerprint(row)}"', 'data-article-cover="shared-social"',
                f'<meta name="robots" content="index,follow"', "datePublished", escape(row["description"])]
    if len(re.findall(r"<h1\b", page)) != 1 or any(value not in page for value in expected):
        raise ValueError("missing required article SEO or cover contract")
    if any(escape(source["url"], quote=True) not in page for source in row["sources"]):
        raise ValueError("missing source link")


def verified_cover_digest(page, row):
    if row.get("cover") is not None:
        return displayed_cover_digest(row)
    # The generated editorial card is not gameplay evidence or a reviewed attachment.
    if '<meta name="gta6:cover-kind" content="editorial_text_preview">' not in page:
        raise ValueError("unreviewed article requires a labelled editorial preview")
    values = re.findall(r'<meta name="gta6:cover-sha256" content="([a-f0-9]{64})">', page)
    if len(values) != 1:
        raise ValueError("missing or ambiguous editorial preview digest")
    return values[0]


def verify_sitemap(xml, row):
    locations = [node.text for node in ET.fromstring(xml).iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    if locations.count(BASE + path_for(row)) != 1:
        raise ValueError("missing or duplicate canonical URL in sitemap")


def browser_check(path):
    from playwright.sync_api import sync_playwright

    root = ROOT.resolve()

    def serve_artifact(route):
        url = route.request.url
        if not url.startswith(BASE):
            route.abort()
            return
        relative = urlsplit(url).path.removeprefix("/gta-6/")
        if relative.endswith("/"):
            relative += "index.html"
        target = (root / relative).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            route.fulfill(status=404, body="")
            return
        route.fulfill(path=str(target))

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("EDITORIAL_CHROMIUM"))
        for width in (390, 768, 1440):
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.route("**/*", serve_artifact)
            page.goto(BASE + path, wait_until="load")
            image = page.locator("h1 + figure img")
            if not image.is_visible() or image.evaluate("(img) => img.naturalWidth") != 1200:
                raise ValueError(f"cover missing at {width}px")
            if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                raise ValueError(f"article overflows at {width}px")
            page.close()
        browser.close()


def verify_local(candidate):
    row = next(row for row in releases() if row["id"] == candidate)
    path = path_for(row)
    page = (ROOT / path / "index.html").read_text(encoding="utf-8")
    verify_page(page, row)
    verify_sitemap((ROOT / "sitemap.xml").read_bytes(), row)
    for target in row["related"]:
        if not (ROOT / target / "index.html").is_file():
            raise ValueError("related page not present in final artifact")
    card = ROOT / "assets/social-cards" / cover_name(path)
    if sha256(card.read_bytes()).hexdigest() != verified_cover_digest(page, row):
        raise ValueError("deployed cover differs from reviewed bytes")
    browser_check(path)
    print("DAILY_EDITORIAL_QA_OK", path)


def verify_live(candidate):
    latest = max(releases(), key=lambda row: row["published"], default=None)
    if candidate:
        latest = next(row for row in releases() if row["id"] == candidate)
    if latest is None:
        return
    path = path_for(latest)
    for attempt in range(5):
        try:
            page = get(BASE + path, 2_000_000).decode("utf-8")
            verify_page(page, latest)
            verify_sitemap(get(BASE + "sitemap.xml", 500_000), latest)
            photo = get(BASE + "assets/social-cards/" + cover_name(path), 1_600_000)
            if sha256(photo).hexdigest() != verified_cover_digest(page, latest):
                raise ValueError("live cover differs from reviewed bytes")
            print("DAILY_EDITORIAL_PUBLIC_OK", BASE + path)
            if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
                with open(summary, "a", encoding="utf-8") as file:
                    print("Articolo verificato online: " + BASE + path, file=file)
            return
        except (OSError, ValueError) as error:
            if attempt == 4:
                raise
            print("DAILY_EDITORIAL_PUBLIC_RETRY", type(error).__name__)
            sleep(8)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("stage")
    store = sub.add_parser("persist")
    store.add_argument("candidate")
    store.add_argument("date")
    store.add_argument("fingerprint")
    store.add_argument("--slot", default="")
    local = sub.add_parser("verify-local")
    local.add_argument("candidate")
    live = sub.add_parser("verify-live")
    live.add_argument("--candidate", default="")
    args = parser.parse_args()
    if args.action == "stage":
        stage()
    elif args.action == "persist":
        persist(args.candidate, args.date, args.fingerprint, args.slot)
    elif args.action == "verify-local":
        verify_local(args.candidate)
    else:
        verify_live(args.candidate)


if __name__ == "__main__":
    main()
