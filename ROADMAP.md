# Roadmap

| | Step | State |
|---|---|---|
| ✅ | **Prove the difference on one task.** A right answer, a working rebuild, a broken answer and a name-dropper get four different verdicts from observed behaviour. | `uv run utfw demo` |
| ✅ | **Public demo set.** Seven runnable tasks and one conversation, each with a competent home-made opponent where that is possible. | [`tasks/`](tasks) |
| ✅ | **Held-out pilot set.** Eleven unpublished tasks, among them a matched pair and a defect whose fix is not merged upstream. | [`heldout.lock`](heldout.lock) |
| ✅ | **First look at real models.** Two Claude models, 18 tasks and one conversation, one run each. | [README](README.md#model-results) |
| ⏳ | **First measurement.** Models from several providers, held-out tasks, repeated runs. | Needs an API budget |
| ⬜ | **Second reviewer.** Another person labels the review cases and a sample of the verdicts. Report how often they agree. | |
| ⬜ | **Guard the check.** Collect evidence from outside the box, where the model cannot reach it. | |
| ⬜ | **Replace what gets published.** Retire tasks whose answers turn up in search results, and upstream-fix tasks once the fix is released. | |

**Deferred on purpose:** hints in the prompt (the proposal's P1 and P2), offline and pinned-mirror conditions, and comparing agents as
shipped. They come after the first question has an answer.

**Not planned:** an agent framework, a package mirror, a hosted leaderboard, a front end, or a combined score.
