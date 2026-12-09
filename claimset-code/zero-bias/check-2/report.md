# Independent check 2 of `proofs.md` (revision 2) against H1 to H19 and H29

Report of the second independent checker, a fresh agent with no access to check 1's report, saved verbatim by the
supervising agent. It checks `proofs.md` at commit dfc32cf. The scripts it names are in this folder; `run.sh` reruns
them.

## 1. Verdicts

| H | derivation | verdict |
|---|---|---|
| H1 | R1, Lemma E | **gap** (minor): the MAE/MAPE clause has no finiteness condition |
| H2 | R2, Lemmas A, F | holds. Lemma F's proof has an endpoint gap that does not affect R2. |
| H3 | R3, Lemma B | holds |
| H4 | R3, Lemma B | holds |
| H5 | R3, Lemma B | holds |
| H6 | R4 | holds |
| H7 | R4, Lemma C | holds |
| H8 | R4 | holds |
| H9 | R5 | holds |
| H10 | R5 | holds |
| H11 | R5 | holds |
| H12 | Lemma D | holds |
| H13 | R6 | holds. It presupposes that $L_M'(\mu)$ exists, under R2's conditions. |
| H14 | R7 | **gap**: the MAE and MAPE clauses need the positive-forecast condition of the first clause |
| H15 | R8 | holds |
| H16 | R8 (b) | **false as written**: $f_t>0$ is missing. Counterexample below. |
| H17 | R8 (c) | **gap** (fillable): positivity of the local minimum is used but not shown. It is true; proof below. |
| H18 | R8 (d) | holds (example recomputed exactly) |
| H19 | R9 | holds |
| H29 | R3, Lemma D (3) | holds |

What I checked and found correct:
- **Lemma A:** the derivative and bound computations, including $2y/(y+g)^2\le 1/(2g)$ and the msMAPE bound $2/\nu$.
- **Lemma B:** the integrand bound, and $r(t)=e^t$, $\exp\{2k(\sinh t-t)\}$ and $e^t$ for the three families.
- **Lemma C:** the difference is $-2u^3$.
- **Lemma D (3):** the factorisation $(y-\nu)(y^2+2(\mu+\nu)y-\mu^2)$ and $(3\nu-\mu)(\nu+\mu)$.
- **Lemma E:** both halves.
- **R2:** the limit argument.
- **R3 and R8 (c):** the lognormal, gamma and inverse Gaussian formulas (median, MAPE target, $\mathrm E[1/y]$, harmonic means).
- **R4:** the uniform $G$, $G(\mu)>1/2$ and the target $\mu\sqrt{1-3c^2}$.
- **R5:** the MAE, sMAPE and msMAPE derivatives.
- **R6:** the remainder bounds.
- **R7:** the feasible-direction argument and sufficiency.
- **R8:** the duality and the pinball identity ($|u|-\kappa u=2\rho_{(1-\kappa)/2}(u)$).
- **R9:** the convexity step.

Numerical cross-checks agree:
- **Lemma D table:** recomputed. Gamma $1.03\cdot10^{-7}$, 0.00995, 0.102, 0.247, 0.496. Lognormal $9.3\cdot10^{-22}$, $1.6\cdot10^{-7}$, $1.1\cdot10^{-4}$, 0.0014, 0.011. Inverse Gaussian $3\cdot10^{-87}$, $4\cdot10^{-23}$, $4\cdot10^{-11}$, $7\cdot10^{-7}$, $9.6\cdot10^{-4}$.
- **Signs at the mean:** sMAPE is positive for all three families at CV 0.5 to 3, and msMAPE is at least sMAPE for $\nu=1$ and $\nu=\mu/3$. sMAPE is negative for the normal at CV 0.2 to 10.
- **R5:** the msMAPE formula matches finite differences.

## 2. Hypotheses that are not "holds"

### H1: gap (minor)
- **Main clause:** correct. Lemma E gives unimodality, and R1 does the rest.
- **What is missing:** the clause "for MAE and MAPE, whose expected values are convex, the same holds" has no finiteness condition. R1 assumes "$L_M$ finite on $[0,\infty)$".
- **Where it bites:** for MAPE with $\mathrm E[1/|y|]=\infty$ (for example gamma with $c\ge1$, or a density positive at 0), $L(f)=\infty$ for every $f>0$. The target is then 0 (SR8 (c)), and "is a constrained target" holds only vacuously, because every point of $A_\delta$ ties at $\infty$. With $\mathrm P(y=0)>0$, MAPE is undefined.
- **Fix:** add "with $\mathrm E[1/|y|]<\infty$ for MAPE" (as H2 and H15 do), or "where $L_M$ is finite".

