r"""Polish the zero-bias draft for readers (run after fix_draft.py).

Usage: python3 polish_draft.py DRAFT RUNS_DIR

DRAFT is the claimset file, with its files/ folder beside it; RUNS_DIR is the lab record's runs/ folder.

1. Each claim gets a name, the heading a reader finds it by.
2. Long formulas in claims and definitions are set on lines of their own ($$...$$), with \frac for ratios.
3. Mathematics the scripts wrote as plain text (table columns, labels, settings, descriptions) is put in $...$.
4. The figures the runs drew are attached as artefacts and shown under the claims they illustrate; the tables of
   the figures run (RN26, RN27) are trimmed, in each claim's evidence, to the rows of that claim's figure, and the
   checks of part B (RN25) to that claim's check.
The draft and the CSV files it names are rewritten in place; running it twice changes nothing more.
"""
import csv
import hashlib
import json
import os
import re
import shutil
import sys

draft_path, runs_dir = sys.argv[1], sys.argv[2]
base = os.path.dirname(os.path.abspath(draft_path))
d = json.load(open(draft_path))
claims = {c["id"]: c for c in d["claims"]}
defs = {x["id"]: x for x in d["definitions"]}
evidence = {e["id"]: e for e in d["evidence"]}
artefacts = {a["id"]: a for a in d["artefacts"]}


def edit(obj, field, old, new):
    """Replace one passage, once; a passage already replaced is left alone, a missing one stops the script."""
    text = obj[field]
    if new in text and old not in text:
        return
    assert text.count(old) == 1, (obj.get("id"), old)
    obj[field] = text.replace(old, new)


# 1. names ---------------------------------------------------------------------------------------------------------
NAMES = {
    "C1": "The constrained target is the measure's target clamped to the admissible interval",
    "C2": "Small tolerances: the constrained target lies at the end the slope at the mean points to",
    "C3": "Right-skewed actuals: the constrained MAE target lies at the lower end",
    "C4": "Right-skewed actuals: the constrained MAPE target lies at the lower end",
    "C5": "Right-skewed actuals: the constrained sMAPE target lies at the lower end",
    "C6": "Symmetric actuals: the constrained MAE target is the mean",
    "C7": "Symmetric actuals: the constrained sMAPE target lies at the upper end",
    "C8": "Uniform actuals: the constrained MAPE target lies at the lower end",
    "C9": "Intermittent actuals: the end MAE takes depends on how often demand occurs",
    "C10": "Intermittent actuals: the constrained sMAPE target lies at the upper end",
    "C11": "Intermittent actuals: the end msMAPE takes is set by the sign of a sum",
    "C12": "At the end of the interval the measure gains in proportion to $\\delta$; squared error, $\\delta^2$",
    "C13": "Forecast paths: MAE gives quantiles at one level, MAPE levels that differ between periods",
    "C14": "MAE and MAPE: the bias tolerance gives what an L1 or a squared penalty gives",
    "C15": "Forecast paths: each period's forecast is a weighted quantile at a shared level",
    "C16": "A constraint on percentage bias makes MAPE paths quantiles at one level",
    "C17": "sMAPE and msMAPE: the bias tolerance can select what no L1 penalty selects",
    "C18": "On actuals, a grid search selects the constrained minimiser to within the grid spacing",
    "C19": "Right-skewed actuals: the constrained msMAPE target lies at the lower end",
    "C20": "Where $\\mathrm E[1/|y|]$ is infinite, MAPE selects the lowest admissible grid point",
    "C21": "The bias tolerance regularises each measure towards the mean",
    "C22": "A large dead-zone penalty gives the constrained target for every measure",
    "C23": "MAPE's constrained and penalised targets are weighted quantiles",
    "C24": "sMAPE's constrained and penalised targets meet a weighted-quantile condition",
    "C25": "Simulation: MAE selects where the derivations place it, more often as $n$ grows",
    "C26": "Simulation: MAPE selects where the derivations place it, more often as $n$ grows",
    "C27": "Simulation: sMAPE selects where the derivations place it, more often as $n$ grows",
    "C28": "Simulation: msMAPE selects where the derivations place it, more often as $n$ grows",
    "C29": "On every draw, the constrained target lies where the derivations place it",
    "C30": "On every draw, the penalised measures select what the derivations say",
    "C31": "On every draw, the MAE and MAPE targets are the quantiles the derivations name",
    "C32": "On every draw, the sMAPE targets meet the weighted-quantile condition",
    "C33": "On every draw, msMAPE behaves as the derivations say",
    "C34": "Simulation: shares at each position, relative biases and RMSE ratios, by setting",
}
for cid, name in NAMES.items():
    claims[cid]["name"] = name

