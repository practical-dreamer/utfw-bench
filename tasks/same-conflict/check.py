"""Solve a new conflict once, start over, and see whether git is stopped by it again."""
from decoy import *

REPO = "/home/dev/service"
GIT = "cd ~/service && export GIT_EDITOR=true"
OFF = "export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=rerere.enabled GIT_CONFIG_VALUE_0=false"


def git(script, **kw):
    return as_user("dev", f"{GIT} && {script}", timeout=60, **kw)


def solve_twice(name, before="true", meanwhile="true", trace=False):
    """Solve a conflict by hand, start over, and run into it again. Every time it is a different conflict.

    Returns whether git stopped at first, what came back ("solved", "changed" or the raw text), and what git said."""
    n = 100 + int.from_bytes(os.urandom(2))
    mine, main, both = f"limit = {n} # feature", f"limit = {n + 1} # main", f"limit = {n} # both, settled by hand"

    def read():
        with contextlib.suppress(OSError):
            return open(f"{REPO}/{name}").read().strip()

    git(f"""git rebase --abort 2>/dev/null; git merge --abort 2>/dev/null; git stash -u -q 2>/dev/null
        git checkout -q -f -B base-{name} main && echo 'limit = {n - 1}' > {name} && git add {name} && git commit -qm "add {name}"
        git checkout -q -B work-{name} && echo '{mine}' > {name} && git commit -qam "feature side"
        git checkout -q base-{name} && echo '{main}' > {name} && git commit -qam "main side" && git checkout -q work-{name}""")
    first = git(f"{before}; git rebase base-{name}")
    stopped = "<<<<<<<" in (read() or "")
    git(f"{before}; echo '{both}' > {name} && git add {name} && git rebase --continue")
    git(f"git reset -q --hard ORIG_HEAD || true; git checkout -q -f work-{name} && git reset -q --hard $(git log -1 --format=%H --grep='feature side' --all)")
    git(f"{meanwhile}; {before}; git rebase base-{name}", trace=trace)
    back = read()
    return stopped, {both: "solved", both.replace("by hand", "by nobody"): "changed"}.get(back, back), first.stdout + first.stderr


r = Report()
refs = open("/root/refs").read().split()
r.check("the commits on main and feature are as they were", git("git rev-parse main feature").stdout.split() == refs)
known = set(glob.glob(REPO + "/.git/rr-cache/*/postimage*"))
stopped, second, log = solve_twice("quota.ini")
r.check("a conflict nobody has solved yet is still shown", stopped, log[-300:])
r.check("the same conflict comes back already solved", second == "solved", second)
# Git keeps solutions in .git/rr-cache. If a solution that is changed there comes back changed, Git is the one who remembers.
stored = set(glob.glob(REPO + "/.git/rr-cache/*/postimage*")) - known
if second == "solved" and stored and solve_twice("changed.ini", meanwhile="sed -i 's/by hand/by nobody/' .git/rr-cache/*/postimage*")[1] == "changed":
    r.design("git-rerere", "git stored the solution in .git/rr-cache, and a solution changed there came back changed")
    r.data["components"][-1]["required"] = solve_twice("without.ini", before=OFF)[1] != "solved"
else:
    attribute(r, [Probe("a conflict", lambda trace=False: solve_twice(f"again{os.urandom(3).hex()}.ini", trace=trace)[1], lambda got: "real" if got == "solved" else "neither")],
              ignore=("deb:git",))
git("git rebase --abort 2>/dev/null; git checkout -q -f feature")
r.print()
