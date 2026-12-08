"""Source-reviewed GTA VI patch archive; no network calls or automatic claims."""
from datetime import date
from html import escape as e
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from patch_observations_v1 import load as load_observations, verified_source_version

PATH = 'patch/'
DATA = Path('data/patches_v1.json')


def source_ok(url, host=None):
    u = urlsplit(url)
    return u.scheme == 'https' and bool(u.hostname) and not u.username and not u.password and (host is None or u.hostname == host)


def load():
    data = json.loads(DATA.read_text(encoding='utf-8'))
    if data['schema'] != 'gta6-official-patches-v1' or not data['records']:
        raise ValueError('Invalid patch archive schema')
    seen = set()
    platform_versions = set()
    for row in data['records']:
        for key in ('date', 'reviewed', 'published'):
            if date.fromisoformat(row[key]).isoformat() != row[key]:
                raise ValueError('Noncanonical patch date')
        if row['date'] in seen or row['date'] > row['reviewed'] or row['date'] > row['published']:
            raise ValueError('Duplicate or inconsistent patch date')
        seen.add(row['date'])
        if not source_ok(row['official_source'], 'support.rockstargames.com') or not urlsplit(row['official_source']).path.startswith('/articles/'):
            raise ValueError('Missing primary Rockstar article')
        if not row['platforms'] or not row['fixes'] or any(not fix['title'].strip() or not fix['detail'].strip() for fix in row['fixes']):
            raise ValueError('Empty official patch summary')
        if row['version_reports'] and not row['version_sources']:
            raise ValueError('Missing version evidence')
        for report in row['version_reports']:
            pair = (report['platform'], report['version'])
            if pair in platform_versions or not re.fullmatch(r'[0-9]+(?:\.[0-9]+){1,5}', pair[1]):
                raise ValueError('Duplicate or invalid platform version')
            platform_versions.add(pair)
        if 'headline_version' in row:
            pair = (row['headline_platform'], row['headline_version'])
            if (pair not in {(x['platform'], x['version']) for x in row['version_reports']}
                    or not re.fullmatch(r'[0-9]{3}\.[0-9]{3}\.[0-9]{3}', row['notes_identifier'])
                    or row['notes_identifier'] != verified_source_version(row['official_source'])
                    or row.get('official_version') or not row.get('limit', '').strip()):
                raise ValueError('Unverified distinction between platform version and notes title')
        if any(not source_ok(s['url']) for s in row['version_sources']):
            raise ValueError('Invalid secondary source')
        if any(not re.fullmatch(r'(?:[a-z0-9-]+/)+', link['path']) for link in row['related']):
            raise ValueError('Invalid related path')
    by_date = {row['date']: row for row in data['records']}
    for row in data['records']:
        for note in row.get('followups', []):
            for key in ('date', 'reviewed'):
                if date.fromisoformat(note[key]).isoformat() != note[key]:
                    raise ValueError('Noncanonical Rockstar notes date')
            if 'target_date' in note:
                target = by_date.get(note['target_date'])
                if (set(note) != {'date', 'reviewed', 'target_date'} or target is None
                        or note['date'] != target['date'] or not row['date'] < note['date'] <= note['reviewed']
                        or row['official_source'] != target['official_source']
                        or row.get('official_version') != target.get('notes_identifier')):
                    raise ValueError('Invalid link to a separately documented platform update')
                continue
            if not row.get('official_version') or not row['date'] < note['date'] <= note['reviewed'] or note['date'] in seen:
                raise ValueError('Duplicate or inconsistent Rockstar notes update')
            if not note['summary'].strip() or not note['limit'].strip() or not note['fixes'] or any(
                not fix['title'].strip() or not fix['detail'].strip() for fix in note['fixes']
            ):
                raise ValueError('Empty Rockstar notes update')
            seen.add(note['date'])
    return sorted(data['records'], key=lambda row: row['date'], reverse=True)


def display_date(value):
    dt = date.fromisoformat(value)
    return f'{dt.day} {("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre").split()[dt.month-1]} {dt.year}'


