# Roadmap

| | Milestone | Done when |
|---|---|---|
| ✅ | **v0.1: four tasks** that run on Harbor; oracle variants prove the scorer separates good and bad calls | Done 2026-12-07 |
| ⏳ | **v0.2: first real numbers.** 2–3 agent/model pairs × P0/P2 × 5 repeats; two humans label 20 transcripts against the rubric | Human–rubric agreement reported; results published with all job files |
| ⬜ | **v0.3: harder and fairer.** More hidden tests; *adapt* and *no-solution* tasks; counterfactual pairs; pinned package mirror | Every situation type covered; reruns reproducible |
| ⬜ | **v1.0: pre-registered study** with a held-out private task set | Hypotheses and analysis registered before the run |

**Next three tasks** (ideas welcome):

- 🔁 **retry-helper** (*adapt*): extend the repository’s own retry helper instead of adding a second one.
- 📡 **telemetry-frames** (*build*): an invented binary format with no decoder anywhere.
- 🪵 **log-rotation** (*reuse*): `logrotate` is already installed.

**Not planned:** our own harness, a sandbox, a trajectory format, or a leaderboard before the metrics are validated.
