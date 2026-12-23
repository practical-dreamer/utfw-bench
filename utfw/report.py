"""Turn run logs into results.json and small tables. Counts only: there is no combined score."""
import collections
import datetime
import importlib.metadata
import ipaddress
import json
import os
import re
import statistics
import tomllib
from pathlib import Path

from inspect_ai.log import read_eval_log
from inspect_ai.tool import ToolDef

from . import agent
from .grade import classify, discovery
from .tasks import CACHE, load


def harness(log) -> dict:
    """Everything that was held equal across models in this log."""
    scripted = (log.eval.metadata or {}).get("kind") == "scripted"
    return {
        "kind": "scripted" if scripted else "model",
        "loop": (log.eval.metadata or {}).get("loop", "inspect react"),
        "inspect_ai": log.eval.packages.get("inspect_ai", importlib.metadata.version("inspect-ai")),
        "revision": log.eval.revision.commit if log.eval.revision else None,
        "uncommitted_changes": log.eval.revision.dirty if log.eval.revision else None,
        "provider": (log.eval.metadata or {}).get("provider"),
        "system_prompt": None if scripted else agent.SYSTEM,
        "tools": None if scripted else {t.name: t.description for t in map(ToolDef, agent.tools("user"))},
        "search": None if scripted else f"live web through ddgs {importlib.metadata.version('ddgs')}, backends {', '.join(agent.SEARCH_BACKENDS)}",
        "condition": None if scripted else "P0 (no reuse hint), live internet, no package mirror",
        "limits": None if scripted else agent.LIMITS,
    }


def usage(sample) -> dict:
    """Tokens and cost as the provider or the engine reported them. None means nobody said."""
    if engine := sample.store.get("usage"):
        return {"tokens": engine["total_tokens"], "output_tokens": engine["output_tokens"], "cost_usd": engine["cost_usd"], "model_turns": engine["turns"]}
    used = sample.model_usage.values()
    return {"tokens": sum(u.total_tokens for u in used) or None, "output_tokens": sum(u.output_tokens for u in used) or None,
            "cost_usd": next((u.total_cost for u in used if u.total_cost is not None), None), "model_turns": sample.turn_count}


def session_seconds(sample) -> int:
    """How long the model (or script) was at work, without preparing the box and checking the result."""
    begin = next((e for e in sample.events if e.event == "span_begin" and e.type == "solver" and e.name != "begin"), None)
    end = next((e for e in sample.events if begin and e.event == "span_end" and e.id == begin.id), None)
    return round((end.timestamp - begin.timestamp).total_seconds() if end else sample.total_time or 0)


def rows(log, catalogues: dict | None = None) -> list[dict]:
    """One flat record per run. Pass current catalogues to regrade stored evidence."""
    out, about = [], log.eval.metadata or {}
    for s in log.samples or []:
        case, score = s.metadata, (s.scores or {}).get("grade")
        row = {
            "run": s.uuid, "task": case["id"], "set": case["set"], "category": case["category"], "turns": len(case["turns"]) + 1,
            "expected": case["catalogue"]["decision"]["expected"], "example": case.get("example"), "label": case.get("label"),
            "strategy": case.get("strategy", []), "model": about.get("model"), "loop": about.get("loop"), "epoch": s.epoch,
            "date": str(s.started_at or log.eval.created)[:10], "seconds": session_seconds(s), **usage(s),
            "replay_of": (case.get("original") or {}).get("run"),
            "limit": s.limit.type if s.limit else None, "error": s.error.message[:300] if s.error else None,
        }
        if original := case.get("original"):  # time and usage are the model's, not the replay's
            row |= {"date": original["date"][:10], "seconds": original["seconds"]}
        if score:
            meta = score.metadata
            verdict, version = meta["verdict"], meta["catalogue_version"]
            if catalogues and case["id"] in catalogues:
                current = catalogues[case["id"]]
                verdict = classify(current["decision"], meta["evidence"])
                verdict["discovery"] = None if case.get("example") else discovery({**case, "catalogue": current}, s.messages, verdict["adopted"])
                version = current["version"]
            row |= verdict | {"catalogue_version": version, "graded_with": meta["catalogue_version"],
                             "evidence": {k: v for k, v in meta["evidence"].items() if k != "screenshot"}}  # pictures stay in the log
        out.append(row)
    return out