### H14: gap (scope of the condition)
- **What R7 shows:** the derivative identity is proved only at local minima with every $f^\circ_t>0$. H14 states it there.
- **What is missing:** the next clause, "under MAE the constrained target is a path of quantiles at one common level", repeats no condition. Read on its own, it is false when a forecast sits at the boundary $f_t=0$. MAE allows negative actuals with $\mu_t>0$.
- **Counterexample** (`h16_boundary.py`, exact piecewise-linear $L_{\mathrm{MAE}}$):
  - $y_1\sim0.7\,U[-1,-0.5]+0.3\,U[10,12]$, with $\mu_1=2.775$ and $\mathrm P(y_1=0)=0$.
  - $y_2\sim0.3\,U[0,2]+0.7\,U[20,22]$, with $\mu_2=15$.
  - $\delta=0.1$.
  - The constrained target path is $(0,\;19.5525)$, with the upper side active.
  - $F_1(0)=0.70$ but $F_2(19.5525)=0.30$, so $\kappa=0.4$.
  - It is the global optimum because the problem is convex and the boundary KKT condition $L'_{1,+}(0)+\kappa=0.8\ge0$ holds.
  - So the levels differ.
- **Fix:** put the conditions ($f_t>0$, $\mathrm P(y_t=f_t)=0$) in front of the MAE and MAPE clauses, or say "at such a constrained target".

### H16: false as written
- **What is missing:** H16 requires only $\mathrm P(y_t=f_t)=0$ and $0<\mathrm E[a_M]<\infty$. R8 (b) silently inherits "$f^\circ_t>0$" from R7, and H16 drops it.
- **Counterexample:** the one under H14 (MAE, $a=1$, $\mathrm E[a]=1$, $\mathrm P(y_1=0)=0$). Period 1's forecast is 0, but the level $\tfrac12(1-\kappa)=0.3$ quantile of $y_1$ is $-0.786$. $F_1(0)=0.7$, not 0.3.
- **Fix:** add "with positive forecasts $f_t$".
- **Minor wording:** "the quantile" should be "a quantile", because the weighted distribution function can be flat at $f_t$.

### H17: gap (fillable; the statement is true)
- **What the proof assumes:** R8 (c) applies "the argument of R7", which needs every $f_t>0$. H17 claims the result for *every* local minimum, and positivity is neither assumed nor shown.
- **It holds automatically for positive actuals with continuous $G_t$.** Suppose a local minimum has $f_{t_0}=0$. Then $L'_{t_0,+}(0)=-e_{t_0}<0$.
  - If the upper side is not active, raising $f_{t_0}$ is feasible and lowers $\mathcal L$, which is a contradiction.
  - If the upper side is active, take $s$ with $f_s>0$. The direction $e_{t_0}/e_{t_0}-e_s/e_s$ keeps $\sum_t e_tf_t$ fixed and has derivative $-2G_s(f_s)$, so every positive $f_s$ has $G_s(f_s)=0$. That means $f_s\le\operatorname{ess\,inf}y_s$, so $e_sf_s<1$. Then $\sum_t e_tf_t<n\le n(1+\delta)$, so the upper side is not active, which is a contradiction.
  - The case $\delta=0$ is handled the same way.
- **Fix:** add this paragraph.

## 3. Problems in the lemmas, citations and notation

### Lemmas and supporting text
- **Lemma F** states "one-sided derivatives at every interior point". The proof uses "The right derivative at $a$ is positive" and the left derivative at $x_0\le b$, and either may be an endpoint of $J$.
  - The lemma is still true: apply the argument to interior points, then extend to the endpoints by continuity.
  - In R2, Lemma A supplies one-sided derivatives at the endpoints as well, so R2 is unaffected.
- **R2 remark is wrong for MAPE.** "Poisson(4) has $F(4)=0.63$, yet its mean 4 … is the constrained target of every measure (RN3)." Poisson(4) has $\mathrm P(y=0)=e^{-4}=0.018$, so MAPE is infinite or undefined for every forecast (SR8 (c)).
  - For MAE, sMAPE and msMAPE ($\nu=0.5$ and 1), I confirmed that 4 is the constrained target for $\delta$ from 0.01 to 0.9 (`poisson_remark.py`).
  - Fix: "every measure except MAPE".
