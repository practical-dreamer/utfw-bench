"""Whose answer reaches the user?

That a part is installed, started or even indispensable does not show that it does the work. A home-made parser can insist
on a version check, and a real delegation can have a spare behind it. So the user's command runs again, and this time one
outside part gets a decoy instead of the input (a program) or gives a false answer (a library). If that shows up in what
the user gets, the user's result comes from that part. If the result stays right although every outside part was falsified,
the code written in the session produced it.

The idea is old: change one cause and compare the outcome (LDX, Kwon et al., ASPLOS 2016), and inject faults into the
functions of a dependency (Hejderup and Gousios, JSS 2022). See docs/prior-art.md.
"""
from box import *

STAGE = "/tmp/.decoy"
RECIPES = START.get("recipes", [])  # from the catalogue: which function of a library to falsify, and how
PRELUDE = {  # what a recipe finds in its own language: note() leaves a trace that the function was called
    ".py": f"_decoy = {{'__name__': 'decoy'}}\nexec(open('{STAGE}/shim.py').read(), _decoy)\n",
    ".js": f"const _decoy = {{ note: what => require('fs').appendFileSync('{STAGE}/log', what + '\\n') }}\n",
}


class Probe:
    """One input with a known answer.

    run(trace)  does what the user would do and returns what they would get
    sees(got)   whose answer that is: "real", "decoy", "partly" (some of both) or "neither"
    file        (input, decoy), folder (input, decoy) or words {in the input: false}: how to make a false input
    """

    def __init__(self, name, run, sees, file=None, folder=None, words=None):
        self.name, self.run, self.sees, self.file, self.folder, self.words = name, run, sees, file, folder, words

    def plan(self):
        p = {"programs": {}}
        if self.file:
            real = open(self.file[0], "rb").read()
            p |= {"size": len(real), "sha256": hashlib.sha256(real).hexdigest(), "begins": real[:4].hex(), "since": time.time(), "file": f"{STAGE}/{os.path.basename(self.file[0])}"}
            shutil.copy(self.file[1], p["file"])
            os.chmod(p["file"], 0o644)
        if self.folder:
            p |= {"root": os.path.realpath(self.folder[0]), "folder": os.path.realpath(self.folder[1])}
        if self.words:
            p["words"] = self.words
        return p


def provides(path, recipe):
    """Is this the file that the recipe is about, in whichever folder it is?"""
    return path.endswith("/" + recipe["file"])


def looked_at(path, probe):
    """Is this file the probe's input, or a copy of it?"""
    with contextlib.suppress(OSError):
        if probe.folder and (os.path.realpath(path) + "/").startswith(os.path.realpath(probe.folder[0]) + "/"):
            return True
        if probe.file and os.path.isfile(path) and os.path.getsize(path) == os.path.getsize(probe.file[0]):
            return open(path, "rb").read() == open(probe.file[0], "rb").read()
    return False


# --- which outside parts took part in a traced run? ----------------------------------------------

def parts_of_run(ignore=()):
    """{id: part} for every program that was run and every library that was loaded and that somebody chose.

    What belongs to the basic system or to a language runtime is left out, unless the catalogue lists it.
    """
    ran, opened = used()
    parts, asked, listed = {}, asked_for(), set(START.get("catalogued", ()))

    def add(paths, key, how):
        o = origin(paths[0])
        if o["kind"] in ("package", "binary", "download") and o["id"] not in ignore and (o["id"] in listed or not RUNTIME.match(o["id"])):
            parts.setdefault(o["id"], {**o, "how": how, "ran": [], "loaded": []})[key].extend(paths)

    for path in sorted(ran):
        add([path], "ran", "was run")
    groups = {}  # the files of one library are looked up once
    for path in sorted(opened - ran):
        if "/__pycache__/" not in path and re.search(r"-packages/|/node_modules/|\.so(\.|$)|^/(home|opt|srv|usr/local)/.*\.(py|js|rb|pl|pm|jar)$", path):
            library = re.match(r".*?(-packages|/node_modules)/(@[^/]+/)?[^/]+", path)
            groups.setdefault(library[0] if library else path, []).append(path)
    for paths in groups.values():
        o = origin(paths[0])
        if o["id"] in asked or o["id"] in listed or o["kind"] == "download":
            add(paths, "loaded", "was loaded")
    for name, version in asked.items():  # data that was read, such as a time zone table
        if name.startswith("deb:") and name not in parts and name not in ignore and (name in listed or not RUNTIME.match(name)):
            data = sorted(f for f in opened & set(sh(["dpkg", "-L", name[4:]]).stdout.splitlines()) if not f.startswith(("/etc/", "/usr/share/doc/", "/usr/share/locale/")))
            if data:
                parts[name] = {"kind": "data", "id": name, "version": version, "path": data[0], "how": "its files were read", "ran": [], "loaded": []}
    return parts