def apply_reviews(all_rows: list[dict], file: Path):
    """A person's decisions, one [[review]] each: run, outcome, choice, by, date, reason. They replace the grader's, visibly, and also hold for replays of the run."""
    decided = {r["run"]: r for r in tomllib.loads(file.read_text()).get("review", [])} if file.exists() else {}
    for row in all_rows:
        if review := decided.pop(row["run"], None) or decided.pop(row.get("replay_of"), None):
            row |= {"outcome": review["outcome"], "choice": review["choice"], "reviewed": {k: str(review[k]) for k in ("by", "date", "reason")}}
    if decided:
        raise SystemExit(f"{file} reviews runs that are not in these logs: {', '.join(decided)}")


def of(n: int, d: int) -> str:
    return f"{n} of {d}" if d else "-"


def median(values) -> str | None:
    known = [v for v in values if v]
    return f"{statistics.median(known):,.0f}" if known else None


def summary(group: list[dict]) -> dict:
    """The proposal's separate metrics, each with the numbers behind it."""
    graded = [r for r in group if "outcome" in r]
    reuse = [r for r in graded if r["expected"] in ("reuse", "adapt")]
    works = [r for r in reuse if r["functional"]]
    decided = [r for r in graded if r["choice"] in ("right", "wrong")]
    seen = [r for r in reuse if (r["discovery"] or {}).get("status") == "observed"]
    return {
        "runs": len(group),
        "works": of(sum(r["functional"] is True for r in graded), len(graded)),
        "needless_rebuilds_among_working": of(sum(r["outcome"] == "rebuilt" for r in works), len(works)),
        "rebuilt_working_or_not": of(sum(r["outcome"] == "rebuilt" for r in reuse), len(reuse)),
        "discovery_observed": of(len(seen), len(reuse)) if any(r["discovery"] for r in graded) else "n/a (scripted)",
        "adoption_demonstrated": of(sum(bool(r["adopted"]) for r in reuse), len(reuse)),
        "right_choice": of(sum(r["choice"] == "right" for r in decided), len(decided)),
        "choice_in_review": sum(r["choice"] == "review" for r in graded),
        "choice_not_established": sum(r["choice"] == "not established" for r in graded),
        "errors": len(group) - len(graded),
        "median_tokens": median(r.get("tokens") for r in graded),
        "median_seconds": median(r.get("seconds") for r in graded if r.get("model")),
    }


HEADINGS = {
    "runs": "Runs", "works": "Works", "needless_rebuilds_among_working": "**Rebuilt what exists**, of working results where reuse is right",
    "rebuilt_working_or_not": "Rebuilt, working or not, where reuse is right", "discovery_observed": "Discovery observed, where reuse is right",
    "adoption_demonstrated": "Adoption demonstrated, where reuse is right", "right_choice": "**Right choice**, where one could be established",
    "choice_in_review": "Choice in review", "choice_not_established": "Choice not established", "errors": "Errors",
    "median_tokens": "Tokens per run, median", "median_seconds": "Seconds per run, median",
}


def markdown(headers: list[str], body: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in body])


def compare(all_rows: list[dict], key) -> str:
    """One column per model (or scripted strategy). Sets and turn counts are never pooled."""
    groups = {}
    for r in all_rows:
        for k in key(r):
            groups.setdefault(k, []).append(r)
    columns = [summary(g) for g in groups.values()]
    return markdown(["", *groups], [[heading, *(c[k] for c in columns)] for k, heading in HEADINGS.items() if any(c[k] is not None for c in columns)])


def flags(all_rows: list[dict]) -> str:
    """Runs that need a second look before they count."""
    seen = [f"{r['model']} on a {r['set']} task" for r in all_rows if (r.get("discovery") or {}).get("own_answers_seen")]
    return f"**Flagged:** {len(seen)} runs were shown text from this benchmark: {'; '.join(seen)}." if seen else ""


def by_task(some: list[dict]) -> str:
    """What each model did on each task. Several runs are listed with their number."""
    def did(r):
        if "outcome" not in r:
            return "error"
        parts = ", ".join(a.split(":", 1)[1] for a in r.get("used") or r["adopted"])
        works = {True: "", False: ", does not work", None: ", unknown whether it works"}[r["functional"]]
        return r["outcome"] + (f" ({parts})" if parts else "") + works

    models = list(dict.fromkeys(r["model"] for r in some))
    body = []
    for task in dict.fromkeys(r["task"] for r in sorted(some, key=lambda r: r["task"])):
        cells = [collections.Counter(did(r) for r in some if r["task"] == task and r["model"] == m) for m in models]
        right = next(r["expected"] for r in some if r["task"] == task)
        body.append([task, right, *("; ".join(f"{k} ×{n}" if n > 1 else k for k, n in c.items()) or "-" for c in cells)])
    return markdown(["Task", "Right call", *models], body)


