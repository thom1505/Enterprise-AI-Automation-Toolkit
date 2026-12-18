import unittest,tempfile,json,sys
from pathlib import Path
import pandas as pd
from audit_r81 import raw_grid,eligible,verify_manifest,audit_panel,compare_csvs,sha
class Tests(unittest.TestCase):
 def test_raw_grid_duplicate_rejected(self):
  with tempfile.TemporaryDirectory() as t:
   f=Path(t)/'raw.json'; rows=[{'countryiso3code':'FJI','date':str(y),'indicator':{'id':'IT.NET.USER.ZS'},'value':float(y-2000)} for y in range(2000,2025)]
   f.write_text(json.dumps([{'pages':1,'total':25,'sourceid':'2'},rows]))
   grid,_=raw_grid(f,['FJI']);self.assertEqual(len(eligible(grid)),22)
   rows[1]=rows[0];f.write_text(json.dumps([{'pages':1,'total':25,'sourceid':'2'},rows]))
   with self.assertRaises(ValueError):raw_grid(f,['FJI'])
 def test_missing_target_and_lags(self):
  g={('FJI',y):float(y-2000) for y in range(2000,2025)};g['FJI',2019]=None
  p=eligible(g)
  for y in range(2019,2023):self.assertNotIn(('FJI',y),p)
  self.assertIn(('FJI',2023),p)
if __name__=='__main__':unittest.main()
