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

### Result

*Not run yet.*
