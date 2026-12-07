# Is Harbor the right wheel?

**Verdict (Proposed): adopt provisionally.** Confirm with a pilot before committing.

**Basis (Verified):** documentation and source of [harbor-framework/harbor](https://github.com/harbor-framework/harbor) at commit `8886129` (package version 0.28.0, Apache-2.0), read on 2026-12-07. This is a desk review: **no trials were run for this project.**

## Fit against requirements

| Requirement | What Harbor provides | Gap |
|---|---|---|
| Task packaging | Directory with `instruction.md`, `task.toml`, `environment/`, `tests/`, `solution/`; usable without Harbor | No field for a solution catalogue; it must live in verifier-only files |
| Isolation | Docker, Podman and many hosted sandboxes | Capabilities differ by provider |
| Many agents | Built-in adapters, including mini-SWE-agent, OpenHands, Claude Code and Codex | Adapter behavior and versions must be pinned |
| Prompting conditions | Run-time `--extra-instruction` and prompt templates | Does not control agents’ own system prompts |
| Search conditions | `public`, `no-network` and `allowlist` network modes, with per-phase overrides | Support varies by environment; no standard search tool; no frozen web |
| Disabling agent web tools | `disable_web_search` for supported agents | Others log an error and keep their tools; arbitrary MCP tools are not covered; provider-hosted search may run outside the sandbox |
| Trajectories | ATIF, produced by many built-in agents | Not all agents; no notion of “discovery events” |
| Tokens, cost | Per-trial input, cache and output tokens, and cost | Depends on what each agent reports |
| Verification | Test script writing one or several named rewards; separate verifier sandbox | The verifier must receive whatever artifacts our scoring needs |
| Post-hoc analysis | `harbor analyze` with custom rubrics; regrading without rerunning the agent | An LLM-driven rubric needs validation against humans |
| Contamination | Canary comments stripped from instructions | Detects little by itself |
| Sharing | Datasets from a Git repository, pinned to a commit | — |

## What we would write

1. A verifier that emits per-decision-point outcomes and correctness as named rewards.
2. A trajectory pass that extracts discovery events from ATIF.
3. A date-pinned registry mirror and a standardized search tool, as task services.

None of these requires forking Harbor.

## Alternative

[Inspect AI](https://inspect.aisi.org.uk/) offers its own task, solver, scorer, sandbox and logging model. It may suit better if the study turns toward fine-grained control of tools and scaffold, with the model as the main subject. Harbor is preferred for now because the subject includes agents *as shipped*. This preference rests on documentation, not a comparative trial.

## What would change the verdict

Decide against Harbor if the pilot shows any of:

- Discovery evidence cannot be recovered reliably from the trajectories of at least two agents.
- Search and registry access cannot be held equal across agents.
- Network restrictions cannot stop agent-side tools from bypassing the intended search condition.

## Operational notes

Harbor moves quickly (0.28.0 was released three days before this review). Pin an exact version and treat upgrades as methodology changes until shown otherwise.
