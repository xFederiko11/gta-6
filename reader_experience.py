#!/usr/bin/env python3
"""Final idempotent reader pass. Run with --build for the production pipeline.

Canonical URLs, H1s and structured data remain; guide spoilers are visible after warning.
No network calls, invented claims or credentials. Source timestamps use Git.
"""
from __future__ import annotations
import hashlib
import html
import json
import os
from pathlib import Path
from html.parser import HTMLParser
import re
import shutil
import sys
from urllib.parse import urlsplit
from growth_tracking_v1 import enhance, normalize_id

ROOT = Path('_site')
BASE = 'https://xfederiko11.github.io/gta-6/'
VERSION = 'reader-chapter1-money-v12-20261124'
# This public token is specifically for the https://xfederiko11.github.io/gta-6/ property.
# It is intended to appear in the homepage HTML, never as an authentication secret.
GSC_PUBLIC_VERIFICATION_TOKEN = 'U1WNfaHHGPHzojaeFvn_GGhVrWb5TYeDyUPgpmCX6Nw'
ASSETS = ('reader-theme.css', 'reader-theme.js', 'community-social-v1.js', 'guide-flow-v1.css', 'guide-flow-v1.js', 'step-video-opt-in-v1.css', 'step-video-opt-in-v1.js', 'creator-video-hub-v1.css', 'creator-video-hub-v1.js', 'operational-guide-v1.css', 'moses-visual-v1.css', 'trophy-simple-v1.css', 'collectible-beginner-v1.css', 'collectible-beginner-v1.js', 'collectible-photo-v1.css')
BOOT = '''<meta name="color-scheme" content="dark light">
<style id="reader-first-paint">html{background:#10131d;color-scheme:dark}html[data-theme="light"]{background:#f7f5fa;color-scheme:light}body{background:inherit}</style>
<script id="reader-theme-boot">(function(){var t='dark';try{var v=localStorage.getItem('gta6-theme-v1');if(v==='light'||v==='dark')t=v;}catch(e){}document.documentElement.dataset.theme=t;document.documentElement.style.colorScheme=t;})();</script>'''
CONTROLS = '''<div class="r-theme-control"><span>Aspetto</span><div class="v-switch" role="group" aria-label="Scegli tema scuro o chiaro"><button type="button" data-theme-choice="dark" aria-pressed="false">Scuro</button><button type="button" data-theme-choice="light" aria-pressed="false">Chiaro</button></div></div>'''
DIALOG = '''<dialog class="r-lightbox" data-image-dialog aria-labelledby="reader-image-title"><header><strong id="reader-image-title" data-image-title>Immagine della guida</strong><div class="r-lightbox-tools"><button type="button" data-image-zoom aria-pressed="false">Zoom 2x</button><button type="button" data-image-close autofocus>Chiudi</button></div></header><div class="r-lightbox-viewport" data-image-viewport data-zoom="false"><img alt="" width="960" height="540"></div><p><a data-image-credit target="_blank" rel="noopener noreferrer">Fonte originale</a> &middot; Colori originali, nessuna mappa ridisegnata. Premi Esc per chiudere.</p></dialog>'''
LABELS = {'tip':'Consiglio utile', 'avoid':'Da evitare', 'curiosity':'Curiosità'}
HOSTS = {'www.powerpyx.com','powerpyx.com','insider-gaming.com','www.pushsquare.com','www.gamesradar.com','www.gtabase.com'}


def validate(data):
    if data.get('schema') != 'guide-extras-v1':
        raise ValueError('Unsupported guide extras schema')
    for path, entry in data['guides'].items():
        if not re.fullmatch(r'(?:[a-z0-9-]+/)+', path):
            raise ValueError('Unsafe guide path')
        if not isinstance(entry.get('spoiler'), bool):
            raise ValueError('Explicit spoiler classification required')
        if not entry.get('tips') or not entry.get('checked'):
            raise ValueError('Empty or undated tips are not published')
        for tip in entry['tips']:
            if tip['kind'] not in LABELS or not tip['title'] or not tip['text']:
                raise ValueError('Incomplete editorial tip')
            source = urlsplit(tip['source'])
            if source.scheme != 'https' or source.hostname not in HOSTS or source.username or source.password or source.port not in (None,443):
                raise ValueError('Unapproved tip source')
    return True


