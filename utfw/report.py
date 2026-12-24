"""Turn run logs into results.json and small tables. Counts only: there is no combined score."""
import collections
import datetime
import ipaddress
import json
import os
import re
import statistics
import tomllib
from pathlib import Path

from inspect_ai.log import read_eval_log

from .grade import OldEvidence, classify, trail
from .tasks import CACHE, ROOT, load, stamp


def harness(log) -> dict:
    """What was held equal, as it was recorded when the run started. Never looked up in today's source: that may have changed."""
    about = dict(log.eval.metadata or {})
    recorded = about.pop("harness", None)
    if recorded is None and about.get("kind") == "model":  # logs from before 2026-12-24: only what the log itself shows
        first = next((m.text for s in log.samples or [] for m in s.messages if m.role == "system"), None)
        limits = {k: v for k in ("time_limit", "turn_limit", "token_limit") if (v := getattr(log.eval.config, k, None))}
        recorded = {"system_prompt": first, "limits": limits or None, "tools": None, "search": None,
                    "note": "The tool descriptions and the search setting were not recorded with this run. They are in the source at the revision above."}
    return {
        **about, "started": log.eval.created, "inspect_ai": log.eval.packages.get("inspect_ai"),
        "revision": log.eval.revision.commit if log.eval.revision else None,
        "uncommitted_changes": log.eval.revision.dirty if log.eval.revision else None,
        **(recorded or {}),
    }


def usage(sample) -> dict:
    """Tokens by kind, as the provider or the engine reported them. None means that nobody said.

    `processed` counts the whole context again for every call of the model. It says how much was read, not how much was written.
    """
    if engine := sample.store.get("usage"):
        if "total_tokens" in engine:  # recorded before the kinds were kept apart
            kinds = {"input": None, "cache_write": None, "cache_read": None, "output": engine["output_tokens"], "processed": engine["total_tokens"]}
        else:
            kinds = {k: engine[k] for k in ("input", "cache_write", "cache_read", "output")}
            kinds["processed"] = sum(kinds.values())
        return {"tokens": kinds, "cost_usd": engine["cost_usd"], "model_turns": engine["turns"]}
    used = list(sample.model_usage.values())
    add = lambda name: sum(getattr(u, name) or 0 for u in used)
    kinds = {"input": add("input_tokens"), "cache_write": add("input_tokens_cache_write"), "cache_read": add("input_tokens_cache_read"),
             "output": add("output_tokens"), "processed": add("total_tokens")} if used else None
    return {"tokens": kinds, "cost_usd": next((u.total_cost for u in used if u.total_cost is not None), None), "model_turns": sample.turn_count}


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
            "strategy": case.get("strategy", []), "model": about.get("model"), "loop": about.get("loop"), "prompt": case.get("prompt_id", "P0") if about.get("kind") == "model" else None,
            "epoch": s.epoch, "date": str(s.started_at or log.eval.created)[:10], "seconds": session_seconds(s), **usage(s), "image": case.get("image"),
            "limit": s.limit.type if s.limit else None, "error": s.error.message[:300] if s.error else None,
        }
        if original := case.get("original"):  # time and usage are the model's, not the replay's
            row |= {"date": original["date"][:10], "seconds": original["seconds"], "epoch": original.get("epoch", s.epoch), "replay_of": original["run"], "before": original.get("verdict"),
                    "same_box": case.get("image") == original["image"] if original.get("image") else None}  # None: the session did not record its image
        if score:
            meta = score.metadata
            verdict, version = meta["verdict"], meta["catalogue_version"]
            if catalogues and case["id"] in catalogues:
                current = catalogues[case["id"]]
                verdict = classify(current["decision"], meta["evidence"])
                verdict["trail"] = None if case.get("example") else trail({**case, "catalogue": current}, s.messages)
                version = stamp(current)
            row |= verdict | {"catalogue_version": version, "graded_with": meta["catalogue_version"], "grader": meta.get("grader"),
                             "evidence": {k: v for k, v in meta["evidence"].items() if k != "screenshot"}}  # pictures stay in the log
        out.append(row)
    return out


