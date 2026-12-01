"""Reproduce only the two reviewed original support diagrams, no external assets."""
import hashlib,json
from pathlib import Path
import infographic_cards_v1 as renderer
ROOT=Path(__file__).resolve().parents[1]
def render():
 cards=json.loads((ROOT/'editorial/media/support-cards-v1.json').read_text())
 queue=json.loads((ROOT/'data/daily_editorial_queue.json').read_text())
 for row in queue:
  if row['id'] not in cards:continue
  data=renderer.jpeg(cards[row['id']])
  (ROOT/'editorial/media'/ (row['id']+'.jpg')).write_bytes(data)
  row['cover']['sha256']=hashlib.sha256(data).hexdigest()
 (ROOT/'data/daily_editorial_queue.json').write_text(json.dumps(queue,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':render()
