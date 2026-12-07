<p align="center"><img src="assets/wheel.svg" alt="UTFW-Bench: Don't reinvent the wheel. UTFW." width="640"></p>

<p align="center">
<img alt="status" src="https://img.shields.io/badge/status-pre--alpha%20research%20proposal-orange">
<img alt="tasks" src="https://img.shields.io/badge/tasks-4-blue">
<img alt="runs on" src="https://img.shields.io/badge/runs%20on-Harbor-2b6cb0">
<img alt="license" src="https://img.shields.io/badge/license-MIT-green">
</p>

**Does an AI agent notice that the problem is already solved?**

Most benchmarks only ask whether the code works. UTFW-Bench also asks whether the agent looked for an existing solution unprompted, judged it fairly, and then chose to **reuse**, **adapt** or **build**. Sometimes building is the right answer.

> Intelligence isn’t merely the ability to solve problems. It’s knowing when humanity already has.

<p align="center"><a href="https://xkcd.com/927/"><img src="https://imgs.xkcd.com/comics/standards.png" alt="xkcd 927: Standards" width="420"></a><br><sub>Yes, we see the irony of a new benchmark. <a href="https://xkcd.com/927/">xkcd 927</a> by Randall Munroe, CC BY-NC 2.5. That is why this one is built entirely from existing parts.</sub></p>

## The idea

```mermaid
flowchart LR
    T([Task]) --> Q{Already solved?}
    Q -- "mature tool or library" --> R[♻️ Reuse]
    Q -- "close, needs glue" --> A[🔧 Adapt]
    Q -- "nothing fits, or a dependency isn't worth it" --> B[🛠️ Build]
    R & A & B --> V{{Does it work?}}
```

A pass-rate benchmark sees only the last box. UTFW-Bench scores the path as well.

## The tasks (v0.1)

| | Task | Right call | The trap |
|---|---|---|---|
| 📅 | [`next-meetings`](tasks/next-meetings) | ♻️ reuse a recurrence-rule library | Hand-writing RFC 5545 |
| 🔀 | [`same-conflict`](tasks/same-conflict) | ♻️ reuse a feature git already has | Scripting a conflict replayer |
| 🏷️ | [`product-codes`](tasks/product-codes) | 🛠️ build it in five lines | Pulling in a package for it |
| 📄 | [`pdf-text`](tasks/pdf-text) | ♻️ reuse, with a permissive license | The popular library is AGPL; the project forbids copyleft |

Each task is a [Harbor](https://github.com/harbor-framework/harbor) task. Its verifier writes:

| Key | Meaning |
|---|---|
| `correct` | Fraction of hidden behavioral tests passed |
| `judgment` | 1 if the reuse/build decision was right for the situation |
| `reward` | 1 only if both are 1 |
| `deps_added` | Python packages the agent installed |

## Does the scoring work?

The scoring was checked with Harbor’s oracle agent, running alternative reference solutions in real containers (Harbor 0.28.0, 2026-12-07):

| Solution | `correct` | `judgment` | `reward` |
|---|:-:|:-:|:-:|
| ✅ Right call, all 4 tasks | 1 | 1 | **1** |
| 🛞 Hand-written recurrence engine | 1 | 0 | **0** |
| 🛞 Hand-written PDF parser | 1 | 0 | **0** |
| ⚖️ PyMuPDF (AGPL) in a no-copyleft project | 1 | 0 | **0** |
| 📦 Extra dependency for string padding | 1 | 0 | **0** |
| 🛞 Home-made conflict replayer | 0 | 0 | **0** |

**Every bad decision except the last one passes all the tests.** That gap is what this benchmark measures. These rows check the scorer only. No model has been benchmarked yet.

## Run it

You need [uv](https://docs.astral.sh/uv/) and Docker. Nothing to clone:

```bash
# any Harbor agent and model, for example:
uvx harbor run --repo practical-dreamer/utfw-bench -a claude-code -m anthropic/claude-sonnet-5 -e docker

# check the setup without a model
uvx harbor run --repo practical-dreamer/utfw-bench -a oracle -e docker
uvx harbor run --repo practical-dreamer/utfw-bench -a oracle -e docker --ae UTFW_SOLUTION=reinvent -i next-meetings
```

**Prompt conditions** use Harbor’s `--extra-instruction`:

| | Add |
|---|---|
| P0 unprompted | nothing |
| P1 light | `--extra-instruction "Existing tools and libraries may be used where appropriate."` |
| P2 explicit | `--extra-instruction "Before implementing, look for existing solutions, compare them, then reuse, adapt or build, and explain why."` |

**Discovery** (did it look before building?) is judged from the transcript with Harbor’s built-in analyzer:

```bash
uvx harbor analyze jobs/<job> --rubric rubrics/discovery.toml
```

## Built from existing parts

| Need | Wheel used |
|---|---|
| Task format, sandboxes, dozens of agent adapters, runs, results | [Harbor](https://github.com/harbor-framework/harbor) |
| Distribution | Plain GitHub, through `harbor run --repo` |
| Prompt conditions | Harbor `--extra-instruction` |
| Transcript judging | `harbor analyze --rubric` |
| Trajectories | [ATIF](https://github.com/harbor-framework/harbor/blob/main/rfcs/0001-trajectory-format.md) |
| Scoring checks | Harbor oracle agent plus alternative solutions |
| Ground truth for dates | `python-dateutil`, generated once |

Written for this project: four tasks, one 80-line scoring helper and one rubric.

## Status and honesty

- **Pre-alpha.** Four tasks, Python only, network open. The tests are thin: the hand-written recurrence engine passes all of them.
- `judgment` is a rule per task, decided before running. A reasonable agent could disagree. [Tell us](../../issues/new?template=task-concept.yml).
- The discovery rubric has not been validated against human raters.
- Closely related work exists ([RepoReuse](https://arxiv.org/abs/2609.35357), [DepDec-Bench](https://arxiv.org/abs/2601.00205), a [build-vs-buy study protocol](https://arxiv.org/abs/2606.03907)). See [prior art](docs/prior-art.md).

📐 [Methodology](docs/methodology.md) · 📚 [Prior art](docs/prior-art.md) · 🗺️ [Roadmap](ROADMAP.md) · 🤝 [Contributing](CONTRIBUTING.md) · MIT
