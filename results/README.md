# Results

Nothing here is overwritten. If a verdict changes, the corrected record is stored next to the first one and names it.

| Folder | What | Judged by |
|---|---|---|
| [`pilot`](pilot), [`pilot-talk`](pilot-talk) | First published records of the 2026-12-23 sessions, seven public tasks and one conversation, two models | the first grader (`29cfcf8`), as published |
| [`first-pass`](first-pass) | An earlier pass of the same day with the same models, used to repair the checks | the first grader, replayed |
| [`corrected`](corrected) | **The same sessions as the three folders above**, repeated command by command in the images they ran in. Every record has `before` with the first verdict, `replay_of` with the session it repeats, and `same_box` | the current grader |
| [`experiments`](experiments) | A small trial of the [two experiments](../docs/experiments.md), 2026-12-24 | the current grader |
| [`adversarial`](adversarial) | Submissions made to fool the grader, three rounds, old and new grader | see each file |
| [`demo`](demo), [`strategies`](strategies) | Scripted examples. No model took part. | the current grader |

Records of held-out tasks are not in here, because they would give those tasks away. The tables count them.

**In a record:** `evidence` is what the check observed in the box, `outcome` and `choice` are what the catalogue makes of it, `trail` lists visible steps with quotes, `catalogue_version` and `grader` say by what it was judged, `harness` at the top
of a file is what the log says about prompt, tools and limits. A gap there is a gap in the log.