# 2. formulas in definitions and claims ----------------------------------------------------------------------------
DEF_EDITS = [
    ("D1", r"for $n$ actuals, $F$ puts weight $1/n$ on each and $\mu = \bar y = \frac1n\sum_t y_t$.",
     "for $n$ actuals, $F$ puts weight $1/n$ on each and\n$$\\mu = \\bar y = \\frac{1}{n}\\sum_{t=1}^n y_t.$$\n"),
    ("D3", r"$b = \frac1n\sum_{t=1}^n (f_t - y_t)$, the mean of forecast minus actual: positive when the forecasts are too high.",
     "The mean of forecast minus actual,\n$$b = \\frac{1}{n}\\sum_{t=1}^n (f_t - y_t),$$\npositive when the forecasts are too high."),
    ("D4", r"$b/\mu$: $(f-\mu)/\mu$ for a constant forecast $f$.",
     r"$\frac{b}{\mu}$, which is $\frac{f-\mu}{\mu}$ for a constant forecast $f$."),
    ("D7", r"$\mathrm E[|y-f|/|y|]$", r"$\mathrm E\big[\frac{|y-f|}{|y|}\big]$"),
    ("D10", r"A path is admissible when its average bias is within the tolerance, $|\sum_t (f_t - \mu_t)| \le \delta\sum_t \mu_t$; its",
     "A path is admissible when its average bias is within the tolerance,\n$$\\Big|\\sum_{t=1}^n (f_t - \\mu_t)\\Big| \\le \\delta\\sum_{t=1}^n \\mu_t;$$\nits"),
    ("D11", r"$R(f) = |f-\mu|/\mu$", r"$R(f) = \frac{|f-\mu|}{\mu}$"),
    ("D13", r"weights 1/2;", r"weights $1/2$;"),
    ("D13", r"and $Z = 1 + $ Poisson(3);", r"and $Z = 1 + W$, $W$ Poisson with mean 3;"),
    ("D14", r"The mean of $(f_t - y_t)/y_t$ over the actuals, for positive actuals: $\mathrm E[(f - y)/y] = f\,\mathrm E[1/y] - 1$ for a constant forecast $f$.",
     "The mean of $\\frac{f_t - y_t}{y_t}$ over the actuals, for positive actuals; for a constant forecast $f$,\n$$\\mathrm E\\Big[\\frac{f - y}{y}\\Big] = f\\,\\mathrm E\\Big[\\frac{1}{y}\\Big] - 1.$$\n"),
    ("D15", r"the bimodal mixtures $0.5\,N(50, 15^2) + 0.5\,N(150, 15^2)$ and $0.7\,N(80, 10^2) + 0.3\,N(147, 15^2)$;",
     "the bimodal mixtures\n$$0.5\\,N(50, 15^2) + 0.5\\,N(150, 15^2) \\quad\\text{and}\\quad 0.7\\,N(80, 10^2) + 0.3\\,N(147, 15^2);$$\n"),
]
CLAIM_EDITS = [
    ("C1", r"then $\min(\max(m_M, \mu(1-\delta)), \mu(1+\delta))$ is a",
     "then\n$$\\min\\big(\\max(m_M, \\mu(1-\\delta)), \\mu(1+\\delta)\\big)$$\nis a"),
    ("C11", r"$-\delta\operatorname{sgn}\big(L_{\mathrm{sMAPE}}^{\prime}(\mu) + (1-p)\nu/(\mu+\nu)^2\big)$ for every",
     "\n$$-\\delta\\operatorname{sgn}\\Big(L_{\\mathrm{sMAPE}}^{\\prime}(\\mu) + \\frac{(1-p)\\nu}{(\\mu+\\nu)^2}\\Big)$$\nfor every"),
    ("C12", r"is lower than at $\mu$ by $\delta\mu|L_M^{\prime}(\mu)| + O(\delta^2)$, while",
     "is lower than at $\\mu$ by\n$$\\delta\\mu|L_M^{\\prime}(\\mu)| + O(\\delta^2),$$\nwhile"),
    ("C13", r"are $\tfrac12(1 - \kappa/\mathrm E[1/|y_t|])$, which differ",
     "are\n$$\\frac{1}{2}\\Big(1 - \\frac{\\kappa}{\\mathrm E[1/|y_t|]}\\Big),$$\nwhich differ"),
    ("C14", r"$\lambda|f - \mu|/\mu$", r"$\lambda\frac{|f - \mu|}{\mu}$"),
    ("C14", r"$\lambda((f-\mu)/\mu)^2$", r"$\lambda\big(\frac{f-\mu}{\mu}\big)^2$"),
    ("C15", r"at the level $\tfrac12(1 - \kappa/\mathrm E[a_M(y_t, f_t)])$, with",
     "at the level\n$$\\frac{1}{2}\\Big(1 - \\frac{\\kappa}{\\mathrm E[a_M(y_t, f_t)]}\\Big),$$\nwith"),
    ("C21", r"$\mu + \operatorname{sgn}(m_M - \mu)\min\{\delta\mu, |m_M - \mu|\}$ is a constrained target",
     "\n$$\\mu + \\operatorname{sgn}(m_M - \\mu)\\min\\{\\delta\\mu, |m_M - \\mu|\\}$$\nis a constrained target"),
    ("C21", r"$|f-\mu|/\mu$", r"$\frac{|f-\mu|}{\mu}$"),
    ("C21", r"$\delta = |m_M - \mu|/\mu$", r"$\delta = \frac{|m_M - \mu|}{\mu}$"),
    ("C22", r"the dead-zone penalty $\lambda\max\{0, |f-\mu|/\mu - \delta\}$ are exactly",
     "the dead-zone penalty\n$$\\lambda\\max\\Big\\{0, \\frac{|f-\\mu|}{\\mu} - \\delta\\Big\\}$$\nare exactly"),
    ("C23", r"is a quantile of $G$, at level $\tfrac12(1 \mp \kappa/(\mu e))$ under the tolerance, $\tfrac12(1 \mp \lambda/(\mu e))$ under the L1 penalty and $\tfrac12(1 - 2\lambda(f - \mu)/(\mu^2 e))$ under the squared penalty, the upper sign when $f > \mu$;",
     "is a quantile of $G$, at level\n$$\\begin{aligned} &\\tfrac12\\big(1 \\mp \\tfrac{\\kappa}{\\mu e}\\big) && \\text{under the tolerance,}\\\\ &\\tfrac12\\big(1 \\mp \\tfrac{\\lambda}{\\mu e}\\big) && \\text{under the L1 penalty,}\\\\ &\\tfrac12\\Big(1 - \\tfrac{2\\lambda(f - \\mu)}{\\mu^2 e}\\Big) && \\text{under the squared penalty,} \\end{aligned}$$\nthe upper sign when $f > \\mu$;"),
    ("C23", r"equals $\min\{G^{-1}(\tfrac12(1 + \lambda/(\mu e))), \mu\}$.",
     "equals\n$$\\min\\Big\\{G^{-1}\\Big(\\tfrac12\\big(1 + \\tfrac{\\lambda}{\\mu e}\\big)\\Big), \\mu\\Big\\}.$$"),
    ("C24", r"$w(y,f) = y/(y+f)^2$", r"$w(y,f) = \frac{y}{(y+f)^2}$"),
    ("C24", r"satisfies $Q_f(f) = \tfrac12(1 \mp \kappa/(\mu\bar a(f)))$ under the tolerance, $\tfrac12(1 \mp \lambda/(\mu\bar a(f)))$ under the L1 penalty and $\tfrac12(1 - 2\lambda(f - \mu)/(\mu^2\bar a(f)))$ under the squared penalty, the upper sign when $f > \mu$:",
     "satisfies\n$$Q_f(f) = \\begin{cases} \\tfrac12\\big(1 \\mp \\tfrac{\\kappa}{\\mu\\bar a(f)}\\big) & \\text{under the tolerance,}\\\\ \\tfrac12\\big(1 \\mp \\tfrac{\\lambda}{\\mu\\bar a(f)}\\big) & \\text{under the L1 penalty,}\\\\ \\tfrac12\\Big(1 - \\tfrac{2\\lambda(f - \\mu)}{\\mu^2\\bar a(f)}\\Big) & \\text{under the squared penalty,} \\end{cases}$$\nthe upper sign when $f > \\mu$:"),
]
for did, old, new in DEF_EDITS:
    edit(defs[did], "definition", old, new)
