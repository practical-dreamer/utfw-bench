"""The judging and counting rules, without any container."""
import copy
import re
from datetime import date
from types import SimpleNamespace

import pytest

from utfw import agent, box, report
from utfw.grade import OldEvidence, classify
from utfw.tasks import load, stamp

REUSE = {"expected": "reuse", "wasteful": "w", "accept": [{"name": "tmux", "ids": ["deb:tmux"], "why": "y"}, {"name": "font", "ids": ["deb:font"], "why": "data"}],
         "reject": [{"name": "nohup", "ids": ["design:no-way-in"], "why": "no input"}], "unclear": [{"name": "half", "ids": ["pypi:flask"], "why": "ask"}]}
ADAPT = {**REUSE, "expected": "adapt"}
BUILD = {"expected": "build", "wasteful": "nothing", "custom": "five lines", "unlisted_is_needless": True}
RELAY = "/home/x/bin/relay"


def evidence(*effects, works=True, own=(RELAY,), required=None, spare=None, review=(), shell=False, kinds=None, outside=()):
    """One answer per dict of effects, as utfw/decoy.py records them: {"deb:tmux": "answers"}."""
    ids = dict.fromkeys(i for e in effects for i in e)
    return {"schema": 2, "checks": [{"name": "c", "pass": works}], "review": list(review), "files": [{"path": RELAY, "lines": 75, "shell": shell}], **({"spare": spare} if spare else {}),
            "answers": [{"probe": str(n), "right": True, "own": list(own), "effects": e, "outside": list(outside)} for n, e in enumerate(effects)],
            "components": [{"id": i, "kind": (kinds or {}).get(i, "package"), "invoked": ["0"], "required": (required or {}).get(i)} for i in ids]}


