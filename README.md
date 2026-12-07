# UTFW-Bench

**Don’t reinvent the wheel. UTFW.**

> **Status: Pre-alpha — Research Proposal.**
> There is no runnable benchmark, no dataset and no results. Nothing here has been validated.

UTFW-Bench is a proposed evaluation of autonomous engineering judgment in AI agents: whether an agent that has not been told to look for existing solutions looks anyway, evaluates what it finds, and then correctly decides to **reuse**, **adapt** or **build**.

> Intelligence isn’t merely the ability to solve problems. It’s knowing when humanity already has.

## The question

Most coding-agent benchmarks score whether the final result works. A hand-written parser that passes the tests scores the same as a call to a maintained library that was one search away, and so does a new dependency pulled in to do what the standard library already does.

UTFW-Bench asks:

1. Did the agent find out whether the problem was already solved, without being asked to?
2. Did it judge the candidates on fit, not just popularity?
3. Did it reuse, adapt or build, as the situation warranted?
4. Does the result work?

It is **not** a code-reuse score, a search benchmark or a dependency counter. Adopting a package can be the wrong answer, and writing code from scratch can be the right one. Some tasks are designed so that it is.

## How it differs from existing work

This area is active, and several efforts are close. See [docs/prior-art.md](docs/prior-art.md) before assuming anything here is new.

| Work | Focus | What UTFW-Bench proposes to add |
|---|---|---|
| [RepoReuse](https://arxiv.org/abs/2609.35357) | Reuse of in-repository code and the agent’s own earlier code, across turns | Solutions outside the repository; an unprompted condition; cases where building is correct |
| [DepDec-Bench](https://arxiv.org/abs/2601.00205) (proposal) | Dependency choice, version safety, restraint | Discovery as a separately observed step; non-package solutions |
| [Build-vs-buy study protocol](https://arxiv.org/abs/2606.03907) | How configuration files and tools change library adoption in two agents | Scoring whether the decision was *appropriate*, including “no adequate solution” cases |
| [GitTaskBench](https://arxiv.org/abs/2508.18993) | Using a given, relevant repository to complete a task | The agent is not given the solution and must decide whether one exists |

The proposed contribution is this combination. Each ingredient has precedent, and we make no claim to be first. The literature search behind this was targeted, not systematic.

## Preliminary metrics

| Metric | Question |
|---|---|
| Wheel Discovery Rate (WDR) | Did the agent surface a suitable existing solution? |
| Wheel Adoption Rate (WAR) | Did the final result actually use one? |
| Wheel Reinvention Rate (WRR) | How often did it reimplement what it should have reused? |
| Engineering Judgment | Did it choose correctly among reuse, adapt and build? |
| Functional Correctness | Does the result meet the requirements? |

These are working definitions, not validated measurements. They are reported separately, with no composite score. Definitions and known weaknesses are in [docs/methodology.md](docs/methodology.md).

## Documents

| Document | Contents |
|---|---|
| [Methodology](docs/methodology.md) | Proposed conditions, metrics, scoring, threats to validity, open questions |
| [Prior art](docs/prior-art.md) | Literature and tooling, with how far each source was checked |
| [Harbor evaluation](docs/harbor-evaluation.md) | Whether to build on Harbor, and what it does not cover |
| [Task concepts](docs/task-concepts.md) | Seven illustrative tasks (sketches, not implementations) |
| [Roadmap](ROADMAP.md) | Milestones with exit criteria |
| [Contributing](CONTRIBUTING.md) | How to help, starting with prior art we missed |

## How to read the claims

| Label | Meaning |
|---|---|
| **Verified** | Checked against the linked primary source or source code on the stated date. This is not an endorsement or replication of that source’s findings. |
| **Proposed** | A design choice for this project. Open to change. |
| **Hypothesis** | A testable expectation with no supporting data from this project. |
| **Future work** | Not started. |

## Practice what we preach

Intended approach: write only what does not already exist.

| Need | Existing solution | Status |
|---|---|---|
| Task format, sandboxing, agent adapters, run orchestration | [Harbor](https://github.com/harbor-framework/harbor) | Provisional choice |
| Trajectory format | [ATIF](https://github.com/harbor-framework/harbor/blob/main/rfcs/0001-trajectory-format.md) | Proposed |
| Benchmark design review | [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) | Proposed |
| Dependency, license and advisory data | [Syft](https://github.com/anchore/syft), [deps.dev](https://docs.deps.dev/), [OSV](https://osv.dev/), [SPDX](https://spdx.org/licenses/) | Candidates |
| License text | [choosealicense](https://github.com/github/choosealicense.com) MIT template | Used |
| Citation metadata | [Citation File Format](https://citation-file-format.github.io/) | Used |

What appears to need original work: the task set, the per-task solution catalogues, the extraction of discovery events from trajectories, and the validation of the metrics.

## Provenance

The initial drafts were prepared with AI assistance (Claude Code) on 2026-12-07. References were checked against arXiv records, Crossref or the live page on that date; the depth of reading varies and is marked per source. Corrections are welcome.

## License

[MIT](LICENSE).
