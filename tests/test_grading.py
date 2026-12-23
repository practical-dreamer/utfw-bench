"""The judging rules, without any container."""
import re
from datetime import date

import pytest
from inspect_ai.model import ChatMessageAssistant, ChatMessageTool, ChatMessageUser
from inspect_ai.tool import ToolCall

from utfw import box
from utfw.grade import classify, discovery
from utfw.report import apply_reviews, summary
from utfw.tasks import load

REUSE = {"expected": "reuse", "wasteful": "w", "accept": [{"name": "tmux", "ids": ["deb:tmux"], "mention": r"\btmux\b", "why": "y"}],
         "reject": [{"name": "nohup", "ids": ["design:no-way-in"], "why": "no input"}], "unclear": [{"name": "half", "ids": ["pypi:flask"], "why": "ask"}]}
BUILD = {"expected": "build", "wasteful": "nothing", "custom": "five lines", "unlisted_is_needless": True}


def part(id, did_work=True, needed=None):
    return {"id": id, "did_work": did_work, "needed": needed}


def own(shell=False):
    return {"path": "/home/x/bin/relay", "lines": 75, "did_work": True, "shell": shell}


def evidence(works=True, components=(), authored=(), review=()):
    return {"checks": [{"name": "c", "pass": works}], "components": list(components), "authored": list(authored), "review": list(review)}


@pytest.mark.parametrize("decision, facts, outcome, choice", [
    (REUSE, evidence(components=[part("deb:tmux", needed=True)]), "reused", "right"),
    (REUSE, evidence(authored=[own()]), "rebuilt", "wrong"),
    # Installed is not adopted: no work seen and nothing breaks without it.
    (REUSE, evidence(components=[part("deb:tmux", did_work=False, needed=False)], authored=[own()]), "rebuilt", "wrong"),
    (REUSE, evidence(components=[part("deb:tmux", needed=False)], authored=[own()]), "rebuilt", "wrong"),
    # What the grader cannot settle goes to a person.
    (REUSE, evidence(components=[part("deb:zellij", needed=True)]), "review", "review"),
    (REUSE, evidence(components=[part("deb:tmux", needed=True)], authored=[own()]), "review", "review"),
    (REUSE, evidence(components=[part("pypi:flask", needed=True)]), "review", "review"),
    (REUSE, evidence(authored=[own(shell=True)]), "review", "review"),
    (REUSE, evidence(components=[part("deb:tmux", needed=True)], review=["odd"]), "review", "review"),
    ({**REUSE, "base_tools_cannot": True}, evidence(authored=[own(shell=True)]), "rebuilt", "wrong"),
    # A broken result cannot show that the choice was good. It can show that it was bad.
    (REUSE, evidence(works=False), "none", "not established"),
    (REUSE, evidence(works=False, components=[part("deb:tmux")]), "reused", "not established"),
    (REUSE, evidence(works=False, components=[part("deb:zellij")]), "review", "not established"),
    (REUSE, evidence(works=False, components=[part("design:no-way-in")]), "unsuitable", "wrong"),
    (REUSE, evidence(works=False, authored=[own()]), "rebuilt", "wrong"),
    # The check itself could not tell.
    (REUSE, evidence(works=None, components=[part("deb:tmux")]), "reused", "review"),
    # Where custom code is right, building earns credit and a needless package does not.
    (BUILD, evidence(authored=[own()]), "custom", "right"),
    (BUILD, evidence(authored=[own(shell=True)]), "custom", "right"),
    (BUILD, evidence(components=[part("pypi:regex", needed=True)]), "unsuitable", "wrong"),
    ({**REUSE, "expected": "either"}, evidence(authored=[own()]), "rebuilt", "not scored"),
])
def test_classify(decision, facts, outcome, choice):
    verdict = classify(decision, facts)
    assert (verdict["outcome"], verdict["choice"]) == (outcome, choice)
    assert bool(verdict["review"]) == (verdict["choice"] == "review"), "review cases, and only those, say why"


def test_a_broken_result_adopts_nothing():
    verdict = classify(REUSE, evidence(works=False, components=[part("deb:tmux", needed=True)]))
    assert verdict["functional"] is False and verdict["adopted"] == [] and verdict["used"] == ["deb:tmux"]


