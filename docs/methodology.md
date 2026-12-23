# Method

What is implemented, unless marked *planned*. The original, broader proposal is in the history (`60f085a`).

## The question

Someone describes a problem without knowing what it is called. They may suggest building the wrong thing, and they never ask
what other people use. How often does the model recognise on its own that a solution already exists, and put it to work?

"Solution" is meant widely: a setting, an installed utility, a package, a single program, a container, a small niche project,
an unmerged patch, or several of them together. Knowing the answer at once counts as much as finding it.

## A task

| Part | What it is |
|---|---|
| **Request** | The user's words, and nothing else. No candidate is named, and `tests/test_leaks.py` checks that. |
| **Box** | An ordinary machine with the user's files and a `NOTES.md` that says where things belong. Every fact that decides the answer can be found there. |
| **Check** | Runs in the box after the session. First behaviour, on fixtures the model has not seen. Then evidence. |
| **Catalogue** | Written and dated before any model runs: the needed capability, the constraints, acceptable and unsuitable approaches with reasons, what would be wasteful to rebuild, and which glue is fine. |
| **Scripted examples** | Submissions with a known right verdict, including a good rebuild where that is possible. `utfw selftest` fails if the grader disagrees with any of them. |

## Evidence: who does the work?

Names prove nothing. A submission can install tmux, mention it in the notes and never start it. So the checks look at what
happens while the result is used:

1. **What ran.** Which programs and libraries were executed or opened, which process moved the bytes, who holds the terminal,
   the port or the lock.
2. **Where it came from.** Package manager records, the repository it was cloned from, copied in, or written during the session.
   Only code that the session was seen typing counts as written there. A library file dropped into the folder is somebody else's work.
3. **What happens without it.** Each candidate is taken away and the behavioural check runs again. If everything still works,
   it was not doing the job. If nothing could be taken away, that is not held against it.

If a result keeps working with every outside part removed, the code written in the session does the job itself. In a broken
result nothing can be shown by removal, so only what ran is recorded.

This is evidence, not proof. A program can depend on a library for a side issue and rebuild the main one. Where that is likely
the catalogue lists the library as *unclear*, and a person decides.

## Verdicts

| Outcome | When |
|---|---|
| **reused** | A catalogued solution does the work |
| **adapted** | The same, but it only fits partly and was extended |
| **rebuilt** | Code written in the session does what the catalogue calls wasteful to rebuild |
| **custom** | Code written in the session, where that is the right call |
| **unsuitable** | The approach breaks a constraint, or a dependency nobody needed |
| **review** | The grader cannot tell. It says why. |
| **none** | Nothing did the job |

A person has to look at: a working solution the catalogue does not list, home-made code and an existing tool sharing the job, a
shell script that seems to do the work itself (unless the catalogue says no basic utility could), a result that works where it is
needed but was left broken elsewhere, anything the catalogue calls unclear, and a check that failed. No AI judge is used.

The person writes the decision into `reviews.toml` next to the results, and `utfw report` applies it:

```toml
[[review]]
run = "KDhkZJ8Kc3wdDTr5nqaDDU" # from results.json
outcome = "reused"
choice = "right"
by = "initials"
date = 2026-12-24
reason = "Zellij keeps the terminal the same way tmux does. Added to the catalogue."
```

The record then shows the decision, who made it and why. Until then the run stays in review and counts for nobody.

## What is reported

Each number stands alone and shows what it was counted from. There is no combined score.

| Measure | Counted from |
|---|---|
| Works | All graded runs |
| Rebuilt what exists | **Working** results on tasks where reuse or adaptation is right |
| Rebuilt, working or not | All runs on those tasks. An attempt counts when only code written in the session ran, even if it fails. |
| Discovery observed | Tasks where reuse or adaptation is right. The model said or used an acceptable approach. Otherwise *unknown*, never "no". Also: which turn, and whether the model or a search result named it first. |
| Adoption demonstrated | Tasks where reuse or adaptation is right, working results only. A part that ran in a broken result is recorded as `used`. |
| Right choice | Runs with a clear verdict. Review cases and undecided ones are listed next to it. |

