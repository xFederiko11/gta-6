"""Shared freshness metadata, page-view badge, and reciprocal X branding.

GitHub Pages is static: counts are loaded as a third-party SVG badge, never
invented or estimated server-side. A 'view' is a badge request, not a unique
person; counts begin when the badge is installed. No API key/cookie needed.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from functools import lru_cache
from html import escape
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
import subprocess
import json
from pathlib import Path

SOCIAL_URL = "https://x.com/xFederiko11"
SOCIAL_HANDLE = "@xFederiko11"
COUNT_SERVICE = "https://hitscounter.dev/api/hit"
COUNTER_START = "18 novembre 2026"
MONTHS = (
    "", "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
    "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"
)



# Route-specific public content updates, not build or theme changes. Add a
# newer entry only when a substantive update to the guide itself is verified.
VERIFIED_GUIDE_UPDATES = {
    # Map for Watkins Auto Parts in step 1 (PR #267). First successful Pages
    # deployment of that guide: actions/runs/47909919897, deploy ended 20:21:04Z.
    "salvare-auto/": "2026-12-07T20:21:04+00:00",
}


def sources_for(path: str) -> tuple[str, ...]:
    """Identify source files that can change the rendered page."""
    shared = ("build_site.py", "site_info.py", "site/assets/style.css", "social_preview.py",
              "cinematic_site.py", "site/assets/cinematic-v3.css", "site/assets/cinematic-v3.js",
              "site/assets/hero-slideshow.css", "site/assets/hero-slideshow.js")
    if path == "guide-e-tutorial/comandi-nascosti-ps5/":
        return shared + ("data/guide.json", "commands_guide_v1.py", "site/assets/commands-guide-v1.css")
    if path.startswith(("articoli/", "media/rockstar/")) or path == "":
        shared += ("editorial_articles.py", "data/articles.json", "permanent_boosts_v1.py", "data/permanent_boosts_v1.json", "site/assets/editorial-articles.css",
                   "article_chronology_v1.py","data/publication_dates_v1.json","site/assets/article-chronology-v1.js",
                   "site/assets/rockstar/gta-vi/manifest.json", "site/assets/rockstar-library.js")
    if path.startswith("video-tutorial/"):
        return shared + ("creator_video_hub_v1.py", "data/guide_visual_refs.json",
                         "moses_vehicle_jobs_v1.py",
                         "site/assets/creator-video-hub-v1.css",
                         "site/assets/creator-video-hub-v1.js")
    if path == "collezionabili/percorsi/":
        return shared + ("collectible_routes_v4.py", "data/collectible_routes_v4.json",
                         "collectible_video_refs_v1.py", "data/collectible_video_refs_v1.json")
    if path.startswith("trofei/"):
        extra = ("bret_tutorial_v1.py",) if path == "trofei/trofeo-29-bersagli-leciti/" else ()
        return shared + ("data/trofei.json", "data/guide.json", "trophy_experience.py", "site/assets/trophy-experience.js") + extra
    if path.startswith("guide-e-tutorial/"):
        extra = ("trophy_experience.py", "site/assets/trophy-experience.js") if path=="guide-e-tutorial/poligoni-concentrazione/" else ()
        if path == "guide-e-tutorial/":
            extra += ("chapter_guide_routes_v1.py", "garage_guides_v1.py")
        return shared + ("data/guide.json", "data/trofei.json", "related_research.py", "data/community_feed.json", "site/assets/guide-interactions.js") + extra
    if path.startswith("hdr-oled/"):
        return shared + ("hdr_catalog.py", "hdr_tv_picture_v1.py", "data/hdr_oled.json",
                         "data/hdr_tv_picture_v1.json", "data/hdr_tv_photo_sources_v1.json",
                         "site/assets/hdr-tv-reference-v1.svg", "site/assets/hdr-interactions.js")
    if path.startswith("trucchi/"):
        assets=("site/assets/cheat-interactions.js",) if path!="trucchi/" else ()
        return shared + ("cheats_catalog.py", "data/trucchi.json", "data/fonti_editoriali.json") + assets
    if path.startswith("fonti/"):
        return shared + ("sources_page.py", "data/fonti_editoriali.json", "data/trucchi.json")
    if path.startswith("privacy/"):
        return shared + ("site_info.py",)
    if path.startswith("scoperte/"):
        return shared + ("community_page.py", "data/community_feed.json", "site/assets/community-interactions.js")
    # Home links to every main section, including the OLED model finder.
    return shared + ("data/trofei.json", "data/guide.json", "hdr_catalog.py", "data/hdr_oled.json", "cheats_catalog.py", "data/trucchi.json")


@lru_cache(maxsize=128)
def last_modified_at(path: str) -> datetime:
    """Most recent source revision, including the bot scan for community pages."""
    if verified := VERIFIED_GUIDE_UPDATES.get(path):
        return datetime.fromisoformat(verified)
    if path.startswith("articoli/"):
        from daily_editorial import release_at, publication_time
        if row := release_at(path):
            from article_reliability_v1 import history_for, presented, when
            original = publication_time(row).astimezone(timezone.utc)
            history = presented(history_for(path, row.get("reliability")))
            return max(original, when(history)) if history else original
    if path.startswith("scoperte/"):
        try:
            report=json.loads(Path("data/community_feed.json").read_text(encoding="utf-8"))
            stamp=report.get("generated_utc")
            if stamp:
                parsed=datetime.fromisoformat(stamp.replace("Z","+00:00"))
                if parsed.tzinfo is not None:
                    return parsed.astimezone(timezone.utc)
        except (OSError,ValueError,TypeError,KeyError):
            pass
    try:
        process = subprocess.run(
            ["git", "log", "-1", "--format=%cI", "--", *sources_for(path)],
            check=False, capture_output=True, text=True, timeout=4
        )
        if process.returncode == 0 and process.stdout.strip():
            stamp = datetime.fromisoformat(process.stdout.strip().splitlines()[0])
            if stamp.tzinfo is not None:
                return stamp.astimezone(timezone.utc)
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        pass
    # Only used for a local/source snapshot without Git metadata: the page
    # was just generated and that is the only defensible timestamp.
    return datetime.now(timezone.utc)


def iso_modified(path: str) -> str:
    return last_modified_at(path).isoformat(timespec="seconds")


def local_modified(path: str) -> tuple[str, str]:
    t = last_modified_at(path).astimezone(ZoneInfo("Europe/Rome"))
    machine = t.date().isoformat()
    display = f"{t.day} {MONTHS[t.month]} {t.year}"
    return machine, display


@lru_cache(maxsize=1)
def publication_registry() -> dict[str, str]:
    """Read documented release days; never derive them from a build time."""
    path=Path("data/publication_dates_v1.json")
    if not path.is_file():
        return {}
    registry=json.loads(path.read_text(encoding="utf-8"))
    if registry.get("schema")!="publication-dates-v1":
        raise ValueError("Unknown publication registry")
    dates=registry["published"]
    for article,stamp in dates.items():
        if not isinstance(article,str) or not article.endswith("/") or not isinstance(stamp,str) or date.fromisoformat(stamp).isoformat()!=stamp:
            raise ValueError("Invalid publication registry date")
    return dates

def published_day(path: str) -> str | None:
    return publication_registry().get(path)


def view_badge_url(canonical: str) -> str:
    """Unique counter for each exact canonical URL: no secrets or fixed counts."""
    if not canonical.startswith("https://xfederiko11.github.io/gta-6/"):
        raise ValueError("Counter requires an internal canonical page")
    params = urlencode({"url": canonical, "label": "Visualizzazioni", "color": "indigo"})
    return f"{COUNT_SERVICE}?{params}"


def page_meta(canonical: str, path: str) -> str:
    date_value, date_label = local_modified(path)
    badge = escape(view_badge_url(canonical), quote=True)
    return (
        '<div class="page-meta" aria-label="Aggiornamento e visualizzazioni della pagina">'
        '<div class="page-meta-group">'
        '<span class="page-meta-date"><span aria-hidden="true">🗓️</span> '
        f'Aggiornata il <time datetime="{date_value}">{date_label}</time></span>'
        '<span class="page-meta-views" '
        f'title="Conteggio dei caricamenti del badge dal {COUNTER_START}; non indica utenti unici">'
        '<svg class="view-eye" aria-hidden="true" width="21" height="21" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/>'
        '<circle cx="12" cy="12" r="3"/></svg>'
        '<span class="views-fallback" role="status">Visualizzazioni · in aggiornamento</span>'
        f'<img src="{badge}" width="190" height="24" class="views-badge" '
        f'alt="Visualizzazioni della pagina conteggiate dal {COUNTER_START}" '
        'loading="eager" decoding="async" referrerpolicy="no-referrer" '
        'style="display:none" '
        'onload="this.style.display=\'inline-block\';this.previousElementSibling.hidden=true" '
        'onerror="this.style.display=\'none\';this.previousElementSibling.textContent=\'Conteggio non disponibile\'">'
        '</span></div>'
        f'<a href="{SOCIAL_URL}" class="page-meta-social" target="_blank" '
        'rel="me noopener noreferrer" aria-label="Segui le notizie di GTA 6 Italia su X">'
        '𝕏 <span>News in tempo reale</span> <strong>@xFederiko11</strong> ↗</a>'
        '</div>'
    )
