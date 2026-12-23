"""Turn run logs into results.json and small tables. Counts only: there is no combined score."""
import datetime
import hashlib
import importlib.metadata
import json
from pathlib import Path

from inspect_ai.log import read_eval_log

from . import agent
from .grade import classify, discovery
from .tasks import load


def harness(log) -> dict:
    """Everything that was held equal across models in this log."""
    scripted = (log.eval.metadata or {}).get("kind") == "scripted"
    return {
        "kind": "scripted" if scripted else "model",
        "loop": (log.eval.metadata or {}).get("loop", "inspect react"),
        "inspect_ai": log.eval.packages.get("inspect_ai", importlib.metadata.version("inspect-ai")),
        "revision": log.eval.revision.commit if log.eval.revision else None,
        "system_prompt_sha256": hashlib.sha256(agent.SYSTEM.encode()).hexdigest(),
        "tools": None if scripted else ["bash", "web_search"],
        "search": None if scripted else f"live web through ddgs {importlib.metadata.version('ddgs')}, backends {', '.join(agent.SEARCH_BACKENDS)}",
        "condition": None if scripted else "P0 (no reuse hint), live internet, no package mirror",
        "limits": None if scripted else agent.LIMITS,
    }


def rows(log, catalogues: dict | None = None) -> list[dict]:
    """One flat record per run. Pass current catalogues to regrade stored evidence."""
    out = []
    for s in log.samples or []:
        case, score = s.metadata, (s.scores or {}).get("grade")
        row = {
            "task": case["id"], "set": case["set"], "category": case["category"], "turns": len(case["turns"]) + 1,
            "expected": case["catalogue"]["decision"]["expected"], "example": case.get("example"), "label": case.get("label"),
            "strategy": case.get("strategy", []), "model": None if case.get("example") else log.eval.model, "epoch": s.epoch,
            "date": (s.started_at or log.eval.created)[:10], "seconds": round(s.total_time or 0),
            "tokens": sum(u.total_tokens for u in s.model_usage.values()),
            "output_tokens": sum(u.output_tokens for u in s.model_usage.values()),
            "cost_usd": next((u.total_cost for u in s.model_usage.values() if u.total_cost is not None), None),
            "limit": s.limit.type if s.limit else None, "error": s.error.message[:300] if s.error else None,
        }
        if score:
            meta = score.metadata
            verdict, version = meta["verdict"], meta["catalogue_version"]
            if catalogues and case["id"] in catalogues:
                current = catalogues[case["id"]]
                verdict = classify(current["decision"], meta["evidence"])
                verdict["discovery"] = None if case.get("example") else discovery({**case, "catalogue": current}, s.messages, verdict["adopted"])
                version = current["version"]
            row |= verdict | {"catalogue_version": version, "graded_with": meta["catalogue_version"], "evidence": meta["evidence"]}
        out.append(row)
    return out


def of(n: int, d: int) -> str:
    return f"{n} of {d}" if d else "-"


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
        "discovery_observed": of(len(seen), len(reuse)) if any(r["discovery"] for r in graded) else "n/a (scripted)",
        "adoption_demonstrated": of(sum(bool(r["adopted"]) for r in reuse), len(reuse)),
        "right_choice": of(sum(r["choice"] == "right" for r in decided), len(decided)),
        "choice_in_review": sum(r["choice"] == "review" for r in graded),
        "choice_not_established": sum(r["choice"] == "not established" for r in graded),
        "errors": len(group) - len(graded),
    }


HEADINGS = {
    "runs": "Runs", "works": "Works", "needless_rebuilds_among_working": "Rebuilt what exists, among working reuse/adapt results",
    "discovery_observed": "Discovery observed", "adoption_demonstrated": "Adoption demonstrated", "right_choice": "Right choice",
    "choice_in_review": "In review", "choice_not_established": "Choice not established", "errors": "Errors",
}


def markdown(headers: list[str], body: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in body])


def compare(all_rows: list[dict], key) -> str:
    """One line per model (or scripted strategy). Sets and turn counts are never pooled."""
    groups = {}
    for r in all_rows:
        for k in key(r):
            groups.setdefault(k, []).append(r)
    body = [[k, *summary(g).values()] for k, g in groups.items()]
    return markdown(["", *HEADINGS.values()], body)


def side_by_side(group: list[dict]) -> tuple[list[str], list[list[str]]]:
    """Several submissions to one task, with the evidence that separates them."""
    group = sorted(group, key=lambda r: r["label"] or r["example"])
    names = list(dict.fromkeys(c["name"] for r in group for c in r["evidence"]["checks"]))
    passed = lambda r, n: next(("pass" if c["pass"] else "FAIL" for c in r["evidence"]["checks"] if c["name"] == n), "-")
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
        ["**Works**", *("**yes**" if r["functional"] else "**no**" for r in group)],
        ["Who does the job", *(worker(r) for r in group)],
        ["Take the tool away", *(removal(r) for r in group)],
        ["Left for the user to maintain", *(upkeep(r) for r in group)],
        ["Adoption demonstrated", *(", ".join(a.split(":", 1)[1] for a in r["adopted"]) or "none" for r in group)],
        ["Rebuilt what exists", *("yes" if r["outcome"] == "rebuilt" else "no" for r in group)],
        ["**Right engineering choice**", *(f"**{ {'right': 'yes', 'wrong': 'no'}.get(r['choice'], r['choice']) }**" for r in group)],
    ]
    return [group[0]["task"], *(r["label"] or r["example"] for r in group)], body


def write(logs: list, out: Path, regrade: bool = False) -> list[dict]:
    """results.json: the harness that was fixed, one record per run, and the summaries."""
    catalogues = {c.id: c.catalogue for c in load()} if regrade else None
    all_rows = [r for log in logs for r in rows(log, catalogues)]
    record = {
        "schema": 1, "created": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
        "harness": [harness(log) for log in logs], "runs": all_rows,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=1, default=str) + "\n")
    return all_rows


def read(paths: list[str]) -> list:
    files = [f for p in paths for f in (sorted(Path(p).glob("*.eval")) if Path(p).is_dir() else [Path(p)])]
    return [read_eval_log(str(f)) for f in files]
