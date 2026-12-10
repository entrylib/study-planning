# Independent check 3 of `proofs.md`: H1, H14, H16, H17 and H33

Report of the third independent checker, a fresh agent with no access to the reports of checks 1 and 2 or to the lab
notes, saved verbatim by the supervising agent. It checks `proofs.md` at commit 6ad1f94, only for what changed since check
2: the corrected H1 (record event H30), H14 (H31) and H16 (H32), the proof of H17, and the new H33 (R10), with the
captured claims SR16 to SR20 of entrylib:2026.000023@v1. The scripts it names are in this folder; `run.sh` reruns them.

## 1. Verdicts

| Hypothesis | Derivation | Verdict | Why |
|---|---|---|---|
| H1 | R1, Lemma E, §0 (continuity at 0) | holds | Lemma E and R1 are correct. The MAE/MAPE clause follows from convexity plus attainment of the minimum, and stays true with negative actuals. |
| H14 | R7, (b), (c) | holds | The KKT argument is correct when every forecast is positive. MAE level $(1-\kappa)/2$; MAPE level $\tfrac12(1-\kappa/e_t)$. "Differ exactly when $\kappa\ne0$ and the $e_t$ differ" is right. |
| H16 | R8 (b) | holds | With no atom at the forecast, $L'=\bar a(2Q(f)-1)$. Setting this to $-\kappa$ gives the level. It needs only Lemma A (1) and R7. |
| H17 | R8 (c), "Every forecast is positive", R7 | gap (minor; the conclusion is true) | The right derivative $-e_{t_0}$ at a forecast of 0 is justified only when $\operatorname{ess\,inf} y_{t_0}>0$. For gamma, lognormal and other actuals with infimum 0, the stated reason gives nothing. |
| H33 | R10 (with R9, C2, C10) | false as written for a coarse or one-sided grid; holds with one added condition | Nothing guarantees that the random interval $I$ contains a grid point. R10 assumes it through "as in R9", but never shows it has probability tending to 1. The bound "$-\delta$ up to $h/\bar y$" also needs grid points below $I$. |

## 2. Details for the verdicts that are not "holds"

**H17.** The bullet says: "For $g \le \operatorname{ess\,inf} y_{t_0}$ the MAPE term is $(y-g)/y$, so the right derivative is $-e_{t_0}$." When $\operatorname{ess\,inf} y=0$ this covers only $g=0$, so it gives no derivative. That is the usual case (gamma, lognormal, inverse Gaussian).

The conclusion is still true. Here is the computation:
$$\frac{L(g)-L(0)}{g}=-e+\mathrm E\Big[\mathbf 1\{y\le g\}\frac{2(g-y)}{gy}\Big].$$
The second term lies in $[0,\,2\mathrm E[\mathbf 1\{y\le g\}/y]]$, which tends to 0 by dominated convergence.

Smallest fix: say that Lemma A (1) holds at $f=0$ for MAPE. Its bound $1/|y|$ does not depend on $f_0>0$. With $y>0$, this gives $L'_{+}(0)=\mathrm E[\operatorname{sgn}^+_0(y)/y]=-\mathrm E[1/y]$.

The rest of R8 (c) is correct:
- The upper-active argument: $G_s(f_s)=0$ gives $y_s>f_s$ almost surely, so $e_sf_s<1$, so $\sum e_tf_t<n$.
- The case $\delta=0$.
- The reuse of R7 with $e$ in place of $\mathbf 1$.
- The harmonic mean is below $\mu$ by strict Jensen for non-constant $y>0$.

**H33.** Two problems with the grid.

(i) If $h>2\delta\mu$, $I$ may contain no grid point, and then there is no selected forecast.
- Counterexample: normal actuals with $\mu=100$, $c=0.5$; $\delta=0.1$; grid $50+100\mathbb Z$.
- Here $I\approx[90,110]$ contains no grid point with probability tending to 1.
- Simulated: $I$ was empty in 100% of test sets at $n=100$, 1000 and 10000.

(ii) If the grid is finite and starts inside $I$, its smallest point in $I$ can be far from $\bar y(1-\delta)$, so "$-\delta$ up to $h/\bar y$" fails.

Smallest fix: add to H33 and R10 that the grid is a lattice $\{a+kh\}$ (or covers $[\mu(1-\delta)-h,\ \mu(1+\delta)]$) with $h<2\delta\mu$. Then:
- The length $2\delta\bar y\to2\delta\mu>h$ almost surely, so $\mathrm P(I\cap\text{grid}\ne\emptyset)\to1$.
- For the smallest grid point $g$ in $I$, $g-h\notin I$, so $g<\bar y(1-\delta)+h$.

Alternatively, state the conclusion only on the event that $I$ contains a grid point.

The rest of R10 checks out:
- $f_1=\mu(1-\delta)/2$ and $f_2=f_1/2$ are fixed and positive.
- The convexity step from C10 is right, including $x=f_1$.
- A convex function on $\mathbb R$ is strictly increasing to the right of its compact set of minimisers.
- The SLLN step and the intersection of the two events are right.
- The listed families do have $\mathrm E[1/|y|]=\infty$ and $\mathrm P(y=0)=0$: density positive at 0, uniform with $\alpha=c\sqrt3\ge1$, gamma with shape $1/c^2\le1$.