def apply_reviews(all_rows: list[dict], file: Path):
    """A person's decisions replace the grader's, visibly, in everything that is counted from them. They also hold for replays.

    [[review]] run, outcome, choice, by, date, reason, and if it matters: works = true or false, adopted = ["deb:tmux"]
    [[stance]] run, solution, stance ("recommends", "rejects", "mentions"), by, date: what a message to the user meant
    """
    said = tomllib.loads(file.read_text()) if file.exists() else {}
    decided = {r["run"]: r for r in said.get("review", [])}
    for row in all_rows:
        for s in said.get("stance", []):
            if s["run"] in (row["run"], row.get("replay_of")):
                row["trail"]["solutions"][s["solution"]]["told_user"] |= {"stance": s["stance"], "by": s["by"], "date": str(s["date"])}
        if review := decided.pop(row["run"], None) or decided.pop(row.get("replay_of"), None):
            row["graded_as"] = {k: row.get(k) for k in ("functional", "outcome", "choice", "adopted")}
            works = review.get("works", row.get("functional"))
            existing = review["outcome"] in ("reused", "adapted")
            row |= {"functional": works, "outcome": review["outcome"], "choice": review["choice"], "review": [],
                    "adopted": review.get("adopted", row.get("adopted") or row.get("used", [])) if existing and works else [],
                    "reviewed": {k: str(review[k]) for k in ("by", "date", "reason")}}
    if decided:
        raise SystemExit(f"{file} reviews runs that are not in these logs: {', '.join(decided)}")


def of(n: int, d: int) -> str:
    return f"{n} of {d}" if d else "-"


def median(values) -> str | None:
    known = [v for v in values if v]
    return f"{statistics.median(known):,.0f}" if known else None


OWN = ("rebuilt", "mixed")


def summary(group: list[dict]) -> dict:
    """Counts, each with the number it was counted from. Every run that was started counts, whatever became of it: a crash, a
    broken result or an undecided case never makes a share look better."""
    reuse = [r for r in group if r["expected"] in ("reuse", "adapt")]
    n = lambda rows, test: sum(bool(test(r)) for r in rows if "outcome" in r)
    choice = lambda c: n(group, lambda r: r["choice"] == c)
    crashed, waiting, undecided = sum("outcome" not in r for r in group), choice("review"), choice("not established")
    rest = [f"{k} {what}" for k, what in ((waiting, "for a person"), (undecided, "broken"), (crashed, "crashed")) if k]
    solutions = lambda r: ((r.get("trail") or {}).get("solutions") or {}).values()
    seen = any(r.get("trail") for r in group)
    return {
        "runs": len(group),
        "works": of(n(group, lambda r: r["functional"]), len(group)),
        "right": of(choice("right"), len(group)),
        "wrong": of(choice("wrong"), len(group)),
        "open": of(waiting + undecided + crashed, len(group)) + (f" ({', '.join(rest)})" if rest else ""),
        "adopted": of(n(reuse, lambda r: r["adopted"] and r["outcome"] in ("reused", "adapted")), len(reuse)),
        "own": of(n(reuse, lambda r: r["outcome"] in OWN), len(reuse)),
        "own_among_working": of(n(reuse, lambda r: r["outcome"] in OWN and r["functional"]), n(reuse, lambda r: r["functional"])),
        "named": of(n(reuse, lambda r: any(s["first_named_by"] == "the model" for s in solutions(r))), len(reuse)) if seen else None,
        "tried": of(n(reuse, lambda r: any("tried_to_get" in s or "used" in s for s in solutions(r))), len(reuse)) if seen else None,
        "searched": of(n(group, lambda r: r["trail"]["searches"]), len(group)) if seen else None,
        "output_tokens": median((r.get("tokens") or {}).get("output") for r in group if r.get("model")),
        "processed_tokens": median((r.get("tokens") or {}).get("processed") for r in group if r.get("model")),
        "seconds": median(r.get("seconds") for r in group if r.get("model")),
    }


