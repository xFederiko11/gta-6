"""Per-image editorial references. Missing media never blocks guide selection."""
import hashlib
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

REGISTRY = Path("data/editorial_inline_media_v1.json")
PUBLIC_DIR = "assets/editorial-references/"
BASIS = {"open_license", "public_domain", "press_use", "creator_permission", "original_capture"}


def https(value):
    parsed = urlsplit(value)
    return (parsed.scheme == "https" and bool(parsed.hostname)
            and parsed.netloc == parsed.hostname and not any(c.isspace() for c in value))


def load(releases, registry=REGISTRY, site_root=Path("site")):
    by_article = {row["id"]: row for row in releases}
    output = {}
    for item in json.loads(registry.read_text(encoding="utf-8")):
        row = by_article.get(item["article"])
        step = item["step"]
        if (row is None or row["kind"] != "evergreen" or row["category"] == "Approfondimenti"
                or type(step) is not int or not 1 <= step <= len(row["procedure"]["steps"])):
            raise ValueError("Editorial image must identify a real guide step")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]+\.webp", item["asset"]):
            raise ValueError("Editorial image must be a local WebP")
        if item["basis"] not in BASIS or not all(https(item[key]) for key in ("source", "terms")):
            raise ValueError("Editorial image requires documented reuse conditions")
        if not all(isinstance(item[key], str) and item[key].strip()
                   for key in ("alt", "caption", "credit", "label", "changes")):
            raise ValueError("Editorial image requires accessible context and attribution")
        if not all(type(item[key]) is int and 1 <= item[key] <= 1600 for key in ("width", "height")):
            raise ValueError("Editorial image requires bounded dimensions")
        target = site_root / PUBLIC_DIR / item["asset"]
        by_step = output.setdefault(item["article"], {})
        if step in by_step:
            raise ValueError("Editorial image already assigned to this guide step")
        if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Editorial image does not match the reviewed file")
        by_step[step] = item
    return output


def render(item, url):
    if item is None:
        return ""
    def e(key):
        return escape(item[key], quote=True)
    src = escape(url(PUBLIC_DIR + item["asset"]), quote=True)
    return (
        f'<figure class="v-verified-figure" data-editorial-inline-media="true">'
        f'<img class="v-photo" src="{src}" alt="{e("alt")}" width="{item["width"]}" '
        f'height="{item["height"]}" loading="lazy" decoding="async">'
        f'<figcaption class="v-photo-attribution"><span>{e("caption")}</span><small>'
        f'<a href="{e("source")}">{e("credit")}</a> · '
        f'<a href="{e("terms")}">{e("label")}</a> · {e("changes")}</small>'
        '</figcaption></figure>'
    )
