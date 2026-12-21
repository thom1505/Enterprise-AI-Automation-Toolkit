import unittest,json
from decimal import Decimal
from build import derive,pct_delta,build
from fetch_wdi import parse,url
class Tests(unittest.TestCase):
 def test_zero(self): self.assertIsNone(pct_delta(Decimal(0),Decimal(3)))
 def test_variance(self): self.assertEqual(pct_delta(Decimal(100),Decimal(110)),10)
 def test_data(self):
  data,s=build()
  self.assertEqual(s['jurisdictions'],35)
  self.assertEqual(s['fiscal_jurisdictions'],4)
  self.assertEqual(s['macro_indicators'],5)
  tto=next(x for x in data['derived'] if x['country']=='TTO')
  self.assertAlmostEqual(tto['value'],-3.865)
  self.assertFalse(any(x['country']=='BRB' and x['metric']=='Revenue less expenditure' for x in data['derived']))
 def test_api_parser(self):
  # Synthetic fixture purely for testing parser behaviour, not published as data.
  payload=[{'pages':1,'lastupdated':'test'},[{'countryiso3code':'TTO','date':'2024','indicator':{'id':'NY.GDP.MKTP.KD.ZG'},'value':None}]]
  _,r=parse(json.dumps(payload),['TTO'],'NY.GDP.MKTP.KD.ZG',2024,2024)
  self.assertEqual(r[0]['status'],'missing');self.assertIsNone(r[0]['value'])
  self.assertRaises(ValueError,parse,json.dumps(payload),['JAM'],'NY.GDP.MKTP.KD.ZG',2024,2024)
 def test_no_bad_url(self):self.assertRaises(ValueError,url,['TTO'],'bad',2024,2024)
if __name__=='__main__':unittest.main()
