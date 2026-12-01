"""Fail-closed review attestation plus literal-copy screening, never proof of originality."""
import hashlib,json,re
from pathlib import Path
REVIEWS=Path('editorial/reviews/production-v1.json')
def signature(row):
 return hashlib.sha256(json.dumps({k:v for k,v in row.items() if k not in {'published','release_slot'}},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def validate(row,sources,registry=None):
 records=(registry if registry is not None else json.loads(REVIEWS.read_text()))['items']
 record=records.get(row['id'])
 if not record or record['fingerprint']!=signature(row):raise ValueError('original editorial review missing or stale')
 for name in ('reviewer','independent_structure','value_added','platform','game_version','verification_method'):
  if not isinstance(record.get(name),str) or len(record[name].strip())<8:raise ValueError('incomplete editorial attestation: '+name)
 # Screen prose, not quoted source evidence or factual menu labels.
 prose=[row['answer']]+[s['text'] for s in row['sections']]
 words=lambda text:re.findall(r'\w+',text.casefold())
 windows=set()
 for text in sources:
  tokens=words(text)
  windows.update(tuple(tokens[i:i+20]) for i in range(len(tokens)-19))
 for text in prose:
  tokens=words(text)
  if any(tuple(tokens[i:i+20]) in windows for i in range(len(tokens)-19)):
   raise ValueError('extended literal overlap with source: rewrite independently')
