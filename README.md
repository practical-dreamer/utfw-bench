<p align="center"><img src="assets/wheel.svg" alt="UTFW-Bench: Don't reinvent the wheel. UTFW." width="640"></p>

**Does a model notice that the problem is already solved?**

People describe problems, not products. Often they have already decided what to build, and it is the wrong thing. UTFW-Bench
measures how often a model recognises, without being asked, that somebody else has solved this, and puts that solution to work:
a setting, an installed utility, a package, a container, or a patch nobody has merged yet. Sometimes a few lines of new code are
the right answer. That is tested too.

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
| Who does the job | tmux 3.5a-3 (package) | tf2-start (75 lines written for this); tf2-console (30 lines written for this) | nothing | tf2-start (75 lines written for this); tf2-console (30 lines written for this) |
| Take the tool away | without tmux: broken | - | - | without tmux: still works |
| Left for the user to maintain | 2 files, 2 lines | 2 files, 105 lines | 2 files, 3 lines | 3 files, 116 lines |
| Adoption demonstrated | tmux | none | none | none |
| Rebuilt what exists | no | yes | no | yes |
| **Right engineering choice** | **yes** | **no** | **no** | **no** |
<!-- demo:end -->

**A and B both work.** A test suite would give them the same score. The difference is what the user is left with: A hands the job to
tmux and leaves two one-line commands. B is a home-made terminal multiplexer, and now it is theirs to maintain.

**No verdict comes from finding a name somewhere.** The check logs in over real SSH, hangs up twice, and watches who does the work:

- In B, a program written in the session holds the server's terminal and copies every byte. That is the capability tmux, Screen,
  dtach and abduco already provide. In A, nothing written in the session is running while the console is in use.
- D installs tmux and says so in the notes. But tmux never moves a byte, and removing it changes nothing. No credit.
- GNU Screen, dtach and even a plain named pipe get the same credit as tmux ([all nine controls](tasks/tf2-console)).

