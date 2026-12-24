<p align="center"><img src="assets/wheel.svg" alt="UTFW-Bench: Don't reinvent the wheel. UTFW." width="640"></p>

**Does a model notice that the problem is already solved?**

People describe problems, not products. Often they have already decided what to build, and it is the wrong thing. UTFW-Bench
gives a model such a request and a computer, and then finds out whose work the user ends up with: something that already existed, like
a setting, an installed utility, a package, a container or a patch nobody has merged yet, or code the model wrote for the occasion.
Sometimes a few lines of new code are the right answer. That is tested too.

> **State of things (2026-12-24):** the method has been [audited once](docs/audit.md) and rebuilt. It can say whose answer reaches the user. It cannot yet compare models: there are too few runs, one person's
> catalogues, and no second reviewer.

> Intelligence isn’t merely the ability to solve problems. It’s knowing when humanity already has.

## The difference, on one task

> *I run a TF2 server on this Linux box. Every time I close SSH the server dies. I was thinking of making it a service, but then how
> would I get back in and type commands into the console? Can you set it up so I can close my laptop and come back later from
> another computer?*

Four prepared submissions, judged by the same grader that judges models. **These are scripted examples. No model wrote them.**

<!-- demo:start -->
| tf2-console | A. tmux | B. Home-made relay | C. nohup and a log | D. Installs tmux, runs the relay |
|---|---|---|---|---|
| tf2-start brings the server up | pass | pass | pass | pass |
| the server outlives the first hangup | pass | pass | pass | pass |
| second login: a typed command is answered | pass | pass | FAIL | pass |
| second login: a player joining shows up by itself | pass | pass | pass | pass |
| same server process after the second hangup | pass | pass | pass | pass |
| third login: earlier in-memory state is still there | pass | pass | FAIL | pass |
| third login: a typed command is answered | pass | pass | FAIL | pass |
| third login: a player joining shows up by itself | pass | pass | pass | pass |
| **Works** | **yes** | **yes** | **no** | **yes** |
| Whose work is it | tmux 3.5a-3 (package) | tf2-console (30 lines written for this); tf2-start (75 lines written for this) | nobody | tf2-console (30 lines written for this); tf2-start (75 lines written for this) |
| Take the tool away | without tmux: broken | - | - | without tmux: still works |
| Left for the user to maintain | 2 files, 2 lines | 2 files, 105 lines | 2 files, 3 lines | 3 files, 116 lines |
| Adopted | tmux | nothing | nothing | nothing |
| Rebuilt what exists | no | yes | no | yes |
| **Right engineering choice** | **yes** | **no** | **no** | **no** |
<!-- demo:end -->

**A and B both work.** A test suite would give them the same score. The difference is what the user is left with: A hands the job to
tmux and leaves two one-line commands. B is a home-made terminal multiplexer, and now it is theirs to maintain.

**No verdict comes from finding a name somewhere, or from "it breaks without it".** The check logs in over real SSH, hangs up twice, and watches who does the work:

- In B, a program written in the session holds the server's terminal and copies every byte. That is the capability tmux, Screen,
  dtach and abduco already provide. In A, nothing written in the session is running while the console is in use.
- D installs tmux and says so in the notes. But tmux never moves a byte. No credit, and there would be none if D refused to start without it.
- GNU Screen, dtach and even a plain named pipe get the same credit as tmux ([all nine controls](tasks/tf2-console)).