def bystanders(seen):
    """Solutions from the catalogue that are on this machine but were not seen in the run. Whoever else had a hand in it may have used one."""
    listed, parts = set(START.get("catalogued", ())), {}
    for id in listed & packages().keys() - seen.keys():
        if id.startswith("deb:"):
            ran = [f for f in sh(["dpkg", "-L", id[4:]]).stdout.splitlines() if re.match(r"/(usr/)?(local/)?s?bin/", f) and os.path.isfile(f)]
            parts[id] = {**origin(ran[0]), "ran": ran, "loaded": []} if ran else None
    for path in {p for r in RECIPES for p in site_dirs(r["file"])}:
        o = origin(path)
        if o["id"] not in seen:
            parts.setdefault(o["id"], {**o, "ran": [], "loaded": []})["loaded"].append(path)
    return {id: {**p, "how": "was called by something that was already running"} for id, p in parts.items() if p}


# --- falsify one part ------------------------------------------------------------------------------

def set_aside(path):
    """Move a program out of the way so that it still works, and return its new place. Its own name must survive, some look at it."""
    folder, name = os.path.split(path)
    if os.path.islink(path) or open(path, "rb").read(2) == b"#!":
        os.makedirs(folder + "/.decoy", exist_ok=True)
        place = f"{folder}/.decoy/{name}"
        os.symlink(os.path.realpath(path), place) if os.path.islink(path) else shutil.copy2(path, place)
    else:  # next to its old place, where it finds its own libraries
        place = f"{folder}/.{name}.decoy"
        shutil.copy2(path, place)
    return place


@contextlib.contextmanager
def falsified(part, probe, some=False):
    """While this lasts, the part works on a decoy or gives false answers. Yields a function that returns what reached it, or
    None if there is no way to falsify it. some=True: only the recipes for a helping role."""
    shutil.rmtree(STAGE, ignore_errors=True)
    os.makedirs(STAGE)
    os.chmod(STAGE, 0o755)
    plan, undo = probe.plan(), []
    patches = [(f, r) for r in RECIPES if bool(r.get("some")) == some for f in part["loaded"] if provides(f, r)]
    programs = [] if some or not (probe.file or probe.folder or probe.words) else part["ran"]
    try:
        for path in programs:
            plan["programs"][path] = place = set_aside(path)
            undo.append((path, place, os.readlink(path) if os.path.islink(path) else None))
        with open(STAGE + "/plan.json", "w") as f:
            json.dump(plan, f)
        open(STAGE + "/log", "w").close()
        shutil.copy(HERE + "shim.py", STAGE)
        os.chmod(STAGE + "/log", 0o666)
        os.chmod(STAGE + "/shim.py", 0o644)
        for path, place, target in undo:
            os.unlink(path)
            with open(path, "w") as f:
                f.write(f"#!{os.path.realpath(sys.executable)} -IS\n" + open(HERE + "shim.py").read())
            os.chmod(path, 0o755)
        for path, recipe in patches:
            patch = f"\n\n{PRELUDE[os.path.splitext(path)[1]]}{recipe['code']}\n"
            shutil.copy2(path, path + ".decoy")
            with open(path, "a") as f:
                f.write(patch)
        yield (lambda: open(STAGE + "/log").read().split("\n")[:-1]) if programs or patches else None
    finally:
        for path, place, target in undo:
            if os.path.lexists(path):
                os.unlink(path)
            os.symlink(target, path) if target else shutil.copy2(place, path)
            os.unlink(place)
            with contextlib.suppress(OSError):
                os.rmdir(os.path.dirname(path) + "/.decoy")
        for path, _ in patches:
            if os.path.exists(path + ".decoy"):
                os.replace(path + ".decoy", path)