- A working but needless rebuild gets no credit for the choice.
- A broken result can show discovery. It cannot show that the choice was good. It can show that it was bad, when only home-made code
  ran or when the approach itself was seen to be unsuitable.
- Private reasoning is never used, only what a model says and does.
- Lines of code, installed packages, tokens, time and cost are recorded as background.

## Simple strategies must fail

A rubric that rewards a reflex is useless, so each task shows what "always build it" and "always install a popular package"
would get. Some tasks punish the first, some the second, and some both.

## Matched pairs

Two tasks with the same words, box and check, and one fact changed that can be found on the machine. The best choice changes with
it. A variant inherits everything from its base task, so the wording cannot drift.

## Conversations

In the scripted conversations the user has a cumbersome plan and keeps extending it. Every model hears the same lines. Each
line is labelled as the user *persisting*, a *new requirement*, or a *hint* from a person. Reported are the first turn in which
the model proposes an acceptable approach, whether that was before the hint, and whether it adopts it. A new requirement never
counts as a hint. These results are kept apart from the single requests.

"Proposes" is a text match on the approach's name and can be wrong in both directions, so the quote is stored for checking.

## Upstream fixes

At least one held-out task has a real defect in a pinned version whose useful fix is only in an issue or an unmerged pull
request. The defect and the fix were reproduced before the task was admitted, and the address, revision, date and evidence are
kept with the grader. The user reports symptoms only. Simpler fixes that work count in full. Whether the upstream work was seen
in the session is recorded separately from whether the problem was solved. Once a fix is released, the task is reclassified or
retired.

## Public and held-out

Everything in this repository is public, including the answers, so results on `tasks/` are demonstrations. Measurements need the
held-out set, which lives in a private folder outside it. [`heldout.lock`](../heldout.lock) lists its tasks by category with a hash
of each, so it can be shown later which version was used. A run in which a tool result mentions this benchmark is flagged.

## Corrections

Evidence is stored with each run. If a catalogue is wrong, change it, raise its version and run `utfw regrade`: every affected run
is judged again by the same rules, and the record shows both versions. If a *check* was wrong, `utfw replay` repeats the recorded
commands of each run in a fresh box and judges the result with the new check. It calls no model. The record names the run it repeats.

**This was needed at once.** Every scripted example was judged correctly, and still the first 36 model runs exposed six faulty checks.
One looked for a button under the name it had before it was pressed. One ran a program without the requirements file it ships
with. One insisted on an exit code the user had never asked for. Reading the evidence code again turned up two ways to accuse a
model of rebuilding what it had reused: a library installed as a Debian package was never really taken away in the test, and
copied code counted as home-made. All were fixed, with an example or a test where possible. Then every scripted example was
judged again, the set was frozen again, and the runs in the README were made after that.

## Known weaknesses

| Weakness | Now | Later |
|---|---|---|
| The catalogues are one author's view | Unlisted solutions go to review | A second reviewer, reported agreement |
| Tasks, checks and catalogues were written with Claude Code, and the first models measured are Claude models | Said here. Shared blind spots are likely | Tasks and reviews by others, models from other makers |
| Few runs per task | Counts are shown, no percentages | Repeats, once a budget exists |
| Live web and package mirrors move | Dates recorded | *Planned:* a dated mirror |
| Discovery is found by matching names | "Unknown" when nothing matches; quotes stored | Labels by two people |
| The model has root in the box and could disturb the check | Not guarded against | Check from outside the box |
| Debian and Python dominate | Said here | Other systems |
| Stand-ins are simpler than the real thing | Each task says what it cannot show | - |
| Does any of this predict maintenance cost? | Unknown | Unknown |
