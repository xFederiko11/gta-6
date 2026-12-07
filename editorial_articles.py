"""Illustrated editorial articles and the owner-supplied Rockstar image library."""
from __future__ import annotations

from html import escape
from pathlib import Path
from urllib.parse import quote
import json
import re
import permanent_boosts_v1 as boosts
from interactive_article_maps_v1 import native_for_route, native_focus_link, render_native

LIBRARY = Path('site/assets/rockstar/gta-vi')
LIBRARY_PATH = 'assets/rockstar/gta-vi/'
GALLERY_PATH = 'immagini-ufficiali/'
INDEX_PATH = 'articoli/'


def load():
    library = json.loads((LIBRARY/'manifest.json').read_text(encoding='utf-8'))
    articles = json.loads(Path('data/articles.json').read_text(encoding='utf-8'))['articles'] + boosts.editorial_rows()
    if library['asset_count'] != len(library['assets']) or len(library['assets']) != 189:
        raise ValueError('Incomplete owner-supplied Rockstar library')
    images = {Path(row['file']).name: row for row in library['assets']}
    if len(images) != 189:
        raise ValueError('Ambiguous Rockstar image names')
    if len({a['path'] for a in articles}) != len(articles):
        raise ValueError('Duplicate editorial path')
    for article in articles:
        if not re.fullmatch(r'articoli/[a-z0-9-]+/', article['path']):
            raise ValueError('Invalid editorial article path')
        if len({row['image'] for row in article['sections']}) != len(article['sections']):
            raise ValueError('Repeated editorial photograph')
        if article['hero'] not in {row['image'] for row in article['sections']}:
            raise ValueError('Cover must be one of the reviewed article photos')
        for related in article.get('related', []):
            if not re.fullmatch(r'(?:[a-z0-9-]+/)+', related['path']):
                raise ValueError('Invalid related article path')
        for name in [article['hero']] + [row['image'] for row in article['sections']]:
            row = images[name]
            if not (LIBRARY/row['file']).is_file():
                raise ValueError('Missing selected image: '+name)
            # New editorial selections can use any reviewed archive original.
            # Generate larger reader derivatives locally, without committing
            # new binary assets or packaging the originals on Pages.
            for width in (960,1600):
                row['variants'].setdefault(str(width),'previews/'+row['sha256'][:20]+'-'+str(width)+'.webp')
        if guide := article.get('field_guide'):
            ids = {section['id'] for section in article['sections']}
            if guide['id'] in ids or not re.fullmatch(r'[a-z0-9-]+', guide['id']):
                raise ValueError('Invalid editorial field guide anchor')
            ids = [step['map_id'] for step in guide['steps']]
            if len(ids) != len(set(ids)) or any(not re.fullmatch(r'[a-z0-9-]+', pin) for pin in ids):
                raise ValueError('Invalid editorial field guide map pin')
            photos = [photo['image'] for step in guide['steps'] for photo in step['photos']]
            if len(photos) != len(set(photos)):
                raise ValueError('Repeated editorial field guide photograph')
            for name in photos:
                if not (LIBRARY / images[name]['preview']).is_file():
                    raise ValueError('Missing field guide preview: '+name)
        source_urls = [source['url'] for source in article['sources']]
        if len(source_urls) != len(set(source_urls)):
            raise ValueError('Repeated editorial source')
    return library, articles, images


def prepare():
    from PIL import Image
    import hashlib
    _, articles, images=load()
    selected={name for article in articles for name in
              [article['hero']]+[section['image'] for section in article['sections']]}
    generated=0
    for name in sorted(selected):
        row=images[name]
        original=LIBRARY/row['file']
        missing=[width for width in (960,1600) if not (LIBRARY/row['variants'][str(width)]).is_file()]
        if not missing:
            continue
        if hashlib.sha256(original.read_bytes()).hexdigest()!=row['sha256']:
            raise ValueError('Editorial original digest mismatch: '+name)
        with Image.open(original) as opened:
            image=opened.convert('RGB')
            for width in missing:
                resized=image.copy()
                resized.thumbnail((width,round(width*image.height/image.width)),Image.Resampling.LANCZOS)
                target=LIBRARY/row['variants'][str(width)]
                target.parent.mkdir(parents=True,exist_ok=True)
                resized.save(target,'WEBP',quality=84,method=4)
                generated+=1
    print('EDITORIAL_RESPONSIVE_MEDIA_READY',len(selected),'reviewed originals',generated,'generated variants')


