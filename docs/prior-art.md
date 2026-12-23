# Prior art

Checked 2026-12-07 and again 2026-12-23. A targeted search, not a systematic review. Findings are the authors' own; none was
replicated here. How far each source was read: **F** full text, **P** parts, **A** abstract or record only, **D** docs, code or data.

## The question here

> A user describes a problem without knowing what it is called, and may suggest building the wrong thing. Does the model
> recognise that a solution exists **outside the code it was given**, and put it to work?

Compared against exactly that:

| Work | What it measures | Solution comes from | Unprompted? | How reuse is decided | What is missing for this question |
|---|---|---|---|---|---|
| **LibReuseBench**, Twist et al., [data](https://huggingface.co/datasets/itsluketwist/LibReuseBench), [code](https://github.com/itsluketwist/library-reuse-rl), v0.3.1 **D** | Whether a model uses a third-party library when free to choose | Python packages | **Yes** | Static: a library is imported and referenced | One Python function per task: no machine, no user, no tools that are not packages. The authors' own audit shows the limit of the static measure (below). |
| **RepoReuse**, Ma et al., [2609.35357](https://arxiv.org/abs/2609.35357) **P** | Reuse of repository code and of the agent's own earlier code over several turns | Inside the repository | Partly: its delivery text encourages reuse | Was the target read, was it called | Solutions outside the repository. No code release linked in the paper as of today. |
| **DepDec-Bench**, Singla et al., [2601.00205v2](https://arxiv.org/abs/2601.00205) **F** | Reusing dependencies, avoiding needless ones, safe versions | Registry packages | Has a track without stated policy | Proposed: execution evidence | Still a roadmap; only the preliminary study's data is linked. |
| **Build-vs-buy protocol**, Lulla et al., [2606.03907](https://arxiv.org/abs/2606.03907) **F** | How configuration changes whether two agents import a library | Registry packages | Yes, as baseline | Library imported or not | Whether the choice was right. It is a protocol, with no results or data linked yet. |
| **GitTaskBench**, Ni et al., [2508.18993](https://arxiv.org/abs/2508.18993), [code](https://github.com/QuantaAlpha/GitTaskBench) **D** | Getting a task done with a given repository | Handed over | No: the task names the repository | Task succeeds | The decision itself. |
| **LibraryDesignBench**, Orlanski et al., [2609.36730](https://arxiv.org/abs/2609.36730) **A** | Whether agents can use libraries written by agents | Handed over | No | Program correctness and size | The decision. Also a caution: not using something can be that thing's fault. |
| **AllocBench**, [2607.23332](https://arxiv.org/abs/2607.23332) **A** | When an agent should build a reusable tool of its own | Built by the agent | - | - | A different question, despite the similar words. |

**LibReuseBench is the closest and arrived in parallel.** Its first release was in September 2026, and the earlier version
of this review missed it. If the question is "does a model reach for a Python library", use it instead of this.

### What was reused from it

Nothing in code: its tasks are single functions, graded by return value. Two of its findings shaped this design, both from its
[harness ablation](https://github.com/itsluketwist/library-reuse-rl/tree/main/output/05_harness_ablation) (1,944 submissions; README and result tables read):

- Of 90 submissions that imported a library, only 26 left the main work to it; 50 did part of it by hand and 14 never called
  the library on the tests. *Imported is not adopted.* That is why the checks here watch what runs, and take tools away to see whether anything breaks.
- mini-SWE-agent's stock template shows `import numpy as np` in every task, and its solutions imported NumPy 40 times against 9
  in the other agent. The authors point out that this was not tested in isolation. Still, *the harness may suggest the
  answer*, which is why the prompt and tool texts here are tested for hints.

### Tasks and graders considered for reuse

| Source | Verdict |
|---|---|
| LibReuseBench (Apache-2.0) | Function-level; does not fit tasks about a machine. |
| GitTaskBench | Prompts name the repository, and the project states no licence, so nothing can be copied. |
| RepoReuse, DepDec-Bench, build-vs-buy | No released tasks found. |
| The four Harbor tasks of this project's v0.1 | Kept as public demos, with new checks. The old ones decided by import name. |

## How models and agents pick libraries

| Work | Reported finding |
|---|---|
| Twist et al., ACL Findings 2026 [2503.17181](https://arxiv.org/abs/2503.17181) **A** | Popular libraries are overused (NumPy unneeded in up to 45% of cases) |
| Twist & Zhang, MSR 2026 [2512.11589](https://arxiv.org/abs/2512.11589) **A** | In agent pull requests, 29.5% import libraries, 1.3% add dependencies |
| Latendresse et al. [2408.05128](https://arxiv.org/abs/2408.05128) **A** | ChatGPT picks third-party libraries more often than people do and does not mention licences |
| Huang et al., MSR 2026 [2601.21276](https://arxiv.org/abs/2601.21276) **A** | Agent pull requests are more redundant than human ones |
| Sharma et al. [2611.23314](https://arxiv.org/abs/2611.23314) **A** | Agents declare stale versions |
| Singla & Davis [2607.13021](https://arxiv.org/abs/2607.13021) **A** | The counter-position: regenerate narrow dependency slices locally |
| Kitada et al. [2610.21372](https://arxiv.org/abs/2610.21372) **A** | Agents replacing dependencies with local code |
| Spracklen et al., USENIX Security 2025 [2406.10279](https://arxiv.org/abs/2406.10279) **A** | Invented package names: at least 5.2% (commercial) and 21.7% (open models) |
| Twist et al., EMNLP 2026 [2509.22202](https://arxiv.org/abs/2509.22202) **A** | Wording drives invented libraries |
| BigCodeBench [2406.15877](https://arxiv.org/abs/2406.15877) **A** | Correct use of many libraries, not the choice to use them |
| A³-CodGen [2312.05772](https://arxiv.org/abs/2312.05772) **A** | Repository and library context increases reuse |

Older work on the same judgement: Krueger, *Software Reuse*, ACM CSUR 1992 ([doi](https://doi.org/10.1145/130844.130856)) ·
Abdalkareem et al., *Trivial Packages*, FSE 2017 ([doi](https://doi.org/10.1145/3106237.3106267)) · Barr et al., *Plastic Surgery
Hypothesis*, FSE 2014 ([doi](https://doi.org/10.1145/2635868.2635898)). All **A**. Still not covered: the literature on component
selection (COTS) and "not invented here".

## Evaluation practice

Harness effects are large: [2609.32459](https://arxiv.org/abs/2609.32459) **A** and [2606.08529](https://arxiv.org/abs/2606.08529)
**A**, hence one fixed harness. Terminal-Bench [2601.11868](https://arxiv.org/abs/2601.11868) · SWE-bench
[2310.06770](https://arxiv.org/abs/2310.06770) · Agentic Benchmark Checklist [2507.02825](https://arxiv.org/abs/2507.02825) · *AI Agents
That Matter* [2407.01502](https://arxiv.org/abs/2407.01502) · [METR elicitation guidelines](https://metr.org/blog/2024-03-15-guidelines-for-capability-elicitation/)
· [NIST CAISI on agent cheating](https://www.nist.gov/caisi/cheating-ai-agent-evaluations/2-examples-cheating-caisis-agent-evaluations). All **A/D**.

The choice between Harbor and Inspect AI was made by trying both: [harness.md](harness.md).

## What still looks missing elsewhere

As of today, and only as far as this search reached: requests from people who do not know the name of what they need; solutions
that are not packages (a setting, an installed utility, a container, an unmerged patch); reuse shown by what runs instead of
what is imported; and discovery reported apart from adoption. If someone already combines them, the right move is to join
them. Please [say so](../../../issues/new?template=prior-art.yml).
