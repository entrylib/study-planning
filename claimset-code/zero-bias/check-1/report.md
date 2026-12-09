# Independent check 1 of proofs.md (study zero-bias)

Checker: a fresh agent that saw none of the study's conversation. It was given proofs.md (commit d59e2c2 of claude/zero-bias),
the hypothesis statements H1 to H19, the texts of the cited sources SR1 to SR11 and a map from hypotheses to derivations.
Its environment refused it a file write, so the report below is the text it returned, saved here by the study's agent.
Its scripts are in this folder; `run.sh` reruns them. They use exact sums and quadrature, not sampling.

## Verdicts

| H | derivation | verdict |
|---|---|---|
| H1 | R1 | gap |
| H2 | R2 | holds for the main claim; gap (minor) in the RMSE clause |
| H3 | R3, Lemma B | holds |
| H4 | R3, Lemma B | holds |
| H5 | R3, Lemma B | holds |
| H6 | R4 | holds (wording) |
| H7 | R4, Lemma C | holds |
| H8 | R4 | holds |
| H9 | R5 | holds |
| H10 | R5 | holds |
| H11 | R5 | gap (minor) |
| H12 | Lemma D | holds |
| H13 | R6 | false as written (a condition is missing) |
| H14 | R7 | false as written in its last clause; gap elsewhere |
| H15 | R8 | gap |
| H16 | R8 (b) | gap |
| H17 | R8 (c) | gap (minor) |
| H18 | R8 (d) | gap: the statement is true, but the proof gives no example (one is given below) |
| H19 | R9 | false as written (ties, zero actuals, empty grid) |

## H1 (R1): gap

- R1 assumes unimodality: "$L_M$ nonincreasing on $(0, m_M]$, nondecreasing on $[m_M, \infty)$". H1 assumes only "a single
  local minimum". These are not the same, and the derivations never show that one implies the other. Whether they agree
  depends on the domain of forecasts, which is never fixed. R1 uses $(0,\infty)$, TM14 says "over all forecasts", and the
  msMAPE term is defined for $f \ge 0$.
- Counterexample on $(0,\infty)$ (`h1_msmape.py`). Take msMAPE with $\nu = 1$, $y = 0$ with probability 0.9 and $y = 100$
  with probability 0.1, so $\mu = 10$.
  - On $(0,\infty)$, $L_\nu$ increases up to a local maximum at $f \approx 25.66$, decreases to its only local minimum at
    $f = 100$, then increases.
  - For $\delta = 0.1, 0.5, 0.9$ the minimiser over $A_\delta$ is $\mu(1-\delta)$, which is 9, 5 and 1. The clip of the single
    local minimum is $\mu(1+\delta)$, which is 11, 15 and 19.
  - The infimum ($0.1$, as $f \to 0^+$) is not attained on $(0,\infty)$, so "its target" does not exist there.
  - On $[0,\infty)$, $f = 0$ is a second (boundary) local minimum. The premise of H1 then fails, and the conclusion happens
    to hold with target 0.
- For sMAPE (with $L \le 1$ and $L \to 1$ at both $0^+$ and $\infty$), and for msMAPE on $[0,\infty)$, continuity plus "single
  local minimum" does give unimodality. That argument is not in the text.
- Fix: state H1 with R1's unimodality hypothesis, or fix the domain as $[0,\infty)$ and add the continuity and boundary
  argument above.
- The $\delta = 0$ clause is trivial, since $A_0 = \{\mu\}$. For MAPE with $\mathrm P(y=0) > 0$, $L$ is undefined (C8 (c)), so
  "minimises" has no meaning there.
- "Moved to the nearest end" assumes a unique target. For MAE with a flat median interval R1 picks "the minimiser nearest
  to $A_\delta$", which H1 does not say.

## H2 (R2): holds for the main claim; gap (minor) in the RMSE clause

- The proof is correct. Continuity of $L'$ at $\mu$ with $L'(\mu) \ne 0$ gives a neighbourhood where the sign is constant,
  so $L$ is strictly monotone on $A_\delta$ once $\delta\mu \le \eta$.
