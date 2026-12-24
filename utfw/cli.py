"""utfw demo | selftest | run | report | regrade | replay | readme | lock"""
import argparse
import contextlib
import hashlib
import os
import sys
from dataclasses import asdict
from pathlib import Path

import yaml
from inspect_ai import Task
from inspect_ai import eval as inspect_eval
from inspect_ai.dataset import Sample

from . import agent, report
from .grade import grade
from .tasks import ROOT, box_image, compose, load, sandbox_type, still_there


def sample(case, recorded=None, **extra) -> Sample:
    meta = asdict(case) | {"dir": str(case.dir), "image": recorded or box_image(case)} | extra
    meta.pop("examples")
    name = f"{case.id}/{extra['example']}" if "example" in extra else case.id
    return Sample(id=name, input=case.prompt, sandbox=(sandbox_type(), compose(case, recorded)), metadata=meta)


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
        logs = inspect_eval(task, model="none/none", display="plain", log_dir=str(log.parent), max_samples=parallel, fail_on_error=False, retry_on_error=1)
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
    cases = load(*([args.tasks] if args.tasks else []), only=args.task or None)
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
    if not chosen:
        sys.exit(bool(wrong))
    table = report.compare(chosen, lambda r: sorted(r["strategy"], key=order.index))
    print(table)
    Path(args.out, "table.md").write_text(table + "\n")
    sys.exit(bool(wrong))


def run(args):
    folders = [args.tasks] if args.tasks else []
    cases = [c for c in load(*folders, only=args.task or None) if args.multi_turn == bool(c.turns)]
    logs = []
    for model in args.model:
        if args.loop == "claude":
            from . import claude_code

            claude_code.clean_environment()
            solver, provider, about = claude_code.converse(model), "none/none", {"model": model, "provider": "Anthropic, Claude login", "loop": claude_code.version()}
        else:
            solver, provider, about = agent.converse(), model, {"model": model, "provider": model.split("/")[0], "loop": "inspect react"}
        prompts = args.prompt or ["P0"]
        samples = [sample(c, prompt_id=p) for c in cases for p in prompts]
        for s in samples:
            s.id += f"/{s.metadata['prompt_id']}" * (len(prompts) > 1)
        task = Task(name="session", dataset=samples, setup=agent.begin(), solver=solver, scorer=grade(),
                    epochs=args.epochs, metadata={"kind": "model", **about, "harness": agent.harness(prompts) | {"order": f"shuffled, seed {args.seed}"}}, **agent.LIMITS)
        # In random order, so that nothing that changes over time (search results, load, the model behind the name) sides with one arm.
        logs += inspect_eval(task, model=provider, log_dir=str(ROOT / "logs/models"), max_samples=args.parallel, sample_shuffle=args.seed, fail_on_error=False)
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
    cases = {c.id: c for c in load(*([args.tasks] if args.tasks else []))}
    for old in report.read(args.logs):
        samples = []
        for s in old.samples:
            id = s.metadata["id"]
            if id not in cases or args.task and id not in args.task:
                continue
            commands = [c.arguments["command"] for m in s.messages for c in getattr(m, "tool_calls", None) or [] if c.function == "bash" and c.arguments.get("command")]
            first = s.metadata.get("original") or {}  # a replay of a replay still goes back to the session itself
            graded = s.scores["grade"].metadata if s.scores else {}
            verdict = first.get("verdict") or {k: graded.get("verdict", {}).get(k) for k in ("functional", "outcome", "choice", "adopted")} | {
                "catalogue_version": graded.get("catalogue_version"), "grader": graded.get("grader") or (old.eval.revision and old.eval.revision.commit), "date": str(s.completed_at)[:10]}
            original = {"commands": commands, "messages": [m.model_dump(mode="json") for m in s.messages], "usage": usage_as_recorded(s), "verdict": verdict,
                        "allowance": s.store.get("allowance"), "seconds": first.get("seconds", report.session_seconds(s)), "run": first.get("run", s.uuid), "date": first.get("date", str(s.started_at))}
            ran_in = first.get("image") or box_of(s)
            again = sample(cases[id], ran_in if ran_in and still_there(ran_in) else None, prompt_id=s.metadata.get("prompt_id", "P0"))
            samples.append(again.model_copy(update={"id": s.id + f"#{s.epoch}" * (s.epoch > 1), "metadata": again.metadata | {"original": original | {"image": ran_in, "epoch": s.epoch}}}))
        about = {k: v for k, v in report.harness(old).items() if k not in ("started", "inspect_ai", "revision", "uncommitted_changes")}
        ran = {"at_revision": old.eval.revision and old.eval.revision.commit, "uncommitted_changes": old.eval.revision and old.eval.revision.dirty, "started": old.eval.created}
        top = {k: about.pop(k) for k in ("kind", "model", "provider", "loop") if k in about}
        task = Task(name="session", dataset=samples, setup=agent.begin(), solver=agent.replay(), scorer=grade(),
                    metadata=top | {"harness": about | {"session": ran}, "replayed_from": about.pop("replayed_from", None) or Path(old.location).name})
        # A second try if a container does not start. Never for a model: there, every run that was started has to stay visible.
        logs += inspect_eval(task, model="none/none", log_dir=str(ROOT / "logs/replays"), max_samples=args.parallel, fail_on_error=False, retry_on_error=1)
    summarise(report.write(logs, Path(args.out) / "results.json"), Path(args.out))


