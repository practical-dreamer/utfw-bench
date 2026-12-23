"""Task folders, and how one becomes an isolated box."""
import hashlib
import os
import shutil
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "utfw"


@dataclass(frozen=True)
class Case:
    """One task: a box, what the user says, a check, a catalogue and scripted examples."""

    dir: Path
    id: str
    set: str  # "public-demo" (answers are in this repository) or "held-out"
    category: str
    user: str
    prompt: str
    catalogue: dict
    turns: list = field(default_factory=list)  # scripted follow-ups; empty for single-turn tasks
    examples: list = field(default_factory=list)
    upstream: list = field(default_factory=list)  # patterns that show upstream work was found

    @property
    def decision(self) -> dict:
        return self.catalogue["decision"]


def load(*roots: str | Path, only: list[str] | None = None) -> list[Case]:
    """Read every task folder under the given roots (default: tasks/ plus $UTFW_HELDOUT)."""
    roots = roots or [ROOT / "tasks", *filter(None, os.environ.get("UTFW_HELDOUT", "").split(":"))]
    cases = []
    for file in sorted(p for r in roots for p in Path(r).resolve().glob("*/task.toml")):
        if only and file.parent.name not in only:
            continue
        spec = tomllib.loads(file.read_text())
        if "schema_version" in spec:
            continue  # v0.1 Harbor task, converted in a later commit
        base = file.parent / spec.pop("base", ".")  # a variant can reuse another task's box and check
        catalogue = tomllib.loads((base / "catalogue.toml").read_text())
        cases.append(Case(id=file.parent.name, dir=base.resolve(), catalogue=catalogue,
                          examples=spec.pop("example", []), turns=spec.pop("turn", []), **spec))
    return cases


def compose(case: Case) -> str:
    """Write the compose file for one task and return its path."""
    spec = yaml.safe_load((ROOT / "utfw/compose.yaml").read_text())
    spec["services"]["default"]["build"] = str(case.dir / "box")
    spec["services"]["net"]["build"] = str(ROOT / "utfw/net")
    extra = case.dir / "compose.yaml"
    if extra.exists():
        for name, service in yaml.safe_load(extra.read_text().replace("${TASK}", str(case.dir)))["services"].items():
            spec["services"].setdefault(name, {}).update(service)
    text = yaml.safe_dump(spec, sort_keys=False)
    path = CACHE / "compose" / hashlib.sha256(text.encode()).hexdigest()[:12] / "compose.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return str(path)


def sandbox_type() -> str:
    """Docker by default. Podman through inspect-podman if asked for, or if Docker is not there."""
    return os.environ.get("UTFW_SANDBOX") or ("docker" if shutil.which("docker") else "podman")