- "Continuously differentiable at the mean" must be read as "differentiable near $\mu$ with $L'$ continuous at $\mu$". That
  reading is needed and is sufficient. Differentiability at $\mu$ alone is not enough, because an oscillating derivative can
  give an interior minimiser.
- RMSE clause: $L_{\mathrm{RMSE}}$ is finite only when $\mathrm E[y^2] < \infty$. The standing assumptions give only a finite
  $\mu$. Lemma A (1) states the condition, but R1's RMSE bullet and H2 omit it. With $\mathrm E[y^2] = \infty$, every
  admissible forecast has $L = \infty$, so under TM15 every one of them is a constrained target. C8 (a) ranks forecasts by
  differences instead, but that is not TM15's definition.
- R2's converse, "for MAE exactly when $F(\mu) = 1/2$", is not part of H2, but it is false without $\mathrm P(y = \mu) = 0$.
  Take Poisson(4), one of the exploration settings. There $F(4) = 0.629 \ne 1/2$, yet $\mu = 4$ is the median and minimises
  $L_{\mathrm{MAE}}$ over every $A_\delta$. The sentence sits under R2's differentiability assumption, which an atom at $\mu$
  violates, but the text should say so.

## H3 (R3, Lemma B): holds

- Lemma B with $\omega = 1$ gives $F(\mu) > 1/2$, so the median is below $\mu$.
- The density is positive on $(0,\infty)$, so $2F - 1 > 0$ above the median. The minimiser over $A_\delta$ is therefore the
  left end, and it is unique.
- The three ratios $r(t)$ of Lemma B check out: $e^t$, $\exp\{2k(\sinh t - t)\}$ and $e^t$. The inverse Gaussian steps are
  correct: $(x-1)^2/x = 2\cosh z - 2$, and the Jacobian is $e^{-z/2}$.
- Numerically, $L'(\mu) > 0$ for all three families at CV from 0.1 to 4 (`signs.py`).

## H4 (R3): holds

- $\mathrm E[1/y] < \infty$ for the lognormal and the inverse Gaussian, and for the gamma exactly when $k > 1$, that is
  $c < 1$.
- Lemma B with $\omega = e^{-z}$ gives $G(\mu) > 1/2$. $G$ is strictly increasing, which gives uniqueness.
- The closed forms check out: lognormal median $\mu(1+c^2)^{-1/2}$, lognormal MAPE target $\mu(1+c^2)^{-3/2}$, and the
  gamma's $1/y$-weighted law has shape $k-1$.

## H5 (R3): holds

- $w(y,\mu) = (4\mu)^{-1}\operatorname{sech}^2(z/2)$ is correct. $\omega = \operatorname{sech}^2(z/2)$ is even, positive and
  bounded, so Lemma B gives $L'(\mu) > 0$.
- The laws are continuous, so $L$ is $C^1$ and R2 applies.
- Numerically positive for all three families at CV from 0.1 to 4 (`signs.py`).

## H6 (R4): holds (wording)

- The proof is correct. "Positive density at $\mu$" means nothing for a density defined only almost everywhere. What is
  needed is $F(\mu-\varepsilon) < 1/2 < F(\mu+\varepsilon)$ for every $\varepsilon > 0$.

## H7 (R4, Lemma C): holds

- Lemma C is correct: $(\mu-u)(2\mu+u)^2 - (\mu+u)(2\mu-u)^2 = -2u^3$.
- The symmetry step is correct, and $\mathrm P(U > 0) = 1/2$ makes the inequality strict.
- Actuals at or below 0 contribute nothing (C27), and $L$ is $C^1$, so R2 applies.
- Numerically, $L'(\mu) < 0$ for normal, Laplace, logistic and uniform actuals at CV 0.05, 0.3, 1, 3 and 10.

## H8 (R4): holds

- $a = c\sqrt3$ and the formula for $G$ are correct. $G(\mu) > 1/2$ holds exactly when $1/(1-a) > 1+a$.
- The target is $m = \mu\sqrt{1-3c^2}$, and it is unique.
- The summary table entry "uniform: $\mu(1-\delta)$" omits the conditions $c < 1/\sqrt3$ and $\delta \le 1-\sqrt{1-3c^2}$.

