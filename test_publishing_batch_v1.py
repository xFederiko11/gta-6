import json,unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import publishing_batch_v1 as b
import daily_editorial as e
class Batch(unittest.TestCase):
 def test_no_daily_or_one_article_cap_and_atomic_approval(self):
  with TemporaryDirectory() as d,patch.multiple(e,QUEUE=Path(d)/'q',LEDGER=Path(d)/'l'):
   e.write_snapshot(e.QUEUE,[{'id':'one'},{'id':'two'}]);e.write_snapshot(e.LEDGER,[])
   batch=[]
   for i in ('one','two'):
    slot='2026-12-01T10:00:00.00000'+str(len(batch))+'+01:00';row={'id':i,'published':'2026-12-01','release_slot':slot}
    # ISO canonical representation is normalized by producer.
    row['release_slot']=datetime.fromisoformat(slot).isoformat()
    batch.append({'id':i,'published':row['published'],'slot':row['release_slot'],'fingerprint':e.fingerprint(row)})
   bad=[*batch[:-1],{**batch[-1],'fingerprint':'changed'}]
   with self.assertRaises(ValueError):b.persist(bad)
   self.assertEqual(e.releases(),[]);b.persist(batch);self.assertEqual(len(e.releases()),2)
   with self.assertRaises(ValueError):b.persist(batch)
 def test_only_exact_policy_override_removes_old_target(self):
  row={'id':'one','publish_after':'2026-12-02T10:00:00+01:00'}
  with TemporaryDirectory() as d,patch.object(b,'POLICY',Path(d)/'policy'):
   self.assertFalse(b.due_queue([row],datetime(2026,12,1,12,tzinfo=e.ROME)))
   b.POLICY.write_text(json.dumps({'release_reviewed_without_old_target':{'one':e.fingerprint(row)}}))
   self.assertEqual(b.due_queue([row],datetime(2026,12,1,12,tzinfo=e.ROME)),[row])
