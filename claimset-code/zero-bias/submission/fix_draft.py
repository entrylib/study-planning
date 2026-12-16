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

# a lab term named in plain text, not as a marker
for x in d["definitions"]:
    x["definition"] = x["definition"].replace("the bias (TM3)", f"the [[{by_term['bias']}:bias]]")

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

# 6. the study's own files carry the study's licence (the guarantor's decision, 2026-12-16);
# captured pages of other works (artefacts naming a reference) keep their own and get none.
for a in d["artefacts"]:
    own = a.get("uri", "").startswith("files/") or a.get("kind") == "lab_record"
    if own and not a.get("reference"):
        a.setdefault("licence", "CC-BY-4.0")

# 7. the three works read as web pages are cited by their DOIs (each checked on Crossref,
# 2026-12-16: title, first author and year match); the captured pages stay as artefacts A1-A3.
dois = {
    "https://arxiv.org/abs/0912.0902": "10.1198/jasa.2011.r10138",  # Gneiting (2011), JASA
    "https://www.mdpi.com/2571-9394/8/2/24": "10.3390/forecast8020024",  # Kolassa (2026), Forecasting
    "https://ideas.repec.org/a/pal/jorsoc/v66y2015i8p1352-1362.html": "10.1057/jors.2014.103",  # Tofallis (2015), JORS
}
for r in d["references"]:
    if r.get("id_type") == "url" and r["target"] in dois:
        r["target"], r["id_type"] = dois[r["target"]], "doi"

# 8. claims that rest on a published claim name it (spec 0.50 §3.15); its words are left out,
# for EntryLib to copy from the cited version.
rests_on = {
    "C6": "entrylib:2026.000013@v7#C8",  # MAE targets a median; here the median is the mean
    "C8": "entrylib:2026.000023@v2#C11",  # uniform actuals: the MAPE target is mu sqrt(1 - 3c^2)
}
cited = d.setdefault("cited_claims", [])
for c in d["claims"]:
    if c["id"] in rests_on:
        t = rests_on[c["id"]]
        c.setdefault("depends_on", [])
        if t not in c["depends_on"]:
            c["depends_on"].append(t)
        if t not in [x["target"] for x in cited]:
            cited.append({"target": t})

json.dump(d, open(draft_path, "w"), ensure_ascii=False, indent=1)