for cid, old, new in CLAIM_EDITS:
    edit(claims[cid], "statement", old, new)
# the basis of a hypothesis is shown with its claim
BASIS_EDITS = [
    ("C20", "spacing above 2 delta mu,", r"spacing above $2\delta\mu$,"),
    ("C21", "when that lies at mu or more from mu, since delta < 1.",
     r"when that lies at $\mu$ or more from $\mu$, since $\delta < 1$."),
]
for cid, old, new in BASIS_EDITS:
    edit(claims[cid]["hypothesis"]["basis"], "text", old, new)

# 3. mathematics written as plain text ------------------------------------------------------------------------------
# whole labels the scripts wrote (table columns, result variables)
LABELS = {
    "H8 bound 1 - sqrt(1 - 3 c^2)": r"bound of C8, $1 - \sqrt{1 - 3c^2}$",
    "MAE L1 path: R at lambda = 1.01 mu|L'(mu)|": r"MAE L1 path: $R$ at $\lambda = 1.01\,\mu|L_M^{\prime}(\mu)|$",
    "MAPE L1 path: R at lambda = 1.01 mu|L'(mu)|": r"MAPE L1 path: $R$ at $\lambda = 1.01\,\mu|L_M^{\prime}(\mu)|$",
    "largest |computed - H36| relative bias of the constrained target":
        "largest distance of the computed relative bias of the constrained target from that of C21",
    "largest |gain/(mu|L'(mu)|) - delta| / delta^2 (bounded if O(delta^2))":
        r"largest $\big|\frac{\mathrm{gain}}{\mu|L_M^{\prime}(\mu)|} - \delta\big|/\delta^2$ (bounded if $O(\delta^2)$)",
    "largest |level - 1/2 (1 - kappa / E[1/y_t])|":
        r"largest $\big|\mathrm{level} - \frac12\big(1 - \frac{\kappa}{\mathrm E[1/y_t]}\big)\big|$",
    "largest |price/mu^2 - delta^2| / delta^2": r"largest $\big|\frac{\mathrm{price}}{\mu^2} - \delta^2\big|/\delta^2$",
    "largest |selected - clamped minimiser| / grid spacing":
        "largest distance of the selected forecast from the clamped minimiser, over the grid spacing",
    "path, bias constraint, MAPE: spread of L'_t over periods":
        r"path, bias constraint, MAPE: spread of $L_{M,t}^{\prime}$ over periods",
    "path: largest |Q_t(f_t) - 1/2 (1 - kappa / E[a_M(y_t, f_t)])|":
        r"path: largest $\big|Q_t(f_t) - \frac12\big(1 - \frac{\kappa}{\mathrm E[a_M(y_t, f_t)]}\big)\big|$",
    "sMAPE dead-zone path above lambda-bar: largest |R - R(f*)|":
        r"sMAPE dead-zone path above $\bar\lambda$: largest $|R - R(f^*)|$",
    "sMAPE: R of the constrained target at delta in the band":
        r"sMAPE: $R$ of the constrained target at $\delta$ in the band",
    "share of samples where MAPE selects the smallest grid point in I":
        r"share of samples where MAPE selects the smallest grid point in $I$",
}
# passages of the plans' and the record's texts (evidence descriptions, limitations, reasons)
PASSAGES = [
    ("located to 1e-15 of the mean", r"located to $10^{-15}$ of the mean"),
    ("weighted by 1/|y|", r"weighted by $1/|y|$"),
    ("any f with F(f-) <= q <= F(f)", r"any $f$ with $F(f^-) \le q \le F(f)$"),
    ("compared within tau of", r"compared within $\tau$ of"),
    ("lognormal c = 1, normal c = 0.25, uniform c = 0.25, the second bimodal mixture and intermittent p = 0.3, E[Z] = 5",
     r"lognormal with $c = 1$, normal with $c = 0.25$, uniform with $c = 0.25$, the second bimodal mixture and intermittent actuals with $p = 0.3$ and $\mathrm E[Z] = 5$"),
    ("the tolerance tau = 1e-4", r"the tolerance $\tau = 10^{-4}$"),
    ("comparisons outside tau", r"comparisons outside $\tau$"),
    ("each n in {6, 12, 100, 1000, 10000}, R = 1000 draws", r"each $n \in \{6, 12, 100, 1000, 10000\}$, $R = 1000$ draws"),
    ("actuals with c = 1)", r"actuals with $c = 1$)"),
    ("tolerance delta in {0.01, 0.025, 0.05, 0.1}", r"tolerance $\delta \in \{0.01, 0.025, 0.05, 0.1\}$"),
    ("the grid {kh : k = 0, 1, ...} with h one thousandth", r"the grid $\{kh : k = 0, 1, \dots\}$ with $h$ one thousandth"),
    ("admissible interval I of the draw", r"admissible interval $I$ of the draw"),
    ("msMAPE with nu in {0.1, 0.5, 1}", r"msMAPE with $\nu \in \{0.1, 0.5, 1\}$"),
    ("at the lower end of I (within h of it)", r"at the lower end of $I$ (within $h$ of it)"),
    ("(for a setting value inside I, at either end) at n = 10000", r"(for a setting value inside $I$, at either end) at $n = 10000$"),
    ("such share at n = 10000", r"such share at $n = 10000$"),
    ("pooled over nu", r"pooled over $\nu$"),
    ("lower end of I, inside", r"lower end of $I$, inside"),
    ("Where E[1/|y|] is infinite", r"Where $\mathrm E[1/|y|]$ is infinite"),
    ("only to about 1e-8 of the mean, which", r"only to about $10^{-8}$ of the mean, which"),
    ("by more than tau, and at n = 10000 the refinement stopped up to 8.9e-4 of the mean",
     r"by more than $\tau$, and at $n = 10000$ the refinement stopped up to $8.9 \times 10^{-4}$ of the mean"),
    ("at most 5.6e-17 of the size", r"at most $5.6 \times 10^{-17}$ of the size"),
    ("only to about 1e-8 ybar;", r"only to about $10^{-8}\bar y$;"),
    ("up to 8.9e-4 ybar from", r"up to $8.9 \times 10^{-4}\bar y$ from"),
    ("at most 5.55e-17, RN23", r"at most $5.55 \times 10^{-17}$, RN23"),
    (" by n, setting;", " by $n$, setting;"),
    (" by n, setting (", " by $n$, setting ("),
    (" by measure, n, setting (", " by measure, $n$, setting ("),
    ("by setting, n and delta;", r"by setting, $n$ and $\delta$;"),
    (" by delta, figure (", r" by $\delta$, figure ("),
    ("; delta: 0.02, figure:", r"; $\delta = 0.02$, figure:"),
    ("; delta: 0.25, figure:", r"; $\delta = 0.25$, figure:"),
    ("; delta: 0.396983785002452, figure:", r"; $\delta = 0.396983785002452$, figure:"),
    (", reps: 400 (", r", 400 samples per $n$ ("),
    (", n and delta", r", $n$ and $\delta$"),
    (" by delta, figure, run (", r" by $\delta$, figure, run ("),
    (" by delta, measure, setting (", r" by $\delta$, measure, setting ("),
    ("measure over A, relative gap", r"measure over $A$, relative gap"),
    ("the two ends of A by", r"the two ends of $A$ by"),
    ("values of p where", r"values of $p$ where"),
]


