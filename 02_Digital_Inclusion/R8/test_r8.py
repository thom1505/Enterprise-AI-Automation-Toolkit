import tempfile, unittest, json
from pathlib import Path
import numpy as np,pandas as pd
from run_r8 import parse_wdi, lag_panel, baseline, uncertainty, PROTOCOL, METHODS, Engine
def fixture():
 return [{'pages':1,'total':25,'sourceid':'2'},[{'indicator':{'id':PROTOCOL['indicator']},'countryiso3code':'FJI','date':str(y),'value':float(y-2000)} for y in range(2000,2025)]]
class Tests(unittest.TestCase):
 def parse(self,d):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'d.json';p.write_text(json.dumps(d));return parse_wdi(p,['FJI'])[0]
 def test_complete_grid(self):self.assertEqual(len(self.parse(fixture())),25)
 def test_bad_grid(self):
  d=fixture();d[1].pop();d[0]['total']=24
  with self.assertRaises(ValueError):self.parse(d)
 def test_duplicate(self):
  d=fixture();d[1][1]=d[1][0]
  with self.assertRaises(ValueError):self.parse(d)
 def test_bad_value(self):
  d=fixture();d[1][0]['value']=101
  with self.assertRaises(ValueError):self.parse(d)
 def test_bad_indicator(self):
  d=fixture();d[1][0]['indicator']['id']='wrong'
  with self.assertRaises(ValueError):self.parse(d)
 def test_null_not_zero(self):
  d=fixture();d[1][4]['value']=None
  o=self.parse(d);self.assertTrue(pd.isna(o.value.iloc[4]));self.assertEqual(o.value.iloc[0],0)
  p=lag_panel(o);self.assertNotIn(2004,p.target_year.tolist());self.assertNotIn(2007,p.target_year.tolist())
 def test_known_linear(self):
  te=pd.DataFrame({'lag1':[30.],'lag2':[20.],'lag3':[10.]})
  self.assertEqual(baseline(te,'local_drift')[0],40);self.assertEqual(baseline(te,'mean_change')[0],40)
  self.assertEqual(baseline(te,'damped_drift')[0],35)
 def test_saturation(self):
  te=pd.DataFrame({'lag1':[100.,0.,100.],'lag2':[90.,10.,0.],'lag3':[50.,20.,100.]})
  for m in METHODS[:7]:
   a=baseline(te,m);self.assertTrue(np.isfinite(a).all());self.assertTrue(((a>=0)&(a<=100)).all())
 def test_scope_training_cutoff(self):
  d=pd.DataFrame({'iso3':['X','Y','X'],'target_year':[2017,2018,2019]})
  tr=Engine(d).training(2019,'X')
  self.assertEqual(list(tr.iso3),['Y']);self.assertLess(tr.target_year.max(),2019)
 def test_uncertainty_constant(self):
  rows=[]
  for country in ['A','B']:
   for y in range(2016,2025):
    rows.extend([dict(design='test',iso3=country,year=y,method='fixed_ridge',absolute_error=2),dict(design='test',iso3=country,year=y,method='local_drift',absolute_error=1)])
  u=uncertainty(pd.DataFrame(rows),draws=100)
  self.assertTrue(np.allclose(u[['point','lower_95','upper_95']],1))
if __name__=='__main__':unittest.main()