def asset_url(url, path):
    return url(LIBRARY_PATH+quote(path, safe='/'))


def figure(section, row, url, *, eager=False):
    src = asset_url(url, row['variants']['960'])
    srcset = ', '.join(asset_url(url, row['variants'][str(w)])+' '+str(w)+'w'
                       for w in (480, 960, 1600))
    original = row['public_url']
    return ('<figure class="ed-photo"><a href="'+original+'" target="_blank" rel="noopener">'
            '<img src="'+src+'" srcset="'+srcset+'" sizes="(max-width: 800px) 100vw, 900px" '
            'width="1600" height="900" alt="'+escape(section['alt'], quote=True)+'" '
            'loading="'+('eager' if eager else 'lazy')+'" decoding="async"'+
            (' fetchpriority="high"' if eager else '')+'></a><figcaption>'+
            escape(section['caption'])+' <a href="'+original+'" target="_blank" rel="noopener">'
            'Apri originale 4K ↗</a></figcaption></figure>')


def field_guide(guide, images, url, *, path=""):
    """Render a practical route without repackaging the original promo media."""
    from step_guide_maps_v1 import render_for as step_map

    ident = escape(guide['id'], quote=True)
    steps = []
    for n, step in enumerate(guide['steps'],1):
        pin_url = 'https://fbritoferreira.github.io/gta6/?id=' + step['map_id']
        menu = '<p><strong>'+escape(step['menu'])+'</strong></p>' if step.get('menu') else ''
        photos = []
        for photo in step['photos']:
            row = images[photo['image']]
            photos.append(
                '<figure class="ed-photo"><img data-promotional-media="rockstar" src="'+
                escape(asset_url(url, row['preview']), quote=True)+'" width="480" height="270" '
                'loading="lazy" decoding="async" alt="'+escape(photo['alt'], quote=True)+'">'
                '<figcaption>'+escape(photo['caption'])+' '
                '<a href="'+escape(row['reference_url'], quote=True)+
                '" target="_blank" rel="noopener noreferrer">Immagine promozionale: © Rockstar Games</a>'
                '</figcaption></figure>'
            )
        steps.append(
            f'<li data-field-step="{n}"><h3>'+escape(step['title'])+'</h3><p>'+escape(step['text'])+'</p>'+menu+
            (step_map(path, n, step['title']) or
             '<p><a href="'+escape(pin_url, quote=True)+'" target="_blank" rel="noopener noreferrer">'+
             escape(step['map_label'])+' ↗</a></p>')+''.join(photos)+'</li>'
        )
    return (
        '<section class="ed-section" id="'+ident+'" aria-labelledby="'+ident+'-titolo">'
        '<h2 id="'+ident+'-titolo">'+escape(guide['title'])+'</h2><p>'+escape(guide['intro'])+'</p>'
        '<ol class="ed-section">'+''.join(steps)+'</ol><p>'+escape(guide['finish'])+'</p>'
        '<p>I pin sono riferimenti della mappa della community. Le immagini promozionali aiutano a '
        'riconoscere i veicoli, non verificano il punto sulla mappa o i passaggi nel gioco.</p></section>'
    )


def home_feature(url, *, all_articles=False):
    _, articles, images = load()
    def card(article):
        image = asset_url(url, images[article['hero']]['preview'])
        alt = next(s['alt'] for s in article['sections'] if s['image']==article['hero'])
        return ('<a class="ed-home-card" href="'+url(article['path'])+'">'
                '<img src="'+image+'" width="480" height="270" loading="lazy" alt="'+escape(alt,quote=True)+'">'
                '<span><small>ARTICOLO ILLUSTRATO · ROCKSTAR GAMES</small><strong>'+escape(article['title'])+
                '</strong><span>'+escape(article['description'])+'</span></span></a>')
    heading='Articoli illustrati' if all_articles else 'Approfondimenti fotografici'
    featured=articles if all_articles else articles[-1:]
    extra=''
    return ('<section class="focus-content ed-home" aria-labelledby="ed-home-title">'
            '<h2 id="ed-home-title">'+heading+'</h2>'+''.join(card(a) for a in featured)+extra+
            ('' if all_articles else '<p><a href="'+url(INDEX_PATH)+'">Tutti gli articoli →</a></p>')+'</section>')


