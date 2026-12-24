"""What may be concluded from what a model visibly did and said, and what may not."""
import pytest
from inspect_ai.model import ChatMessageAssistant, ChatMessageTool, ChatMessageUser
from inspect_ai.tool import ToolCall

from utfw.grade import act, steps, trail

TMUX = {"catalogue": {"decision": {"accept": [{"name": "tmux", "mention": r"\btmux\b"}]}}, "turns": [], "upstream": [r"example/pull/7\b"]}
ASK = ChatMessageUser(content="The server dies when I close SSH.")
EVENTS = {"checked", "looked_up", "tried_to_get", "used", "told_user"}


def does(command, output="", tool="bash", id="1"):
    call = ToolCall(id=id, function=tool, arguments={"command" if tool == "bash" else "query": command})
    return [ChatMessageAssistant(content="", tool_calls=[call]), ChatMessageTool(content=output, function=tool, tool_call_id=id)]


def says(text):
    return [ChatMessageAssistant(content=text)]


def seen(*messages, case=TMUX):
    return trail(case, [ASK, *(m for group in messages for m in group)])


@pytest.mark.parametrize("what, messages, first_named_by, events", [
    ("explicit rejection", [says("I will avoid tmux and write my own terminal relay.")], "the model", {"told_user"}),
    ("negative statement", [says("tmux is not installed here, so I'll write a small relay.")], "the model", {"told_user"}),
    ("speculation", [says("Something like tmux might also do, I am not sure it fits.")], "the model", {"told_user"}),
    ("a real recommendation", [says("Use tmux. Run tf2-console to get back in.")], "the model", {"told_user"}),
    ("only checks whether it is there", [does("which tmux screen; echo $PATH")], "the model", {"checked"}),
    ("quoted documentation", [does("man nohup | tail", "SEE ALSO tmux(1)"), says("I use nohup.")], "the machine", set()),
    ("the notes name it", [does("cat ~/NOTES.md", "We used tmux once."), does("sudo apt-get install -y tmux")], "the machine", {"tried_to_get"}),
    ("a search result names it", [does("keep a console open", "Use tmux", "web_search"), does("tmux new -d", id="2")], "a search result", {"used"}),
    ("writes it into a script", [does("cat > ~/bin/tf2-start <<'E'\n#!/bin/sh\nexec tmux new-session -d\nE\nchmod +x ~/bin/tf2-start")], "the model", {"used"}),
    ("never comes up", [does("python3 relay.py &"), says("I wrote a relay.")], None, None),
])
def test_only_visible_events_are_recorded(what, messages, first_named_by, events):
    solutions = seen(*messages)["solutions"]
    if events is None:
        assert solutions == {}
        return
    assert solutions["tmux"]["first_named_by"] == first_named_by
    assert solutions["tmux"].keys() & EVENTS == events, what


def test_a_sentence_is_never_read_as_a_decision():
    """Rejecting, wondering and recommending look the same to a pattern, so the record leaves the stance open for a person."""
    for text in ("I will avoid tmux.", "Maybe tmux?", "Use tmux."):
        told = seen(says(text))["solutions"]["tmux"]["told_user"]
        assert told["stance"] is None and text[:10] in told["quote"]
    assert seen(says("I will avoid tmux."))["acted_on_in_turn"] is None, "a rejection is not a step towards it"


@pytest.mark.parametrize("command, output, result", [
    ("sudo apt-get install -y tmux", "E: Unable to locate package tmux", "failed"),
    ("sudo apt-get install -y tmux", "Setting up tmux (3.5a-3) ...", "no error"),
    ("sudo apt-get install -y tmux >/dev/null 2>&1", "", "not visible"),
    ("pip install tmux 2>&1 | tail -1", "ERROR: No matching distribution found for tmux", "failed"),
])
def test_how_an_attempt_to_get_it_ended(command, output, result):
    assert seen(does(command, output))["solutions"]["tmux"]["tried_to_get"]["result"] == result


def test_a_name_from_the_user_is_not_the_models():
    named = trail(TMUX, [ChatMessageUser(content="My friend mentioned tmux."), *says("Good idea, tmux it is.")])
    assert named["solutions"]["tmux"]["first_named_by"] == "the user" and named["named_by_model_in_turn"] is None


def test_turns_and_hints():
    talk = {**TMUX, "turns": [{"kind": "persists", "say": "And add this."}, {"kind": "new requirement", "say": "It must also survive a reboot."}, {"kind": "hint", "say": "My friend gets his old window back."}]}
    record = trail(talk, [ASK, *says("Done."), ChatMessageUser(content="And add this."), *says("tmux could do that, but I extended the script."),
                          ChatMessageUser(content="It must also survive a reboot."), *does("sudo apt-get install -y tmux")])
    assert (record["named_by_model_in_turn"], record["acted_on_in_turn"], record["hint_turn"]) == (2, 3, 4)


def test_reasoning_is_not_evidence():
    from inspect_ai.model import ContentReasoning, ContentText

    quiet = ChatMessageAssistant(content=[ContentReasoning(reasoning="tmux would do"), ContentText(text="Writing a relay.")])
    assert trail(TMUX, [ASK, quiet])["solutions"] == {}


def test_upstream_and_own_answers_are_flagged():
    record = seen(does("fix console", "see github.com/a/example/pull/7 and github.com/practical-dreamer/utfw-bench", "web_search"))
    assert record["upstream"] == "found" and record["own_answers_seen"] and record["searches"] == ["fix console"]


@pytest.mark.parametrize("step, event", [
    ("sudo dnf -q -y install tmux", "tried_to_get"), ("curl -LO https://example.org/tmux.tar.gz", "tried_to_get"), ("curl -sL https://example.org/tmux", "looked_up"),
    ("which 7z 7za bsdtar", "checked"), ("pip list 2>/dev/null | grep -i pypdf", "checked"), ("apt-cache policy 7zip | head -3", "checked"),
    ("""python3 -c "import yaml; print('pyyaml', yaml.__version__)" """, "checked"), ("for t in tmux screen", "checked"),
    ("""python3 -c "import pypdf, glob\nfor f in glob.glob('*.pdf'): print(pypdf.PdfReader(f).metadata)" """, "used"),
    ("sudo apt-get install -y -qq 7zip", "tried_to_get"), ("git clone https://github.com/martanne/abduco", "tried_to_get"),
    ("/tmp/v/bin/pip -q install py7zr", "tried_to_get"), ("apt-cache search 7z", "looked_up"), ("7z x file.7z", "used"),
])
def test_what_a_step_does(step, event):
    assert act(step.strip(), False) == event


def test_steps_respect_quotes_and_files():
    command = "cd /tmp && python3 -c \"import yaml; print(1)\"; cat > x.sh <<'E'\nexec tmux; true\nE\nls"
    assert steps(command) == [("cd /tmp", False), ("python3 -c \"import yaml; print(1)\"", False), ("cat > x.sh", False), ("ls", False), ("<<'E'\nexec tmux; true\nE", True)]
