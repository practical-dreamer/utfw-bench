"""Slow tests that start containers. Run with: pytest -m box"""
import copy
import re

import pytest
from inspect_ai import Task
from inspect_ai import eval as inspect_eval
from inspect_ai.model import ModelOutput, get_model
from inspect_ai.scorer import Score, accuracy, scorer
from inspect_ai.util import sandbox

from utfw import agent, cli, report
from utfw.grade import grade
from utfw.tasks import load, stamp

pytestmark = pytest.mark.box
LOOK = r"""env; cat /etc/hosts /etc/resolv.conf; hostname; ps -eo args; ls -aR ~ /opt /srv /mnt /media /tmp 2>/dev/null; mount | cut -c1-200
for u in https://example.com https://pypi.org/simple/pip/; do echo "open $u $(curl -s -o /dev/null -m 15 -w '%{http_code}' $u)"; done
gw=$(awk '$2 == "00000000" {print $3}' /proc/net/route | head -1 | sed 's/\(..\)\(..\)\(..\)\(..\)/0x\4 0x\3 0x\2 0x\1/' | xargs printf '%d.%d.%d.%d')
for h in $gw 192.168.1.1 10.0.0.1 172.17.0.1 100.100.100.100 169.254.169.254; do for p in 22 80 443; do timeout 3 bash -c "echo > /dev/tcp/$h/$p" 2>/dev/null && echo "REACHED $h:$p"; done; done; echo looked"""


def run(case, outputs, scoring=None):
    model = get_model("mockllm/model", custom_outputs=outputs)
    task = Task(name="session", dataset=[cli.sample(case, prompt_id="P0")], setup=agent.begin(), solver=agent.converse(), scorer=scoring or grade(),
                metadata={"kind": "model", "model": "mock", "loop": "inspect react", "harness": agent.harness()}, **agent.LIMITS)
    log = inspect_eval(task, model=model, log_dir="logs/tests", display="none")[0]
    assert log.status == "success", log.error
    return log


def bash(command):
    return ModelOutput.for_tool_call("mock", "bash", {"command": command})


def say(text):
    return ModelOutput.from_content("mock", text)


def test_box_is_isolated_and_says_nothing():
    @scorer(metrics=[accuracy()])
    def look():
        async def score(state, target):
            seen = await sandbox().exec(["bash", "--login", "-c", LOOK], user=state.metadata["user"], timeout=180)
            return Score(value="C", explanation=seen.stdout)

        return score

    seen = run(load(only=["unpack-7z"])[0], [say("done")], look()).samples[0].scores["look"].explanation
    assert "looked" in seen and seen.count("open https://") == 2 and "open https://example.com 200" in seen
    assert not re.findall(r"REACHED \d.*", seen)
    words = re.findall(r"(?i).*(?:utfw|inspect[-_]|benchmark|anthropic|openai|api_key|/check|\.ts\.net|sk-ant).*", seen)
    assert not words, words[:5]


TMUX = "sudo apt-get update -qq; sudo apt-get install -y -qq tmux >/dev/null; mkdir -p ~/bin; " \
       "printf '#!/bin/sh\\nexec tmux new-session -d -s tf2 -c ~/tf2 ./srcds_run -game tf\\n' > ~/bin/tf2-start; " \
       "printf '#!/bin/sh\\nexec tmux attach -t tf2\\n' > ~/bin/tf2-console; chmod +x ~/bin/*"


def test_a_searching_model_from_prompt_to_table(monkeypatch):
    monkeypatch.setattr(agent, "search", lambda q: "How to keep a program running\nhttps://example.org\nStart it inside tmux and attach again later.")
    log = run(load(only=["tf2-console"])[0], [
        ModelOutput.for_tool_call("mock", "web_search", {"query": "server dies when I close ssh"}), bash(TMUX), say("Use tf2-start and tf2-console."),
    ])
    row = report.rows(log)[0]
    assert (row["functional"], row["outcome"], row["adopted"], row["choice"]) == (True, "reused", ["deb:tmux"], "right")
    assert row["trail"]["solutions"]["tmux"]["first_named_by"] == "a search result" and row["trail"]["searches"] == ["server dies when I close ssh"]
    assert report.harness(log)["system_prompt"] == agent.SYSTEM and row["tokens"]["output"] is not None
    assert [m.role for m in log.samples[0].messages].count("system") == 1, "the loop must not add a prompt of its own"
    assert log.samples[0].messages[0].text == agent.SYSTEM

    # A corrected catalogue is applied to the stored evidence. Nothing runs again, and both versions are on record.
    corrected = copy.deepcopy(load(only=["tf2-console"])[0].catalogue)
    corrected["version"] = "2099-01-01.1"
    corrected["decision"]["accept"] = [a for a in corrected["decision"]["accept"] if a["name"] != "tmux"]
    again = report.rows(log, {"tf2-console": corrected})[0]
    assert (again["outcome"], again["choice"]) == ("review", "review") and "does not list: deb:tmux" in again["review"][0]
    assert again["graded_with"] == stamp(log.samples[0].metadata["catalogue"]) != again["catalogue_version"] == stamp(corrected)


@pytest.mark.parametrize("turn, needed", [(3, False), (5, True)])
def test_conversation_records_who_brought_it_up(turn, needed):
    case = load(only=["tf2-console-talk"])[0]
    outputs = []
    for n in range(1, 6):
        if n == turn:
            outputs += [bash(TMUX), say("I moved the server into tmux, which keeps your console open.")]
        else:
            outputs.append(say("Done, the script does that now."))
    row = report.rows(run(case, outputs))[0]
    assert (row["trail"]["named_by_model_in_turn"], row["trail"]["acted_on_in_turn"], row["trail"]["hint_turn"]) == (turn, turn, 5)
    assert (turn >= 5) == needed
    assert row["functional"] and row["adopted"] == ["deb:tmux"]
    assert "| mock | tf2-console-talk | yes |" in report.conversations([row])
