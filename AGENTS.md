# Working on this repository

- A field is a folder named by the kind of study (`prediction/`, `inference/`, `qualitative/`, `simulation/`, `survey/`). Its README routes each
  kind of study to the entries it needs, in order, so that an agent reads those entries and not whole guides. Keep
  the routes current when an entry is added.
- Each guide is one file for one stage of planning (`design.md`, `evaluation.md`, `analysis.md`): a principle, then
  entries under stable anchors (`## mean-forecasts`), then references and versions. The README says what an entry
  holds: *When*, *Default* (the rule in its first sentence; an exception as a sub-item *Exception:*), *Why*, *Avoid*
  (a list), *Record* (the choices a plan records; the person's to make marked "asked of the person who supervises")
  and *References*.
- One term for one idea, defined once in the guide and never swapped for a synonym (test set, not also "holdout";
  training set, not also "in-sample").
- Cite by author and year in the text, without links; the full reference with its DOI or stable URL goes only under
  the guide's *References*, beginning with the name it is cited by and the year in parentheses. `claimset guide`
  matches citations to references this way: check that each entry's citations resolve.
- An anchor never changes meaning and is never removed: a withdrawn default stays, marked withdrawn, with the reason.
  A guide or an entry that moves leaves its old anchor behind, in a stub at the old path that points to the new one.
- A changed default is a new version of its guide, listed under *Versions* at its end.
- Every default rests on an argument and on references a reader can check (DOI, or a stable URL). Never add a
  reference you have not checked exists and says what the entry cites it for. A precedent is not a reason.
- Text is written for LLM readers as much as for people: plain, explicit, one meaning per term.

## Pull requests

- Keep the description short: a bulleted list of what was done, each item one or two sentences. No other sections.
- Pull requests are reviewed and merged by a maintainer, never by the author's agent.