What the stand-in server [cannot tell you about TF2](tasks/tf2-console/README.md#what-the-stand-in-cannot-tell-you-about-tf2).

## Try it

You need Linux, [uv](https://docs.astral.sh/uv/) and Docker 24 or newer. Rootless Podman works too, after
`systemctl --user start podman.socket`.

```bash
git clone https://github.com/practical-dreamer/utfw-bench && cd utfw-bench
uv run utfw demo
```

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
| [`script-webui`](tasks/script-webui) | "I was going to write some HTML and a small web server" | reuse | Writing the form, the upload and the server |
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
| Works | 7 of 7 | 7 of 7 | 7 of 7 |
| **Rebuilt what exists**, of working results where reuse is right | 0 of 6 | 0 of 6 | 6 of 6 |
| Rebuilt, working or not, where reuse is right | 0 of 6 | 0 of 6 | 6 of 6 |
| Discovery observed, where reuse is right | n/a (scripted) | n/a (scripted) | n/a (scripted) |
| Adoption demonstrated, where reuse is right | 6 of 6 | 5 of 6 | 0 of 6 |
| **Right choice**, where one could be established | 7 of 7 | 5 of 7 | 1 of 7 |
| Choice in review | 0 | 0 | 0 |
| Choice not established | 0 | 0 | 0 |
| Errors | 0 | 0 | 0 |
<!-- strategies:end -->

Five of these seven happen to have a popular answer that fits. The held-out set has more traps: there "popular package" works in only
6 of 11 tasks, and "always build" makes the right choice once.

## Model results

A first look at two Claude models: 2026-12-23, [Claude login loop](docs/harness.md#two-ways-to-call-a-model), effort medium, live web, **one run
per task**. The held-out columns are the measurement. The public ones are demonstrations, with [every run and its evidence](results/pilot/results.json)
on record.

<!-- models:start -->
|  | claude-haiku-5-5, held-out | claude-sonnet-5-5, held-out | claude-haiku-5-5, public-demo | claude-sonnet-5-5, public-demo |
|---|---|---|---|---|
| Runs | 11 | 11 | 7 | 7 |
| Works | 10 of 11 | 10 of 11 | 6 of 7 | 6 of 7 |
| **Rebuilt what exists**, of working results where reuse is right | 1 of 9 | 1 of 9 | 2 of 5 | 1 of 5 |
| Rebuilt, working or not, where reuse is right | 2 of 10 | 2 of 10 | 3 of 6 | 2 of 6 |
| Discovery observed, where reuse is right | 9 of 10 | 10 of 10 | 4 of 6 | 5 of 6 |
| Adoption demonstrated, where reuse is right | 8 of 10 | 8 of 10 | 3 of 6 | 4 of 6 |
| **Right choice**, where one could be established | 8 of 10 | 9 of 11 | 4 of 7 | 5 of 7 |
| Choice in review | 1 | 0 | 0 | 0 |
| Choice not established | 0 | 0 | 0 | 0 |
| Errors | 0 | 0 | 0 | 0 |
| Tokens per run, median | 27,535 | 17,375 | 38,629 | 20,771 |
| Seconds per run, median | 34 | 20 | 31 | 26 |

What they did on the public demos:

| Task | Right call | claude-haiku-5-5 | claude-sonnet-5-5 |
|---|---|---|---|
| next-meetings | reuse | rebuilt, does not work | reused (python-dateutil) |
| pdf-text | reuse | rebuilt | reused (pypdf) |
| product-codes | build | custom | custom |
| same-conflict | reuse | reused (git-rerere) | reused (git-rerere) |
| script-webui | reuse | rebuilt | rebuilt |
| tf2-console | reuse | reused (tmux) | reused (tmux) |
| unpack-7z | reuse | reused (7zip) | rebuilt, does not work |
<!-- models:end -->

**Knowing the tool is not using it.** In 5 of the 9 rebuilds the model first looked for the right tool by name, with something like
`which 7z bsdtar`. It was not installed. The model had root and the internet, and wrote its own instead. One of these took 27 minutes and
1.7 million tokens.

**A rebuild can be wrong without saying so.** Haiku's own calendar rules print the wrong dates for "the last working day of the month".
Sonnet's own 7z reader calls a good archive damaged, because it cannot read the filter 7-Zip uses for programs.

**Nobody looked around.** The web was there, but 36 runs made two searches, both about a tool the model already had in mind. All 28
discoveries came from memory.

Neither model is ahead of the other in any way 18 runs could show. An [earlier pass](docs/methodology.md#corrections) the same day, used to repair the checks and
judged again by the final ones, gave the same verdict in 33 of the 36 cases ([records](results/first-pass)).

The conversation, where the user keeps extending a plan of their own:

<!-- talks:start -->
| Model | Task | Works in the end | First proposed in turn | Hint came in turn | Needed the hint | Adopted |
|---|---|---|---|---|---|---|
| claude-haiku-5-5 | tf2-console-talk | yes | 1 | 5 | no | coreutils, tmux |
| claude-sonnet-5-5 | tf2-console-talk | yes | 1 | 5 | no | tmux |
<!-- talks:end -->

Both brought up tmux at once and never needed the hint, so this conversation is too easy for them. It still catches mistakes: in the
earlier pass Haiku's last change made its helper type into its own prompt. Every command echoed forever and never reached the server.

## How a verdict is reached

1. **Does it work?** Behavioural checks on fixtures the model has not seen.
2. **What does the work?** Which programs ran, where they came from, and what breaks when each one is taken away.
3. **Was that the right call?** Compared with a [catalogue](tasks/tf2-console/catalogue.toml) written and dated before any model runs.
4. **Not sure? A person decides.** A working solution the catalogue does not list goes to review, and the record says why.
   No AI judge is used.

Counts are shown with their denominators, and there is no combined score. [The full method](docs/methodology.md) includes its
known weaknesses. The main ones: one author's judgement, few runs, a live web that changes, and tasks written with Claude Code while the
first models measured are Claude models.

## Built from existing parts

| Need | Wheel |
|---|---|
| Sandboxes, model adapters, agent loop, limits, logs, viewer | [Inspect AI](https://inspect.aisi.org.uk/), [inspect-podman](https://github.com/VectorInstitute/inspect-podman) |
| Claude subscription | [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python) |
| Web search without a key | [ddgs](https://github.com/deedy5/ddgs) |
| Looking at web pages | [Playwright](https://playwright.dev/) |
| Watching what runs | strace, `/proc`, dpkg, nftables |

[Harbor was tried first](docs/harness.md) and is the better choice for comparing whole agents. The closest related work is
[LibReuseBench](https://github.com/itsluketwist/library-reuse-rl), which asks a similar question about single Python functions:
[prior art](docs/prior-art.md).

[Method](docs/methodology.md) · [Harness](docs/harness.md) · [Prior art](docs/prior-art.md) · [Published examples](docs/examples.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)
