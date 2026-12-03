"""Reader-facing limits of existing cards coverage, not new gameplay instructions."""
from collections import Counter
from html import escape
import json
from pathlib import Path

def render(data):
 reviews=json.loads(Path('data/dossier-source-coverage-v1.json').read_text())['reviews']
 counts=Counter(p['source'] for p in data['points'] if p['type']=='cards')
 body=['<section class="cr-alert" data-source-coverage-review style="min-width:0"><h2>Carte: punti in questa checklist e set completi</h2>',
 '<p>Il contatore locale misura i checkpoint descritti qui. Per capire quanto manca a un set, confrontalo con il menu del gioco e con le fonti dedicate. Confronto delle fonti del 1 dicembre 2026.</p>',
 '<div style="max-width:100%;overflow-x:auto"><table><caption>Copertura della checklist, senza nuove posizioni verificate</caption><thead><tr><th>Set</th><th>Punti qui</th><th>Totale nelle fonti</th><th>Confronto</th></tr></thead><tbody>']
 for row in reviews:
  assert row['scope']=='source_coverage_only' and row['reviewed_originals'] and not row['gameplay_method_ready']
  body.append('<tr><th><a href="'+escape(row['powerpyx'],quote=True)+'">'+escape(row['topic'])+'</a></th><td>'+str(sum(p['type']=='cards' and (p['source'] in row['local_source_keys'] or row['topic'].casefold() in p['name'].casefold()) for p in data['points']))+'</td><td>'+(str(row['powerpyx_total']) if row['powerpyx_total']==row['pushsquare_total'] else str(row['powerpyx_total'])+' / '+str(row['pushsquare_total'])+' — divergenti')+'</td><td><a href="'+escape(row['pushsquare'],quote=True)+'">Push Square · Sammy Barker</a> / PowerPyx</td></tr>')
 body+=['</tbody></table></div><p><strong>Corkers, carta #2 Victor Maravilla: fonti divergenti.</strong> Push Square indica lo Starlet Motel; PowerPyx indica Ambrosia. Il punto locale conserva la precedente attribuzione a Push Square: non considerarlo una posizione riconfermata o una prova di mancabilità dopo la patch.</p>',
 '<p><strong>Pounders: totale non concorde.</strong> PowerPyx indica 24 carte, Push Square 18: prima di pianificare il completamento, controlla il contatore del tuo gioco. La concordanza degli altri totali non conferma tutti i luoghi. Versione della patch e sicurezza dei trofei non sono state accertate da questo confronto; nessun nuovo metodo è dichiarato funzionante.</p></section>']
 body.append('<section><h2>Quante carte mi mancano?</h2><p>Apri la tua raccolta nel gioco e scegli un set. Leggi quante carte possiedi in quel set. Parti da quel numero: una spunta sulla checklist del sito indica soltanto un punto visitato.</p>')
 for row in reviews:
  total=row['powerpyx_total']
  if total!=row['pushsquare_total']:
   continue
  topic=escape(row['topic'])
  body.append('<details><summary>'+topic+' · '+str(total)+' carte</summary><p>Cerca '+topic+
              ' nella raccolta. Sottrai le tue carte da '+str(total)+'. Per esempio, con 10 carte diverse te ne mancano '+
              str(total-10)+'. Quando il tuo conteggio arriva a '+str(total)+
              ', hai raggiunto il totale riportato dalle due guide.</p><p>Per cercare la prossima carta confronta i punti di '+
              '<a href="'+escape(row['powerpyx'],quote=True)+'">PowerPyx</a> e '+
              '<a href="'+escape(row['pushsquare'],quote=True)+'">Push Square</a> con quelli che hai già raccolto.</p></details>')
 body.append('</section>')
 return ''.join(body)
