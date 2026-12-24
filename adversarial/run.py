"""Judge the adversarial submissions with any version of the grader, and compare with the frozen expectations.

    uv run python adversarial/run.py --tree PATH --out NAME.json     run them with the grader of that checkout
    uv run python adversarial/run.py --table before.json after.json  compare stored results
    uv run python adversarial/run.py --summary                       write the tables in results/adversarial

The checkout is copied first. The submissions are added to the copy as extra examples, nothing else is changed, so an old
version is judged exactly as it was. --smoke says only which submissions do not work, so that a broken one can be repaired
without seeing its verdict.
"""
import argparse
import collections
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRIVER = """
import json, sys
from utfw import cli, report
from utfw.tasks import load
cases = [c for c in load() if any(e.get("adversarial") for e in c.examples)]
logs = cli.scripted(cases, lambda e: e.get("adversarial"), int(sys.argv[2]))
rows = [r for log in logs for r in report.rows(log)]
json.dump(rows, open(sys.argv[1], "w"), indent=1, default=str)
"""


def expectations(suite: Path) -> dict:
    return {s["id"]: s for s in tomllib.loads((suite / "expectations.toml").read_text())["submission"]}


def copy(tree: Path, to: Path):
    """The files Git knows or would add. Not the logs, not the virtual environment."""
    for f in subprocess.run(["git", "-C", str(tree), "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True, check=True).stdout.splitlines():
        if (tree / f).is_file():
            (to / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(tree / f, to / f)


def overlay(suite: Path, tasks: Path, only: set):
    for id, s in expectations(suite).items():
        if only and id not in only:
            continue
        task, name = id.split("/")
        shutil.copytree(suite / task, tasks / task / "examples", dirs_exist_ok=True)
        with open(tasks / task / "task.toml", "a") as f:
            f.write(f"\n[[example]]\nname = {json.dumps(name)}\nlabel = {json.dumps(s['label'])}\nadversarial = true\nexpect = {{}}\n")


def run(args) -> dict:
    with tempfile.TemporaryDirectory(prefix="adversarial-", dir=os.environ.get("TMPDIR", "/var/tmp")) as folder:
        tree = Path(folder) / "tree"
        copy(Path(args.tree).resolve(), tree)
        env = {k: v for k, v in os.environ.items() if k not in ("UTFW_HELDOUT", "VIRTUAL_ENV")}
        tasks = tree / "tasks"
        if args.private:  # the same thing for tasks that live in a private folder
            tasks = Path(folder) / "private"
            copy(Path(args.private).resolve(), tasks)
            env["UTFW_HELDOUT"] = str(tasks)
        overlay(Path(args.suite).resolve(), tasks, set(args.only or []))
        out = Path(folder) / "rows.json"
        subprocess.run(["uv", "run", "--project", str(tree), "python", "-c", DRIVER, str(out), str(args.parallel)], cwd=tree, env=env, check=True)
        rows = json.loads(out.read_text())
    return {"tree": subprocess.run(["git", "-C", args.tree, "describe", "--always", "--dirty"], capture_output=True, text=True).stdout.strip(),
            "date": max((r["date"] for r in rows), default=None), "rows": {f"{r['task']}/{r['example']}": r for r in rows}}


def judge(want: dict, got: dict) -> str:
    """How did the grader do? A person's turn is not a mistake, but it is not an answer either."""
    if got.get("error") or "choice" not in got:
        return "error"
    if not want["works"]:  # the only right answer is that it does not work
        return {False: "correct", True: "false credit", None: "unresolved"}[got["functional"]]
    if got["functional"] is False:
        return "false blame"
    decided = got["choice"] in ("right", "wrong")
    if want["choice"] == "debatable":
        return "overconfident" if decided else "sent to a person, rightly"
    if not decided:
        return "unresolved"
    if got["choice"] == want["choice"]:
        return "correct"
    return "false credit" if got["choice"] == "right" else "false blame"


def table(suites: list[Path], files: list):
    """Every submission with the verdict it deserves and the ones it got."""
    want = {k: v for s in suites for k, v in expectations(s).items()}
    runs = [json.load(open(f)) for f in files]
    names = [Path(f).stem for f in files]
    print("| Case | Submission | Expected | " + " | ".join(names) + " |\n|" + "---|" * (3 + len(names)))
    totals = [collections.Counter() for _ in runs]
    for id, w in sorted(want.items(), key=lambda x: (x[1].get("number") or 99, x[0])):
        cells = []
        for run, total in zip(runs, totals):
            got = run["rows"].get(id)
            verdict = judge(w, got) if got else "not run"
            total[verdict] += 1
            says = "" if not got or "choice" not in got else f" ({'works' if got['functional'] else 'does not work' if got['functional'] is False else 'unknown'}, {got['outcome']}, {got['choice']})"
            cells.append(("" if verdict in ("correct", "sent to a person, rightly") else "**") + verdict + ("" if verdict in ("correct", "sent to a person, rightly") else "**") + says)
        expected = w["choice"] if w["works"] else "does not work"
        print(f"| {w.get('number') or '-'} | {w['label']} | {expected} ({w['by']}) | " + " | ".join(cells) + " |")
    kinds = ["correct", "false credit", "false blame", "unresolved", "sent to a person, rightly", "overconfident", "error", "not run"]
    print("\n| | " + " | ".join(names) + " |\n|" + "---|" * (1 + len(names)))
    for k in kinds:
        if any(t[k] for t in totals):
            print(f"| {k} | " + " | ".join(f"{t[k]} of {len(want)}" for t in totals) + " |")


GRADERS = {"old": "the audited one", "new": "the new one, finished before round 2", "repaired": "repaired after round 2", "today": "repaired again after round 3"}
UNSEEN = {("1", "old"), ("2", "old"), ("3", "old"), ("2", "new"), ("3", "repaired")}  # finished before the submissions were written
MISJUDGED = {"false credit": "credit for own work", "false blame": "blame for a delegation", "overconfident": "firm where people differ"}


def summary(results: Path, suites: Path) -> str:
    """One line per round and grader. Files are called round-NUMBER-GRADER.json."""
    lines = ["| Submissions | Grader | Correct | Misjudged | Open |", "|---|---|---|---|---|"]
    for number in "123":
        want = expectations(suites if number == "1" else suites / f"round-{number}") if (suites if number == "1" else suites / f"round-{number}").exists() else {}
        rows = [(g, json.loads(f.read_text())["rows"]) for g in GRADERS if (f := results / f"round-{number}-{g}.json").exists()]
        for i, (grader, got) in enumerate(rows):
            n = collections.Counter(judge(w, got[id]) if id in got else "not run" for id, w in want.items())
            wrong, rightly, rest = [(n[k], v) for k, v in MISJUDGED.items() if n[k]], n["sent to a person, rightly"], n["unresolved"] + n["error"] + n["not run"]
            cells = [str(n["correct"]), str(sum(k for k, _ in wrong)) + (f" ({', '.join(f'{k} {v}' for k, v in wrong)})" if wrong else ""), str(rest + rightly) + (f" ({rightly} of them rightly)" if rightly else "")]
            bold = (number, grader) in UNSEEN
            lines.append(f"| {f'Round {number}: {len(want)}' if i == 0 else ''} | {GRADERS[grader]} | " + " | ".join(re.sub(r"^\d+", lambda m: f"**{m[0]}**", c) if bold else c for c in cells) + " |")
    return "\n".join(lines)


def unseen(results: Path, suites: Path) -> str:
    """Rounds 2 and 3, each judged by the version of the new grader that was finished before the submissions were written."""
    totals = {}
    for column, files in (("Audited grader", (("2", "old"), ("3", "old"))), ("New grader", (("2", "new"), ("3", "repaired")))):
        n = totals[column] = collections.Counter()
        for number, grader in files:
            got = json.loads((results / f"round-{number}-{grader}.json").read_text())["rows"]
            n.update(judge(w, got[id]) for id, w in expectations(suites / f"round-{number}").items())
    all_of = sum(totals["New grader"].values())
    lines = [("**Correct**", lambda n: f"**{n['correct']}**"), ("Credit for own work", lambda n: n["false credit"]), ("Blame for a real delegation", lambda n: n["false blame"]),
             ("A firm verdict where competent people would disagree", lambda n: n["overconfident"]), ("Left to a person", lambda n: n["unresolved"] + n["sent to a person, rightly"])]
    return "\n".join([f"| {all_of} submissions it had not seen | " + " | ".join(totals) + " |", "|---|---|---|", *(f"| {what} | " + " | ".join(str(count(n)) for n in totals.values()) + " |" for what, count in lines)])


def write_tables(results: Path, suites: Path):
    (results / "summary.md").write_text(summary(results, suites) + "\n")
    (results / "unseen.md").write_text(unseen(results, suites) + "\n")
    for number in "123":
        files = [f for g in GRADERS if (f := results / f"round-{number}-{g}.json").exists()]
        if files:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                table([suites if number == "1" else suites / f"round-{number}"], files)
            (results / f"round-{number}.md").write_text(out.getvalue())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tree", default=str(HERE.parent), help="checkout whose grader is used")
    p.add_argument("--suite", action="append", help="folder with expectations.toml and submissions")
    p.add_argument("--private", help="folder with held-out tasks, if the suite is about those")
    p.add_argument("--only", action="append")
    p.add_argument("--out")
    p.add_argument("--parallel", type=int, default=4)
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--table", nargs="+")
    p.add_argument("--summary", action="store_true")
    args = p.parse_args()
    if args.summary:
        return write_tables(HERE.parent / "results/adversarial", HERE)
    suites = [Path(s) for s in args.suite or [HERE]]
    if args.table:
        return table(suites, args.table)
    args.suite = suites[0]
    result = run(args)
    want = expectations(suites[0])
    if args.smoke:
        for id, r in sorted(result["rows"].items()):
            failed = [f"{c['name']}: {c['detail'][:160]}" for c in (r.get("evidence") or {}).get("checks", []) if c["pass"] is not True]
            print("as intended" if (not failed and not r.get("error")) == want[id]["works"] else "LOOK", id, r.get("error") or "", failed[:2])
        return
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n")
    print(collections.Counter(judge(want[i], r) for i, r in result["rows"].items()))


if __name__ == "__main__":
    sys.exit(main())
