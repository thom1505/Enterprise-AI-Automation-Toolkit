import copy, pathlib,tempfile, unittest,sys,json
from country_profiles import read_inputs,build,validate,markdown,blob,EXPECTED
from validate_acquisition import review
BASE=pathlib.Path(__file__).resolve().parent
R13=next((p for p in [BASE.parent/'R13', BASE.parents[2]/'bridgewell_r13_work/07_Caribbean_Evidence/R13'] if (p/'results/dashboard_data.json').exists()),BASE.parent/'R13')
class CountryTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d,cls.rows,cls.manifest=read_inputs(R13/'results');cls.r,cls.matrix,cls.actions=build(cls.d,cls.rows,cls.manifest);cls.profiles={p['iso3']:p for p in cls.r['profiles']}
 def test_scope(self):self.assertEqual((len(self.profiles),len(self.matrix),len(self.actions)),(15,180,630))
 def test_dimensions(self):
  for p in self.profiles.values():self.assertEqual(sorted(x['dimension'] for x in p['dimensions']),list(range(1,13)))
 def test_document_count(self):
  for p in self.profiles.values():self.assertEqual(sum(p['totals'].values()),42)
  self.assertEqual((self.r['summary']['located'],self.r['summary']['discovery'],self.r['summary']['pending']),(20,14,596))
 def test_missing(self):
  self.assertIsNone(self.profiles['MSR']['internet']);self.assertIsNone(self.profiles['SUR']['internet']['value_2024']);self.assertIsNone(self.profiles['SUR']['internet']['change_2015_2024_pp'])
 def test_conflict_gate(self):
  for country in ('BHS','KNA','MSR'):
   p=self.profiles[country];self.assertEqual(p['dimensions'][0]['status'],'CONFLICT_REVIEW_REQUIRED');self.assertIsNone(p['census']['dwelling_units_per_1000']);self.assertIn('HOLD',markdown(p,self.r['summary']['benchmark']))
 def test_benchmark(self):self.assertAlmostEqual(self.r['summary']['benchmark']['mean'],76.32246380384615);self.assertEqual(self.r['summary']['benchmark']['n'],13)
 def test_years(self):
  for p in self.profiles.values():
   if p['internet']:self.assertEqual([r['year'] for r in p['internet']['history']],list(range(2000,2025)))
 def test_citations(self):
  for p in self.profiles.values():
   sources={s['id'] for s in p['sources']}
   self.assertTrue(all(r['source_id'] in sources for r in p['observations']+p['diagnostics']))
   self.assertTrue(all(r['source_a'] in sources and r['source_b'] in sources for r in p['conflicts']))
 def test_coverage_is_not_score(self):
  self.assertEqual(sum(self.r['summary']['dimension_status_counts'].values()),180)
  self.assertEqual(self.r['summary']['dimension_status_counts']['SCREENING_EVIDENCE'],25)
 def test_nonfinite(self):
  r=copy.deepcopy(self.rows);r[0]['value']='NaN'
  with self.assertRaises(ValueError):validate(self.d,r)
 def test_duplicate(self):
  with self.assertRaises(ValueError):validate(self.d,self.rows+[self.rows[0]])
 def test_unknown_source(self):
  d=copy.deepcopy(self.d);d['observations'][0]['source_id']='INVALID'
  with self.assertRaises(ValueError):validate(d,self.rows)
 def test_wrong_input_hash(self):
  with tempfile.TemporaryDirectory() as t:
   p=pathlib.Path(t);(p/'dashboard_data.json').write_text('{}')
   with self.assertRaises(ValueError):read_inputs(p)
 def test_zero_is_observed(self):
  r=copy.deepcopy(self.rows);r[0]['value']='0';validate(self.d,r)
 def test_bad_null(self):
  r=copy.deepcopy(self.rows);r[0]['status']='null'
  with self.assertRaises(ValueError):validate(self.d,r)
 def test_repeat(self):self.assertEqual(build(self.d,self.rows,self.manifest)[0],self.r)
 def test_replay_mock_and_tamper(self):
  sys.path.insert(0,str(R13));from fetch_wdi import fetch
  # Deliberate all-failed fixture: tests partial run replay, not a measured network failure.
  def failure(url):raise OSError('fixture')
  with tempfile.TemporaryDirectory() as t:
   run=pathlib.Path(t)/'run';fetch(run,2024,2024,delay=0,reader=failure)
   result=review(run,R13);self.assertEqual(result['series_failed'],22);self.assertFalse(result['publication_approved'])
   (run/'observations.csv').write_text('wrong\n')
   with self.assertRaises(ValueError):review(run,R13)
 def test_replay_success_fixture(self):
  sys.path.insert(0,str(R13));from fetch_wdi import fetch
  # All fixture values null, valid metadata; no real new observations.
  def fixture(url):
   from urllib.parse import urlsplit
   parts=urlsplit(url).path.split('/');countries=parts[3].split(';');code=parts[5]
   return json.dumps([{'sourceid':'2','page':1,'pages':1,'total':len(countries),'lastupdated':'fixture'},[{'countryiso3code':c,'date':'2024','indicator':{'id':code,'value':'fixture'},'value':None} for c in countries]]).encode()
  with tempfile.TemporaryDirectory() as t:
   run=pathlib.Path(t)/'run';fetch(run,2024,2024,delay=0,reader=fixture)
   r=review(run,R13);self.assertEqual(r['series_parsed'],22);self.assertEqual(r['records'],308);self.assertEqual(r['non_null'],0);self.assertFalse(r['publication_approved'])
   f=next((run/'raw').iterdir());f.write_bytes(f.read_bytes()+b' ')
   with self.assertRaises(ValueError):review(run,R13)
if __name__=='__main__':unittest.main()
