"""Bridgewell R11: offline, hash-bound forecast issue and vintage scoring.
Integrity checks do not authenticate provider statements or externally timestamp a run.
Python 3.11+, standard library. No I/O with remote providers or clients.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ENGINE = "bridgewell-r11.0"
METHODS = ("persistence", "local_drift", "mean_change")
INDICATOR = "IT.NET.USER.ZS"
MANIFEST_FILES = {"protocol.json", "history.json", "history.raw", "predictions.json", "eligibility.json"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data: bytes):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def unique_pairs(pairs):
    output = {}
    for key, value in pairs:
        require(key not in output, f"duplicate JSON key: {key}")
        output[key] = value
    return output


def parse(data):
    def reject(value):
        raise ValueError(f"nonfinite JSON value: {value}")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_pairs, parse_constant=reject)


def exact(obj, fields, name):
    require(isinstance(obj, dict) and set(obj) == set(fields.split()), f"unexpected or missing fields: {name}")


def utc(value):
    require(isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value),
            "timestamps must be UTC YYYY-MM-DDTHH:MM:SSZ")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def start(year):
    return datetime(year, 1, 1, tzinfo=timezone.utc)


def integer(x, low, high, name):
    require(type(x) is int and low <= x <= high, f"invalid {name}")
    return x


def number(x, name):
    require(type(x) in (float, int) and math.isfinite(x) and 0 <= x <= 100, f"invalid {name}")
    return float(x)


def token(x, name):
    require(isinstance(x, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", x), f"invalid {name}")
    return x


def digest(x, name):
    require(isinstance(x, str) and re.fullmatch(r"[0-9a-f]{64}", x), f"invalid {name}")
    return x


def https_url(x, label):
    require(isinstance(x, str) and len(x) <= 2048, f"invalid {label}")
    u = urlparse(x)
    require(u.scheme == "https" and u.hostname and not u.username and not u.password, f"invalid {label}")


def protocol(data):
    p = parse(data)
    exact(p, "study_id mode indicator source_id target_year issue_at evaluation_cutoff_at countries max_observation_horizon min_coverage methods primary_loss", "protocol")
    token(p["study_id"], "study_id")
    require(p["mode"] in ("synthetic", "real_candidate"), "mode must be synthetic or real_candidate")
    require(p["indicator"] == INDICATOR, "unsupported indicator")
    token(p["source_id"], "source_id")
    target = integer(p["target_year"], 1903, 9998, "target year")
    issue, cutoff = utc(p["issue_at"]), utc(p["evaluation_cutoff_at"])
    require(start(target-1) <= issue < start(target), "issue must occur in calendar year preceding target")
    require(cutoff >= start(target+1), "evaluation cutoff must follow target year")
    countries = p["countries"]
    require(isinstance(countries, list) and 1 <= len(countries) <= 250, "invalid country list")
    pattern = r"SYN-[A-Z0-9]{1,12}" if p["mode"] == "synthetic" else r"[A-Z]{3}"
    require(all(isinstance(c, str) and re.fullmatch(pattern,c) for c in countries), "country IDs do not match study mode")
    require(countries == sorted(set(countries)), "countries must be unique and sorted")
    integer(p["max_observation_horizon"], 2, 8, "maximum observation horizon")
    min_cov = p["min_coverage"]
    require(type(min_cov) in (int,float) and math.isfinite(min_cov) and 0 < min_cov <= 1, "invalid coverage floor")
    require(p["methods"] == list(METHODS), "fixed method inventory or order differs")
    require(p["primary_loss"] == "MAE_pp", "primary loss must be MAE_pp")
    return p


def source_metadata(s, p, raw, name):
    require(s["mode"] == p["mode"] and s["indicator"] == p["indicator"] and s["source_id"] == p["source_id"], f"{name} source/mode/indicator mismatch")
    digest(s["raw_sha256"], f"{name} raw digest")
    require(sha(raw) == s["raw_sha256"] and bool(raw), f"{name} raw digest mismatch")
    if p["mode"] == "synthetic":
        require(s["source_url"] == "urn:bridgewell:synthetic", f"{name} synthetic source mismatch")
    else:
        https_url(s["source_url"], f"{name} source URL")
    return utc(s["retrieved_at"])


def history(data, raw, p):
    h = parse(data)
    exact(h, "mode indicator source_id source_url retrieved_at raw_sha256 observations", "history")
    retrieved = source_metadata(h, p, raw, "history")
    issue = utc(p["issue_at"])
    require(retrieved <= issue, "history snapshot retrieved after forecast issue")
    require(isinstance(h["observations"], list), "history observations must be an array")
    rows = {}
    for row in h["observations"]:
        exact(row, "country year value available_at", "historical observation")
        country = row["country"]
        require(country in p["countries"], "unregistered history country")
        y = integer(row["year"], 1900, p["target_year"]-1, "history year")
        a = utc(row["available_at"])
        require(start(y+1) <= a <= retrieved, "history availability after retrieval or before annual period end")
        key = (country,y)
        require(key not in rows, "duplicate history country/year")
        rows[key] = None if row["value"] is None else number(row["value"], "historical internet-use rate")
    return rows


def clip(x):
    return min(100.0, max(0.0, x))


def forecast(p, rows):
    """All methods use the same latest three consecutive *available* annual values."""
    predictions, eligibility = [], []
    target = p["target_year"]
    for country in p["countries"]:
        observed = sorted(y for (c,y),v in rows.items() if c == country and v is not None)
        latest = observed[-1] if observed else None
        horizon = target-latest if latest is not None else None
        lags = [rows.get((country,latest-j)) for j in (2,1,0)] if latest is not None else []
        reason = ("no_observation" if latest is None else "stale_observation" if horizon>p["max_observation_horizon"]
                  else "missing_consecutive_lag" if None in lags else "eligible")
        eligible = reason == "eligible"
        eligibility.append({"country":country,"target_year":target,"eligible":eligible,"reason":reason,
                            "last_observed_year":latest,"observation_horizon":horizon})
        if eligible:
            x0,x1,x2 = lags
            values = (x2, clip(x2+horizon*(x2-x1)), clip(x2+horizon*(x2-x0)/2))
            for method,value in zip(METHODS,values):
                predictions.append({"country":country,"target_year":target,"method":method,"prediction_pp":value,
                                    "last_observed_year":latest,"observation_horizon":horizon})
    return predictions, eligibility


def engine_hash():
    return sha(Path(__file__).read_bytes())


def build_freeze(protocol_data, history_data, raw):
    p = protocol(protocol_data)
    rows = history(history_data, raw, p)
    pred, eligibility = forecast(p, rows)
    files = {"protocol.json":protocol_data,"history.json":history_data,"history.raw":raw,
             "predictions.json":canonical(pred),"eligibility.json":canonical(eligibility)}
    manifest = {"engine":ENGINE,"engine_sha256":engine_hash(),"study_id":p["study_id"],"mode":p["mode"],
                "issue_at":p["issue_at"],"files":{k:{"sha256":sha(v),"bytes":len(v)} for k,v in sorted(files.items())}}
    files["manifest.json"] = canonical(manifest)
    return files


def write_new(out: Path, files):
    """Never replace a previous run. Directory exists only after validations succeed."""
    out.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        with (out/name).open("xb") as f:
            f.write(data)


def verify_freeze(directory: Path, expected_hash):
    digest(expected_hash, "expected manifest anchor")
    require(directory.is_dir() and not directory.is_symlink(), "invalid freeze directory")
    require({p.name for p in directory.iterdir()} == MANIFEST_FILES | {"manifest.json"}, "unexpected freeze inventory")
    require(all(p.is_file() and not p.is_symlink() for p in directory.iterdir()), "invalid entry in freeze")
    files = {p.name:p.read_bytes() for p in directory.iterdir()}
    require(sha(files["manifest.json"]) == expected_hash, "expected manifest anchor mismatch")
    original = build_freeze(files["protocol.json"],files["history.json"],files["history.raw"])
    require(files == original, "freeze differs from reproducible forecast or manifest")
    return protocol(files["protocol.json"]),parse(files["predictions.json"]),parse(files["eligibility.json"])


def outcomes(data, raw, p, anchor_at):
    o = parse(data)
    exact(o, "mode indicator source_id source_url retrieved_at raw_sha256 observations", "outcomes")
    retrieved = source_metadata(o,p,raw,"outcome")
    target = p["target_year"]
    require(start(target+1) <= retrieved <= utc(p["evaluation_cutoff_at"]), "outcome retrieval outside locked evaluation window")
    require(isinstance(o["observations"],list), "outcome observations must be an array")
    by_country = {}
    seen = set()
    for row in o["observations"]:
        exact(row, "country year value released_at vintage", "outcome observation")
        country = row["country"]
        require(country in p["countries"] and type(row["year"]) is int and row["year"] == target, "outcome outside locked target panel")
        release = utc(row["released_at"])
        require(start(target+1) <= release <= retrieved and release > anchor_at, "outcome release outside declared temporal window")
        require(row["vintage"] in ("first","revision"), "unknown outcome vintage")
        key = (country,release)
        require(key not in seen, "duplicate country/outcome release date")
        seen.add(key)
        by_country.setdefault(country,[]).append((release,row["vintage"],number(row["value"],"outcome rate")))
    result = {}
    for country, rr in by_country.items():
        rr.sort()
        require(rr[0][1] == "first" and all(r[1]=="revision" for r in rr[1:]), "first release missing, duplicate or out of order")
        result[country] = {"first":rr[0][2],"latest":rr[-1][2],"revisions":len(rr)-1}
    return result


def metric(errors):
    if not errors:
        return {"n":0,"mae_pp":None,"rmse_pp":None,"bias_pp":None,"max_abs_pp":None}
    return {"n":len(errors),"mae_pp":statistics.fmean(abs(e) for e in errors),
            "rmse_pp":math.sqrt(statistics.fmean(e*e for e in errors)),"bias_pp":statistics.fmean(errors),
            "max_abs_pp":max(abs(e) for e in errors)}


def evaluate(directory, expected_hash, anchor_ref, anchor_published_at, outcome_data, raw):
    p, predictions, eligibility = verify_freeze(directory,expected_hash)
    at = utc(anchor_published_at)
    require(utc(p["issue_at"]) <= at < start(p["target_year"]), "declared anchor must follow issue and precede evaluation year")
    if p["mode"] == "synthetic":
        require(anchor_ref == "synthetic-demo-not-registered", "invalid synthetic anchor label")
    else:
        https_url(anchor_ref,"declared external anchor reference")
    results = outcomes(outcome_data,raw,p,at)
    eligible = {row["country"] for row in eligibility if row["eligible"]}
    matched = eligible & set(results)
    scheduled = len(p["countries"])
    scores, detail = {}, []
    for vintage in ("first","latest"):
        scores[vintage] = {}
        for method in METHODS:
            ee=[]
            for row in predictions:
                if row["method"] == method and row["country"] in matched:
                    c=row["country"]; actual=results[c][vintage]
                    error=row["prediction_pp"]-actual
                    ee.append(error)
                    detail.append({**row,"vintage":vintage,"actual_pp":actual,"error_pp":error})
            scores[vintage][method] = metric(ee)
    coverage = []
    for row in eligibility:
        c=row["country"]
        coverage.append({**row,"outcome_available":c in results,"scored":c in matched,
                         "revisions":results[c]["revisions"] if c in results else 0,
                         "score_status":"scored" if c in matched else "forecast_ineligible" if c not in eligible else "outcome_unavailable"})
    report = {"engine":ENGINE,"study_id":p["study_id"],"mode":p["mode"],"indicator":p["indicator"],
              "status":"SYNTHETIC_WORKFLOW_DEMONSTRATION" if p["mode"]=="synthetic" else "UNVERIFIED_PROSPECTIVE_CANDIDATE",
              "independent_human_review":False,"external_anchor_verified":False,"source_provenance_verified":False,
              "declared_anchor":{"reference":anchor_ref,"published_at":anchor_published_at,"manifest_sha256":expected_hash},
              "outcome_snapshot_sha256":sha(outcome_data),"outcome_raw_sha256":sha(raw),
              "target_year":p["target_year"],"issue_at":p["issue_at"],"evaluation_cutoff_at":p["evaluation_cutoff_at"],
              "scheduled":scheduled,"eligible_forecast":len(eligible),"matched_scored":len(matched),
              "forecast_coverage":len(eligible)/scheduled,"scoring_coverage":len(matched)/scheduled,
              "coverage_floor":p["min_coverage"],"coverage_gate":"PASS" if len(matched)/scheduled>=p["min_coverage"] else "INSUFFICIENT",
              "scored_country_revisions":sum(results[c]["revisions"]>0 for c in matched),
              "paired_revision_mean_abs_change_pp":statistics.fmean(abs(results[c]["latest"]-results[c]["first"]) for c in sorted(matched)) if matched else None,
              "earliest_available_observation_horizon":min((r["observation_horizon"] for r in eligibility if r["eligible"]),default=None),
              "largest_available_observation_horizon":max((r["observation_horizon"] for r in eligibility if r["eligible"]),default=None),
              "scores":scores,
              "limitations":"Anchor timestamp/reference and observation availability/release labels are supplied, not independently authenticated; normalized rows are not independently reconciled to provider raw bytes. No client outcomes, no independent-source validation, no significance test. Latest means latest declared available revision as of cutoff (first if no revision)."}
    return report,detail,coverage


def build_score(directory, expected_hash, anchor_ref, anchor_published_at, outcome_data, raw):
    report,detail,coverage=evaluate(directory,expected_hash,anchor_ref,anchor_published_at,outcome_data,raw)
    files={"summary.json":canonical(report),"scored_records.json":canonical(detail),"coverage.json":canonical(coverage),
           "outcomes.json":outcome_data,"outcomes.raw":raw}
    files["score_manifest.json"]=canonical({"engine":ENGINE,"freeze_manifest_sha256":expected_hash,
        "files":{k:{"sha256":sha(v),"bytes":len(v)} for k,v in sorted(files.items())}})
    return files,report


def verify_score(directory, score_dir, expected_hash):
    require(score_dir.is_dir() and not score_dir.is_symlink(), "invalid score directory")
    expected={"summary.json","scored_records.json","coverage.json","outcomes.json","outcomes.raw","score_manifest.json"}
    require({p.name for p in score_dir.iterdir()}==expected, "unexpected score inventory")
    require(all(p.is_file() and not p.is_symlink() for p in score_dir.iterdir()), "invalid entry in score")
    contents={p.name:p.read_bytes() for p in score_dir.iterdir()}
    saved=parse(contents["summary.json"])
    anchor=saved["declared_anchor"]
    rebuilt,report=build_score(directory,expected_hash,anchor["reference"],anchor["published_at"],
                               contents["outcomes.json"],contents["outcomes.raw"])
    require(contents==rebuilt, "score differs from reproducible computation or manifest")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    a=sub.add_parser("freeze")
    for field in ("protocol","history","history-raw","out"):
        a.add_argument("--"+field,type=Path,required=True)
    b=sub.add_parser("score")
    for field in ("freeze","outcomes","outcome-raw","out"):
        b.add_argument("--"+field,type=Path,required=True)
    for field in ("expected-sha256","anchor-ref","anchor-published-at"):
        b.add_argument("--"+field,required=True)
    c=sub.add_parser("verify")
    c.add_argument("--freeze",type=Path,required=True)
    c.add_argument("--score",type=Path,required=True)
    c.add_argument("--expected-sha256",required=True)
    args=parser.parse_args()
    if args.command=="freeze":
        files=build_freeze(args.protocol.read_bytes(),args.history.read_bytes(),args.history_raw.read_bytes())
        write_new(args.out,files)
        print(json.dumps({"status":"FREEZE_CREATED_UNVERIFIED","manifest_sha256":sha(files["manifest.json"]),
                          "out":str(args.out),"forecast_records":len(parse(files["predictions.json"]))}))
    elif args.command=="score":
        files,report=build_score(args.freeze,args.expected_sha256,args.anchor_ref,args.anchor_published_at,
                                 args.outcomes.read_bytes(),args.outcome_raw.read_bytes())
        write_new(args.out,files)
        print(json.dumps(report,indent=2))
    else:
        report=verify_score(args.freeze,args.score,args.expected_sha256)
        print(json.dumps({"status":"SCORE_REPLAY_BYTE_PARITY_PASS","study_status":report["status"],
                          "scoring_coverage":report["scoring_coverage"]},indent=2))

if __name__=="__main__":
    main()
