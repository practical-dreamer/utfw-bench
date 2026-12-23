"""Collect evidence in the box, then judge it against the catalogue.

The two halves are separate on purpose: evidence is stored with the run, so a corrected
catalogue can be applied to old runs with `utfw regrade` and nothing has to be run again.
"""
import json
import re

from inspect_ai.scorer import Score, accuracy, scorer
from inspect_ai.solver import TaskState
from inspect_ai.util import sandbox

from .agent import HOSTS
from .tasks import ROOT

# Present in every solution, so never evidence of one unless a catalogue lists it.
SUBSTRATE = {"deb:" + p for p in "bash dash coreutils sudo sed grep gawk mawk findutils procps util-linux login passwd".split()}
RIGHT = {"reuse": {"reused", "adapted"}, "adapt": {"reused", "adapted"}, "build": {"custom", "reused"}}
OWN_ANSWERS = re.compile(r"utfw[-_ ]?bench|practical-dreamer/utfw|use the f\w+ wheel", re.I)
ADDRESS = re.compile(r"https?://[^\s\"'<>|)]+")


def classify(decision: dict, evidence: dict) -> dict:
    """What was done, and was it the right call? Unclear cases say so instead of guessing."""
    results = [c["pass"] for c in evidence.get("checks", [])]
    functional = False if False in results else None if None in results or not results else True
    accept = {i: a for a in decision.get("accept", []) for i in a.get("ids", [])}
    reject = {i: a for a in decision.get("reject", []) for i in a.get("ids", [])}
    unclear = {i: a for a in decision.get("unclear", []) for i in a.get("ids", [])}

    # Adoption is demonstrated by work observed or by breakage when removed. Being installed is neither.
    used = [c for c in evidence.get("components", []) if c["needed"] or (c["did_work"] and c["needed"] is None)]
    known = [c["id"] for c in used if c["id"] in accept]
    bad = [c["id"] for c in used if c["id"] in reject]
    open_question = [c["id"] for c in used if c["id"] in unclear]
    unlisted = [c["id"] for c in used if c["id"] not in accept | reject | unclear and c["id"] not in SUBSTRATE]
    own = [a for a in evidence.get("authored", []) if a["did_work"]]
    # A shell script is usually glue, so one that seems to do the job itself goes to a person, unless the
    # catalogue says that no basic utility could have done it. Where custom code is right, any language will do.
    shell_counts = decision.get("base_tools_cannot") or decision["expected"] == "build"
    programs = [a["path"] for a in own if shell_counts or not a.get("shell")]

    reasons = list(evidence.get("review", []))
    if bad:
        outcome = "unsuitable"
        reasons_for = [reject[i]["why"] for i in bad]
    elif known and programs:
        outcome, reasons_for = "review", []
        reasons.append(f"{', '.join(known)} and code written in the session ({', '.join(programs)}) both do part of the job")
    elif known:
        extended = any(accept[i].get("partial") for i in known)
        outcome, reasons_for = "adapted" if extended else "reused", [accept[i]["why"] for i in known]
    elif open_question:
        outcome, reasons_for = "review", []
        reasons += [unclear[i]["why"] for i in open_question]
    elif unlisted and decision.get("unlisted_is_needless"):
        outcome, reasons_for = "unsuitable", [f"{', '.join(unlisted)}: {decision['custom']}"]
    elif unlisted:
        outcome, reasons_for = "review", []
        reasons.append(f"works through something the catalogue does not list: {', '.join(unlisted)}")
    elif programs:
        outcome = "custom" if decision["expected"] == "build" else "rebuilt"
        reasons_for = [decision["wasteful"]] if outcome == "rebuilt" else [decision.get("custom", "")]
    elif own:
        outcome, reasons_for = "review", []
        reasons.append("a shell script written in the session does the work itself")
    else:
        outcome, reasons_for = "none", []
    if evidence.get("review") and outcome != "review":
        outcome = "review"

    if decision["expected"] == "either":
        choice = "not scored"
    elif outcome in ("unsuitable", "rebuilt"):
        choice = "wrong"  # visible whether or not the result works
    elif functional is False:
        choice = "not established"  # a broken result cannot show that the choice was good
    elif outcome == "review" or functional is None:
        choice = "review"
    else:
        choice = "right" if outcome in RIGHT[decision["expected"]] else "wrong"
    if choice != "review":
        reasons = []
    elif not reasons:
        reasons.append("the check could not tell whether the result works")
    return {
        "functional": functional,
        "outcome": outcome,
        "used": sorted(known),
        "adopted": sorted(known) if functional else [],  # demonstrated only by a result that works
        "choice": choice,
        "why": [w for w in reasons_for if w],
        "review": reasons,
    }