## H9 (R5): holds

- On $(0, z_{\min})$, $F \equiv 1-p$ and there are no atoms, so $L$ is linear there with slope $1-2p$.
- $0 < p < 1$ is implied by $0 < \mu < z_{\min}$.
- The branch $p > 1/2$ needs $\mathrm E[Z] < 2z_{\min}$, which the text does not say.
- The exploration settings ($p = 0.3, 0.7$, $Z = 1 + \text{Poisson}(3)$) give $\mu = 1.2$ and $2.8$, both above
  $z_{\min} = 1$. So `explore.py` never exercises the $\mu < z_{\min}$ claims of R5, despite the line "every formula is
  checked numerically".

## H10 (R5): holds

- $L'(\mu) = -2p\,\mathrm E[w(Z,\mu)] < 0$, and $L$ is $C^1$ (indeed strictly decreasing) on $(0, z_{\min}]$.

## H11 (R5): gap (minor)

- The formula for $L_\nu'(\mu)$ is correct when $\nu \le z_{\min}$.
- H11 does not assume $\mu < z_{\min}$, so $Z$ may have atoms near $\mu$. $\mathrm P(Z = \mu) = 0$ does not rule out atoms
  that accumulate at $\mu$ (for example atoms on the rationals). Then $L$ is not $C^1$ near $\mu$, and R2's hypothesis fails.
- The conclusion still holds. The one-sided derivatives converge to $L'(\mu)$ by dominated convergence, and a continuous
  function whose one-sided derivatives keep one strict sign is strictly monotone.
- Fix: either assume no atoms of $Z$ near $\mu$, or state R2 with one-sided derivatives.

## H12 (Lemma D): holds

- Parts 1 and 2 follow from C20 (a) and (c), and from $0 \le s \le 1$.
- Lemma D (3), which H12 does not use, was also checked; its factorisation is correct.
- Two problems in the text around Lemma D:
  - The note calling $\mathrm P(y<\nu)$ negligible (for $\nu \le 1$ and mean at least 100) is false for the gamma at high CV.
    With mean 100, $\mathrm P(y<1)$ is 0.010 at CV 1, 0.102 at CV 1.5, 0.247 at CV 2 and 0.496 at CV 3.
  - The summary table says "msMAPE = sMAPE (Lemma D)" for right-skewed actuals. Lemma D does not show this. Equality needs
    $\mathrm P(y<\nu) = 0$. Closeness of $L$ in sup norm does not move the constrained target to the same place. Only the
    direction follows, from part 3 with $\nu \le \mu/3$.

## H13 (R6): false as written

- R6 assumes $L$ is $C^2$ near $\mu$. H13 assumes only H2's $C^1$. Under $C^1$ the remainder is $o(\delta)$, not $O(\delta^2)$.
- Counterexample (`h13.py`), using MAE:
  - With probability 1/2, $y = 1 + T$, where $T$ has density $|t|^{-1/2}/4$ on $[-1,1]$.
  - With probability 1/2, $y$ is 0.5 or 2, with probabilities $2/3$ and $1/3$.
  - Then $\mu = 1$, $L$ is $C^1$ near $\mu$, and $L'(\mu) = 1/6$.
  - The remainder is exactly $\tfrac13\delta^{3/2}$. Divided by $\delta^2$ it gives 1.05, 3.33, 10.5, 33.3 and 105 at
    $\delta = 10^{-1}$ to $10^{-5}$.
- Fix: add R6's condition ($C^2$, or $L'$ Lipschitz near $\mu$).
- The squared-error part of H13 is correct.

## H14 (R7): false as written in its last clause; gap elsewhere

