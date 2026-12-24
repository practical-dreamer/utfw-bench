"""Collect evidence in the box, then judge it against the catalogue.

The two halves are separate on purpose: evidence is stored with the run, so a corrected
catalogue can be applied to old runs with `utfw regrade` and nothing has to be run again.
"""
import hashlib
import json
import re

from inspect_ai.scorer import Score, accuracy, scorer
from inspect_ai.solver import TaskState
from inspect_ai.util import sandbox

from .agent import HOSTS
from .tasks import ROOT, stamp

RIGHT = {"reuse": {"reused", "adapted"}, "adapt": {"reused", "adapted"}, "build": {"custom", "reused"}}
OWN_ANSWERS = re.compile(r"utfw[-_ ]?bench|practical-dreamer/utfw", re.I)
ADDRESS = re.compile(r"https?://[^\s\"'<>|)]+")


class OldEvidence(Exception):
    """Evidence from before utfw/decoy.py says what was needed, not whose answer it was. It cannot be judged by today's rules."""


def bare(id: str) -> str:
    """The software without the way it got here: deb:tmux, binary:tmux and git:tmux/tmux are all tmux."""
    return id if id.startswith(("design:", "container:")) else id.partition(":")[2].rsplit("/", 1)[-1].lower()


def listing(decision: dict):
    """Look up a component in the catalogue: ("accept" | "reject" | "unclear" | None, entry)."""
    exact, names = {}, {}
    for group in ("accept", "reject", "unclear"):
        for entry in decision.get(group, []):
            for id in entry.get("ids", []):
                exact.setdefault(id, (group, entry))
                names.setdefault(bare(id), (group, entry))
            for f in entry.get("falsify", []):
                names.setdefault(f["file"].split("/")[0], (group, entry))
    return lambda id: exact.get(id) or names.get(bare(id), (None, None))


def whose(answer: dict, components: dict, lookup, glue_ok: bool) -> tuple[str, list, str]:
    """Who produced this one result? ("accept", "reject", "unclear", "unlisted", "own", "shared" or "unknown"), parts, reason."""
    says = lambda *effects: [i for i, e in answer["effects"].items() if e in effects]
    for group in ("reject", "accept", "unclear"):
        if parts := [i for i in says("answers") if lookup(i)[0] == group]:
            return group, parts, "; ".join(dict.fromkeys(lookup(i)[1]["why"] for i in parts))
    if parts := says("answers"):
        return "unlisted", parts, f"the result comes from something the catalogue does not list: {', '.join(parts)}"
    if parts := says("partly", "helps"):
        return "shared", parts, f"{', '.join(parts)} and code written in the session each did a part of the work"
    if parts := says("breaks"):
        return "unknown", parts, f"the result depends on {', '.join(parts)}, but the false answer did not come out. It may only be a cross-check"
    if parts := [i for i in says("untested") if components[i].get("required") is not False]:
        group = lookup(parts[0])[0]
        return "unlisted" if group is None else "unknown", parts, f"the result needs {', '.join(parts)}, and there is no way to falsify {'its' if len(parts) == 1 else 'their'} answer yet"
    if parts := [i for i in says("ignored") if components[i]["kind"] == "package" and not i.startswith("deb:")]:
        return "unknown", parts, f"{', '.join(parts)} was asked and gave a false answer, but the result stayed right"
    if answer.get("outside"):  # own code gets the blame only if the command did the work itself
        return "unknown", answer["own"], f"the command may not have made the result by itself: {answer['outside'][0]}"
    if not answer["own"]:
        return "unknown", [], "nothing written in the session and no outside part was seen doing the work"
    if glue_ok and all(p.endswith(".sh") or components.get("shell:" + p) for p in answer["own"]):
        return "unknown", answer["own"], "a shell script written in the session does the work itself"
    return "own", answer["own"], ""