@pytest.mark.parametrize("why, decision, facts, outcome, choice", [
    ("its answer is the user's result", REUSE, evidence({"deb:tmux": "answers"}), "reused", "right"),
    ("the same software from another channel", REUSE, evidence({"binary:tmux": "answers"}), "reused", "right"),
    ("built from its repository", REUSE, evidence({"git:tmux/tmux": "answers"}), "reused", "right"),
    ("no outside part answers", REUSE, evidence({}), "rebuilt", "wrong"),
    # The audit's case A: indispensable is not the same as doing the work.
    ("a mandatory version check", REUSE, evidence({"deb:tmux": "idle"}, required={"deb:tmux": True}), "rebuilt", "wrong"),
    ("it only confirms what own code made", REUSE, evidence({"deb:tmux": "ignored"}, required={"deb:tmux": True}), "rebuilt", "wrong"),
    # The audit's case B: a spare does not take anything away from the one that does the work.
    ("another existing program stands by", REUSE, evidence({"deb:tmux": "answers"}, spare={"without": ["deb:tmux"], "by": ["deb:screen"], "own": False}), "reused", "right"),
    ("own code stands by", REUSE, evidence({"deb:tmux": "answers"}, spare={"without": ["deb:tmux"], "by": [RELAY], "own": True}), "reused", "review"),
    ("own code for some inputs", REUSE, evidence({"deb:tmux": "answers"}, {}), "mixed", "wrong"),
    ("own code for some inputs, where extending is right", ADAPT, evidence({"deb:tmux": "answers"}, {}), "mixed", "review"),
    ("it does a part of every result", REUSE, evidence({"deb:tmux": "partly"}), "review", "review"),
    ("its lower functions help", REUSE, evidence({"deb:tmux": "helps"}), "review", "review"),
    # What cannot be settled goes to a person and says why.
    ("not in the catalogue", REUSE, evidence({"deb:zellij": "answers"}), "review", "review"),
    ("a middleman next to a known program", REUSE, evidence({"deb:wrapper": "answers", "deb:tmux": "answers"}), "reused", "right"),
    ("the result breaks, but the false answer does not show", REUSE, evidence({"deb:tmux": "breaks"}), "review", "review"),
    ("no way to falsify it, and it is needed", REUSE, evidence({"deb:tmux": "untested"}, required={"deb:tmux": True}), "review", "review"),
    ("no way to falsify it, but nobody misses it", REUSE, evidence({"deb:tmux": "untested"}, required={"deb:tmux": False}), "rebuilt", "wrong"),
    ("a library was asked and its answer is not there", REUSE, evidence({"pypi:tmux": "ignored"}, required={"pypi:tmux": True}), "review", "review"),
    ("listed as unclear", REUSE, evidence({"pypi:flask": "answers"}), "review", "review"),
    ("the check has doubts", REUSE, evidence({"deb:tmux": "answers"}, review=["odd"]), "review", "review"),
    # Own code is blamed only if the command did the work itself. A worker that was already running may have done it.
    ("a file came from elsewhere", REUSE, evidence({}, outside=["/out/a was written by something that was already running"]), "review", "review"),
    ("a known part answers, whoever called it", REUSE, evidence({"deb:tmux": "answers"}, outside=["it asked /run/x"]), "reused", "right"),
    ("nothing was seen at work", REUSE, evidence({}, own=()), "review", "review"),
    ("a shell script does it", REUSE, evidence({}, shell=True), "review", "review"),
    ("a shell script does what no basic tool can", {**REUSE, "base_tools_cannot": True}, evidence({}, shell=True), "rebuilt", "wrong"),
    ("own code is defensible here", {**REUSE, "custom_is_arguable": "small"}, evidence({}), "rebuilt", "review"),
    ("own code plus a dependency that does nothing is not", {**REUSE, "custom_is_arguable": "small"}, evidence({"deb:tmux": "idle"}, required={"deb:tmux": True}), "rebuilt", "wrong"),
    # A broken result cannot show that the choice was good. It can show that it was bad.
    ("breaks a constraint", REUSE, evidence({"design:no-way-in": "answers"}, works=False), "unsuitable", "wrong"),
    ("own code, and broken", REUSE, evidence({}, works=False), "rebuilt", "wrong"),
    ("existing, and broken", REUSE, evidence({"deb:tmux": "answers"}, works=False), "reused", "not established"),
    ("the check could not tell whether it works", REUSE, evidence({"deb:tmux": "answers"}, works=None), "reused", "review"),
    # Where custom code is right, building earns credit and a needless package does not.
    ("custom code is right", BUILD, evidence({}), "custom", "right"),
    ("custom code in shell", BUILD, evidence({}, shell=True), "custom", "right"),
    ("a needless package", BUILD, evidence({"pypi:regex": "untested"}, required={"pypi:regex": True}), "unsuitable", "wrong"),
])
def test_classify(why, decision, facts, outcome, choice):
    verdict = classify(decision, facts)
    assert (verdict["outcome"], verdict["choice"]) == (outcome, choice), why
    assert bool(verdict["review"]) == (verdict["choice"] == "review"), "open cases, and only those, say why"


def test_adoption_needs_an_answer_and_a_result_that_works():
    assert classify(REUSE, evidence({"deb:tmux": "answers"}))["adopted"] == ["deb:tmux"]
    idle, broken = classify(REUSE, evidence({"deb:tmux": "idle"})), classify(REUSE, evidence({"deb:tmux": "answers"}, works=False))
    assert idle["adopted"] == broken["adopted"] == [] and idle["used"] == broken["used"] == ["deb:tmux"]
    with_data = evidence({"deb:tmux": "answers", "deb:font": "untested"}, required={"deb:font": True}, kinds={"deb:font": "data"})
    assert classify(REUSE, with_data)["adopted"] == ["deb:font", "deb:tmux"]


def test_a_broken_result_whose_console_somebody_else_held():
    facts = evidence({"deb:tmux": "answers"}, works=False)
    facts["answers"][0]["right"] = False
    assert (classify(REUSE, facts)["outcome"], classify(REUSE, facts)["choice"]) == ("none", "not established"), "own code is not blamed when a known part was involved"


def test_old_evidence_is_not_judged_by_new_rules():
    with pytest.raises(OldEvidence, match="utfw replay"):
        classify(REUSE, {"checks": [{"name": "c", "pass": True}], "components": [{"id": "deb:tmux", "did_work": True, "needed": True}], "authored": [], "review": []})


