# Surveys: design

Version 0.1 (draft, to be reviewed by someone who works in the field) · 2026-12-21

Before the questionnaire: what the study is for, what information it needs, who is asked, how many, how they are
reached, and what the person who collects the answers is given. The questionnaire is in
[questionnaire.md](questionnaire.md), the analysis in [analysis.md](analysis.md); the routes are in
[README.md](README.md).

## Principle

A survey is designed backwards, from the decision or question it serves to the questions it asks. The problem is
defined first, then the approach (the research questions, hypotheses and the information they need), then the design
(who is asked, how, where and when), and only then is data collected and analysed (Malhotra 2015). Each stage has its
errors: the people asked may not represent the population (coverage, sampling and nonresponse), and the answers may
not measure what they were meant to (measurement). Total survey error names them together, and its lasting use is at
the design stage, to balance the costs of a survey against these errors (Groves and Lyberg 2010).

## terms

- **Survey:** a study that asks a set of people the same questions in a fixed form and analyses their answers.
- **Questionnaire:** the questions as they are asked, with their order, response options and instructions.
- **Question:** one request for an answer; an *item* when it is one of several that measure the same thing.
- **Respondent:** a person who answers.
- **Target population:** the people (or households, firms, customers) about whom the study draws conclusions, defined by
  who they are, where and when.
- **Sampling frame:** the list or procedure from which the people asked are drawn (a customer database, a register, a
  panel, an address list).
