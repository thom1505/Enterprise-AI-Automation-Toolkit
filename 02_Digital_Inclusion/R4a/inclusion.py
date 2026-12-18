"""R4a frozen public-table snapshot analytics; Python standard library only."""
import argparse
import csv
import hashlib
import json
import math
import statistics
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
SNAPSHOT = ROOT / "data/internet_use_snapshot.csv"
SOURCE = "https://data.worldbank.org/indicator/IT.NET.USER.ZS?locations=ZJ"
COUNTRIES = {
    "ATG":"Antigua and Barbuda","BHS":"Bahamas","BRB":"Barbados","BLZ":"Belize",
    "DMA":"Dominica","GRD":"Grenada","GUY":"Guyana","HTI":"Haiti","JAM":"Jamaica",
    "KNA":"Saint Kitts and Nevis","LCA":"Saint Lucia","VCT":"Saint Vincent and the Grenadines",
    "SUR":"Suriname","TTO":"Trinidad and Tobago",
}
YEAR = 2024
TARGETS = (70, 80, 90, 95)
def load_snapshot(path=SNAPSHOT):
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["iso3","country","year","internet_use_pct"]:
            raise ValueError("Unexpected snapshot columns")
        for row in reader:
            if None in row:
                raise ValueError("Extra fields in snapshot")
            code = row["iso3"]
            year, value = int(row["year"]), float(row["internet_use_pct"])
            if code not in COUNTRIES or row["country"] != COUNTRIES[code]:
                raise ValueError(f"Unexpected country: {row}")
            if not 1990 <= year <= YEAR or not math.isfinite(value) or not 0 <= value <= 100:
                raise ValueError(f"Invalid year/value: {row}")
            if not value.is_integer():
                raise ValueError("Snapshot records rounded whole percent only")
            rows.append({"iso3":code,"country":row["country"],"year":year,"internet_use_pct":int(value)})
    if len(rows) != len(COUNTRIES) or {r["iso3"] for r in rows} != set(COUNTRIES):
        raise ValueError("Duplicate or missing geography")
    return rows

def summarize(rows, year=YEAR):
    observed = [r for r in rows if r["year"] == year]
    excluded = [r for r in rows if r["year"] != year]
    values = [r["internet_use_pct"] for r in observed]
    if not values:
        raise ValueError("No common-year observations")
    target_results = []
    for t in TARGETS:
        target_results.append(dict(target_pct=t, below=sum(v<t for v in values),
            at_or_above=sum(v>=t for v in values),
            mean_shortfall_pp=round(statistics.mean(max(0,t-v) for v in values),3)))
    return dict(phase="R4a", year=year, cohort_size=len(rows), included=len(values),
        coverage_pct=round(100*len(values)/len(rows),3), excluded=excluded,
        mean_pct=round(statistics.mean(values),3), median_pct=statistics.median(values),
        minimum_pct=min(values), maximum_pct=max(values), range_pp=max(values)-min(values),
        targets=target_results, weighting="unweighted country-level descriptive summary",
        data_precision="whole percentage points as displayed; no uncertainty bounds",
        limitations=["Not population-weighted","No subgroup or UMC multidimensional measurements",
          "No causal inference or policy effectiveness claims","No missing value imputation",
          "Selected geography excludes Montserrat and associate members"])

def generate_report(summary, rows):
    s=summary
    lines=["# R4a | Digital inclusion: common-year internet-use baseline", "",
      "Independent Bridgewell research. Rounded WDI display observations; underlying provider ITU. Source/access and scope: data/SOURCES.md.","",
      f"Common year: **{s['year']}**. Observed countries: **{s['included']}/{s['cohort_size']}** ({s['coverage_pct']:.1f}%).",
      f"Unweighted country mean: **{s['mean_pct']:.1f}%**; median **{s['median_pct']:.1f}%**; range **{s['minimum_pct']}–{s['maximum_pct']}%** ({s['range_pp']} percentage points).","",
      "| Country | Observation year | Internet use (%) | Included in 2024 |","|---|---:|---:|---|"]
    for r in sorted(rows,key=lambda x:(-x["internet_use_pct"],x["country"])):
        lines.append(f"| {r['country']} | {r['year']} | {r['internet_use_pct']} | {'Yes' if r['year']==s['year'] else 'No'} |")
    lines += ["","## Scenario sensitivity (illustrative planning thresholds, not official ITU targets)",
              "| Target (%) | Below target | At/above target | Mean positive shortfall (pp) |","|---:|---:|---:|---:|"]
    for r in s["targets"]:
        lines.append(f"| {r['target_pct']} | {r['below']} | {r['at_or_above']} | {r['mean_shortfall_pp']:.1f} |")
    lines += ["","Shortfall is max(0, target − observed rate); average over included countries. Count uses strict inequality; a value equal to the target meets it.",
      "Suriname's latest displayed 2023 value is recorded but not compared with 2024 estimates. No mixed-year mean.",
      "## Interpretation","The large between-country range motivates locally validated needs assessments. Internet usage alone cannot identify barriers, priority communities, affordability, accessibility or policy impact. Even a high national rate may mask exclusion. No population-level estimate is inferred.",
      "## Next empirical stage","Acquire full-precision annual WDI records, retain raw responses, check coverage, validate gender-paired observations and obtain age, disability, geography, skills and affordability microdata or official disaggregations with authorization. No subgroup rates are currently inferred.",
      "## Limitations"] + ["- "+x for x in s["limitations"]]
    return "\n".join(lines)+"\n"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True, help="New directory; no overwrites")
    a=p.parse_args()
    rows=load_snapshot(); summary=summarize(rows)
    summary["snapshot_sha256_normalized_lf"]=hashlib.sha256(SNAPSHOT.read_text(encoding="utf-8-sig").encode("utf-8")).hexdigest()
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    (a.output/"REPORT.md").write_text(generate_report(summary,rows),encoding="utf-8")
    print(generate_report(summary,rows))
if __name__=="__main__":
    main()