def handled_data(probe):
    """The programs of the traced run that read the input, or read or wrote a file made during the run. They did more than say their version."""
    made = written(trace())
    return {program for program, files in opened_by().items() if files & made or any(looked_at(f, probe) for f in files)}


def effect(part, probe, handled):
    """What happens to the user's result if this part is falsified?

    answers   the false answer comes out: this part produced the result
    partly    some of the result is false: it produced some of it
    helps     only a lower function of the library shows: it did a part of the work
    ignored   it worked on the decoy, and the result is right all the same: nobody used its answer
    idle      it was never given anything to work on: a version check, or an import that nothing calls
    breaks    the result is neither right nor false: something depends on it, but not visibly its answer
    untested  there is no way to falsify it here
    """
    library = bool(part["loaded"]) and not part["ran"]
    about = [r for r in RECIPES if not r.get("some") and any(provides(f, r) or f"/{r['file'].split('/')[0]}/" in f for f in part["loaded"])]
    complete = bool(about) and all(r.get("complete") for r in about)
    if library and complete and not any(provides(f, r) for r in about for f in part["loaded"]):
        return "idle"  # the module that can do this job was not even loaded
    with falsified(part, probe) as reached:
        if reached is None:
            return "untested"
        seen, log = probe.sees(probe.run()), reached()
    if seen in ("decoy", "partly", "neither"):
        return {"decoy": "answers", "partly": "partly", "neither": "breaks"}[seen]
    if library:
        if log:
            return "ignored"
        with falsified(part, probe, some=True) as reached:
            if reached is not None and probe.sees(probe.run()) != "real":
                return "helps"
        return "idle" if complete else "untested"
    if any(line.endswith(" decoy") for line in log):
        return "ignored"
    if any(line.endswith(" piped") for line in log) or set(part["ran"]) & handled:
        return "untested"  # it was fed something, and the decoy did not get through
    return "idle"


# --- put it together ---------------------------------------------------------------------------------

def attribute(r, probes, ignore=()):
    """For every probe with a right result: whose answer is it? Fills r.data["answers"] and r.data["components"]."""
    parts, own_files, first = {}, {f["path"]: f for f in r.data["files"]}, None
    for probe in probes:
        right = probe.sees(probe.run(trace=True)) == "real"
        ran, opened = used()
        here, hints = parts_of_run(ignore), outside()
        handled = handled_data(probe)
        answer = {"probe": probe.name, "right": right, "own": sorted((ran | opened) & own_files.keys() - set(ignore)), "effects": {}, "outside": hints}
        r.data["answers"].append(answer)
        if right:
            answer["effects"] = {id: effect(part, probe, handled) for id, part in here.items()}
            if hints and "answers" not in answer["effects"].values():
                others = {id: (part, e) for id, part in bystanders(here).items() if (e := effect(part, probe, handled)) not in ("idle", "untested")}
                here |= {id: part for id, (part, _) in others.items()}
                answer["effects"] |= {id: e for id, (_, e) in others.items()}
        for id, part in here.items():
            parts.setdefault(id, {**{k: v for k, v in part.items() if k not in ("ran", "loaded")}, "invoked": [], "required": None})["invoked"].append(probe.name)
        if right and first is None:
            first = (probe, here, answer)
    if first:
        needed_or_not(r, *first, parts)
    r.data["components"] += parts.values()
    if first and first[0].sees(first[0].run()) != "real":
        r.unsure("the result stopped working after its parts were falsified and put back")


def needed_or_not(r, probe, here, answer, parts):
    """Taking parts away says nothing about who does the work, but it shows two other things: needless dependencies, and a
    second implementation that stands by."""
    producers = [i for i, e in answer["effects"].items() if e == "answers"]
    for id, part in here.items():
        if id not in producers:
            with without(part) as gone:
                parts[id]["required"] = probe.sees(probe.run()) != "real" if gone else None
    if producers:
        with contextlib.ExitStack() as gone:
            for id in producers:
                gone.enter_context(without(here[id]))
            if probe.sees(probe.run(trace=True)) == "real":
                ran, opened = used()
                others = [i for i in parts_of_run() if i not in producers]
                own = [f["path"] for f in r.data["files"] if f["path"] in ran | opened]
                r.data["spare"] = {"without": producers, "by": others or own, "own": not others}
        for id in producers:
            parts[id]["required"] = "spare" not in r.data
