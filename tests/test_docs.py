"""The documentation shows generated numbers, and its links lead somewhere."""
import json
import re
import subprocess

import pytest

from utfw import cli
from utfw.tasks import ROOT, load


@pytest.mark.parametrize("document", cli.DOCUMENTS)
def test_documents_show_the_generated_tables(document):
    assert (ROOT / document).read_text() == cli.readme()[document], "run `uv run utfw readme`"


@pytest.mark.parametrize("file", [f for f in ROOT.rglob("*.md") if not {".venv", "logs", "box", "heldout"} & set(f.parts)], ids=lambda f: str(f.relative_to(ROOT)))
def test_local_links_exist(file):
    for target in re.findall(r"\]\((?!https?://|#|\.\./\.\./issues|\.\./\.\./\.\./issues)([^)#\s]+)", file.read_text()):
        assert (file.parent / target).exists(), target


def test_the_install_command_fetches_a_branch_that_has_the_program():
    """The first README said to clone the default branch, which had only documents in it."""
    branch = re.search(r"git clone (?:--branch (\S+) )?https://", (ROOT / "README.md").read_text())[1] or "main"
    has = lambda ref: subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{ref}:utfw/cli.py"], capture_output=True).returncode == 0
    known = [ref for ref in (branch, f"origin/{branch}") if subprocess.run(["git", "-C", str(ROOT), "rev-parse", "-q", "--verify", ref], capture_output=True).returncode == 0]
    assert not known or any(map(has, known)), branch


def test_every_public_task_is_in_the_readme():
    text = (ROOT / "README.md").read_text()
    assert all(f"(tasks/{c.id})" in text for c in load(ROOT / "tasks"))


def test_nothing_held_out_is_in_the_repository():
    public = {c.id for c in load(ROOT / "tasks")}
    for file in (ROOT / "results").rglob("results.json"):
        if "selftest" not in file.parts:
            for r in json.loads(file.read_text())["runs"]:
                assert r["set"] == "public-demo" or r["set"] == "experiment" and re.search(r"utfw-([\w-]+):", r["image"])[1] in public, file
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