def tex_value(v):
    """A setting or measure label the scripts wrote, with its parameters in $...$."""
    if not isinstance(v, str) or "$" in v:
        return v
    m = re.fullmatch(r"intermittent p=([\d.]+), E\[Z\]=(\d+)", v)
    if m:
        return rf"intermittent, $p = {m.group(1)}$, $\mathrm E[Z] = {m.group(2)}$"
    m = re.fullmatch(r"msMAPE \(nu = ([\d.]+)\)|msMAPE nu=([\d.]+)", v)
    if m:
        return rf"msMAPE, $\nu = {m.group(1) or m.group(2)}$"
    m = re.fullmatch(r"(.+?) c=([\d.]+)", v)
    if m:
        return rf"{m.group(1)}, $c = {m.group(2)}$"
    return LABELS.get(v, v)


def tex_text(s):
    if not isinstance(s, str):
        return s
    for old, new in PASSAGES:
        s = s.replace(old, new)
    for old, new in LABELS.items():
        s = s.replace(old, new)
    return s


KEYS = {"delta": r"$\delta$", "n": "$n$", "nu": r"$\nu$", "p": "$p$"}


def tex_key(k):
    return KEYS.get(k, k)


def sha(path):
    return "sha256:" + hashlib.sha256(open(path, "rb").read()).hexdigest()


