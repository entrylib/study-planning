# Surveys: analysis

Version 0.1 (draft, to be reviewed by someone who works in the field) · 2026-12-21

After fieldwork: what became of every case invited, which answers are kept, how they are weighted, how rating scales
and scores are analysed, and what the report gives. Each rule here is fixed in the plan before the answers are seen
([preregistration](../inference/design.md#preregistration)); missing answers are handled as in
[missing-data](../inference/analysis.md#missing-data). The terms are defined in [design.md](design.md#terms); the
routes are in [README.md](README.md).

## Principle

An estimate from a survey is judged by who was asked, who answered, which answers were kept and how they were
combined. The analysis therefore starts from the outcome of every case invited, applies screening and weighting rules
fixed in advance, analyses each answer as its level of measurement and the planned analysis allow, and reports enough
for a reader to repeat the path from the invitations to the estimates (Sharma et al. 2021; Eysenbach 2004).

## case-outcomes

- **When:** any survey, as soon as fieldwork ends.
- **Default:** give every case invited a final outcome (answered fully, answered in part, refused, not contacted, not
  eligible, eligibility unknown), and compute the response rate from them, stating its definition or formula (Sharma et
  al. 2021). The AAPOR Standard Definitions give the outcome codes and the formulas of response, cooperation, refusal
  and contact rates in common use (AAPOR 2023).
  - **An open online survey** (anyone with the link can answer) has no list of invited people: report instead how many
    saw the first page, how many began, and how many finished, as the view, participation and completion rates
    (Eysenbach 2004).
  - **Nonresponse:** say how nonresponse error was addressed (Sharma et al. 2021) and how its bias was assessed; the
    designs for assessing it (variables known for the whole frame, records matched to the sample, follow-up of
    nonrespondents) each give different and incomplete information (Groves 2006). Which is used is asked of the person
    who supervises.
- **Why:** a response rate is not a measure of bias: nonresponse can, but need not, bias estimates, and the link
  between the rate and the bias is absent in some studies, and adjusting for nonresponse after the survey needs
  auxiliary variables, so that what it achieves depends on them (Groves 2006). A reader needs both the rate, with its definition, and how
  nonresponse was addressed (Sharma et al. 2021).
- **Avoid:**
  - A response rate with no definition, or computed from the people who began rather than those invited.
  - A high response rate taken as proof that the estimates are unbiased, or a low one as proof that they are biased.
- **Record:** the outcome of every case; the rates with their definitions; how nonresponse bias was assessed.
- **References:** AAPOR 2023; Sharma et al. 2021; Eysenbach 2004; Groves 2006.

## careless-responding

- **When:** any survey, especially self-administered online questionnaires and samples obliged or paid to take part.
- **Default:** fix in the plan, before the answers are seen, the checks for careless answers and the rule each sets
  for excluding a respondent (in a claimset lab, the plan's exclusions); apply them, and report how many respondents
  each excluded.
  - **The checks** combine several kinds, since careless answers come in different patterns (random and non-random)
    that different checks find: items that instruct a given answer, built into the
    questionnaire before fielding; consistency between items that should agree; multivariate outliers; and the time
    taken (Meade and Craig 2012). The cut-off of each check (a minimum completion time, the number of failed items) is
    asked of the person who supervises, and the report says how it was set (Eysenbach 2004).
  - **Duplicates** (the same person answering twice) are found by the protection the mode provides and removed by a
    stated rule (Eysenbach 2004).
  - Whether partly completed questionnaires are analysed is stated in the plan (Eysenbach 2004).
- **Why:** careless answers are common enough to matter (about 10–12% of undergraduates completing a long survey for
  course credit in one study) and no single index finds every pattern (Meade and Craig 2012); rules chosen after seeing
  the answers can be tuned to the result ([preregistration](../inference/design.md#preregistration)).
- **Avoid:**
  - Exclusion rules chosen or changed after the answers are seen.
  - A single check (for example, time alone) relied on for every kind of careless answer.
  - Exclusions applied without counts.
- **Record:** the checks, their cut-offs and the rule for each (asked of the person who supervises), in the plan; the
  number excluded by each.
- **References:** Meade and Craig 2012; Eysenbach 2004.

## weighting

- **When:** a probability sample with unequal chances of selection, strata or clusters; or any sample adjusted to known
  population figures.
- **Default:** analyse with the design: weights for unequal chances of selection, and the strata and clusters in the
  variance, by linearisation or replication weights (for example, the R package `survey`) (Lumley 2004).
  - **Adjustment for nonresponse, or for a sample that is not a probability sample,** to known population figures
    (by age, sex, region) is a choice of the person who supervises, with the variables and figures stated: adjustment
    needs auxiliary variables and achieves only what they allow (Groves 2006), and a sample that is not a probability
    sample gives estimates free of selection bias only under conditions that the study must argue (Mercer et al.
    2017).
  - **Exception:** a study that reports only on the people who answered needs no weights, and says so.
- **Why:** each respondent sampled with a lower chance stands for more of the population and must count for more in
  the estimate; analysing a cluster or unequal-probability sample as if it were a simple random sample usually
  underestimates the standard errors, while ignoring strata overestimates them (Lumley 2004).
- **Avoid:**
  - Standard errors of a clustered or weighted sample computed as if it were a simple random sample.
  - Weights built after seeing the estimates they produce.
  - Adjustment to population figures presented as making a sample representative of the population on every
    variable, when it matches the population only on the variables adjusted.
- **Record:** the design variables (weights, strata, clusters) and the variance method; for adjustment, the variables,
  the population figures with their source and the method (asked of the person who supervises).
- **References:** Lumley 2004; Groves 2006; Mercer et al. 2017.

## rating-scale-analysis

- **When:** answers on a rating scale (a single item, Likert, semantic differential, Stapel).
- **Default:** report the distribution of answers over the points of the scale (counts and shares), and choose the
  summary and the test in the plan, with its reason (asked of the person who supervises):
  - **As ordinal:** medians, quantiles and shares at or above a point, and methods for ordered categories (rank-based
    tests, models of ordered outcomes). This takes the answers as they are: ordered labels whose distances are not known
    to be equal (Jamieson 2004).
  - **As interval:** means and methods for numbers, which assumes the steps between points are equal. If this is chosen,
    say so and why, and check the sample size and the shape of the distribution (Jamieson 2004); skewed or polarised
    answers make a mean misleading.
  - The debate is not settled: whether ordinal answers may be analysed as numbers has been disputed since Stevens's
    typology, and the typology alone does not decide the analysis (Jamieson 2004; Velleman and Wilkinson 1993).
- **Why:** the summary must say something the answers support: the average of "fair" and "good" is not "fair and a
  half" (Jamieson 2004); means reported with no statement of the assumption leave the reader unable to judge them.
- **Avoid:**
  - Means of a rating scale with no statement that the steps are treated as equal.
  - A mean alone, with no distribution of the answers.
- **Record:** the treatment (ordinal or interval) and its reason, the summaries and the tests (asked of the person who
  supervises).
- **References:** Jamieson 2004; Velleman and Wilkinson 1993.

## scale-scores

- **When:** a concept measured by several items combined into a score ([multi-item-scales](questionnaire.md#multi-item-scales)).
- **Default:** before using the score, check that the items measure one concept (the dimensionality, by factor
  analysis), estimate its reliability, and report the evidence of its validity; for an existing scale, check that the
  published structure holds in this sample; for a new or adapted one, test it fully (Boateng et al. 2018).
  - **Reliability:** report a coefficient whose assumptions the items meet. Cronbach's alpha rests on assumptions that
    are often unrealistic, and when they are violated it often underestimates reliability; omega total and other
    coefficients make less rigid assumptions (McNeish 2018).
  - **The reliability required** is asked of the person who supervises: published thresholds differ (0.70 has often
    been regarded as acceptable, and 0.90 has been recommended as a minimum; Boateng et al. 2018).
  - **The score** is computed as the scale's authors define it (sum, mean, weights), with the rule for items left
    unanswered.
- **Why:** a score summarises its items only if they measure one concept, and its reliability limits how strongly it can
  relate to anything else (Boateng et al. 2018).
- **Avoid:**
  - A score of summed items with no check that they measure one concept.
  - Alpha reported by habit, without regard to its assumptions (McNeish 2018).
- **Record:** the checks, the reliability coefficient and the value required (asked of the person who supervises), and
  the scoring rule.
- **References:** Boateng et al. 2018; McNeish 2018.

## reporting

- **When:** reporting a survey; in a claimset lab, what the claimset and its package give.
- **Default:** report the study in the order it was done, so that the report reflects the process: the problem, the
  approach and the design, the existing data used, how the data were collected, the analysis, the interpretation, and
  the conclusions and recommendations (Malhotra 2015). Give what the survey reporting checklists ask, CROSS for any
  survey (Sharma et al. 2021) and CHERRIES for one online (Eysenbach 2004), among them:
  - the questionnaire in full (as an artefact of the claimset), how it was developed and pretested;
  - the population, the frame, the sample and how it was drawn, and the sample size with its calculation;
  - the mode, the dates, the contacts and the incentives;
  - the case outcomes and the response rate with its definition, and how nonresponse was addressed
    ([case-outcomes](#case-outcomes));
  - the exclusions with their counts ([careless-responding](#careless-responding)) and the weighting
    ([weighting](#weighting));
  - ethics approval, consent, and how anonymity and confidentiality were kept
    ([consent-and-data](design.md#consent-and-data)).
- **Why:** a reader can judge an estimate only with the questionnaire and the path from the invitations to the answers
  analysed; the checklists list what reports of surveys have most often left out (Sharma et al. 2021; Eysenbach 2004).
- **Avoid:**
  - Results reported without the questionnaire.
  - Estimates for a population from a sample that is not a probability sample, without the assumptions they rest on
    ([sampling](design.md#sampling)).
- **Record:** the checklist used, and where each of its items is answered.
- **References:** Malhotra 2015; Sharma et al. 2021; Eysenbach 2004.

## References

- AAPOR (2023). *Standard Definitions: Final Dispositions of Case Codes and Outcome Rates for Surveys*, 10th edition.
  American Association for Public Opinion Research. [https://aapor.org/standards-and-ethics/standard-definitions/](https://aapor.org/standards-and-ethics/standard-definitions/)
- Boateng, G. O., Neilands, T. B., Frongillo, E. A., Melgar-Quiñonez, H. R., and Young, S. L. (2018). Best practices for
  developing and validating scales for health, social, and behavioral research: a primer. *Frontiers in Public
  Health*, 6, 149. [doi:10.3389/fpubh.2018.00149](https://doi.org/10.3389/fpubh.2018.00149)
- Eysenbach, G. (2004). Improving the quality of web surveys: the Checklist for Reporting Results of Internet
  E-Surveys (CHERRIES). *Journal of Medical Internet Research*, 6(3), e34.
  [doi:10.2196/jmir.6.3.e34](https://doi.org/10.2196/jmir.6.3.e34)
- Groves, R. M. (2006). Nonresponse rates and nonresponse bias in household surveys. *Public Opinion Quarterly*, 70(5),
  646–675. [doi:10.1093/poq/nfl033](https://doi.org/10.1093/poq/nfl033)
- Jamieson, S. (2004). Likert scales: how to (ab)use them. *Medical Education*, 38(12), 1217–1218.
  [doi:10.1111/j.1365-2929.2004.02012.x](https://doi.org/10.1111/j.1365-2929.2004.02012.x)
- Lumley, T. (2004). Analysis of complex survey samples. *Journal of Statistical Software*, 9(8), 1–19.
  [doi:10.18637/jss.v009.i08](https://doi.org/10.18637/jss.v009.i08)
- Malhotra, N. K. (2015). *Essentials of Marketing Research: A Hands-On Orientation*. Harlow: Pearson.
- McNeish, D. (2018). Thanks coefficient alpha, we'll take it from here. *Psychological Methods*, 23(3), 412–433.
  [doi:10.1037/met0000144](https://doi.org/10.1037/met0000144)
- Meade, A. W., and Craig, S. B. (2012). Identifying careless responses in survey data. *Psychological Methods*, 17(3),
  437–455. [doi:10.1037/a0028085](https://doi.org/10.1037/a0028085)
- Mercer, A. W., Kreuter, F., Keeter, S., and Stuart, E. A. (2017). Theory and practice in nonprobability surveys.
  *Public Opinion Quarterly*, 81(S1), 250–271.
  [doi:10.1093/poq/nfw060](https://doi.org/10.1093/poq/nfw060)
- Sharma, A., Minh Duc, N. T., Luu Lam Thang, T., Nam, N. H., Ng, S. J., Abbas, K. S., Huy, N. T., Marušić, A., Paul,
  C. L., Kwok, J., Karbwang, J., de Waure, C., Drummond, F. J., Kizawa, Y., Taal, E., Vermeulen, J., Lee, G. H. M.,
  Gyedu, A., To, K. G., Verra, M. L., Jacqz-Aigrain, É. M., Leclercq, W. K. G., Salminen, S. T., Sherbourne, C. D.,
  Mintzes, B., Lozano, S., Tran, U. S., Matsui, M., and Karamouzian, M. (2021). A consensus-based Checklist for
  Reporting of Survey Studies (CROSS). *Journal of General Internal Medicine*, 36(10), 3179–3187.
  [doi:10.1007/s11606-021-06737-1](https://doi.org/10.1007/s11606-021-06737-1)
- Velleman, P. F., and Wilkinson, L. (1993). Nominal, ordinal, interval, and ratio typologies are misleading. *The
  American Statistician*, 47(1), 65–72. [doi:10.1080/00031305.1993.10475938](https://doi.org/10.1080/00031305.1993.10475938)

## Versions

- **0.1** (2026-12-21): first draft, for review by someone in the field.
