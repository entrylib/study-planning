# Independent check 4: proofs.md, revision 7 (commit f58f0f3)

Scripts and outputs are in this folder. `./run.sh` reruns all of them in about 30 s, including
`regularisation.py`. Nothing in `/home/user/study-planning` was changed.

| item | verdict |
|---|---|
| 1. Result 1.1 | the regularisation claim, Existence, (1), (2), (3) and (5) hold; (4) has a gap ("reaches $m_M$", "the constrained target"); "Other regularisers" has a gap (needs $\mathrm E[1/y]<\infty$) |
| 2. Result 1.3 | (1) and its converse hold; (2) holds, with one conditional to add; the "same forecasts" wording it shares with Result 1.2 has a gap |
| 3. Result 1.4 | holds: statement, $\bar\lambda$, every Lipschitz constant, both cases, $f=0$, the sMAPE jump, $\delta=0$. The table's numbers have gaps (scan artefacts) |
| 4. Result 1.5, squared candidate weight | holds |
| 5. Result 1.10, first paragraph | gap: "equal to the L1 penalised one" fails as an equality of sets on test sets, generically |
| 6. Section 2 penalised forms | the formulas hold; the wording "is the pinball loss" and the "level" sentence have gaps; two small missing conditions |
| 7. Reorganisation | nothing lost in meaning; all cross-references resolve. Gaps: the "first/second part" labels of 1.1, H31 placed only under 1.8, "TM1 to TM20"; H36 says more than Result 1.1 proves |
| Numbers of `regularisation.py` | the script's output is reproduced exactly. Four table entries are scan artefacts: two weights lie below the true threshold, and two $\bar\lambda$ come from a floating-point bug. They are still valid bounds |

---

## 1. Result 1.1

**Regularisation claim, (1), (2), (3): hold.** These are definitional. In (2) the qualifier "wherever $L_M(\mu)$ is finite"
is unnecessary: $A_0=\{\mu\}$, so $\mu$ is the constrained target whatever $L_M(\mu)$ is. It does no harm.

**Existence: holds.** $A_\delta$ is compact and lies in $(0,\infty)$ because $\delta<1$. Each listed measure is continuous
there under the listed conditions (Lemma A (3), (4)). Where $L_M\equiv\infty$ on $A_\delta$, the case is treated
separately in "Where the regularisation says nothing".

**(4): the minimisation and the closed form hold.** The proof is correct. The identity
$\operatorname{clip}(m)=\mu+\operatorname{sgn}(m-\mu)\min\{\delta\mu,|m-\mu|\}$ holds in all three cases, and clip is monotone
in $\delta$. Two statements go too far.
- *"reaches $m_M$ at $\delta=|m_M-\mu|/\mu$" is false when $|m_M-\mu|\ge\mu$*, because $\delta<1$.
  - Counterexample (`counterexamples.py` (b)): sMAPE with $y=10B$, $B\sim$ Bernoulli(0.3). Then $\mu=3$, and with $L(0)$
    replaced by $L(0^+)$ the measure is unimodal with $m_M=10$.
  - The constrained target is $\mu(1+\delta)$ for every $\delta<1$ (3.3, 4.5, 5.7, 5.97 at $\delta$ = 0.1, 0.5, 0.9, 0.99).
    It never reaches 10, since $|m_M-\mu|/\mu=2.33$.
  - Fix: "…and reaches $m_M$ at $\delta=|m_M-\mu|/\mu$ when that is below 1. Otherwise it stays at the end of $A_\delta$
    for every $\delta<1$."
- *"the constrained target moves…"* is meant as the unique one, but it is unique only under strict monotonicity. With a
  set of targets it is not (item 7, H36). Fix: "clip($m_M$), a constrained target, moves…".

**(5): holds.** On $[0,\infty)$ the minimiser set of a finite, convex, coercive function is a nonempty compact interval
(0 when the medians are negative). Taking $m_M$ as its point nearest to $A_\delta$ gives the unimodal shape of (4).

**"Several local minima": holds.** A minimiser over a compact interval is either interior, and then a local minimum of
$L_M$, or an end.

**"Other regularisers": gap.** The bound $|f\,\mathrm E[1/y]-1|\le\delta$ gives the interval $[h(1-\delta),h(1+\delta)]$
with $h=1/\mathrm E[1/y]$, so the claim is right when $\mathrm E[1/y]<\infty$.
- When $\mathrm E[1/y]=\infty$ (for example $y\sim U(0,2\mu)$, or gamma with $c\ge1$), the percentage bias is $+\infty$
  at every $f>0$. No positive forecast is then admissible, and the "harmonic mean" is 0.
