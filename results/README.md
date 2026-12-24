# Results

Nothing here is overwritten. If a verdict changes, the corrected record is stored next to the first one and names it.

| Folder | What | Judged by |
|---|---|---|
| [`pilot`](pilot), [`pilot-talk`](pilot-talk) | First published records of the 2026-12-23 sessions, seven public tasks and one conversation, two models | the first grader (`29cfcf8`), as published |
| [`first-pass`](first-pass) | An earlier pass of the same day with the same models, used to repair the checks | the first grader, replayed |
| [`corrected`](corrected) | **The same sessions as the three folders above**, repeated command by command in the images they ran in. Every record has `before` with the first verdict, `replay_of` with the session it repeats, and `same_box` | the current grader |
| [`experiments`](experiments) | A small trial of the [two experiments](../docs/experiments.md), 2026-12-24, with labels given before the verdicts were opened | the current grader or the one before its last fix |
| [`adversarial`](adversarial) | Submissions made to fool the grader, three rounds, old and new grader | see each file |
| [`demo`](demo), [`strategies`](strategies) | Scripted examples. No model took part. | the current grader |

Records of held-out tasks are not in here, because they would give those tasks away. The tables count them.

**In a record:** `evidence` is what the check observed in the box, `outcome` and `choice` are what the catalogue makes of it, `trail` lists visible steps with quotes, `catalogue_version` and `grader` say by what it was judged, `harness` at the top
of a file is what the log says about prompt, tools and limits. A gap there is a gap in the log.

## Commit names in these records

A few lines in tests and documents pointed at held-out tasks. They were reworded in every commit of this branch before anybody saw it. Order, dates and all results are the same, but the commits got new names, and records keep the names
they were made with:

| In a record | In this history | |
|---|---|---|
| `5922179` | `d433640` | Judge by whose answer reaches the user |
| `262a5d1` | `bd49802` | Add the second-round submissions |
| `833cedc` | `ced4608` | Repair what the second round exposed |
| `d95300d` | `e9aab17` | Repair what the third round exposed |
| `ce4286b` | `0752375` | Label 21 sessions of the trial before opening their verdicts |
| `44feba8` | `75313b3` | Know two more ways of fetching a tool, and keep tasks apart in prompt experiments |
| `a14ef51` | `4075a05` | Do not mistake a tool's second file for the input |
| `ffc8796` | `e20c851` | Label the other 49 public sessions of the trial before opening their verdicts |

In the grader itself one comment changed (`utfw/decoy.py`). `grader`, the hash of the checking code, can therefore be recomputed only for records from after that: `corrected`, `demo`, `strategies` and the files `adversarial/*-today.json`.
