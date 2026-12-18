import copy
import csv
import json
import tempfile
import unittest
from pathlib import Path
from inclusion import load_snapshot,summarize,COUNTRIES,SNAPSHOT
from collect_wdi import parse_response,derive

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.rows=load_snapshot()
    def test_scope(self):
        self.assertEqual(set(r["iso3"] for r in self.rows),set(COUNTRIES))
        self.assertEqual(len(self.rows),14)
    def test_common_year(self):
        s=summarize(self.rows)
        self.assertEqual(s["included"],13)
        self.assertEqual([r["iso3"] for r in s["excluded"]],["SUR"])
    def test_values(self):
        s=summarize(self.rows)
        self.assertEqual((s["minimum_pct"],s["maximum_pct"],s["range_pp"],s["median_pct"]),(48,92,44,77))
        self.assertEqual(s["mean_pct"],76.231)
    def test_sensitivity(self):
        s=summarize(self.rows)
        self.assertEqual([r["below"] for r in s["targets"]],[2,7,11,13])
        self.assertTrue(all(r["below"]+r["at_or_above"]==13 for r in s["targets"]))
    def test_zero_and_equal_not_excluded(self):
        s=summarize([{"iso3":"X","year":2024,"internet_use_pct":0},{"iso3":"Y","year":2024,"internet_use_pct":80}])
        self.assertEqual(s["targets"][1]["below"],1)
    def invalid(self,transform):
        content=SNAPSHOT.read_text()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.csv"; p.write_text(transform(content))
            with self.assertRaises(ValueError): load_snapshot(p)
    def test_duplicate_geo(self): self.invalid(lambda x:x+x.splitlines()[-1]+"\n")
    def test_missing_geo(self): self.invalid(lambda x:"\n".join(x.splitlines()[:-1])+"\n")
    def test_rate_range(self): self.invalid(lambda x:x.replace("2024,73","2024,101"))
    def test_nonfinite(self): self.invalid(lambda x:x.replace("2024,73","2024,nan"))
    def test_fractional_snapshot(self): self.invalid(lambda x:x.replace("2024,73","2024,73.2"))

class ApiParserTests(unittest.TestCase):
    def data(self,indicator,value=45,year=2024):
        rec={"countryiso3code":"TTO","date":str(year),"indicator":{"id":indicator},"value":value}
        return [{"pages":1,"page":1,"total":1},[rec]]
    def test_zero_preserved(self):
        i="IT.NET.USER.ZS"; r=parse_response(self.data(i,0),i)
        self.assertEqual(len(r),70); self.assertEqual(sum(x["status"]=="observed" for x in r),1)
        self.assertEqual(next(x["value"] for x in r if x["status"]=="observed"),0)
    def test_null_separate_from_absent(self):
        i="IT.NET.USER.ZS"; r=parse_response(self.data(i,None),i)
        self.assertEqual(sum(x["status"]=="reported_null" for x in r),1)
        self.assertEqual(sum(x["status"]=="absent_row" for x in r),69)
    def test_duplicates_fail(self):
        i="IT.NET.USER.ZS"; doc=self.data(i); doc[0]["total"]=2; doc[1].append(copy.deepcopy(doc[1][0]))
        with self.assertRaises(ValueError): parse_response(doc,i)
    def test_pagination_fails(self):
        i="IT.NET.USER.ZS"; doc=self.data(i); doc[0]["pages"]=2
        with self.assertRaises(ValueError): parse_response(doc,i)
    def test_wrong_indicator_fails(self):
        with self.assertRaises(ValueError): parse_response(self.data("X"),"IT.NET.USER.ZS")
    def test_invalid_value_fails(self):
        i="IT.NET.USER.ZS"
        with self.assertRaises(ValueError): parse_response(self.data(i,110),i)
    def test_missing_gender_not_zero(self):
        f="IT.NET.USER.FE.ZS"; m="IT.NET.USER.MA.ZS"
        rows=parse_response(self.data(f,72),f)+parse_response(self.data(m,80),m)
        gaps,coverage,trends=derive(rows)
        t=next(x for x in gaps if x["iso3"]=="TTO" and x["year"]==2024)
        self.assertEqual(t["female_minus_male_pp"],-8)
        self.assertTrue(all(x["female_minus_male_pp"] is None for x in gaps if x is not t))
    def test_broadband_not_percentage(self):
        i="IT.NET.BBND.P2"; self.assertEqual(sum(r["value"]==120 for r in parse_response(self.data(i,120),i)),1)
if __name__=="__main__": unittest.main()