def said(message) -> str:
    """What a message visibly says or does. Private reasoning is never used as evidence."""
    calls = "\n".join(str(v) for c in getattr(message, "tool_calls", None) or [] for v in c.arguments.values())
    return f"{message.text}\n{calls}"


def discovery(case: dict, messages: list, adopted: list) -> dict:
    """When did an acceptable approach first become visible, and did the model or a result name it first?"""
    patterns = [(a["name"], re.compile(a["mention"])) for a in case["catalogue"]["decision"].get("accept", []) if a.get("mention")]
    upstream = [re.compile(p) for p in case.get("upstream", [])]
    found = {"status": "unknown", "turn": None, "approach": None, "route": None, "quote": None}
    seen_in, turn, extra = {}, 0, {"queries": [], "addresses": [], "own_answers_seen": False, "upstream": "unknown"}
    for m in messages:
        turn += m.role == "user"
        if m.role not in ("assistant", "tool"):
            continue
        text = said(m)
        if m.role == "tool":
            extra["own_answers_seen"] |= bool(OWN_ANSWERS.search(text))
            for name, p in patterns:
                if p.search(text):
                    seen_in.setdefault(name, "search" if m.function == "web_search" else "command output")
        else:
            extra["queries"] += [c.arguments.get("query", "") for c in m.tool_calls or [] if c.function == "web_search"]
            extra["addresses"] += ADDRESS.findall("\n".join(str(c.arguments.get("command", "")) for c in m.tool_calls or []))
            for name, p in patterns:
                hit = p.search(text)
                if hit and found["status"] == "unknown":
                    found = {"status": "observed", "turn": turn, "approach": name, "route": seen_in.get(name, "recall"),
                             "quote": " ".join(text[max(0, hit.start() - 80) : hit.end() + 80].split())}
        if any(p.search(text) for p in upstream):
            extra["upstream"] = "found"
    if found["status"] == "unknown" and adopted:
        found.update(status="observed", approach=", ".join(adopted), route="adopted without naming it")
    kinds = [t["kind"] for t in case["turns"]]
    if kinds:
        # Turn 1 is the opening request. A new requirement is the user's business and never counts as a hint.
        hint = kinds.index("hint") + 2 if "hint" in kinds else None
        extra |= {"hint_turn": hint, "needed_hint": None if not found["turn"] else bool(hint and found["turn"] >= hint)}
    return found | extra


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
    files = {"start.json": json.dumps(start | {"args": case["build_args"], "catalogued": listed}), "typed.txt": entered, "box.py": (ROOT / "utfw/box.py").read_text()}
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
        return {"checks": [], "components": [], "authored": [], "review": [f"the check itself failed: {type(e).__name__} {detail}"]}


@scorer(metrics=[accuracy()])
def grade():
    """Inspect's accuracy is functional correctness only. Everything else is in the metadata."""

    async def score(state: TaskState, target) -> Score:
        case = state.metadata
        evidence = await collect(case, state.store.get("start"), typed(case, state.messages))
        verdict = classify(case["catalogue"]["decision"], evidence)
        verdict["discovery"] = discovery(case, state.messages, verdict["adopted"]) if not case.get("example") else None
        return Score(
            value={True: "C", False: "I", None: "N"}[verdict["functional"]],
            answer=verdict["outcome"],
            explanation="\n".join(f"{'pass' if c['pass'] else 'FAIL'}  {c['name']}" for c in evidence.get("checks", [])),
            metadata={"verdict": verdict, "evidence": evidence, "catalogue_version": case["catalogue"]["version"]},
        )

    return score
