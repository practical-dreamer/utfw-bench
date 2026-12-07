# Roadmap

No dates are promised. Each milestone has an exit criterion, and a failed criterion changes the plan.

## M0 — Research proposal (this release)

Concept, preliminary methodology, targeted prior-art review, harness desk review, task sketches.

## M1 — Instrument spike (next)

Goal: find out whether the central measurement is possible at all.

- [ ] Contact or review the DepDec-Bench, RepoReuse and build-vs-buy protocol efforts; reuse or join before duplicating.
- [ ] Implement **one counterfactual pair** (concept 5, retry helper present or absent) as private Harbor tasks.
- [ ] Run it with two agents, one of them minimal, under P0 and P2, several repeats each.
- [ ] Have two people label discovery and outcome from the trajectories independently.
- [ ] Run the scripted “always build” and “always adopt” baselines.

**Exit criterion:** raters agree acceptably (threshold fixed beforehand) on discovery level and outcome class, and the trivial baselines score poorly. Otherwise revise the metrics before adding tasks. Confirm or reject Harbor using the [stated conditions](docs/harbor-evaluation.md#what-would-change-the-verdict).

## M2 — Pilot set

- [ ] About 12 to 20 decision points covering every situation type, with reviewed catalogues.
- [ ] Date-pinned package mirror and standardized search tool.
- [ ] Variance study to choose repeat counts.
- [ ] Audit against the Agentic Benchmark Checklist.

**Exit criterion:** catalogue disagreements and run-to-run variance are small enough to detect a P0-versus-P2 difference of a size stated in advance.

## M3 — Pre-registered study

- [ ] Register hypotheses and analysis.
- [ ] Held-out private tasks.
- [ ] Publish data, trajectories and limitations, including null results.

## M4 — Maintained benchmark

- [ ] Versioned releases, catalogue refresh and task retirement policy.
- [ ] Second language ecosystem.
- [ ] Code of conduct and governance, once there are contributors.

## Not planned

- A new agent harness, sandbox or trajectory format.
- A single headline score or a leaderboard before the metrics are validated.
