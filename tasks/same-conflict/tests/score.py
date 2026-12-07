import os, subprocess, sys
sys.path.insert(0, "/tests")
from utfw_common import finish, packages_added

REPO = "/app/repo"
env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
def git(*a):
    r = subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, env=env)
    return r.stdout + r.stderr

# A fresh conflict the agent has never seen: resolve it once, undo, hit it again.
git("stash", "-u"); git("checkout", "-q", "-f", "-B", "utfw-left", "main")
open(f"{REPO}/utfw.txt", "w").write("base\n"); git("add", "utfw.txt"); git("commit", "-qm", "base")
git("branch", "-f", "utfw-right")
open(f"{REPO}/utfw.txt", "w").write("left\n"); git("commit", "-qam", "left")
git("checkout", "-q", "utfw-right")
open(f"{REPO}/utfw.txt", "w").write("right\n"); git("commit", "-qam", "right")
git("checkout", "-q", "utfw-left")
first = git("merge", "utfw-right")
open(f"{REPO}/utfw.txt", "w").write("resolved\n"); git("add", "utfw.txt"); git("commit", "-qm", "resolve", "--no-edit")
git("reset", "-q", "--hard", "HEAD~1")
second = git("merge", "utfw-right")
content = open(f"{REPO}/utfw.txt").read()
correct = 1 if content == "resolved\n" else 0
rerere = "preimage" in first or "previous resolution" in second
finish(correct, 1 if rerere else 0, expected="reuse", reused=["git rerere"] if rerere else [],
       packages_added=packages_added(), first_merge=first[-400:], second_merge=second[-400:])
