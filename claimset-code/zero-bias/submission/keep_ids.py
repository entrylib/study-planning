"""Keep the numbers the claims were approved under (run on the export, before to_csv_tables.py).

Usage: python3 keep_ids.py EXPORT

The export numbers the claims of hypotheses first and the claim of the simulation's estimates (plan PL3) last. That
claim was C34 while the record had 33 claims of hypotheses, and the guarantor approved it, its figure and the sheets
that name it under that number. The hypothesis added afterwards (H56, msMAPE on symmetric actuals) was approved as
C35, and the export numbers the two the other way round. This script swaps the two claim IDs, and the IDs of their
evidence (E34 and E35) with the names of the evidence's table files, so that the claim of the estimates stays C34 and
the claim of H56 is C35. Nothing else is changed. A second run changes nothing.
"""
import json
import os
import re
import sys

path = sys.argv[1]
files = os.path.join(os.path.dirname(os.path.abspath(path)), "files")
text = open(path).read()
d = json.loads(text)
claims = {c["id"]: c for c in d["claims"]}
assert len(claims) == 35, len(claims)
hyp = {cid: (claims[cid].get("hypothesis") or {}).get("lab_event") for cid in ("C34", "C35")}
if hyp == {"C34": None, "C35": "H56"}:
    print("keep_ids: the claim of the estimates is C34 and the claim of H56 is C35 already")
    sys.exit()
assert hyp == {"C34": "H56", "C35": None}, hyp
for cid, eid in (("C34", "E34"), ("C35", "E35")):
    assert [s["evidence"] for s in claims[cid]["support"]] == [eid], (cid, claims[cid]["support"])

# an ID is swapped where it stands as an ID: not inside a longer word or number, nor after the '#' of another entry's ID
SWAP = {"C34": "C35", "C35": "C34", "E34": "E35", "E35": "E34"}
pattern = re.compile(r"(?<![\w#@])(C34|C35|E34|E35)(?!\d)")
text, n = pattern.subn(lambda m: SWAP[m.group(1)], text)
d = json.loads(text)
# the lists stay in the order of their IDs
for key in ("claims", "evidence"):
    d[key].sort(key=lambda x: int(x["id"][1:]))
json.dump(d, open(path, "w"), ensure_ascii=False, indent=2)

# the table files of the two evidence objects, named by their evidence
names = [f for f in os.listdir(files) if re.match(r"zero-bias\.E3[45]\.", f)]
for f in names:
    os.rename(os.path.join(files, f), os.path.join(files, f + ".swap"))
for f in names:
    new = re.sub(r"E3[45]", lambda m: SWAP[m.group(0)], f, count=1)
    os.rename(os.path.join(files, f + ".swap"), os.path.join(files, new))
uris = {a["uri"] for a in d["artefacts"] if a.get("uri", "").startswith("files/")}
missing = [u for u in uris if not os.path.exists(os.path.join(os.path.dirname(files), u))]
assert not missing, missing
print(f"keep_ids: {n} IDs swapped, {len(names)} table files renamed: the claim of the estimates is C34, the claim of "
      f"H56 is C35")
