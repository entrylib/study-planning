"""Move the interval-carrying results of E25-E28 and E34 into tables held in CSV files (spec §3.4).

Each evidence object's results become one table: rows (measure,) setting, n, delta; for each variable three columns,
its value and the two bounds of its 95% interval (`bound` condition). E25-E28 keep only their claim's measure, and drop
inline tables of other measures. Values are rounded to four significant digits; files/zero-bias.results.csv keeps full
precision. Claims' support then cites the evidence's tables instead of 46,760 result IDs.
"""
import csv
import hashlib
import json
import os
import sys

sys.path.insert(0, "/home/user/study-planning/claimset-code/zero-bias/simulation")
from common import get_settings  # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
FILES = os.path.join(os.path.dirname(OUT), "files")
d = json.load(open(SRC))

SETTINGS = [s.name for s in get_settings("simulation")]
MEASURES = ["RMSE", "MAE", "MAPE", "sMAPE", "msMAPE (nu = 0.1)", "msMAPE (nu = 0.5)", "msMAPE (nu = 1)"]
VARS = ["share at the lower end", "share inside", "share at the upper end",
        "mean relative bias against the mean of the draw", "mean relative bias against the setting mean",
        "RMSE ratio to the mean of the draw", "share of draws where msMAPE selects what sMAPE selects"]
PLAN = {"E25": ("C25", ["MAE"]), "E26": ("C26", ["MAPE"]), "E27": ("C27", ["sMAPE"]),
        "E28": ("C28", ["msMAPE (nu = 0.1)", "msMAPE (nu = 0.5)", "msMAPE (nu = 1)"]), "E34": ("C34", None)}
BOUNDS = [(None, ""), ("lower", ", 95% interval lower"), ("upper", ", 95% interval upper")]


def r4(x):
    return None if x is None else (x if isinstance(x, (bool, str)) else float(f"{x:.4g}"))


def next_id(prefix, ids):
    return f"{prefix}{max(int(i[len(prefix):]) for i in ids if i[len(prefix):].isdigit()) + 1}"


arts = d["artefacts"]
claims = {c["id"]: c for c in d["claims"]}
report = []
for e in d["evidence"]:
    if e["id"] not in PLAN:
        continue
    cid, keep = PLAN[e["id"]]
    res = e.get("results", [])
    assert all("interval" in r for r in res), e["id"]
    if keep:
        res = [r for r in res if r["conditions"]["measure"] in keep]
        e["tables"] = [t for t in e["tables"]
                       if (t.get("conditions") or {}).get("measure") in (None, *keep)]
    measures = [m for m in MEASURES if any(r["conditions"]["measure"] == m for r in res)]
    variables = [v for v in VARS if any(r["variable"] == v for r in res)]
    label_keys = (["measure"] if len(measures) > 1 else []) + ["setting", "n", "delta"]
    cells = {}
    for r in res:
        c = r["conditions"]
        key = tuple(c[k] for k in label_keys)
        cells[key, r["variable"]] = r
    keys = sorted({k for k, _ in cells},
                  key=lambda k: tuple((MEASURES.index(x) if lk == "measure" else SETTINGS.index(x) if lk == "setting"
                                       else x) for lk, x in zip(label_keys, k)))
    tid = next_id("T", [t["id"] for t in e["tables"]] + ["T0"])
    columns, names, art_cols = [], [], [{"name": k, "dimension": k} for k in label_keys]
    for v in variables:
        for b, suffix in BOUNDS:
            columns.append(v if b is None else {"variable": v, "conditions": {"bound": f"95% interval, {b}"}})
            names.append(v + suffix)
            art_cols.append({"name": v + suffix, "variable": v})
    os.makedirs(FILES, exist_ok=True)
    rel = f"files/zero-bias.{e['id']}.{tid}.csv"
    path = os.path.join(os.path.dirname(OUT), rel)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(label_keys + names)
        for k in keys:
            row = list(k)
            for v in variables:
                r = cells.get((k, v))
                if r is None:
                    row += ["", "", ""]
                else:
                    iv = r["interval"]
                    row += ["" if r4(x) is None else r4(x) for x in (r["value"], iv.get("lower"), iv.get("upper"))]
            w.writerow(row)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    aid = next_id("A", [a["id"] for a in arts])
    scope = ", ".join(measures)
    desc = (f"Shares of draws at each position, mean relative biases and RMSE ratio, each with its 95% interval, "
            f"by {'measure, ' if len(measures) > 1 else ''}setting, n and delta"
            f"{'' if len(measures) > 1 else f'; measure: {scope}'} (lab run {', '.join(e['lab_runs'])})")
    arts.append({"id": aid, "kind": "data", "uri": rel, "version": f"sha256:{digest}",
                 "availability": {"level": "public"},
                 "description": f"The {len(keys)} rows of table {e['id']}.{tid}: {desc}. Values to four significant "
                                f"digits; full precision in files/zero-bias.results.csv.",
                 "columns": art_cols})
    table = {"id": tid, "description": desc, "row_labels": label_keys, "columns": columns,
             "artefact": "A4", "rows_file": aid, "n_rows": len(keys)}
    if len(measures) == 1:
        table["conditions"] = {"measure": measures[0]}
    e["tables"].append(table)
    e.pop("results", None)
    sup = claims[cid]["support"]
    for s in sup:
        if s.get("evidence") == e["id"]:
            s["results"] = [f"{e['id']}.{t['id']}" for t in e["tables"]]
    report.append((e["id"], cid, tid, aid, len(keys), len(columns), len(res), os.path.getsize(path)))

json.dump(d, open(OUT, "w"), ensure_ascii=False, indent=1)
for r in report:
    print("%s %s: table %s (%s), %d rows x %d columns from %d results, %d bytes" % r)
print("draft:", os.path.getsize(OUT), "bytes")