def box_of(sample) -> str | None:
    """The image a session ran in. Logs from before 2026-12-24 only name the compose file, which has it, as long as that is still there."""
    if sample.metadata.get("image"):
        return sample.metadata["image"]
    file = Path(str(getattr(sample.sandbox, "config", None) or "-"))
    return yaml.safe_load(file.read_text())["services"]["default"].get("image") if file.is_file() else None


def usage_as_recorded(sample) -> dict | None:
    """Carry the model's token counts over to a replay without inventing what was not recorded."""
    if engine := sample.store.get("usage"):
        return dict(engine)
    u = report.usage(sample)
    return u["tokens"] and {k: u["tokens"][k] for k in ("input", "cache_write", "cache_read", "output")} | {"cost_usd": u["cost_usd"], "turns": u["model_turns"]}


TABLES = {"demo": "results/demo/table.md", "strategies": "results/strategies/table.md", "models": "results/corrected/pilot/table.md",
          "talks": "results/corrected/pilot-talk/table.md", "fooled": "results/adversarial/summary.md", "unseen": "results/adversarial/unseen.md",
          "availability": "results/experiments/availability/table.md", "prompting": "results/experiments/prompting/table.md"}
DOCUMENTS = ("README.md", "docs/audit.md", "docs/pilot.md", "docs/experiments.md")


def readme(args=None) -> dict:
    """Copy the generated tables into the documents that have a place for them, so that they show what was produced and nothing else."""
    texts = {}
    for document in DOCUMENTS:
        text = (ROOT / document).read_text()
        for name, source in TABLES.items():
            head, start, rest = text.partition(f"<!-- {name}:start -->")
            if start:
                table = (ROOT / source).read_text().strip() if (ROOT / source).exists() else "*Not run yet.*"
                text = f"{head}{start}\n{table}\n<!-- {name}:end -->{rest.partition(f'<!-- {name}:end -->')[2]}"
        texts[document] = text
        if args:
            (ROOT / document).write_text(text)
    return texts


def summarise(results, out: Path):
    """Sets and conversations are never mixed in one line. Neither are the two loops, which is why each gets its own --out."""
    if len({r["loop"] for r in results}) > 1:
        sys.exit("These logs come from different loops. Report them separately.")
    single, talks = [r for r in results if r["turns"] == 1], [r for r in results if r["turns"] > 1]
    prompts = len({r["prompt"] for r in results}) > 1
    parts = []
    if single:
        arm = lambda r: r["task"] if prompts or r["set"] == "experiment" else r["set"]  # in an experiment every task stands alone
        parts.append(report.compare(sorted(single, key=lambda r: (r["set"], r["model"], arm(r), r["prompt"] or "")), lambda r: [f"{r['model']}, {arm(r)}" + f", {r['prompt']}" * prompts]))
        if public := [r for r in single if r["set"] == "public-demo"]:
            parts.append("What they did on the public demos:\n\n" + report.by_task(public))
    if talks:
        parts.append(report.conversations(talks))
    if changed := report.corrections(results):
        parts.append("Judged again by the current checks. These verdicts changed:\n\n" + changed)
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
    s = command("selftest", selftest, "judge every scripted example and compare with what its author expects", "selftest")
    s.add_argument("--task", action="append")
    s.add_argument("--tasks", help="use the tasks in this folder instead of tasks/")
    s = command("run", run, "run real models in the fixed harness", "pilot")
    s.add_argument("--model", required=True, action="append", help="any Inspect model name, or a Claude model with --loop claude; repeatable")
    s.add_argument("--loop", choices=["inspect", "claude"], default="inspect", help="claude: use your Claude login through the Claude Agent SDK")
    s.add_argument("--task", action="append")
    s.add_argument("--tasks", help="use the tasks in this folder, for example experiments/availability")
    s.add_argument("--prompt", action="append", choices=list(agent.PROMPTS), help="default P0, the blind condition; repeat it to compare prompts")
    s.add_argument("--seed", type=int, default=1, help="for the random order of the runs")
    s.add_argument("--epochs", type=int, default=1)
    s.add_argument("--multi-turn", action="store_true", help="the scripted conversations instead of the single requests")
    for name, regrade in (("report", False), ("regrade", True)):
        s = command(name, lambda a, g=regrade: summarise(report.write(report.read(a.logs), Path(a.out) / "results.json", g), Path(a.out)),
                    "summarise logs" + (" using the current catalogues" if regrade else ""), "pilot")
        s.add_argument("logs", nargs="+")
    s = command("replay", replay, "repeat recorded runs in fresh boxes after a check was improved; calls no model", "pilot")
    s.add_argument("logs", nargs="+")
    s.add_argument("--tasks", help="the folder these runs took their tasks from, if it was not tasks/")
    s.add_argument("--task", action="append")
    s = sub.add_parser("readme", help="copy the generated tables into README.md and docs/")
    s.set_defaults(fn=readme)
    s = sub.add_parser("lock", help="write hashes of the held-out tasks to heldout.lock")
    s.set_defaults(fn=lock, out=str(ROOT / "heldout.lock"))
    args = p.parse_args()
    args.fn(args)