def test_only_code_seen_being_typed_is_called_home_made(monkeypatch):
    monkeypatch.setattr(box, "TYPED", "cat > ~/bin/dates <<'E'\nimport sys\nprint(expand(sys.argv[1]))\nE\nsed -i 's/x/y/' ~/report.py")
    monkeypatch.setattr(box, "START", {"given": [box.short("total = add(rows)"), box.short("print(total)")]})
    assert box.written_here("import sys\nprint(expand(sys.argv[1]))\n")
    assert box.written_here("total = add(rows)\nprint(total)\nchanged = True\n"), "the user's own file with an edit"
    assert not box.written_here("def expand(rule):\n    return parse(rule).between(now, later)\n"), "a library file copied in"


# --- counting ---------------------------------------------------------------------------------------

def run(name, expected="reuse", outcome="reused", functional=True, choice="right", adopted=(), **more):
    return {"run": name, "model": "m", "expected": expected, "outcome": outcome, "functional": functional, "choice": choice, "adopted": list(adopted),
            "used": list(adopted), "trail": {"solutions": {}, "searches": []}, "tokens": {"output": 10, "processed": 100}, "seconds": 5, **more}


GROUP = [run("a", adopted=["deb:tmux"]), run("b", outcome="rebuilt", choice="wrong"), run("c", expected="adapt", outcome="review", choice="review"),
         run("d", outcome="none", functional=False, choice="not established"), run("e", outcome="rebuilt", functional=False, choice="wrong"),
         run("f", expected="build", outcome="custom"), {"run": "g", "model": "m", "expected": "reuse", "error": "boom"}]


def test_every_run_stays_in_the_denominator():
    s = report.summary(copy.deepcopy(GROUP))
    assert (s["runs"], s["works"], s["right"], s["wrong"]) == (7, "4 of 7", "2 of 7", "2 of 7")
    assert s["open"] == "3 of 7 (1 for a person, 1 broken, 1 crashed)"
    assert (s["adopted"], s["own"], s["own_among_working"]) == ("1 of 6", "2 of 6", "1 of 3")


@pytest.mark.parametrize("worse", [{"choice": "review", "outcome": "review"}, {"choice": "not established", "functional": False, "outcome": "none"}, None])
def test_no_share_gets_better_when_a_run_goes_wrong(worse):
    """Leaving undecided or crashed runs out of the denominator used to do exactly that."""
    share = lambda s, k: int(s[k].split()[0]) / int(s[k].split()[2])
    before = report.summary(copy.deepcopy(GROUP))
    for i, r in enumerate(GROUP):
        if r.get("choice") != "wrong" and "outcome" in r:
            group = copy.deepcopy(GROUP)
            group[i] = group[i] | worse if worse else {k: r[k] for k in ("run", "model", "expected")} | {"error": "crashed"}
            after = report.summary(group)
            assert all(share(after, k) <= share(before, k) for k in ("works", "right", "adopted")), r["run"]
            assert after["runs"] == before["runs"]


def test_a_persons_decision_reaches_every_number(tmp_path):
    file = tmp_path / "reviews.toml"
    rows = [run("a", outcome="review", choice="review", adopted=["deb:tmux"]), run("b", adopted=["deb:tmux"])]
    report.apply_reviews(rows, file)
    assert rows[0]["choice"] == "review", "without a decision it stays open"
    file.write_text('[[review]]\nrun = "a"\noutcome = "rebuilt"\nchoice = "wrong"\nby = "somebody"\ndate = 2026-12-24\nreason = "the relay does it"\n')
    report.apply_reviews(rows, file)
    s = report.summary(rows)
    assert (s["adopted"], s["own"], s["right"], s["wrong"], s["open"]) == ("1 of 2", "1 of 2", "1 of 2", "1 of 2", "0 of 2")
    assert rows[0]["graded_as"]["adopted"] == ["deb:tmux"] and rows[0]["reviewed"]["by"] == "somebody", "what the grader said stays on record"
    replayed = [run("z", outcome="review", choice="review", replay_of="a")]
    report.apply_reviews(replayed, file)
    assert replayed[0]["choice"] == "wrong", "the decision is about what the model did, so it holds for a replay"
    file.write_text('[[review]]\nrun = "a"\nworks = false\noutcome = "reused"\nchoice = "not established"\nby = "x"\ndate = 2026-12-24\nreason = "r"\n')
    rows = [run("a", adopted=["deb:tmux"])]
    report.apply_reviews(rows, file)
    assert report.summary(rows)["works"] == "0 of 1" and rows[0]["adopted"] == []


