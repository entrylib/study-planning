"""Fix the exported zero-bias draft so that it validates (run after to_csv_tables.py).

Usage: python3 fix_draft.py DRAFT LAB_JSONL

1. Term markers that name lab terms (TM#) left untranslated by the export are mapped, by the
   term's name, to the claimset's definition (D#) or to its cited definition.
2. A setup names only the claimset's own definitions (spec 0.50 §3.4, rule 61): cited
   definitions of entrylib:2026.000013 are taken out of `lens`, and a lens left empty names
   what the runs record.
3. Evidence from the figures run (RN26 alone) gets a setup.
4. The statements of not_claimed entries are shortened to at most 200 characters.
The draft is rewritten in place.
"""
import json
import re
import sys

draft_path, lab_path = sys.argv[1], sys.argv[2]
d = json.load(open(draft_path))

# 1. term markers
tm_name = {}
for line in open(lab_path):
    e = json.loads(line)
    if e.get("type") == "term":
        tm_name[e["id"]] = e["body"]["term"]
by_term = {x["term"]: x["id"] for x in d["definitions"]}
for c in d.get("cited_definitions", []):
    by_term.setdefault(c["term"], c["target"].removeprefix("entrylib:"))


def fix_markers(text):
    def sub(m):
        tm, label = m.group(1), m.group(2)
        return f"[[{by_term[tm_name[tm]]}:{label}]]"
    return re.sub(r"\[\[(TM\d+):([^\]]*)\]\]", sub, text)


def walk(o):
    if isinstance(o, dict):
        return {k: walk(v) for k, v in o.items()}
    if isinstance(o, list):
        return [walk(v) for v in o]
    if isinstance(o, str) and "[[TM" in o:
        return fix_markers(o)
    return o


d = walk(d)

# 2. and 3. setups
for e in d["evidence"]:
    s = e.get("setup")
    if s is None:
        # q1_figures.py: the constrained target of each measure, computed on distributions
        e["setup"] = {"studied": ["D6", "D9"], "lens": ["D7"]}
        continue
    lens = [x for x in s.get("lens", []) if not x.startswith("entrylib:")]
    if not lens:
        if "under plan PL5" in e["description"]:
            lens = ["D17", "D4"]  # part_b.py: the constrained target of each draw, its relative bias
        else:
            lens = ["D12", "D4", "D17", "D18"]  # part_a.py: selected forecast against the setting value
    s["lens"] = lens

# 4. not_claimed statements
short = {
    "H46": "On every draw the constrained target lies in the admissible interval, at the end Result 1.6 "
           "names, and costs at most $(\\delta\\bar y)^2$ in mean squared error over $\\bar y$.",
    "H47": "On every draw the penalised forms select what Results 1.2 to 1.5 say, and the absolute "
           "relative bias never increases with the weight.",
    "H50": "On every draw msMAPE behaves as Result 2.7 says: as sMAPE with no actual below $\\nu$, within "
           "the share of actuals below $\\nu$ of it, and meeting the weighted-quantile condition.",
}
for n in d["study"]["exploration"]["not_claimed"]:
    if n["lab_event"] in short:
        n["statement"] = short[n["lab_event"]]
    assert len(n["statement"]) <= 200, (n["lab_event"], len(n["statement"]))

# 5. what the guarantor decided (2026-12-16): Ivan Svetunkov is guarantor and supervisor,
# no other contributors, licence CC-BY-4.0, no funding; competing interests: the guarantor runs EntryLib.
humans = [p for p in d["contributors"] if p["type"] == "human"]
assert [p["orcid"] for p in humans] == ["0000-0001-7826-0281"], humans
humans[0]["positions"] = ["guarantor", "supervisor"]
d["study"]["licence"] = "CC-BY-4.0"
d["study"]["title"] = "What error measures reward among forecasts that pass a bias check"  # chosen 2026-12-16
d["study"].setdefault("declarations", {})["funding"] = []
d["study"]["declarations"]["competing_interests"] = (
    "Ivan Svetunkov, the guarantor, runs EntryLib, the registry to which this claimset is submitted."
)
d["study"].setdefault("classification", {})["subfield"] = "openalex:subfields/2613"  # Statistics and Probability
d["study"]["summary"] = open(__file__.rsplit("/", 1)[0] + "/summary.txt").read().strip()  # the guarantor's text

json.dump(d, open(draft_path, "w"), ensure_ascii=False, indent=1)
