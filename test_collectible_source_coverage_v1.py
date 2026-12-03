import json,unittest
from pathlib import Path
from collectible_source_coverage_v1 import render
class Coverage(unittest.TestCase):
 def test_partial_counts_and_conflict_do_not_claim_complete_route(self):
  data=json.loads(Path('data/collectible_routes_v4.json').read_text());before=json.dumps(data,sort_keys=True)
  text=render(data)
  self.assertIn('<td>1</td><td>24</td>',text);self.assertIn('<td>5</td><td>36</td>',text)
  self.assertIn('fonti divergenti',text);self.assertIn('non sono state accertate',text)
  self.assertEqual(text.count('<details>'),4)
  self.assertNotIn('<summary>Los Santos Pounders',text)
  self.assertIn('con 10 carte diverse te ne mancano 26',text)
  self.assertEqual(json.dumps(data,sort_keys=True),before)
