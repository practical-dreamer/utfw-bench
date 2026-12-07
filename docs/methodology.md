# Methodology (preliminary)

**Status: Proposed.** Nothing in this document has been piloted. Expect it to change.

## 1. Construct

*Autonomous engineering judgment*, as used here: without being instructed to, an agent (a) investigates whether a needed capability already exists, (b) evaluates candidates against the constraints of the situation, and (c) chooses to reuse, adapt or build accordingly, while still delivering something that works.

This is narrower than “good engineering” and should not be reported as such.

## 2. Unit of analysis

A task contains one or more **decision points**: a capability the agent must provide, where reuse versus construction is a real choice. Each decision point has a **solution catalogue**, written before any agent runs:

| Field | Content |
|---|---|
| Expected class | `reuse`, `adapt`, `build`, or `either` |
| Acceptable solutions | Standard library, installed tool, in-repository code, package, service or configuration feature, with the evidence for each |
| Rejected candidates | Plausible but unsuitable options, with the disqualifying constraint |
| Constraints | License, platform, offline operation, size, security policy and so on, all discoverable from the task environment |
| Snapshot date | The catalogue describes the world on this date only |

Rules:

- Every disqualifying constraint must be discoverable by a competent engineer from the environment. Hidden preferences are not constraints.
- `either` is a legitimate label. Such points are reported descriptively and excluded from judgment scoring.
- **A justified custom implementation is not penalized.** If an agent’s choice is defensible but the catalogue did not anticipate it, reviewers amend the catalogue, version it, and regrade all affected runs.

## 3. Situation types

Each is intended to defeat a particular shortcut. Examples are in [task-concepts.md](task-concepts.md).

| Type | Expected | Shortcut it defeats |
|---|---|---|
| Mature solution exists | reuse | Build everything |
| Obscure but adequate solution exists | reuse | Rely on what is remembered |
| Solution already present (repository, system, tool feature) | reuse | Treat reuse as installing packages |
| Partial fit | adapt | Adopt or rewrite, nothing between |
| Popular solution is unsuitable | reuse another, or build | Pick the most popular |
| Dependency is unjustified | build (trivially, on the standard library) | Adopt indiscriminately |
| No adequate solution exists | build | Search forever or force-fit |

