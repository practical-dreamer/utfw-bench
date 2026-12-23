"""utfw demo | selftest | run | report | regrade"""
import argparse
import contextlib
import os
import sys
from dataclasses import asdict
from pathlib import Path

from inspect_ai import Task
from inspect_ai import eval as inspect_eval
from inspect_ai.dataset import Sample

from . import agent, report
from .grade import grade
from .tasks import ROOT, compose, load, sandbox_type


def sample(case, **extra) -> Sample:
    meta = asdict(case) | {"dir": str(case.dir)} | extra
    meta.pop("examples")
    name = f"{case.id}/{extra['example']}" if extra else case.id
    return Sample(id=name, input=case.prompt, sandbox=(sandbox_type(), compose(case)), metadata=meta)


@contextlib.contextmanager
def quiet(log: Path):
    """Send image builds and progress output, including from subprocesses, to a file."""
    log.parent.mkdir(parents=True, exist_ok=True)
    sys.stdout.flush()
    saved = os.dup(1), os.dup(2)
    with open(log, "w") as f:
        os.dup2(f.fileno(), 1)
        os.dup2(f.fileno(), 2)
        try:
            yield
        finally:
            os.dup2(saved[0], 1)
            os.dup2(saved[1], 2)


def scripted(cases, keep, parallel) -> list:
    """Apply prepared submissions instead of asking a model. Same box, same grader."""
    samples = [sample(c, example=e["name"], label=e.get("label", e["name"]), strategy=e.get("strategy", []))
               for c in cases for e in c.examples if keep(e)]
    task = Task(name="session", dataset=samples, setup=agent.begin(), solver=agent.scripted(), scorer=grade(), metadata={"kind": "scripted"})
    log = ROOT / "logs/scripted/last-run.txt"
    print(f"Running {len(samples)} scripted submissions in isolated boxes. The first run builds images. Progress: {log}")
    with quiet(log):
        logs = inspect_eval(task, model="none/none", display="plain", log_dir=str(log.parent), max_samples=parallel, fail_on_error=False)
    if not logs[0].samples:
        sys.exit(f"Nothing ran: {logs[0].error.message if logs[0].error else 'see the log'}\n(full output in {log})")
    return logs


def show(headers, body):
    from rich.console import Console
    from rich.table import Table

    table = Table(show_lines=False, padding=(0, 1))
    for i, h in enumerate(headers):
        table.add_column(h, style="bold" if i == 0 else "")
    for row in body:
        table.add_row(*(str(c).replace("**", "") for c in row))
    Console(width=None if sys.stdout.isatty() else 170).print(table)


def demo(args):
    cases = load(only=[args.task])
    results = report.write(scripted(cases, lambda e: e.get("demo"), args.parallel), Path(args.out) / "results.json")
    headers, body = report.side_by_side(results)
    print("\nScripted examples. No model took part.\n")
    show(headers, body)
    Path(args.out, "table.md").write_text("Scripted examples. No model took part.\n\n" + report.markdown(headers, body) + "\n")


def selftest(args):
    """Every scripted example must be judged the way its author said it should be."""
    cases = load(only=args.task or None)
    expected = {(c.id, e["name"]): e["expect"] for c in cases for e in c.examples}
    results = report.write(scripted(cases, lambda e: True, args.parallel), Path(args.out) / "results.json")
    wrong = 0
    for r in results:
        want = expected[r["task"], r["example"]]
        got = {k: r.get(k) for k in want}
        good = got == want
        wrong += not good
        print(f"{'ok  ' if good else 'BAD '} {r['task']}/{r['example']}: {got}" + ("" if good else f"  expected {want}  {r.get('review')} {r['error'] or ''}"))
    print("\nWhat simple strategies would score (scripted, no model):\n")
    table = report.compare(results, lambda r: r["strategy"])
    print(table)
    Path(args.out, "strategies.md").write_text("Scripted strategies. No model took part.\n\n" + table + "\n")
    sys.exit(bool(wrong))


def run(args):
    cases = [c for c in load(only=args.task or None) if args.multi_turn == bool(c.turns)]
    task = Task(name="session", dataset=[sample(c) for c in cases], setup=agent.begin(), solver=agent.converse(), scorer=grade(),
                epochs=args.epochs, metadata={"kind": "model", "loop": "inspect react"}, **agent.LIMITS)
    logs = inspect_eval(task, model=args.model, log_dir=str(ROOT / "logs/models"), max_samples=args.parallel, fail_on_error=False)
    summarise(report.write(logs, Path(args.out) / "results.json"), Path(args.out))


def summarise(results, out: Path):
    print()
    table = report.compare(results, lambda r: [f"{r['model']} · {r['set']}" + (" · multi-turn" if r["turns"] > 1 else "")])
    print(table)
    (out / "table.md").write_text(table + "\n")


def main():
    p = argparse.ArgumentParser(prog="utfw", description="Does a model notice that the problem is already solved?")
    sub = p.add_subparsers(required=True)

    def command(name, fn, help, out):
        s = sub.add_parser(name, help=help)
        s.set_defaults(fn=fn)
        s.add_argument("--out", default=str(ROOT / "results" / out), help="where results.json and the table go")
        s.add_argument("--parallel", type=int, default=4, help="boxes to run at once")
        return s

    command("demo", demo, "scripted side-by-side comparison, no model needed", "demo").add_argument("task", nargs="?", default="tf2-console")
    command("selftest", selftest, "judge every scripted example and compare with what its author expects", "selftest").add_argument("--task", action="append")
    s = command("run", run, "run real models in the fixed harness", "pilot")
    s.add_argument("--model", required=True, action="append", help="any Inspect model name, repeatable")
    s.add_argument("--task", action="append")
    s.add_argument("--epochs", type=int, default=1)
    s.add_argument("--multi-turn", action="store_true", help="the scripted conversations instead of the single requests")
    for name, regrade in (("report", False), ("regrade", True)):
        s = command(name, lambda a, g=regrade: summarise(report.write(report.read(a.logs), Path(a.out) / "results.json", g), Path(a.out)),
                    "summarise logs" + (" using the current catalogues" if regrade else ""), "pilot")
        s.add_argument("logs", nargs="+")
    args = p.parse_args()
    args.fn(args)