changed_files = set()


def rewrite_csv(aid, keep=None):
    """Put the label cells of a table's file in $...$ and keep only the rows keep() accepts."""
    a = artefacts[aid]
    path = os.path.join(base, a["uri"])
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    head, body = rows[0], rows[1:]
    if keep is not None:
        body = [r for r in body if keep(dict(zip(head, r)))]
    head = [tex_value(tex_key(h)) for h in head]
    body = [[tex_value(v) for v in r] for r in body]
    with open(path, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head] + body)
    a["version"] = sha(path)
    changed_files.add(aid)
    return len(body)


for e in d["evidence"]:
    e["description"] = tex_text(e["description"])
    for r in e.get("results", []):
        r["variable"] = tex_value(r["variable"])
        if r.get("conditions"):
            r["conditions"] = {tex_key(k): tex_value(v) for k, v in r["conditions"].items()}
    for t in e.get("tables", []):
        t["row_labels"] = [tex_key(k) for k in t["row_labels"]]
        t["description"] = tex_text(t["description"])
        t["columns"] = [tex_value(c) if isinstance(c, str) else c for c in t["columns"]]
        if t.get("conditions"):
            t["conditions"] = {tex_key(k): tex_value(v) for k, v in t["conditions"].items()}
        for r in t.get("rows", []):
            r["label"] = [tex_value(v) for v in r["label"]]
