r"""Polish the zero-bias draft for readers (run after fix_draft.py).

Usage: python3 polish_draft.py DRAFT RUNS_DIR

DRAFT is the claimset file, with its files/ folder beside it; RUNS_DIR is the lab record's runs/ folder.

1. Each claim gets a name, the heading a reader finds it by.
2. Long formulas in claims and definitions are set on lines of their own ($$...$$), with \frac for ratios.
3. Mathematics the scripts wrote as plain text (table columns, labels, settings, descriptions) is put in $...$.
4. The figures the runs drew are attached as artefacts and shown under the claims they illustrate; the tables of
   the figures runs (RN42, RN44, RN46, RN56) are trimmed, in each claim's evidence, to the rows of that claim's
   figures, the checks of part B (RN25) to that claim's check, and the checks of msMAPE on negative actuals (RN55)
   to those the claim rests on.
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
    "C28": "Simulation: msMAPE nears its derived position as $n$ grows, slowly in some intermittent settings",
    "C29": "On every draw, the constrained target lies where the derivations place it",
    "C30": "On every draw, the penalised measures select what the derivations say",
    "C31": "On every draw, the MAE and MAPE targets are the quantiles the derivations name",
    "C32": "On every draw, the sMAPE targets meet the weighted-quantile condition",
    "C33": "On every draw, msMAPE behaves as the derivations say",
    "C34": "Simulation: sMAPE and msMAPE select the lower end on some actuals, the upper end on others",
    "C35": "Symmetric actuals: the constrained msMAPE target lies at the upper end",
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
# the basis of a hypothesis is shown with its claim
BASIS_EDITS = [
    ("C20", "spacing above 2 delta mu,", r"spacing above $2\delta\mu$,"),
    ("C21", "when that lies at mu or more from mu, since delta < 1.",
     r"when that lies at $\mu$ or more from $\mu$, since $\delta < 1$."),
]
for cid, old, new in BASIS_EDITS:
    edit(claims[cid]["hypothesis"]["basis"], "text", old, new)

# 2b. short sentences ------------------------------------------------------------------------------------------------
# Each statement is rewritten in short sentences with the same meaning. «…» stand for cited terms; @F1@, @F2@ for the
# statement's display formulas, carried over unchanged. Every term marker and formula of the old statement must remain.
TOK = {
    "«MAE»": "[[2026.000013@v6#D11:MAE]]",
    "«MAPE»": "[[2026.000013@v6#D12:MAPE]]",
    "«RMSE»": "[[2026.000013@v6#D10:RMSE]]",
    "«SM»": "sMAPE (the mean of the [[2026.000013@v6#D1:sMAPE term]])",
    "«MS»": "msMAPE (the mean of the [[2026.000013@v6#D33:msMAPE term]])",
    "«CV»": "[[2026.000013@v6#D43:coefficient of variation]]",
}
SPLIT = {
    "C1": r"""Suppose the [[D7:expected measure]] $L_M$ is continuous on $[0,\infty)$, with $L_M(0)$ replaced by its limit as $f \to 0^+$ where the two differ. Suppose further that $L_M$ tends at infinity to its supremum and has exactly one local minimum $m_M$ on $[0,\infty)$. Then
@F1@
is a [[D9:constrained target]] for every [[D5:bias tolerance]] $\delta$. It is the only one when $L_M$ is strictly monotone on each side of $m_M$. The same holds for «MAE», and for «MAPE» with $\mathrm E[1/|y|] < \infty$, with $m_M$ the [[D8:target]] nearest to $[\mu(1-\delta), \mu(1+\delta)]$. The expected values of these two measures are then finite and convex.""",
    "C2": r"""Let the measure be «MAE», «MAPE» with $\mathrm E[1/|y|] < \infty$, «SM» or «MS». Suppose the [[D1:actual]] equals its mean $\mu$ with probability 0, and the [[D7:expected measure]] has derivative $L_M^{\prime}(\mu) \ne 0$. Then for every small enough [[D5:bias tolerance]] $\delta > 0$ the [[D9:constrained target]] is unique. Its [[D4:relative bias]] is $-\delta\operatorname{sgn}L_M^{\prime}(\mu)$. Under «RMSE», with $\mathrm E[y^2] < \infty$, the constrained target is $\mu$ for every $\delta$.""",
    "C4": r"""Let the actuals be lognormal, inverse Gaussian, or gamma with «CV» below 1. Then the [[D9:constrained target]] of «MAPE» has [[D4:relative bias]] $-\delta$ for every [[D5:bias tolerance]] $\delta \le 1 - m/\mu$. Here $m$ is the median of the actuals weighted by $1/y$.""",
    "C6": r"""Let a continuous [[D1:actual]] be symmetric about its mean $\mu$, and let $\mu$ be its only median, that is $F(\mu - \varepsilon) < 1/2 < F(\mu + \varepsilon)$ for every $\varepsilon > 0$. Normal, Laplace and uniform actuals are examples. Then the [[D9:constrained target]] of «MAE» is $\mu$ for every [[D5:bias tolerance]] and every «CV».""",
    "C7": r"""Let a continuous [[D1:actual]] be symmetric about its mean, negative actuals included. Take «SM», a forecast at the mean, and two actuals equally far from the mean, one above it and one below. A small rise of the forecast lowers the sMAPE term of the actual above by more than it raises the term of the actual below. Then the [[D9:constrained target]] has [[D4:relative bias]] $+\delta$ for every small enough [[D5:bias tolerance]] $\delta > 0$. This holds at every «CV».""",
    "C9": r"""Let the actuals be intermittent: $y = BZ$, with $B$ Bernoulli($p$) independent of $Z \ge z_{\min} > 0$, and mean $\mu < z_{\min}$. Take a small enough [[D5:bias tolerance]] $\delta > 0$. Then the [[D9:constrained target]] of «MAE» has [[D4:relative bias]] $-\delta$ when $p < 1/2$, and $+\delta$ when $p > 1/2$.""",
    "C10": r"""Let the actuals be intermittent: $y = BZ$, with $B$ Bernoulli($p$), $0 < p < 1$, independent of $Z \ge z_{\min} > 0$, and mean $\mu < z_{\min}$. Take «SM». A zero actual gives the sMAPE term the same value at every positive forecast, so the zero actuals do not change which forecast has the lower sMAPE. Every nonzero actual lies above the mean. Then the [[D9:constrained target]] has [[D4:relative bias]] $+\delta$ for every small enough [[D5:bias tolerance]] $\delta > 0$. This holds whatever $p$.""",
    "C11": r"""Let the actuals be intermittent: $y = BZ$, with $B$ Bernoulli($p$) independent of $Z \ge z_{\min} > 0$, and $\mathrm P(Z = \mu) = 0$. Let the measure be «MS» with $\nu \le z_{\min}$. Take a small enough [[D5:bias tolerance]] $\delta > 0$. Then the [[D9:constrained target]] has [[D4:relative bias]]
@F1@
This holds whenever the sum in brackets is not zero. The first term of the sum is the slope of expected sMAPE at the mean. Only the nonzero actuals contribute to it. The second term comes from the zero actuals. A zero actual gives the msMAPE term the value $\frac{f}{f+\nu}$, and this value rises with the forecast $f$. The second term is positive, so the zero actuals pull the constrained target towards the lower end. The constrained target lies at the upper end only when the first term is negative and larger in size than the second.""",
    "C12": r"""Let the [[D5:bias tolerance]] $\delta$ be small enough that the [[D9:constrained target]] $f^*$ has [[D4:relative bias]] $\pm\delta$. Let the derivative of the [[D7:expected measure]] be Lipschitz near the mean $\mu$. Then the expected measure at $f^*$ is lower than at $\mu$ by
@F1@
The expected squared error at $f^*$ is higher by exactly $(\delta\mu)^2$, when $\mathrm E[y^2] < \infty$. Without the Lipschitz condition, the gain is $\delta\mu|L_M^{\prime}(\mu)| + o(\delta)$.""",
    "C13": r"""Take a [[D10:forecast path]] whose average [[D3:bias]] is constrained by the [[D5:bias tolerance]]. Consider a local minimum with positive forecasts $f_t$ and $\mathrm P(y_t = f_t) = 0$ in every period, and, for «MAPE», $\mathrm E[1/|y_t|] < \infty$. At such a local minimum, the derivatives of the periods' [[D7:expected measure]] all equal one value $-\kappa$. Under «MAE», such a [[D9:constrained target]] is a path of quantiles at one common level. Under MAPE, it is a path of quantiles of the actuals weighted by $1/|y_t|$, at the levels