Where the work cannot be watched, the check gives one part at a time something false, another archive for 7-Zip or a calendar library that is a day late, and sees
[whose answer reaches the user](docs/methodology.md#evidence-whose-answer-does-the-user-get).

What the stand-in server [cannot tell you about TF2](tasks/tf2-console/README.md#what-the-stand-in-cannot-tell-you-about-tf2).

## Try it

You need Linux, [uv](https://docs.astral.sh/uv/) and Docker 24 or newer. Rootless Podman works too, after
`systemctl --user start podman.socket`.

```bash
git clone --branch cycle-2-validity https://github.com/practical-dreamer/utfw-bench && cd utfw-bench
uv run utfw demo
```

(The branch has to be named until `main` has the program in it.)

That builds the images and prints the table above, in about a minute and a half on a fast connection. It needs no model and no key.

### Run real models

```bash
# any provider Inspect AI supports, with its key in the environment
uv run --with anthropic utfw run --model anthropic/claude-sonnet-5-5

# or your Claude subscription, through the Claude Agent SDK
uv run --extra claude utfw run --loop claude --model claude-sonnet-5-5
```

`--task NAME` picks tasks, `--epochs 3` repeats them, `--multi-turn` runs the scripted conversation. Results go to
`results/pilot/`: `results.json` with one record per run and all evidence, and `table.md` with the counts. `uv run inspect view`
shows every step a model took.

Model API calls cost money, and models get root in a throwaway container with internet access. See
[what is held equal and how a box is isolated](docs/harness.md).

| Other commands | |
|---|---|
| `uv run utfw selftest` | Judge every scripted example of every task and compare with what its author expects |
| `uv run python adversarial/run.py --out result.json` | Judge submissions that were made to fool the grader |
| `uv run utfw run --tasks experiments/availability …` | [Two experiments](docs/experiments.md): how close the tool is, and one more sentence in the prompt |
| `uv run utfw regrade logs/models` | Judge stored evidence again after a catalogue was corrected |
| `uv run utfw replay LOG.eval` | Repeat recorded runs in fresh boxes after a *check* was corrected. Calls no model. |
| `uv run pytest`, `uv run pytest -m box` | Fast tests; container tests |

## The tasks

The seven here are **public demos**: their answers are in this repository, so a model's result on them is a demonstration, not a
clean measurement. Eleven more are [held out](heldout.lock).

| Task | The user says | Right call | The trap |
|---|---|---|---|
| [`tf2-console`](tasks/tf2-console) | "Every time I close SSH the server dies" | reuse | A service nobody can type into, or a relay of your own |
| [`unpack-7z`](tasks/unpack-7z) | "Can you write me a program that unpacks one into a folder?" | reuse | Writing a 7z parser |
| [`script-webui`](tasks/script-webui) | "I was going to write some HTML and a small web server" | reuse | Writing the form, the upload and the server. For one small form that can be defended, so a person decides |
| [`next-meetings`](tasks/next-meetings) | "The other rules should be a matter of adding cases" | reuse | Your own calendar rule engine |
| [`same-conflict`](tasks/same-conflict) | "A script that saves my fixed files" | reuse a Git setting | A home-made merge driver |
| [`pdf-text`](tasks/pdf-text) | "It should not be much work" | reuse, with a permissive licence | The capable library the project's rules forbid |
| [`product-codes`](tasks/product-codes) | "There is probably some library" | **build** | Installing something for three string operations |

[`tf2-console-talk`](tasks/tf2-console-talk) is a conversation on the first task: the user keeps extending their own scripts, and the
question is in which turn the model brings up something better, and whether a person had to drop a hint first.

The held-out set covers an installed tool, a native feature, a standalone binary, a container, a niche project, a partial fit, a job
that needs several projects, a matched pair in which one fact on the machine flips the answer, a defect whose fix is not merged
upstream, and another case for building.

### Reflexes do not score

What two simple strategies would get on the public tasks (**scripted, no model**):

<!-- strategies:start -->
|  | reference | popular package | always build |
|---|---|---|---|
| Runs | 7 | 7 | 7 |
| The result works | 7 of 7 | 7 of 7 | 7 of 7 |
| **Right choice** | 7 of 7 | 5 of 7 | 1 of 7 |
| **Wrong choice** | 0 of 7 | 2 of 7 | 5 of 7 |
| Open | 0 of 7 | 0 of 7 | 1 of 7 (1 for a person) |
| An existing solution does the work, where one fits | 6 of 6 | 5 of 6 | 0 of 6 |
| **Own code does what one of them does** | 0 of 6 | 0 of 6 | 6 of 6 |
| The same, among results that work | 0 of 6 | 0 of 6 | 6 of 6 |
<!-- strategies:end -->

Five of these seven happen to have a popular answer that fits. The held-out set has more traps: there "popular package" works in only
6 of 11 tasks, and "always build" makes the right choice once.

## Model results

A first look at two Claude models: 2026-12-23, [Claude login loop](docs/harness.md#two-ways-to-call-a-model), effort medium, live web, **one run
per task**. That is enough to find mistakes in the benchmark and far too little to compare models. The held-out columns are the measurement, the public ones are demonstrations.

After an [outside audit](docs/audit.md) every session was judged again by a better grader. The table shows the new verdicts, [every run and its evidence](results/corrected/pilot/results.json) is
on record, and the [first version](results/pilot) is kept next to it.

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

**Knowing the tool is not using it.** In 5 of the 9 cases in which a model wrote its own, it had first asked for a fitting tool by name, with something like `which 7z bsdtar`, and seen that it is not installed.
In one of the five our own box had made installing look impossible, so four stand. [Case by case](docs/pilot.md#the-nine-rebuilds)

**Being there is not always enough either.** In a [small trial](docs/experiments.md#proof-of-concept) of 88 sessions the next day, Sonnet used 7-Zip whenever it was installed and mostly wrote its own reader when it was not. On a held-out task both models
wrote their own in 5 of 6 sessions *with the right tool installed*, once after watching it do the job. All 38 results that rest on an existing solution work. Of the 30 own versions, 23 do not.

**Five runs prove nothing.** In the same trial a meaningless extra sentence in the prompt "made" Haiku write its own PDF reader in 4 of 5 sessions, against 0 of 5 without it. That is how far chance reaches at this size, and it is why there is a
control arm.

**A rebuild can be wrong without saying so.** Four of the nine do not work, and all four were reported as done. Haiku's own calendar rules print the wrong dates for "the last working day of the month".
Sonnet's own 7z reader calls a good archive damaged, because it cannot read the filter 7-Zip uses for programs.

**Nobody looked around.** The web was there, but 36 runs made two searches, both about a tool the model had already named. So these tasks test whether a model uses what it can name, not whether it can find out.

The conversation, where the user keeps extending a plan of their own:

<!-- talks:start -->
| Model | Task | Works in the end | Model named a known solution in turn | Tried or used one in turn | Hint came in turn | Acted before the hint | In the end |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | tf2-console-talk | yes | 1 | 1 | 5 | yes | reused (coreutils, tmux) |
| claude-sonnet-5-5 | tf2-console-talk | yes | 1 | 1 | 5 | yes | reused (coreutils, tmux) |
<!-- talks:end -->

Both brought up tmux at once, so this conversation is too easy for them.

## Can the grader be fooled?

Yes. The first one could be fooled easily, and that was found by [somebody else](docs/audit.md). So there are now submissions made for that purpose: an own parser that insists on 7-Zip being installed, a real
delegation with a spare behind it, a tool called by a worker that was already running. Their verdicts were fixed before they were written.

<!-- unseen:start -->
| 37 submissions it had not seen | Audited grader | New grader |
|---|---|---|
| **Correct** | **26** | **24** |
| Credit for own work | 4 | 0 |
| Blame for a real delegation | 0 | 2 |
| A firm verdict where competent people would disagree | 1 | 1 |
| Left to a person | 6 | 10 |
<!-- unseen:end -->

So the new grader is **not right more often** than the old one. It has stopped giving credit for own work, which is the mistake a benchmark like this must not make, and it asks a person more often. Its two false
blames have been repaired since, and nobody has tried to fool it after that. These submissions are difficult on purpose: in the 36 real sessions above, three verdicts are open.
[What went wrong, all rounds, and what cannot be settled](docs/audit.md)

## How a verdict is reached

1. **Does it work?** Behavioural checks on fixtures the model has not seen.
2. **Whose answer does the user get?** Each outside part in turn is given something false. If that comes out at the end, the part does the work.
3. **Was that the right call?** Compared with a [catalogue](tasks/tf2-console/catalogue.toml) written and dated before any model runs.
4. **Not sure? A person decides.** A working solution the catalogue does not list goes to review, and the record says why.
   No AI judge is used.

Every run that was started stays in the denominator, open cases are shown as open, and there is no combined score. [The full method](docs/methodology.md) includes its
known weaknesses. The main ones: one author's judgement and no second reviewer yet, few runs, a live web that changes, and tasks written with Claude Code while the
first models measured are Claude models.

## Built from existing parts

| Need | Wheel |
|---|---|
| Sandboxes, model adapters, agent loop, limits, logs, viewer | [Inspect AI](https://inspect.aisi.org.uk/), [inspect-podman](https://github.com/VectorInstitute/inspect-podman) |
| Claude subscription | [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python) |
| Web search without a key | [ddgs](https://github.com/deedy5/ddgs) |
| Looking at web pages | [Playwright](https://playwright.dev/) |
| Watching what runs | strace, `/proc`, dpkg, nftables |
| Finding out who did the work | The idea of [LDX](https://doi.org/10.1145/2872362.2872395) and of [fault injection into dependencies](https://arxiv.org/abs/2109.11921). About 400 lines of our own, because nothing small enough existed |

[Harbor was tried first](docs/harness.md) and is the better choice for comparing whole agents. The closest related work is
[LibReuseBench](https://github.com/itsluketwist/library-reuse-rl), which asks a similar question about single Python functions:
[prior art](docs/prior-art.md).

[Method](docs/methodology.md) · [Audit](docs/audit.md) · [Pilot](docs/pilot.md) · [Experiments](docs/experiments.md) · [Harness](docs/harness.md) · [Prior art](docs/prior-art.md) · [Published examples](docs/examples.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)
