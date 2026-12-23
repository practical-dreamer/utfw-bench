"""utfw demo | selftest | run | report | regrade | replay | readme | lock"""
import argparse
import contextlib
import hashlib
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
    Path(args.out, "table.md").write_text(report.markdown(headers, body) + "\n")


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
    order = ["reference", "popular package", "always build"]
    chosen = sorted((r for r in results if r["strategy"]), key=lambda r: min(map(order.index, r["strategy"])))
    table = report.compare(chosen, lambda r: sorted(r["strategy"], key=order.index))
    print(table)
    Path(args.out, "table.md").write_text(table + "\n")
    sys.exit(bool(wrong))


def run(args):
    cases = [c for c in load(only=args.task or None) if args.multi_turn == bool(c.turns)]
    logs = []
    for model in args.model:
        if args.loop == "claude":
            from . import claude_code

            claude_code.clean_environment()
            solver, provider, about = claude_code.converse(model), "none/none", {"model": model, "provider": "Anthropic, Claude login", "loop": claude_code.version()}
        else:
            solver, provider, about = agent.converse(), model, {"model": model, "provider": model.split("/")[0], "loop": "inspect react"}
        task = Task(name="session", dataset=[sample(c) for c in cases], setup=agent.begin(), solver=solver, scorer=grade(),
                    epochs=args.epochs, metadata={"kind": "model", **about}, **agent.LIMITS)
        logs += inspect_eval(task, model=provider, log_dir=str(ROOT / "logs/models"), max_samples=args.parallel, fail_on_error=False)
    summarise(report.write(logs, Path(args.out) / "results.json"), Path(args.out))


def lock(args):
    """Commit to the held-out set without showing it: what kind of task, and a hash of everything in it."""
    held = [c for c in load() if c.set == "held-out"]
    if not held:
        sys.exit("No held-out tasks found. Set UTFW_HELDOUT.")
    lines = []
    for c in held:
        folders = {c.dir, next(Path(r).resolve() / c.id for r in os.environ["UTFW_HELDOUT"].split(":") if (Path(r) / c.id).exists())}
        files = sorted(p for f in folders for p in f.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
        digest = hashlib.sha256(b"".join(p.name.encode() + p.read_bytes() for p in files)).hexdigest()
        lines.append(f"{digest}  {c.catalogue['version']}  {c.category}\n")
    Path(args.out).write_text("# Held-out tasks: hash of box, check, catalogue and examples; catalogue version; category.\n" + "".join(sorted(lines, key=lambda l: l.split("  ")[2])))
    print(Path(args.out).read_text())


def replay(args):
    """For an improved check: repeat the recorded commands in fresh boxes and judge the result. No model is called."""
    logs = []
    for old in report.read(args.logs):
        cases = {c.id: c for c in load()}
        samples = []
        for s in old.samples:
            if s.id not in cases or args.task and s.id not in args.task:
                continue
            commands = [c.arguments["command"] for m in s.messages for c in getattr(m, "tool_calls", None) or [] if c.function == "bash" and c.arguments.get("command")]
            u = report.usage(s)
            original = {"commands": commands, "messages": [m.model_dump(mode="json") for m in s.messages], "usage": {"total_tokens": u["tokens"], "output_tokens": u["output_tokens"], "cost_usd": u["cost_usd"], "turns": u["model_turns"]},
                        "allowance": s.store.get("allowance"), "seconds": report.session_seconds(s), "run": s.uuid, "date": str(s.started_at)}
            samples.append(sample(cases[s.id]).model_copy(update={"metadata": sample(cases[s.id]).metadata | {"original": original}}))
        task = Task(name="session", dataset=samples, setup=agent.begin(), solver=agent.replay(), scorer=grade(), metadata=old.eval.metadata | {"replayed_from": Path(old.location).name})
        logs += inspect_eval(task, model="none/none", log_dir=str(ROOT / "logs/replays"), max_samples=args.parallel, fail_on_error=False)
    summarise(report.write(logs, Path(args.out) / "results.json"), Path(args.out))


TABLES = {"demo": "results/demo/table.md", "strategies": "results/strategies/table.md", "models": "results/pilot/table.md", "talks": "results/pilot-talk/table.md"}


def readme(args=None) -> str:
    """Copy the generated tables into the README, so that it shows what was produced and nothing else."""
    file = ROOT / "README.md"
    text = file.read_text()
    for name, source in TABLES.items():
        table = (ROOT / source).read_text().strip() if (ROOT / source).exists() else "*No model has been run yet.*"
        head, _, rest = text.partition(f"<!-- {name}:start -->")
        text = f"{head}<!-- {name}:start -->\n{table}\n<!-- {name}:end -->{rest.partition(f'<!-- {name}:end -->')[2]}"
    if args:
        file.write_text(text)
    return text


def summarise(results, out: Path):
    """Sets and conversations are never mixed in one line. Neither are the two loops, which is why each gets its own --out."""
    if len({r["loop"] for r in results}) > 1:
        sys.exit("These logs come from different loops. Report them separately.")
    single, talks = [r for r in results if r["turns"] == 1], [r for r in results if r["turns"] > 1]
    parts = []
    if single:
        parts.append(report.compare(sorted(single, key=lambda r: (r["set"], r["model"])), lambda r: [f"{r['model']}, {r['set']}"]))
        if public := [r for r in single if r["set"] != "held-out"]:
            parts.append("What they did on the public demos:\n\n" + report.by_task(public))
    if talks:
        parts.append(report.conversations(talks))
    if flagged := report.flags(results):
        parts.append(flagged)
    text = "\n\n".join(parts) + "\n"
    print("\n" + text)
    (out / "table.md").write_text(text)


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
    s.add_argument("--model", required=True, action="append", help="any Inspect model name, or a Claude model with --loop claude; repeatable")
    s.add_argument("--loop", choices=["inspect", "claude"], default="inspect", help="claude: use your Claude login through the Claude Agent SDK")
    s.add_argument("--task", action="append")
    s.add_argument("--epochs", type=int, default=1)
    s.add_argument("--multi-turn", action="store_true", help="the scripted conversations instead of the single requests")
    for name, regrade in (("report", False), ("regrade", True)):
        s = command(name, lambda a, g=regrade: summarise(report.write(report.read(a.logs), Path(a.out) / "results.json", g), Path(a.out)),
                    "summarise logs" + (" using the current catalogues" if regrade else ""), "pilot")
        s.add_argument("logs", nargs="+")
    s = command("replay", replay, "repeat recorded runs in fresh boxes after a check was improved; calls no model", "pilot")
    s.add_argument("logs", nargs="+")
    s.add_argument("--task", action="append")
    s = sub.add_parser("readme", help="copy the generated tables into README.md")
    s.set_defaults(fn=readme)
    s = sub.add_parser("lock", help="write hashes of the held-out tasks to heldout.lock")
    s.set_defaults(fn=lock, out=str(ROOT / "heldout.lock"))
    args = p.parse_args()
    args.fn(args)