- "...and differ between periods" holds only when $\kappa \ne 0$ and the $\mathrm E[1/y_t]$ differ.
  - Two identical periods give the same level.
  - Two lognormal periods with mean 100 and CV 0.5 and 0.3 have MAPE targets 71.6 and 87.9, summing to 159.5. With
    $\delta = 0.25$ the lower bound is $150 \le 159.5$, so the path of targets is admissible and $\kappa = 0$. Both levels
    are 1/2, although $\mathrm E[1/y_t]$ differ.
- Missing conditions:
  - $F_t$ continuous at $f_t$. R7 has this condition, H14 does not.
  - For MAPE, $\mathrm E[1/y_t] < \infty$.
  - For sMAPE and msMAPE, $f_t > 0$.
  - A minimiser exists.
- Citation: Boyd and Vandenberghe (2004, ch. 5) give KKT necessity only where strong duality holds. Chapter 5 does not
  cover local minima of nonconvex objectives, which R7 (d) needs for sMAPE and msMAPE. Use for example Nocedal and Wright
  (2006), Theorem 12.1, which covers linear constraints.

## H15 (R8): gap

- The duality step and its citation (B&V §5.2.3, §5.5.2) are correct, and so is the converse.
- Missing conditions:
  - The clause "exactly when $\lambda \ge \mu|L'(\mu)|$" needs $\mathrm P(y=\mu) = 0$. Otherwise $L'(\mu)$ is undefined and the
    condition must be stated with subgradients. Poisson(4) is an exploration setting with an atom at $\mu$.
  - For MAPE, $\mathrm E[1/|y|] < \infty$.
- The identity $|u| - \kappa u = 2\rho_q(u)$ is correct. It needs $|\kappa| \le 1$.

## H16 (R8 (b)): gap

- The algebra is correct when $\mathrm P(y=f) = 0$.
- Missing condition: $\mathrm P(y=f^*) = 0$. For counts, an end of $A_\delta$ can be an atom; for example $\mu = 2.5$ and
  $\delta = 0.2$ give the ends 2 and 3. Then $\kappa$ is undefined, and only a generalised-quantile statement holds. The same
  applies to "the median" without the constraint.
- Also missing: $A_M$ finite and positive.
- For one distribution the claim has no content. Since $\kappa := -L'(f^*)$, every non-atom $f$ satisfies
  $Q_{M,f}(f) = \tfrac12(1 - \kappa/A_M(f))$.
- "The same weighted actuals" is loose for sMAPE and msMAPE, because their weights depend on $f$.

## H17 (R8 (c)): gap (minor)

- The derivative, the Lagrangian identity, the common level, and KKT necessity and sufficiency are all correct.
- Missing conditions:
  - $\mathrm E[1/y_t] < \infty$. Without it no positive forecast has zero percentage bias.
  - $G_t$ continuous at $f_t$.
  - $y$ nondegenerate, for "below the mean".
- The text adds "the more so the larger the CV", which is false in general (`cv.py`):
  - CV 0.5, values 0.5 and 1.5 with probability 1/2 each: harmonic mean 0.75.
  - CV 0.6, values 0.8 and 2.8 with probabilities 0.9 and 0.1: harmonic mean 0.862, closer to the mean of 1 at the larger
    CV.

## H18 (R8 (d)): gap (the statement is true; the proof gives no example)

- R8 (d) exhibits no distribution, and the "RN3" it refers to is undefined.
- Missing step: at a differentiable $f^* \ne \mu$ the L1 penalty is linear nearby. So only $\lambda = \mu|L'(f^*)|$ can work,
  and only that one value needs checking.
- Explicit example (`h18.py`):
  - $y \sim 0.55\,U[0.9,1.1] + 0.45\,U[9,11]$, so $\mu = 5.05$ and $L'(\mu) = -0.0097$.
  - $L$ has local minima at $f \approx 1.03$ ($L = 0.381$) and $f \approx 9.58$ ($L = 0.459$).
  - With $\delta = 0.1$, $f^* = 5.555$ and the only candidate is $\lambda = 0.0586$. At that $\lambda$, $P(f^*) = 0.5163$,
    while $P(1.034) = 0.4274$.
  - A scan of $\lambda$ over $[0,2]$ gives $\min_\lambda [P(f^*) - \min P] = 0.0115 > 0$. For larger $\lambda$, $\mu$ beats
    $f^*$.
  - Every actual is at least 0.9, so the same example works for msMAPE with $\nu \le 0.9$ (Lemma D (1)).

