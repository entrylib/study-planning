# Surveys and questionnaires

Guides for studies that ask people questions in a fixed form and analyse their answers: a survey of a population, a
questionnaire given to customers, employees, students or patients, a panel recruited online. Marketing research,
sociology, psychology, political science and public health share the method; the guides are written for all of them.
Open interviews and focus groups are qualitative: see [qualitative/](../qualitative/README.md).

A survey is planned backwards from what will be done with its answers. The plan says what decision or question the
study serves, what information that needs, how each piece of information will be analysed, and only then which
questions to ask and in what form. In a claimset lab, the agent plans the survey with the person who supervises it,
the person collects the data, and an agent resumes the work with the answers: [collection](design.md#collection)
says what the plan hands over and what comes back.

The terms (survey, questionnaire, question, respondent, target population, sampling frame, sample, information
needed, level of measurement) are defined at the top of [design.md](design.md#terms).

| Guide | What it covers | Status |
|---|---|---|
| [design.md](design.md) | the problem and the approach; existing data first; the population, the frame and the sample; the sample size for an estimate; the mode; the introduction and incentives; consent and personal data; handing the collection over | draft, v0.1 |
| [questionnaire.md](questionnaire.md) | the question plan; the level of measurement each analysis needs; the structure of a questionnaire; wording; response options; rating scales; scales of several questions; pretesting | draft, v0.1 |
| [analysis.md](analysis.md) | the outcome of every case and the response rate; screening careless answers; weighting and the variance of weighted estimates; analysing rating scales; scores of several questions; reporting | draft, v0.1 |

## Routes

### A survey that estimates something about a population (a share, a mean, a total)

1. The study: [problem](design.md#problem), [approach](design.md#approach), [existing-data](design.md#existing-data).
2. Who is asked: [population-and-frame](design.md#population-and-frame), [sampling](design.md#sampling),
   [sample-size](design.md#sample-size).
3. How they are asked: [mode](design.md#mode), [introduction](design.md#introduction),
   [consent-and-data](design.md#consent-and-data).
4. The questionnaire: [question-plan](questionnaire.md#question-plan),
   [measurement-level](questionnaire.md#measurement-level), [structure](questionnaire.md#structure),
   [wording](questionnaire.md#wording), [response-options](questionnaire.md#response-options), with rating scales
   [rating-scales](questionnaire.md#rating-scales), with a construct measured by several questions
   [multi-item-scales](questionnaire.md#multi-item-scales); then [pretesting](questionnaire.md#pretesting).
5. The plan fixed before the data: [preregistration](../inference/design.md#preregistration), with the screening rules
   of [careless-responding](analysis.md#careless-responding) and the weighting of [weighting](analysis.md#weighting).
6. [collection](design.md#collection).
7. Analysis: [case-outcomes](analysis.md#case-outcomes), [careless-responding](analysis.md#careless-responding),
   [weighting](analysis.md#weighting), [rating-scale-analysis](analysis.md#rating-scale-analysis),
   [scale-scores](analysis.md#scale-scores), [missing-data](../inference/analysis.md#missing-data),
   [reporting](analysis.md#reporting).

### A survey that tests a relationship or a difference between groups

The route above, with the comparison from [inference/](../inference/README.md): the
[estimand](../inference/design.md#estimand) before step 2, the [sample-size](../inference/design.md#sample-size) of a
comparison in place of the sample size for an estimate, and [effect-sizes](../inference/analysis.md#effect-sizes) and
[multiple-tests](../inference/analysis.md#multiple-tests) in the analysis. Answers to one questionnaire measure cause
and outcome together: see [common-method](questionnaire.md#common-method).

### A survey experiment (versions of a question, vignettes, conjoint)

The route of a survey, with the assignment of versions from [randomisation](../inference/design.md#randomisation)
and the sample size of a comparison ([sample-size](../inference/design.md#sample-size)).

### An exploratory questionnaire (a few people, to find what to ask)

Exploration comes before a survey, not in place of it: [approach](design.md#approach); open questions are analysed as
qualitative material ([qualitative/](../qualitative/README.md)).
