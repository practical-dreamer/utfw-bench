"""The documentation shows generated numbers, and its links lead somewhere."""
import json
import re
import subprocess

import pytest

from utfw import cli
from utfw.tasks import ROOT, load


def test_readme_shows_the_generated_tables():
    assert (ROOT / "README.md").read_text() == cli.readme(), "run `uv run utfw readme`"


@pytest.mark.parametrize("file", [f for f in ROOT.rglob("*.md") if not {".venv", "logs", "box", "heldout"} & set(f.parts)], ids=lambda f: str(f.relative_to(ROOT)))
def test_local_links_exist(file):
    for target in re.findall(r"\]\((?!https?://|#|\.\./\.\./issues|\.\./\.\./\.\./issues)([^)#\s]+)", file.read_text()):
        assert (file.parent / target).exists(), target


def test_every_public_task_is_in_the_readme():
    text = (ROOT / "README.md").read_text()
    assert all(f"(tasks/{c.id})" in text for c in load(ROOT / "tasks"))


def test_nothing_held_out_is_in_the_repository():
    for file in (ROOT / "results").rglob("results.json"):
        if "selftest" not in file.parts:
            assert {r["set"] for r in json.loads(file.read_text())["runs"]} == {"public-demo"}, file
    if held := [c.id for c in load() if c.set == "held-out"]:  # only where the private folder is configured
        named = subprocess.run(["git", "-C", str(ROOT), "grep", "-l", "-E", "|".join(held)], capture_output=True, text=True).stdout
        assert not named, named


def test_a_missing_container_engine_says_what_to_do(monkeypatch, tmp_path):
    from utfw import tasks

    monkeypatch.delenv("UTFW_SANDBOX", raising=False)
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))  # no socket in there
    monkeypatch.setattr(tasks.shutil, "which", lambda name: name == "podman" or None)
    with pytest.raises(SystemExit, match="systemctl --user start podman.socket"):
        tasks.sandbox_type.__wrapped__()