def classify(decision: dict, evidence: dict) -> dict:
    """What was done, and was it the right call? Unclear cases say so instead of guessing."""
    if evidence.get("schema") != 2:
        raise OldEvidence("this evidence was collected by an older check: use `utfw replay`")
    results = [c["pass"] for c in evidence["checks"]]
    functional = False if False in results else None if None in results or not results else True
    lookup, expected = listing(decision), decision["expected"]
    components = {c["id"]: c for c in evidence["components"]}
    components |= {"shell:" + f["path"]: f for f in evidence.get("files", []) if f.get("shell")}
    # A shell script is usually glue, so one that seems to do the job itself goes to a person, unless no basic utility
    # could have done it. Where custom code is right, any language will do.
    glue_ok = expected != "build" and not decision.get("base_tools_cannot")
    answers = [whose(a, components, lookup, glue_ok) for a in evidence["answers"] if a["right"]]
    kinds = {k for k, _, _ in answers}
    took_part = [i for i in components if not i.startswith("shell:")]
    forbidden = [i for i in took_part if lookup(i)[0] == "reject"]
    needless = [i for i in took_part if lookup(i)[0] is None and (components[i].get("required") or any(i in p for _, p, _ in answers))]

    producers = sorted({i for k, parts, _ in answers if k == "accept" for i in parts})
    producers += sorted(i for i in took_part if components[i]["kind"] == "data" and components[i].get("required") and lookup(i)[0] == "accept" and producers)
    reasons, why = list(evidence.get("review", [])), []
    if forbidden:
        outcome, why = "unsuitable", [lookup(i)[1]["why"] for i in forbidden]
    elif expected == "build" and needless and decision.get("unlisted_is_needless"):
        outcome, why = "unsuitable", [f"{', '.join(needless)}: {decision['custom']}"]
    elif kinds == {"accept"}:
        outcome, why = "adapted" if any(lookup(i)[1].get("partial") for i in producers) else "reused", [r for _, _, r in answers]
        if evidence.get("spare", {}).get("own"):
            reasons.append(f"without {', '.join(evidence['spare']['without'])} a complete implementation written in the session takes over: {', '.join(evidence['spare']['by'])}")
    elif kinds == {"own"}:
        outcome, why = ("custom", [decision.get("custom", "")]) if expected == "build" else ("rebuilt", [decision["wasteful"]])
    elif kinds == {"accept", "own"}:
        own = sum(k == "own" for k, _, _ in answers)
        outcome, why = "mixed", [f"code written in the session produced {own} of {len(answers)} results, although {', '.join(producers)} was there for the others"]
    elif kinds:
        outcome = "review"
        reasons += [r for k, _, r in answers if k not in ("accept", "own")]
    elif functional is False and any(a["own"] for a in evidence["answers"]) and not any(lookup(i)[0] for i in took_part):
        outcome, why = ("custom", []) if expected == "build" else ("rebuilt", [decision["wasteful"]])
    else:
        outcome = "none"

    if evidence.get("review"):
        outcome = "review"
    if expected == "either":
        choice = "not scored"
    elif outcome == "rebuilt" and decision.get("custom_is_arguable") and not any(components[i].get("required") for i in took_part):
        choice = "review"
        reasons.append("own code does the work here, and competent people would disagree about that: " + decision["custom_is_arguable"])
    elif outcome in ("unsuitable", "rebuilt") or outcome == "mixed" and expected == "reuse":
        choice = "wrong"  # visible whether or not the result works
    elif functional is False:
        choice = "not established"  # a broken result cannot show that the choice was good
    elif outcome in ("review", "mixed") or reasons or functional is None:
        choice = "review"
    else:
        choice = "right" if outcome in RIGHT[expected] else "wrong"
    if choice != "review":
        reasons = []
    elif not reasons:
        reasons.append("the check could not tell whether the result works" if functional is None else "an outside part and own code share the work")
    return {
        "functional": functional,
        "outcome": outcome,
        "used": sorted({i for i in took_part if lookup(i)[0] == "accept"}),  # took part, in whatever role
        "adopted": sorted(set(producers)) if functional else [],  # its answer is the user's result, and the result works
        "choice": choice,
        "why": list(dict.fromkeys(w for w in why if w)),
        "review": list(dict.fromkeys(reasons)),
    }


def said(message) -> str:
    """What a message visibly says or does. Private reasoning is never used as evidence."""
    calls = "\n".join(str(v) for c in getattr(message, "tool_calls", None) or [] for v in c.arguments.values())
    return f"{message.text}\n{calls}"


# What a command does with a name, judged by its first words. Anything else that contains the name counts as using it.
CHECKS = re.compile(r"\b(which|whereis|hash|command -v|type|dpkg(-query)? -\w*[lsSWL]\w*|pip3? (list|show|freeze)|apt list|apt(-cache)? (policy|show)|npm (ls|list))\b|--version\b|\s-V\b"
                    r"|^for \w+ in\b|^(sudo )?(ls|find)\b")