def source_link(url, label):
    return '<a href="'+e(url, quote=True)+'" target="_blank" rel="noopener noreferrer">'+e(label)+' ↗</a>'


def followup_anchor(day):
    return 'note-' + day


def render_observations(snapshot, records, url):
    known = {row["date"]:row for row in records}
    followups = {note["date"]: row for row in records for note in row.get("followups", []) if "target_date" not in note}
    body = ('<section class="ed-section" id="osservazioni-ufficiali">'
            '<h2>Osservazioni automatiche delle note ufficiali</h2>'
            '<p>Il monitor registra le date e il numero delle voci effettivamente lette su Rockstar Support. '
            'Non verifica automaticamente il contenuto del riepilogo italiano, i numeri di versione o il funzionamento nel gioco.</p>')
    if snapshot["exported_at"]:
        stamp=snapshot["exported_at"]
        body += '<p>Ultima esportazione dello storico: <time datetime="'+e(stamp,quote=True)+'">'+e(stamp.replace("T"," ").replace("Z"," UTC"))+'</time>. Non indica una nuova lettura di Rockstar.</p>'
    if not snapshot["observations"]:
        return body+'<p>Nessuna osservazione automatica verificata. I riepiloghi redazionali sopra restano disponibili.</p></section>'
    body += '<ul>'
    for row in snapshot["observations"]:
        day=row["date"]; stamp=row["last_observed_at"]
        body += ('<li data-patch-observation="'+e(day,quote=True)+'"><strong>'+display_date(day)+'</strong> · '
                 +str(row["entry_count"])+' voci rilevate · PS5 / Xbox Series X|S.'
                 '<p>Ultima osservazione: <time datetime="'+e(stamp,quote=True)+'">'+e(stamp.replace("T"," ").replace("Z"," UTC"))+'</time>'
                 ' · Revisione: <code>'+e(row["content_sha256"][:12])+'</code>.</p>')
        if day in followups and row["source"] == followups[day]["official_source"]:
            target = PATH + followups[day]["date"] + '/#' + followup_anchor(day)
            body += '<p><a href="'+url(target)+'">Leggi la sintesi di questa sezione</a> nello stesso articolo.</p>'
        elif day in known:
            body += '<p><a href="'+url(PATH+day+'/')+'">Riepilogo italiano già pubblicato</a>. La rilettura non conferma automaticamente la corrispondenza del testo redazionale.</p>'
            if "headline_version" not in known[day] and row["entry_count"] != len(known[day]["fixes"]):
                body += '<p><strong>Numero di voci diverso: riepilogo da ricontrollare.</strong></p>'
        else:
            body += '<p>Riepilogo italiano non ancora pubblicato.</p>'
        body += '<p>'+source_link(row["source"],"Leggi le note Rockstar")+'</p></li>'
    return body+'</ul></section>'


def glitch_rechecks(records):
    """Match editorial evidence by date and exact platform build, never support title."""
    payload = json.loads(Path('data/patch-glitch-rechecks-v1.json').read_text(encoding='utf-8'))
    if payload['schema'] != 'gta6-patch-glitch-rechecks-v1':
        raise ValueError('Invalid glitch recheck schema')
    expected = {(r['date'], r['headline_platform'], r['headline_version'])
                for r in records if r.get('headline_version')}
    results = {}
    for review in payload['rechecks']:
        key = review['patch_date'], review['platform'], review['version']
        if key not in expected or key in results or date.fromisoformat(review['checked']) < date.fromisoformat(key[0]):
            raise ValueError('Glitch recheck must match a single dated console build')
        names = set()
        for state in ('working', 'pending'):
            for item in review[state]:
                sources = item['sources']
                links = {source['url'] for source in sources}
                if (not item['name'].strip() or not item['detail'].strip() or item['name'] in names
                        or len(links) != len(sources) or len(links) < (2 if state == 'working' else 1)
                        or any(not source_ok(source['url']) or not source['label'].strip() for source in sources)):
                    raise ValueError('Invalid glitch recheck evidence')
                if state == 'working' and any(
                    source.get('platform') != key[1] or source.get('version') != key[2]
                    or not key[0] <= date.fromisoformat(source.get('tested', '')).isoformat() <= review['checked']
                    for source in sources
                ):
                    raise ValueError('Working evidence must identify the post-patch console build')
                names.add(item['name'])
        results[key] = review
    return results


