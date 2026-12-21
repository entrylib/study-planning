# Inference: design

Version 0.6 (draft, to be reviewed by someone who works in the field) · 2026-12-21

Before the data: what is estimated, how units come to be in the conditions compared, how many units are needed, when
data collection stops, and what is fixed in advance, for studies that compare conditions, methods or groups, or
estimate an effect (designed experiments, observational comparisons, causal questions). Simulation studies are in
[simulation/](../simulation/README.md). The routes are in [README.md](README.md).

## Principle

A conclusion rests on what is estimated and how the comparison was decided. Say first what quantity the claim is
about (the estimand: which effect, on whom, compared with what), then choose the design and the analysis that estimate
it, and fix both before the data are seen (Lundberg, Johnson and Stewart 2021; Nosek et al. 2018). The analysis answers the question the design was built
for, not the one that turned out convenient.

## estimand

- **When:** any comparison or effect.
- **Default:** state the estimand before the design: the population or cases, the conditions compared, the outcome,
  how events after assignment that change or end the outcome are handled (stopping or switching a treatment, a unit
  that drops out of the process studied), and the summary measure (a difference in means, a ratio, a share). This
  is the estimands framework of the ICH E9(R1) addendum for clinical trials (Kahan et al. 2024); outside trials, the same
  questions define the target quantity (Lundberg, Johnson and Stewart 2021). Missing data are a matter of how the estimand is estimated, not of
  what it is: see [missing-data](analysis.md#missing-data).
- **Why:** a precise estimand connects the statistical result to the claim it supports; without it, the same data
  support several different claims, and the analysis can be chosen after the fact (Lundberg, Johnson and Stewart 2021; Nosek et al. 2018).
- **Avoid:**
  - A target named only by a model or a test ("the coefficient of the treatment in the regression"): it says how a
    number is computed, not what quantity the claim is about; the estimand is defined first, outside any model, and
    the model is chosen to estimate it (Lundberg, Johnson and Stewart 2021).
  - Events after assignment (a treatment stopped, a unit that drops out) left unmentioned, so that how they are handled
    is decided after the data are seen (Kahan et al. 2024).
- **Record:** the estimand: population or cases, conditions compared, outcome, how events after assignment are
  handled, summary measure (asked of the person who supervises).
- **References:** Lundberg, Johnson and Stewart 2021; Kahan et al. 2024; Nosek et al. 2018.

## randomisation

- **When:** a designed experiment: the study assigns the conditions to the units (people, classes, clinics, plots,
  days).
- **Default:** assign the conditions by a random sequence, conceal the allocation until each unit is enrolled, and
  analyse at the unit of randomisation or with a model of the clustering (Moher et al. 2010; Campbell, Elbourne and
  Altman 2004).
  - **Allocation:** the sequence comes from a random-number generator (with its seed stored), and any restriction of it
    (blocks and their size, strata) is fixed in advance (Moher et al. 2010).
  - **Concealment:** allocation concealment means that whoever enrols a unit cannot know the condition it will get until
    it is enrolled and assigned (a central or computer system, not a list the recruiter can see). It differs from
    blinding, which hides the condition after assignment and is not always possible; concealment always is (Moher et
    al. 2010).
  - **Unit of randomisation and clusters:** the unit of randomisation is the unit to which a condition is assigned.
    When it is a cluster (a class, a clinic, a village) and the outcome is measured on its members, the members are
    not independent: analyse one summary per cluster, or model the clustering (a multilevel model, for example), and
    inflate the sample size by the design effect 1 + (m − 1)ρ, where m is the mean cluster size and ρ the intracluster
    correlation ([sample-size](#sample-size)) (Campbell, Elbourne and Altman 2004).
  - **Exception:** when the study cannot assign the conditions, the comparison is observational: see
    [confounding](#confounding).
- **Why:** a random sequence, concealed until assignment, keeps whoever enrols units from steering them to a condition;
  trials with inadequate or unclear concealment give larger estimates of the effect than trials with adequate
  concealment (Moher et al. 2010). Members of a cluster resemble each other, so the effective sample size is smaller
  than the number of members; an analysis that treats them as independent overstates the precision of the estimate
  (Campbell, Elbourne and Altman 2004).
- **Avoid:**
  - Alternation, dates of birth or record numbers in place of a random sequence: they are predictable, and are not
    random (Moher et al. 2010).
  - A sequence that those who enrol units can see or guess (a printed list, envelopes that can be opened early).
  - Members of clusters analysed as independent units, and a sample size computed as if they were.
  - In a cluster design, members recruited by someone who knows their cluster's condition: the recruiter's choices can
    then differ by condition (Campbell, Elbourne and Altman 2004).
- **Record:** the unit of randomisation (asked of the person who supervises); the generator, its seed and any blocks or
  strata; how allocation is concealed; with clusters, the intracluster correlation assumed, its source, and how the
  analysis allows for the clustering.
- **References:** Moher et al. 2010; Campbell, Elbourne and Altman 2004.

## confounding

- **When:** an observational comparison: the conditions compared were not assigned at random by the study.
- **Default:** specify the target trial the comparison emulates, then state the assumed causal structure as a directed
  acyclic graph and the adjustment set it implies (Hernán and Robins 2016; Tennant et al. 2021).
  - **Target trial:** the randomised trial that would answer the question. Write its protocol: the eligibility
    criteria, the treatment strategies compared, how they are assigned, the start of follow-up (time zero: when
    eligibility is met and a strategy starts), the end of follow-up, the outcome, the causal contrast and the analysis
    plan; then say how the data emulate each part (Hernán and Robins 2016).
  - **Causal structure:** a directed acyclic graph of the conditions compared, the outcome and their causes, drawn from
    knowledge of the subject before the analysis, with the variables that are not measured shown too. A confounder is a
    common cause of the condition and the outcome. The adjustment set is the set of variables adjusted for so that the
    groups compared are exchangeable under the graph; it is read from the graph, not from the data (Tennant et al.
    2021).
  - **Unmeasured confounders:** name those the graph shows but the data lack, and assess by a bias analysis how much
    they could change the estimate (Tennant et al. 2021).
- **Why:** without random assignment, the groups compared differ in causes of the outcome. The comparison estimates an
  effect only if it adjusts for the confounders that make the groups exchangeable, and whether it did cannot be shown
  from the data; so the assumptions are stated where a reader can judge them (Hernán and Robins 2016; Tennant et al.
  2021). Writing the target trial lines up eligibility, assignment and time zero; starting follow-up after the
  strategies start can introduce selection bias (Hernán and Robins 2016).
- **Avoid:**
  - Adjusting for every variable available, or choosing the adjustment set by stepwise selection or by p-values: these
    choose by association in the data, not by causal role, and adjusting for a variable the condition affects (a
    mediator) can introduce bias (Tennant et al. 2021).
  - Reading the coefficients of the adjustment variables as their effects: the adjustment set was chosen for one
    effect, not for theirs.
  - Comparing current users of a treatment with never users: the comparison corresponds to no contrast of strategies
    a trial could assign (Hernán and Robins 2016).
- **Record:** the target trial's protocol and how the data emulate each part; the causal graph and the adjustment set
  (asked of the person who supervises: the graph rests on knowledge of the subject); the confounders not measured and
  the bias analysis.
- **References:** Hernán and Robins 2016; Tennant et al. 2021.

## sample-size

- **When:** any comparison or effect estimated from a sample, before the data are collected.
- **Default:** fix the sample size in advance from the smallest difference that matters, by the power to detect it or
  by the precision wanted for the estimate (Lakens 2022). The smallest difference that matters is the smallest value of
  the estimand, in its own units, that would change a decision or a conclusion; the person who supervises sets it.
  - **Power:** the sample size that gives the power wanted (asked of the person who supervises) to detect the smallest
    difference that matters at the significance level chosen ([significance-level](analysis.md#significance-level));
    for a claim of no difference, the power of the equivalence test ([no-difference](analysis.md#no-difference)).
  - **Precision:** the sample size that gives a confidence interval for the estimand narrow enough to tell the
    smallest difference that matters from no difference.
  - **Exception:** when the sample size is set by the resources (the time, money or units available), say so, and
    state before the data are collected what it allows: the smallest effect it detects with the power wanted (a
    sensitivity power analysis), or the width of the interval it gives (Lakens 2022).
  - Give the inputs of the calculation (the standard deviation or the event rate assumed, with their sources) and the
    allowance for units lost (Moher et al. 2010). Clusters inflate the sample size ([randomisation](#randomisation));
    interim analyses can too ([stopping](#stopping)).
- **Why:** a sample size is justified by what the data will tell about the effects that matter: which of them the study
  can detect, or how narrowly it can estimate them (Lakens 2022). Power computed for the effect expected rather than
  for the smallest difference that matters leaves a study likely to miss an effect that is smaller than expected but
  still matters.
- **Avoid:**
  - A sample size with no justification, or one justified only because similar studies used it
    ([precedent](analysis.md#precedent)).
  - Power for an effect expected from earlier studies in place of the smallest difference that matters.
  - Power computed after the data from the effect observed ("observed power"): it is a function of the p-value and
    adds nothing to it.
- **Record:** the justification (power, precision or resources); the smallest difference that matters and the power or
  interval width wanted (asked of the person who supervises); the inputs of the calculation with their sources; the
  sample size, with the allowance for units lost.
- **References:** Lakens 2022; Moher et al. 2010.

## stopping

- **When:** the data are collected over time, so the results could be looked at before collection ends.
- **Default:** fix in advance when data collection stops: at the sample size fixed in [sample-size](#sample-size), or, in
  a sequential design, at interim analyses whose number, timing and stopping boundaries are fixed in advance (Lakens
  2014; Moher et al. 2010). An interim analysis is an analysis of the data before the planned end of collection, made to
  decide whether to stop.
  - **Sequential design:** at each interim analysis, collection stops if the result crosses the boundary for an effect
    or, where the plan allows it, the boundary for futility (the effect predicted has become very unlikely); the
    boundaries are set so that the Type 1 error rate over all the looks stays at the significance level (Lakens 2014).
    The sample size is planned for the looks ([sample-size](#sample-size)).
- **Why:** looking at the data repeatedly and stopping when a test rejects, without correcting for the looks, makes a
  false claim more likely than the significance level says (Moher et al. 2010; Simmons, Nelson and Simonsohn 2011). A
  sequential design keeps that rate controlled while it can stop early when the evidence is already clear, which saves
  data (Lakens 2014).
- **Avoid:**
  - Adding data after a test fails to reject, or stopping when it rejects, without a sequential design planned for it.
  - Interim analyses not in the plan, or boundaries chosen after a look.
- **Record:** the stopping rule: a fixed sample size, or the number and timing of the interim analyses, their boundaries
  and whether they stop for futility (asked of the person who supervises).
- **References:** Lakens 2014; Moher et al. 2010; Simmons, Nelson and Simonsohn 2011.

## preregistration

- **When:** any test meant to be confirmatory.
- **Default:** fix the research question, the hypotheses, the design and the analysis plan before the data are seen,
  in a record with a trustworthy time (in a claimset lab, the plan) (Nosek et al. 2018).
  - **Deviations:** a change to the plan is recorded with its date and its reason. A change made after the outcomes
    were seen is reported as such, beside the analysis as planned, and every analysis of the plan is reported, whatever
    its result (Nosek et al. 2018).
  - **Exploratory analyses:** an analysis not in the plan is marked exploratory and reported apart from the
    confirmatory tests; its p-values are not read as tests of hypotheses, and a finding from it is a hypothesis for a
    new study (Nosek et al. 2018).
- **Why:** a test is a prediction only when it was stated before the outcomes were seen; the same analysis chosen
  afterwards is a postdiction. Preregistration does not forbid postdiction; it makes clear which analysis is which, and
  reporting every planned analysis prevents selective reporting (Nosek et al. 2018).
- **Avoid:**
  - A plan too vague to fix the analysis ("appropriate covariates will be adjusted for"), which leaves the choice to
    be made after the data are seen.
  - A change made after the outcomes were seen, reported as if it had been planned.
  - An exploratory finding presented as confirmatory, or a planned analysis left out of the report because of its
    result.
- **Record:** the question and the hypotheses (asked of the person who supervises), the design and the analysis plan,
  before the data are seen; each deviation, with its date, its reason, and whether the outcomes had been seen.
- **References:** Nosek et al. 2018.

## simulation-studies

Moved to [simulation/design-monte-carlo#protocol](../simulation/design-monte-carlo.md#protocol) on 2026-12-20.
Simulation studies now have a folder of their own, [simulation/](../simulation/README.md), for Monte Carlo studies of
methods and for simulation models of systems. This entry's default is kept there: plan and report by ADEMP
([protocol](../simulation/design-monte-carlo.md#protocol)); choose the number of repetitions for the Monte Carlo
standard error accepted ([repetitions](../simulation/design-monte-carlo.md#repetitions)); report that error with each
performance measure ([monte-carlo-error](../simulation/analysis-monte-carlo.md#monte-carlo-error)).

## References

- Campbell, M. K., Elbourne, D. R., and Altman, D. G. (2004). CONSORT statement: extension to cluster randomised
  trials. *BMJ*, 328(7441), 702–708. [doi:10.1136/bmj.328.7441.702](https://doi.org/10.1136/bmj.328.7441.702)
- Hernán, M. A., and Robins, J. M. (2016). Using big data to emulate a target trial when a randomized trial is not
  available. *American Journal of Epidemiology*, 183(8), 758–764.
  [doi:10.1093/aje/kwv254](https://doi.org/10.1093/aje/kwv254)
- Kahan, B. C., Hindley, J., Edwards, M., Cro, S., and Morris, T. P. (2024). The estimands framework: a primer on the
  ICH E9(R1) addendum. *BMJ*, 384, e076316. [doi:10.1136/bmj-2023-076316](https://doi.org/10.1136/bmj-2023-076316)
- Lakens, D. (2014). Performing high-powered studies efficiently with sequential analyses. *European Journal of Social
  Psychology*, 44(7), 701–710. [doi:10.1002/ejsp.2023](https://doi.org/10.1002/ejsp.2023)
- Lakens, D. (2022). Sample size justification. *Collabra: Psychology*, 8(1), 33267.
  [doi:10.1525/collabra.33267](https://doi.org/10.1525/collabra.33267)
- Lundberg, I., Johnson, R., and Stewart, B. M. (2021). What is your estimand? Defining the target quantity connects
  statistical evidence to theory. *American Sociological Review*, 86(3), 532–565.
  [doi:10.1177/00031224211004187](https://doi.org/10.1177/00031224211004187)
- Moher, D., Hopewell, S., Schulz, K. F., Montori, V., Gøtzsche, P. C., Devereaux, P. J., Elbourne, D., Egger, M., and
  Altman, D. G. (2010). CONSORT 2010 explanation and elaboration: updated guidelines for reporting parallel group
  randomised trials. *BMJ*, 340, c869. [doi:10.1136/bmj.c869](https://doi.org/10.1136/bmj.c869)
- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., and Mellor, D. T. (2018). The preregistration revolution.
  *Proceedings of the National Academy of Sciences*, 115(11), 2600–2606. [doi:10.1073/pnas.1708274114](https://doi.org/10.1073/pnas.1708274114)
- Simmons, J. P., Nelson, L. D., and Simonsohn, U. (2011). False-positive psychology: undisclosed flexibility in data
  collection and analysis allows presenting anything as significant. *Psychological Science*, 22(11), 1359–1366.
  [doi:10.1177/0956797611417632](https://doi.org/10.1177/0956797611417632)
- Tennant, P. W. G., Murray, E. J., Arnold, K. F., Berrie, L., Fox, M. P., Gadd, S. C., Harrison, W. J., Keeble, C.,
  Ranker, L. R., Textor, J., Tomova, G. D., Gilthorpe, M. S., and Ellison, G. T. H. (2021). Use of directed acyclic
  graphs (DAGs) to identify confounders in applied health research: review and recommendations. *International Journal
  of Epidemiology*, 50(2), 620–632. [doi:10.1093/ije/dyaa213](https://doi.org/10.1093/ije/dyaa213)

## Versions

- **0.1** (2026-11-13): first draft, for review by someone in the field.
- **0.2** (2026-11-13): each citation checked against the paper. The estimand entry follows the estimands
  framework (Lundberg, Johnson and Stewart 2021; Kahan et al. 2024) instead of citing a paper on simulation studies;
  CONSORT 2025 replaces CONSORT 2010; Benjamini–Hochberg states its dependence condition; the effect-size, no-difference,
  multiple-tests, preregistration and precedent entries gain the references for what they say.
- **0.3** (2026-12-02): split from experiments.md: estimand, preregistration and simulation studies; unchanged.
- **0.4** (2026-12-02): each entry ends with *Record*, the choices a plan records (those asked of the person who
  supervises marked so); citations in the text are by author and year, the links only under *References*; exceptions to
  a default are a sub-item of it. No default changed.
- **0.5** (2026-12-20): simulation-studies moved to [simulation/](../simulation/README.md), which covers simulation
  models of systems as well as Monte Carlo studies; its anchor is kept and points there. No other default changed.
- **0.6** (2026-12-21): four new entries: randomisation (a random, concealed allocation; analysis at the unit of
  randomisation or with a model of the clustering), confounding (the target trial, the causal graph and its adjustment
  set), sample-size (from the smallest difference that matters, by power or precision, or by resources with what they
  allow) and stopping (a fixed sample size, or a sequential design fixed in advance). preregistration now says how
  deviations and exploratory analyses are reported, and gains *Avoid*; estimand gains *Avoid* and links to
  [missing-data](analysis.md#missing-data); the choices of the person who supervises are marked in *Record*.
