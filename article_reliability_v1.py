"""Reviewed editorial evidence, separate from reach and the release journal."""
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from xbox_cloud_tv_v1 import PATH as XBOX_CLOUD_PATH, WIRE_REMOTE, WIRE_TV

REGISTRY = Path("data/article-reliability-v1.json")
THRESHOLDS = {"views": 50, "interactions": 10}
INTERACTION_KINDS = {"reposts", "comments", "likes"}
LABELS = {
    "community": ("Community", "Due testimonianze indipendenti. Il risultato non è ancora verificato da noi."),
    "working": ("Working", "Funziona nelle condizioni indicate. Dopo una patch serve una nuova prova."),
    "official": ("Ufficiale", "La fonte ufficiale conferma quanto indicato qui, non le segnalazioni correlate."),
    "recheck": ("Da ricontrollare", "La prova precedente non basta per la versione attuale o ci sono risultati discordanti."),
}
PLATFORMS = {
    "PS5": {"PS5", "PS5 / PS5 Pro"},
    "PS5 Pro": {"PS5", "PS5 / PS5 Pro"},
    "Xbox Series X": {"Xbox Series X", "Xbox Series X|S"},
    "Xbox Series S": {"Xbox Series S", "Xbox Series X|S"},
}
OFFICIAL = {"www.rockstargames.com", "support.rockstargames.com", "www.playstation.com"}
SOCIAL_ROUTES = {
    "x.com": r"/[A-Za-z0-9_]+/status/\d+",
    "www.reddit.com": r"/r/[A-Za-z0-9_]+/comments/[A-Za-z0-9]+(?:/[\w-]+){0,2}/?",
    "gtaforums.com": r"/topic/\d+[\w-]*/?",
    "www.youtube.com": r"/(?:watch|shorts/[\w-]{11})",
}
PATH = re.compile(r"(?:[a-z0-9]+(?:-[a-z0-9]+)*/)+")


def checked_url(value):
    if not isinstance(value, str) or any(c.isspace() or ord(c) < 33 for c in value) or "\\" in value:
        raise ValueError("Invalid editorial evidence URL")
    parts = urlsplit(value)
    if parts.scheme != "https" or not parts.hostname or parts.netloc != parts.hostname or parts.path in ("", "/"):
        raise ValueError("Invalid editorial evidence URL")
    return parts


def social_url(value):
    parts = checked_url(value)
    if not re.fullmatch(SOCIAL_ROUTES.get(parts.hostname, r"(?!)"), parts.path):
        raise ValueError("Community evidence must identify an original public post")
    if parts.hostname == "www.youtube.com":
        video = (parts.path.split("/")[-1] if parts.path.startswith("/shorts/")
                 else parts.query.removeprefix("v="))
        if not re.fullmatch(r"[\w-]{11}", video):
            raise ValueError("Use the clean YouTube permalink")
        return "youtube", video
    if parts.hostname == "x.com":
        return "x", parts.path.rsplit("/", 1)[-1]
    if parts.hostname == "www.reddit.com":
        return "reddit", parts.path.split("/")[4].lower()
    return "gtaforums", re.match(r"/topic/(\d+)", parts.path)[1]


def clean(value, low=8, high=440):
    if not isinstance(value, str) or not low <= len(value.strip()) <= high:
        raise ValueError("Invalid editorial reliability text")
    return value


def day(value):
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("Expected YYYY-MM-DD")
    return result


def metric_stamp(item, urls, checked):
    if (not isinstance(item, dict) or type(item.get("value")) is not int or item["value"] < 0
            or not isinstance(item.get("url"), str) or item["url"] not in urls
            or item.get("count_type") not in {None, "at_least"}):
        return None
    try:
        stamp = datetime.fromisoformat(item["observed_utc"].replace("Z", "+00:00"))
    except (KeyError, AttributeError, ValueError):
        return None
    return stamp if (stamp.utcoffset() == timedelta(0)
                     and timedelta(0) <= checked - stamp.astimezone(ZoneInfo("Europe/Rome")).date()
                     <= timedelta(days=7)) else None