A remark, not a defect: the limit is extremely slow at small CV. For normal actuals with $c=0.25$ and $\delta=0.1$, the share of test sets selecting the smallest point was 0.175, 0.02 and 0.015 at $n=10^2$, $10^3$, $10^4$. It falls with $n$ before it can rise. A rough heuristic: the weight near 0, about $2p(0)\,n\ln n$, overtakes $n\,\mathrm E[1/y;\,y>f_1]$ only when $\ln n\approx10^3$. That is consistent with the C9 remark in proofs.md.

## 3. Cited claims and lemma steps

- **C2 (SR17)** matches R10's use: outcomes of either sign, $\mathrm P(Y=0)=0$, $\mathrm E[1/|Y|]=\infty$, a fixed pair $0<f_2<f_1$, and independent outcomes (copies). I re-derived it:
  - $D\ge-(f_1-f_2)/f_1$.
  - $D=(f_1-f_2)/|Y|$ for $Y<f_2$, so $\mathrm E D^+=\infty$.
  - The SLLN then gives $\bar D\to+\infty$.
- **C10 (SR20):** the test-set MAPE is convex on $\mathbb R$ for nonzero outcomes, which hold almost surely. The use is correct.
- **C1, Lemma A's sentence "MAPE's target is exactly the set of medians of $G$":** C1's forecasts range over $\mathbb R$ (D2), but proofs.md's targets are over $f\ge0$. If the weighted median is negative, the two differ.
  - Example: $y=-1$ or $10$ with probability 1/2 each, so $\mu=4.5$. The weighted median is $-1$; the target over $f\ge0$ is 0.
  - This does not affect H1 (the clip is $\mu(1-\delta)$ under either reading, checked numerically) or H14/H16 (they concern positive forecasts).
  - Fix: add "when a weighted median is $\ge0$", or "the target is the weighted medians, projected onto $[0,\infty)$".
- **C3, C4, C5, C9:** not used in any derivation of the five hypotheses.
- **Lemma A:**
  - (1): the term derivatives, the bounds ($1/(2f_0)$ for sMAPE, $2/\nu$ for msMAPE) and the jump $2a_M(f,f)\mathrm P(y=f)$ are correct.
  - (1) and (3) are stated only for $f>0$. That is the H17 gap.
- **Lemma E:** both halves are correct. The left-side minimiser $x_0<b$ is a local minimum on $[0,\infty)$, including $x_0=0$; the right-side interior minimiser is $>a\ge m$.
- **Lemma F:** the proof is correct, but none of the five derivations uses it (R2 does).
- **Wording nit (H14):** H14 states the moment condition only for MAPE. RMSE also needs $\mathrm E[y_t^2]<\infty$, and msMAPE needs $y_t\ge0$; both are left to §0's conventions. R7 (b) and (c) say "continuous $F_t$", but the proof needs only $\mathrm P(y_t=f_t)=0$, which is what H14 states.

## 4. Scripts (in this folder; written by the checker in the session scratchpad, copied here; run with `python3 -I`)

- `h14_h16_paths.py`: solves the average-bias-constrained path problem with SLSQP for three gamma periods, under MAE, MAPE and sMAPE, with the constraint binding at 0.95 and at 1.02 of $\sum\mu_t$.
  - The derivatives are equal across periods, for example MAPE 0.01544 in all three.
  - MAE: $F_t(f_t)=0.54572=(1-\kappa)/2$ in every period.
  - MAPE: $G_t(f_t)=(0.65441, 0.62353, 0.84743)$, equal to the predicted $\tfrac12(1-\kappa/e_t)$.
  - sMAPE: the weighted levels $Q_t(f_t)=(0.5152, 0.51002, 0.53991)$ match the predicted values.
- `r7_boundary.py`: brute-force search of the "forecast at 0" MAE example.
  - $\mu=(2.775, 15)$, upper bound 19.5525.
  - The best grid value is 10.405 at $(0, 19.55)$; the value at $(0, 19.5525)$ is 10.404, confirming the paragraph.
- `h17_pctbias.py`:
  - The right difference quotient of expected MAPE at 0 tends to $-\mathrm E[1/y]$ for gamma with $k=3$ ($-0.05$), $k=1.5$ ($-0.1999$) and $k=1.1$ (slowly), and for the lognormal ($-1.648721$). The conclusion holds even though ess inf is 0.
  - The percentage-bias-constrained path, started with one forecast at 0, ends with all forecasts positive and a common level: $G_t(f_t)=0.56377$ at $\delta=0.05$, and 0.59301 at $\delta=0$.
  - The harmonic means are below the means.
- `h33_grid.py`: simulation of R10's selection.
  - Coarse grid $50+100\mathbb Z$ (normal, $\mu=100$, $c=0.5$): $I$ is empty in 100% of test sets.
  - Grid $\mathbb Z$: the smallest point in $I$ is selected in 100% of test sets for normal $c=1$ and exponential actuals at $n\ge100$, but in only 17.5%, 2% and 1.5% at $n=10^2$, $10^3$, $10^4$ for normal $c=0.25$ (slow limit).
- `h1_mape_negative.py`: for $y\in\{-1,10\}$, the argmin over $\mathbb R$ is $-1$ and over $f\ge0$ is 0. The constrained target equals $\operatorname{clip}$ for $\delta=0.1$, 0.5 and 0.9 (4.05, 2.25, 0.45).