def render_extras(entry):
    from build_visual_site import figure, MEDIA
    esc = html.escape
    refs = list(dict.fromkeys(tip['source'] for tip in entry['tips']))
    tips = '<section class="r-extra" id="consigli"><h2>Consigli e curiosità</h2><p class="r-extra-intro">Dettagli utili per questo percorso, con le fonti in fondo alla guida.</p>'
    for tip in entry['tips']:
        number = refs.index(tip['source']) + 1
        tips += (f'<article class="r-tip" data-kind="{tip["kind"]}"><span class="r-tip-label">{LABELS[tip["kind"]]}</span>'
                 f'<h3>{esc(tip["title"])}</h3><p>{esc(tip["text"])} '
                 f'<sup><a href="#extra-fonte-{number}" aria-label="Fonte del consiglio: {number}">[{number}]</a></sup></p></article>')
    tips += '</section>'
    # An illustrated location is not proof of the numbered game action.
    # Expose publisher sources for optional research, not misleading inline images.
    gallery = ''
    if entry.get('gallery'):
        gallery = ('<section class="r-extra v-gallery-sources-only" id="mappa">'
                   '<h2>Riferimenti esterni (non sono istruzioni)</h2>'
                   '<p>Queste fonti illustrano i luoghi, ma non certificano le azioni del tutorial.</p><ul>')
        for item in entry['gallery']:
            key = item['key']
            if key not in MEDIA or MEDIA[key]['kind'] != 'screenshot':
                raise ValueError('Only attributed references are allowed')
            if MEDIA[key].get('spoiler') and not entry['spoiler']:
                raise ValueError('Spoiler reference must stay protected')
            gallery += (
                '<li><a href="'+esc(MEDIA[key]['source'],quote=True)
                +'" target="_blank" rel="noopener noreferrer">'
                +esc(item['label'])+' — apri la fonte originale ↗</a></li>'
            )
        gallery += '</ul></section>'
    return gallery, tips, refs


def merge_guide_sources(section, tip_sources, checked):
    """Combine the base guide's generated citation list and numbered tips, not media credits."""
    heading, marker, remainder = section.partition('<ul>')
    original, closing, disclosures = remainder.partition('</ul>')
    if not marker or not closing:
        raise ValueError('Guide source list missing')

    # Match the flat list emitted by build_visual_site.sources. Refuse to
    # discard unexpected markup or disclosures if that template changes.
    rows = list(re.finditer(r'<li><a href="([^"]+)"[^>]*>[^<]*</a></li>', original))
    if not rows or ''.join(row[0] for row in rows) != original:
        raise ValueError('Unexpected guide source list')
    by_url = {}
    for row in rows:
        url = html.unescape(row[1])
        if by_url.setdefault(url, row[0]) != row[0]:
            raise ValueError('Conflicting attributions for guide source')
    merged = []
    for number, source in enumerate(tip_sources, 1):
        anchor = f'<li id="extra-fonte-{number}">'
        existing = by_url.pop(source, None)
        if existing:
            merged.append(anchor + existing.removeprefix('<li>'))
        else:
            name = urlsplit(source).hostname.removeprefix('www.')
            merged.append(anchor + f'<a href="{html.escape(source, quote=True)}" target="_blank" '
                          f'rel="noopener noreferrer">{html.escape(name)} — apri il riferimento ↗</a></li>')
    merged.extend(by_url.values())
    return (heading + '<ol>' + ''.join(merged) + '</ol><p>Consigli ricontrollati il '
            + html.escape(checked) + '.</p>' + disclosures)


def augment_guide(page, entry):
    """Place maps and sourced advice directly in the readable article flow."""
    gallery, tips, refs = render_extras(entry)
    source_marker = '<section class="v-sources" id="fonti">'
    start = page.find(source_marker)
    end = page.find('</section>', start)
    if start < 0 or end < 0:
        raise ValueError('Guide source section missing')
    # Steps must be the FIRST substantial content; never place a gallery
    # before step one. Genuine in-step screenshots remain next to their action.
    if '<ol class="v-steps">' not in page:
        raise ValueError('Guide steps missing')
    section = merge_guide_sources(page[start:end], refs, entry['checked'])
    page = page[:start] + gallery + tips + section + page[end:]
    page=page.replace('<a href="#fonti">Fonti e immagini</a>',
                      '<a href="#consigli" data-reader-anchor>Consigli e curiosità</a><a href="#fonti">Fonti e immagini</a>',1)
    if gallery:
        page=page.replace('<a href="#procedura">Il percorso passo per passo</a>',
                          '<a href="#procedura">Il percorso passo per passo</a><a href="#mappa" data-reader-anchor>Mappa e immagini</a>',1)
    return page