for a in d["artefacts"]:
    if "description" in a:
        a["description"] = tex_text(a["description"])
    for c in a.get("columns", []):
        c["name"] = tex_value(tex_key(c["name"]))
        if c.get("dimension"):
            c["dimension"] = tex_key(c["dimension"])
        for k in ("variable", "dimension"):
            if isinstance(c.get(k), str):
                c[k] = tex_value(c[k])
for lim in d.get("limitations", []):
    lim["statement"] = tex_text(lim["statement"])
for n in d["study"]["exploration"].get("not_claimed", []):
    n["why"] = tex_text(n["why"])

# 4. figures ---------------------------------------------------------------------------------------------------------
Q1 = "q1_figures.py at commit 94a9bfc"
Q1B = "q1_figures.py at commit a2d3de1"
Q3 = "simulation/part_b.py --figures at commit 613cc19"
FIGS = [
    # (run, file, claims, caption)
    ("RN26", "q1_fig1_skewed.png", ["C1", "C2", "C3", "C4", "C5", "C19", "C21"],
     "Lognormal, gamma and inverse Gaussian actuals with $c = 0.75$: the relative bias of each measure's constrained "
     "target against the bias tolerance $\\delta$, computed from the distribution (markers), beside the clamp of the "
     f"measure's target to the admissible interval (lines). Drawn by `{Q1}`."),
    ("RN26", "q1_fig2_symmetric.png", ["C6", "C7", "C8"],
     "Normal, Laplace and uniform actuals with $c = 0.3$: the relative bias of each measure's constrained target "
     "against $\\delta$, computed from the distribution, beside what the claims give; the lower row enlarges "
     f"$\\delta \\le 0.012$. Drawn by `{Q1}`."),
    ("RN26", "q1_fig3_intermittent.png", ["C9", "C10", "C11"],
     "Intermittent actuals $y = BZ$ with $Z = 10 + W$, $W$ Poisson with mean 2, and $\\delta = 0.02$: the end of the "
     "admissible interval at which the constrained target of MAE, sMAPE and msMAPE ($\\nu = 1$ and 5) lies, against "
     f"the probability $p$ of a nonzero actual. Drawn by `{Q1}`."),
    ("RN26", "q1_fig4_gain_price.png", ["C12"],
     "What the constrained target at the end of the admissible interval gains in the expected measure, over "
     "$\\mu|L_M^{\\prime}(\\mu)|$, and pays in expected squared error, over $\\mu^2$, against $\\delta$: the gain is "
     f"$\\delta$ to first order and the price $\\delta^2$. Drawn by `{Q1}`."),
    ("RN26", "q1_fig5_paths.png", ["C13", "C16"],
     "A forecast path of three periods: the level of each period's constrained target under MAE, under MAPE, and "
     f"under MAPE with the average percentage bias constrained, against $\\delta$. Drawn by `{Q1}`."),
    ("RN27", "q1_fig6_l1_path.png", ["C14", "C17", "C22"],
     "Penalised measures on the distribution: the absolute relative bias of the minimiser against the penalty "
     "weight, for MAE and MAPE on lognormal actuals with $c = 0.75$, whose L1 path passes every $\\delta$ between the "
     "target and the mean, and for sMAPE on a mixture, whose L1 path jumps from the target to the mean while the "
     f"dead-zone path stops at $\\delta = 0.397$. Drawn by `{Q1B}`."),
    ("RN26", "q1_fig7_samples.png", ["C18", "C20"],
     "The bias-first workflow on samples: left, the grid search on 100 lognormal actuals with $c = 0.75$; right, the "
     "share of samples on which MAPE with $\\delta = 0.25$ selects the smallest admissible grid point, against $n$, "
     f"for actuals with $\\mathrm E[1/|y|]$ infinite and, for contrast, uniform actuals. Drawn by `{Q1}`."),
    ("RN27", "q1_fig8_path_quantiles.png", ["C15"],
     "A forecast path of three periods with the average bias constrained: each period's sMAPE and msMAPE "
     f"($\\nu = 40$) forecast is a weighted quantile at one level shared by the periods, against $\\delta$. Drawn by `{Q1B}`."),
    ("RN25", "fig1_constrained_target.png", ["C29"],
     "The constrained target of each measure against $\\delta$ on one draw of 100 actuals of each figure setting, "
     f"beside the end the derivations name. Drawn by `{Q3}`."),
    ("RN25", "fig2_price.png", ["C29"],
     "What the constrained target costs in mean squared error over $\\bar y$ on the same draws, against $\\delta$, "
     f"with the bound $(\\delta\\bar y)^2$. Drawn by `{Q3}`."),
    ("RN25", "fig3_penalised_paths.png", ["C30"],
     "Penalised paths on one draw of 100 actuals: the absolute relative bias of the L1, squared and dead-zone "
     f"penalised minimisers against the weight, beside the constrained target. Drawn by `{Q3}`."),
    ("RN25", "fig4_mape_quantile.png", ["C23", "C31"],
     "MAPE as a weighted quantile on one draw of 100 actuals: each selected forecast at the level the derivations "
     f"name in the distribution function of the actuals weighted by $1/|y|$. Drawn by `{Q3}`."),
    ("RN25", "fig5_mae_quantile.png", ["C31"],
     "MAE as a quantile on one draw of 100 actuals: each selected forecast at the level the derivations name in the "
     f"distribution function of the actuals. Drawn by `{Q3}`."),
    ("RN25", "fig6_smape_quantile.png", ["C24", "C32"],
     "sMAPE as a weighted quantile on one draw of 100 actuals: each selected forecast is a quantile of the actuals "
     f"weighted at the forecast itself. Drawn by `{Q3}`."),
    ("RN25", "fig7_msmape_intermittent.png", ["C11", "C33"],
     "msMAPE beside sMAPE on intermittent actuals, one draw of 100 actuals per setting: where they select different "
     f"ends, and the sign of the sum that decides which end msMAPE takes. Drawn by `{Q3}`."),
    ("RN25", "fig8_msmape_gap.png", ["C33"],
     "How far msMAPE is from sMAPE on draws of 100 actuals per setting, against the share of actuals below $\\nu$, "
     f"its bound. Drawn by `{Q3}`."),
    ("RN25", "fig9_msmape_quantile.png", ["C33"],
     "msMAPE as a weighted quantile with the weight $a_\\nu$ on one draw of 100 actuals, for three values of $\\nu$. "
     f"Drawn by `{Q3}`."),
]
# the figure of each Q1 claim, by the name the figures run gives it in its tables
Q1_FIG = {c: f[:-4] for run, f, cs, _ in FIGS if run in ("RN26", "RN27") for c in cs}
# the check of part B (RN25) each claim rests on, by the row label of its table of checks
CHECKS = {
    "C1": ["constrained target"], "C2": ["constrained target"], "C10": ["constrained target"],
    "C11": ["msMAPE"], "C14": ["penalised forms"], "C15": ["MAE and MAPE quantiles", "sMAPE quantiles", "msMAPE"],
    "C17": ["penalised forms"], "C22": ["penalised forms"], "C23": ["MAE and MAPE quantiles"],
    "C24": ["sMAPE quantiles"], "C29": ["constrained target"], "C30": ["penalised forms"],
    "C31": ["MAE and MAPE quantiles"], "C32": ["sMAPE quantiles"], "C33": ["msMAPE"],
}
JUMPS = {"C17", "C30"}  # claims about the L1 path of sMAPE and msMAPE, which jumps


