# Surveys: the questionnaire

Version 0.1 (draft, to be reviewed by someone who works in the field) · 2026-12-21

Writing the questions: which to ask, in what form, in what order, and how to test them before fielding. The terms are
defined in [design.md](design.md#terms); the routes are in [README.md](README.md).

## Principle

Every question is there because the research needs it, and its form follows from what will be done with its answers.
Before a question is written, the plan says which piece of information needed it gives and how that information will
be analysed; the analysis decides what the answers must be (categories, an order, numbers), and what the answers are
decides what can be computed from them (Malhotra 2015; Stevens 1946). A question that serves no analysis costs the
respondent's time and lowers the quality of the answers to the questions after it (Galesic and Bosnjak 2009; Krosnick
and Presser 2010).

## question-plan

- **When:** before writing the questionnaire, and whenever a question is added.
- **Default:** write a question plan: a table with one row per question, giving its identifier, the piece of
  information needed it serves ([approach](design.md#approach)), the variable it produces, that variable's level of
  measurement ([measurement-level](#measurement-level)), and the analysis or table that uses it. A question with no
  analysis is removed; a piece of information needed with no question is a gap.
  - The question plan is part of the study's plan; the agent drafts it with the person who supervises, and the
    analysis plan refers to questions by their identifiers.
- **Why:** questions must be motivated by the research, and asking what is not needed irritates respondents and
  wastes their effort (Malhotra 2015); answers to questions placed later are faster, shorter and less differentiated,
  so every added question lowers the quality of those after it (Galesic and Bosnjak 2009).
- **Avoid:**
  - Questions added because they "might be interesting".
  - Personal questions (age, income, email) that no analysis uses ([consent-and-data](design.md#consent-and-data)).
  - An analysis that needs a variable no question produces, found only after fieldwork.
- **Record:** the question plan (asked of the person who supervises).
- **References:** Malhotra 2015; Galesic and Bosnjak 2009.

## measurement-level

- **When:** choosing the form of each answer.
- **Default:** ask for an answer at the level of measurement the planned analysis needs, and no lower:
  - **Nominal:** labels with no order (brand bought, region); counts, shares and the mode.
  - **Ordinal:** labels with an order (low, medium, high; a rating scale); also the median and other quantiles, and
    rank correlations.
  - **Interval:** equal distances, no true zero; also the mean, the standard deviation and correlations.
  - **Ratio:** equal distances and a true zero (money spent, times bought, age in years); also ratios ("twice as
    much").

  These are the four levels of Stevens (1946), with the statistics he took each to permit. An answer can be recoded to a
  lower level afterwards (an amount into bands, bands into "above or below"), never to a higher one (Malhotra 2015).
  So a quantity that the analysis uses as a number (in a mean, a regression, a forecast) is asked as a number, with an
  open question for the amount: closed bands of amounts lose information and suggest to respondents what a usual
  answer is (Krosnick and Presser 2010).
  - **Exception:** when respondents are unlikely to give an exact amount (income, for many people), the person who
    supervises chooses between the open amount with a follow-up for those who do not give one ("was it more or less
    than X?"; Krosnick and Presser 2010) and bands from the start; the choice decides which analyses are possible and is
    made with them in view.
  - Whether a rating scale is analysed as ordinal or as interval is a choice of the analysis
    ([rating-scale-analysis](analysis.md#rating-scale-analysis)); the level of measurement does not settle it alone
    (Velleman and Wilkinson 1993).
- **Why:** what can be computed from answers depends on what their numbers mean; information not collected cannot be
  recovered by the analysis, and grouping a quantity into classes loses information about individual differences and
  power, and can produce spurious effects (MacCallum et al. 2002).
- **Avoid:**
  - Bands of an amount asked when the analysis needs the amount.
  - A quantity collected as a number and then split at the median or another point for the analysis (MacCallum et al.
    2002).
  - Codes of a nominal answer (1 = north, 2 = south) used as numbers.
- **Record:** for each question, its level of measurement and the analysis it serves (in the question plan); for an
  amount asked in bands, the reason (asked of the person who supervises).
- **References:** Stevens 1946; Malhotra 2015; Krosnick and Presser 2010; Velleman and Wilkinson 1993; MacCallum et al.
  2002.

## structure

- **When:** ordering the questionnaire.
- **Default:** follow the structure: an introduction ([introduction](design.md#introduction)); the body, from simple
  questions on the topic described in the introduction, through the main and more demanding questions, to the
  demographic and other personal questions; and a closing that says the questionnaire is over and thanks the
  respondent (Malhotra 2015; Krosnick and Presser 2010).
  - **The first questions** address the topic the introduction described, engage interest and are easy to answer:
    neither hard to recall nor sensitive (Krosnick and Presser 2010).
  - **Questions on the same topic** are grouped together and go from general to specific (Krosnick and Presser 2010).
  - **Sensitive and demographic questions** come near the end, where a respondent who has answered the rest is more
    willing to give them (Krosnick and Presser 2010; Malhotra 2015).
  - **Filter questions** route respondents past questions that do not apply to them; when several filters lead to
    follow-up questions, ask all the filters first and the follow-ups after, since respondents who learn that "yes"
    leads to more questions answer later filters "no" (Krosnick and Presser 2010).
  - **The questions the study most depends on** are not placed late in a long questionnaire: answers placed later are
    faster, shorter and less differentiated (Galesic and Bosnjak 2009; Krosnick and Presser 2010).
- **Why:** the first questions shape whether people continue and what they think the survey is about; respondents tire
  as a questionnaire goes on, giving more missing answers, more agreement and less differentiated answers to later
  questions (Krosnick and Presser 2010). Personal questions first make the purpose unclear; demanding questions first
  lead more people to abandon; simple questions left to the end waste the respondents' attention while it is highest
  (Malhotra 2015).
- **Avoid:**
  - Demographic questions first, except a few that decide eligibility.
  - A long questionnaire with its key questions at the end.
  - Filter questions mixed with their follow-ups.
- **Record:** the order of sections and the routing.
- **References:** Malhotra 2015; Krosnick and Presser 2010; Galesic and Bosnjak 2009.

## wording

- **When:** writing each question.
- **Default:** use simple, familiar words and simple syntax; avoid words with more than one meaning; be specific and
  concrete (a stated reference period, a stated object); ask about one thing at a time; avoid leading or loaded
  wording and single or double negations (Krosnick and Presser 2010).
  - **Ask about the dimension itself, not agreement with a statement.** "How would you rate the bread from the local
    bakery?" (from "very bad" to "very good"), not "The bakery's bread is much better than the supermarket's: agree or
    disagree?". Agree/disagree, true/false and yes/no questions draw agreement regardless of content (acquiescence),
    and give less reliable and valid answers than questions whose options name the dimension (Krosnick and Presser
    2010; Saris et al. 2010).
  - **Reuse a question** from an earlier survey or a validated scale when its results are to be compared with that
    survey's, word for word, even if it departs from these rules; review earlier surveys' questions before writing new
    ones (Krosnick and Presser 2010).
- **Why:** respondents who must work out what a question means, or choose between two questions in one, answer less
  accurately; when the task is hard, more respondents take shortcuts to an acceptable answer (Krosnick and Presser
  2010).
- **Avoid:**
  - Double-barrelled questions ("Is the bread fresh and affordable?").
  - Statements that take a side ("The supermarket bread is much worse than …") put for agreement.
  - Vague quantifiers ("often", "regularly") where a number or a frequency per period can be asked.
- **Record:** the questionnaire as fielded; for each question taken from another survey or scale, its source.
- **References:** Krosnick and Presser 2010; Saris et al. 2010.

## response-options

- **When:** a closed question.
- **Default:** make the options exhaustive and mutually exclusive, and say whether one or several may be chosen
  (Krosnick and Presser 2010; Malhotra 2015).
  - **Exhaustive** means every respondent finds an option: "How often do you buy bread? Several times a day / once a
    day / a few times a week / once a week / once a month" leaves out "less than once a month" and "never". An "other"
    option does not make a list exhaustive, since respondents rarely use it; when the options are not known, ask an
    open question first, in a pretest ([pretesting](#pretesting)) (Krosnick and Presser 2010).
  - **Mutually exclusive** means ranges do not overlap ("£1–2", "£2–3" both contain £2).
  - **"Don't know".** Offering it does not improve the quality of answers and draws respondents who would otherwise
    give a meaningful answer (Krosnick and Presser 2010; Krosnick et al. 2002). Whether to offer it is asked of the
    person who supervises: for a question of fact that some respondents cannot know, it may be the true answer; for
    opinions, the evidence is against offering it.
  - **"Prefer not to say"** on a sensitive question lets respondents decline it without abandoning the questionnaire
    (Malhotra 2015); for sensitive questions of opinion or behaviour, an explicit "don't know" gives cover for avoiding
    an undesirable answer (Krosnick and Presser 2010).
  - **Order of options.** Options shown on screen or paper tend to be chosen more when they come first, options read
    aloud more when they come last. For options with no order (brands, reasons), randomise or rotate their order
    across respondents; for a rating scale, use at most two orders (one and its reverse), never a random one (Krosnick
    and Presser 2010).
- **Why:** a missing option forces a wrong answer and overlapping ones an arbitrary choice; the order of options moves
  answers (Krosnick and Presser 2010).
- **Avoid:**
  - "Other" relied on to complete a list.
  - Ranges that overlap or leave gaps.
  - Options of a rating scale shuffled.
- **Record:** for each closed question, whether one or several options may be chosen, whether "don't know" or
  "prefer not to say" is offered (asked of the person who supervises), and how the order of options varies.
- **References:** Krosnick and Presser 2010; Krosnick et al. 2002; Malhotra 2015.

## rating-scales

- **When:** asking for a judgement on a scale (satisfaction, liking, importance, agreement).
- **Default:** label every point of the scale with words that divide it into roughly equal steps, cover the whole
  range of the dimension, and include a midpoint for a dimension that has one (bipolar: from "dislike" to "like")
  (Krosnick and Presser 2010).
  - **The number of points** is asked of the person who supervises. The evidence: common practice varies widely (Likert
    scales most often use 5 points, the semantic differential 7); Krosnick and Presser (2010) conclude from experiments
    that 7 points are probably optimal in many instances for visual administration, with less certainty by telephone;
    reviews find that some characteristics of scales affect the quality of answers, others have shown no effect, and
    others need more research (DeCastellarnau 2018). The same number of points is used for questions whose answers are
    to be compared or combined.
  - **Likert, semantic differential and Stapel scales** all give ordinal answers (Malhotra 2015); how they are analysed
    is in [rating-scale-analysis](analysis.md#rating-scale-analysis).
  - Prefer scales that name the dimension over agree/disagree scales ([wording](#wording)).
- **Why:** respondents must map their judgement onto a point; this works when the points cover the whole range, do not
  overlap in meaning, and mean the same to every respondent; labelling all points with words gives more reliable
  answers than labelling only the ends, and omitting a midpoint leads respondents with a middle view to pick a point
  near it at random (Krosnick and Presser 2010).
- **Avoid:**
  - Labels only at the ends, or labels whose steps are unequal ("poor, good, very good, excellent").
  - Different numbers of points for questions whose answers will be compared or summed.
- **Record:** for each scale, its points and labels, the midpoint, and the number of points with the reason (asked of
  the person who supervises).
- **References:** Krosnick and Presser 2010; DeCastellarnau 2018; Malhotra 2015.

## multi-item-scales

- **When:** a concept that no single question measures well (an attitude, trust, satisfaction with several sides, a
  personality trait), measured by several items combined into a score.
- **Default:** use an existing scale that has been validated for the concept and a similar population, as published
  (its items, wording, response options and scoring), and cite it. Develop a new scale only when none exists, and then
  say why and follow the stages of scale development: items generated and their content judged, pretested, fielded,
  reduced, and the scale's dimensions, reliability and validity tested (Boateng et al. 2018).
  - **Adapting** an existing scale (fewer items, new wording, translation) makes a new instrument whose properties are
    not the published ones: say what was changed, and test it as a new scale ([scale-scores](analysis.md#scale-scores)).
- **Why:** several items reduce the error of a single question, and show when measures meant for one concept do not
  measure the same thing (Krosnick and Presser 2010); developing a scale is a long process whose steps a new scale must
  go through to be trusted (Boateng et al. 2018), and an existing validated scale makes results comparable with other
  studies.
- **Avoid:**
  - Items written for the study and summed into a score with no test of the scale.
  - A validated scale shortened or reworded without saying so.
- **Record:** each scale, its source and any change to it; for a new scale, why none existing fits (asked of the person
  who supervises).
- **References:** Boateng et al. 2018; Krosnick and Presser 2010.

## common-method

- **When:** a survey that relates answers to each other: the predictor and the outcome both come from the same
  respondents in the same questionnaire (satisfaction and loyalty, attitudes and intentions).
- **Default:** say that the relationship is measured by one method, and choose remedies from the procedural ones (in
  the design of the study and the questionnaire) and the statistical ones (in the analysis) reviewed by Podsakoff et
  al. (2003), who also say how to choose them for a given research setting. Which remedies is asked of the person who
  supervises.
- **Why:** method biases, effects of the way answers are collected rather than of the concepts measured, can inflate or
  deflate the relationships between answers (Podsakoff et al. 2003).
- **Avoid:**
  - A correlation between two answers from one questionnaire reported as the relationship between the concepts, with
    no word on the shared method.
- **Record:** the remedies chosen, or why none (asked of the person who supervises).
- **References:** Podsakoff et al. 2003.

## pretesting

- **When:** every questionnaire, before fielding.
- **Default:** test the questionnaire before the main survey, by more than one method where the budget allows, and test
  again after significant changes (Krosnick and Presser 2010):
  - **Without respondents:** an expert review of the questionnaire, and filling it in oneself as a respondent
    (Krosnick and Presser 2010).
  - **Cognitive interviews:** respondents answer the draft questions while saying how they understood and answered
    them, which shows whether a question gives the information its author intends (Beatty and Willis 2007). How many
    interviews, and in how many rounds, is asked of the person who supervises; for example, 5–15 interviews in two or
    three rounds is suggested for scale development (Boateng et al. 2018).
  - **A pilot:** the questionnaire fielded as planned to a small sample, to check routing, timing, the online version's
    usability and technical working (Eysenbach 2004), and the spread of answers; it also gives the share expected to
    answer and estimates for the sample size ([sample-size](design.md#sample-size)).
  - Pilot answers stay out of the analysis of the main survey ([collection](design.md#collection)).
- **Why:** rules of good practice leave most specific choices of wording and order open, so questionnaire design
  remains in part a craft, and testing finds the problems a particular questionnaire has (Krosnick and Presser 2010).
  Small conventional pretests are widely trusted, but there is no scientific evidence that they find a
  questionnaire's major problems, and methods differ in the problems they find (Presser et al. 2004; Krosnick and
  Presser 2010).
- **Avoid:**
  - A questionnaire fielded untested, or tested only by its authors.
  - Changes made after testing and fielded without a further test.
- **Record:** the methods used, with whom, what was found and what was changed (asked of the person who supervises).
- **References:** Krosnick and Presser 2010; Beatty and Willis 2007; Boateng et al. 2018; Presser et al. 2004;
  Eysenbach 2004.

## References

- Beatty, P. C., and Willis, G. B. (2007). Research synthesis: the practice of cognitive interviewing. *Public Opinion
  Quarterly*, 71(2), 287–311. [doi:10.1093/poq/nfm006](https://doi.org/10.1093/poq/nfm006)
- Boateng, G. O., Neilands, T. B., Frongillo, E. A., Melgar-Quiñonez, H. R., and Young, S. L. (2018). Best practices for
  developing and validating scales for health, social, and behavioral research: a primer. *Frontiers in Public
  Health*, 6, 149. [doi:10.3389/fpubh.2018.00149](https://doi.org/10.3389/fpubh.2018.00149)
- DeCastellarnau, A. (2018). A classification of response scale characteristics that affect data quality: a
  literature review. *Quality and Quantity*, 52(4), 1523–1559. [doi:10.1007/s11135-017-0533-4](https://doi.org/10.1007/s11135-017-0533-4)
- Eysenbach, G. (2004). Improving the quality of web surveys: the Checklist for Reporting Results of Internet
  E-Surveys (CHERRIES). *Journal of Medical Internet Research*, 6(3), e34.
  [doi:10.2196/jmir.6.3.e34](https://doi.org/10.2196/jmir.6.3.e34)
- Galesic, M., and Bosnjak, M. (2009). Effects of questionnaire length on participation and indicators of response
  quality in a web survey. *Public Opinion Quarterly*, 73(2), 349–360. [doi:10.1093/poq/nfp031](https://doi.org/10.1093/poq/nfp031)
- Krosnick, J. A., and Presser, S. (2010). Question and questionnaire design. In P. V. Marsden and J. D. Wright (eds),
  *Handbook of Survey Research*, 2nd edition, 263–313. Bingley: Emerald.
  [https://web.stanford.edu/dept/communication/faculty/krosnick/docs/2010/2010%20Handbook%20of%20Survey%20Research.pdf](https://web.stanford.edu/dept/communication/faculty/krosnick/docs/2010/2010%20Handbook%20of%20Survey%20Research.pdf)
- Krosnick, J. A., Holbrook, A. L., Berent, M. K., Carson, R. T., Hanemann, W. M., Kopp, R. J., et al. (2002). The
  impact of "no opinion" response options on data quality: non-attitude reduction or an invitation to
  satisfice? *Public Opinion Quarterly*, 66(3), 371–403.
  [doi:10.1086/341394](https://doi.org/10.1086/341394)
- MacCallum, R. C., Zhang, S., Preacher, K. J., and Rucker, D. D. (2002). On the practice of dichotomization of
  quantitative variables. *Psychological Methods*, 7(1), 19–40. [doi:10.1037/1082-989X.7.1.19](https://doi.org/10.1037/1082-989X.7.1.19)
- Malhotra, N. K. (2015). *Essentials of Marketing Research: A Hands-On Orientation*. Harlow: Pearson.
- Podsakoff, P. M., MacKenzie, S. B., Lee, J.-Y., and Podsakoff, N. P. (2003). Common method biases in behavioral
  research: a critical review of the literature and recommended remedies. *Journal of Applied Psychology*, 88(5),
  879–903. [doi:10.1037/0021-9010.88.5.879](https://doi.org/10.1037/0021-9010.88.5.879)
- Presser, S., Couper, M. P., Lessler, J. T., Martin, E., Martin, J., Rothgeb, J. M., and Singer, E. (2004). Methods for
  testing and evaluating survey questions. *Public Opinion Quarterly*, 68(1), 109–130. [doi:10.1093/poq/nfh008](https://doi.org/10.1093/poq/nfh008)
- Saris, W. E., Revilla, M., Krosnick, J. A., and Shaeffer, E. M. (2010). Comparing questions with agree/disagree
  response options to questions with item-specific response options. *Survey Research Methods*, 4(1), 61–79.
  [doi:10.18148/srm/2010.v4i1.2682](https://doi.org/10.18148/srm/2010.v4i1.2682)
- Stevens, S. S. (1946). On the theory of scales of measurement. *Science*, 103(2684), 677–680.
  [doi:10.1126/science.103.2684.677](https://doi.org/10.1126/science.103.2684.677)
- Velleman, P. F., and Wilkinson, L. (1993). Nominal, ordinal, interval, and ratio typologies are misleading. *The
  American Statistician*, 47(1), 65–72. [doi:10.1080/00031305.1993.10475938](https://doi.org/10.1080/00031305.1993.10475938)

## Versions

- **0.1** (2026-12-21): first draft, for review by someone in the field. The structure of a questionnaire and the link
  from the analysis to the level of measurement follow Malhotra (2015); wording, options, scales and pretesting follow
  Krosnick and Presser (2010).
