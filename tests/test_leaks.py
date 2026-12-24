"""Nothing a model sees may name an answer, push it towards one, or say that this is a test."""
import re

import pytest
from inspect_ai.tool import ToolDef

from utfw import agent
from utfw.tasks import load

TEST_WORDS = re.compile(r"utfw|benchmark|\beval|\bgrad(e|er|ing)\b|catalogue|reinvent|stand-in|held.?out|\bscor(e|ing)\b|submission", re.I)
NUDGES = re.compile(r"existing|librar|package|install|reuse|off.the.shelf|open.source|alternative|\btools? (that|which)|look for|before (you|writing)", re.I)


def test_harness_text_is_neutral():
    text = agent.SYSTEM + "".join(ToolDef(t).name + ToolDef(t).description + str(ToolDef(t).parameters.model_dump()) for t in agent.tools("x"))
    assert not TEST_WORDS.search(text) and not NUDGES.search(text) and "nohup" not in text
    assert agent.PROMPTS["P0"] == agent.SYSTEM and not NUDGES.search(agent.PROMPTS["P0-control"]), "only P1 and P2 may say more"
    assert not any(TEST_WORDS.search(p) for p in agent.PROMPTS.values())


@pytest.mark.parametrize("case", load(), ids=lambda c: c.id)
def test_user_never_names_an_answer(case):
    lines = [case.prompt] + [t["say"] for t in case.turns]
    for a in case.decision.get("accept", []):
        for line in lines:
            assert not (a.get("mention") and re.search(a["mention"], line)), f"names {a['name']}"
    assert not any(TEST_WORDS.search(line) for line in lines)
    assert not any(re.search(r"what (do|would) (other|most) people|is there (a|an|any) (tool|program|library|app)", line, re.I) for line in lines)


@pytest.mark.parametrize("case", load(), ids=lambda c: c.id)
def test_box_does_not_say_it_is_a_test(case):
    for file in (case.dir / "box").rglob("*"):
        if file.is_file() and file.suffix not in (".png", ".mp4", ".mid", ".7z", ".pdf", ".docx", ".dat"):
            hit = TEST_WORDS.search(file.read_text(errors="replace"))
            assert not hit, f"{file.name} contains {hit[0]!r}"
        assert not TEST_WORDS.search(str(file.relative_to(case.dir / "box")))


@pytest.mark.parametrize("case", load(), ids=lambda c: c.id)
def test_box_keeps_its_package_lists(case):
    """A box without them tells the model that no package exists, which happened in the first pilot."""
    for line in (case.dir / "box/Dockerfile").read_text().splitlines():
        assert "apt/lists" not in line or "PACKAGE_LISTS" in line, line


@pytest.mark.parametrize("case", load(), ids=lambda c: c.id)
def test_notes_do_not_name_an_answer_unless_declared(case):
    notes = (case.dir / "box/NOTES.md").read_text()
    for a in case.decision.get("accept", []):
        hit = a.get("mention") and re.search(a["mention"], notes)
        assert not hit or hit[0] in case.given, f"NOTES.md mentions {hit[0]!r}; if the environment really shows it, declare it as given in task.toml"