def metric_passes(signal, urls, checked):
    observed = metric_stamp(signal, urls, checked)
    if observed is None or not isinstance(signal.get("kind"), str):
        return False
    kind = signal["kind"]
    if kind == "views":
        return signal["value"] >= THRESHOLDS["views"] and "components" not in signal
    if kind in INTERACTION_KINDS:
        # Keep previously reviewed, single-metric evidence valid.
        return signal["value"] >= THRESHOLDS["interactions"] and "components" not in signal
    components = signal.get("components")
    if kind != "interactions" or not isinstance(components, list) or not 1 <= len(components) <= 3:
        return False
    stamps, seen, total, bounds = [], set(), 0, False
    for component in components:
        stamped = metric_stamp(component, {signal["url"]}, checked)
        if stamped is None:
            return False
        key = component.get("kind")
        if not isinstance(key, str) or key not in INTERACTION_KINDS or key in seen:
            return False
        stamps.append(stamped)
        seen.add(key)
        total += component["value"]
        bounds |= component.get("count_type") == "at_least"
    return (observed == min(stamps) and total == signal["value"] >= THRESHOLDS["interactions"]
            and (not bounds or signal.get("count_type") == "at_least"))


def validate(history, *, citations, published, today, path):
    if not isinstance(history, list) or not 1 <= len(history) <= 100:
        raise ValueError(f"{path}: missing editorial reliability history")
    previous = None
    for row in history:
        state, checked = row["state"], day(row["date"])
        if (state not in LABELS or checked > today or (previous and checked < day(previous["date"]))
                or (published and checked < day(published))):
            raise ValueError(f"{path}: invalid editorial reliability chronology")
        clean(row["note"])
        refs = row["sources"]
        if not isinstance(refs, list) or not refs or len(refs) != len(set(refs)) or not set(refs) <= citations:
            raise ValueError(f"{path}: evidence must be listed among the article sources")
        hosts = {checked_url(ref).hostname for ref in refs}
        xbox_official = path == XBOX_CLOUD_PATH and bool({WIRE_REMOTE, WIRE_TV}.intersection(refs))
        if state == "official" and not (hosts & OFFICIAL or xbox_official):
            raise ValueError(f"{path}: official source required")
        if state == "community":
            claim = clean(row["claim_id"], 3, 100)
            authors, originals, keys = set(), set(), set()
            for report in row["reports"]:
                if report["url"] not in refs or report["firsthand"] is not True or report["claim_id"] != claim:
                    raise ValueError(f"{path}: only reviewed firsthand reports count")
                authors.add(clean(report["author_id"], 2).strip().casefold())
                originals.add(clean(report["origin_id"], 2).strip().casefold())
                keys.add(social_url(report["url"]))
            if not (len(row["reports"]) == len(authors) == len(originals) == len(keys) == 2):
                raise ValueError(f"{path}: two independent original reports required")
            if not metric_passes(row.get("signal"), {r["url"] for r in row["reports"]}, checked):
                raise ValueError(f"{path}: no qualifying observed community signal")
        if state == "working":
            test = row["test"]
            version = clean(test["version"], 3, 60)
            if (test["platform"] not in PLATFORMS or not re.fullmatch(r"\d+(?:\.\d+){1,5}", version)
                    or not isinstance(test["steps"], list) or not 2 <= len(test["steps"]) <= 15):
                raise ValueError(f"{path}: exact game version and repeatable steps required")
            clean(test["outcome"])
            if test["evidence_url"] not in refs:
                raise ValueError(f"{path}: working needs a reproducible documented outcome")
            for step in test["steps"]:
                clean(step)
        if state == "recheck" and not previous:
            raise ValueError(f"{path}: recheck requires a prior published state")
        previous = row
    return history[-1]


