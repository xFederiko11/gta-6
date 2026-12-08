"""CODEX02: consume every due, reviewed candidate atomically; no editorial changes."""
from datetime import datetime,timedelta
import json,os
from pathlib import Path
import daily_editorial as e
POLICY=Path('data/publishing-policy-v1.json')
def due_queue(queue,now):
 policy=json.loads(POLICY.read_text()) if POLICY.exists() else {}
 overrides=policy.get('release_reviewed_without_old_target',{})
 result=[]
 for row in queue:
  override=overrides.get(row['id'])==e.fingerprint(row)
  if row.get('publish_after') and not override:
   stamp=datetime.fromisoformat(row['publish_after'])
   if stamp.tzinfo is None:raise ValueError('Editorial embargo requires timezone')
   if stamp>now:continue
  result.append(row)
 return result

def stage():
 from article_chronology_v1 import inventory
 now=datetime.now(e.ROME);today=now.date();history=e.releases()
 known={path:title for path,title,_,_ in inventory()}
 sources={e.source_key(s['url']) for item in e.snapshot(Path('data/articles.json'))['articles'] for s in item['sources']}
 queue=e.snapshot(e.QUEUE);pending=due_queue([r for r in queue if r['id'] not in {h['id'] for h in history}],now)
 selected=[];blocks=[]
 while pending:
  row,blocked=e.select(pending,history+selected,known,sources,today);blocks.extend(blocked)
  if not row:break
  row['release_slot']=(now+timedelta(microseconds=len(selected))).isoformat()
  selected.append(row);known[e.path_for(row)]=row['title'];pending=[r for r in pending if r['id']!=row['id']]
 if selected:e.write_snapshot(e.LEDGER,history+selected)
 batch=[{'id':r['id'],'published':r['published'],'slot':r['release_slot'],'fingerprint':e.fingerprint(r)} for r in selected]
 e.output(batch=json.dumps(batch,separators=(',',':')))
 if selected:
  r=selected[0];e.output(candidate=r['id'],date=r['published'],slot=r['release_slot'],fingerprint=e.fingerprint(r))
 print('PUBLICATION_BATCH_READY',len(batch),'BLOCKS',list(dict.fromkeys(blocks)))

def persist(batch):
 # Validate complete batch in memory BEFORE replacing the journal.
 history=e.releases();queue={r['id']:r for r in e.snapshot(e.QUEUE)};new=[]
 ids={r['id'] for r in history};slots={r.get('release_slot') for r in history}
 for approved in batch:
  ident=approved['id'];slot=datetime.fromisoformat(approved['slot'])
  if slot.tzinfo is None or ident in ids or slot.isoformat() in slots:raise ValueError('Duplicate ID/slot in release batch')
  row={**queue[ident],'published':approved['published'],'release_slot':slot.isoformat()}
  if slot.astimezone(e.ROME).date().isoformat()>row['published'] or e.fingerprint(row)!=approved['fingerprint']:raise ValueError('Batch changed after QA')
  new.append(row);ids.add(ident);slots.add(slot.isoformat())
 e.write_snapshot(e.LEDGER,history+new)

def verify(mode,batch):
 cache={}
 for row in batch:
  (e.verify_local if mode=='local' else e.verify_live)(row['id'])
  if mode=='live':cache[row['fingerprint']]={'checked_at':datetime.now(e.ROME).isoformat()}
 if mode=='live':
  Path('.runtime').mkdir(exist_ok=True)
  Path('.runtime/publication-verified.json').write_text(json.dumps(cache))

def record_events(batch):
 import base64,subprocess
 repo=os.environ['GITHUB_REPOSITORY'];path='data/publication-events-v1.json';endpoint='repos/'+repo+'/contents/'+path
 old=subprocess.run(['gh','api',endpoint],capture_output=True,text=True)
 payload={'message':'Record independently verified public article events','branch':'main'}
 if old.returncode:
  if 'HTTP 404' not in old.stderr:raise RuntimeError('Event journal unavailable')
  events={};baseline=[]
 else:
  data=json.loads(old.stdout);payload['sha']=data['sha'];document=json.loads(base64.b64decode(data['content']));events=document['events'];baseline=document.get('baseline_release_ids',[])
 now=datetime.now(e.ROME).isoformat();rows={r['id']:r for r in e.releases()}
 cache_path=Path('.runtime/publication-verified.json');cache=json.loads(cache_path.read_text()) if cache_path.exists() else {}
 added=0
 for row in rows.values():
  key=e.fingerprint(row)
  if row['id'] in baseline or key in events:continue
  if key not in cache:e.verify_live(row['id'])
  checked=cache.get(key,{}).get('checked_at',now);added+=1
  events.setdefault(key,{'id':row['id'],'revision':key,'url':e.BASE+e.path_for(row),'cover_sha256':(row.get('cover') or {}).get('sha256'),
                         'first_verified_at':checked,'source_commit':os.environ.get('GITHUB_SHA'),'state':'PUBLISHED_SITE'})
 if not added:return
 raw=json.dumps({'schema':'botx-publication-events-v1','baseline_release_ids':baseline,'events':events},ensure_ascii=False,indent=2).encode()
 payload['content']=base64.b64encode(raw).decode()
 subprocess.run(['gh','api',endpoint,'--method','PUT','--input','-'],input=json.dumps(payload),text=True,check=True,stdout=subprocess.DEVNULL)
 print('VERIFIED_PUBLIC_EVENTS',added)

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('action',choices=['stage','persist','local','live','events']);a=p.parse_args()
 batch=json.loads(os.getenv('PUBLICATION_BATCH','[]'))
 if a.action=='stage':stage()
 elif a.action=='persist':persist(batch)
 elif a.action=='events':record_events(batch)
 else:verify(a.action,batch)