@F1@
These levels differ between two periods exactly when $\kappa \ne 0$ and their $\mathrm E[1/|y_t|]$ differ.""",
    "C14": r"""Take «MAE», or «MAPE» with $\mathrm E[1/|y|] < \infty$, and a [[D5:bias tolerance]] $\delta > 0$. Then the [[D9:constrained target]] minimises the [[D11:penalised measure]] with L1 penalty $\lambda\frac{|f - \mu|}{\mu}$ for some $\lambda \ge 0$. The same constrained target minimises the penalised measure with squared penalty $\lambda\big(\frac{f-\mu}{\mu}\big)^2$ for some $\lambda \ge 0$. Suppose the [[D1:actual]] equals its mean $\mu$ with probability 0. Then $\mu$ minimises the L1 penalised measure exactly when $\lambda \ge \mu|L_M^{\prime}(\mu)|$. The squared penalised measure is never minimised at $\mu$ when $L_M^{\prime}(\mu) \ne 0$.""",
    "C15": r"""Take a [[D10:forecast path]] whose average [[D3:bias]] is constrained. Consider a [[D9:constrained target]] path with, in every period, positive forecasts $f_t$, $\mathrm P(y_t = f_t) = 0$ and $0 < \mathrm E[a_M(y_t, f_t)] < \infty$. Let the measure be «MAE», «MAPE», «SM» or «MS». Under msMAPE, let no actual lie below $-\nu$, so that no weight is negative. Then each period's forecast is a quantile of that period's actuals weighted by $a_M(y_t, f_t)$, at the level
@F1@
One $\kappa$ is shared by all periods. $\kappa = 0$ gives a weighted median.""",
    "C16": r"""Let the actuals be positive, with $\mathrm E[1/y_t] < \infty$ and continuous $G_t$. Constrain the average [[D14:percentage bias]] of a [[D10:forecast path]]. Then every local minimum of «MAPE» under that constraint is a path of quantiles of the actuals weighted by $1/y_t$, at one common level. The [[D2:forecast]] with zero percentage bias is the harmonic mean $1/\mathrm E[1/y]$. It is below the mean for every [[D1:actual]] that is not constant.""",
    "C17": r"""Take «SM» or «MS». For some distributions of the [[D1:actual]], the [[D9:constrained target]] minimises the [[D11:penalised measure]] with L1 penalty for no $\lambda$. For those distributions, the bias-first workflow and the L1 penalised measure select different forecasts.""",
    "C18": r"""Take actuals $y_1, \dots, y_n$ with mean $\bar y > 0$. For «MAPE», none of them may be zero. Take a grid of constant candidate forecasts with spacing $h$ that has a point in $[\bar y(1-\delta), \bar y(1+\delta)]$. Let the measure be «RMSE», «MAE» or MAPE. Then every [[D12:selected forecast]] of the [[D6:bias-first workflow]], ties included, lies within $h$ of the set of minimisers of the measure on those actuals over $[\bar y(1-\delta), \bar y(1+\delta)]$.""",
    "C19": r"""Let the actuals be lognormal, gamma or inverse Gaussian, and the measure «MS» with $\nu \le \mu/3$. Then the [[D9:constrained target]] has [[D4:relative bias]] $-\delta$ for every small enough [[D5:bias tolerance]] $\delta > 0$.""",
    "C20": r"""Take $n$ actuals, independent copies of an [[D1:actual]] with finite mean $\mu > 0$, $\mathrm P(y = 0) = 0$ and $\mathrm E[1/|y|] = \infty$. Examples are normal, Laplace and logistic actuals at every «CV», uniform actuals with $c \ge 1/\sqrt3$, and gamma actuals with $c \ge 1$. Take a [[D5:bias tolerance]] $\delta \in (0,1)$ and a regular grid of constant candidate forecasts $\{a + kh : k \in \mathbb Z\}$ with spacing $0 < h < 2\delta\mu$. Then, with probability tending to 1 as $n \to \infty$, the interval $[\bar y(1-\delta), \bar y(1+\delta)]$ contains a grid point. With the same probability, the [[D12:selected forecast]] of the [[D6:bias-first workflow]] under «MAPE» is the smallest grid point in it. Its [[D4:relative bias]] against the mean $\bar y$ of the actuals then lies in $[-\delta, -\delta + h/\bar y)$.""",
    "C21": r"""Minimise the [[D7:expected measure]] of RMSE, MAE, MAPE, sMAPE or msMAPE subject to the [[D5:bias tolerance]] $\delta$. This is a regularisation towards the mean $\mu$. Its regulariser is the absolute [[D4:relative bias]] $\frac{|f-\mu|}{\mu}$, and its parameter is $\delta$. Every [[D9:constrained target]] lies within $\delta\mu$ of $\mu$, and is $\mu$ at $\delta = 0$. Suppose the expected measure is unimodal with [[D8:target]] $m_M$. Then
@F1@
is a constrained target. It is the only one when the expected measure is strictly monotone on each side of $m_M$. It moves monotonically from $\mu$ towards $m_M$ as $\delta$ grows. It reaches $m_M$ at $\delta = \frac{|m_M - \mu|}{\mu}$ when that is below 1.""",
    "C22": r"""Take one of five measures: RMSE with $\mathrm E[y^2] < \infty$, «MAE», «MAPE» with $\mathrm P(y = 0) = 0$ and $\mathrm E[1/|y|] < \infty$, or «SM» or «MS». Take a [[D5:bias tolerance]] $\delta \in [0, 1)$. Then there is a finite $\bar\lambda$ with this property: for every $\lambda > \bar\lambda$, the minimisers over $f \ge 0$ of the [[D11:penalised measure]] with the dead-zone penalty
@F1@
are exactly the [[D9:constrained target]]s. At $\delta = 0$ this penalty is the L1 penalty. So for each of the five measures, a large enough L1 penalty makes $\mu$ the only minimiser.""",
    "C23": r"""Take «MAPE» with $\mathrm P(y = 0) = 0$ and $e = \mathrm E[1/|y|] < \infty$. Let $G$ be the distribution function of the [[D1:actual]]s weighted by $1/|y|$. This weighting does not depend on the [[D2:forecast]]. Consider a forecast $f > 0$, $f \ne \mu$, with $\mathrm P(y = f) = 0$. Suppose it is a [[D9:constrained target]] at an active [[D5:bias tolerance]] with multiplier $\kappa \ge 0$, or a minimiser of the [[D11:penalised measure]] with weight $\lambda$. Then it is a quantile of $G$, at level
@F1@
The upper sign applies when $f > \mu$. Suppose further that $G$ is continuous and strictly increasing on $(0, \mu]$, with median $m_G \in (0, \mu)$. Then the L1 penalised minimiser is unique and equals
@F2@""",
    "C24": r"""Take «SM» and a [[D2:forecast]] $f > 0$. Let $Q_f$ be the distribution function of the [[D1:actual]]s weighted by $w(y,f) = \frac{y}{(y+f)^2}$ for $y > 0$ and 0 for $y \le 0$. Let $\bar a(f) = 2\,\mathrm E[w(y,f)] > 0$. Consider a forecast $f > 0$, $f \ne \mu$, with $\mathrm P(y = f) = 0$. Suppose it is a [[D9:constrained target]] at an active [[D5:bias tolerance]] with multiplier $\kappa \ge 0$, or a minimiser of the [[D11:penalised measure]] with weight $\lambda$. Then it satisfies