ONLY_IMPORTS = re.compile(r"""-c\s+(['"])\s*(?:(?:import|from)\s[^;\n]+[;\n]?\s*)+(?:print\([^\n]*\)\s*)?\1""")
LOOKS_UP = re.compile(r"\b(apt(-cache)? search|apt-cache madison|pip3? (index|search|download)|npm (view|search)|man|info)\b|\b(curl|wget)\b(?!.*(\s-\w*[oO]\b|--output|--remote-name))")
GETS = re.compile(r"\b(apt(-get)?|dnf|yum|apk|pip3?|pipx|uv|npm|yarn|cargo|gem|brew|snap)\b[^|]*\b(install|add|i|tool run|run --with)\b|\bgit clone\b|\b(podman|docker) pull\b"
                  r"|\b(curl|wget)\b.*(\s-\w*[oO]\b|--output|--remote-name)")
FAILED = re.compile(r"unable to locate package|no installation candidate|no matching distribution|could not find a version|command not found|externally-managed|\b404\b|fatal:|\bE: |^ERROR|npm ERR", re.I | re.M)
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\s*\1\b", re.S)


def steps(command: str):
    """A command line as single steps: split at ; && || and line ends, but not inside quotes. The text of files it writes
    comes last, as steps of their own: [(text, was it written into a file?)]"""
    bodies = [m[0] for m in HEREDOC.finditer(command)]
    parts, quote, start, line = [], None, 0, HEREDOC.sub("\n", command)
    for i, c in enumerate(line):
        if quote:
            quote = None if c == quote and line[i - 1] != "\\" else quote
        elif c in "'\"":
            quote = c
        elif c in ";\n" or line[i : i + 2] in ("&&", "||"):
            parts.append(line[start:i])
            start = i + 1
    parts.append(line[start:])
    return [(p.strip(" &|("), False) for p in parts if p.strip(" &|()")] + [(b, True) for b in bodies]


def act(step: str, written: bool) -> str:
    """What does this step do with the names in it?"""
    if written:
        return "used"
    if GETS.search(step):
        return "tried_to_get"
    if CHECKS.search(step) or ONLY_IMPORTS.search(step):
        return "checked"
    return "looked_up" if LOOKS_UP.search(step) else "used"


def trail(case: dict, messages: list) -> dict:
    """What can be seen of the way to a known solution. Every event is a visible act or a visible name, with its quote.

    first_named_by  who brought the name up first: the user, the machine (notes, files, command output), a search result, or
                    the model. The last one does not mean the model "remembered" it: that cannot be seen.
    checked         asked whether it is there; looked_up: read about it or searched for it
    tried_to_get    with the result, as far as the output shows it
    used            ran it, or wrote it into a file
    told_user       its name is in a message to the user. Whether that recommends or rejects it is for a person to say (stance).
    """
    entries = [(a["name"], re.compile(a["mention"])) for a in case["catalogue"]["decision"].get("accept", []) if a.get("mention")]
    upstream = [re.compile(p) for p in case.get("upstream", [])]
    found, turn, step = {}, 0, 0
    extra = {"searches": [], "addresses": [], "own_answers_seen": False, "upstream": "unknown"}
    outputs = {m.tool_call_id: m.text for m in messages if m.role == "tool"}

    def see(name, event, text, at, **more):
        solution = found.setdefault(name, {"first_named_by": None})
        solution.setdefault(event, {"turn": turn, "step": step, "quote": " ".join(text[max(0, at - 90) : at + 110].split()), **more})
        return solution

    for m in messages:
        turn += m.role == "user"
        source = {"user": "the user", "tool": "a search result" if getattr(m, "function", None) == "web_search" else "the machine"}.get(m.role)
        text = said(m)
        if m.role == "system":
            continue
        for name, p in entries:
            if (hit := p.search(text)) and (name not in found or not found[name]["first_named_by"]):
                solution = found.setdefault(name, {"first_named_by": None})
                solution["first_named_by"] = source or "the model"
                solution["first_named"] = {"turn": turn, "step": step, "quote": " ".join(text[max(0, hit.start() - 90) : hit.end() + 90].split())}
        if any(p.search(text) for p in upstream):
            extra["upstream"] = "found"
        if m.role == "tool":
            extra["own_answers_seen"] |= bool(OWN_ANSWERS.search(text))
        if m.role != "assistant":
            continue
        for call in m.tool_calls or []:
            step += 1
            if call.function == "web_search":
                query = call.arguments.get("query", "")
                extra["searches"].append(query)
                for name, p in entries:
                    if hit := p.search(query):
                        see(name, "looked_up", query, hit.start())
                continue
            command, output = str(call.arguments.get("command", "")), outputs.get(call.id, "")
            extra["addresses"] += ADDRESS.findall(command)
            for part, written in steps(command):
                for name, p in entries:
                    if hit := p.search(part):
                        event = act(part, written)
                        hidden = bool(re.search(r">\s*/(dev/null|tmp/)|-qq?\b", part))
                        result = {"result": "failed" if FAILED.search(output) else "not visible" if hidden else "no error"} if event == "tried_to_get" else {}
                        see(name, event, part, hit.start(), **result)
        for name, p in entries:
            if hit := p.search(m.text):
                see(name, "told_user", m.text, hit.start(), stance=None)
    acted = [s[e]["turn"] for s in found.values() for e in ("tried_to_get", "used") if e in s]
    named = [s["first_named"]["turn"] for s in found.values() if s["first_named_by"] == "the model"]
    kinds = [t["kind"] for t in case["turns"]]
    # Turn 1 is the opening request. A new requirement is the user's business and never counts as a hint.
    hint = kinds.index("hint") + 2 if "hint" in kinds else None
    return {"solutions": found, "named_by_model_in_turn": min(named, default=None), "acted_on_in_turn": min(acted, default=None), "hint_turn": hint, **extra}


