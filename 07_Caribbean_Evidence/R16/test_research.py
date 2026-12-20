import csv,json,shutil,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import research as R
import acquire_wdi as A
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=R.compute(R.BASE/'data',R.R15);cls.e=cls.d['r16'];cls.s=cls.e['summary']
 def test_base_unchanged(self):self.assertEqual({k:v for k,v in self.d.items() if k!='r16'},R.load(R.R15))
 def test_scope(self):self.assertEqual(set(self.e['regional']),set(R.SCOPE))
 def test_counts(self):self.assertEqual((self.s['regional_observations'],self.s['regional_cells'],self.s['national_observations']),(68,90,65))
 def test_migrant_sum(self):self.assertEqual(self.s['observed_migrant_stock_sum'],501431)
 def test_migrant_median(self):self.assertAlmostEqual(self.s['regional_statistics']['migrant_share']['median'],7.85)
 def test_neet(self):self.assertEqual(self.s['female_neet_higher'],8);self.assertEqual(self.s['female_neet_lower'],2);self.assertAlmostEqual(self.s['regional_statistics']['neet_gap_f_m']['median'],6.35)
 def test_neet_gap(self):self.assertEqual(self.e['regional']['BLZ']['neet_gap_f_m'],21.4);self.assertEqual(self.e['regional']['BRB']['neet_gap_f_m'],-7.9)
 def test_missing_not_zero(self):self.assertTrue(all(v is None for v in self.e['regional']['MSR'].values()));self.assertEqual(self.e['regional']['HTI']['migrant_share'],.2)
 def test_diagnostics(self):self.assertEqual([d['value'] for d in self.e['derived']],[4.7,2.2,1.1,13.8,27.8,24.3,27.7,43.8])
 def test_coverage(self):self.assertFalse(self.e['coverage']['MSR']['migration']);self.assertTrue(self.e['coverage']['TTO']['Migration inclusion']);self.assertFalse(self.e['coverage']['BLZ']['GBV'])
 def test_source_keys(self):self.assertTrue(all(x['source_id'] in self.e['sources'] for x in self.e['national']))
 def test_percent(self):
  for v in ('NaN','inf','-1','100.1','x',''):
   with self.assertRaises(ValueError):R.numeric(v,'percent')
 def test_count(self):
  with self.assertRaises(ValueError):R.numeric('1.1','persons')
 def test_zero(self):self.assertEqual(R.numeric('0','percent'),0)
 def alter(self,file,fn):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)/'data';shutil.copytree(R.BASE/'data',d);p=d/file;rr=R.table(p);fn(rr)
   with p.open('w',newline='',encoding='utf8') as f:
    w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
   with self.assertRaises(ValueError):R.compute(d,R.R15)
 def test_duplicate_country(self):self.alter('regional.csv',lambda r:r.append(r[0].copy()))
 def test_neet_partial(self):self.alter('regional.csv',lambda r:r[1].update(neet_female=''))
 def test_neet_bounds(self):self.alter('regional.csv',lambda r:r[1].update(neet_total='95'))
 def test_duplicate_national(self):self.alter('national.csv',lambda r:r.append(r[0].copy()))
 def test_provenance(self):self.alter('national.csv',lambda r:r[0].update(source_id='UNKNOWN'))
 def test_dtm_label(self):self.alter('national.csv',lambda r:r[-1].update(limitations='representative'))
 def test_ipv_period(self):self.alter('national.csv',lambda r:r[2].update(value='99'))
 def test_pinned_base(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'base';p.write_text('{}')
   with self.assertRaises(ValueError):R.compute(R.BASE/'data',p)
 def test_outputs(self):
  with tempfile.TemporaryDirectory() as td:
   R.run(R.BASE/'data',R.R15,Path(td))
   for name in ('summary.json','dashboard_data.json','regional_indicators.csv','regional_long.csv','coverage.csv','national_diagnostics.csv'):
    self.assertEqual((Path(td)/name).read_bytes(),(R.BASE/'results'/name).read_bytes())
class ApiTests(unittest.TestCase):
 m=R.load(R.BASE/'data/series.json')['neet_total']
 def blob(self,items,**meta):return json.dumps([dict(page=1,pages=1,total=len(items),lastupdated='test-fixture',**meta),items]).encode()
 def row(self,c='JAM',v=20.01,year='2025',code='SL.UEM.NEET.ME.ZS'):return {'countryiso3code':c,'value':v,'date':year,'indicator':{'id':code}}
 def test_parse(self):self.assertEqual(A.parse(self.blob([self.row(),self.row('ATG',None)]),self.m)[0],{'JAM':20.01,'ATG':None})
 def test_duplicates(self):
  with self.assertRaises(ValueError):A.parse(self.blob([self.row(),self.row()]),self.m)
 def test_wrong_year(self):
  with self.assertRaises(ValueError):A.parse(self.blob([self.row(year='2024')]),self.m)
 def test_wrong_indicator(self):
  with self.assertRaises(ValueError):A.parse(self.blob([self.row(code='X')]),self.m)
 def test_wrong_country(self):
  with self.assertRaises(ValueError):A.parse(self.blob([self.row('USA')]),self.m)
 def test_page(self):
  b=json.loads(self.blob([self.row()]));b[0]['pages']=2
  with self.assertRaises(ValueError):A.parse(json.dumps(b).encode(),self.m)
 def test_boolean(self):
  with self.assertRaises(ValueError):A.parse(self.blob([self.row(v=True)]),self.m)
 def test_compare(self):
  self.assertEqual(A.compare(20,20.049,'percent',True),'within_display_precision')
  self.assertEqual(A.compare(20,20.06,'percent',True),'changed')
  self.assertEqual(A.compare(None,None,'percent',True),'both_missing')
  self.assertEqual(A.compare(None,0,'percent',True),'new_observation')
  self.assertEqual(A.compare(20,None,'percent',False),'absent_from_api')
 def test_mock_acquisition(self):
  from urllib.parse import urlsplit,parse_qs
  def reader(url):
   u=urlsplit(url);code=u.path.rsplit('/',1)[1];y=parse_qs(u.query)['date'][0]
   return self.blob([self.row('JAM',None,y,code)])
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'run';s=A.acquire(p,reader,0)
   self.assertEqual(s['parsed'],6);self.assertEqual(s['comparison_rows'],84);self.assertEqual(len(list((p/'raw').iterdir())),6)
 def test_api_failure_receipt(self):
  def reader(url):raise OSError('fixture')
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'run';s=A.acquire(p,reader,0);self.assertEqual(s['failed'],6);self.assertEqual(s['comparison_rows'],0)
if __name__=='__main__':unittest.main()