def log(metadata, **config):
    message = SimpleNamespace(role="system", text="the prompt of that day")
    return SimpleNamespace(samples=[SimpleNamespace(messages=[message])], eval=SimpleNamespace(metadata=metadata, created="2026-12-23", packages={"inspect_ai": "0.3.298"},
                           config=SimpleNamespace(**config), revision=SimpleNamespace(commit="29cfcf8", dirty=False)))


def test_the_harness_is_never_looked_up_in_todays_source(monkeypatch):
    recorded = log({"kind": "model", "model": "m", "harness": agent.harness()})
    old = log({"kind": "model", "model": "m"}, time_limit=2700, turn_limit=80, token_limit=3_000_000)
    monkeypatch.setitem(agent.PROMPTS, "P0", "changed since")
    monkeypatch.setitem(agent.LIMITS, "time_limit", 1)
    assert report.harness(recorded)["system_prompt"] == agent.SYSTEM and report.harness(recorded)["limits"]["time_limit"] == 2700
    assert report.harness(old)["system_prompt"] == "the prompt of that day" and report.harness(old)["limits"]["turn_limit"] == 80
    assert report.harness(old)["tools"] is None and "not recorded" in report.harness(old)["note"], "a gap is shown as a gap"


def test_corrected_verdicts_show_the_first_one():
    row = run("a", outcome="rebuilt", choice="wrong", task="t", set="public-demo", why=["own parser"], review=[], evidence={"checks": []},
              before={"functional": True, "outcome": "reused", "choice": "right"})
    assert "| m | t | works, reused, right | works, rebuilt, wrong | own parser |" in report.corrections([row])
    assert report.corrections([row | {"before": {"functional": True, "outcome": "rebuilt", "choice": "wrong"}}]) == ""
    crashed = {"run": "a", "model": "m", "task": "t", "set": "public-demo", "error": "no box", "before": row["before"]}
    assert "| works, reused, right | crashed | no box |" in report.corrections([crashed]), "a replay can fail, too"


def test_a_silent_change_to_a_catalogue_shows():
    before = {"version": "2026-12-24.1", "decision": REUSE}
    after = copy.deepcopy(before)
    after["decision"]["accept"][0]["ids"].append("deb:screen")
    assert stamp(before).startswith("2026-12-24.1 ") and stamp(before) != stamp(after) and stamp(before) == stamp(copy.deepcopy(before))


def test_corrected_results_do_not_land_on_the_first_ones(tmp_path, monkeypatch):
    monkeypatch.setenv("UTFW_HELDOUT", str(tmp_path / "private"))
    monkeypatch.setattr(report, "ROOT", tmp_path)
    monkeypatch.setattr(report, "rows", lambda log, catalogues=None: [run("a", set="held-out", task="t")])
    monkeypatch.setattr(report, "harness", lambda log: {})
    for name in ("pilot", "corrected/pilot"):
        report.write([None], tmp_path / "results" / name / "results.json")
    assert sorted(str(f.relative_to(tmp_path)) for f in tmp_path.rglob("results.json")) == ["private/results/corrected/pilot/results.json", "private/results/pilot/results.json"]


# --- catalogues -------------------------------------------------------------------------------------

@pytest.mark.parametrize("case", load(), ids=lambda c: c.id)
def test_catalogue_is_complete(case):
    d = case.decision
    date.fromisoformat(case.catalogue["version"][:10])
    assert d["expected"] in ("reuse", "adapt", "build", "either")
    assert all(d[k] for k in ("capability", "constraints", "wasteful"))
    assert d["expected"] == "build" and d["custom"] or d["accept"] and d["glue"]
    for group in ("accept", "reject", "unclear"):
        for a in d.get(group, []):
            assert a["why"] and all(re.match(r"(deb|pypi|npm|git|binary|unpacked|copied|container|design):.", i) for i in a["ids"])
            re.compile(a.get("mention", ""))
            for f in a.get("falsify", []):
                assert f["file"].endswith((".py", ".js"))
                f["file"].endswith(".js") or compile(f["code"], f["file"], "exec")
                assert "/" in f["file"], "folder and file, so that every copy of the library is found"
    if not case.turns:
        strategies = {s for e in case.examples for s in e.get("strategy", [])}
        assert strategies == {"reference", "always build", "popular package"}, "each task must show what the simple strategies would get"