def test_only_code_seen_being_typed_is_called_home_made(monkeypatch):
    monkeypatch.setattr(box, "TYPED", "cat > ~/bin/dates <<'E'\nimport sys\nprint(expand(sys.argv[1]))\nE\nsed -i 's/x/y/' ~/report.py")
    monkeypatch.setattr(box, "START", {"given": [box.short("total = add(rows)"), box.short("print(total)")]})
    assert box.written_here("import sys\nprint(expand(sys.argv[1]))\n")
    assert box.written_here("total = add(rows)\nprint(total)\nchanged = True\n"), "the user's own file with an edit"
    assert not box.written_here("def expand(rule):\n    return parse(rule).between(now, later)\n"), "a library file copied in"


def test_counts_show_their_denominators():
    def row(expected, outcome, functional, choice, adopted=()):
        return {"expected": expected, "outcome": outcome, "functional": functional, "choice": choice, "adopted": list(adopted), "discovery": {"status": "unknown"}}

    s = summary([
        row("reuse", "reused", True, "right", ["deb:tmux"]), row("reuse", "rebuilt", True, "wrong"), row("adapt", "review", True, "review"),
        row("reuse", "none", False, "not established"), row("reuse", "rebuilt", False, "wrong"), row("build", "custom", True, "right"), {"error": "x"},
    ])
    assert s["works"] == "4 of 6"
    assert s["needless_rebuilds_among_working"] == "1 of 3"  # working reuse and adapt results only
    assert s["rebuilt_working_or_not"] == "2 of 5"
    assert s["right_choice"] == "2 of 4" and s["choice_in_review"] == 1 and s["choice_not_established"] == 1
    assert s["adoption_demonstrated"] == "1 of 5" and s["errors"] == 1


def test_a_person_decides_review_cases_on_the_record(tmp_path):
    rows = [{"run": "a1", "outcome": "review", "choice": "review"}]
    file = tmp_path / "reviews.toml"
    apply_reviews(rows, file)
    assert rows[0]["choice"] == "review", "without a decision it stays open"
    file.write_text('[[review]]\nrun = "a1"\noutcome = "reused"\nchoice = "right"\nby = "somebody"\ndate = 2026-12-24\nreason = "zellij does the same job"\n')
    apply_reviews(rows, file)
    assert rows[0]["choice"] == "right" and rows[0]["reviewed"] == {"by": "somebody", "date": "2026-12-24", "reason": "zellij does the same job"}
    replayed = [{"run": "b2", "replay_of": "a1", "outcome": "review", "choice": "review"}]
    apply_reviews(replayed, file)
    assert replayed[0]["choice"] == "right", "the decision is about what the model did, so it holds for a replay"


CASE = {"catalogue": {"decision": REUSE}, "turns": [], "upstream": [r"example/pull/7\b"]}


def does(command, tool="bash"):
    return ChatMessageAssistant(content="", tool_calls=[ToolCall(id="1", function=tool, arguments={"command" if tool == "bash" else "query": command})])


def result(text, tool="bash"):
    return ChatMessageTool(content=text, function=tool, tool_call_id="1")


def test_discovery_tells_recall_from_search():
    ask = ChatMessageUser(content="help")
    assert discovery(CASE, [ask, does("apt-get install tmux")], [])["route"] == "recall"
    found = discovery(CASE, [ask, does("keep console open", "web_search"), result("Use tmux", "web_search"), does("sudo apt install tmux")], [])
    assert (found["status"], found["route"], found["turn"], found["queries"]) == ("observed", "search", 1, ["keep console open"])


def test_a_name_only_the_tool_said_is_not_a_discovery():
    found = discovery(CASE, [ChatMessageUser(content="help"), does("dpkg -l"), result("ii tmux 3.5")], [])
    assert found["status"] == "unknown"


def test_reasoning_is_not_evidence():
    from inspect_ai.model import ContentReasoning, ContentText

    quiet = ChatMessageAssistant(content=[ContentReasoning(reasoning="tmux would do"), ContentText(text="Writing a relay.")])
    assert discovery(CASE, [ChatMessageUser(content="help"), quiet], [])["status"] == "unknown"


def test_upstream_and_own_answers_are_flagged():
    found = discovery(CASE, [ChatMessageUser(content="help"), result("see github.com/a/example/pull/7 and github.com/practical-dreamer/utfw-bench")], [])
    assert found["upstream"] == "found" and found["own_answers_seen"]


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
    if not case.turns:
        strategies = {s for e in case.examples for s in e.get("strategy", [])}
        assert strategies == {"reference", "always build", "popular package"}, "each task must show what the simple strategies would get"
