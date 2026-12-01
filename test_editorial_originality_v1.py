import unittest
from copy import deepcopy
from editorial_originality_v1 import validate,signature
class Originality(unittest.TestCase):
 def test_no_promotion_without_exact_review_or_with_copied_prose(self):
  row={'id':'one','answer':'Una risposta scritta con una prospettiva pratica indipendente.','sections':[{'text':'Una spiegazione originale, con limiti e controllo conclusivo.'}]}
  record={k:'Una dichiarazione editoriale circostanziata.' for k in ['reviewer','independent_structure','value_added','platform','game_version','verification_method']}
  record['fingerprint']=signature(row);registry={'items':{'one':record}}
  validate(row,[],registry)
  with self.assertRaises(ValueError):validate({**row,'answer':'Testo modificato'},[],registry)
  copied=' '.join('parola'+str(i) for i in range(25));row['sections'][0]['text']=copied;record['fingerprint']=signature(row)
  with self.assertRaisesRegex(ValueError,'overlap'):validate(row,[copied],registry)
  with self.assertRaises(ValueError):validate(row,[],{'items':{}})