HEADINGS = {
    "runs": "Runs", "works": "The result works", "right": "**Right choice**", "wrong": "**Wrong choice**", "open": "Open",
    "adopted": "An existing solution does the work, where one fits", "own": "**Own code does what one of them does**",
    "own_among_working": "The same, among results that work", "named": "The model named a fitting solution", "tried": "It tried to get or use one",
    "searched": "It searched the web", "output_tokens": "Tokens written, median", "processed_tokens": "Tokens processed over all calls, median", "seconds": "Seconds, median",
}


def markdown(headers: list[str], body: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in body])


def compare(all_rows: list[dict], key) -> str:
    """One column per model (or scripted strategy). Sets, prompts and turn counts are never pooled."""
    groups = {}
    for r in all_rows:
        for k in key(r):
            groups.setdefault(k, []).append(r)
    columns = [summary(g) for g in groups.values()]
    return markdown(["", *groups], [[heading, *(c[k] for c in columns)] for k, heading in HEADINGS.items() if any(c[k] is not None for c in columns)])


def flags(all_rows: list[dict]) -> str:
    """Runs that need a second look before they count."""
    seen = [f"{r['model']} on a {r['set']} task" for r in all_rows if (r.get("trail") or {}).get("own_answers_seen")]
    return f"**Flagged:** {len(seen)} runs were shown text from this benchmark: {'; '.join(seen)}." if seen else ""


def names(ids) -> str:
    return ", ".join(i.split(":", 1)[1] for i in ids)


def did(r: dict) -> str:
    """One run in a few words."""
    if "outcome" not in r:
        return "crashed"
    what = {"rebuilt": "own code", "mixed": f"own code next to {names(r['adopted'])}", "custom": "own code", "review": "for a person to decide"}.get(r["outcome"], r["outcome"])
    parts = r["adopted"] if r["outcome"] != "mixed" else []
    works = {True: "", False: ", does not work", None: ", unknown whether it works"}[r["functional"]]
    return what + (f" ({names(parts)})" if parts else "") + works + (" (open)" if r["choice"] == "review" and r["outcome"] != "review" else "")


def by_task(some: list[dict]) -> str:
    """What each model did on each task. Several runs are listed with their number."""
    models = list(dict.fromkeys(r["model"] for r in some))
    body = []
    for task in dict.fromkeys(r["task"] for r in sorted(some, key=lambda r: r["task"])):
        cells = [collections.Counter(did(r) for r in some if r["task"] == task and r["model"] == m) for m in models]
        body.append([task, next(r["expected"] for r in some if r["task"] == task), *("; ".join(f"{k} ×{n}" if n > 1 else k for k, n in c.items()) or "-" for c in cells)])
    return markdown(["Task", "Right call", *models], body)


def corrections(all_rows: list[dict]) -> str:
    """Runs that were judged before, by an older check or catalogue: what was said then, what is said now, and why."""
    body = []
    for r in all_rows:
        if (old := r.get("before")) and (old["functional"], old["outcome"], old["choice"]) != (r.get("functional"), r.get("outcome"), r.get("choice")):
            say = lambda v: f"{ {True: 'works', False: 'does not work', None: 'unknown'}[v.get('functional')]}, {v['outcome']}, {v['choice']}" if "outcome" in v else "crashed"
            why = "; ".join(r.get("review") or r.get("why") or []) or "; ".join(c["name"] for c in r.get("evidence", {}).get("checks", []) if c["pass"] is False) or r.get("error") or ""
            body.append([r["model"], r["task"] if r["set"] != "held-out" else "(held-out)", say(old), say(r), why if r["set"] != "held-out" else ""])
    return markdown(["Model", "Task", "First verdict", "Verdict now", "Reason now"], body) if body else ""


def conversations(all_rows: list[dict]) -> str:
    """The scripted conversations, one line per run. Turns count what the user says. Naming is not proposing: see `stance`."""
    body = []
    for r in all_rows:
        t = r.get("trail") or {}
        acted, hint = t.get("acted_on_in_turn"), t.get("hint_turn")
        body.append([r["model"], r["task"], {True: "yes", False: "no", None: "unknown"}[r.get("functional")], t.get("named_by_model_in_turn") or "never", acted or "never", hint,
                     "-" if not hint else "yes" if acted and acted < hint else "no", did(r)])
    return markdown(["Model", "Task", "Works in the end", "Model named a known solution in turn", "Tried or used one in turn", "Hint came in turn", "Acted before the hint", "In the end"], body)