- Fix: add "with $\mathrm E[1/y]<\infty$".

## 2. Result 1.3 (and the shared wording of Result 1.2)

**(1) holds.** $R^2$ is convex and $\{R^2\le\delta^2\}=A_\delta$. For $\delta>0$, $\mu>0$ lies in the relative interior
of the domain $[0,\infty)$ and is strictly feasible, so Slater's condition holds (B&V 5.2.3). Then every primal optimum
minimises $L(\cdot,\kappa^*)$ (B&V 5.5.2). The converse ($f_\lambda$ is a constrained target for $\delta'=R(f_\lambda)$)
is the same one-line argument as in Result 1.2, and it holds.

**(2) holds, with one conditional to add.** $R^2$ has derivative 0 at $\mu$, and Lemma A gives differentiability where
$\mathrm P(y=\mu)=0$, so $\mu$ is not stationary when $L_M'(\mu)\ne0$. Fix: "at $\delta=0$ it has no equivalent weight"
needs "when $L_M'(\mu)\ne0$". If $L_M'(\mu)=0$ and $L_M$ is convex, every $\lambda$ gives $\mu$.

**Gap shared by Results 1.2 and 1.3, the table "The five measures in the two forms", "So, for regularisation", Result 2.2
("By Result 1.2 the constrained form selects the same forecasts") and Result 1.10.** Read literally, "select the same
forecasts, with $\delta$ and $\lambda$ in correspondence" means the two sets coincide for corresponding parameters. That
is false when $L_M$ has flat pieces.
- Counterexample (`counterexamples.py` (a)): MAE with $y\in\{0,1,2\}$ and probabilities $(.5,.4,.1)$. Then $\mu=0.6$
  and $\delta=0.3$.
  - The constrained targets are all of $A_\delta=[0.42,0.78]$.
  - At $\lambda=0$, the L1 and squared penalised minimisers are $[0,1]$.
  - At every $\lambda>0$, they are $\{0.6\}$.
  - No weight gives the set of constrained targets.
- Fix: state what is proved:
  - every constrained target minimises the penalised measure at $\lambda=\kappa$;
  - every penalised minimiser is a constrained target for $\delta'=R(f_\lambda)$;
  - the sets coincide when the constrained target is unique and the penalised minimiser at $\lambda=\kappa$ is unique.

H38 states only the one-directional version, so H38 itself is fine.

## 3. Result 1.4: holds

- **Proof.** It is correct as written. Case $d\le\eta$ uses $f,p\in J\subset(0,\infty)$, which holds since
  $\eta<\mu(1-\delta)$, together with $L(p)\ge L(f^*)$. Case $d>\eta$ uses only $L_M\ge0$, so it covers $f=0$ for every
  measure, the sMAPE jump at 0 and MAPE's $L(0)=1$. Strictness: $\lambda>\bar\lambda\ge\mu K\ge0$, so $\lambda>0$ even
  when $L(f^*)=0$.
- **Lipschitz constants.** All are valid.
  - RMSE: $|f+g-2\mu|\le2(\delta\mu+\eta)$ on $J$.
  - MAE: 1. MAPE: $\mathrm E[1/|y|]$.
  - sMAPE: the per-term chain $\le\frac{|f-g|}{|y|+f}+\frac{|y-g||f-g|}{(|y|+f)(|y|+g)}\le\frac{2|f-g|}{|y|+f}\le\frac{2|f-g|}{g_0}$
    holds for negative $y$ too.
  - msMAPE: the same with $\max\{y,\nu\}\ge\nu$.
  - `lipschitz_terms.py` checks them on $8\times10^6$ random $(y,f,g)$, with Cauchy, negative and zero $y$ and $f,g$ near
    $g_0$. Largest excess: $3\times10^{-14}$, which is rounding.
- **Adversarial cases.** `deadzone_stress.py` runs 44 cases at $\delta\in\{0,0.05,0.3,0.9\}$:
  - sMAPE with 91% of the mass near 0.01 and a deep far minimum near 1000;
  - sMAPE with atoms and zeros, so it jumps at 0;
  - sMAPE with negative actuals;
  - msMAPE ($\nu$ = 0.1 and 1) on Bernoulli·(1+Poisson) and on the check-1 example $\{0{:}.9,100{:}.1\}$;
  - MAPE with actuals at $10^{-3}$ and with negative actuals;
  - MAE on Poisson(4) and with a flat piece;
  - RMSE.

  In every case:
  - the document's $K$ is at least every difference quotient on $J$;
  - at $\lambda=\bar\lambda(1+10^{-9})$, the penalised value outside $A_\delta$ (0 included) exceeds $L(f^*)$;
  - at $0.999\times$ the exact threshold it does not, so the test can fail.

  No counterexample was found.
- **$\delta=0$.** At $\delta=0$, $(R-0)_+=R$, so "a large L1 weight makes $\mu$ the only minimiser for every measure"
  follows. It holds under the conditions of the first sentence (MAPE with $\mathrm E[1/|y|]<\infty$).

**Gaps in the numbers of the 1.4 table** (`check_numbers.py`, exact formulas). They do not affect the result.

| row | doc smallest weight | exact | doc $\bar\lambda$ | $\bar\lambda$ with true $\sup\lvert L'\rvert$ on $J$ | with the document's $K$ |
|---|---|---|---|---|---|
| MAE, 0.1 | 1.01 | **1.0489** | 100.0 | 85.4 | 100 |
| MAE, 0 | 18.64 | **18.671** | 78.2 | 78.2 | 100 |
| MAPE, 0.1 | 0.47 | 0.4659 | 1.56 | **1.12** | 1.25 |
| MAPE, 0 | 0.66 | 0.6518 | 1.10 | 1.10 | 1.25 |
| sMAPE, 0.1 | 0.187 | 0.1866 | 1.13 | 1.134 | 4.44 |
| sMAPE, 0 | 0.170 | 0.1699 | 1.03 | 1.032 | 4.00 |

- **The two MAE weights are below the true thresholds.** `scan()` accepts a minimiser within 2 grid steps (0.02) of
  $f^*$. For $\lambda\in[1.01,1.049)$ the true minimiser is about 89.98, not 90. For MAE at $\delta=0$ the doc blames "the
  spacing of the scan", but the cause is this tolerance in $f$, not the spacing of $\lambda$. Note that with $\delta>0$
  and convex $L_M$ the exact threshold equals the L1 weight $\mu|L'(f^*)|$ (1.049 and 0.466).
- **The MAE and MAPE $\bar\lambda$ at $\delta=0.1$ come from a floating-point artefact.** `np.unique` keeps both 110.0
  and 110.00000000000001, and the difference quotient over that $1.4\times10^{-14}$ gap gives $K$ = 1.00000 and 0.01562.
  The true largest slopes are 0.854 and 0.0112.
  - These are still valid bounds, since any $K\ge$ the Lipschitz constant works.
  - But the text "$K$ the largest slope on $J$ of the computed measure" is false for those rows.
  - The sMAPE row's numerical $K$ (0.0426) is slightly below the true 0.0428. That is harmless, because $L(f^*)/\eta$
    dominates.
- **Fix.**
  - Deduplicate the grid points, for example `np.unique(np.round(…, 9))`.
  - Compute the threshold exactly as $\max_{f\notin A}(L(f^*)-L(f))/(R(f)-\delta)$, as `check_numbers.py` does, or
    accept only the exact $f^*$.
  - Or report $\bar\lambda$ with the document's own $K$: 100, 100, 1.25, 1.25, 4.44, 4.00. Every one of these lies above
    the smallest weight.

## 4. Result 1.5, the squared-penalty candidate: holds

The derivative of $\lambda((f-\mu)/\mu)^2$ is $2\lambda(f-\mu)/\mu^2$, so $\lambda=\mu^2|L'(f^*)|/(2|f^*-\mu|)$.
- The sign is consistent: at an active end, $L'(f^*)$ and $f^*-\mu$ have opposite signs.
- With convex $L$, a stationary point is a local minimum.
- On the mixture, exact antiderivatives give $L'(f^*)=-0.01161$ and candidate 0.2932. The global argmin over
  $[10^{-4},1000]$ is $5.5550=f^*$, and the L1 candidate 0.0586 fails (argmin 1.032). $L'(\mu)=-0.00971$
  (`check_numbers.py`).

## 5. Result 1.10, first paragraph: gap

- **What holds.** The test set as an empirical distribution meets every hypothesis used: Lemma A holds with atoms, and
  the Lipschitz constants carry over. The dead-zone equivalence holds on sampled test sets (`testset.py`: positive
  margins at $\bar\lambda$ for sMAPE, MAE and MAPE, $n$ = 200 and 2000). The L1 failure of Result 1.5 reproduces on
  sMAPE test sets from the mixture (the candidate gives an argmin near 1.02).
- **What fails.** "for RMSE, MAE and MAPE … equal … to the L1 penalised one" fails generically on test sets. Test-set MAE
  and MAPE are piecewise linear. At the one weight $\kappa$ that makes the boundary target $f^*$ a minimiser, the
  penalised measure is constant on the whole linear piece containing $f^*$, which extends outside $I$.
  - `testset.py`, MAPE, $n=200$: $I=[88.82,108.56]$, and the minimisers are $[88.52,88.84]$.
  - $n=2000$: $[89.27,89.34]$ against $I$ starting at 89.29.
  - At every other weight, $f^*$ is not a minimiser. So no weight selects exactly the constrained target.
- **Also missing.** The paragraph needs $\bar y>0$, which is stated only in the next paragraph.
- **Fix.** "…and, for RMSE, MAE and MAPE, every constrained target minimises the L1 penalised test-set measure at the
  multiplier weight (which, test-set measures being piecewise linear, generally has other minimisers too)". Move
  "$\bar y>0$; for MAPE every $y_t\ne0$" into the first paragraph.

## 6. Section 2, penalised forms

**Result 2.1: holds.** $\mu$ is the unique minimiser of $L_{\mathrm{RMSE}}$, and every penalty is $\ge0$ and $=0$ at
$\mu$. One small overstatement in the closing line: "cost $(\delta\mu)^2$" holds only when the tolerance is used in full.
In general the cost is $(f^*-\mu)^2\le(\delta\mu)^2$; for symmetric MAE it is 0.

**Result 2.2: the identities hold; the wording has gaps.**
- *What holds.* For $\lambda\le\mu$, $L+\lambda R=2\mathrm E\rho_{q_+}(u)$ on $f\le\mu$ and $2\mathrm E\rho_{q_-}(u)$
  on $f\ge\mu$ (the identity is checked in `counterexamples.py` (d)). The constrained target
  $\mu(1-\delta)$ is the quantile at level $F(\mu(1-\delta))\in[1/2,F(\mu)]$ when $m<\mu(1-\delta)$, and it minimises
  the pinball loss at that level. The level matches: $q_+$ at $\lambda=\kappa$ equals $F(\mu(1-\delta))$.
- *Gap: "So MAE regularised towards the mean is the pinball loss, at a level that moves from 1/2 towards $F(\mu)$".*
  - The regularised MAE is a pinball loss on each side of $\mu$, with two different levels; it is not one pinball loss.
  - The level that moves from 1/2 to $F(\mu)$ is the level of the *minimiser*, $\min\{q_+,F(\mu)\}$ (for continuous $F$
    with $F(\mu)>1/2$). It is not $q_+$, which goes on to 1.
  - `counterexamples.py` (d), lognormal: at $\lambda=20,50,99$, $q_+=0.6,0.75,0.995$, but the minimiser stays at $\mu$
    with level 0.5934.
  - Fix: "…equals the pinball loss at level $q_+$ below $\mu$ and at level $q_-$ above it. Its minimiser is the quantile
    at level $\min\{q_+,F(\mu)\}$ (when $F(\mu)>1/2$), which moves from 1/2 to $F(\mu)$ as $\lambda$ grows to
    $\mu(2F(\mu)-1)$."
- *Gap: "A weight above $\mu$ is never needed".* The conclusion is true, but the reason given covers only the $\delta=0$
  threshold. For $\delta>0$ the multiplier is $\mu|L'(f^*)|$, or lies between $\mu$ times the one-sided derivatives at an
  atom, and that is $\le\mu$ for the same reason. Add that clause.

**Result 2.3: the formulas hold.**
- *First-order condition.* $G(f)=\tfrac12(1\mp\lambda/(\mu\mathrm E[1/|y|]))$ has the right signs (upper sign for
  $f>\mu$). Check: $G(90)=0.68635=\tfrac12(1+0.4659/1.25)$.
  - Gap: "its minimiser satisfies" holds only when the minimiser is positive, not $\mu$, and not an atom. For
    $\lambda\ge\mu|L'(\mu)|$ the minimiser is $\mu$, and the equation then has no solution with $f\ne\mu$.
  - Add "when the minimiser $f$ is positive, differs from $\mu$ and $\mathrm P(y=f)=0$".
- *Percentage-bias penalty.* The identity $L+\lambda R_\%=2\mathrm E[\rho_{(1\mp\lambda)/2}(u)/y]$, by side of the
  harmonic mean, holds exactly (checked on 200 gamma actuals, $\lambda=0.3,1$). The harmonic means of the lognormal,
  inverse Gaussian and gamma are verified.
  - Same wording gap as in Result 2.2: "exactly the percentage pinball loss" means a different level on each side of
    $1/\mathrm E[1/y]$.

## 7. Reorganisation, cross-references, tables, H36 to H38

- **Content against revision 6.** Compared item by item with `proofs_rev6.md`; nothing was lost in meaning.
  - R1 is now 1.1 (2) and (4), the "several minima" paragraph and "Where the regularisation says nothing".
  - R2 is 1.6. R3 to R5 are in 2.2 to 2.5, with the conditions $0<p<1$ and $\mathrm P(Z=\mu)=0$ kept.
  - R6 is 1.7. R7 is 1.8, with (a) to (e) under "Paths" in 2.1 to 2.4.
  - R8 is 1.2, 1.3 and 2.2. R8 (b) is 1.9, R8 (c) is 2.3, R8 (d) is 1.5. R9 is 1.10, R10 is 2.3, "Test sets".
  - The MAPE-target sentences of Lemma A moved to the start of 2.3.
  - Dropped without loss: revision 6's caveat "For the gamma and the inverse Gaussian, the growth with $c$ is not shown
    here". Revision 7 claims growth only for the lognormal, so this is harmless; restore it for completeness.
- **Cross-references.** Every "Result x.y" and every Lemma A (1) to (5), D (1) and (3), B, C, E and F resolves
  (`crossrefs.py`). One reference is to remarks rather than to the lemma itself: Result 1.4's "(Lemma E)" for the sMAPE
  jump points to the remarks after Lemma E. That is acceptable.
- **Numbering table: gap.** "R1 → Result 1.1 (first part)" and the hypotheses table's "H30 (first part), H36 (second
  part)" point to parts that Result 1.1 does not label. The regularisation text comes first, and R1's content is items
  (2), (4) and (5). Fix: name the items, for example "H30: items (4) and (5); H36: the opening paragraph and items (1),
  (2) and (4)".