@lru_cache(maxsize=1)
def registered():
    raw = json.loads(REGISTRY.read_text(encoding="utf-8"))
    if raw["schema"] != "gta6-article-reliability-v1" or not isinstance(raw["articles"], dict):
        raise ValueError("Invalid editorial reliability registry")
    if any(not PATH.fullmatch(path) for path in raw["articles"]):
        raise ValueError("Editorial reliability paths must be canonical")
    return raw["articles"]


def history_for(path, inline=None):
    if path not in registered():
        return inline
    return [*(inline or []), *registered()[path]]


def add_review_sources(history, existing):
    """Add cited sources with explicit reviewed labels without changing the release row."""
    merged = {source["url"]: source for source in existing}
    for row in history or []:
        for ref, label in row.get("source_labels", {}).items():
            checked_url(ref)
            if ref not in row["sources"]:
                raise ValueError("Added source is not cited in the reliability update")
            merged.setdefault(ref, {"url": ref, "name": clean(label, 3, 120), "date": None})
    return list(merged.values())


@lru_cache(maxsize=1)
def patch_records():
    from patch_archive_v1 import load
    return load()


def presented(history, *, today=None, patches=None):
    """Stop presenting an old test as current after a documented game patch."""
    if not history or history[-1]["state"] != "working":
        return history
    row = history[-1]
    today = today or datetime.now(ZoneInfo("Europe/Rome")).date()
    patches = patch_records() if patches is None else patches
    relevant = [p for p in patches if day(row["date"]) < day(p["date"]) <= day(p["reviewed"]) <= today
                and PLATFORMS[row["test"]["platform"]].intersection(p["platforms"])]
    if not relevant:
        return history
    patch = max(relevant, key=lambda p: p["date"])
    ref = patch["official_source"]
    return [*history, {
        "state": "recheck",
        "date": patch["reviewed"],
        "note": f'Rockstar ha documentato una patch del {day(patch["date"]).strftime("%d/%m/%Y")} '
                f'per {row["test"]["platform"]}. Il metodo non è ancora stato riprovato su questa patch.',
        "sources": [ref],
        "source_labels": {ref: "Rockstar Support · note della patch"},
    }]


def latest(path, inline=None):
    history = presented(history_for(path, inline))
    return history[-1] if history else None


def when(history):
    return datetime.combine(day(history[-1]["date"]), datetime.min.time(), ZoneInfo("Europe/Rome")).astimezone(timezone.utc)


def legend():
    return ('<details class="reliability-legend" id="livelli-verifica"><summary>Come verifichiamo gli articoli</summary><dl>'
            + "".join(f"<dt>{escape(label)}</dt><dd>{escape(description)}</dd>" for label, description in LABELS.values())
            + "</dl></details>")


def render(history):
    if not history:
        return ""
    row = history[-1]
    state = row["state"]
    label, about = LABELS[state]
    esc = escape
    notes = "".join(
        f'<li><time datetime="{esc(item["date"])}">{day(item["date"]).strftime("%d/%m/%Y")}</time> · '
        f'<strong>{esc(LABELS[item["state"]][0])}</strong> · {esc(item["note"])}</li>'
        for item in reversed(history[:-1])
    )
    test = row.get("test") if state == "working" else None
    steps = ('<p><strong>Prova:</strong> ' + esc(test["platform"]) + " · " + esc(test["version"])
             + '</p><ol>' + "".join("<li>" + esc(s) + "</li>" for s in test["steps"])
             + "</ol><p>" + esc(test["outcome"]) + "</p>") if test else ""
    return (
        f'<aside class="article-reliability" data-article-reliability="{state}" aria-label="Stato della verifica">'
        f'<p class="reliability-meta"><strong class="reliability-label">{esc(label)}</strong> '
        f'<span>Verifica del <time datetime="{esc(row["date"])}">{day(row["date"]).strftime("%d/%m/%Y")}</time></span></p>'
        f'<p>{esc(about)} {esc(row["note"])}</p>{steps}'
        '<p><a href="#fonti-articolo">Vedi le fonti della verifica ↓</a></p>'
        + (f"<details><summary>Aggiornamenti precedenti</summary><ul>{notes}</ul></details>" if notes else "")
        + "</aside>"
    )
