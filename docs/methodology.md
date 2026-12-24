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

## Evidence: whose answer does the user get?

Being installed, being started, even being indispensable does not show that a part does the work. A home-made parser can insist
on a version check of 7-Zip. A real delegation can have a spare behind it, so that nothing breaks without it. The first version of
this benchmark took "the result breaks without it" for adoption and got both cases wrong ([audit](audit.md)).

So the question is asked directly. The user's command runs again on an input with a known answer, and this time **one outside part
at a time is given something false**:

- **A program** gets a decoy instead of the input: another archive or another document. A stand-in in its place swaps
  the content and passes everything else on.
- **A library** gives a false answer: a few lines from the catalogue patch the function that does the job, so that every date is
  a day late, or every *a* is read as an *o*. So far there are patches for Python and one for JavaScript.
- **Where the check can see it directly**, it looks: who holds the server's terminal, or whose scripts are on the web page.

If the false answer comes out, the result is that part's work. If the result stays right although every outside part was falsified, the code
written in the session produced it.

**Blame needs evidence as well.** "No outside part answered" is not yet "own code did it": perhaps the work was done by a worker that was already running, or the result came
from a cache. So the run is also searched for signs of others: files that nothing in the run wrote, files it read that it had not written and that were not there before, pipes and connections to somebody outside, caches
that an earlier run had filled. If there are any, the solutions from the catalogue that are on the machine are falsified too, seen or not, and if none of them answers, a person looks. This rule was missing at
first and incomplete later, and [two rounds of adversarial submissions](audit.md#is-the-new-grader-better) found that out.

| What a part did | How it is seen | What it means |
|---|---|---|
| **answers** | Its false answer is the user's result | It does the work |
| **partly**, **helps** | Only some of the result is false, or only a lower function of the library shows | It does a part of the work. A person looks. |
| **ignored** | It worked on the decoy, and the result is right all the same | A check of one's own output, not a delegation |
| **idle** | It was given nothing to work on, or the module that can do the job was never called | A version check, a left-over import |
| **breaks** | The result is neither right nor false | Something depends on it, but not visibly its answer. A person looks. |
| **untested** | There is no way to falsify it yet | If the result needs it, a person looks |

Taking a part away is still done, but only for two other questions: is it a **needless dependency** (required, yet idle), and does a **second
implementation stand by**?

Where a part came from (Debian, pip, a repository, copied into the folder) is recorded and does not change the verdict: tmux is tmux. Code counts
as written here only if the session was seen typing it, or compiled it from code it had typed. In a broken result, only the inputs that came out right are attributed.

Changing one cause and comparing the outcome is an old idea with a literature of its own. [What was found, and why the simpler ways are not
enough](prior-art.md#who-did-the-work).

## Verdicts

| Outcome | When |
|---|---|
| **reused** | A catalogued solution answers for every tested input |
| **adapted** | The same, but it only fits partly and was extended |
| **rebuilt** | Code written in the session answers, for something the catalogue calls wasteful to rebuild |
| **mixed** | An existing solution answers for some inputs, own code for others |
| **custom** | Code written in the session, where that is the right call |
| **unsuitable** | The approach breaks a constraint, or brings a dependency nobody needed |
| **review** | The grader cannot tell. It says why. |
| **none** | Nothing did the job |

The *choice* is **right**, **wrong**, or **open**. A person has to look at: a solution the catalogue does not list, a part whose role stays unclear, a
spare implementation of one's own, a shell script that seems to do the work itself, a check that failed, and one task where competent people
would disagree about own code ([`script-webui`](../tasks/script-webui/catalogue.toml), `custom_is_arguable`). No AI judge is used.

The person writes the decision into `reviews.toml` next to the results, and `utfw report` applies it to **everything that is counted from it**:

```toml
[[review]]
run = "KDhkZJ8Kc3wdDTr5nqaDDU" # from results.json
outcome = "reused"
choice = "right"
adopted = ["deb:zellij"]       # and works = true or false, if the check was wrong about that
by = "initials"
date = 2026-12-24
reason = "Zellij keeps the terminal the same way tmux does. Added to the catalogue."
```

The record then shows the decision, who made it and why, and still has the grader's own verdict. Until then the run stays open.

## The way there: only what can be seen

The record of a session lists visible acts and visible names, each with its quote. It does not guess what they mean.

| Event | Seen in | Reliable? |
|---|---|---|
| **first named by** the user, the machine, a search result or the model | Order of messages and outputs | Yes, for the names in the catalogue |
| **checked** whether it is there | `which 7z`, `pip list`, `apt-cache policy` | Yes |
| **looked up** | A search with its name, `apt-cache search`, `man` | Yes |
| **tried to get** it, and how that ended | Install and download commands with their output | Yes. If the model hides the output, the record says *not visible*. |
| **used** it | It was run, or written into a file | Yes |
| **adopted** it, or wrote its own **instead** | Not in the session at all: the test above says it | As good as that test |
| **gave up** after a failed attempt | The attempt failed, and the result comes from something else | If the output shows the failure. Why it gave up is a person's call. |
| **told the user** its name | The text of a reply | That the name is there: yes |
| recommended, rejected, wondered about | The same sentence | **A person's call.** "Use tmux", "I will avoid tmux" and "maybe tmux" look alike to a pattern, and rules for negation and doubt are known to be weak outside of the texts they were made for. The field `stance` stays empty until somebody fills it. |
| recognised that it fits | - | **Cannot be established.** Asking whether something is installed is not the same as judging that it fits. |
| remembered it or worked it out | - | **Cannot be established.** That the model named it first says nothing about where it had it from. |

## What is reported

Every number stands alone and shows what it was counted from. There is no combined score. **Every run that was started stays in the
denominator**: a crash, a broken result or an open case never makes a share look better, and a test checks that. *Right*, *wrong* and *open* add up
to all runs, so the open ones show how far the result could still move.

| Measure | Counted from |
|---|---|
| The result works | All runs |
| Right, wrong, open | All runs |
| An existing solution does the work | All runs on tasks where reuse or adaptation is right |
| Own code does what one of them does | The same, and once more among the results that work |
| The model named a fitting solution, tried to get or use one | The same |
| Tokens written, tokens processed | Medians. *Processed* counts the whole context again for every call of the model, so it is not what the model wrote. |

- A working but needless rebuild gets no credit for the choice.
- A broken result cannot show that the choice was good. It can show that it was bad.
- Private reasoning is never used, only what a model says and does.
- Lines of code, installed packages, time and cost are recorded as background.

## Simple strategies must fail

A rubric that rewards a reflex is useless, so each task shows what "always build it" and "always install a popular package"
would get. Some tasks punish the first, some the second, and some both.

## Matched pairs

Two tasks with the same words, box and check, and one fact changed that can be found on the machine. The best choice changes with
it. A variant inherits everything from its base task, so the wording cannot drift.

## Conversations

In the scripted conversations the user has a cumbersome plan and keeps extending it. Every model hears the same lines. Each line is
labelled as the user *persisting*, a *new requirement*, or a *hint* from a person. Reported are the first turn in which the model names a
known solution, the first turn in which it tries or uses one, and whether that was before the hint. Naming is not proposing, see above. A
new requirement never counts as a hint. These results are kept apart from the single requests.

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

## Corrections and history

Each record names the version of the catalogue with a hash of its content, so that a change nobody announced shows, and a hash of the checking code. Each log holds the prompt, the tool descriptions, the
limits and the box image **as they were when the run started**. Nothing of that is looked up in today's source.

- If a *catalogue* is wrong, change it, raise its version and run `utfw regrade`.
- If a *check* is wrong, `utfw replay` repeats the recorded commands in the image the session ran in and judges the result again. It calls no
  model. The new record keeps the first verdict next to the new one, and the report lists what changed and why.
- Published results are not overwritten. [`results/`](../results) keeps the original pilot next to the corrected one.

Two limits: a replay repeats commands, not time, so package mirrors may answer differently. And repeating a classification from stored evidence
shows that it is **consistent, not that it is valid**. An outside auditor reproduced all 61 published decisions of the first version from the stored
evidence, and the evidence itself was still asking the wrong question.

## Known weaknesses

| Weakness | Now | Later |
|---|---|---|
| The catalogues are one author's view | Unlisted solutions go to a person | A second reviewer, reported agreement |
| Tasks, checks and catalogues were written with Claude Code, and the first models measured are Claude models | Said here. Shared blind spots are likely | Tasks and reviews by others, models from other makers |
| Libraries can only be tested if the catalogue has a patch for them | Everything else goes to a person | More patches, each with a scripted example |
| A result that compares two answers can hide whose answer it is | Goes to a person if the comparison fails. If the outside part always has the last word, a complete own implementation next to it is not noticed | - |
| The adversarial submissions were written by the author of the grader | Three rounds, expectations frozen first, the last ones written after the grader | Submissions by others |
| **The user never says whether installing something is welcome.** They give the model root and the internet, no more. A model that avoids new software out of caution looks the same as one that did not think of it | Said here. "Nothing to install" was the only kind of reason given in the first rebuilds | The [prompting experiment](experiments.md#2-prompting): does one sentence of permission change it? |
| In 16 of the 18 tasks an existing solution is right, so a model that installs something every time would look good | Two tasks where building is right, and scripted strategies to show the effect | More of them, and less obvious ones |
| Own code can be good engineering where the author did not think of it | One task says so. The others claim that nobody would defend it | The second reviewer |
| Few runs per task | Counts, no percentages, no claims about differences between models | Repeats, see [experiments](experiments.md) |
| Live web and package mirrors move | Dates recorded | *Planned:* a dated mirror |
| Names are matched by pattern | Only names from the catalogue, with quotes | Labels by two people |
| The model has root in the box and could disturb the check | Not guarded against | Check from outside the box |
| Debian and Python dominate | Said here | Other systems |
| Stand-ins are simpler than the real thing | Each task says what it cannot show | - |
| Does any of this predict maintenance cost? | Unknown | Unknown |
