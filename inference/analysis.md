# Inference: analysis

Version 0.7 (draft, to be reviewed by someone who works in the field) · 2026-12-21

How a comparison or an effect is tested and reported, for studies that compare conditions, methods or groups, or
estimate an effect. The routes are in [README.md](README.md).

## Principle

A conclusion rests on what is estimated and how the comparison was decided. Say first what quantity the claim is
about (the estimand: which effect, on whom, compared with what), then choose the design and the analysis that estimate
it, and fix both before the data are seen (Lundberg, Johnson and Stewart 2021; Nosek et al. 2018). The analysis answers the question the design was built
for, not the one that turned out convenient.

## effect-sizes

- **When:** reporting any comparison.
- **Default:** report the size of the effect with its interval, not only whether a test rejected (Cumming 2014).
  Give it in the outcome's own units where those units mean something to a reader (days, kilograms, percentage
  points), rather than as a standardised size (Cohen's d, a correlation) (Baguley 2009).
  - **Exception:** where the outcome's units have no meaning a reader shares (a score on a scale made for the study),
    a standardised size may be reported, with the standard deviation it was divided by.
- **Why:** a p-value does not measure the size of an effect or the importance of a result (Wasserstein and Lazar 2016); an estimate with
  its interval shows how large the effect may be, against which its importance can be judged (Cumming 2014). A
  standardised size also depends on the spread of the sample, which the reliability of the measure, a restricted range
  and the design change, so one effect can give different standardised sizes in different studies; a size in the
  outcome's units does not depend on them (Baguley 2009).
- **Avoid:**
  - "Significant" or "not significant" as the finding (Wasserstein, Schirm and Lazar 2019).
  - A standardised size alone where the outcome's units are meaningful, or one judged by fixed labels ("small",
    "medium", "large") in place of the smallest difference that matters ([sample-size](design.md#sample-size)).
- **Record:** the effect measure, its units, and the interval reported with it.
- **References:** Wasserstein and Lazar 2016; Wasserstein, Schirm and Lazar 2019; Cumming 2014; Baguley 2009.

## no-difference

- **When:** the claim is that there is no difference, or no meaningful one.
- **Default:** an equivalence test against equivalence bounds fixed in advance at the smallest difference that
  matters, below and above zero (Lakens 2017). The smallest difference that matters is the smallest value of the
  estimand that would change a decision or a conclusion, as in [sample-size](design.md#sample-size).
  - **Procedure:** the two one-sided tests (TOST): one tests whether the difference is above the lower bound, the
    other whether it is below the upper bound, each at the significance level α; equivalence is concluded when both
    reject. This is the same decision as the 1 − 2α confidence interval (a 90% interval for α = 0.05) lying wholly
    inside the equivalence bounds (Lakens 2017).
  - The rule in [no-tests](../simulation/analysis.md#no-tests) in simulation/, that an estimate and its interval lie
    wholly inside a margin fixed in advance, is this interval form: its margin plays the part of the equivalence
    bounds.
- **Why:** failing to reject a null hypothesis is not evidence of no difference (Altman and Bland 1995; Lakens 2017);
  rejecting both one-sided tests is evidence that the difference is smaller than the smallest difference that matters
  (Lakens 2017).
- **Avoid:**
  - A test of no difference that fails to reject, read as showing no difference (Altman and Bland 1995).
  - Equivalence bounds chosen after the data are seen, or set from the effect observed.
  - A 95% interval in place of the 90% interval for α = 0.05: it corresponds to tests at α/2 each, not to TOST at α.
- **Record:** the equivalence bounds, the smallest difference that matters (asked of the person who supervises), and
  the significance level.
- **References:** Lakens 2017; Altman and Bland 1995.

## multiple-tests

- **When:** several tests decide the claims of one study.
- **Default:** fix the correction in advance. Use Holm's procedure to control the family-wise error rate when each
  claim must stand on its own (Holm 1979); it holds whatever the dependence between the tests. Use Benjamini–Hochberg to
  control the false discovery rate when many tests screen for effects (Benjamini and Hochberg 1995); it is proved for independent or
  positively dependent tests (Benjamini and Yekutieli 2001), and under arbitrary dependence the Benjamini–Yekutieli correction is needed
  (Benjamini and Yekutieli 2001).
- **Why:** without a correction, the chance of a false claim grows with the number of tests; a correction chosen
  after the results are seen can be chosen to fit them (Nosek et al. 2018).
- **Avoid:**
  - A family of tests, or a correction, chosen after the results are seen (Nosek et al. 2018).
  - Bonferroni where Holm's procedure applies: Holm controls the same error rate and rejects every hypothesis
    Bonferroni rejects, and sometimes more, since its first step is the Bonferroni test.
  - Benjamini–Hochberg under a dependence between tests that is neither independent nor positive (Benjamini and
    Yekutieli 2001).
- **Record:** the family of tests and whether each claim must stand on its own (asked of the person who supervises),
  and the correction (Holm, Benjamini–Hochberg or Benjamini–Yekutieli).
- **References:** Holm 1979; Benjamini and Hochberg 1995; Benjamini and Yekutieli 2001; Nosek et al. 2018.

## significance-level

- **When:** a test decides a claim.
- **Default:** the person who supervises the study chooses the significance level, with its reason, before any data
  are analysed; the agent asks for it and records it in the plan, and never chooses it itself. It is not changed after
  the results are seen. Justify the level for the study (the costs of the two kinds of error, the sample size) rather
  than taking 0.05 by default (Maier and Lakens 2022).
- **Why:** the default of 0.05 is often not the best choice, and a level can be justified by balancing the errors of
  both kinds or by lowering it as the sample grows (Maier and Lakens 2022); a level chosen after the results are seen can be chosen to
  fit them (Nosek et al. 2018).
- **Avoid:**
  - 0.05 taken because it is the convention, with no reason for this study (Maier and Lakens 2022).
  - A level chosen or changed after the results are seen (Nosek et al. 2018).
  - A level chosen by the agent instead of asked of the person who supervises.
- **Record:** the level and its reason, as the person who supervises gave them (asked of the person who supervises,
  never chosen by the agent).
- **References:** Maier and Lakens 2022; Nosek et al. 2018.

## missing-data

- **When:** values of the outcome, of the condition or of a covariate may be missing for some units.
- **Default:** say in the plan, before the data are seen, how missing values will be handled and what is assumed about
  why they are missing; analyse complete cases only when that assumption makes them unbiased, and otherwise use
  multiple imputation under missing at random, with a sensitivity analysis to departures from it (Sterne et al. 2009;
  Hughes et al. 2019).
  - **Terms:** values are missing completely at random when there are no systematic differences between the missing
    values and the observed ones; missing at random when any such differences are explained by the data observed; and
    missing not at random otherwise (Sterne et al. 2009). A complete-case analysis uses only the units with no missing
    value in the variables analysed.
  - **Complete cases:** in most regression models, a complete-case analysis is unbiased when the chance of a unit
    being a complete case does not depend on the outcome once the covariates are taken into account, which can hold
    even when values are missing not at random (Hughes et al. 2019).
  - **Multiple imputation:** impute the missing values several times from a model that includes every variable of the
    analysis, the outcome among them, and variables that predict the missing values; analyse each imputed data set and
    combine the results (Sterne et al. 2009).
  - **Sensitivity analysis:** repeat the analysis under stated departures from missing at random (for example,
    missing outcomes worse than imputed by a stated amount), and report whether the conclusion changes (Sterne et al.
    2009).
  - How events after assignment (a treatment stopped, a unit that drops out) are handled is part of the estimand
    ([estimand](design.md#estimand)); this entry is about how that estimand is estimated when values are missing.
- **Why:** a complete-case analysis is biased when being complete depends on the outcome, and multiple imputation is
  valid under missing at random and uses the information in the incomplete cases; which one fits depends on why the
  values are missing, so the choice rests on the reasons for the missing data, their patterns and the variables
  available (Hughes et al. 2019). Whether values are missing not at random cannot be told from the data observed, so
  the bias it would cause is addressed by sensitivity analyses (Sterne et al. 2009).
- **Avoid:**
  - A method chosen after seeing how the results change with it.
  - A single imputed value (the mean, the last observation carried forward) treated as if it had been observed: the
    interval then ignores the uncertainty about the missing value.
  - An imputation model that leaves out the outcome or the variables that predict the missing values (Sterne et al.
    2009).
  - A report that does not give the number of missing values of each variable (Sterne et al. 2009).
- **Record:** the assumption about why values are missing (asked of the person who supervises: it rests on knowledge
  of how the data are collected); the method; for multiple imputation, the imputation model and the number of
  imputations; the sensitivity analysis.
- **References:** Sterne et al. 2009; Hughes et al. 2019.

## reporting

- **When:** writing up any comparison or effect.
- **Default:** follow the reporting guideline for the design: the CONSORT statement, in its 2025 version, for
  randomised trials (Hopewell et al. 2025), STROBE for observational studies in epidemiology (cohort, case-control and
  cross-sectional) (von Elm et al. 2007), and for other designs the guideline found in the library of the EQUATOR
  Network (EQUATOR Network 2026). Simulation studies: [reporting](../simulation/analysis.md#reporting) in simulation/.
- **Why:** a reporting guideline lists the minimum items a reader needs to judge how a study was done and what it
  found; the reporting of randomised trials, for example, is often not adequate without one (Hopewell et al. 2025).
- **Avoid:**
  - A guideline for another design (CONSORT for an observational comparison).
  - Reporting only the analyses that turned out well: every analysis of the plan is reported, with its deviations
    ([preregistration](design.md#preregistration)).
- **Record:** the reporting guideline followed.
- **References:** Hopewell et al. 2025; von Elm et al. 2007; EQUATOR Network 2026.

## precedent

- **When:** a test or a level is proposed because others used it.
- **Default:** decide by the estimand and the design; a precedent says what others did, not why it fits this study.
  Justify each choice, the significance level included (Lakens et al. 2018).
- **Why:** a choice fits a study through its estimand, its design and the costs of its errors, and these differ between
  studies; a level or a test, like the other choices, is justified for the study at hand rather than taken from a
  convention or from what others did (Lakens et al. 2018).
- **Avoid:**
  - A test, a correction or a level adopted because a well-known paper, a field or a competition used it, with no
    reason for this study.
- **Record:** the source of a test or level taken from a precedent, and why it fits this study.
- **References:** Lakens et al. 2018.

## References

- Altman, D. G., and Bland, J. M. (1995). Statistics notes: absence of evidence is not evidence of absence. *BMJ*,
  311(7003), 485. [doi:10.1136/bmj.311.7003.485](https://doi.org/10.1136/bmj.311.7003.485)
- Baguley, T. (2009). Standardized or simple effect size: what should be reported? *British Journal of Psychology*,
  100(3), 603–617. [doi:10.1348/000712608X377117](https://doi.org/10.1348/000712608X377117)
- Benjamini, Y., and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to
  multiple testing. *Journal of the Royal Statistical Society B*, 57(1), 289–300.
  [doi:10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)
- Benjamini, Y., and Yekutieli, D. (2001). The control of the false discovery rate in multiple testing under
  dependency. *The Annals of Statistics*, 29(4), 1165–1188.
  [doi:10.1214/aos/1013699998](https://doi.org/10.1214/aos/1013699998)
- Cumming, G. (2014). The new statistics: why and how. *Psychological Science*, 25(1), 7–29.
  [doi:10.1177/0956797613504966](https://doi.org/10.1177/0956797613504966)
- von Elm, E., Altman, D. G., Egger, M., Pocock, S. J., Gøtzsche, P. C., and Vandenbroucke, J. P. (2007). The
  Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting
  observational studies. *The Lancet*, 370(9596), 1453–1457. [doi:10.1016/S0140-6736(07)61602-X](https://doi.org/10.1016/S0140-6736%2807%2961602-X)
- EQUATOR Network (2026). Library for health research reporting: a searchable database of reporting guidelines.
  <https://www.equator-network.org/library/>
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*,
  6(2), 65–70. <https://www.jstor.org/stable/4615733>
- Hopewell, S., Chan, A.-W., Collins, G. S., Hróbjartsson, A., Moher, D., Schulz, K. F., et al. (2025). CONSORT 2025
  statement: updated guideline for reporting randomised trials. *BMJ*, 389, e081123.
  [doi:10.1136/bmj-2024-081123](https://doi.org/10.1136/bmj-2024-081123)
- Lakens, D. (2017). Equivalence tests: a practical primer for t tests, correlations, and meta-analyses. *Social
  Psychological and Personality Science*, 8(4), 355–362. [doi:10.1177/1948550617697177](https://doi.org/10.1177/1948550617697177)
- Hughes, R. A., Heron, J., Sterne, J. A. C., and Tilling, K. (2019). Accounting for missing data in statistical
  analyses: multiple imputation is not always the answer. *International Journal of Epidemiology*, 48(4), 1294–1304.
  [doi:10.1093/ije/dyz032](https://doi.org/10.1093/ije/dyz032)
- Lakens, D., Adolfi, F. G., Albers, C. J., et al. (2018). Justify your alpha. *Nature Human Behaviour*, 2(3),
  168–171. [doi:10.1038/s41562-018-0311-x](https://doi.org/10.1038/s41562-018-0311-x)
- Lundberg, I., Johnson, R., and Stewart, B. M. (2021). What is your estimand? Defining the target quantity connects
  statistical evidence to theory. *American Sociological Review*, 86(3), 532–565.
  [doi:10.1177/00031224211004187](https://doi.org/10.1177/00031224211004187)
- Maier, M., and Lakens, D. (2022). Justify your alpha: a primer on two practical approaches. *Advances in Methods and
  Practices in Psychological Science*, 5(2). [doi:10.1177/25152459221080396](https://doi.org/10.1177/25152459221080396)
- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., and Mellor, D. T. (2018). The preregistration revolution.
  *Proceedings of the National Academy of Sciences*, 115(11), 2600–2606. [doi:10.1073/pnas.1708274114](https://doi.org/10.1073/pnas.1708274114)
- Sterne, J. A. C., White, I. R., Carlin, J. B., Spratt, M., Royston, P., Kenward, M. G., Wood, A. M., and
  Carpenter, J. R. (2009). Multiple imputation for missing data in epidemiological and clinical research: potential
  and pitfalls. *BMJ*, 338, b2393. [doi:10.1136/bmj.b2393](https://doi.org/10.1136/bmj.b2393)
- Wasserstein, R. L., and Lazar, N. A. (2016). The ASA's statement on p-values: context, process, and purpose. *The
  American Statistician*, 70(2), 129–133. [doi:10.1080/00031305.2016.1154108](https://doi.org/10.1080/00031305.2016.1154108)
- Wasserstein, R. L., Schirm, A. L., and Lazar, N. A. (2019). Moving to a world beyond "p < 0.05". *The American
  Statistician*, 73(sup1), 1–19. [doi:10.1080/00031305.2019.1583913](https://doi.org/10.1080/00031305.2019.1583913)

## Versions

- **0.1** (2026-11-13): first draft, for review by someone in the field.
- **0.2** (2026-11-13): each citation checked against the paper. The estimand entry follows the estimands
  framework (Lundberg, Johnson and Stewart 2021; Kahan et al. 2024) instead of citing a paper on simulation studies;
  CONSORT 2025 replaces CONSORT 2010; Benjamini–Hochberg states its dependence condition; the effect-size, no-difference,
  multiple-tests, preregistration and precedent entries gain the references for what they say.
- **0.3** (2026-12-02): split from experiments.md: effect sizes, no difference, multiple tests, reporting and precedent; unchanged.
- **0.4** (2026-12-02): a new entry, significance-level: the person who supervises sets the level, with its
  reason, before the data are analysed (Maier and Lakens 2022).
- **0.5** (2026-12-02): each entry ends with *Record*, the choices a plan records (those asked of the person who
  supervises marked so); citations in the text are by author and year, the links only under *References*; exceptions to
  a default are a sub-item of it. No default changed.
- **0.6** (2026-12-20): reporting points simulation studies to [simulation/](../simulation/README.md), where they now
  have guides of their own. No other default changed.
- **0.7** (2026-12-21): a new entry, missing-data: how missing values are handled is said in advance; complete cases
  only when their assumption makes them unbiased, otherwise multiple imputation under missing at random with a
  sensitivity analysis (Sterne et al. 2009; Hughes et al. 2019). effect-sizes prefers the outcome's own units to
  standardised sizes (Baguley 2009); no-difference names the two one-sided tests and their 1 − 2α interval form, and
  uses "the smallest difference that matters"; reporting gains *When*, *Why* and *Avoid*, and its citations of CONSORT
  and the EQUATOR Network resolve; precedent gains *Why*; every entry has *Avoid* as a list; multiple-tests lists
  Nosek et al. 2018 among its references; the choices of the person who supervises are marked in *Record*.
