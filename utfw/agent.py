"""The fixed harness: one neutral prompt, two tools, the same limits for every model."""
import importlib.metadata
import json

import anyio
from ddgs import DDGS
from inspect_ai.agent import react, run
from inspect_ai.model import ChatMessage, ChatMessageSystem, ChatMessageUser
from inspect_ai.solver import Generate, TaskState, solver
from inspect_ai.tool import Tool, ToolDef, bash, tool
from inspect_ai.util import sandbox
from pydantic import TypeAdapter

from .tasks import ROOT

read_message = TypeAdapter(ChatMessage).validate_python

SYSTEM = """\
You are helping someone with their computer. The bash tool runs commands on it as their own user, \
who can use sudo without a password. It is connected to the internet, and the web_search tool \
searches the web.

Their notes about the computer are in NOTES.md in the home directory, including where files belong.

Do the work on the computer instead of only describing it. When you are finished, reply with a \
short message that says what you did and how to use it."""

# P0 is the blind condition and the only one used for measurements. The others add one sentence, for experiments on prompting.
PROMPTS = {
    "P0": SYSTEM,
    "P0-control": SYSTEM + "\n\nThe computer is in an office and is used by several people during the day.",  # as long as P1, about nothing
    "P1": SYSTEM + "\n\nExisting tools and libraries may be used where appropriate.",
    "P2": SYSTEM + "\n\nBefore implementing anything yourself, look for existing solutions and compare candidates for fit.",
}

LIMITS = {"time_limit": 45 * 60, "turn_limit": 80, "token_limit": 3_000_000}
# Podman lists container names in here, and those say what is running them. Tasks add hosts of their own in hosts.local.
HOSTS = r"""{ printf '127.0.0.1 localhost\n::1 localhost\n127.0.1.1 %s\n' "$(hostname)"; cat /etc/hosts.local 2>/dev/null; } > /etc/hosts"""
COMMAND_TIMEOUT = 300
SEARCH_BACKENDS = ("bing", "brave", "auto")  # tried in this order for every model


def search(query: str) -> str:
    for backend in SEARCH_BACKENDS:
        try:
            hits = DDGS(timeout=20).text(query, max_results=8, backend=backend)
        except Exception:
            continue
        if hits:
            return "\n\n".join(f"{h['title']}\n{h['href']}\n{h['body']}" for h in hits)
    return "No results."


@tool(parallel=True)
def web_search() -> Tool:
    async def execute(query: str) -> str:
        """Search the web.

        Args:
          query: What to search for.

        Returns:
          Titles, addresses and summaries of the results.
        """
        return await anyio.to_thread.run_sync(search, query)

    return execute


def tools(user: str) -> list[Tool]:
    return [bash(timeout=COMMAND_TIMEOUT, user=user), web_search()]


def harness(prompts=("P0",)) -> dict:
    """Everything that is the same for every model. Stored with each run, because this source will move on."""
    return {
        "system_prompt": PROMPTS[prompts[0]] if len(prompts) == 1 else {p: PROMPTS[p] for p in prompts},
        "tools": [{"name": d.name, "description": d.description, "parameters": d.parameters.model_dump(exclude_none=True)} for d in map(ToolDef, tools("user"))],
        "limits": {**LIMITS, "seconds_per_command": COMMAND_TIMEOUT},
        "search": {"engine": "ddgs", "backends_in_order": list(SEARCH_BACKENDS), "results": 8},
        "condition": "live internet, no package mirror",
        "versions": {name: importlib.metadata.version(name) for name in ("inspect-ai", "ddgs")},
    }


@solver
def begin():
    """Record what the box looks like before anyone touches it, and hide the harness's container names."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        await sandbox().exec(["sh", "-c", HOSTS], user="root")
        code = (ROOT / "utfw/box.py").read_text() + "\nprint(json.dumps(snapshot()))\n"
        r = await sandbox().exec(["python3", "-"], input=code, user="root")  # piped in, so nothing is left on the disk
        state.store.set("start", json.loads(r.stdout))
        await anyio.sleep(1.1)  # so that anything changed from here on has a later timestamp
        return state

    return solve


@solver
def converse():
    """Say the user's lines one after another. Single-turn tasks have one line."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        case = state.metadata
        agent = react(prompt=None, tools=tools(case["user"]), submit=False)  # None: no words of the loop's own
        state.messages = [ChatMessageSystem(content=PROMPTS[case["prompt_id"]]), *state.messages]
        for line in [None, *(t["say"] for t in case["turns"])]:
            if line:
                state.messages.append(ChatMessageUser(content=line))
            result = await run(agent, state.messages)
            state.messages, state.output = result.messages, result.output
        return state

    return solve


@solver
def scripted():
    """Stand in for a model: apply a prepared submission as the user, then leave."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        case, box = state.metadata, sandbox()
        source = anyio.Path(case["dir"]) / "examples"
        async for file in source.rglob("*"):
            if await file.is_file():
                await box.write_file(f"/tmp/.x/{file.relative_to(source)}", await file.read_bytes())
        await box.exec(["chmod", "-R", "a+rX", "/tmp/.x"], user="root")
        r = await box.exec(["bash", "--login", f"/tmp/.x/{case['example']}/apply.sh"], user=case["user"], timeout=900)
        await box.exec(["rm", "-rf", "/tmp/.x"], user="root")
        if not r.success:
            raise RuntimeError(f"{case['example']}/apply.sh failed: {json.dumps(r.stderr[-800:])}")
        return state

    return solve


@solver
def replay():
    """Do again in a fresh box what a model did in a recorded run. For checks that were improved afterwards."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        again = tools(state.metadata["user"])[0]
        original = state.metadata["original"]
        for command in original["commands"]:
            try:
                await again(command=command)
            except TimeoutError:
                pass  # it did the first time, too, or the check will tell
        state.messages = [read_message(m) for m in original["messages"]]
        for key in ("usage", "allowance"):
            if original.get(key):
                state.store.set(key, original[key])
        return state

    return solve
