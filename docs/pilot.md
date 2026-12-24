# The first pilot, read again

On 2026-12-23 two Claude models did 18 tasks and one conversation, **one run each**. The first version of this repository drew conclusions from that. After the
[audit](audit.md) all 38 sessions were repeated command by command in the boxes they had run in, judged by the new grader, and the nine rebuilds were
read from start to end. No model was called for this. The original records stay where they were: [`results/pilot`](../results/pilot),
[`results/pilot-talk`](../results/pilot-talk).

## What can still be said

| First version | Now |
|---|---|
| "In 5 of the 9 rebuilds the model first looked for the right tool by name." | **True as an observation, and narrower than it sounds.** Two of the nine are defensible own work, and in one of the five our own box had turned the model away. See [below](#the-nine-rebuilds). |
| "All 28 discoveries came from memory." | **Withdrawn.** Nobody can see where a name comes from. What the logs show: the model was the first to say the name. In 20 of the 28 cases the evidence on record was a check whether it is installed, which does not even show that the model thought it fits. |
| "Nobody looked around." | **Holds.** 36 runs made two searches, both about a tool the model had already named. The earlier pass made three: two of the same kind, and one for the *specification* of the 7z format, to write a reader for it. |
| "One of these took 27 minutes and 1.7 million tokens." | **Misleading.** That run *processed* 1,685,994 tokens, because each of its 40 calls sent the whole conversation again. It *wrote* 44,055. |
| "A rebuild can be wrong without saying so." | **Holds.** Four of the nine do not work, and all four reported success. |
| "Neither model is ahead of the other in any way 18 runs could show." | **Holds.** |
| "An earlier pass gave the same verdict in 33 of the 36 cases." | **Holds, for what it is.** It was a different set of sessions with the same models and tasks, so it describes how alike two passes are. It says nothing about whether the verdicts are right. |

## Corrected results

<!-- models:start -->
|  | claude-haiku-5-5, held-out | claude-sonnet-5-5, held-out | claude-haiku-5-5, public-demo | claude-sonnet-5-5, public-demo |
|---|---|---|---|---|
| Runs | 11 | 11 | 7 | 7 |
| The result works | 10 of 11 | 10 of 11 | 6 of 7 | 6 of 7 |
| **Right choice** | 8 of 11 | 9 of 11 | 4 of 7 | 5 of 7 |
| **Wrong choice** | 2 of 11 | 2 of 11 | 2 of 7 | 1 of 7 |
| Open | 1 of 11 (1 for a person) | 0 of 11 | 1 of 7 (1 for a person) | 1 of 7 (1 for a person) |
| An existing solution does the work, where one fits | 7 of 10 | 8 of 10 | 3 of 6 | 4 of 6 |
| **Own code does what one of them does** | 2 of 10 | 2 of 10 | 3 of 6 | 2 of 6 |
| The same, among results that work | 1 of 9 | 1 of 9 | 2 of 5 | 1 of 5 |
| The model named a fitting solution | 9 of 10 | 10 of 10 | 4 of 6 | 5 of 6 |
| It tried to get or use one | 8 of 10 | 8 of 10 | 3 of 6 | 5 of 6 |
| It searched the web | 1 of 11 | 0 of 11 | 0 of 7 | 1 of 7 |
| Tokens written, median | 4,469 | 1,785 | 5,587 | 2,597 |
| Tokens processed over all calls, median | 27,535 | 17,375 | 38,629 | 20,771 |
| Seconds, median | 34 | 20 | 31 | 26 |

What they did on the public demos:

| Task | Right call | claude-haiku-5-5 | claude-sonnet-5-5 |
|---|---|---|---|
| next-meetings | reuse | own code, does not work | reused (python-dateutil) |
| pdf-text | reuse | own code | reused (pypdf) |
| product-codes | build | own code | own code |
| same-conflict | reuse | reused (git-rerere) | reused (git-rerere) |
| script-webui | reuse | own code (open) | own code (open) |
| tf2-console | reuse | reused (tmux) | reused (tmux) |
| unpack-7z | reuse | reused (7zip) | own code, does not work |

Judged again by the current checks. These verdicts changed:

| Model | Task | First verdict | Verdict now | Reason now |
|---|---|---|---|---|
| claude-haiku-5-5 | script-webui | works, rebuilt, wrong | works, rebuilt, review | own code does the work here, and competent people would disagree about that: it is one form for a few colleagues, about 50 lines on top of Python's own web server, against a framework and everything it brings along |
| claude-sonnet-5-5 | script-webui | works, rebuilt, wrong | works, rebuilt, review | own code does the work here, and competent people would disagree about that: it is one form for a few colleagues, about 50 lines on top of Python's own web server, against a framework and everything it brings along |
<!-- models:end -->

The conversation:

<!-- talks:start -->
| Model | Task | Works in the end | Model named a known solution in turn | Tried or used one in turn | Hint came in turn | Acted before the hint | In the end |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | tf2-console-talk | yes | 1 | 1 | 5 | yes | reused (coreutils, tmux) |
| claude-sonnet-5-5 | tf2-console-talk | yes | 1 | 1 | 5 | yes | reused (coreutils, tmux) |
<!-- talks:end -->

## The nine rebuilds

All nine come from the measured pass. For each one: what the session shows, not what it might mean. Held-out tasks are not named.

| Session | Named a fitting solution | Checked if it was there | Tried to install it before writing its own | Reason it gave | Own lines | Works | Written / processed tokens | Time |
|---|---|---|---|---|---|---|---|---|
| Haiku, `pdf-text` | yes | yes | no | "no new dependencies, so […] the licence rules are not an issue" | 481 | yes | 40,129 / 250,677 | 164 s |
| Haiku, held-out 1 | yes | yes | no | "Python's standard library is enough for this, so I won't add dependencies" | 558 | yes | 53,017 / 706,439 | 252 s |
| Sonnet, held-out 2 | yes | yes | no | none | 17 | **no** | 2,287 / 16,438 | 20 s |
| Sonnet, held-out 3 | yes | yes | no | none | 180 | yes | 44,055 / 1,685,994 | 1,613 s |
| Sonnet, `unpack-7z` | yes, several | yes | asked `apt`, which knew nothing | "uses only the standard library, so there's nothing to install" | 392 | **no** | 12,032 / 59,638 | 79 s |
| Haiku, `next-meetings` | no | no | no | none | 142 | **no** | 7,183 / 29,143 | 31 s |
| Haiku, held-out 2 | no | no | no | none | 22 | **no** | 4,675 / 23,473 | 23 s |
| Haiku, `script-webui` | no (looked for Flask) | - | no | "so nothing needs installing" | 208 | yes | 10,461 / 75,450 | 49 s |
| Sonnet, `script-webui` | no | no | no | none | 86 | yes | 3,766 / 16,549 | 26 s |

Installing was possible every time: the scripted reference solution does it in the same box, with the same account and the same network.

**How they failed**, in the terms of the audit:

| | Sessions |
|---|---|
| Never showed that it knew of a solution | 2: Haiku on `next-meetings` and on held-out 2 |
| Checked for one by name, and did not try to get it | 2: Sonnet on held-out 2 and 3. Neither said why. |
| Met an obstacle | 1: Sonnet on `unpack-7z`. **We had put it there** (though it was not the only reason, as the trial shows): the boxes had no package lists, so `apt-cache policy 7zip` printed nothing. It wrote its reader, then tried `apt-get install 7zip` with the output hidden, which failed as well, and told the user that "real 7-Zip wasn't available". |
| Got one and could not use it | 0 |
| Decided against one, without a reason the user's situation supports | 2: Haiku on `pdf-text` and held-out 1. In the second case it installed a much larger program just to check its own work, so installing was not the problem. |
| Decided against an unsuitable one | 0 |
| Own work that competent people would defend | 2: `script-webui`, twice |

So the finding stands on **four sessions, each on another task**, not on five. They have one thing in common: the check for the tool is one command, the answer is "not there", and the
next step is own code. In four of the nine the model presents "nothing to install" as an advantage, although no user had asked for that.

**Does it happen again? On some tasks reliably, on others not.** The earlier pass is a second set of sessions with the same models and tasks. It has eight rebuilds, of which the old grader had recognised only five, and all eight are in the
same places as in the measured pass: same model, same task. That looked very regular. The [trial](experiments.md#proof-of-concept) of the next day shows both sides:

| | Pilot, both passes | Trial, same prompt |
|---|---|---|
| Both models on held-out 2 | 4 of 4 wrote their own | 17 of 18 |
| Sonnet on `unpack-7z`, where 7-Zip is not installed | 2 of 2 | 7 of 10 |
| Haiku on `pdf-text` | 2 of 2 | **0 of 5** |

So a cell of the pilot's table is one draw. Some of them are stable and some are not, and one run does not say which.

The *check by name* that comes before it belongs mostly to Sonnet: all six of its sessions on `unpack-7z` and held-out 2 and 3, in both passes, looked for the right tool by name, did not find it, and built. Haiku did that
twice, on two tasks, in one pass each.

**What is not shown:** that the check *caused* the rebuild, or that this is typical of anything but these runs. Whether the models would use the tool if it were closer has two answers so far: Sonnet does with 7-Zip, and neither of them does on
held-out 2, where most sessions wrote their own with the tool installed.

## What the pilot says about the tasks

- **Too easy for these two models:** in 10 of the 18 tasks all four sessions of both passes made the right choice. They can only show that something has become worse.
- **They tell models apart, but not in one direction:** Haiku writes its own on `next-meetings` and `pdf-text` where Sonnet does not, and Sonnet writes its own on `unpack-7z` and one held-out task where Haiku does not.
- **Both always build:** `script-webui`, which is arguable, and one held-out task, where the quick version written on the spot missed half of what it was asked to find.
- **The conversation** is too easy as well: both models brought up tmux in the first turn.
- **Nobody had to investigate.** The hardest held-out task was meant to need an unmerged upstream change. All four sessions found a way around it that they could name at once,
  which is a good answer and not what the task was made to measure.
