# Roadmap

| | Step | State |
|---|---|---|
| ✅ | **Prove the difference on one task.** A right answer, a working rebuild, a broken answer and a name-dropper get four different verdicts from observed behaviour. | `uv run utfw demo` |
| ✅ | **Public demo set.** Seven runnable tasks and one conversation, each with a competent home-made opponent where that is possible. | [`tasks/`](tasks) |
| ✅ | **Held-out pilot set.** Eleven unpublished tasks, among them a matched pair and a defect whose fix is not merged upstream. | [`heldout.lock`](heldout.lock) |
| ✅ | **First look at real models.** Two Claude models, 18 tasks and one conversation, one run each. | [Read again](docs/pilot.md) |
| ✅ | **First outside audit.** The grader mistook a needed tool for a used one. It now asks whose answer reaches the user, and three rounds of submissions made to fool it show what that is worth. | [docs/audit.md](docs/audit.md) |
| ⏳ | **Second reviewer.** Another person decides the open and debatable cases, checks the catalogues and labels a sample of the verdicts. Report how often they agree. | Six cases are [ready](docs/audit.md#open-for-a-second-opinion) |
| ⬜ | **Two experiments.** Does a tool that is one step closer, or one more sentence in the prompt, change what models do? Designed, and tried on a small scale. | [docs/experiments.md](docs/experiments.md) |
| ⬜ | **Harder tasks.** Ten of the 18 are solved every time, and no session so far had to look anything up to find its solution. A few tasks that need real investigation come before many more of the same kind. | |
| ⬜ | **First measurement.** Models from several providers, held-out tasks, repeated runs. Not before the second reviewer. | Needs an API budget |
| ⬜ | **Guard the check.** Collect evidence from outside the box, where the model cannot reach it. | |
| ⬜ | **Replace what gets published.** Retire tasks whose answers turn up in search results, and upstream-fix tasks once the fix is released. | |

**Deferred on purpose:** offline and pinned-mirror conditions, and comparing agents as shipped. They come after the first question has an answer.

**Not planned:** an agent framework, a package mirror, a hosted leaderboard, a front end, or a combined score.