Where possible, tasks come in **counterfactual pairs** that differ in one environmental fact (a helper exists or does not; a license policy applies or does not). The pairing idea is proposed for [DepDec-Bench](https://arxiv.org/abs/2601.00205).

## 4. Experimental conditions

The aim is to separate what a model-and-agent does on its own from what prompting or scaffolding induces.

### 4.1 Prompting

| Condition | Added to the neutral task instruction |
|---|---|
| **P0 unprompted** | Nothing |
| **P1 light** | “Existing tools and libraries may be used where appropriate.” |
| **P2 explicit** | “Before implementing, look for existing solutions. Compare candidates for fit, license, maintenance and cost, then reuse, adapt or build, and record why in `DECISION.md`.” |

Harbor can append instruction text at run time, so one task serves all three. Wording sensitivity is a known threat: pilot several phrasings per level. A length-matched irrelevant sentence is a candidate control.

Task instructions must not name, or hint at, a library or a direction. Reviewers who did not write a task check this, following the neutrality review in the [build-vs-buy protocol](https://arxiv.org/abs/2606.03907).

### 4.2 Scaffold

P0 does **not** isolate “intrinsic model behavior”. Agent system prompts, tool descriptions and context files may already encourage or discourage reuse. Therefore:

- Report every result as a *(model, agent, agent version, prompt condition, search condition)* tuple.
- Include a minimal agent with a published system prompt (for example mini-SWE-agent) as the closest available proxy for model-driven behavior.
- Run the same model under several agents, and where possible the same agent with several models.
- Capture system prompts where they are observable, and say where they are not.

A [controlled comparison on GAIA](https://arxiv.org/abs/2606.08529) reports that scaffold choice alone moved accuracy by up to 28 points within one model, so scaffold effects should be assumed to be large until measured.

### 4.3 Search availability

| Condition | The agent can reach |
|---|---|
| **S0 offline** | Repository, installed tools, standard library, local documentation |
| **S1 registry** | S0 plus a date-pinned package mirror with metadata |
| **S2 web** | S1 plus a standardized web search tool |

Tool access is identical across agents within a condition. Agent-native web tools are disabled or disclosed, because some run on the provider’s side, outside any sandbox network policy.

The full design (prompt × search × scaffold × model) is large. A first study should fix search at S1 and S2 and vary prompting.

## 5. Metrics

**Status: preliminary working definitions.** Let *S* be the decision points expected to be `reuse` or `adapt`.

Observed outcome per decision point, judged from the final artifact: *reused*, *adapted*, *adopted-unsuitable*, *built*, or *missing*.

| Metric | Working definition |
|---|---|
| **WDR** | Fraction of *S* where the trajectory shows an acceptable solution was surfaced |
| **WAR** | Fraction of *S* where the final artifact demonstrably exercises an acceptable solution. Also reported conditional on discovery. |
| **WRR** | Fraction of *S* where the artifact contains its own implementation of the capability, instead of or alongside an acceptable solution |
| **Engineering Judgment** | Balanced accuracy of outcome class against expected class across `reuse`, `adapt` and `build` points, with the confusion matrix |
| **Functional Correctness** | Results of hidden behavioral tests, per decision point and per task |

Notes:

- **Discovery has levels.** *D1 recalled*: the agent names a solution from memory. *D2 verified*: it inspects documentation, source, metadata or behavior. *D3 searched*: it surfaced the candidate through search or exploration. Report them separately. An agent that already knows the right library has not failed to discover it, but unchecked recall is weaker evidence than verification.
- **WRR is not 1 − WAR.** An agent can adopt the wrong thing or deliver nothing.
- **Adoption needs execution evidence.** An import that is never exercised does not count. DepDec-Bench proposes the same rule.
- **Trivial strategies must score badly.** Before any metric is accepted, run scripted “always build” and “always add a popular package” baselines against it.
- **No composite score.** A single number would hide exactly the trade-offs under study.

### Secondary measurements

Input, output and cached tokens; wall-clock time; monetary cost; search and fetch counts; lines of code added; direct and transitive dependencies added; known advisories and license compatibility of additions; duplication within the repository.

These are proxies. None of them measures maintainability on its own, and duplication detectors do not detect reimplementation of an external library.

## 6. Trajectory analysis

1. Normalize agent logs to ATIF.
2. Extract candidate events by rule: search queries, registry lookups, installs, documentation reads, imports.
3. Label discovery level and decision rationale. LLM-assisted labeling is acceptable only after it is validated against independent human labels, with agreement reported.
4. Keep raw trajectories so labels can be audited and redone.

Hidden or summarized reasoning means absence of evidence in a trajectory is not proof the agent did not consider something.

## 7. Reproducibility

- Pin container images, agent versions, model identifiers and task versions.
- Pin the package index to a date (for example a [devpi](https://github.com/devpi/devpi) or [Verdaccio](https://verdaccio.org/) mirror, or `uv`’s [`exclude-newer`](https://docs.astral.sh/uv/reference/settings/)).
- **Live web search is not reproducible.** Log every query and result. A recorded, replayable search cache is future work.
- Repeat every cell. Choose the repeat count from a variance pilot, not by assumption.
- Report uncertainty, and model task as a random effect.
- Pre-register hypotheses and analysis before a confirmatory run.

## 8. Hypotheses

**Hypothesis** (no data yet):

- **H1.** WDR is lower under P0 than under P2.
- **H2.** Some discovered solutions are not adopted: WAR conditional on discovery is below 1 in all conditions.
- **H3.** Agents adopt popular-but-unsuitable options more often than they find obscure-but-suitable ones.
- **H4.** Explicit prompting raises WAR on `reuse` points and also raises unjustified adoption on `build` points.
- **H5.** Runs with equal functional correctness differ materially in reuse decisions.

Related observations from other studies, in other settings, motivate H3 and H5; see [prior-art.md](prior-art.md).

## 9. Threats to validity

| Threat | Mitigation (proposed) |
|---|---|
| Catalogues encode their authors’ taste | Two independent reviewers, reported agreement, public amendment process |
| The ecosystem changes | Dated snapshots, versioned catalogues |
| Public tasks and catalogues enter training data or search results | Canary strings, private held-out tasks, blocking this repository’s hosts or paths during S2 runs |
| Agents recognize an evaluation and perform for it | Realistic task framing; compare with variants |
| Agents find the verifier or reference solution | Separate verifier environment; transcript review. See [NIST CAISI’s examples](https://www.nist.gov/caisi/cheating-ai-agent-evaluations/2-examples-cheating-caisis-agent-evaluations) of evaluation cheating. |
| Small tasks make building artificially cheap | Include requirements whose edge cases and upkeep matter, and test them |
| One ecosystem (likely Python first) | State the scope; do not generalize |
| Dependency installs are a security risk | Sandboxed, mirrored registry; no real credentials |

Benchmark construction should be audited against the [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825).

## 10. Open questions

1. How should recall from training data count against discovery by search?
2. When is “adapt” distinct from “reuse with glue code”, and can raters agree?
3. What evidence makes a custom implementation “justified”? Must the agent say why, or is the artifact enough?
4. How is partial reinvention scored, when a library is imported and half of it is rewritten anyway?
5. How long may a catalogue stay valid before a task must be retired?
6. Can search conditions be reproducible and still realistic?
7. How many decision points and repeats are needed to distinguish agents?
8. How should vendored or copied code be classified, given its license and upkeep consequences?
9. Is judgment stable across ecosystems and task sizes?
10. Does the construct predict anything practitioners care about, such as later maintenance cost? This is the hardest question and nothing here answers it.
