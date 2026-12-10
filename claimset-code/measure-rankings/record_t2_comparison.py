"""Record, as results, the comparison of the published MAPE minimisers with the small-spread formula that
`check_mape_analytic.py` printed in its fourth check (run RN7, `check_mape_analytic.json`, key `published`).

Usage: python record_t2_comparison.py <check_mape_analytic.json> <out_dir>
Writes <out_dir>/results.json (one result per row and variable) and <out_dir>/t2_comparison.csv."""
import csv
import json
import os
import sys

VARS = {
    "published": "published MAPE minimiser",
    "quadrature": "MAPE target by quadrature",
    "predicted": "small-spread prediction mu (1 - K c^2)",
    "published_minus_predicted": "published minimiser minus the prediction",
    "published_level": "quantile level of the published minimiser",
    "predicted_level": "quantile level of the prediction",
}


def main(src, out):
    rows = json.load(open(src))["published"]
    results = []
    for r in rows:
        cond = {"table row of the published entry": r["source"], "shape": r["shape"], "sd": r["sd"], "c": r["c"]}
        for k, name in VARS.items():
            v = r.get(k)
            if isinstance(v, (int, float)):
                results.append({"variable": name, "value": v, "conditions": dict(cond)})
    os.makedirs(out, exist_ok=True)
    json.dump(results, open(os.path.join(out, "results.json"), "w"), indent=1)
    with open(os.path.join(out, "t2_comparison.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source", "shape", "sd", "c"] + list(VARS))
        for r in rows:
            w.writerow([r["source"], r["shape"], r["sd"], r["c"]] + [r.get(k, "") for k in VARS])
    print(f"{len(rows)} rows, {len(results)} results")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
