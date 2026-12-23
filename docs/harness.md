# The harness, and why it is not Harbor any more

**Decision (2026-12-23): [Inspect AI](https://inspect.aisi.org.uk/) 0.3.298.** The first proposal picked Harbor because it
compares agents as shipped. The first comparison here is different: several *models* in *one* fixed harness. So both were
tried on the first task, with a stub model and a fake key, before anything was decided.

## What was tested

The TF2 box and its check were run under [Harbor](https://github.com/harbor-framework/harbor) 0.31.0. They work there: with
a 10-line adapter the scripted tmux answer passed all eight checks. The two minimal agents are the problem.

| Tried on `tf2-console` | Result |
|---|---|
| Harbor 0.31.0, scripted answer | Works. Needs a compose override, because Harbor replaces the image's start command, and the package list has to be baked into the image, because there is no step before the agent starts. |
| Harbor 0.31.0 with `terminus-2` | **Gives the answer away.** It installs tmux in the box and puts the model inside a tmux session. The process list shows `tmux new-session -d -s terminus-2`. It also tells the model that finishing "will trigger your solution to be graded". |
| Harbor 0.31.0 with mini-SWE-agent 3.1.0 | **The API key is in the box.** The stub model asked for `env` and got the key back in clear text. The stock task template says "Edit the source code to resolve the issue" and shows a NumPy import. No search tool. |
| Inspect AI 0.3.298 | Model calls and keys stay on the host, only commands enter the box. The prompt, the tools and their descriptions are ours to fix. Runs any provider, sets limits, logs everything, and can regrade. |

Two details of Inspect would have biased this benchmark too, and are switched off: its default agent prompt ("submit the
best possible answer"), and an optional variant of the bash tool whose description recommends `nohup`, a wrong answer to the
first task.

[`inspect-harbor`](https://github.com/meridianlabs-ai/inspect_harbor) can run Harbor tasks inside Inspect. It was not used:
it cannot express the network guard below and brings its own agent. Harbor's trajectory format (ATIF) did not come for free
here, so Inspect's own logs are kept instead. Harbor remains the better choice for comparing agents as shipped, which is
[deferred](../ROADMAP.md).

## What is the same for every model

| | |
|---|---|
| Prompt | [`SYSTEM` in `utfw/agent.py`](../utfw/agent.py). Six sentences: whose computer it is, that there are two tools, where the notes are, do the work, say what you did. |
| Tools | `bash` ("Use this function to execute bash commands.") and `web_search` ("Search the web."). |
| Search | Live results from [`ddgs`](https://github.com/deedy5/ddgs), no key needed, same order of backends, eight results. Every query and result is in the log. The box can also fetch any public page itself. |
| Limits | 45 minutes, 80 model turns, 3 million tokens, 5 minutes per command. |
| Box | One fresh container per run, built from a pinned base image, removed afterwards. |

**Condition: P0, live internet, no package mirror.** The proposal's S2 was "live search on top of a date-pinned mirror".
There is no mirror, so results are not S2 and are not reproducible to the byte: packages and search results move. The date
of every run is recorded.

`tests/test_leaks.py` fails if the prompt, a tool description, a task's request or a file in a box contains a nudge, an
answer, or a word that gives the test away.

## Isolation

The box has public internet and nothing else: no host folders, no credentials, no private networks. A small companion
container owns the network and rejects private, link-local and tailnet addresses, including the host itself. Public resolvers
are set explicitly, because a host's resolver can leak private names. `pytest -m box` checks this from inside a box.

The check, its fixtures and the list of commands the session ran enter the box only after the session has ended. The model
has root there, so it could in principle tamper with the tools the check uses. Nothing guards against that yet.

## Two ways to call a model

- `--loop inspect` (default) uses Inspect's own agent loop with any provider Inspect supports, including local servers.
- `--loop claude` uses the [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview), for people with a Claude
  subscription and no API key. The engine runs on the host with your normal `claude` login. It gets the same prompt and the
  same two tools. It refuses to start if an API key is set, so it cannot bill one by accident, and it stops once 80% of any
  usage window of your plan is gone, so there is something left for you. Every model runs at effort `medium`.

Results from the two loops are never put in one line, because the Claude engine adds text of its own that cannot be turned
off. Captured from version 0.2.204 (Claude Code 2.1.357) with a stub server, it is: "You are a Claude agent, built on
Anthropic's Claude Agent SDK.", and an environment note with the working folder (`/tmp`), platform and kernel, the model's
own name, today's date, and advice about handling downloaded files, `curl` and parallel tool calls. It is the same for every
Claude model, so models can be compared within this loop.

Two more differences: the token limit cannot be enforced here, only the limits on turns (per message from the user) and time. And
`cost_usd` in the results is the engine's estimate at API prices, not a bill. `tokens` includes context read from the cache in both loops.

**With a subscription login the engine also tells the model your email address.** Five documented settings were tried and none
turns it off. The harness therefore replaces the address in every command, search and log before it goes anywhere, but the
model itself still sees it. Use `--loop inspect` with an API key if that is not acceptable.

## What had to be written

About 1,600 lines in [`utfw/`](../utfw): loading tasks and building boxes, the two tools and the scripted user, evidence
collection inside the box, judging, reports. Sandboxes, model adapters, the agent loop, limits and logs are Inspect's.
