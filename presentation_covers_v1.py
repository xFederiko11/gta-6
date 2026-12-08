"""Reviewed presentation-only changes: never change release evidence or X receipts."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO

ROUTE = "articoli/ps5-aggiornamento-26-08-14-40-00/"
ID = "ps5-aggiornamento-26-08-14-40-00"
ORIGINAL = "8a1b7c79501babb2076fd0fc50953661f29f57c32863848f39e9ca6b29fc38bd"
DIGEST = "532baa9cae4b266031b88a04981d99ce95a1e896f01ae81c9d9a62678a16c9f0"
BASENAME = "PlayStation-Firmware-Update.jpg"
SOURCE = "https://sonyinteractive.com/en/news/asset-library/"
PRESS_ASSET = "https://sonyinteractive.com/tachyon/2025/02/Logo_PlayStation.png"
ALT = "Copertina editoriale Firmware Update con il logo PlayStation su fondo blu."
CREDIT = "Grafica GTA VI Italia · logo Sony Interactive Entertainment, libreria stampa"


def public_name(route, key):
    """Use a new image URL so caches can distinguish old and new artwork."""
    return key + ("-" + DIGEST[:12] if route == ROUTE else "") + ".jpg"


def public_cover(route, release):
    if route != ROUTE:
        return None
    if release["id"] != ID or release["cover"]["sha256"] != ORIGINAL:
        raise ValueError("Firmware cover revision no longer matches original release")
    return {"sha256": DIGEST, "source": SOURCE, "alt": ALT,
            "credit": CREDIT, "kind": "original_illustration"}


def approved_bytes(media_dir):
    from PIL import Image

    data = (Path(media_dir) / "presentation" / BASENAME).read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Firmware cover presentation digest mismatch")
    with Image.open(BytesIO(data)) as opened:
        if opened.format != "JPEG" or opened.size != (1200, 630):
            raise ValueError("Invalid reviewed firmware cover format")
        opened.verify()
    return data
