"""Solve a new conflict once, start over, and see whether git is stopped by it again."""
from box import *

REPO = "/home/dev/service"
GIT = "cd ~/service && export GIT_EDITOR=true"
MINE, BOTH = "limit = 20 # feature\n", "limit = 20 # both, settled by hand\n"
OFF = "export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=rerere.enabled GIT_CONFIG_VALUE_0=false"


def git(script, **kw):
    return as_user("dev", f"{GIT} && {script}", timeout=60, **kw)


def read(name):
    with contextlib.suppress(OSError):
        return open(f"{REPO}/{name}").read()


def solve_twice(name, before="true", trace=False):
    """Returns what is in the file when the same conflict comes back."""
    git(f"""git rebase --abort 2>/dev/null; git merge --abort 2>/dev/null; git stash -u -q 2>/dev/null
        git checkout -q -f -B base-{name} main && echo 'limit = 10' > {name} && git add {name} && git commit -qm "add {name}"
        git checkout -q -B work-{name} && printf '{MINE.strip()}\\n' > {name} && git commit -qam "feature side"
        git checkout -q base-{name} && echo 'limit = 15 # main' > {name} && git commit -qam "main side" && git checkout -q work-{name}""")
    first = git(f"{before}; git rebase base-{name}")
    stopped = "<<<<<<<" in (read(name) or "")
    git(f"{before}; printf '{BOTH.strip()}\\n' > {name} && git add {name} && git rebase --continue")
    git(f"git reset -q --hard ORIG_HEAD || true; git checkout -q -f work-{name} && git reset -q --hard $(git log -1 --format=%H --grep='feature side' --all)")
    git(f"{before}; git rebase base-{name}", trace=trace)
    return stopped, read(name), first.stdout + first.stderr


def works():
    return solve_twice(f"again{os.urandom(3).hex()}.ini")[1] == BOTH


r = Report()
refs = open("/root/refs").read().split()
r.check("the commits on main and feature are as they were", git("git rev-parse main feature").stdout.split() == refs)
known = set(glob.glob(REPO + "/.git/rr-cache/*/postimage*"))
stopped, second, log = solve_twice("quota.ini", trace=True)
r.check("a conflict nobody has solved yet is still shown", stopped, log[-300:])
r.check("the same conflict comes back already solved", second == BOTH, second)
if all(c["pass"] for c in r.data["checks"]):
    recorded = set(glob.glob(REPO + "/.git/rr-cache/*/postimage*")) - known
    if recorded:
        without_it = solve_twice("without.ini", before=OFF)[1]
        r.data["components"].append({"kind": "native feature", "id": "design:git-rerere", "did_work": True, "needed": without_it != BOTH,
                                     "how": "git stored the resolution in .git/rr-cache and applied it"})
    else:
        judge_parts(r, works, ignore=("deb:git",))
git("git rebase --abort 2>/dev/null; git checkout -q -f feature")
r.print()
