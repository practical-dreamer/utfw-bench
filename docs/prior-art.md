# Prior art

Checked 2026-12-07. A targeted search, not a systematic review. Depth: **F** full text · **P** parts · **A** abstract only · **D** docs/code. Findings are the authors’ own; none replicated here.

## Closest work

| Work | What it covers | Overlap with UTFW-Bench |
|---|---|---|
| **RepoReuse**, Ma et al. [2609.35357](https://arxiv.org/abs/2609.35357) **P** | Multi-turn reuse of in-repo and the agent’s own code; recall vs. reuse; duplication in 50.8% of chains by turn 5 while pass rates barely move | Same core finding; in-repo code only, with reuse encouraged in the prompt |
| **DepDec-Bench**, Singla et al. [2601.00205](https://arxiv.org/abs/2601.00205) **F** | Proposed benchmark: reuse existing deps, avoid unnecessary ones, safe versions; policy-given vs. policy-unspecified tracks | Our `product-codes` and `pdf-text` logic, for packages; still a roadmap |
| **Build-vs-buy protocol**, Lulla et al. [2606.03907](https://arxiv.org/abs/2606.03907) **F** | Pre-registered: how context files, skills and MCP discovery change library adoption in Claude Code and Codex | Our prompt conditions; it measures *whether* agents buy, not whether that was right |
| **GitTaskBench**, Ni et al. [2508.18993](https://arxiv.org/abs/2508.18993) **A** | Using a *given* repository to solve a task | We don’t hand over the wheel |
| **LibraryDesignBench**, Orlanski et al. [2609.36730](https://arxiv.org/abs/2609.36730) **A** | Downstream agents underuse provided libraries, mostly because the APIs are hard to use | Non-adoption can be the wheel’s fault |

## How LLMs and agents pick libraries

| Work | Reported finding |
|---|---|
| Twist et al., ACL Findings 2026 [2503.17181](https://arxiv.org/abs/2503.17181) **A** | Overuse of popular libraries (NumPy unneeded in up to 45%) |
| Twist & Zhang, MSR 2026 [2512.11589](https://arxiv.org/abs/2512.11589) **A** | Agent PRs: 29.5% import libraries, 1.3% add dependencies |
| Latendresse et al. [2408.05128](https://arxiv.org/abs/2408.05128) **A** | ChatGPT picks third-party libraries more often than humans; licenses unmentioned |
| Huang et al., MSR 2026 [2601.21276](https://arxiv.org/abs/2601.21276) **A** | Agent PRs carry more redundancy than human ones |
| Sharma et al. [2611.23314](https://arxiv.org/abs/2611.23314) **A** | Agents declare stale dependency versions |
| Singla & Davis [2607.13021](https://arxiv.org/abs/2607.13021) **A** | Counterpoint: regenerate narrow dependency slices locally |
| Kitada et al. [2610.21372](https://arxiv.org/abs/2610.21372) **A** | Agents replacing dependencies with local code |
| Spracklen et al., USENIX Sec 2025 [2406.10279](https://arxiv.org/abs/2406.10279) **A** | Hallucinated package names: ≥5.2% commercial, 21.7% open models |
| Twist et al., EMNLP 2026 [2509.22202](https://arxiv.org/abs/2509.22202) **A** | Prompt wording drives library hallucination |
| BigCodeBench [2406.15877](https://arxiv.org/abs/2406.15877) **A** | Correct *use* of 139 libraries, not the choice to use them |
| A³-CodGen [2312.05772](https://arxiv.org/abs/2312.05772) **A** | Repository and library context increases reuse |

## Older software engineering work

Krueger, *Software Reuse*, ACM CSUR 1992 ([doi](https://doi.org/10.1145/130844.130856)) · Abdalkareem et al., *Trivial Packages*, FSE 2017 ([doi](https://doi.org/10.1145/3106237.3106267)) · Barr et al., *Plastic Surgery Hypothesis*, FSE 2014 ([doi](https://doi.org/10.1145/2635868.2635898)). All **A**. Not yet covered: library-selection, component-reuse (COTS) and “not invented here” literature.

## Evaluation practice

Terminal-Bench [2601.11868](https://arxiv.org/abs/2601.11868) · SWE-bench [2310.06770](https://arxiv.org/abs/2310.06770) · Agentic Benchmark Checklist [2507.02825](https://arxiv.org/abs/2507.02825) · *AI Agents That Matter* [2407.01502](https://arxiv.org/abs/2407.01502) · Scaffold effects on GAIA [2606.08529](https://arxiv.org/abs/2606.08529) · [METR elicitation guidelines](https://metr.org/blog/2024-03-15-guidelines-for-capability-elicitation/) · [NIST CAISI on agent cheating](https://www.nist.gov/caisi/cheating-ai-agent-evaluations/2-examples-cheating-caisis-agent-evaluations). All **A/D**.

## Harness choice

**Harbor** ([repo](https://github.com/harbor-framework/harbor), Apache-2.0, **D**: source and docs at v0.28.0, now used for real oracle runs). It provides the task format, Docker and hosted sandboxes, network modes, agent adapters, ATIF trajectories, token/cost capture, `--extra-instruction`, `analyze --rubric`, `regrade` and `run --repo`. That leaves almost nothing to build.

**Inspect AI** ([docs](https://inspect.aisi.org.uk/), **D**) is the fallback if we need finer control of tools and scaffolds.

Harbor gaps: no standard search tool, no frozen web, and `disable_web_search` doesn’t cover every agent.

**Hugging Face:** not needed. Harbor runs datasets straight from GitHub, and also accepts Hugging Face dataset repositories, so a mirror there is possible later.

## What still looked missing (2026-12-07)

Tasks where the right call varies between reuse, adapt and build; solutions that are not packages; discovery scored apart from adoption; and an unprompted condition. Each has partial precedent above. If someone already combines them, we should join them. Please [tell us](../../issues/new?template=prior-art.yml).
