"""Labels for individually sourced passages of a reviewed editorial article."""
from datetime import date
from html import escape
from urllib.parse import urlsplit

COMMUNITY = "COMMUNITY · DA VERIFICARE"
LABELS = {"UFFICIALE", "VERIFICATO", COMMUNITY, "PATCHED", "DATAMINING", "RUMOR"}
GLITCH = {"segnalato", "in verifica", "confermato funzionante", "corretto"}

def validate(row, official):
    claims = row.get("claim_labels")
    if claims is None:
        if row["status"] == "Per affermazione":
            raise ValueError("missing claim labels")
        return
    if row['status'] != 'Per affermazione':
        raise ValueError("mixed evidence requires individual labels")
    sources = {s['url'] for s in row['sources']}
    keys = {'answer'} | {f'section-{i}' for i,_ in enumerate(row['sections'],1)}
    if 'procedure' in row:
        keys.update(('where','requirements','result','warnings','done'))
        keys.update(f'step-{i}' for i,_ in enumerate(row['procedure']['steps'],1))
    if not isinstance(claims,dict) or keys != set(claims):
        raise ValueError("every passage needs a claim review")
    for c in claims.values():
        label=c['label']
        urls=c['sources']
        if label not in LABELS or not urls or not set(urls)<=sources:
            raise ValueError("missing reviewed claim source")
        hosts={urlsplit(u).hostname.removeprefix('www.') for u in urls}
        if label=='UFFICIALE' and not any(urlsplit(u).hostname in official for u in urls):
            raise ValueError("claim has no official primary source")
        if label=='VERIFICATO' and (len(hosts)<2 or c.get('independent_comparison') is not True):
            raise ValueError("claim lacks independent corroboration")
        if not all(c.get(k) for k in ('platform','version','observed','unknown')):
            raise ValueError("incomplete claim context")
        date.fromisoformat(c['date'])
        state=c.get('glitch_state')
        if row['category']=='Glitch' or state:
            if state not in GLITCH or (state=='corretto')!=(label=='PATCHED'):
                raise ValueError('invalid glitch status')
            if state=='confermato funzionante' and (label not in {'VERIFICATO','UFFICIALE'} or not c.get('current_test')):
                raise ValueError('current test required')
        if label=='PATCHED' and (not c.get('fix_version') or not c.get('fix_date')):
            raise ValueError('patch version and date required')

def badge(row,key):
    c=row.get('claim_labels',{}).get(key)
    if not c:return ''
    links=' · '.join('<a href="'+escape(url,quote=True)+'">Fonte '+str(i)+'</a>' for i,url in enumerate(c['sources'],1))
    return ('<small class="ed-claim"><strong>'+escape(c['label'])+'</strong> · '+
            escape(' · '.join(filter(None,[c.get('glitch_state'),c['date'],c['platform'],c['version']])))+
            ' · '+links+' · '+escape(c['observed'])+' '+escape(c['unknown'])+'</small> ')
