import copy,math,tempfile,unittest
from pathlib import Path
from research import read,compute,describe,diff,ratio,run,BASE
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.inputs=read(BASE/'data');cls.r=compute(*cls.inputs);cls.p={p['iso3']:p for p in cls.r['profiles']};cls.s=cls.r['summary'];cls.d={r['metric']:r['value'] for r in cls.r['local_diagnostics']}
 def test_scope(self):self.assertEqual(len(self.p),15)
 def test_reported_gdi(self):self.assertEqual(self.s['gdi_values'],11)
 def test_msr(self):self.assertIsNone(self.p['MSR']['income_f_m_pct']);self.assertIsNone(self.p['MSR']['lfpr_gap_m_f_pp'])
 def test_bahamas_hold(self):self.assertIsNone(self.p['BHS']['lfpr_gap_m_f_pp']);self.assertIsNone(self.p['BHS']['gii_screening']);self.assertEqual(self.p['BHS']['gii']['lfpr_f_2023'],98.7)
 def test_eligible(self):self.assertEqual(self.s['lfpr_eligible_pairs'],10)
 def test_tto(self):self.assertAlmostEqual(self.p['TTO']['income_f_m_pct'],100*25349/41470);self.assertEqual(self.p['TTO']['lfpr_gap_m_f_pp'],17.5)
 def test_observed_pairs(self):self.assertEqual((self.s['income_lower_female_count'],self.s['schooling_female_at_least_male_count'],self.s['joint_complete_n']),(11,9,11))
 def test_income_median(self):self.assertAlmostEqual(self.s['regional_statistics']['income_f_m_pct']['median'],69.15457268)
 def test_belize_gap(self):self.assertEqual(self.d['Maya minus Creole household-head poverty incidence'],51.6)
 def test_belize_reversal(self):self.assertEqual(self.d['Male-headed minus female-headed poverty incidence (rural)'],8.2);self.assertEqual(self.d['Male-headed minus female-headed poverty incidence (urban)'],-2.1)
 def test_jamaica(self):self.assertEqual(self.d['Urban minus rural ethnic or immigration origin discrimination/harassment'],1.6)
 def test_complaints(self):
  self.assertAlmostEqual(self.d['Race/ethnicity allegations among recognized-ground complaints'],100*26/83);self.assertAlmostEqual(self.d['Race/ethnicity allegations among all received complaints'],100*26/108)
 def test_missing(self):self.assertIsNone(diff(None,4));self.assertIsNone(ratio(10,0));self.assertIsNone(ratio(None,4));self.assertEqual(diff(0,4),-4)
 def test_loo(self):self.assertEqual(describe([1,2,3,None])['loo_median_range'],[1.5,2.5])
 def test_sources(self):self.assertTrue(all(x['source_id'] in self.r['sources'] for p in self.p.values() for x in p['local']))
 def test_no_crossclass(self):self.assertFalse(self.s['cross_classified_sex_ethnicity_outcomes_available'])
 def test_repeat(self):self.assertEqual(compute(*self.inputs),self.r)
 def test_repro(self):
  with tempfile.TemporaryDirectory() as t:
   run(BASE/'data',Path(t))
   for p in Path(t).iterdir():self.assertEqual(p.read_bytes(),(BASE/'results'/p.name).read_bytes())
 def modified(self,filename,edit):
  import shutil
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);shutil.copytree(BASE/'data',p/'data');f=p/'data'/filename;f.write_text(edit(f.read_text()),encoding='utf-8')
   with self.assertRaises(ValueError):read(p/'data')
 def test_invalid_value(self):self.modified('gdi.csv',lambda s:s.replace('80.6,74.9','NaN,74.9',1))
 def test_duplicate(self):self.modified('gii.csv',lambda s:s+s.splitlines()[1]+'\n')
 def test_missing_hold(self):self.modified('gii.csv',lambda s:s.replace('HOLD_LFPR_GII_UNUSUAL_VALUES',''))
 def test_wrong_ratio(self):self.modified('gdi.csv',lambda s:s.replace('1.034,0.869','1.5,0.869'))
 def test_unknown_source(self):self.modified('local_evidence.csv',lambda s:s.replace('TTO_CENSUS','UNKNOWN',1))
if __name__=='__main__':unittest.main()
