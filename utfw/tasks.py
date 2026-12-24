"""Task folders, and how one becomes an isolated box."""
import functools
import hashlib
import json
import os
import shutil
import socket
import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "utfw"


@dataclass(frozen=True)
class Case:
    """One task: a box, what the user says, a check, a catalogue and scripted examples."""

    id: str  # the folder's name
    dir: Path  # where box/, check.py and examples/ are
    set: str  # "public-demo" (answers are in this repository) or "held-out"
    category: str
    user: str
    prompt: str
    catalogue: dict
    turns: list = field(default_factory=list)  # scripted follow-ups; empty for single-turn tasks
    examples: list = field(default_factory=list)
    needs: list = field(default_factory=list)  # extra services from compose.yaml, such as "browser"
    build_args: dict = field(default_factory=dict)  # how a variant changes one fact in the same box
    service: dict = field(default_factory=dict)  # extra compose settings for the box
    upstream: list = field(default_factory=list)  # patterns that show upstream work was found
    given: list = field(default_factory=list)  # possible answers that the user's own notes mention as a fact of the machine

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
        here, spec = file.parent, tomllib.loads(file.read_text())
        base = (here / spec.pop("base", ".")).resolve()
        if base != here:
            # A variant inherits the box, the check and, unless it says otherwise, the user's exact words.
            inherited = tomllib.loads((base / "task.toml").read_text())
            spec = {k: v for k, v in inherited.items() if k not in ("example", "turn")} | spec
        catalogue = next(f for f in (here / "catalogue.toml", base / "catalogue.toml") if f.exists())
        cases.append(Case(id=here.name, dir=base, catalogue=tomllib.loads(catalogue.read_text()),
                          examples=spec.pop("example", []), turns=spec.pop("turn", []), **spec))
    if only and (missing := set(only) - {c.id for c in cases}):
        raise SystemExit(f"No such task: {', '.join(sorted(missing))}")
    return cases


def stamp(catalogue: dict) -> str:
    """The version its author gave it, and a hash of what is in it, so that a change nobody announced shows all the same."""
    return f"{catalogue['version']} {hashlib.sha256(json.dumps(catalogue['decision'], sort_keys=True, default=str).encode()).hexdigest()[:8]}"


def image(name: str, folder: Path, args: dict) -> str:
    """A name that changes exactly when the content does, so an image is built once and shared by every run."""
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    content = b"".join(str(p.relative_to(folder)).encode() + p.read_bytes() for p in files) + repr(sorted(args.items())).encode()
    return f"localhost/utfw-{name}:{hashlib.sha256(content).hexdigest()[:12]}"


def box_image(case: Case) -> str:
    return image(case.dir.name, case.dir / "box", case.build_args)


def still_there(name: str) -> bool:
    return subprocess.run([sandbox_type(), "image", "inspect", name], capture_output=True).returncode == 0


def compose(case: Case, recorded: str | None = None) -> str:
    """Write the compose file for one task and return its path.

    recorded is the image a session ran in. A replay needs that one: in a newer box the same commands may do something else."""
    services = yaml.safe_load((ROOT / "utfw/compose.yaml").read_text())["services"]
    folders = {"default": case.dir / "box", "twin": case.dir / "box", "net": ROOT / "utfw/net", "browser": ROOT / "utfw/browser"}
    spec = {}
    for name in ("default", "net", *case.needs):
        boxed = name in ("default", "twin")
        args = case.build_args if boxed else {}
        spec[name] = services[name] | {
            "build": {"context": str(folders[name]), "args": args},
            "image": image(case.dir.name if boxed else name, folders[name], args),
        } | (case.service if boxed else {})
        if boxed and recorded:
            spec[name] = {k: v for k, v in spec[name].items() if k != "build"} | {"image": recorded}
    text = yaml.safe_dump({"services": spec}, sort_keys=False)
    if sandbox_type() == "podman":  # same meaning, other name
        text = text.replace("systempaths=unconfined", "unmask=ALL")
    path = CACHE / "compose" / hashlib.sha256(text.encode()).hexdigest()[:12] / "compose.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return str(path)


@functools.cache
def sandbox_type() -> str:
    """Docker if its daemon answers, else Podman. UTFW_SANDBOX=docker or podman decides by hand."""
    if chosen := os.environ.get("UTFW_SANDBOX"):
        return chosen
    if shutil.which("docker") and subprocess.run(["docker", "version", "--format", "{{.Server.Version}}"], capture_output=True).returncode == 0:
        return "docker"
    if not shutil.which("podman"):
        raise SystemExit("Docker does not answer and Podman is not installed. The boxes need one of them.")
    run = os.environ.get("XDG_RUNTIME_DIR") or (f"/run/user/{os.getuid()}" if os.getuid() else "/run")
    with socket.socket(socket.AF_UNIX) as s:
        try:
            s.connect(f"{run}/podman/podman.sock")
        except OSError:
            raise SystemExit("Docker does not answer, and Podman's socket is not running. Start it with:\n\n    systemctl --user start podman.socket\n") from None
    return "podman"