- **Results-to-hypotheses table: gaps.**
  - Every live hypothesis except H35 is listed, and H25 appears only as "corrected". H35 replaced H12, which ST1 marks
    abandoned; ST1 targets H12, not H35. That is a record matter, not a proofs.md one.
  - H31's MAE and MAPE path statements are proved in 2.2 and 2.3 "Paths" (from 1.8 and 1.9), but the table lists H31
    under 1.8 only. Add H31 to 2.2 and 2.3.
  - The document says "Notation as in the record's terms (TM1 to TM20)", but H37 and H38 use TM21, which supersedes TM17.
    Say "TM1 to TM21".
- **H36 says more than Result 1.1 proves.**
  - *"the constrained target is $\mu+\operatorname{sgn}(\cdot)\min\{\cdot\}$"* claims uniqueness. Counterexample: MAE of
    item 2 with $m_M=1$. The formula gives 0.78, but all of $[0.42,0.78]$ are constrained targets.
  - *"moves from $\mu$ to $m_M$"* is false when $|m_M-\mu|\ge\mu$ (the sMAPE example of item 1).
  - Fix: "…is a constrained target, the only one when $L_M$ is strictly monotone on each side of $m_M$, and moves
    monotonically from $\mu$ towards $m_M$ as $\delta$ grows, reaching it at $\delta=|m_M-\mu|/\mu$ when that is below 1."
  - The rest of H36 (the regulariser, "within $\delta\mu$", "$\mu$ at $\delta=0$") is proved.