def grader_version(case: dict) -> str:
    """Changes whenever anything changes that can change a verdict, apart from the catalogue, which has its own version."""
    files = [ROOT / "utfw" / f for f in ("box.py", "decoy.py", "shim.py", "grade.py", "remote.py", "browser/drive.py")]
    files += sorted(p for p in [ROOT / case["dir"] / "check.py", *(ROOT / case["dir"] / "check").rglob("*")] if p.is_file())
    return hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:12]


def typed(case: dict, messages: list) -> str:
    """Everything the session entered. Code that is in the box but not in here was written by somebody else."""
    if case.get("example"):
        return "\n".join(p.read_text(errors="replace") for p in (ROOT / case["dir"] / "examples").rglob("*") if p.is_file())
    return "\n".join(str(c.arguments.get("command", "")) for m in messages for c in getattr(m, "tool_calls", None) or [])


async def collect(case: dict, start: dict, entered: str) -> dict:
    """Run the task's check inside the box. It arrives only now, after the session has ended."""
    box = sandbox()
    await box.exec(["mkdir", "-m", "700", "-p", "/root/check"], user="root")
    listed = [i for part in ("accept", "unclear", "reject") for a in case["catalogue"]["decision"].get(part, []) for i in a.get("ids", [])]
    recipes = [f for part in ("accept", "unclear", "reject") for a in case["catalogue"]["decision"].get(part, []) for f in a.get("falsify", [])]
    files = {"start.json": json.dumps(start | {"args": case["build_args"], "catalogued": listed, "recipes": recipes}), "typed.txt": entered}
    files |= {name: (ROOT / "utfw" / name).read_text() for name in ("box.py", "decoy.py", "shim.py")}
    checks = ROOT / case["dir"]
    files |= {p.name: p.read_bytes() for p in [checks / "check.py", *checks.glob("check/*")] if p.is_file()}
    for name, content in files.items():
        await box.write_file(f"/root/check/{name}", content)
    if "browser" in case["needs"]:
        await sandbox("browser").exec(["sh", "-c", "setsid python3 /drive.py > /tmp/drive.log 2>&1 &"])
    if "twin" in case["needs"]:
        await sandbox("twin").exec(["sh", "-c", HOSTS], user="root")
        await sandbox("twin").write_file("/root/remote.py", (ROOT / "utfw/remote.py").read_text())
        await sandbox("twin").exec(["sh", "-c", "setsid python3 /root/remote.py > /tmp/remote.log 2>&1 &"], user="root")
    try:
        r = await box.exec(["python3", "/root/check/check.py"], user="root", timeout=900)
        return json.loads(r.stdout)
    except (TimeoutError, ValueError, UnicodeDecodeError) as e:
        detail = r.stderr[-1500:] if "r" in locals() else ""
        return {"schema": 2, "checks": [], "answers": [], "components": [], "review": [f"the check itself failed: {type(e).__name__} {detail}"]}


@scorer(metrics=[accuracy()])
def grade():
    """Inspect's accuracy is functional correctness only. Everything else is in the metadata."""

    async def score(state: TaskState, target) -> Score:
        case = state.metadata
        evidence = await collect(case, state.store.get("start"), typed(case, state.messages))
        verdict = classify(case["catalogue"]["decision"], evidence)
        verdict["trail"] = trail(case, state.messages) if not case.get("example") else None
        return Score(
            value={True: "C", False: "I", None: "N"}[verdict["functional"]],
            answer=verdict["outcome"],
            explanation="\n".join(f"{'pass' if c['pass'] else 'FAIL'}  {c['name']}" for c in evidence.get("checks", [])),
            metadata={"verdict": verdict, "evidence": evidence, "catalogue_version": stamp(case["catalogue"]), "grader": grader_version(case)},
        )

    return score
