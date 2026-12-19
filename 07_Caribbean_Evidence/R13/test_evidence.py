import copy,json,tempfile,unittest,sys
from pathlib import Path
from evidence import *
from query_evidence import retrieve
from fetch_wdi import make_url,fetch
HERE=Path(__file__).resolve().parent
D=load(HERE/'results/dashboard_data.json')
class TestR13(unittest.TestCase):
 def test_catalog(self):
  n,d,t,s,m=catalog();self.assertEqual(len(n),15);self.assertEqual(len(d),12);self.assertEqual(len(t),42);self.assertEqual(len(s),76)
 def test_source_unique(self):self.assertEqual(len({x['id'] for x in D['sources']}),len(D['sources']))
 def test_grid(self):self.assertEqual(len(D['gaps']),15*42);self.assertEqual(sum(D['coverage'].values()),D['summary']['located_slots'])
 def test_no_unsupported_country(self):self.assertNotIn('MSR',[x['iso3'] for x in D['internet']])
 def test_absent_is_not_zero(self):
  self.assertIsNone(next(x['value'] for x in D['internet'] if x['iso3']=='SUR' and x['year']==2024))
 def test_conflicts(self):
  self.assertEqual({r['iso3'] for r in D['conflicts']},{'BHS','MSR','KNA'});self.assertEqual(len(D['conflicts']),4)
 def test_census_gate(self):
  self.assertTrue(all(x['dwelling_units_per_1000'] is None for x in D['census'] if x['quality']=='REVIEW_REQUIRED'))
 def test_census_formula(self):
  r=next(x for x in D['census'] if x['iso3']=='BLZ');self.assertAlmostEqual(r['dwelling_units_per_1000'],110718/397484*1000,places=3)
 def test_survey_gaps(self):
  self.assertAlmostEqual(D['diagnostics'][0]['value'],41.2)
  self.assertAlmostEqual(D['diagnostics'][2]['value'],25.6)
 def test_internet_summary(self):
  s=D['summary']['wdi_common_year_2024'];self.assertEqual(s['n'],13);self.assertAlmostEqual(s['mean'],76.32246380384615)
 def test_retrieval(self):
  r=retrieve(D,'TTO','water',8);self.assertTrue(r['facts']);self.assertTrue(all(x['iso3']=='TTO' and x['locator'] and x['source_url'] for x in r['facts']))
 def test_retrieve_abstains(self):self.assertEqual(retrieve(D,'GRD','disaster',9)['state'],'NO_MATCHING_EXTRACTED_FACTS')
 def test_wrong_country(self):
  with self.assertRaises(ValueError):retrieve(D,'USA')
 def test_bad_dimension(self):
  with self.assertRaises(ValueError):retrieve(D,'TTO',dimension=13)
 def test_numbers(self):
  for v in (True,'0',float('nan'),float('inf'),101,-1):
   with self.assertRaises(ValueError):number(v,0,100)
  self.assertEqual(number(0,0,100),0);self.assertIsNone(number(None,0,100))
 def fixture(self):
  return [{'page':1,'pages':1,'total':1,'sourceid':'2','lastupdated':'2026-12-16'},[{'countryiso3code':'TTO','date':'2024','indicator':{'id':'IT.NET.USER.ZS','value':'Internet'},'value':0}]]
 def spec(self):return {'code':'IT.NET.USER.ZS','unit':'percent','range':[0,100]}
 def test_zero_missing(self):
  r=parse_wdi(self.fixture(),self.spec(),{'TTO','SUR'},{2024});self.assertEqual({x['iso3']:x['status'] for x in r},{'TTO':'observed','SUR':'absent'})
 def test_null(self):
  f=self.fixture();f[1][0]['value']=None;self.assertEqual(parse_wdi(f,self.spec(),{'TTO'},{2024})[0]['status'],'null')
 def test_bad_source(self):
  f=self.fixture();f[0]['sourceid']='3'
  with self.assertRaises(ValueError):parse_wdi(f,self.spec(),{'TTO'},{2024})
 def test_pagination(self):
  f=self.fixture();f[0]['pages']=2
  with self.assertRaises(ValueError):parse_wdi(f,self.spec(),{'TTO'},{2024})
 def test_duplicate_wdi(self):
  f=self.fixture();f[0]['total']=2;f[1]*=2
  with self.assertRaises(ValueError):parse_wdi(f,self.spec(),{'TTO'},{2024})
 def test_wrong_series(self):
  f=self.fixture();f[1][0]['indicator']['id']='BAD'
  with self.assertRaises(ValueError):parse_wdi(f,self.spec(),{'TTO'},{2024})
 def test_wrong_country_year(self):
  f=self.fixture()
  with self.assertRaises(ValueError):parse_wdi(f,self.spec(),{'SUR'},{2024})
  with self.assertRaises(ValueError):parse_wdi(f,self.spec(),{'TTO'},{2023})
 def test_no_data_mean(self):
  self.assertIsNone(common_year([],{'TTO'},2024)['mean'])
 def test_wdi_url(self):
  u=make_url({'TTO','ATG'},'SP.POP.TOTL',2020,2024);self.assertIn('/ATG;TTO/indicator/SP.POP.TOTL?',u);self.assertIn('source=2',u)
 def test_invalid_census(self):
  x=load(DATA/'census_snapshots.json');x['a']['rows'].append(x['a']['rows'][0]);_,_,_,_,ss=catalog()
  with self.assertRaises(ValueError):census_analysis(x,{r['iso3'] for r in D['countries']},ss)
 def test_archive_guard(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'fake.json';p.write_text('[]')
   with self.assertRaisesRegex(ValueError,'hash mismatch'):run(DATA,p,Path(t)/'out')
 def test_restricted(self):
  self.assertTrue(all(next(s for s in D['sources'] if s['id']==x['source_id'])['kind']!='restricted_catalog' for x in D['observations']))
 def test_download_outside_repo(self):
  with self.assertRaises(ValueError):fetch(BASE/'bad_download',2020,2024,delay=0)
 def test_mock_source_failure(self):
  def reader(u):raise OSError('fixture offline')
  with tempfile.TemporaryDirectory() as t:
   s=fetch(Path(t)/'mock',2024,2024,delay=0,reader=reader);self.assertEqual(s['series_failed'],22);self.assertEqual(s['records'],0)
if __name__=='__main__':unittest.main()