def refresh_screenshot_count(page):
    """Use ACTUAL published article image tags after extra gallery relocation.

    Counts distinct local gameplay screenshots displayed in this guide.
    Promotional hero art and missing image placeholders do not count.
    """
    if 'data-visual-request-id=' not in page:
        return page
    if '<article class="v-guide-main">' not in page:
        return page
    article=page.split('<article class="v-guide-main">',1)[1].split('</article>',1)[0]
    # Counts only screenshots proving the numbered action. A picture of the
    # location is useful to the reader, but is not proof of the action or reward.
    keys=set(re.findall(r'data-visual-proof-image="([^"]+)"',article))
    target=('<p class="v-visual-coverage" data-visual-screenshot-count="')
    start=page.find(target)
    if start<0:
        raise ValueError('Guide visual coverage counter missing')
    beginning=page[:start]
    last=page[start:]
    original=re.compile(
        r'<p class="v-visual-coverage" data-visual-screenshot-count="[0-9]+">'
        r'<strong>[0-9]+/5 screenshot</strong>')
    replacement=('<p class="v-visual-coverage" data-visual-screenshot-count="'
                 +str(len(keys))+'"><strong>'+str(len(keys))+'/5 screenshot</strong>')
    updated,n=original.subn(lambda match:replacement,last,count=1)
    if n!=1:
        raise ValueError('Invalid guide visual coverage counter')
    return beginning+updated


def gsc_verification_meta(token):
    """Explicitly configured public Search Console proof; never a tracker."""
    if token is None or token == '':
        return ''
    if not isinstance(token,str) or not re.fullmatch(r'[A-Za-z0-9_-]{10,160}',token):
        raise ValueError('Invalid Search Console verification token')
    return '<meta name="google-site-verification" content="'+token+'">'