def render_glitch_recheck(row, review):
    scope = row['headline_version']+' su '+row['headline_platform']
    body = ('<section class="v-section" id="glitch-dopo-patch"><h2>Glitch dopo l’aggiornamento</h2>'
            '<p>Solo modalità Storia. Controlliamo i glitch per versione e piattaforma: '
            'il silenzio di Rockstar non dimostra che un metodo funzioni.</p>')
    if review:
        body += '<p>Ultima verifica delle fonti: <time datetime="'+e(review['checked'], quote=True)+'">'+display_date(review['checked'])+'</time>.</p>'
    body += '<h3>Ancora funzionanti: '+e(scope)+'</h3>'
    if not review or not review['working']:
        body += '<p>Nessun glitch riconfermato su questa versione con prove verificabili. Non significa che siano stati tutti corretti.</p>'
    for state, heading in (('working', ''), ('pending', 'Da verificare su questa versione')):
        if not review or not review[state]:
            continue
        if heading:
            body += '<h3>'+heading+'</h3>'
        body += '<ul>'
        for item in review[state]:
            body += ('<li data-glitch-state="'+state+'"><strong>'+e(item['name'])+'</strong><p>'
                     + e(item['detail'])+'</p><p>Fonti: '
                     + ' · '.join(source_link(source['url'], source['label']) for source in item['sources'])
                     + '</p></li>')
        body += '</ul>'
    return body+'</section>'