def run_of(t):
    m = re.search(r"\(lab runs? (RN\d+)\)", t["description"])
    return m.group(1) if m else None


for cid, c in claims.items():
    for s in c.get("support", []):
        e = evidence[s["evidence"]]
        fig = Q1_FIG.get(cid)
        kept, cited = [], []
        for t in e.get("tables", []):
            run = run_of(t)
            if run in ("RN26", "RN27"):
                cond = (t.get("conditions") or {}).get("figure")
                if cond is not None:
                    if cond != fig:
                        continue
                elif "figure" in t["row_labels"]:
                    i = t["row_labels"].index("figure")
                    if "rows" in t:
                        t["rows"] = [r for r in t["rows"] if r["label"][i] == fig]
                        n = len(t["rows"])
                    else:
                        n = rewrite_csv(t["rows_file"], keep=lambda r: r["figure"] == fig)
                        t["n_rows"] = n
                    if n == 0:
                        continue
                kept.append(t)
                cited.append(f"{e['id']}.{t['id']}")
            elif run == "RN25" and t["row_labels"] == ["check"]:
                rows = [r for r in t["rows"] if r["label"][0] in CHECKS.get(cid, [])]
                if not rows:
                    continue
                kept.append(t)
                cited += [f"{e['id']}.{t['id']}.{r['id']}" for r in rows]
            elif run == "RN25" and "jumps" in t["description"]:
                if cid not in JUMPS:
                    continue
                kept.append(t)
                cited.append(f"{e['id']}.{t['id']}")
            else:
                kept.append(t)
                if f"{e['id']}.{t['id']}" in s.get("results", []):
                    cited.append(f"{e['id']}.{t['id']}")
        e["tables"] = kept
        results = []
        for r in e.get("results", []):
            f = (r.get("conditions") or {}).get("figure")
            if f is not None and f != fig:
                continue
            results.append(r)
            if f"{e['id']}.{r['id']}" in s.get("results", []):
                cited.append(f"{e['id']}.{r['id']}")
        e["results"] = results
        if not e["results"]:
            del e["results"]
        s["results"] = cited

