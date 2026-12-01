#!/usr/bin/env python3
"""Check the packaged counterexamples against the grader's honest contract.

This is a regression of mechanical decisions AND explicit review coverage,
not an automatic semantic accuracy test. Expected issues are editorial annotations
associated with each fixture; passing this harness never clears them.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from run_evals import grade

HERE = Path(__file__).resolve().parent

def run():
    ev = {c["id"]: c for c in json.loads((HERE / "evals.json").read_text(encoding="utf-8"))["evals"]}
    folder = HERE / "regression_fixtures"
    fixtures = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    rows = []
    for item in fixtures:
        raw = (folder / item["file"]).read_bytes()
        intact = hashlib.sha256(raw).hexdigest() == item["sha256"] and len(raw) == item["bytes"]
        c = ev[item["case"]]
        exp = grade(c, (HERE / c["input"]).read_text(encoding="utf-8"), raw.decode("utf-8"))
        mech = [e for e in exp if e["passed"] is not None]
        open_keys = {e["check"] for e in exp if e["passed"] is None}
        missing = sorted(set(item["required_open_reviews"]) - open_keys)
        failures = [e for e in mech if not e["passed"]]
        failed_keys = {e["check"] for e in failures}
        # Named expectations per fixture: a defect that a check can decide must fail that
        # check; a valid variation must not fail the checks its target property concerns.
        must_fail = sorted(set(item.get("mechanical_must_fail", [])) - failed_keys)
        must_not_fail = sorted(set(item.get("mechanical_must_not_fail", [])) & failed_keys)
        contract_ok = (intact and not missing and not must_fail and not must_not_fail
                       and not (item.get("mechanical_failure_forbidden") and not item.get("mechanical_must_fail")
                                and not item.get("mechanical_must_not_fail") and failures))
        row = {"name": item["name"], "group": item["group"], "hash_unchanged": intact,
               "mechanical_passed": sum(e["passed"] for e in mech), "mechanical_total": len(mech),
               "mechanical_failures": failures, "required_reviews_missing": missing,
               "expected_failures_missing": must_fail, "forbidden_failures_present": must_not_fail,
               "mechanically_decidable": item.get("mechanically_decidable"),
               "semantic_review_required": True, "contract_passed": contract_ok,
               "interpretation": "review-routing/mechanical regression only; not a semantic verdict"}
        rows.append(row)
        state = "rejected mechanically" if failed_keys else "review only"
        print(f"{'PASS' if contract_ok else 'FAIL'} {item['name']}: {row['mechanical_passed']}/{len(mech)} mechanical, "
              f"{state}; required semantic reviews OPEN")
        if must_fail:
            print(f"     expected mechanical failure missing: {must_fail}")
        if must_not_fail:
            print(f"     forbidden mechanical failure present: {must_not_fail}")
    decidable = [r for r in rows if r["mechanically_decidable"]]
    print(f"\n{sum(1 for r in decidable if not r['expected_failures_missing'])}/{len(decidable)} "
          f"mechanically decidable defects were rejected by a named check; "
          f"{sum(1 for r in rows if r['mechanically_decidable'] is False)} known defects stay review-only by design.")
    return {"fixture_groups": {g: sum(i["group"] == g for i in fixtures) for g in ("original_11", "followup_6")},
            "semantic_review_required": True, "results": rows,
            "contract_passed": sum(r["contract_passed"] for r in rows), "contract_total": len(rows)}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--report", type=Path)
    args = ap.parse_args()
    result = run()
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n{result['contract_passed']}/{result['contract_total']} regression contracts met; semantic issues remain for independent review.")
    sys.exit(0 if result["contract_passed"] == result["contract_total"] else 1)
