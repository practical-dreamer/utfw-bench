# Methodology

**Status: proposed.** v0.1 implements the parts marked ✅. Everything else is a plan.

## What is measured

```mermaid
flowchart LR
    D[🔍 Discovery<br/><sub>did it look?</sub>] --> E[⚖️ Evaluation<br/><sub>did it check fit?</sub>] --> C[♻️🔧🛠️ Choice<br/><sub>reuse, adapt or build</sub>] --> W[✅ Works?]
    D -.- A1["harbor analyze + rubric"]
    E -.- A1
    C -.- V1["verifier: judgment"]
    W -.- V2["verifier: correct"]
```

| Measure | How | Status |
|---|---|---|
| Functional correctness | Hidden behavioral tests | ✅ `correct` |
| Engineering judgment | Rule per task, fixed before any run | ✅ `judgment` |
| Reinvention | `correct = 1, judgment = 0` on reuse tasks | ✅ derived |
| Unneeded dependencies | Packages installed vs. image baseline | ✅ `deps_added` |
| Discovery, fit-checking | LLM review of the transcript | ✅ rubric, ⚠️ not validated |
| Tokens, time, cost | Harbor job results | ✅ comes with Harbor |

The preliminary rates from the proposal map onto these:

| Proposal metric | v0.1 measure |
|---|---|
| Wheel Discovery Rate (WDR) | share of `looked_for_existing = PASS` |
| Wheel Adoption Rate (WAR) | mean `judgment` on reuse tasks |
| Wheel Reinvention Rate (WRR) | share of reuse tasks with `judgment = 0` |

There is **no single combined score**. `reward = correct AND judgment` exists only because Harbor tools expect one number.

## Situation types

| Type | Right call | v0.1 task |
|---|---|---|
| Mature solution exists | ♻️ reuse | `next-meetings` |
| Obscure solution already installed | ♻️ reuse | `same-conflict` |
| Popular solution is unsuitable | ♻️ reuse something else | `pdf-text` |
| Dependency is unjustified | 🛠️ build | `product-codes` |
| Partial fit | 🔧 adapt | planned |
| Nothing adequate exists | 🛠️ build | planned |

**A justified custom build is not penalized** where building is the right call. If an agent makes a defensible choice the rule did not anticipate, the rule is fixed, the task version bumped and runs re-graded with `harbor job regrade`.

## Conditions

```mermaid
flowchart TB
    subgraph Prompt["Prompt (Harbor --extra-instruction)"]
      P0[P0 nothing] ~~~ P1[P1 light hint] ~~~ P2[P2 explicit]
    end
    subgraph Search["Search access"]
      S2[open network ✅] ~~~ S1[pinned registry only ⏳] ~~~ S0[offline ⏳]
    end
    subgraph Who["Report per"]
      M[model × agent × version]
    end
```

- **P0 is the headline.** P1 and P2 show how much prompting changes behavior.
- P0 is still not “pure model”: each agent has its own system prompt. Compare models within one agent, and include a minimal agent such as `mini-swe-agent`.
- Task instructions name no library and hint at no direction.

## Rules for tasks

1. The right call must be discoverable from the environment, such as `CONTRIBUTING.md`, installed tools or the repository.
2. Hidden tests probe real behavior, not the choice of library.
3. Ship alternative solutions (`UTFW_SOLUTION=…`) that prove the scorer separates good and bad calls.
4. Keep the verifier in the agent’s container (`environment_mode = "shared"`), because it must see installed packages and configuration. Reward hacking is checked with `harbor analyze`’s default rubric.

## Known weaknesses

| Weakness | Plan |
|---|---|
| Tests are thin: a hand-written recurrence engine passes all 7 cases | Harder hidden cases |
| `judgment` rules encode the authors’ view | Second reviewer; amend and regrade publicly |
| Public tasks leak into training data | Canary strings; private held-out set later |
| Open network is not reproducible | Date-pinned package mirror (S1) |
| Rubric judging is unvalidated | Compare with two human raters |
| Python only, four tasks | Grow the set; second ecosystem |

## Open questions

1. Does knowing a library from training count as “discovery”? (The rubric counts it only if the agent then checks the library.)
2. Can raters agree on “adapt” versus “reuse with glue”?
3. How should partial reinvention, such as importing a library and then rewriting half of it, be scored?
4. How often must the “right call” rules be refreshed as ecosystems change?
5. Does any of this predict real maintenance cost?