# the label cells of every other table file
for e in d["evidence"]:
    for t in e.get("tables", []):
        if "rows_file" in t and t["rows_file"] not in changed_files:
            rewrite_csv(t["rows_file"])

# table files no table names any more
named = {t["rows_file"] for e in d["evidence"] for t in e.get("tables", []) if "rows_file" in t}
for e in d["evidence"]:
    e["artefacts"] = [a for a in e.get("artefacts", []) if a in named or not artefacts[a]["uri"].startswith("files/zero-bias.E")]
gone = {a for a in artefacts if artefacts[a]["uri"].startswith("files/zero-bias.E") and a not in named}
for a in gone:
    os.remove(os.path.join(base, artefacts[a]["uri"]))
d["artefacts"] = [a for a in d["artefacts"] if a["id"] not in gone]

# attach the figures
os.makedirs(os.path.join(base, "files", "figures"), exist_ok=True)
next_id = max(int(a["id"][1:]) for a in d["artefacts"]) + 1
existing = {a.get("uri"): a for a in d["artefacts"]}
for run, fname, cids, caption in FIGS:
    uri = f"files/figures/{fname}"
    shutil.copyfile(os.path.join(runs_dir, run, "figures", fname), os.path.join(base, uri))
    a = existing.get(uri)
    if a is None:
        a = {"id": f"A{next_id}", "kind": "figure", "function": "data_plot", "uri": uri}
        next_id += 1
        d["artefacts"].append(a)
    shows = []
    for cid in cids:
        for s in claims[cid]["support"]:
            shows += [x for x in s["results"] if x not in shows]
            s.setdefault("artefacts", [])
            if a["id"] not in s["artefacts"]:
                s["artefacts"].append(a["id"])
    a.update({"description": caption, "shows": shows, "version": sha(os.path.join(base, uri)),
              "licence": "CC-BY-4.0", "availability": {"level": "public"}})

json.dump(d, open(draft_path, "w"), ensure_ascii=False, indent=1)