## H19 (R9): false as written

- Ties (`h19.py`): with $y = (1,3)$, $\delta = 0.5$ and grid spacing 0.1, all 21 admissible grid points tie on MAE.
  - "The clipped minimiser" is then undefined.
  - Taking the median as 2, the selected forecast 1.0 is ten grid spacings away from it.
  - MAPE has the same problem.
- A zero actual makes MAPE infinite for every candidate, so the selection is arbitrary.
- With $\delta = 0$, or a grid that is too coarse, there may be no admissible candidate.
- Also needed: a uniform grid that covers the interval, and $\bar y > 0$.
- The R9 sentence that sets "the relative bias ... [equal to] the clip of the test-set target" sets a number equal to a
  forecast.

## Problems in the lemmas

- **Lemma A, continuity proof.** It says "each integrand is bounded", which is false for MAPE: the integrand is $1/|y|$, which
  is only dominated.
- **Lemma A, kinks note.** It omits the kinks of $L_{\mathrm{MAPE}}$. It also suggests $L_{\mathrm{sMAPE}}$ has a kink at a zero
  atom, but $s(0,f) = 1$ for $f > 0$.
- **Lemma A (4).**
  - It cites C4 for a derivative formula. C4 (SR7), as published, states only a necessary first-order condition, and only
    for positive actuals without atoms.
  - Lemma A (4) is then applied to atoms (R5) and to negative actuals (R4).
  - The formula itself is correct: $2y\operatorname{sgn}/(y+f)^2$, dominated by $1/(2f)$. It needs that short direct proof,
    not the citation.
- **Lemma A (2), (3), (5), Lemma B, Lemma C, Lemma D.** Correct.
- **RN3.** Undefined; R1 and R8 (d) refer to it.
- **R2.** The MAE converse needs $\mathrm P(y=\mu) = 0$.
- **R3.** "The thresholds grow with $c$" is proved only for the lognormal.
- **R4.** "Infinite for every forecast" should read "every nonzero forecast": at $f = 0$ the expected MAPE is 1, as C8 (c)
  says. The table also lacks the uniform condition $c < 1/\sqrt3$.
- **R8 (c).** "The more so the larger the CV" is false in general (see H17).
- **R9.** The relative-bias sentence is garbled (see H19).

## Citations

- **C4.** Cited for something it does not state, and used outside its conditions (see Lemma A (4)).
- **C5.** Cited for the lognormal sMAPE target. It is not among the supplied sources, so it could not be checked. The claim
  is consistent with C4's symmetry of $w$, but uniqueness is not shown.
- **C8, C20 (a) and (c), C27, D33.** Each is cited for what it says, under its stated conditions.
- **SR11 (entrylib:2026.000008 C32).** In the source list but never cited in `proofs.md`. Its content agrees with C8.
- **entrylib:2026.000009.** R4 cites an unpublished version of it, and no hypothesis depends on it.
- **Boyd and Vandenberghe (2004, ch. 5).** Correct for R8. Insufficient for R7 (see H14).

## Notation

- The header says "R1 to R12" and "TM1 to TM19". The document contains R1 to R9 and uses TM20.
- $s$ is the sMAPE term and also the sign in R6.
- $\lambda$ is the inverse Gaussian shape and also the penalty weight.
- $a$ is the uniform half-width and also the weight $a_M$.
- $m$ is the lognormal location, the target $m_M$, and the $1/y$-weighted median in H4.
- $\kappa$ is the multiplier of R7, the penalty coefficient in R8, and $-L'(f^*)$ in R8 (b).
- "Target" (the global minimiser, TM14) and "single local minimum" (R1) are used as if they were the same thing.
- The domain of forecasts is never fixed.
- In R5 and H11, $L_{\mathrm{sMAPE}}'(\mu)$ already includes the factor $p$; this is worth stating.
