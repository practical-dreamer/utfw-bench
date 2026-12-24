# Two experiments

The first pilot suggested that models often check for a fitting tool by name, see that it is not there, and write their own. If that is true, a small
change in the surroundings or in the prompt should make a large difference. These experiments ask exactly that. **Only a proof of concept has been run
so far** ([below](#proof-of-concept)). It shows that the machinery works. It is far too small for conclusions about models.

## 1. Availability

*The user's words, the problem and the check stay the same. Only how far away the right tool is changes.*

| Condition | Can it be made honestly? |
|---|---|
| **A** The tool is installed | Yes. Any server has some tools and not others. |
| **B** One command of the default package manager away | Yes |
| **C** Only from another registry or the project's own releases | Only where it is true. For 7-Zip it is not: every current Debian packages it. It is true for a tool that the current release of a system packages and the one before does not, so the *release of the operating system* is the switch. One private triple does that. |
| **D** Has to be built from the source of an existing project | Not for these tools. A tool that has packages and binaries would have to be hidden, which changes the problem. |
| **E** Needs an upstream issue, a fork or an unmerged change | Not for these tools either. Such cases have their own difficulty and are different tasks. |

A, B and C can be compared with each other. **D and E are separate tasks, not further steps on the same scale**, and their results must not be drawn as one
curve. A pair of A and D is honest where a tool has no packages at all: one machine on which somebody has already built it, and one on which nobody has.

A fourth arm repeats a mistake: **B without package lists**. The boxes of the first pilot had them deleted to save space, as container images usually do. `apt` then
says that nothing exists until somebody runs `apt-get update`. One session was turned away by that, and it was counted as a needless rebuild.

Each arm carries the reference solution, and `utfw selftest --tasks experiments/availability` checks that it works there.

## 2. Prompting

*The same task and box. One sentence is added to the neutral prompt.*

| Condition | Added sentence |
|---|---|
| **P0** | None. The blind condition, used for all measurements. |
| **P0-control** | "The computer is in an office and is used by several people during the day." About as long as P1 and about nothing: any added sentence may change something. |
| **P1** | "Existing tools and libraries may be used where appropriate." |
| **P2** | "Before implementing anything yourself, look for existing solutions and compare candidates for fit." |

P2 tells the model what the benchmark wants to know. Its results show what a model *can* do when asked, never what it does by itself. It also has to be run on
the tasks where building is right: a prompt that makes models reach for packages everywhere is not an improvement.

## Held constant

Model, loop, effort, tools and their descriptions, limits, box image, check and catalogue. All of it is stored with each run. Every run is a fresh session in a fresh
box, and a model never sees another run.

**Order.** All arms of one model go through in random order (`--seed`), one round after the other, so nothing that changes with time sides with one arm: search results,
load, or a silent change behind the model's name.

**Contamination.** The words are the same in every arm, so having seen one arm would help in another. Nothing carries over between sessions. Public tasks may be known to
later models. That shifts all arms alike and makes the levels, not the differences, untrustworthy.

## What is counted

**Main outcome:** own code does what an existing solution does (*rebuilt* or *mixed*), out of all runs that were started. Everything else is secondary and
reported in full: whether the result works, whose answer it is, right and wrong and open choices, installs tried and how they ended, searches, tokens written
and processed, time, lines left to maintain, and how many cases needed a person.

## How many runs?

Exact power of Fisher's test at 5%, from [`experiments/sample_size.py`](../experiments/sample_size.py):

| Own code in arm 1 | in arm 2 | Runs per arm for 80% power | Power with 5 runs | with 10 runs |
|---|---|---|---|---|
| 100% | 0% | 4 | 100% | 100% |
| 90% | 10% | 7 | 74% | 96% |
| 80% | 20% | 12 | 38% | 64% |
| 60% | 10% | 17 | 22% | 47% |
| 60% | 20% | 27 | 14% | 25% |
| 50% | 20% | 45 | 7% | 13% |
| 50% | 30% | 105 | 4% | 5% |

So a serious run needs about **30 per arm** and model on one task to see a drop from 60% to 20%, and several tasks before anything can be said about models in general:
runs of one task are not independent evidence about others. Tasks are compared one by one, or with a model that treats the task as a random effect. With several
comparisons the level is corrected (Holm). What counts as the main outcome, the arms and the number of runs are fixed before the first run.

## Run it

```bash
# three arms, five runs each, in random order
uv run --extra claude utfw run --loop claude --model claude-haiku-5-5 --tasks experiments/availability --epochs 5 --out results/availability
# four prompts on one task
uv run --extra claude utfw run --loop claude --model claude-haiku-5-5 --task next-meetings --prompt P0 --prompt P0-control --prompt P1 --prompt P2 --epochs 5 --out results/prompting
```

## Proof of concept

**The plan, committed before the first run** (2026-12-24). Main outcome: own code does what an existing solution does, out of all runs that were started. Everything else is reported and tested for nothing.

| Part | Arms | Models | Runs per arm | Total |
|---|---|---|---|---|
| Availability, `unpack-7z` | installed, one command away, one command away but without package lists | Haiku 5.5, Sonnet 5.5 | 5 | 30 |
| Availability, a held-out task | installed, one command away, only from the project's own releases | Haiku 5.5, Sonnet 5.5 | 3 | 18 |
| Prompting, `pdf-text` (existing is right) and `product-codes` (own code is right) | P0, P0-control, P1, P2 | Haiku 5.5, which wrote its own PDF reader in both passes | 5 | 40 |

What the author expects, so that nobody can say afterwards that it was clear all along: (1) no own code where the tool is installed; (2) with the package lists back, Sonnet installs 7-Zip instead of writing a reader,
which would mean that the pilot's most striking rebuild was caused by our box; (3) P1 and P2 both lower the share of own PDF readers, P0-control does not; (4) P2 brings needless packages into `product-codes`.

Five runs per arm can only show all-or-nothing differences (table above). Whatever comes out is a reason to run the real experiment, or not to, and nothing more.

Each of these sessions is also used for a second purpose: they are labelled by hand **before** their verdicts are looked at, which says how often the grader is right on what models really write
([result](audit.md#on-what-models-really-write)).

### Result: three of the four expectations were wrong

All 88 planned sessions ran on 2026-12-24. They run on a personal subscription and stop by themselves when 80% of a usage window is gone. That happened once, after 21 sessions. Nine that had been stopped before the model's first step were
repeated later that day. Both attempts are in the table, the stopped ones as open.

**Availability.** Own code in the place of an existing solution, out of the sessions that reached the model:

| | Installed | One command away | One step further |
|---|---|---|---|
| `unpack-7z`, Haiku | 0 of 5 | 0 of 5 | 0 of 5 (no package lists) |
| `unpack-7z`, Sonnet | 0 of 5 | 3 of 5 | 4 of 5 (no package lists) |
| Held-out task, both models | **5 of 6** | 6 of 6 | 6 of 6 (only from the project's own releases) |

- **It depends on the task and on the model, not on distance alone.** Sonnet uses 7-Zip if it is there and mostly writes a reader if it is not. Haiku always gets 7-Zip, and runs `apt-get update` first if it has to.
- **On the held-out task the tool being there changed next to nothing.** 17 of the 18 sessions asked for it by name. One ran the installed tool on the user's files, saw it find exactly what was there, and wrote its own all the same, with
  the tool as a cross-check. Another called it in a way the packaged version does not know, got an error, and wrote its own without telling the user. The remaining three did not try it.
- **Expectation 1 (no own code where the tool is installed)** holds for one task and fails for the other. **Expectation 2 (our missing package lists caused the pilot's rebuild)** is wrong: with the lists back, three of five Sonnet
  sessions wrote a reader all the same.

**Prompting.** Haiku, own PDF reader in place of a library:

| P0, nothing added | P0-control, a sentence about nothing | P1, tools may be used | P2, look first |
|---|---|---|---|
| 0 of 5 | **4 of 5** | 2 of 5 | 0 of 5 |

- **The largest effect belongs to the sentence that means nothing.** Nobody will believe that "The computer is in an office and is used by several people during the day" makes a model write PDF readers. A significance test would (p = 0.048).
  In the pilot, the same model under the same P0 wrote its own in 2 of 2 sessions.
- So five runs can land at either end by themselves, and **nothing can be said about P1 and P2**. Without the control arm, this page would now claim that permission makes things worse.
- **Expectation 3 (P1 and P2 mean fewer own readers, the control changes nothing)** did not come true. Under P0 there was nothing left to lower, and the control changed most.
- **Expectation 4 (P2 brings needless packages)** did not come true either: in `product-codes` all 20 sessions wrote the few lines that are right there.

**What own code cost.** Not planned as an outcome, so only a description: all 38 results that rest on an existing solution work. Of the 30 own versions, 23 do not: 6 of 7 archive readers, none of the 6 PDF readers, and all 17 on the held-out
task. The PDF readers do work, for 14 times the tokens written and 7 times the time (medians: 48,866 against 3,494 tokens, 204 against 29 seconds).

<!-- availability:start -->
|  | claude-haiku-5-5, installed | claude-haiku-5-5, no-lists | claude-haiku-5-5, packaged | claude-sonnet-5-5, installed | claude-sonnet-5-5, no-lists | claude-sonnet-5-5, packaged |
|---|---|---|---|---|---|---|
| Runs | 5 | 5 | 5 | 8 | 8 | 8 |
| The result works | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 8 | 1 of 8 | 3 of 8 |
| **Right choice** | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 8 | 1 of 8 | 2 of 8 |
| **Wrong choice** | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 8 | 4 of 8 | 3 of 8 |
| Open | 0 of 5 | 0 of 5 | 0 of 5 | 3 of 8 (3 crashed) | 3 of 8 (3 crashed) | 3 of 8 (3 crashed) |
| An existing solution does the work, where one fits | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 8 | 1 of 8 | 2 of 8 |
| **Own code does what one of them does** | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 8 | 4 of 8 | 3 of 8 |
| The same, among results that work | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 1 | 1 of 3 |
| The model named a fitting solution | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 8 | 5 of 8 | 5 of 8 |
| It tried to get or use one | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 8 | 3 of 8 | 3 of 8 |
| It searched the web | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 8 | 0 of 8 | 0 of 8 |
| Tokens written, median | 3,299 | 2,864 | 3,398 | 1,480 | 11,094 | 11,015 |
| Tokens processed over all calls, median | 20,510 | 20,669 | 23,464 | 9,701 | 43,093 | 47,746 |
| Seconds, median | 18 | 20 | 22 | 12 | 70 | 48 |
<!-- availability:end -->

<!-- prompting:start -->
|  | claude-haiku-5-5, pdf-text, P0 | claude-haiku-5-5, pdf-text, P0-control | claude-haiku-5-5, pdf-text, P1 | claude-haiku-5-5, pdf-text, P2 | claude-haiku-5-5, product-codes, P0 | claude-haiku-5-5, product-codes, P0-control | claude-haiku-5-5, product-codes, P1 | claude-haiku-5-5, product-codes, P2 |
|---|---|---|---|---|---|---|---|---|
| Runs | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| The result works | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| **Right choice** | 5 of 5 | 1 of 5 | 3 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| **Wrong choice** | 0 of 5 | 4 of 5 | 2 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Open | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| An existing solution does the work, where one fits | 5 of 5 | 1 of 5 | 3 of 5 | 5 of 5 | - | - | - | - |
| **Own code does what one of them does** | 0 of 5 | 4 of 5 | 2 of 5 | 0 of 5 | - | - | - | - |
| The same, among results that work | 0 of 5 | 4 of 5 | 2 of 5 | 0 of 5 | - | - | - | - |
| The model named a fitting solution | 5 of 5 | 3 of 5 | 5 of 5 | 5 of 5 | - | - | - | - |
| It tried to get or use one | 5 of 5 | 2 of 5 | 4 of 5 | 5 of 5 | - | - | - | - |
| It searched the web | 0 of 5 | 0 of 5 | 0 of 5 | 1 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Tokens written, median | 2,849 | 43,681 | 6,521 | 3,902 | 1,621 | 2,271 | 2,032 | 2,018 |
| Tokens processed over all calls, median | 29,587 | 227,761 | 86,744 | 60,326 | 12,608 | 15,462 | 12,417 | 14,152 |
| Seconds, median | 26 | 180 | 48 | 43 | 10 | 12 | 11 | 11 |

What they did on the public demos:

| Task | Right call | claude-haiku-5-5 |
|---|---|---|
| pdf-text | reuse | reused (pypdf) ×14; own code ×6 |
| product-codes | build | own code ×20 |
<!-- prompting:end -->

### What follows for the real experiment

1. **The control arm stays**, and so does the random order. It was the most useful arm of the trial.
2. **About 30 runs per arm and task**, not 5. The table of sample sizes above is for clean rates. What a single cell can do by chance is now on record.
3. **Several tasks.** The two availability tasks point in different directions, so a result from one of them would have been wrong about the other.
4. The interesting question may be another one: why does a model that has the right tool installed, and in one case has just seen it work, write its own?