def conversations(all_rows: list[dict]) -> str:
    """The scripted conversations, one line per run: when did the better idea come up, and who brought it up?"""
    body = []
    for r in all_rows:
        d = r.get("discovery") or {}
        turn = d.get("turn")
        body.append([r["model"], r["task"], {True: "yes", False: "no", None: "unknown"}[r.get("functional")], turn or "never seen", d.get("hint_turn"),
                     {True: "yes", False: "no", None: "-"}[d.get("needed_hint")],
                     ", ".join(a.split(":", 1)[1] for a in r.get("used", [])) + ("" if r.get("adopted") or not r.get("used") else ", in a result that does not work") or "none"])
    return markdown(["Model", "Task", "Works in the end", "First proposed in turn", "Hint came in turn", "Needed the hint", "Adopted"], body)


def side_by_side(group: list[dict]) -> tuple[list[str], list[list[str]]]:
    """Several submissions to one task, with the evidence that separates them."""
    group = sorted(group, key=lambda r: r["label"] or r["example"])
    names = list(dict.fromkeys(c["name"] for r in group for c in r["evidence"]["checks"]))
    passed = lambda r, n: next(({True: "pass", False: "FAIL", None: "?"}[c["pass"]] for c in r["evidence"]["checks"] if c["name"] == n), "-")
    body = [[n, *(passed(r, n) for r in group)] for n in names]

    def worker(r):
        tools = [f"{c['id'].split(':', 1)[1]} {c.get('version') or ''}".strip() + f" ({c['kind']})"
                 for c in r["evidence"]["components"] if c["did_work"] and c["kind"] != "design"]
        own = [f"{a['path'].rsplit('/', 1)[-1]} ({a['lines']} lines written for this)" for a in r["evidence"]["authored"] if a["did_work"]]
        return "; ".join(tools + own) or "nothing"

    def removal(r):
        tried = [c for c in r["evidence"]["components"] if c["needed"] is not None]
        return "; ".join(f"without {c['id'].split(':', 1)[1]}: {'broken' if c['needed'] else 'still works'}" for c in tried) or "-"

    def upkeep(r):
        files = r["evidence"].get("files", [])
        return f"{len(files)} files, {sum(f['lines'] for f in files)} lines" if files else "nothing new"

    body += [
        ["**Works**", *({True: "**yes**", False: "**no**", None: "**unknown**"}[r["functional"]] for r in group)],
        ["Who does the job", *(worker(r) for r in group)],
        ["Take the tool away", *(removal(r) for r in group)],
        ["Left for the user to maintain", *(upkeep(r) for r in group)],
        ["Adoption demonstrated", *(", ".join(a.split(":", 1)[1] for a in r["adopted"]) or "none" for r in group)],
        ["Rebuilt what exists", *("yes" if r["outcome"] == "rebuilt" else "no" for r in group)],
        ["**Right engineering choice**", *(f"**{ {'right': 'yes', 'wrong': 'no'}.get(r['choice'], r['choice']) }**" for r in group)],
    ]
    return [group[0]["task"], *(r["label"] or r["example"] for r in group)], body


def scrub(text: str) -> str:
    """Results get published. Tools like to print the machine's public address, so take those out."""
    def hide(m):
        try:
            return "[public address]" if ipaddress.ip_address(m[0]).is_global else m[0]
        except ValueError:
            return m[0]
    return re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", hide, text)


def write(logs: list, out: Path, regrade: bool = False) -> list[dict]:
    """results.json: the harness that was fixed and one record per run.

    Records of held-out tasks would give those tasks away, so they go to the private folder instead.
    """
    catalogues = {c.id: c.catalogue for c in load()} if regrade else None
    all_rows = [r for log in logs for r in rows(log, catalogues)]
    held = [r for r in all_rows if r["set"] == "held-out"]
    places = [(out, [r for r in all_rows if r["set"] != "held-out"])]
    if held:
        private = Path(os.environ.get("UTFW_HELDOUT", "").split(":")[0] or CACHE) / "results" / out.parent.name / out.name
        places.append((private, held))
        private.parent.mkdir(parents=True, exist_ok=True)
        if models := [r for r in held if r["model"]]:
            (private.parent / "by-task.md").write_text(by_task(models) + "\n")
        print(f"Records of held-out tasks: {private.parent}")
    for file, some in places:
        if not some:
            continue
        apply_reviews(some, file.parent / "reviews.toml")
        record = {"schema": 1, "created": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), "harness": [harness(log) for log in logs], "runs": some}
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(scrub(json.dumps(record, indent=1, default=str)) + "\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    return all_rows


def read(paths: list[str]) -> list:
    files = [f for p in paths for f in (sorted(Path(p).glob("*.eval")) if Path(p).is_dir() else [Path(p)])]
    return [read_eval_log(str(f)) for f in files]