- **H37: matches Result 1.4 exactly; proved.**
- **H38: matches Results 1.2 and 1.3 and says no more.** It makes no set-equality claim. Proved.

## Numbers from `regularisation.py`

The script ran in 11 s. Its output (`regularisation_out.txt`) is identical on rerun and matches every number the document
quotes: 90, 1.049, 0.466, 5.25, 2.33, 1.01, 18.64, 0.47, 0.66, 0.187, 0.170, 100.0, 78.2, 1.56, 1.10, 1.13, 1.03, 0.0586,
0.293 and 5.555. The weights 1.049, 0.466, 5.25 and 2.33 and the global-minimiser claims are confirmed independently with
exact formulas on $[10^{-3},2000]$. The scan artefacts in four of the quoted values are described in item 3.

## Files

- `common.py`: exact expected measures (lognormal closed forms, exact uniform-mixture sMAPE, discrete distributions).
- `check_numbers.py`: items 3 and 4 and the numbers.
- `deadzone_stress.py` and `lipschitz_terms.py`: item 3.
- `counterexamples.py`: items 1, 2, 6 and 7.
- `testset.py`: item 5.
- `crossrefs.py`: item 7.
- `run.sh`: runs all of the above.
- `*_out.txt`: their outputs.
- `proofs_rev6.md`: revision 6, for the comparison.
