from datetime import datetime
import unittest
from editorial_slots_v1 import candidates,ROME,aware
class Slots(unittest.TestCase):
 def test_no_early_release_two_slots_and_unbounded_extra(self):
  q=[{'id':'one','kind':'evergreen'}];t=lambda h:datetime(2026,12,2,h,tzinfo=ROME)
  self.assertFalse(candidates(q,[],t(9))[0]);s=candidates(q,[],t(10))[1]['one']
  hist=[{'id':'old','published':'2026-12-02','release_slot':s}]
  self.assertFalse(candidates(q,hist,t(17))[0]);self.assertTrue(candidates(q,hist,t(18))[0])
  hist.append({'id':'two','release_slot':t(18).isoformat()})
  self.assertFalse(candidates(q,hist,t(20))[0])
  q[0]['publish_after']=t(19).isoformat();self.assertTrue(candidates(q,hist,t(20))[0])
  q.append({'id':'urgent','kind':'news'});self.assertEqual(len(candidates(q,hist,t(20))[0]),2)
 def test_duplicates_dst_and_bad_dates(self):
  q=[{'id':'one','kind':'evergreen','publish_after':'2026-07-01T10:00:00+02:00'}]
  self.assertEqual(aware(q[0]['publish_after']).utcoffset().total_seconds(),7200)
  self.assertFalse(candidates(q,[{'id':'one'}],datetime(2026,12,2,20,tzinfo=ROME))[0])
  q[0]['publish_after']='2026-12-02T10:00:00'
  with self.assertRaises(ValueError):candidates(q,[],datetime(2026,12,2,20,tzinfo=ROME))

 def test_multiple_records_same_day_and_slot_collision(self):
  from pathlib import Path
  from tempfile import TemporaryDirectory
  from unittest.mock import patch
  import daily_editorial as e
  with TemporaryDirectory() as t,patch.multiple(e,QUEUE=Path(t)/'q.json',LEDGER=Path(t)/'l.json'):
   a={'id':'one'};b={'id':'two'};e.write_snapshot(e.QUEUE,[a,b]);e.write_snapshot(e.LEDGER,[])
   for row,h in [(a,10),(b,18)]:
    slot=datetime(2026,12,2,h,tzinfo=ROME).isoformat();approved={**row,'published':'2026-12-02','release_slot':slot}
    e.persist(row['id'],'2026-12-02',e.fingerprint(approved),slot)
   self.assertEqual(len(e.releases()),2)
   with self.assertRaises(ValueError):e.persist('two','2026-12-02','bad',slot)
