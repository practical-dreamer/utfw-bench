# Prior art and literature review

**Checked: 2026-12-07.** This was a targeted search, not a systematic review. Relevant work is certainly missing; please [tell us](../CONTRIBUTING.md).

How far each source was checked:

- **[F]** Full text read
- **[P]** Abstract and selected sections read
- **[A]** Abstract or bibliographic record only
- **[D]** Documentation, source code or project page

Findings are reported as their authors state them. We have replicated none. Many are recent preprints without peer review.

## 1. Closest work

**Lulla, Galster, Zhang, Baltes, Treude. *The Impact of Configuring Agentic AI Coding Tools on Build-vs-Buy Decisions: A Study Protocol.*** [arXiv:2606.03907](https://arxiv.org/abs/2606.03907), accepted to the ESEM 2026 Registered Reports track. **[F]**
A pre-registered plan to measure how context files, skills, MCP library discovery and permissions change whether Claude Code and Codex import a library, across staged projects. It requires capability-neutral task wording and includes a no-configuration baseline. It is a protocol, so it reports no results. Decision points are admitted only where a registry package exists, and the outcome is build versus buy, not whether that choice was right.
*Leverage:* neutrality review, mixed-effects analysis, variance sub-study.

**Singla, Çakar, Amusuo, Davis. *Towards a Benchmark for Dependency Decision-Making* (DepDec-Bench).** [arXiv:2601.00205](https://arxiv.org/abs/2601.00205). **[F]**
Proposes repository tasks scoring dependency reuse, restraint and version safety, with policy-specified and policy-unspecified tracks and four task families, including “avoid unnecessary addition”. Its preliminary study of 117,062 dependency changes reports that agents selected known-vulnerable versions more often than humans (2.46% vs. 1.64%). The benchmark itself is described as a roadmap.
*Leverage:* restraint as a scored behavior, counterfactual pairs, execution evidence for reuse. **This substantially overlaps our judgment metric for packages.** Collaboration or reuse of its tasks should be explored before writing similar ones.

**Ma et al. *Do Coding Agents Reuse Existing Code or Reinvent the Wheel?* (RepoReuse).** [arXiv:2609.35357](https://arxiv.org/abs/2609.35357). **[P]**
A multi-turn benchmark of reuse of repository code and of the agent’s own earlier code. It measures recall (was the target read?) separately from reuse (was it called?), and reports that duplicated logic remained in 50.8% of task chains by turn 5 while pass rates barely moved. Its delivery instructions, per the paper’s appendix, include a generic encouragement to reuse existing code.
*Leverage:* the recall-versus-reuse split, which anticipates our WDR/WAR distinction.

**Ni et al. *GitTaskBench.*** [arXiv:2508.18993](https://arxiv.org/abs/2508.18993), [code](https://github.com/QuantaAlpha/GitTaskBench). **[A]**
54 tasks, each paired with a relevant repository the agent must use. It tests exploitation of a given solution, not deciding whether to look for one. A related agent, [RepoMaster](https://arxiv.org/abs/2505.21577) **[A]**, explores and reuses GitHub repositories to solve tasks.

**Orlanski et al. *Can Agents Design Libraries for Agents?* (LibraryDesignBench).** [arXiv:2609.36730](https://arxiv.org/abs/2609.36730), [code](https://github.com/SprocketLab/librarydesignbench). **[A]**
Reports that downstream agents underuse libraries they are given, reimplementing capabilities already provided, and attributes their extra code mainly to agent-written libraries being rigid or hard to use. A caution for us: non-adoption can reflect the candidate’s quality, not only the agent’s judgment.

## 2. Agents and LLMs choosing libraries

| Work | Reported finding | Relevance |
|---|---|---|
| Twist et al., *LLMs’ Preferences for Libraries and Programming Languages*, Findings of ACL 2026, [arXiv:2503.17181](https://arxiv.org/abs/2503.17181) **[A]** | Overuse of popular libraries such as NumPy, unneeded in up to 45% of cases | Popularity bias; motivates H3 |
| Twist, Zhang, *A Study of Library Usage in Agent-Authored Pull Requests*, MSR 2026, [arXiv:2512.11589](https://arxiv.org/abs/2512.11589) **[A]** | Of 26,760 agent pull requests, 29.5% import libraries but 1.3% add new dependencies | Field behavior; read before designing base rates |
| Latendresse et al., *Is ChatGPT a Good Software Librarian?*, [arXiv:2408.05128](https://arxiv.org/abs/2408.05128) **[A]** | More third-party use than human answers; license issues not communicated | License as a suitability constraint |
| Huang et al., *More Code, Less Reuse*, MSR 2026, [arXiv:2601.21276](https://arxiv.org/abs/2601.21276) **[A]** | Agent pull requests show more redundancy than human ones | Motivates H5 |
| Sharma, Reyes, Monperrus, *YUL*, [arXiv:2611.23314](https://arxiv.org/abs/2611.23314) **[A]** | Agents often declare stale dependency versions | Adoption quality includes the version |
| Kitada, Higo, Kula, *Agentic Dependency Transformations*, [arXiv:2610.21372](https://arxiv.org/abs/2610.21372) **[A]** | Exploratory case study of agents replacing dependencies with local code | Reuse is not a one-way good |
| Singla, Davis, *Software Supply Chains are Dead*, [arXiv:2607.13021](https://arxiv.org/abs/2607.13021) **[A]** | Argues that narrow dependency slices can be regenerated locally and verified | The strongest counter-position to “always reuse” |
| Spracklen et al., *We Have a Package for You!*, USENIX Security 2025, [arXiv:2406.10279](https://arxiv.org/abs/2406.10279) **[A]** | Hallucinated package names are frequent (at least 5.2% commercial, 21.7% open-source models) | Discovery without verification is a hazard |
| Twist et al., *Library Hallucinations in LLM-Generated Code*, EMNLP 2026, [arXiv:2509.22202](https://arxiv.org/abs/2509.22202) **[A]** | Prompt wording and typos strongly affect hallucination | Prompt sensitivity |
| Zhuo et al., *BigCodeBench*, ICLR 2025, [arXiv:2406.15877](https://arxiv.org/abs/2406.15877) **[A]** | Benchmarks correct use of many library functions | API competence, not the choice to use them |
| Liao et al., *A³-CodGen*, [arXiv:2312.05772](https://arxiv.org/abs/2312.05772) **[A]** | Feeding repository and library context increases reuse | Context changes reuse behavior |

## 3. Software engineering foundations

Reuse judgment long predates language models.

- Krueger, *Software Reuse*, ACM Computing Surveys, 1992. [doi:10.1145/130844.130856](https://doi.org/10.1145/130844.130856) **[A]**
- Abdalkareem et al., *Why Do Developers Use Trivial Packages?*, FSE 2017. [doi:10.1145/3106237.3106267](https://doi.org/10.1145/3106237.3106267) **[A]**
- Barr et al., *The Plastic Surgery Hypothesis*, FSE 2014. [doi:10.1145/2635868.2635898](https://doi.org/10.1145/2635868.2635898) **[A]**

A serious next pass should cover the library-selection, component-reuse (COTS) and “not invented here” literature, which this review has not.

## 4. Evaluation methodology

- Merrill et al., *Terminal-Bench*, [arXiv:2601.11868](https://arxiv.org/abs/2601.11868) **[A]**. Containerized tasks with tests and human-written solutions.
- Jimenez et al., *SWE-bench*, [arXiv:2310.06770](https://arxiv.org/abs/2310.06770) **[A]**. Test-based scoring of repository tasks.
- Zhu et al., *Best Practices for Building Rigorous Agentic Benchmarks*, [arXiv:2507.02825](https://arxiv.org/abs/2507.02825) **[A]**. A checklist for task and reward design; proposed as our audit instrument.
- Kapoor et al., *AI Agents That Matter*, [arXiv:2407.01502](https://arxiv.org/abs/2407.01502) **[A]**. Report cost with accuracy; guard against overfitting.
- Starace, *Scaffold Effects on GAIA*, [arXiv:2606.08529](https://arxiv.org/abs/2606.08529) **[A]**. Scaffold choice materially changes scores.
- METR, [Guidelines for capability elicitation](https://metr.org/blog/2024-03-15-guidelines-for-capability-elicitation/) **[D]**. Elicitation asks what an agent *can* do; our P0 condition asks what it *does* by default. Both are worth reporting.
- NIST CAISI, [examples of cheating in agent evaluations](https://www.nist.gov/caisi/cheating-ai-agent-evaluations/2-examples-cheating-caisis-agent-evaluations) **[D]**. Network access is both our subject and an integrity risk.

## 5. Tooling

| Tool | Possible use | Caveat |
|---|---|---|
| [Harbor](https://github.com/harbor-framework/harbor) (Apache-2.0) **[D]** | Harness | See [evaluation](harbor-evaluation.md) |
| [Inspect AI](https://inspect.aisi.org.uk/) **[D]** | Alternative harness, scorers, [standard tools](https://inspect.aisi.org.uk/tools-standard.html) | Not yet evaluated hands-on |
| [ATIF](https://github.com/harbor-framework/harbor/blob/main/rfcs/0001-trajectory-format.md) **[D]** | Trajectory interchange | Agent coverage and fidelity vary |
| [Syft](https://github.com/anchore/syft) **[D]** | Inventory of added dependencies | Does not see reimplementation |
| [deps.dev](https://docs.deps.dev/), [OSV](https://osv.dev/) **[D]** | Package, license and advisory metadata | Snapshot for reproducibility |
| [OpenSSF Scorecard](https://github.com/ossf/scorecard) **[D]** | Evidence about candidate health | A security-practice signal, not suitability |
| [jscpd](https://github.com/kucherenko/jscpd) **[D]** | Duplication within the artifact | Textual clones only |
| [SearXNG](https://www.searxng.org/) **[D]** | A controlled search endpoint | Upstream results still change |

## 6. Assessment

**Already available:** sandboxed execution, task packaging, agent adapters, token and cost capture, trajectory format, dependency inventory, benchmark-design checklists, and several adjacent task designs.

**Apparently still needed** (based on this search only):

1. Tasks where the correct answer varies among reuse, adapt and build, including solutions that are not registry packages.
2. Dated, reviewable solution catalogues.
3. Discovery measured from trajectories for *external* solutions, separately from adoption.
4. A prompting gradient that includes a condition with no reuse encouragement, crossed with search availability.
5. Evidence that any of the resulting metrics are reliable and meaningful.

Items 1 to 4 each have partial precedent above. If an existing effort covers the combination, the right move is to contribute to it.