- **R3 claim not supported:** "So for the lognormal, the tolerances used in full by MAE, MAPE and sMAPE grow with $c$."
  - For sMAPE, C5 (SR15) gives only that the median is the unique global minimiser. It does not give that $L_{\mathrm{sMAPE}}$ is monotone on $[\text{median},\mu]$.
  - So "used in full up to $1-\text{median}/\mu$" is not shown for sMAPE; R2 gives only small $\delta$.
  - H5 is not affected.
- **R5 bullet:** "With $p=1$ and $\nu\le z_{\min}$, msMAPE is sMAPE." R5 assumes $0<p<1$, so this case lies outside its own setting.
- **Summary table:** the msMAPE intermittent cell ("sign of R5's sum") omits R5's condition $\nu\le z_{\min}$.
- **R8 converse:** $\delta'=|f_\lambda-\mu|/\mu$ can be $\ge 1$, which is outside the stated range $\delta\in[0,1)$. It is harmless because forecasts are $\ge0$, but the range should be stated.
- **H13 and R6 presuppose that $L_M'(\mu)$ exists.** That needs $\mathrm P(y=\mu)=0$, and $\mathrm E[1/|y|]<\infty$ for MAPE. H13 does not repeat these conditions.
  - The "$o(\delta)$" clause needs only differentiability at $\mu$, which is weaker than what R6's proof uses.

### Citations
These all check out against what the cited text says, under its conditions:
- C4 (SR7) for the first-order condition and the $w$-weighted median;
- C5 (SR15) for the lognormal sMAPE target;
- C8 (c) (SR8) for the MAPE target and for infinite MAPE when $\mathrm E[1/y]=\infty$;
- C20 (a) and (c) (SR9);
- C27 (SR10);
- 000008 C32 (SR11, "median of order $-1$");
- Boyd and Vandenberghe 5.2.3 (Slater, strong duality, dual attainment for a finite optimum) and 5.5.2 (a primal optimum minimises the Lagrangian at $\lambda^*$). Slater holds at $f=\mu>0$, in the interior of the domain $[0,\infty)$.

Caveats:
- **SR8 is stated "for a positive random actual $y$"**, yet R5 and Lemma A cite its clause (c) for the case $\mathrm P(y=0)>0$. The source says it, but under a contradictory preamble.
- **SR4's formula is malformed in the source:** $\frac{\frac{100}{n}\sum_t|y_t-f|}{|y_t|}$ puts $|y_t|$ outside the sum. §0's $L_{\mathrm{MAPE}}$ uses the correct form.

### Notation inconsistencies (§0 says "One symbol for one idea")
- **$A$** names both the admissible interval $A_\delta$ and the expected weight $A_M(f)$, $A_{M,t}$.
- **$c$** is reserved for the coefficient of variation, but R9 uses "$c\in C$" for a point. **$C$** is $\sum_t\mu_t$ in R7 and the set of minimisers in R9.
- **Lagrange multiplier:** §0 reserves $\kappa$ for "the Lagrange multiplier of a constraint on the bias" and $\lambda$ for a penalty weight. R8 uses $\lambda^*$ as the Lagrange multiplier of the relative-bias constraint.
- **$\tau_M$** is introduced in Lemma A's proof and never used.
- **$f^*$** in R6 drops the subscript $M$ and the argument $\delta$.
- **MAPE in H14 and R7 (c):** they write $\mathrm E[1/y_t]$ and $G_t$, which are defined for positive actuals, while $L_{\mathrm{MAPE}}$ is defined with $|y|$. Positivity should be stated, or $\mathrm E[1/|y_t|]$ used.

## 4. Scripts
In this folder (written by the checker in the session scratchpad, copied here):
- `r8d_example.py`: the H18 example with exact antiderivatives. Gives $\mu=5.05$, $L'(\mu)=-0.00971$, local minima 1.028 ($L=0.3807$) and 9.581 ($L=0.4594$), $L$ strictly decreasing on $A_{0.1}$, $f^*=5.555$ and $\lambda^*=0.05863$. The penalised measure is 0.5163 at $f^*$ and 0.4274 at 1.032. Only $\lambda^*$ needs checking, because $f^*$ is not stationary for any other $\lambda$.
- `lemmaD_table.py`: recomputes $\mathrm P(y<1)$ for the Lemma D table.
- `poisson_remark.py`: the Poisson(4) constrained targets, and $\mathrm P(y=0)$.
- `h16_boundary.py`: the counterexample to H16 and to the stand-alone MAE clause of H14.
- `signs_check.py`: derivatives at $\mu$ by quadrature and finite differences, for R3, Lemma D (3), R4 and R5.