def validate_jack_step_videos(page):
    """Only the two scoped, reviewed chapter embeds may load on this article."""
    from jack_of_hearts_guide_v1 import GUIDE_PATH, reviewed_video_pairs

    class ReviewMarkup(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.canonical = []
            self.pairs = []
            self.iframe = False

        def handle_starttag(self, tag, attrs):
            values = dict(attrs)
            if tag == 'link' and values.get('rel') == 'canonical':
                self.canonical.append(values.get('href'))
            if tag == 'iframe':
                self.iframe = True
            if 'data-step-video-id' in values or 'data-step-video-seconds' in values:
                if (len(values) != len(attrs) or tag != 'div'
                        or 'v-step-video' not in (values.get('class') or '').split()
                        or not isinstance(values.get('data-step-video-id'), str)
                        or not isinstance(values.get('data-step-video-seconds'), str)):
                    raise ValueError('Invalid Jack of Hearts player markup')
                self.pairs.append((values['data-step-video-id'], values['data-step-video-seconds']))

    registry = json.loads(Path('data/editorial_media_registry_v1.json').read_text(encoding='utf-8'))
    expected = reviewed_video_pairs(registry)
    parsed = ReviewMarkup()
    parsed.feed(page)
    parsed.close()
    if (parsed.canonical != [BASE + GUIDE_PATH] or parsed.iframe
            or sorted(parsed.pairs) != sorted(expected)):
        raise ValueError('Unreviewed Jack of Hearts player or timestamp')
    return True


def transform(page, *, version, entry=None, discussion_path=None, gsc_token=None, umami_website_id=None):
    if f'name="reader-version" content="{VERSION}"' in page:
        return page
    if entry:
        page = augment_guide(page, entry)
    page = refresh_screenshot_count(page)
    page = re.sub(r'<meta name="color-scheme"[^>]*>', '', page)
    page = re.sub(r'<meta name="theme-color"[^>]*>', '<meta name="theme-color" content="#10131d">', page)
    page = page.replace('<html lang="it">', '<html lang="it" data-theme="auto">', 1)
    page = page.replace('<head>', '<head>'+BOOT+gsc_verification_meta(gsc_token), 1)
    page = page.replace('</head>', f'<meta name="reader-version" content="{VERSION}"><link rel="stylesheet" href="{BASE}assets/reader-theme.css?v={version}"></head>', 1)
    if '<div data-ed-appearance></div>' in page:
        page = page.replace('<div data-ed-appearance></div>', CONTROLS, 1)
    elif '<div class="wrap v-spoiler-inner">' in page:
        page = page.replace('<div class="wrap v-spoiler-inner">',
                            '<div class="wrap v-spoiler-inner">'+CONTROLS,1)
    elif 'class="focus-hero"' in page:
        # Homepage has no spoiler warning; retain the light/dark selector
        # in the header rather than adding a redundant warning banner.
        page = page.replace('<details class="v-menu">',
                            '<div class="focus-theme">'+CONTROLS+'</div><details class="v-menu">',1)
    # Some support pages are generated without the visual header and use
    # the existing default dark theme; do not fail unrelated page builds.
    if discussion_path is not None:
        from community_social_v1 import widget, xpost_for
        if '</main>' not in page:
            raise ValueError('Article has no closing main content region')
        social=xpost_for(discussion_path)+widget(discussion_path, youtube_url=page)
        if 'class="v-guide-main"' in page:
            social=('<details class="v-guide-social">'
                    '<summary>Discussione e aggiornamenti su X (facoltativi)</summary>'
                    '<div class="v-guide-social-content">'+social+'</div></details>')
        page=page.replace('</main>',social+'</main>',1)
    if 'id="procedura" class="v-tutorial"' in page:
        # All numbered instructions are a continuous article, with no
        # reader navigation script or hidden steps.
        page = page.replace('</head>',
            f'<link rel="stylesheet" href="{BASE}assets/guide-flow-v1.css?v={version}">'
            f'<link rel="stylesheet" href="{BASE}assets/operational-guide-v1.css?v={version}"></head>',1)
    from jack_of_hearts_guide_v1 import GUIDE_PATH as JACK_VIDEO_PATH
    is_jack = '<link rel="canonical" href="'+BASE+JACK_VIDEO_PATH+'"' in page
    from mask_step_media_v1 import PATH as MASKS, validate_page as validate_mask_players
    mask_canonical = BASE + MASKS
    is_masks = '<link rel="canonical" href="'+mask_canonical+'"' in page
    from reviewed_gameplay_v1 import CLIPS as GAMEPLAY_CLIPS, validate_page as validate_gameplay
    gameplay_canonical = next((BASE+path for path in GAMEPLAY_CLIPS
                               if '<link rel="canonical" href="'+BASE+path+'"' in page), None)
    if is_jack or is_masks or gameplay_canonical or 'data-step-video-id="' in page:
        # Only these explicitly reviewed articles can load a third-party
        # player inside numbered actions or their optional source references.
        reviewed_video_paths = ('salvare-auto/',
                                'guide-e-tutorial/soldi-2500-three-sheets-liquor/',
                                'guide-e-tutorial/soldi-facili-capitolo-1/',
                                'guide-e-tutorial/scansionare-veicoli/',
                                'guide-e-tutorial/glitch-prima-persona-ps5/',
                                'guide-e-tutorial/meditazione-capitolo-1/',
                                'guide-e-tutorial/veicoli-per-moses/',
                                'collezionabili/percorsi/',
                                'guide-e-tutorial/key-cloner/')
        if is_jack:
            validate_jack_step_videos(page)
        elif is_masks:
            validate_mask_players(page, mask_canonical)
        elif gameplay_canonical:
            validate_gameplay(page, gameplay_canonical, BASE)
        elif not any('<link rel="canonical" href="'+BASE+path+'"' in page
                     for path in reviewed_video_paths):
            raise ValueError('Unexpected video player outside reviewed guides')
        page = page.replace('</head>',
            f'<link rel="stylesheet" href="{BASE}assets/step-video-opt-in-v1.css?v={version}"></head>',1)
        page = page.replace('</body>',
            f'<script src="{BASE}assets/step-video-opt-in-v1.js?v={version}" defer></script></body>',1)
    if 'data-mo-real-gameplay="' in page:
        # Only the optional Moses chain embeds third-party gameplay. This
        # cannot become a global gallery on unrelated trophy or other pages.
        page = page.replace('</head>',
            f'<link rel="stylesheet" href="{BASE}assets/moses-visual-v1.css?v={version}"></head>',1)
    if 'data-trophy-beginner' in page:
        # Exactly 55 trophy-detail pages; the trophy index is unchanged.
        page = page.replace('</head>',
            f'<link rel="stylesheet" href="{BASE}assets/trophy-simple-v1.css?v={version}"></head>',1)
    if 'data-collectible-routes' in page:
        # Continuous collectible checklist: all 157 points are shown by
        # default, and the existing search and local checkboxes remain.
        page = page.replace('</head>',
            f'<link rel="stylesheet" href="{BASE}assets/collectible-beginner-v1.css?v={version}">'
            f'<link rel="stylesheet" href="{BASE}assets/collectible-photo-v1.css?v={version}"></head>',1)

    page = page.replace('</body>', DIALOG+f'<script src="{BASE}assets/reader-theme.js?v={version}" defer></script>'
                        +f'<script src="{BASE}assets/community-social-v1.js?v={version}" defer></script></body>', 1)
    from cinematic_site import enhance as cinematic_enhance
    canonical=re.search(r'<link rel="canonical" href="([^"]+)"',page)
    path=urlsplit(html.unescape(canonical.group(1))).path.removeprefix('/gta-6/') if canonical else None
    return enhance(cinematic_enhance(page,path), umami_website_id)


def build_base():
    """Track actual source changes; retain all fact-reviewed car guide steps."""
    import build_visual_site as builder
    original_sources = builder.ORIGINAL_SOURCES
    builder.ORIGINAL_SOURCES = lambda path: original_sources(path) + (
        'reader_experience.py','growth_tracking_v1.py','data/guide_extras.json',
        'site/assets/reader-theme.css','site/assets/reader-theme.js','site/assets/guide-flow-v1.css','site/assets/guide-flow-v1.js','site/assets/step-video-opt-in-v1.css','site/assets/step-video-opt-in-v1.js','site/assets/creator-video-hub-v1.css','site/assets/creator-video-hub-v1.js','site/assets/operational-guide-v1.css','site/assets/moses-visual-v1.css','site/assets/trophy-simple-v1.css','site/assets/collectible-beginner-v1.css','site/assets/collectible-beginner-v1.js','site/assets/collectible-photo-v1.css','site/assets/community-social-v1.js','community_social_v1.py','community_discovery_v2.py','data/community_social.json')
    original_enrich = builder.enrich
    def reviewed(records):
        guides = original_enrich(records)
        for g in guides:
            if g['id'] == 'viaggio-rapido-taxi':
                g['benefit'] = 'Puoi saltare il tragitto pagando 100 GTA$ in aggiunta alla tariffa della corsa, secondo PowerPyx.'
        return guides
    builder.enrich = reviewed
    builder.main()


def main():
    data = json.loads(Path('data/guide_extras.json').read_text(encoding='utf-8'))
    validate(data)
    version = hashlib.sha256(b''.join((Path('site/assets')/name).read_bytes() for name in ASSETS)).hexdigest()[:12]
    for name in ASSETS:
        shutil.copy2(Path('site/assets')/name, ROOT/'assets'/name)
    import re
    guide_info=json.loads(Path('data/guide.json').read_text(encoding='utf-8'))['guides']
    visual_info=json.loads(Path('data/visual_guides.json').read_text(encoding='utf-8'))['guides']
    discussable={'scoperte/','soldi-facili/','auto-speciali/','salvare-auto/','trofei/','hdr-oled/','trucchi/'}
    from editorial_articles import load as load_editorial
    discussable.update(article['path'] for article in load_editorial()[1])
    for guide in guide_info+visual_info:
        path=guide.get('canonical_path') or 'guide-e-tutorial/'+guide['id']+'/'
        if not re.fullmatch(r'(?:[a-z0-9-]+/)+',path):
            raise ValueError('Invalid article discussion path')
        discussable.add(path)
    count = 0
    gsc_token = GSC_PUBLIC_VERIFICATION_TOKEN
    # A separately configured token may be supported by the generic helper,
    # but the known verified property tag must never disappear during rebuilds.
    umami_website_id = os.getenv('UMAMI_WEBSITE_ID', '')
    gsc_verification_meta(gsc_token)  # Fail build for unsafe/mistyped tokens.
    normalize_id(umami_website_id)  # Validate before writing any HTML.
    for path in ROOT.rglob('*.html'):
        relative = path.relative_to(ROOT).as_posix().removesuffix('index.html')
        page = path.read_text(encoding='utf-8')
        is_trophy_article=relative.startswith('trofei/trofeo-') and relative.endswith('/')
        discussion_path=relative if (relative in discussable or is_trophy_article) else None
        path.write_text(transform(page, version=version, entry=data['guides'].get(relative),
                                  discussion_path=discussion_path,
                                  gsc_token=gsc_token if relative=='' else None,
                                  umami_website_id=umami_website_id), encoding='utf-8')
        count += 1
    for path in data['guides']:
        if not (ROOT/path/'index.html').is_file():
            raise ValueError('Extras point to a missing guide')
    release_path = ROOT/'design-version.json'
    release = json.loads(release_path.read_text(encoding='utf-8'))
    release.update(reader_version=VERSION, default_theme='unified-dark-mobile-desktop', reader_asset_version=version,
                   guides_with_extras=len(data['guides']), tip_count=sum(len(x['tips']) for x in data['guides'].values()))
    release_path.write_text(json.dumps(release,indent=2)+'\n', encoding='utf-8')
    print('READER_EXPERIENCE_OK',count,'pages',release['guides_with_extras'],'guides',release['tip_count'],'tips')


if __name__ == '__main__':
    if '--build' in sys.argv:
        build_base()
    main()