@F1@
The upper sign applies when $f > \mu$. So the forecast is a quantile of the actuals weighted at the forecast itself. This condition is necessary but not sufficient: a forecast can meet it without being selected.""",
    "C25": r"""On a share of draws, the constrained MAE target of a draw lies at the position of the [[D18:setting value]] in the admissible interval. That share rises towards 1 as $n$ grows. For small tolerances, that position is the lower end for right-skewed actuals and the mean for symmetric actuals. For intermittent actuals, it is the lower end when more than half of the actuals lie below the mean, and the upper end when fewer than half do.""",
    "C26": r"""Let $\mathrm E[1/|y|]$ be finite. On a share of draws, the constrained MAPE target of a draw lies at the position of the [[D18:setting value]] in the admissible interval. That share rises towards 1 as $n$ grows. For small tolerances, that position is the lower end, for right-skewed actuals and for uniform actuals with $c < 1/\sqrt3$.""",
    "C27": r"""On a share of draws, the constrained sMAPE target of a draw lies at the position of the [[D18:setting value]] in the admissible interval. That share rises towards 1 as $n$ grows. For small tolerances, that position is the lower end for right-skewed actuals. It is the upper end for symmetric actuals, and for intermittent actuals whose mean is below their smallest nonzero value.""",
    "C28": r"""On a share of draws, the constrained msMAPE target of a draw lies at the position of the [[D18:setting value]] in the admissible interval. That share rises towards 1 as $n$ grows. For small tolerances, that position is the lower end for right-skewed actuals with $\nu$ at most a third of the mean. For intermittent actuals, it is the lower end when the sum $L_{\mathrm{sMAPE}}^{\prime}(\mu) + \frac{(1-p)\nu}{(\mu+\nu)^2}$ is positive, and the upper end when it is negative. Here $L_{\mathrm{sMAPE}}^{\prime}(\mu)$ is the slope of expected sMAPE at the mean $\mu$, and $p$ is the probability of a nonzero actual.""",
    "C29": r"""On every draw, the constrained target of each measure lies in the admissible interval. For tolerances below a bound computed on the draw, it lies at the end that the slope of the measure at the mean of the draw points to: the lower end when that slope is positive, the upper end when it is negative. It costs at most $(\delta\bar y)^2$ in mean squared error over $\bar y$.""",
    "C30": r"""On every draw, the penalised measures select as follows. For RMSE, MAE and MAPE, the L1 and squared penalties give the constrained target at their weights. For every measure, the dead-zone penalty gives it for every weight above $\bar\lambda$. The absolute relative bias never increases with the weight.""",
    "C31": r"""On every draw, the constrained and penalised targets of MAE and MAPE are quantiles, at the level that the multiplier of the tolerance or the weight of the penalty gives. For MAE they are quantiles of the actuals. For MAPE they are quantiles of the actuals weighted by $1/|y|$.""",
    "C32": r"""On every draw, the constrained and penalised targets of sMAPE meet the weighted-quantile condition. Each is a quantile of the actuals weighted at the target itself, with weight $w(y,f) = \frac{y}{(y+f)^2}$ for an actual $y > 0$ at the target $f$ and weight 0 for $y \le 0$. Its level is the one that the multiplier of the tolerance or the weight of the penalty gives.""",
    "C33": r"""On every draw with no negative actual, msMAPE compares with sMAPE as follows. It selects what sMAPE selects when no actual is below $\nu$. It differs from sMAPE by at most the share of actuals below $\nu$. It meets the weighted-quantile condition with its own weight $a_\nu$ in place of the weight of sMAPE.""",
    "C34": r"""In the simulation, take the [[D5:bias tolerance]] $\delta = 0.05$ and $n = 10000$ actuals. Class each of the [[D15:simulation settings]] by the position nearest to the mean [[D4:relative bias]] of the [[D12:selected forecast]]: the lower end of the admissible interval, the mean of the draw, or the upper end. Under RMSE, every setting is nearest the mean of the draw. Under MAE and MAPE, no setting is nearest the upper end. Under sMAPE, most right-skewed settings are nearest the lower end, most intermittent settings are nearest the upper end, and no symmetric setting is nearest the lower end. Under msMAPE, some intermittent settings are nearest the lower end and others nearest the upper end, and more of them are nearest the lower end the larger $\nu$ is.""",
}


def pieces(s):
    """Term markers and formulas of a statement, as a sorted list."""
    disp = re.findall(r"\$\$.*?\$\$", s, flags=re.S)
    rest = re.sub(r"\$\$.*?\$\$", " ", s, flags=re.S)
    return sorted(disp + re.findall(r"\$[^$]+\$", rest) + re.findall(r"\[\[[^\]]+\]\]", rest))


def expand(tmpl):
    for k, v in TOK.items():
        tmpl = tmpl.replace(k, v)
    return tmpl


# a statement already in short sentences (a second run) is not edited again
done = {cid for cid, t in SPLIT.items() if claims[cid]["statement"].startswith(expand(t).split("@F")[0][:60])}
for cid, old, new in CLAIM_EDITS:
    if cid not in done:
        edit(claims[cid], "statement", old, new)

for cid, tmpl in SPLIT.items():
    c = claims[cid]
    old = c["statement"]
    disp = re.findall(r"\$\$.*?\$\$", old, flags=re.S)
    new = expand(tmpl)
    for i, f in enumerate(disp, 1):
        new = new.replace(f"@F{i}@", f)
    assert "@F" not in new and "«" not in new, cid
    if cid != "C34":
        lost = [p for p in pieces(old) if pieces(old).count(p) > pieces(new).count(p)]
        assert not lost, (cid, lost)
    c["statement"] = new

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
    "smallest (P(y) - P(nu)) / (nu - y) for y between -nu and nu, nu at most 1":
        r"smallest $\frac{P(y) - P(\nu)}{\nu - y}$ for $y$ between $-\nu$ and $\nu$, $\nu$ at most 1",
    "largest distance of P(nu) from 4 (1 - nu)^3, nu at most 1":
        r"largest distance of $P(\nu)$ from $4(1 - \nu)^3$, $\nu$ at most 1",
    "Lipschitz constant K of the result, times the mean": r"Lipschitz constant $K$ of the result, times the mean",
    "largest slope of the expected measure on J, times the mean":
        r"largest slope of the expected measure on $J$, times the mean",
    "share of the actuals below minus nu": r"share of the actuals below $-\nu$",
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
    ("; delta: 0.1, figure:", r"; $\delta = 0.1$, figure:"),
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
FIG_RUN = "RN42"  # the run of q1_claim_figures.py that drew a figure for each Q1 claim
ACT_RUN = "RN44"  # the run of q1_claim_figures.py that drew the intermittent claims on the distribution of the actuals
TGT_RUN = "RN46"  # the run of q1_claim_figures.py that redrew targets_on_distributions with the formula of msMAPE
# applied to the negative actuals of the normal distribution
SYM_RUN = "RN56"  # the run of q1_claim_figures.py that drew msMAPE on symmetric actuals, negative actuals included
FIG_RUNS = (FIG_RUN, ACT_RUN, TGT_RUN, SYM_RUN)
NEG_RUN = "RN55"  # the run of msmape_negative.py: the checks of msMAPE with its formula applied to negative actuals
SIM_RUN = "RN40"  # the run of simulation/sim_claim_figures.py: figures drawn from the simulation's recorded files,
# and the settings of the map counted by the position nearest their mean relative bias
EXT_RUN = "RN47"  # the run of simulation/part_a.py with --msmape-on-negatives: the estimation repeated with the
# formula of msMAPE applied to negative actuals, outside the simulation's plan
MAP_RUN = "RN49"  # the run of simulation/sim_claim_figures.py that redrew the map with the msMAPE cells of EXT_RUN
DRAW_RUN = "RN41"  # the run of simulation/figures.py: the figures of the checks on draws, redrawn (the same seeds)
Q1 = "Drawn by `q1_claim_figures.py` at commit 15d9114."
ACT = "Drawn by `q1_claim_figures.py` at commit 83db3df."
TGT = "Drawn by `q1_claim_figures.py` at commit 7fd35fa."
SYM = "Drawn by `q1_claim_figures.py` at commit 0447cf5."
ON_ACT = ("Intermittent actuals $y = BZ$ with $Z = 10 + W$, $W$ Poisson with mean 2, at four probabilities $p$ of a "
          "nonzero actual, with $\\delta = 0.1$. Bars: the share of the actuals at each value. Grey band: the "
          "admissible forecasts around the mean (dashed)")
SIM = ("Drawn from the simulation's recorded predictions and tables by `simulation/sim_claim_figures.py` at commit "
       "15d9114.")
DRAW = "Drawn by `simulation/figures.py` at commit 15d9114, on draws of the simulation (the same seeds)."
C75 = "Lognormal, gamma and inverse Gaussian actuals with $c = 0.75$"
INT = "Intermittent actuals $y = BZ$ with $Z = 10 + W$, $W$ Poisson with mean 2, and $\\delta = 0.02$"
PATH = "A forecast path of three periods whose actuals differ in distribution and mean"
SHARE = ("in the simulation: the share of 1,000 draws whose constrained target lies at the position derived for the "
         "setting's distribution, against the number of actuals, by kind of actuals. A thin line for each setting and "
         "tolerance compared, the bold line their median; dashed grey, those the plan set aside because 10,000 actuals "
         "are too few to tell their position")
FIGS = [
    # (run, file, claims, caption)
    (TGT_RUN, "targets_on_distributions.png", ["C1"],
     "Each measure's target (cross) and constrained target (dot) under the density of the actuals: lognormal and gamma "
     "actuals with $c = 0.75$, uniform actuals with $c = 0.5$ and normal actuals with $c = 0.6$, at $\\delta = 0.1$ "
     "(left) and $\\delta = 0.3$ (right). The grey band holds the admissible forecasts. A target outside the band is "
     "moved to its nearer end; a target inside it stays where it is. On the normal actuals, 4.8% of which are "
     "negative, MAPE is infinite at every forecast, and the formula of msMAPE is applied to the negative actuals as "
     f"it stands. {TGT}"),
    (FIG_RUN, "slope_at_mean.png", ["C2"],
     "The expected measure near the mean, in percent above its value at the mean, for six pairs of measure and "
     "actuals, with the admissible forecasts at $\\delta = 0.03$ (grey band) and the constrained target (dot): at the "
     "lower end where the expected measure rises through the mean, at the upper end where it falls, and at the mean "
     f"for RMSE. {Q1}"),
    (FIG_RUN, "mae_skewed.png", ["C3"],
     f"{C75}: the relative bias of the constrained MAE target against $\\delta$. It follows the lower end of the "
     f"admissible forecasts, $-\\delta$, up to $\\delta = 1 - \\mathrm{{median}}/\\mu$ (dotted). {Q1}"),
    (FIG_RUN, "mape_skewed.png", ["C4"],
     f"{C75}: the relative bias of the constrained MAPE target against $\\delta$. It follows the lower end of the "
     f"admissible forecasts, $-\\delta$, up to $\\delta = 1 - m/\\mu$ (dotted), $m$ the median of the actuals weighted "
     f"by $1/y$. {Q1}"),
    (FIG_RUN, "smape_skewed.png", ["C5"],
     f"{C75}: the relative bias of the constrained sMAPE target against $\\delta$. It follows the lower end of the "
     f"admissible forecasts, $-\\delta$, until the tolerance reaches sMAPE's own target (dotted). {Q1}"),
    (FIG_RUN, "msmape_skewed.png", ["C19"],
     f"{C75}: the relative bias of the constrained msMAPE target against $\\delta$, with $\\nu = \\mu/3$ and "
     f"$\\nu = \\mu/10$. It follows the lower end of the admissible forecasts, $-\\delta$, until the tolerance reaches "
     f"msMAPE's own target (dotted). {Q1}"),
    (FIG_RUN, "mae_symmetric.png", ["C6"],
     "Normal, Laplace and uniform actuals with $c = 0.1$, 0.3 and 0.5: the relative bias of the constrained MAE "
     f"target against $\\delta$ is 0 throughout. {Q1}"),
    (FIG_RUN, "smape_symmetric.png", ["C7"],
     "Normal, Laplace and uniform actuals with $c = 0.3$, 0.6 and 1: the relative bias of the constrained sMAPE "
     "target against $\\delta$. It follows the upper end of the admissible forecasts, $+\\delta$, until the tolerance "
     "reaches sMAPE's own target, which lies above the mean at every $c$. The axis ranges differ between the panels. "
     f"{Q1}"),
    (FIG_RUN, "mape_uniform.png", ["C8"],
     "Uniform actuals with $c = 0.2$ to 0.5: the relative bias of the constrained MAPE target against $\\delta$. It "
     f"follows the lower end of the admissible forecasts, $-\\delta$, up to $\\delta = 1 - \\sqrt{{1 - 3c^2}}$ "
     f"(dotted). {Q1}"),
    # the intermittent claims: first on the distribution of the actuals (each claim's main figure), then against p
    (ACT_RUN, "mae_on_intermittent_actuals.png", ["C9"],
     f"{ON_ACT}. Curve: expected MAE against the forecast. It rises from zero when fewer than half of the actuals "
     f"are nonzero, and the constrained target (dot) is at the lower end; it falls towards the nonzero actuals "
     f"when more than half are, and the constrained target is at the upper end. {ACT}"),
    (ACT_RUN, "smape_on_intermittent_actuals.png", ["C10"],
     f"{ON_ACT}. Curve: expected sMAPE against positive forecasts. It falls from the mean towards the nonzero "
     f"actuals at every $p$, and the constrained target (dot) is at the upper end. {ACT}"),
    (ACT_RUN, "msmape_on_intermittent_actuals.png", ["C11"],
     f"{ON_ACT}. Curves: expected msMAPE against the forecast, with $\\nu = 1$ and $\\nu = 5$. The constrained "
     f"target (dot) is at the end downhill from the mean: the lower end at $p = 0.2$, the upper end at $p = 0.6$ "
     f"and 0.8, and at $p = 0.35$ the upper end with $\\nu = 1$ and the lower end with $\\nu = 5$. {ACT}"),
    (FIG_RUN, "mae_intermittent.png", ["C9"],
     f"{INT}: the end of the admissible forecasts at which the constrained MAE target lies, against the probability "
     f"$p$ of a nonzero actual: the lower end for $p < 1/2$, the upper end for $p > 1/2$. The grey area holds the "
     f"admissible forecasts. {Q1}"),
    (FIG_RUN, "smape_intermittent.png", ["C10"],
     f"{INT}: the constrained sMAPE target lies at the upper end of the admissible forecasts for every probability "
     f"$p$ of a nonzero actual. The grey area holds the admissible forecasts. {Q1}"),
    (FIG_RUN, "msmape_intermittent.png", ["C11"],
     f"{INT}: the end of the admissible forecasts at which the constrained msMAPE target lies, with $\\nu = 1$ and "
     f"$\\nu = 5$, against the probability $p$ of a nonzero actual. The line is the end the sign of the sum gives; the grey "
     f"area holds the admissible forecasts. {Q1}"),
    (FIG_RUN, "gain_price.png", ["C12"],
     "What the constrained target at the end of the admissible forecasts gains in the expected measure, over "
     "$\\mu|L_M^{\\prime}(\\mu)|$ (left), and pays in expected squared error, over $\\mu^2$ (right), against $\\delta$: "
     f"the gain is $\\delta$ to first order and the price $\\delta^2$. {Q1}"),
    (FIG_RUN, "paths_mae_mape.png", ["C13"],
     f"{PATH}, with the average bias constrained: the quantile level of each period's forecast under MAE (left, one "
     f"level) and under MAPE (right, levels that differ), against $\\delta$. {Q1}"),
    (FIG_RUN, "paths_weighted_quantiles.png", ["C15"],
     f"{PATH}, with the average bias constrained: each period's sMAPE and msMAPE ($\\nu = 40$) forecast is a weighted "
     f"quantile at the derived level (lines), with one $\\kappa$ shared by the periods, against $\\delta$. {Q1}"),
    (FIG_RUN, "paths_percentage_bias.png", ["C16"],
     f"{PATH}, with the average percentage bias constrained: the level of each period's MAPE forecast among the "
     f"actuals weighted by $1/y_t$, one level for the three periods, against the tolerance. {Q1}"),
    (FIG_RUN, "penalties_mae_mape.png", ["C14"],
     "MAE and MAPE on lognormal actuals with $c = 0.75$: the absolute relative bias of the penalised minimiser "
     "against the weight over $\\mu|L_M^{\\prime}(\\mu)|$. The L1 path (left) moves from the target to the mean "
     "without a jump and reaches the mean at weight 1. The squared path (right) approaches the mean and never reaches "
     f"it. {Q1}"),
    (FIG_RUN, "smape_l1_jump.png", ["C17"],
     "sMAPE on a mixture of two uniform distributions: the absolute relative bias of the L1 penalised minimiser "
     "against the weight. It jumps from the target to the mean and skips the shaded band, which holds the "
     f"constrained target at $\\delta = 0.397$ (dashed). {Q1}"),
    (FIG_RUN, "dead_zone.png", ["C22"],
     "The absolute relative bias of the dead-zone penalised minimiser against the weight: for MAE, MAPE, sMAPE and "
     "msMAPE on lognormal actuals with $\\delta = 0.1$ (left), and for sMAPE on the mixture with $\\delta = 0.397$ "
     f"(right), it settles on the constrained target (dashed). {Q1}"),
    (FIG_RUN, "mape_penalised_quantile.png", ["C23"],
     "MAPE on lognormal actuals with $c = 0.75$: the level of the L1 (left) and squared (right) penalised minimisers "
     f"among the actuals weighted by $1/y$, against the weight over $\\mu e$, on the derived level (line). {Q1}"),
    (FIG_RUN, "smape_penalised_quantile.png", ["C24"],
     "sMAPE on lognormal actuals with $c = 0.75$: the level of the L1 (left) and squared (right) penalised minimisers "
     f"among the actuals weighted at the forecast itself, on the derived level (line). {Q1}"),
    (FIG_RUN, "grid_selection.png", ["C18"],
     "The grid search on 100 lognormal actuals with $c = 0.75$: the relative bias of the forecast selected by RMSE, "
     "MAE and MAPE against $\\delta$ (markers), on each measure's minimiser moved to the nearest admissible forecast "
     f"(lines). {Q1}"),
    (FIG_RUN, "mape_infinite_lower_end.png", ["C20"],
     "The share of samples on which MAPE with $\\delta = 0.25$ selects the smallest admissible grid point, against "
     f"$n$, for actuals with $\\mathrm E[1/|y|]$ infinite and, for contrast, uniform actuals (dashed). {Q1}"),
    (FIG_RUN, "regularisation_path.png", ["C21"],
     "Gamma actuals with $c = 0.75$: the relative bias of each measure's constrained target against $\\delta$. Each "
     "follows the lower end of the admissible forecasts until the tolerance reaches the measure's own target, then "
     f"stays there. {Q1}"),
    (SIM_RUN, "share_by_n_mae.png", ["C25"], f"MAE {SHARE}. {SIM}"),
    (SIM_RUN, "share_by_n_mape.png", ["C26"], f"MAPE {SHARE}. {SIM}"),
    (SIM_RUN, "share_by_n_smape.png", ["C27"], f"sMAPE {SHARE}. {SIM}"),
    (SIM_RUN, "share_by_n_msmape.png", ["C28"],
     f"msMAPE {SHARE}; purple, the three compared for which both ends are local minima of the expected measure. In "
     f"some intermittent settings the share is still as low as 0.73 at 10,000 actuals. {SIM}"),
    (MAP_RUN, "where_selected.png", ["C34"],
     "The simulation at $\\delta = 0.05$: the mean relative bias of the selected forecast over 1,000 draws, as a "
     "share of $\\delta$, for each setting (rows) and each measure and number of actuals (columns). Blue: the lower "
     "end of the admissible forecasts; red: the upper end; grey: near the mean of the draw. A MAPE cell is the mean "
     "over the draws with no zero actual, and is blank where every draw has one. Dotted: msMAPE on the 11 settings "
     "whose actuals can be negative, with its formula applied to the negative actuals as it stands; these cells were "
     "computed outside the simulation's plan, and no claim rests on them. At 10,000 actuals, the mean relative bias under sMAPE is nearest the lower end in 11 "
     "of the 12 right-skewed settings, and nearest the upper end in 5 of the 12 symmetric "
     "and 24 of the 30 intermittent settings. Under msMAPE with $\\nu = 0.1$, 0.5 and 1, it is nearest the lower "
     "end in 9, 14 and 17 of the 30 intermittent settings and nearest the upper end in 17, 8 and 6. Under RMSE it "
     "is nearest the mean of the draw in all 56 settings. Drawn from the simulation's recorded tables by "
     "`simulation/sim_claim_figures.py` at commit ecba45b."),
    (DRAW_RUN, "draw_constrained_target.png", ["C29"],
     "The relative bias of each measure's constrained target against $\\delta$ on one draw of 100 actuals from each "
     f"of five settings, inside the admissible forecasts (grey). {DRAW}"),
    (DRAW_RUN, "draw_price.png", ["C29"],
     "What the constrained target costs in mean squared error, over $\\bar y^2$, on the same draws, against "
     f"$\\delta$, under the bound $\\delta^2$ (dashed). {DRAW}"),
    (DRAW_RUN, "draw_penalised_paths.png", ["C30"],
     "Penalised paths on one draw of 100 actuals: the absolute relative bias of the L1, squared and dead-zone "
     "penalised minimisers against the weight in units of $\\bar\\lambda$, with the tolerance $\\delta = 0.05$ "
     f"(dashed), where the constrained target lies. {DRAW}"),
    (DRAW_RUN, "draw_mape_quantile.png", ["C31"],
     "MAPE as a weighted quantile on one draw of 100 actuals: each selected forecast at its derived level, on the "
     f"distribution function of the actuals weighted by $1/|y|$. {DRAW}"),
    (DRAW_RUN, "draw_mae_quantile.png", ["C31"],
     "MAE as a quantile on one draw of 100 actuals: each selected forecast at its derived level, on the distribution "
     f"function of the actuals. {DRAW}"),
    (DRAW_RUN, "draw_smape_condition.png", ["C32"],
     "sMAPE on one draw of 100 actuals: the level of a forecast among the actuals weighted at that forecast, the "
     f"derived level (dashed) and the selected forecast, with no tolerance, a tolerance and two penalties. {DRAW}"),
    (DRAW_RUN, "draw_msmape_intermittent.png", ["C33"],
     "msMAPE beside sMAPE on intermittent actuals: the mean relative bias of the constrained target over 100 draws of "
     "100 actuals, against the probability of a nonzero actual, with (dotted) where the sum that decides msMAPE's end "
     f"changes sign. The grey area holds the admissible forecasts. {DRAW}"),
    (DRAW_RUN, "draw_msmape_gap.png", ["C33"],
     "The largest difference between msMAPE and sMAPE among the admissible forecasts on draws of 100 actuals, against "
     f"the share of actuals below $\\nu$, its bound (dashed). {DRAW}"),
    (DRAW_RUN, "draw_msmape_condition.png", ["C33"],
     "msMAPE on one draw of 100 intermittent actuals, for three values of $\\nu$: the level of a forecast among the "
     f"actuals weighted with $a_\\nu$ at that forecast, and the selected forecast. {DRAW}"),
    (SYM_RUN, "msmape_symmetric.png", ["C35"],
     "Normal, Laplace and uniform actuals with mean 100 and $c = 1$ (top) and $c = 1.5$ (bottom): the density of the "
     "actuals, the negative actuals shaded darker, and below it expected msMAPE against the forecast, with "
     "$\\nu = \\mu/10$ and $\\nu = \\mu/3$, the formula of msMAPE applied to the negative actuals as it stands. "
     "Each curve is drawn in a lane of its own, from its lowest value on the range drawn to its highest. The cross "
     "marks the lowest point of a curve, which lies above the mean (dashed) in every panel. The grey band holds the "
     "admissible forecasts at $\\delta = 0.1$, and the dot, the constrained target, lies at its upper end. "
     f"{SYM}"),
]
# no two claims show one figure
_seen = [c for _, _, cs, _ in FIGS for c in cs]
assert all(len(cs) == 1 for _, _, cs, _ in FIGS), "a figure for each claim"
# the figure of each Q1 claim, by the name the figures run gives it in its tables
Q1_FIG = {}  # the figures of each Q1 claim, by name
for run, f, cs, _ in FIGS:
    if run in FIG_RUNS:
        for c in cs:
            Q1_FIG.setdefault(c, set()).add(f[:-4])
# the check of part B (RN25) each claim rests on, by the row label of its table of checks
CHECKS = {
    "C1": ["constrained target"], "C2": ["constrained target"], "C10": ["constrained target"],
    "C11": ["msMAPE"], "C14": ["penalised forms"], "C15": ["MAE and MAPE quantiles", "sMAPE quantiles", "msMAPE"],
    "C17": ["penalised forms"], "C22": ["penalised forms"], "C23": ["MAE and MAPE quantiles"],
    "C24": ["sMAPE quantiles"], "C29": ["constrained target"], "C30": ["penalised forms"],
    "C31": ["MAE and MAPE quantiles"], "C32": ["sMAPE quantiles"], "C33": ["msMAPE"],
}
JUMPS = {"C17", "C30"}  # claims about the L1 path of sMAPE and msMAPE, which jumps
# the checks of msMAPE on negative actuals (NEG_RUN) each claim rests on, by the `check` its results carry
NEG_CHECKS = {"C2": ["derivative", "symmetric"], "C22": ["dead_zone"], "C35": ["lemma_d4", "symmetric"]}


def run_of(t):
    """The run a table is from; for a table of several runs, the figures run among them."""
    m = re.search(r"\(lab runs? (RN\d+(?:, RN\d+)*)\)", t["description"])
    runs = m.group(1).split(", ") if m else []
    return next((r for r in runs if r in FIG_RUNS), runs[0] if runs else None)


def runs_named(t):
    m = re.search(r"\(lab runs? (RN\d+(?:, RN\d+)*)\)", t["description"])
    return m.group(1).split(", ") if m else []


def trimmed(t, eid, keep_label, checks_of):
    """A table cut to the rows whose `check` label keep_label accepts: its empty columns go, and its description
    names the columns left and, of the runs in checks_of (run: its checks), those with a row left. Returns the number
    of rows left."""
    i = t["row_labels"].index("check")
    if "rows" in t and t["rows"]:
        t["rows"] = [r for r in t["rows"] if keep_label(r["label"][i])]
        keep = [j for j in range(len(t["columns"])) if any(r["values"][j] is not None for r in t["rows"])]
        for r in t["rows"]:
            r["values"] = [r["values"][j] for j in keep]
        n = len(t["rows"])
        left = {r["label"][i] for r in t["rows"]}
    else:
        art = artefacts[t["rows_file"]]
        n = rewrite_csv(t["rows_file"], keep=lambda r: keep_label(r["check"]))
        path = os.path.join(base, art["uri"])
        with open(path, newline="") as f:
            rows = list(csv.reader(f))
        left = {r[i] for r in rows[1:]}
        nlab = len(t["row_labels"])
        cols = [j for j in range(len(rows[0])) if j < nlab or any(r[j] != "" for r in rows[1:])]
        with open(path, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([[r[j] for j in cols] for r in rows])
        art["columns"] = [art["columns"][j] for j in cols]
        art["version"] = sha(path)
        keep = [j - nlab for j in cols if j >= nlab]
        t["n_rows"] = n
    t["columns"] = [t["columns"][j] for j in keep]
    names = [c if isinstance(c, str) else c["variable"] for c in t["columns"]]
    runs = sorted((r for r, cs in checks_of.items() if left & set(cs)), key=lambda r: int(r[2:]))
    t["description"] = f"{', '.join(names)} by {', '.join(t['row_labels'])} (lab runs {', '.join(runs)})"
    if "rows_file" in t and n:
        artefacts[t["rows_file"]]["description"] = f"The {n} rows of table {eid}.{t['id']}: {t['description']}"
    return n


RUN_OF_FIG = {f[:-4]: run for run, f, _, _ in FIGS}


def runs_drawn(t, figures):
    """The figures runs a trimmed table still holds rows of, as its description names them."""
    cond = (t.get("conditions") or {}).get("figure")
    runs = sorted({RUN_OF_FIG[f] for f in ([cond] if cond else figures)}, key=lambda r: int(r[2:]))
    return ", ".join(runs) if runs else run_of(t)


for cid, c in claims.items():
    for s in c.get("support", []):
        e = evidence[s["evidence"]]
        fig = Q1_FIG.get(cid, set())
        kept, cited = [], []
        for t in e.get("tables", []):
            run = run_of(t)
            named = runs_named(t)
            if NEG_RUN in named:
                neg = NEG_CHECKS.get(cid, [])
                cond = (t.get("conditions") or {}).get("check")
                if cond is not None:
                    if cond not in neg:
                        continue
                    kept.append(t)
                    cited.append(f"{e['id']}.{t['id']}")
                    continue
                # a table by check: the rows of this claim's checks, with those of part B where the table holds both
                rest = [r for r in named if r != NEG_RUN]
                assert rest in ([], ["RN25"]) and "check" in t["row_labels"], (e["id"], t["id"], named)
                both = CHECKS.get(cid, []) if rest else []
                n = trimmed(t, e["id"], lambda v: v in neg or v in both, {NEG_RUN: neg, "RN25": both})
                if n == 0:
                    continue
                kept.append(t)
                if t["row_labels"] == ["check"] and "rows" in t and both:
                    cited += [f"{e['id']}.{t['id']}.{r['id']}" for r in t["rows"]]
                else:
                    cited.append(f"{e['id']}.{t['id']}")
                continue
            if run in FIG_RUNS:
                cond = (t.get("conditions") or {}).get("figure")
                if cond is not None:
                    if cond not in fig:
                        continue
                elif "figure" in t["row_labels"]:
                    i = t["row_labels"].index("figure")
                    if "rows" in t:
                        t["rows"] = [r for r in t["rows"] if r["label"][i] in fig]
                        n = len(t["rows"])
                    else:
                        n = rewrite_csv(t["rows_file"], keep=lambda r: r["figure"] in fig)
                        t["n_rows"] = n
                    if n == 0:
                        continue
                kept.append(t)
                cited.append(f"{e['id']}.{t['id']}")
            elif run == "RN25" and t["row_labels"] == ["check"]:
                rows = [r for r in t["rows"] if r["label"][0] in CHECKS.get(cid, [])]
                if not rows:
                    continue
                t["rows"] = rows  # the checks this claim rests on, under their row IDs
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
            if f is not None and f not in fig:
                continue
            if fig and r["variable"].startswith("draws skipped"):
                continue  # a diagnostic of the simulation run, which says nothing of a Q1 claim
            results.append(r)
            if f"{e['id']}.{r['id']}" in s.get("results", []):
                cited.append(f"{e['id']}.{r['id']}")
        e["results"] = results
        if not e["results"]:
            del e["results"]
        s["results"] = cited

# a figures-run table cut to one figure keeps only the columns that figure fills (the rest are empty in every kept row)
for e in d["evidence"]:
    for t in e.get("tables", []):
        if "rows" not in t or run_of(t) not in FIG_RUNS:
            continue
        keep = [j for j in range(len(t["columns"])) if any(r["values"][j] is not None for r in t["rows"])]
        if len(keep) == len(t["columns"]):
            continue
        t["columns"] = [t["columns"][j] for j in keep]
        for r in t["rows"]:
            r["values"] = [r["values"][j] for j in keep]
        names = [c if isinstance(c, str) else c["variable"] for c in t["columns"]]
        i = t["row_labels"].index("figure") if "figure" in t["row_labels"] else None
        figs = {r["label"][i] for r in t["rows"]} if i is not None else set()
        t["description"] = f"{', '.join(names)} by {', '.join(t['row_labels'])} (lab runs {runs_drawn(t, figs)})"

# the same for a figures-run table kept in a file: its empty columns go, and its file's description counts its rows
for e in d["evidence"]:
    for t in e.get("tables", []):
        if "rows_file" not in t or run_of(t) not in FIG_RUNS:
            continue
        art = artefacts[t["rows_file"]]
        path = os.path.join(base, art["uri"])
        with open(path, newline="") as f:
            rows = list(csv.reader(f))
        head, body = rows[0], rows[1:]
        nlab = len(t["row_labels"])
        assert all("dimension" in c for c in art["columns"][:nlab]) and len(art["columns"]) == len(head)
        keep = [j for j in range(len(head)) if j < nlab or any(r[j] != "" for r in body)]
        if len(keep) < len(head):
            with open(path, "w", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows([[r[j] for j in keep] for r in rows])
            art["columns"] = [art["columns"][j] for j in keep]
            t["columns"] = [t["columns"][j - nlab] for j in keep if j >= nlab]
            art["version"] = sha(path)
        names = [c if isinstance(c, str) else c["variable"] for c in t["columns"]]
        i = t["row_labels"].index("figure") if "figure" in t["row_labels"] else None
        figs = {r[i] for r in body} if i is not None else set()
        t["description"] = f"{', '.join(names)} by {', '.join(t['row_labels'])} (lab runs {runs_drawn(t, figs)})"
        art["description"] = f"The {len(body)} rows of table {e['id']}.{t['id']}: {t['description']}"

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

# the map of the simulation in numbers (MAP_RUN): the table the statement of C34 quotes, and a check of each number quoted
MAP_VARS = ["settings with a value", "settings nearest the lower end", "settings nearest the mean of the draw",
            "settings nearest the upper end"]
MAP_DESC = (f"{', '.join(MAP_VARS)} by measure, kind of actuals; $\\delta$: 0.05, $n$: 10000 (lab runs {MAP_RUN})")
MAP_NOTE = (f" Lab run {MAP_RUN} counts, from the table of mean relative biases of RN21, the settings of each kind of "
            "actuals by the position nearest their mean relative bias against the mean of the draw: the lower end "
            "(below $-\\delta/2$), the mean of the draw, or the upper end (above $\\delta/2$). These bounds were "
            "chosen after the estimates were seen. For msMAPE on the 11 settings whose actuals can be negative "
            "(the normal and Laplace settings, the uniform setting with $c = 1$ and the two bimodal settings), the plan computed the measure only on the draws "
            f"with no negative actual. For these, the counts and the map take the values of lab run {EXT_RUN} "
            "instead: the estimation repeated on the same draws with the formula of msMAPE applied to a negative "
            "actual as it stands, where $\\max\\{y, \\nu\\}$ is $\\nu$. Its table holds their values. That run is exploratory "
            "and outside the plan, and no claim rests on these values. Every other count is the same as from the "
            "planned estimates alone.")


def map_counts(run):
    out = {}
    with open(os.path.join(runs_dir, run, "results.csv"), newline="") as f:
        for r in csv.DictReader(f):
            cond = json.loads(r["conditions"])
            if cond.get("figure") == "where_selected" and cond.get("n") == 10000 and "kind" in cond:
                out.setdefault((cond["measure"], cond["kind"]), {})[r["variable"]] = int(float(r["value"]))
    return out


counts, planned = map_counts(MAP_RUN), map_counts(SIM_RUN)
# the run outside the plan changes the counts of msMAPE on symmetric settings and no other
assert set(counts) == set(planned)
assert {k for k in counts if counts[k] != planned[k]} == {(f"msMAPE (nu = {nu})", "symmetric") for nu in ("0.1", "0.5", "1")}
lower, mean, upper = MAP_VARS[1:]
kinds = ["right-skewed", "symmetric", "bimodal", "intermittent"]
ms = ["msMAPE (nu = 0.1)", "msMAPE (nu = 0.5)", "msMAPE (nu = 1)"]
# what the statement of C34 says, checked on the counts
assert all(counts[("RMSE", k)][mean] == counts[("RMSE", k)][MAP_VARS[0]] for k in kinds)
assert sum(counts[("RMSE", k)][MAP_VARS[0]] for k in kinds) == 56
assert all(counts[(m, k)][upper] == 0 for m in ("MAE", "MAPE") for k in kinds)
assert counts[("sMAPE", "right-skewed")][lower] == 11 and counts[("sMAPE", "right-skewed")][MAP_VARS[0]] == 12
assert counts[("sMAPE", "intermittent")][upper] == 24 and counts[("sMAPE", "intermittent")][MAP_VARS[0]] == 30
assert counts[("sMAPE", "symmetric")][lower] == 0 and counts[("sMAPE", "symmetric")][upper] == 5
assert [counts[(m, "intermittent")][lower] for m in ms] == [9, 14, 17]
assert [counts[(m, "intermittent")][upper] for m in ms] == [17, 8, 6]
e34 = evidence[claims["C34"]["support"][0]["evidence"]]
if not any(t["description"] == MAP_DESC for t in e34["tables"]):
    tid = f"T{max(int(t['id'][1:]) for t in e34['tables']) + 1}"
    rows = [{"id": f"r{i}", "label": [tex_value(m), k], "values": [v[x] for x in MAP_VARS]}
            for i, ((m, k), v) in enumerate(counts.items(), 1)]
    e34["tables"].append({"id": tid, "description": MAP_DESC, "conditions": {"$\\delta$": 0.05, "$n$": 10000},
                          "row_labels": ["measure", "kind of actuals"], "columns": MAP_VARS, "rows": rows})
    claims["C34"]["support"][0]["results"].append(f"{e34['id']}.{tid}")
    e34["lab_runs"] += [MAP_RUN, EXT_RUN]
    e34["description"] += MAP_NOTE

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

# 4b. the derivations -----------------------------------------------------------------------------------------------
# proofs.md is packaged with the entry; the evidence of each claim of the derivations names the result that derives it
PROOF_OF = {
    "C1": "Result 1.1", "C2": "Result 1.6", "C3": "Result 2.2", "C4": "Result 2.3", "C5": "Result 2.5",
    "C6": "Result 2.2", "C7": "Result 2.5", "C8": "Result 2.3", "C9": "Result 2.2", "C10": "Result 2.5",
    "C11": "Result 2.7", "C12": "Result 1.7", "C13": "Result 1.8", "C14": "Results 1.2 and 1.3", "C15": "Result 1.9",
    "C16": "Result 2.3", "C17": "Result 1.5", "C18": "Result 1.10", "C19": "Result 2.7", "C20": "Result 2.3",
    "C21": "Result 1.1", "C22": "Result 1.4", "C23": "Result 2.4", "C24": "Result 2.6", "C35": "Result 2.7",
}
proof_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proofs.md")
proof_uri = "files/proofs.md"
shutil.copyfile(proof_src, os.path.join(base, proof_uri))
pa = existing.get(proof_uri)
if pa is None:
    pa = {"id": f"A{next_id}", "kind": "proof", "uri": proof_uri}
    d["artefacts"].append(pa)
pa.update({
    "version": sha(os.path.join(base, proof_uri)), "licence": "CC-BY-4.0", "availability": {"level": "public"},
    "description": "The derivations of the study (revision 13): Results 1.1 to 1.10 and 2.1 to 2.7 with their proofs, "
                   "and Lemmas A to F. They were written in the exploration and revised after five checks by agents "
                   "that had not written them. No plan decided them as formal proofs: the claims they derive are "
                   "exploratory, and the lab runs show each numerically at chosen settings.",
})
seen_ev = set()
for cid, res in PROOF_OF.items():
    e = evidence[claims[cid]["support"][0]["evidence"]]
    assert e["id"] not in seen_ev, e["id"]
    seen_ev.add(e["id"])
    lead = f"Derived in {res} of {pa['id']}. The lab runs show it numerically at chosen settings. "
    if not e["description"].startswith("Derived in "):
        e["description"] = lead + e["description"]
# every evidence whose text names a result or a lemma of the derivations lists them
for e in d["evidence"]:
    if (e["id"] in seen_ev or re.search(r"Result \d|Lemma [A-F]", e["description"])) and pa["id"] not in e["artefacts"]:
        e["artefacts"].append(pa["id"])

# 5. sections (approved by the guarantor on 2026-12-17): theory first, then the simulations ------------------------------
SECTIONS = [
    ("The constrained target in general", ["C1", "C21", "C2", "C12"]),
    ("Right-skewed actuals", ["C3", "C4", "C5", "C19"]),
    ("Symmetric and uniform actuals", ["C6", "C7", "C35", "C8"]),
    ("Intermittent actuals", ["C9", "C10", "C11"]),
    ("The bias tolerance and penalised measures", ["C14", "C22", "C17", "C23", "C24"]),
    ("Forecast paths", ["C13", "C15", "C16"]),
    ("Selection on a grid of candidate forecasts", ["C18", "C20"]),
    ("Simulation: where each measure selects", ["C25", "C26", "C27", "C28", "C34"]),
    ("Simulation: the derivations checked on every draw", ["C29", "C30", "C31", "C32", "C33"]),
]
listed = [c for _, cs in SECTIONS for c in cs]
assert sorted(listed) == sorted(claims) and len(set(listed)) == len(listed), set(claims) ^ set(listed)
d["study"]["sections"] = [{"title": t, "claims": cs} for t, cs in SECTIONS]

# 6. contributions and highlights, with what a principal claim needs: what it is about, where it holds, and what limits
# it. The guarantor chose the highlights on 2026-12-18 ("New highlights: C1, C2, C21, C34, C10"); the same five claims,
# in that order, are the contributions. C11 keeps what was drafted for it. ------------------------------------------
CONTRIBUTIONS = ["C1", "C2", "C21", "C34", "C10"]
ONE = "one constant point forecast scored on actuals from one distribution with a finite positive mean"
NO_BOUND = ("bias tolerances below a bound that depends on the measure and the distribution; the claim gives no value "
            "for the bound")
ABOUT = {
    "C1": {"subject": "D9", "relation": "is the admissible forecast nearest to", "object": "D8", "comparator": None,
           "conditions": ["D5", "an expected measure with one local minimum"]},
    "C2": {"subject": "D9",
           "relation": "has the full size of the tolerance, and the sign opposite to the slope of the expected "
                       "measure at the mean, in its",
           "object": "D4", "comparator": None, "conditions": ["D5", "MAE, MAPE, sMAPE or msMAPE"]},
    "C21": {"subject": "D5", "relation": "regularises towards the mean of the actuals the minimiser of",
            "object": "D7", "comparator": None, "conditions": ["RMSE, MAE, MAPE, sMAPE or msMAPE"]},
    "C10": {"subject": "D9", "relation": "lies at the upper end of the admissible interval, with positive",
            "object": "D4", "comparator": None,
            "conditions": ["D5", "sMAPE", "intermittent actuals whose nonzero values all exceed the mean"]},
    "C11": {"subject": "D9",
            "relation": "takes the sign opposite to the sum of the slope of expected sMAPE at the mean and a positive "
                        "term from the zero actuals in its",
            "object": "D4", "comparator": None,
            "conditions": ["D5", "msMAPE with a constant no larger than the smallest nonzero actual",
                           "intermittent actuals"]},
    "C34": {"subject": "D12",
            "relation": "is nearest an end of the admissible interval that depends on the measure and on the kind of "
                        "actuals, by its mean",
            "object": "D4", "comparator": None, "conditions": ["D15", "D5", "10,000 actuals in a draw"]},
}
SCOPE = {
    "C1": {"data_type": ONE,
           "conditions": ["the expected measure is continuous, tends at infinity to its supremum and has exactly one "
                          "local minimum",
                          "MAE, and MAPE with finite $\\mathrm E[1/|y|]$: no further condition, their expected values "
                          "are convex"],
           "excludes": ["expected measures with several local minima, which sMAPE and msMAPE can have on mixtures",
                        "expected measures that exceed their limit at infinity, which msMAPE can with its formula "
                        "applied to actuals far below zero"]},
    "C2": {"data_type": ONE,
           "conditions": ["the actual equals its mean with probability 0",
                          "the slope of the expected measure at the mean is not zero",
                          "MAPE: $\\mathrm E[1/|y|]$ is finite", NO_BOUND],
           "excludes": ["actuals that equal their mean with positive probability, such as Poisson counts with an "
                        "integer mean",
                        "a zero slope at the mean, such as MAE on actuals whose mean is a median",
                        "tolerances at or above the bound"]},
    "C21": {"data_type": ONE,
            "conditions": ["the closed form of the constrained target needs an expected measure with one local "
                           "minimum; the bound $\\delta\\mu$ on its distance from the mean does not"],
            "excludes": ["for the closed form: expected measures with several local minima, which sMAPE and msMAPE "
                         "can have on mixtures"]},
    "C10": {"data_type": "one constant point forecast scored on intermittent actuals",
            "conditions": ["every nonzero actual is above the mean: $\\mu = p\\,\\mathrm E[Z] < z_{\\min}$",
                           NO_BOUND],
            "excludes": ["intermittent actuals with nonzero values at or below the mean, as when demand sizes start "
                         "at 1 and the mean demand per period is above 1",
                         "actuals without zeros ($p = 1$)"]},
    "C11": {"data_type": "one constant point forecast scored on intermittent actuals",
            "conditions": ["$\\nu \\le z_{\\min}$: no nonzero actual is below the constant of msMAPE",
                           "no nonzero actual equals the mean", "the sum is not zero", NO_BOUND],
            "excludes": ["a constant $\\nu$ above the smallest nonzero actual"]},
    "C34": {"setting": "a simulation: 1,000 draws of 10,000 independent actuals for each setting, the candidate "
                       "forecasts on a grid with spacing one thousandth of the setting mean",
            "conditions": ["$\\delta = 0.05$",
                           "a setting is classed by its mean relative bias over the draws, with bounds at "
                           "$\\pm\\delta/2$"],
            "excludes": ["the simulation's other tolerances (0.01, 0.025 and 0.1) and smaller numbers of actuals: "
                         "their estimates are in the tables and are not classed",
                         "MAPE on settings where an actual can be zero: it has no value there"]},
}
DERIVED = [f"C{i}" for i in range(1, 25)] + ["C35"]
NEW_LIMITATIONS = [
    {"category": "sampling",
     "statement": "The claim is stated for every distribution that meets its conditions. That generality rests on a "
                  "written derivation, the proof document of the claimset. Independent AI checkers checked its "
                  "revisions 1, 2, 3 and 7, and the supervisor checked revision 8. The two results added in revision 9, "
                  "on weighted quantiles, were checked numerically only. An independent AI checker checked the "
                  "extension of msMAPE to negative actuals in revision 12, and revision 13 has its corrections. No "
                  "proof assistant checked any of it. The "
                  "lab runs compute the claim at a few distributions chosen by the authors. They are exploration: "
                  "no test of the claim was planned in advance. An error in the derivation could leave distributions "
                  "within the claim's conditions for which the claim fails. The simulation's planned checks, on "
                  "28,000 draws from its 56 distributions, found no failing comparison.",
     "affects": DERIVED, "impact": "reduces_transferability", "mitigation": "partial", "mitigation_evidence": "E29"},
    {"category": "other",
     "statement": "The claim holds for bias tolerances below a bound and gives no value for the bound, which depends "
                  "on the measure and on the distribution of the actuals. A reader cannot tell from the claim whether "
                  "a tolerance used in practice, such as 0.05, is small enough for their actuals. The simulation "
                  "reports where each measure selects at tolerances from 0.01 to 0.1 on 56 distributions.",
     "affects": ["C2", "C5", "C7", "C9", "C10", "C11", "C19", "C35"], "impact": "reduces_transferability",
     "mitigation": "partial", "mitigation_evidence": "E34"},
    {"category": "analytic_flexibility",
     "statement": "The bounds that class a setting, half the tolerance on either side of the mean of the draw, were "
                  "chosen after the estimates were seen. The plan fixed the estimates and no classing of them. Other "
                  "bounds would move some settings from one class to another. The table of mean relative biases "
                  "gives the value of every setting, so a reader can apply other bounds.",
     "affects": ["C34"], "impact": "could_bias_magnitude", "mitigation": "partial", "mitigation_evidence": "E34"},
    {"category": "measurement",
     "statement": "A setting is classed by the mean relative bias of the selected forecast over 1,000 draws. A mean "
                  "near zero can come from draws that select near the mean, or from draws split between the two "
                  "ends: the class does not tell these apart. The table of the shares of draws at each position "
                  "does.",
     "affects": ["C34"], "impact": "could_bias_magnitude", "mitigation": "partial", "mitigation_evidence": "E34"},
]
KEYWORDS = ["forecast evaluation", "error measures", "forecast bias", "bias tolerance", "sMAPE", "msMAPE", "MAPE",
            "intermittent demand"]
assert set(CONTRIBUTIONS) <= set(ABOUT) and set(ABOUT) == set(SCOPE)
for cid in ABOUT:
    for ref in [ABOUT[cid]["subject"], ABOUT[cid]["object"], *ABOUT[cid]["conditions"]]:
        if re.fullmatch(r"D\d+", ref):  # every definition a claim is about is marked in its statement
            assert f"[[{ref}:" in claims[cid]["statement"], (cid, ref)
    claims[cid]["about"] = ABOUT[cid]
    claims[cid]["scope"] = SCOPE[cid]
d["study"]["contributions"] = CONTRIBUTIONS
d["study"]["highlights"] = CONTRIBUTIONS
d["study"].setdefault("classification", {})["keywords"] = KEYWORDS
lims = d.setdefault("limitations", [])
for lim in NEW_LIMITATIONS:
    if not any(x["statement"] == lim["statement"] for x in lims):
        lims.append({"id": f"L{len(lims) + 1}", **lim})

# 7. the second model: the export dates every model from the start of the agent's work; the session was switched to
# the second one on 2026-12-17 (lab note NT44, on the corrected actor record) ----------------------------------------
second = [m for m in d["models"] if m["name"] == "Claude Fable"]
assert len(second) == 1 and len(d["models"]) == 2, d["models"]
second[0]["accessed"] = "2026-12-17"

json.dump(d, open(draft_path, "w"), ensure_ascii=False, indent=1)
