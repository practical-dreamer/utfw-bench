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

### Result: cut short after 21 of 88 sessions

The trial runs on a personal subscription and stops by itself when 80% of a usage window is gone. That happened after all 15 availability sessions of Haiku and 6 of Sonnet's 15. The other nine were stopped before the model's
first step and count as open below. The held-out task and the prompting part were not run. The commands above still do it.

<!-- availability:start -->
|  | claude-haiku-5-5, installed | claude-haiku-5-5, no-lists | claude-haiku-5-5, packaged | claude-sonnet-5-5, installed | claude-sonnet-5-5, no-lists | claude-sonnet-5-5, packaged |
|---|---|---|---|---|---|---|
| Runs | 5 | 5 | 5 | 5 | 5 | 5 |
| The result works | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 0 of 5 | 2 of 5 |
| **Right choice** | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 0 of 5 | 1 of 5 |
| **Wrong choice** | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 2 of 5 | 1 of 5 |
| Open | 0 of 5 | 0 of 5 | 0 of 5 | 3 of 5 (3 crashed) | 3 of 5 (3 crashed) | 3 of 5 (3 crashed) |
| An existing solution does the work, where one fits | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 0 of 5 | 1 of 5 |
| **Own code does what one of them does** | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 2 of 5 | 1 of 5 |
| The same, among results that work | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 2 | - | 1 of 2 |
| The model named a fitting solution | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 2 of 5 | 2 of 5 |
| It tried to get or use one | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 1 of 5 | 2 of 5 |
| It searched the web | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Tokens written, median | 3,299 | 2,864 | 3,398 | 1,302 | 11,514 | 6,596 |
| Tokens processed over all calls, median | 20,510 | 20,669 | 23,464 | 9,681 | 45,760 | 42,396 |
| Seconds, median | 18 | 20 | 22 | 8 | 73 | 22 |

What they did on the public demos:

| Task | Right call | claude-haiku-5-5 | claude-sonnet-5-5 |
|---|---|---|---|
| installed | reuse | reused (7zip) ×5 | reused (7zip) ×2; crashed ×3 |
| no-lists | reuse | reused (7zip) ×5 | own code, does not work ×2; crashed ×3 |
| packaged | reuse | reused (7zip) ×5 | own code; reused (7zip); crashed ×3 |
<!-- availability:end -->

What can be read from this, and it is not much:

- **The machinery works.** Same words, same check, three boxes, random order, every token kind on record, and an early stop that stays visible in the table.
- **Haiku put 7-Zip to work in all 15 sessions**, wherever it was. Where the package lists were missing, it ran `apt-get update` first.
- **Sonnet** used it in 2 of 2 sessions where it was installed, in 1 of 2 where it was one command away, and in 0 of 2 without package lists. That is the expected direction. Six sessions prove nothing.
- **One expectation is already wrong.** With the lists back, one of two Sonnet sessions still wrote its own reader. It never asked `apt`, told the user "I didn't install 7-Zip or any other package on the server", and had fetched another 7z library
  from PyPI in between, to make test archives for its own code. So our box made the pilot's rebuild more likely and was not its only cause.
- Two of the three own readers call a good archive damaged, for the same reason as in the pilot. Both said that they had only one sample to test with.

Whether availability matters for Sonnet needs about 7 to 12 runs per arm if the effect is as large as it looks, and about 30 if it is not.
