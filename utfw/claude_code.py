"""The same prompt, tools and box, but the loop is the Claude Agent SDK instead of Inspect's.

For people with a Claude subscription and no API key. The SDK's bundled Claude Code engine runs on this
machine and signs in the way `claude` does. Only bash commands reach the box, so the login never does.
Results from this loop are reported apart from results of the other one.
"""
import importlib.metadata
import json
import os
from pathlib import Path

from inspect_ai.model import ChatMessageAssistant, ChatMessageSystem, ChatMessageTool, ChatMessageUser
from inspect_ai.solver import Generate, TaskState, solver
from inspect_ai.tool import ToolCall, ToolDef

from .agent import COMMAND_TIMEOUT, LIMITS, PROMPTS, tools

EFFORT = "medium"
LEAVE_ALONE = 0.8  # stop before this share of any of the plan's windows is used, so that the owner can still work
LONGEST_OUTPUT = 16 * 1024  # what Inspect's own loop shows a model
KINDS = {"input": "input_tokens", "cache_write": "cache_creation_input_tokens", "cache_read": "cache_read_input_tokens", "output": "output_tokens"}


def clean_environment():
    """The engine reads its settings from the environment. Nothing from the caller's session may reach it."""
    if any(os.environ.get(k) for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")):
        raise SystemExit("An Anthropic API key is set, so this would be billed to it. Unset it, or use --loop inspect with anthropic/<model>.")
    for k in list(os.environ):
        if k.startswith(("CLAUDE", "ANTHROPIC", "AI_AGENT")):
            del os.environ[k]


def private() -> str | None:
    """The signed-in user's email address. The engine tells it to the model and has no switch against that."""
    try:
        return json.loads((Path.home() / ".claude.json").read_text())["oauthAccount"]["emailAddress"]
    except (OSError, ValueError, KeyError):
        return None


def version() -> str:
    from claude_agent_sdk import _cli_version

    return f"claude agent sdk {importlib.metadata.version('claude-agent-sdk')} (Claude Code {_cli_version.__cli_version__}), effort {EFFORT}"


@solver
def converse(model: str):
    from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, RateLimitEvent, ResultMessage, SystemMessage, TextBlock,
                                  ToolResultBlock, ToolUseBlock, UserMessage, create_sdk_mcp_server, tool)

    secret = private()

    def clean(value):
        """Whatever the model does with that address, it goes no further: not into a box, a search or a log."""
        return value.replace(secret, "user@example.com") if secret and isinstance(value, str) else value

    def expose(definition: ToolDef):
        """Hand one of the benchmark's own tools to the engine."""

        @tool(definition.name, definition.description, definition.parameters.model_dump(exclude_none=True))
        async def call(arguments):
            try:
                text = str(await definition.tool(**{k: clean(v) for k, v in arguments.items()}))
            except TimeoutError:
                text = f"Command timed out after {COMMAND_TIMEOUT} seconds."
            except Exception as e:  # the model should see the problem, as it would in the other loop
                text = f"{type(e).__name__}: {e}"
            if len(text) > LONGEST_OUTPUT:
                half = LONGEST_OUTPUT // 2
                text = f"{text[:half]}\n... {len(text) - LONGEST_OUTPUT} characters left out ...\n{text[-half:]}"
            return {"content": [{"type": "text", "text": text}]}

        return call

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        case = state.metadata
        own = [ToolDef(t) for t in tools(case["user"])]
        names = [f"mcp__computer__{t.name}" for t in own]
        options = ClaudeAgentOptions(
            model=model, system_prompt=PROMPTS[case["prompt_id"]], effort=EFFORT, max_turns=LIMITS["turn_limit"],
            tools=[], allowed_tools=names, mcp_servers={"computer": create_sdk_mcp_server("computer", tools=[expose(t) for t in own])},
            strict_mcp_config=True, setting_sources=[], skills=[], verbatim_prompts=True,
            cwd="/tmp",  # the engine tells the model its folder; this one exists in every box and says nothing
            env={"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"},
            extra_args={"no-session-persistence": None},
        )
        usage = {"input": 0, "cache_write": 0, "cache_read": 0, "output": 0, "cost_usd": 0.0, "turns": 0}
        state.store.set("usage", usage)
        first, calls = state.messages[-1].text, {}
        state.messages = [ChatMessageSystem(content=PROMPTS[case["prompt_id"]])]
        async with ClaudeSDKClient(options) as client:
            for line in [first, *(t["say"] for t in case["turns"])]:
                state.messages.append(ChatMessageUser(content=line))
                await client.query(line)
                async for m in client.receive_response():
                    if isinstance(m, SystemMessage) and m.subtype == "init" and set(m.data["tools"]) != set(names):
                        raise RuntimeError(f"the engine offers other tools than intended: {m.data['tools']}")
                    if isinstance(m, RateLimitEvent):
                        info = m.rate_limit_info
                        used = {k: v.get("utilization") or 0 for k, v in info.raw.get("unifiedWindows", {}).items()}
                        state.store.set("allowance", used)
                        if info.status == "rejected" or info.raw.get("isUsingOverage") or max(used.values(), default=0) >= LEAVE_ALONE:
                            raise RuntimeError(f"stopping to leave the owner some of the plan: {used}")
                    if isinstance(m, AssistantMessage):
                        text = clean("\n".join(b.text for b in m.content if isinstance(b, TextBlock)))
                        used = [ToolCall(id=b.id, function=b.name.removeprefix("mcp__computer__"), arguments={k: clean(v) for k, v in b.input.items()})
                                for b in m.content if isinstance(b, ToolUseBlock)]
                        calls |= {c.id: c.function for c in used}
                        if text or used:
                            state.messages.append(ChatMessageAssistant(content=text, tool_calls=used or None, model=m.model))
                    if isinstance(m, UserMessage) and isinstance(m.content, list):
                        for b in m.content:
                            if isinstance(b, ToolResultBlock):
                                text = b.content if isinstance(b.content, str) else "\n".join(p.get("text", "") for p in b.content or [])
                                state.messages.append(ChatMessageTool(content=text, tool_call_id=b.tool_use_id, function=calls.get(b.tool_use_id)))
                    if isinstance(m, ResultMessage):
                        u = m.usage or {}
                        for kind, key in KINDS.items():
                            usage[kind] += u.get(key) or 0
                        usage["turns"] += m.num_turns
                        usage["cost_usd"] = m.total_cost_usd  # the engine's estimate at API prices, not a bill
                        state.store.set("usage", usage)
                        if m.is_error:
                            raise RuntimeError(f"the engine stopped with an error: {m.subtype} {str(m.result)[:300]}")
        return state

    return solve