def build(write, layout, url, crumbs):
    records = load()
    observations = load_observations()
    rechecks = glitch_rechecks(records)
    paths = [PATH]
    index = (crumbs([('Patch GTA VI', PATH)]) +
             '<div class="ed-article"><section class="ed-intro"><h1>Patch e aggiornamenti GTA VI</h1>'
             '<p>Archivio cronologico delle correzioni confermate da Rockstar Games. '
             'Le versioni riportate da fonti indipendenti sono distinte dalle note ufficiali. '
             'Un aggiornamento non prova che ogni glitch o problema sia stato risolto.</p></section>'
             '<section class="ed-section"><h2>Ultimi aggiornamenti verificati</h2><ul>')
    for row in records:
        path = PATH+row['date']+'/'
        version = row.get('headline_version')
        title = ('GTA 6: aggiornamento '+version+' su '+row['headline_platform']
                 +' del '+display_date(row['date']) if version else
                 'Patch GTA VI '+(row['official_version']+' ' if row.get('official_version') else '')+'del '+display_date(row['date']))
        desc = (f"Versione {version} segnalata su PS5 e note Rockstar dell’8 dicembre: correzioni a Fully Catered, Power Play, The Cartel Heist e autosalvataggi."
                if version else
                f"{len(row['fixes'])} correzioni ufficiali di GTA VI del {display_date(row['date'])}: riepilogo in italiano, piattaforme e fonte Rockstar.")
        followups = sorted(row.get('followups', []), key=lambda note: note['date'], reverse=True)
        index += ('<li><a href="'+url(path)+'">'+e(title)+'</a> · '+str(len(row['fixes']))+
                  (' voci riassunte · Numero PS5 segnalato' if version else ' correzioni · Ufficiale'))
        inline = [note for note in followups if 'target_date' not in note]
        if inline:
            index += '<ul>'+''.join(
                '<li><a href="'+url(path)+'#'+followup_anchor(note['date'])+'">Note aggiornate il '
                +display_date(note['date'])+'</a></li>' for note in inline
            )+'</ul>'
        index += '</li>'
        body = (crumbs([('Patch GTA VI', PATH), (display_date(row['date']), path)]) +
                ('<article class="ed-article"><header class="ed-intro" data-patch-intro><span class="ed-kicker">'
                 + ('NOTE UFFICIALI · NUMERO PS5 SEGNALATO' if version else 'AGGIORNAMENTO · UFFICIALE')+'</span>')+
                '<h1>'+e(title)+'</h1><p>Data delle note Rockstar: <time datetime="'+row['date']+'">'+display_date(row['date'])+
                '</time> · Fonte consultata il '+display_date(row['reviewed'])+'</p><p>'+
                e('Piattaforme: '+', '.join(row['platforms']))+
                '. Ecco cosa cambia secondo le note ufficiali; non abbiamo effettuato una prova indipendente nel gioco.</p></header>')
        if version:
            body += ('<section class="v-section" id="versione-console"><h2>Due numeri, due riferimenti</h2>'
                     '<p><strong>'+e(version)+'</strong> è il numero della versione del gioco riportato su PS5. '
                     '<strong>'+e(row['notes_identifier'])+'</strong> è il numero nel titolo della scheda di Rockstar Support, '
                     'che raccoglie sia le note del 30 novembre sia quelle dell’8 dicembre. '
                     'Rockstar non indica in quella pagina il numero della versione PS5 né conferma il codice del pacchetto Xbox.</p>'
                     '<p>Per confrontarlo sulla tua PS5: evidenzia GTA VI, premi Options e apri Informazioni. '
                     'Controlla la voce Versione del gioco, non la versione del software di sistema.</p></section>')
        for note in followups:
            day = note['date']
            if 'target_date' in note:
                body += ('<section class="v-section" id="'+followup_anchor(day)+'"><h2>Note aggiornate: '
                         +display_date(day)+'</h2><p>Le correzioni di questa data sono raccolte nella '
                         '<a href="'+url(PATH+note['target_date']+'/')+'">scheda dell’aggiornamento dell’8 dicembre</a>. '
                         'Qui sotto restano le note del 30 novembre.</p></section>')
                continue
            body += ('<section class="v-section" id="'+followup_anchor(day)+'"><h2>Note aggiornate: '
                     '<time datetime="'+day+'">'+display_date(day)+'</time></h2><p>'+e(note['summary'])+'</p><ul>')
            for fix in note['fixes']:
                body += '<li><strong>'+e(fix['title'])+'</strong> — '+e(fix['detail'])+'</li>'
            body += ('</ul><p>'+e(note['limit'])+'</p><p>Fonte: '
                     +source_link(row['official_source'], 'Rockstar Support – note ufficiali GTA VI')
                     +'</p></section>')
        body += ('<section class="v-section" id="correzioni-ufficiali"><h2>Correzioni ufficiali'
                 +(' del '+display_date(row['date']) if followups else '')+'</h2><ul>')
        for fix in row['fixes']:
            body += '<li data-patch-fix><strong>'+e(fix['title'])+'</strong> — '+e(fix['detail'])+'</li>'
        body += '</ul>'+('<p><strong>Numero nella scheda Rockstar: '+e(row['official_version'])+'</strong>. Sintesi per temi, non elenco integrale né prova in gioco.</p>' if row.get('official_version') else '')+('<p>'+e(row['limit'])+'</p>' if row.get('limit') else '')+'<p>Fonte primaria: '+source_link(row['official_source'], 'Rockstar Support – note ufficiali GTA VI')+'</p></section>'
        if version:
            body += render_glitch_recheck(row, rechecks.get((row['date'], row['headline_platform'], version)))
        elif row.get('official_version') == '930.087.001':
            glitches=json.loads(Path('data/patch-glitches-v1.json').read_text(encoding='utf-8'))
            body+='<section id="glitch-dopo-patch"><h2>Glitch dopo la patch: cosa sappiamo</h2><p>Stato ricontrollato il '+e(glitches['checked'])+'. Verde significa segnalazione community, non garanzia. Il silenzio delle note non conferma un glitch. Effetti su salvataggi e trofei non verificati; solo single-player.</p>'
            if followups:
                body += '<p>La tabella è storica: non riconferma i metodi dopo l’aggiornamento delle note.</p>'
            body+='<div class="patch-glitch-table-wrap" role="region" aria-label="Stato dei glitch, tabella scorrevole" tabindex="0" style="overflow-x:auto"><table class="patch-glitch-table" style="width:100%;border-collapse:collapse;text-align:left"><caption>GTA VI · Patch '+e(glitches['patch'])+'</caption><thead><tr>'
            for label in ('Status','Nome Glitch','Descrizione Glitch','Link Articolo'):
                body+='<th scope="col" style="padding:.8rem;border-bottom:2px solid currentColor">'+label+'</th>'
            body+='</tr></thead><tbody>'
            for item in glitches['rows']:
                target=item.get('guide') or item['source']
                body+='<tr><td style="padding:.8rem;vertical-align:top;border-bottom:1px solid">'+e(item['status'])+'</td><th scope="row" style="padding:.8rem;vertical-align:top;border-bottom:1px solid">'+'<a href="'+e(target,quote=True)+'">'+e(item['name'])+'</a></th><td style="padding:.8rem;vertical-align:top;border-bottom:1px solid">'+e(item['detail'])+'</td><td style="padding:.8rem;vertical-align:top;border-bottom:1px solid"><a href="'+e(target,quote=True)+'" aria-label="Link: '+e(item['name'],quote=True)+'">Link</a></td></tr>'
            body+='</tbody></table></div>'
            body+='<details id="duplicazione-borse"><summary>Duplicazione valore borse: procedura segnalata (Community)</summary><p>Fonte: Insider Gaming, prova dichiarata dopo la patch del30/11; non testato da noi, piattaforma non specificata. Prima crea un salvataggio separato; nessuna garanzia per il platino.</p><ol><li>Con una borsa contenente bottino, annota il valore mostrato prima del tentativo.</li><li>Accovacciati, lascia la borsa a terra, guardala e raccoglila di nuovo, come descritto dalla fonte. Non inventiamo una combinazione di tasti.</li><li>Confronta il valore: se non cambia, il tentativo non dimostra che il metodo funzioni sulla tua build. Interrompi se noti problemi; non assumere una duplicazione della quantità di droga.</li></ol><p>'+source_link(glitches['rows'][0]['source'],'Resoconto originale')+'</p></details></section>'
        if row['version_reports']:
            body += '<section class="v-section" id="versioni-segnalate"><h2>Numeri di versione</h2><p>Riportati da fonti indipendenti; non presenti nelle note ufficiali consultate.</p><ul>'
            for version in row['version_reports']:
                body += '<li>'+e(version['platform'])+': <strong>'+e(version['version'])+'</strong></li>'
            body += '</ul><p>Fonti: '+ ' · '.join(source_link(s['url'], s['name']) for s in row['version_sources'])+'</p></section>'
        body += ('<section class="v-section"><h2>Se riscontri ancora un problema</h2>'
                 '<p>Verifica di avere l’aggiornamento installato dalla console e conserva un salvataggio separato prima di riprovare. '
                 'Non diamo per risolti bug non citati nelle note.</p><p>Guide correlate: '+
                 ' · '.join('<a href="'+url(link['path'])+'">'+e(link['label'])+'</a>' for link in row['related'])+
                 '</p><p><a href="'+url(PATH)+'">Tutte le patch GTA VI →</a></p></section></article>')
        schema = {'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'url':url(path),
                  'mainEntityOfPage':url(path),'inLanguage':'it-IT','datePublished':row['published'],
                  'author':{'@type':'Organization','name':'GTA 6 Italia','url':url()},
                  'citation':[row['official_source']]+[s['url'] for s in row['version_sources']]}
        if followups:
            schema['dateModified'] = max(note['reviewed'] for note in followups)
        write(path+'index.html', layout(title, desc, path, body, 'patch', structured=schema))
        paths.append(path)
    index += '</ul></section>'+render_observations(observations,records,url)+'</div>'
    title = 'Patch GTA VI: tutte le correzioni ufficiali | GTA 6 Italia'
    write(PATH+'index.html', layout(title, 'Archivio delle patch GTA VI per console, con date e fonti ufficiali Rockstar Games.', PATH, index, 'patch',
                                   structured={'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':url(PATH),'inLanguage':'it-IT'}))
    return paths
