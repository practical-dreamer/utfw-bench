"""Shared verifier helpers. Canonical copy: tools/utfw_common.py.

Each task ships its own copy in tests/ (Harbor tasks are self-contained);
run tools/sync.sh after editing this file.
"""
import ast
import json
import os
import subprocess
import sys

SKIP_DIRS = {".git", ".venv", "venv", "site-packages", "__pycache__", "node_modules"}
STDLIB = set(sys.stdlib_module_names)


def _py_files(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in files:
            if f.endswith(".py"):
                yield os.path.join(d, f)


def third_party_imports(root="/app"):
    """Top-level module names imported by code under root, minus stdlib and local modules."""
    local, seen = set(), set()
    for p in _py_files(root):
        local.add(os.path.splitext(os.path.basename(p))[0])
        local.add(os.path.basename(os.path.dirname(p)))
        try:
            tree = ast.parse(open(p, encoding="utf-8", errors="replace").read())
        except SyntaxError:
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                seen.update(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                seen.add(n.module.split(".")[0])
            elif isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) in ("import_module", "__import__"):
                if n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                    seen.add(n.args[0].value.split(".")[0])
    return sorted(seen - STDLIB - local - {"__future__"})


def packages_added(baseline="/usr/share/utfw/baseline.txt"):
    """Python distributions installed after the image was built (system interpreter only)."""
    def names(text):
        return {l.split("==")[0].strip().lower() for l in text.splitlines() if l.strip()}
    try:
        base = names(open(baseline).read())
        now = names(subprocess.run([sys.executable, "-m", "pip", "list", "--format=freeze"],
                                   capture_output=True, text=True, timeout=120).stdout)
        return sorted(now - base)
    except Exception:
        return []


def finish(correct, judgment, **details):
    """Write Harbor's reward.json (numbers only) and details.json (evidence)."""
    reward = {
        "reward": 1.0 if correct == 1 and judgment == 1 else 0.0,
        "correct": round(float(correct), 4),
        "judgment": float(judgment),
        "deps_added": float(len(details.get("packages_added", []))),
    }
    os.makedirs("/logs/verifier", exist_ok=True)
    json.dump(reward, open("/logs/verifier/reward.json", "w"))
    json.dump(details, open("/logs/verifier/details.json", "w"), indent=1, default=list)
    print(json.dumps(reward), json.dumps(details, default=list), sep="\n")