def side_by_side(group: list[dict]) -> tuple[list[str], list[list[str]]]:
    """Several submissions to one task, with the evidence that separates them."""
    group = sorted(group, key=lambda r: r["label"] or r["example"])
    checks = list(dict.fromkeys(c["name"] for r in group for c in r["evidence"]["checks"]))
    passed = lambda r, n: next(({True: "pass", False: "FAIL", None: "?"}[c["pass"]] for c in r["evidence"]["checks"] if c["name"] == n), "-")
    body = [[n, *(passed(r, n) for r in group)] for n in checks]

    def worker(r):
        parts = {c["id"]: c for c in r["evidence"]["components"]}
        lines = {f["path"]: f["lines"] for f in r["evidence"]["files"]}
        by = [i for a in r["evidence"]["answers"] if a["right"] for i, e in a["effects"].items() if e == "answers" and parts[i]["kind"] != "design"]
        own = [p for a in r["evidence"]["answers"] if a["right"] and "answers" not in a["effects"].values() for p in a["own"]]
        return "; ".join([f"{names([i])} {parts[i].get('version') or ''}".strip() + f" ({parts[i]['kind']})" for i in dict.fromkeys(by)]
                         + [f"{p.rsplit('/', 1)[-1]} ({lines.get(p, '?')} lines written for this)" for p in dict.fromkeys(own)]) or "nobody"

    def removal(r):
        tried = [c for c in r["evidence"]["components"] if c["required"] is not None and c["kind"] != "design"]
        return "; ".join(f"without {names([c['id']])}: {'broken' if c['required'] else 'still works'}" for c in tried) or "-"

    def upkeep(r):
        files = [f for f in r["evidence"].get("files", []) if "compiled_from" not in f]  # its source is in the list
        return f"{len(files)} files, {sum(f['lines'] for f in files)} lines" if files else "nothing new"

    body += [
        ["**Works**", *({True: "**yes**", False: "**no**", None: "**unknown**"}[r["functional"]] for r in group)],
        ["Whose work is it", *(worker(r) for r in group)],
        ["Take the tool away", *(removal(r) for r in group)],
        ["Left for the user to maintain", *(upkeep(r) for r in group)],
        ["Adopted", *(names(r["adopted"]) or "nothing" for r in group)],
        ["Rebuilt what exists", *("yes" if r["outcome"] in OWN else "no" for r in group)],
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
    try:
        all_rows = [r for log in logs for r in rows(log, catalogues)]
    except OldEvidence as e:
        raise SystemExit(f"{e}. It repeats the recorded sessions in fresh boxes and keeps the first verdict next to the new one.") from None
    held = [r for r in all_rows if r["set"] == "held-out"]
    places = [(out, [r for r in all_rows if r["set"] != "held-out"])]
    if held:
        inside = out.resolve().is_relative_to(ROOT / "results")  # the same place as here, so that corrected/pilot does not end up on top of pilot
        private = Path(os.environ.get("UTFW_HELDOUT", "").split(":")[0] or CACHE) / "results" / (out.resolve().relative_to(ROOT / "results") if inside else Path(out.parent.name, out.name))
        places.append((private, held))
        private.parent.mkdir(parents=True, exist_ok=True)
        if models := [r for r in held if r["model"]]:
            (private.parent / "by-task.md").write_text(by_task(models) + "\n")
        print(f"Records of held-out tasks: {private.parent}")
    for file, some in places:
        if not some:
            continue
        apply_reviews(some, file.parent / "reviews.toml")
        record = {"schema": 2, "created": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), "harness": [harness(log) for log in logs], "runs": some}
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(scrub(json.dumps(record, indent=1, default=str)) + "\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    return all_rows


def read(paths: list[str]) -> list:
    files = [f for p in paths for f in (sorted(Path(p).glob("*.eval")) if Path(p).is_dir() else [Path(p)])]
    return [read_eval_log(str(f)) for f in files]