- **Sample:** the people selected from the frame to be asked.
- **Information needed:** what the study must learn to answer its research questions, stated before any question is
  written ([approach](#approach)).
- **Level of measurement:** what the numbers given to answers mean: nominal, ordinal, interval or ratio
  ([measurement-level](questionnaire.md#measurement-level)).

## problem

- **When:** any survey, before anything else.
- **Default:** state the decision problem (what the person, the client or the organisation must decide or understand),
  then translate it into the research problem (what is not known that the decision needs). Find out what the problem
  is by discussing it with the decision maker, by interviewing people who know the field, and from existing data
  ([existing-data](#existing-data)) (Malhotra 2015).
  - For example: the decision problem "there are not enough bicycle racks by the building" becomes the research problem
    "how many people will arrive by bicycle next year, and how many racks that needs".
- **Why:** a survey answers the question it was designed for; a research problem that does not match the decision gives
  correct answers to the wrong question (Malhotra 2015).
- **Avoid:**
  - Starting from questions to ask ("let's ask customers what they think") before the decision they serve is stated.
  - A research problem so broad that no finite set of answers settles it.
- **Record:** the decision problem and the research problem (asked of the person who supervises); who was consulted.
- **References:** Malhotra 2015.

## approach

- **When:** once the research problem is stated.
- **Default:** state the research questions, the hypotheses where the study tests any, and the list of information
  needed: each piece of information the answers must give, and which research question it serves (Malhotra 2015).
  Then say what kind of research this is:
  - **Exploratory or conclusive.** Exploratory research gives insight when the information needed is loosely defined:
    small samples that need not represent a population, often qualitative ([qualitative/](../qualitative/README.md)).
    Conclusive research answers a defined question for a decision: the information needed is clearly defined, and the
    sample is meant to represent the population (Malhotra 2015). A survey that is conclusive often follows an
    exploratory stage that found what to ask.
  - **Descriptive or causal.** Descriptive research measures what is (shares, means, how often, who); causal research
    asks what changes what. A survey describes well; a causal claim from survey answers needs a design for it: an
    experiment within the survey ([randomisation](../inference/design.md#randomisation)) or the argument of an
    observational comparison ([confounding](../inference/design.md#confounding)).
- **Why:** the information needed decides the questions ([question-plan](questionnaire.md#question-plan)), and the kind
  of research decides the sample and the claims the answers can support.
- **Avoid:**
  - A causal conclusion from a descriptive survey ("customers who use the app are more satisfied, so the app raises
    satisfaction").
  - Conclusions about a population from an exploratory sample.
- **Record:** the research questions, the hypotheses, the list of information needed, and the kind of research
  (asked of the person who supervises).
- **References:** Malhotra 2015.

## existing-data

- **When:** before deciding to collect new data.
- **Default:** look first for data that already answer the information needed: inside the organisation (customer
  records, sales, earlier surveys) and outside it (official statistics, published surveys and their questionnaires,
  earlier research). Collect new data only for what they do not answer (Malhotra 2015).
  - Questions that earlier surveys asked are a source too: review them before writing new ones, and reuse a question
    word for word when the results are to be compared with that survey ([wording](questionnaire.md#wording))
    (Krosnick and Presser 2010).
- **Why:** existing data are usually cheaper than new data and may suffice; they may also be insufficient for the
  study's aims or contain mistakes, so what they can and cannot answer is stated (Malhotra 2015).
- **Avoid:**
  - Asking respondents what the organisation already records about them.
  - Using existing data without saying how they were collected and what they cover.
- **Record:** the existing data searched and found, what they answer, and what is left for the survey.
- **References:** Malhotra 2015; Krosnick and Presser 2010.

## population-and-frame

- **When:** a survey whose answers are to say something about a group larger than the respondents.
- **Default:** define the target population (who, where, when), then name the sampling frame and say who in the
  population it misses and who outside it it includes (Malhotra 2015; Groves and Lyberg 2010).
  - For example: "students of the university enrolled in 2026–27" is a target population; the university's email list
    is a frame that misses students who do not read it.
- **Why:** conclusions extend only to the population the frame covers; people the frame misses cannot be selected,
  whatever the size of the sample (coverage error in total survey error; Groves and Lyberg 2010).
- **Avoid:**
  - A population defined only as "consumers" or "the public", with no place or time.
  - A frame chosen because it is at hand, with its gaps unstated.
- **Record:** the target population; the frame; who it misses and who it wrongly includes (asked of the person who
  supervises).
- **References:** Malhotra 2015; Groves and Lyberg 2010.

## sampling

- **When:** choosing who in the frame is asked.
- **Default:** say whether the sample is a probability sample (each member of the frame has a known chance of
  selection, not zero) or not, and draw the conclusions that each allows.
  - **A probability sample** (simple random, stratified, cluster, systematic) supports design-based estimates and
    margins of error for the population the frame covers. Strata and clusters change the precision and must enter the
    analysis: analysing a cluster or unequal-probability sample as if it were a simple random sample usually
    underestimates the standard errors (Lumley 2004; [weighting](analysis.md#weighting)).
  - **A sample that is not a probability sample** (a convenience sample, an opt-in online panel, a quota sample, people
    who answer an open link) has no known chances of selection, so design-based estimation does not apply, and
    self-selection can bias the results; its estimates for a population are free of selection bias only under
    conditions the study must argue (Mercer et al. 2017). State those conditions and the variables used to adjust for
    selection, or limit the claims to the people who answered.
  - Which kind to use is asked of the person who supervises: a probability sample may be out of reach for the budget
    or the population, and a study that describes only the people who answered may need none.
- **Why:** the margin of error of a random sample describes sampling error only, and only when selection was random;
  without random selection, design-based estimation is inappropriate and self-selection can bias the results (Mercer et
  al. 2017), and a bias from selection does not shrink as the sample grows.
- **Avoid:**
  - A margin of error computed for a sample that is not a probability sample, as if it were one.
  - "Representative" claimed for a sample because its make-up matches the population on age and sex: it matches the
    population on those variables, not on the others.
- **Record:** the kind of sample, how it is drawn (strata, clusters, quotas, the panel and its recruitment), and, for a
  sample that is not a probability sample, the claims it will support and the variables for any adjustment (asked of
  the person who supervises).
- **References:** Lumley 2004; Mercer et al. 2017.

## sample-size

- **When:** a survey that estimates a share, a mean or a total for a population. A survey that compares groups or tests
  a relationship sizes its sample by [sample-size](../inference/design.md#sample-size) in inference.
- **Default:** fix the sample size in advance from the precision wanted for the main estimates: the margin of error
  `β` (half the width of the confidence interval) and the confidence level, both asked of the person who supervises.
  - **A share** `p`: with a simple random sample from a large population, `n = z² p(1 − p) / β²`, where `z` is the
    normal quantile of the confidence level (1.96 for 95%). `p(1 − p)` is largest at `p = 0.5`, so assuming `p = 0.5`
    gives a sample at least as large as any other value needs; an estimate of `p` from earlier data or a pilot gives a
    smaller one, as uncertain as that estimate.
    - For example: `β = 0.05` at 95% gives `n = 1.96² × 0.25 / 0.05² ≈ 385` with `p = 0.5`, and about 340 with
      `p = 0.67`.
  - **A mean:** `n = z² σ² / β²`, with the standard deviation `σ` assumed and its source given.
  - **A population that is not large relative to the sample** (size `N`): the finite population correction gives
    `n' = n N / (n + N − 1)`; it matters only when `n` is a sizeable share of `N`.
  - **Estimates for subgroups** (by region, by customer type) need the precision wanted in each subgroup, so the size
    is computed for the smallest subgroup reported.
  - **Clusters and weights** lower the precision of a sample of a given size: increase the size by the design effect
    expected ([sampling](#sampling); for clusters, [randomisation](../inference/design.md#randomisation) in inference
    gives `1 + (m − 1)ρ`).
  - **Nonresponse:** the number to invite is the number of answers needed divided by the share expected to answer, with
    that share's source.
  - **Exception:** when the sample size is set by what can be afforded or reached, say so, and state before the data
    what margin of error it gives ([sample-size](../inference/design.md#sample-size)).
- **Why:** the margin of error of a share from a simple random sample is `z √(p(1 − p)/n)`; solving it for `n` gives the
  size above, and each further term (subgroups, clusters, nonresponse) changes the number of answers that reach an
  estimate. The formulas hold for probability samples only ([sampling](#sampling)).
- **Avoid:**
  - A sample size with no stated margin of error, or one taken from what similar surveys used
    ([precedent](../inference/analysis.md#precedent)).
  - The margin of the whole sample reported for estimates of subgroups.
  - A margin of error for a sample that is not a probability sample ([sampling](#sampling)).
- **Record:** the main estimates; the margin of error and the confidence level (asked of the person who supervises);
  the assumed `p` or `σ` with its source; subgroups; the design effect and the expected share answering, with their
  sources; the number of answers needed and the number to invite.
- **References:** Lumley 2004.

## mode

- **When:** choosing how the questions reach respondents: online, by telephone, by post, face to face, or a mix.
- **Default:** choose the mode by who the frame can reach through it, by what the questions need, and by cost (asked
  of the person who supervises), and say what the choice implies for the answers:
  - **With or without an interviewer.** Questions on sensitive topics are answered more honestly without one:
    respondents report more socially undesirable behaviour and opinions on a self-administered questionnaire, online or
    on paper, than to an interviewer (Krosnick and Presser 2010).
  - **Seen or heard.** Lists of options shown on a screen or paper tend to favour the first options; options read aloud
    tend to favour the last ([response-options](questionnaire.md#response-options)) (Krosnick and Presser 2010).
  - **Online questionnaires** state how they were tested, whether answers were required, how many questions were on
    each page and how repeated entries were prevented, so that a reader can judge them (Eysenbach 2004).
- **Why:** the same question can give different answers in different modes, through the presence of an interviewer
  and through how options are presented (Krosnick and Presser 2010).
- **Avoid:**
  - Answers from different modes pooled without saying so.
  - Sensitive questions asked by an interviewer when self-administration is possible.
- **Record:** the mode, and for an online questionnaire the platform, required answers, items per page and the
  protection against repeated entries (Eysenbach 2004).
- **References:** Krosnick and Presser 2010; Eysenbach 2004.

## introduction

- **When:** writing what respondents see before the first question, and choosing any incentive.
- **Default:** tell respondents who is asking, why, how long it takes, what happens to their answers (what is stored,
  where, for how long), that taking part is voluntary, and what incentive there is, if any (Eysenbach 2004; Sharma et
  al. 2021). The reason given may be material (a payment, a voucher, a prize draw, a sample of the product) or the use
  of the study to them or to others (Malhotra 2015); which, and how much, is asked of the person who supervises.
  - The first questions after the introduction address the topic it described ([structure](questionnaire.md#structure)).
- **Why:** the introduction is the respondent's reason to answer and the information their consent rests on
  ([consent-and-data](#consent-and-data)); respondents who know how long the questionnaire takes decide to start with
  that in mind, and a longer stated length lowers the number who start and finish (Galesic and Bosnjak 2009).
- **Avoid:**
  - A stated length shorter than the questionnaire takes.
  - An introduction that suggests which answers are wanted.
- **Record:** the introduction as shown; the incentive, its amount and when it is given (asked of the person who
  supervises).
- **References:** Eysenbach 2004; Sharma et al. 2021; Malhotra 2015; Galesic and Bosnjak 2009.

## consent-and-data

- **When:** any survey of people.
- **Default:** obtain informed consent before the first question, have the study approved by an ethics committee where
  the institution or the law requires it, and ask only for the personal data the analysis needs: each personal
  question (name, email, date of birth, address) is in the question plan with the analysis it serves, or it is not
  asked ([question-plan](questionnaire.md#question-plan)). Personal data are processed only as far as is necessary for
  the purpose (European Union 2016, Article 5(1)(c), in the European Union and the United Kingdom; other laws apply
  elsewhere).
  - In a claimset lab, the answers are personal data until they are anonymised: they stay out of the published package
    unless the respondents consented to it, and the claimset publishes what may be published (aggregate tables, an
    anonymised file).
- **Why:** reports of surveys are expected to state ethics approval, informed consent, and how anonymity and
  confidentiality were kept (Sharma et al. 2021; Eysenbach 2004); each personal question added is a risk to
  respondents and one more reason not to answer.
- **Avoid:**
  - An email address or a name asked "in case it is useful".
  - Respondent-level answers published without consent to it.
- **Record:** the ethics approval (body, reference) or why none was needed; the consent text; the personal data asked
  and why; how answers are stored and anonymised, and what will be published (asked of the person who supervises).
- **References:** European Union 2016; Sharma et al. 2021; Eysenbach 2004.

## collection

- **When:** the plan is fixed and someone other than the agent collects the answers: in a claimset lab, the person who
  supervises fields the survey, and an agent resumes the work with the answers.
- **Default:** before fielding, fix and hand over everything collection needs, and say what comes back:
  - **Handed over:** the questionnaire as it will be fielded (wording, order, response options, routing, which lists are
    randomised), with an identifier for each question; how the sample is drawn or invited; the number of answers
    wanted and the number to invite ([sample-size](#sample-size)); the dates of fieldwork, the reminders, and the rule
    that ends collection, fixed in advance and not decided by looking at the answers
    ([stopping](../inference/design.md#stopping)).
  - **Recorded during fieldwork:** for every case invited, its outcome: answered fully, answered in part, refused, not
    reached, not eligible ([case-outcomes](analysis.md#case-outcomes)); any change to the questionnaire or the
    sampling, with its date and reason.
  - **Comes back:** the answers as exported, unchanged, one row per respondent and one column per question identifier,
    with the export date; the case outcomes; the fieldwork log. In a claimset lab, the export is recorded as data
    received after the plan, which is what the plan intended.
  - **Exception:** answers from a pilot ([pretesting](questionnaire.md#pretesting)) are kept apart and do not enter the
    analysis of the main survey.
- **Why:** a reader can judge an estimate only knowing who was invited and what became of each case (Sharma et al.
  2021; Eysenbach 2004); and the analysis was fixed before the data, which holds only if nothing about collection was
  decided after seeing them ([preregistration](../inference/design.md#preregistration)).
- **Avoid:**
  - Collection extended or stopped early because of what the answers show.
  - A cleaned or recoded file in place of the raw export: cleaning is part of the analysis
    ([careless-responding](analysis.md#careless-responding)).
  - A questionnaire changed during fieldwork without a record of when and for whom.
- **Record:** what was handed over (the questionnaire file and its version, the sampling instructions, the dates and
  the rule that ends collection); what came back (the export and its date, the case outcomes, the fieldwork log).
- **References:** Sharma et al. 2021; Eysenbach 2004.

## References

- European Union (2016). Regulation (EU) 2016/679 of the European Parliament and of the Council of 27 April 2016 on the
  protection of natural persons with regard to the processing of personal data (General Data Protection Regulation).
  *Official Journal of the European Union*, L 119, 1–88. [https://eur-lex.europa.eu/eli/reg/2016/679/oj](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- Eysenbach, G. (2004). Improving the quality of web surveys: the Checklist for Reporting Results of Internet
  E-Surveys (CHERRIES). *Journal of Medical Internet Research*, 6(3), e34.
  [doi:10.2196/jmir.6.3.e34](https://doi.org/10.2196/jmir.6.3.e34)
- Galesic, M., and Bosnjak, M. (2009). Effects of questionnaire length on participation and indicators of response
  quality in a web survey. *Public Opinion Quarterly*, 73(2), 349–360. [doi:10.1093/poq/nfp031](https://doi.org/10.1093/poq/nfp031)
- Groves, R. M., and Lyberg, L. (2010). Total survey error: past, present, and future. *Public Opinion Quarterly*,
  74(5), 849–879. [doi:10.1093/poq/nfq065](https://doi.org/10.1093/poq/nfq065)
- Krosnick, J. A., and Presser, S. (2010). Question and questionnaire design. In P. V. Marsden and J. D. Wright (eds),
  *Handbook of Survey Research*, 2nd edition, 263–313. Bingley: Emerald.
  [https://web.stanford.edu/dept/communication/faculty/krosnick/docs/2010/2010%20Handbook%20of%20Survey%20Research.pdf](https://web.stanford.edu/dept/communication/faculty/krosnick/docs/2010/2010%20Handbook%20of%20Survey%20Research.pdf)
- Lumley, T. (2004). Analysis of complex survey samples. *Journal of Statistical Software*, 9(8), 1–19.
  [doi:10.18637/jss.v009.i08](https://doi.org/10.18637/jss.v009.i08)
- Malhotra, N. K. (2015). *Essentials of Marketing Research: A Hands-On Orientation*. Harlow: Pearson.
- Mercer, A. W., Kreuter, F., Keeter, S., and Stuart, E. A. (2017). Theory and practice in nonprobability surveys.
  *Public Opinion Quarterly*, 81(S1), 250–271.
  [doi:10.1093/poq/nfw060](https://doi.org/10.1093/poq/nfw060)
- Sharma, A., Minh Duc, N. T., Luu Lam Thang, T., Nam, N. H., Ng, S. J., Abbas, K. S., Huy, N. T., Marušić, A., Paul,
  C. L., Kwok, J., Karbwang, J., de Waure, C., Drummond, F. J., Kizawa, Y., Taal, E., Vermeulen, J., Lee, G. H. M.,
  Gyedu, A., To, K. G., Verra, M. L., Jacqz-Aigrain, É. M., Leclercq, W. K. G., Salminen, S. T., Sherbourne, C. D.,
  Mintzes, B., Lozano, S., Tran, U. S., Matsui, M., and Karamouzian, M. (2021). A consensus-based Checklist for
  Reporting of Survey Studies (CROSS). *Journal of General Internal Medicine*, 36(10), 3179–3187.
  [doi:10.1007/s11606-021-06737-1](https://doi.org/10.1007/s11606-021-06737-1)

## Versions

- **0.1** (2026-12-21): first draft, for review by someone in the field. The stages follow the marketing research
  process (Malhotra 2015); the entries on the sample and the mode follow survey methodology.