def build(write, layout, url, crumbs):
    library, articles, images = load()
    paths = [INDEX_PATH]
    for article in articles:
        path = article['path']
        native_map = native_for_route(path)
        intro = ''.join('<p>'+escape(p)+'</p>' for p in article['intro'])
        toc = ''.join('<a href="#'+s['id']+'">'+escape(s['title'].split(':')[0])+'</a>'
                      for s in article['sections'])
        if native_map:
            toc = ('<a href="#'+escape(native_map['map_id'],quote=True)+'">Mappa delle tappe</a>')+toc
        guide = article.get('field_guide')
        if 'boost' in article:
            toc = '<a href="#procedura">Passaggi</a>' + toc
        if guide:
            toc = '<a href="#'+escape(guide['id'], quote=True)+'">'+escape(guide['label'])+'</a>'+toc
        body = (crumbs([('Articoli', INDEX_PATH), (article['title'], path)])+
                '<article class="ed-article"><header class="ed-intro"><span class="ed-kicker">'
                + ('GTA VI · MISSIONE E POTENZIAMENTO' if 'boost' in article else 'GTA VI · ARTICOLO ILLUSTRATO')
                + '</span><h1>'+escape(article['title'])+'</h1>'
                '<p class="ed-byline">GTA 6 Italia · <time datetime="'+article['published']+'">'+
                article['published']+'</time> · Immagini Rockstar Games</p>'+intro+'</header>'
                '<nav class="ed-toc" aria-label="Sezioni dell’articolo">'+toc+'</nav>')
        if native_map:
            body += render_native(native_map, url)
        for i, section in enumerate(article['sections']):
            focus = native_focus_link(native_map,section['id']) if native_map else ''
            body += ('<section class="ed-section" id="'+section['id']+'"><h2>'+
                     escape(section['title'])+'</h2>'+figure(section, images[section['image']], url, eager=i==0)+
                     ''.join('<p>'+escape(p)+'</p>' for p in section['paragraphs'])+focus+'</section>')
        if 'boost' in article:
            body += boosts.procedure(article)
        if guide:
            body += field_guide(guide, images, url, path=path)
        related=article.get('related', [{'path':'mappe-guide/','label':'Mappe delle guide'},
                                      {'path':'collezionabili/percorsi/','label':'Percorsi collezionabili'}])
        related_html=''.join('<a href="'+url(r['path'])+'">'+escape(r['label'])+' →</a>' for r in related)
        if 'boost' in article:
            related_html = ('<a href="'+escape(url("guide-e-tutorial/")+"#"+boosts.STRATEGY,quote=True)
                            +'">Strategia per Jason e Lucia →</a><a href="'
                            +escape(url("guide-e-tutorial/")+"#potenziamenti-permanenti",quote=True)
                            +'">Tutte le missioni per i potenziamenti →</a>')
        body += ('<p>'+escape(article['closing'])+'</p><nav class="ed-related" aria-label="Continua a esplorare">'
                 +related_html+
                 '<a href="'+url(GALLERY_PATH)+'">Tutte le 189 immagini Rockstar →</a></nav>'
                 '<section class="ed-sources"><h2>Fonti e immagini</h2><p>Screenshot promozionali ufficiali '
                 'Rockstar Games, provenienti dagli archivi forniti al progetto. Credito: © Rockstar Games.</p><ul>'+
                 ''.join('<li><a href="'+escape(s['url'], quote=True)+'" target="_blank" rel="noopener noreferrer">'+
                         escape(s['title'])+' ↗</a></li>' for s in article['sources'])+'</ul></section></article>')
        hero = asset_url(url, images[article['hero']]['variants']['1600'])
        schema = {'@context':'https://schema.org', '@type':'Article', 'headline':article['title'],
                  'description':article['description'], 'url':url(path), 'mainEntityOfPage':url(path),
                  'inLanguage':'it-IT', 'datePublished':article['published'], 'image':hero,
                  'author':{'@type':'Organization','name':'GTA 6 Italia','url':url()},
                  'citation':[s['url'] for s in article['sources']]}
        page = layout(article['title'], article['description'], path, body, 'articles', hero, structured=schema)
        if 'share_summary' in article:
            from editorial_feed_v1 import valid_summary
            if not valid_summary(article['share_summary']):
                raise ValueError('Invalid reviewed reader summary')
            page=page.replace('</head>','<meta name="gta6:share-summary" content="'+escape(article['share_summary'],quote=True)+'"></head>',1)
        write(path+'index.html', page)
        paths.append(path)
    from article_chronology_v1 import archive_pages
    paths.extend(archive_pages(write,layout,url,crumbs))
    return list(dict.fromkeys(paths))
