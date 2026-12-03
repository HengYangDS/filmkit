"""A stand-in chain for the tests of the plan and of `verify`: nodes that read and write small
files below a scratch root, declared as the engine's table declares its own, and run through the
seam as the film's chain runs its commands."""

import os
import time

import filmkit.graph.chain as engine_chain
import filmkit.narration.admission as admission
import filmkit.repository as repository
from filmkit.graph import nodes, opens, places, plan, runs
from filmkit.production import Edition

CODES = ("zh", "en")


def stand_in(name, reads, writes, expected="light", per=nodes.EDITION, stores=()):
    """A node that reads and writes files below the root, each by its name and where the place
    rule puts it, as the engine's owners name theirs through `production.Edition`; `{code}` in a
    file names the edition's own, and a film-wide node's files name none. Its `stores` keep their
    places, as the narration's recordings do."""

    def named(files):
        return lambda e: {
            n: places.resolve(repository.ROOT / f.format(code=e and e.code))
            for n, f in files.items()
        }

    return nodes.Node(
        name, {"default": named(reads)}, named(writes), expected, per=per, stores=stores
    )


TABLE = (
    stand_in("assemble", {"script": "{code}/script.txt"}, {"timeline": "{code}/timeline.json"}),
    stand_in("check-sound", {"timeline": "{code}/timeline.json"}, {"gate": "{code}/gate.json"}),
    stand_in("package-film", {"gate": "{code}/gate.json"}, {"package": "{code}/package.txt"}),
    stand_in(
        "entry",
        {f"timeline_{code}": f"{code}/timeline.json" for code in CODES},
        {"page": "page.html"},
        per=nodes.FILM,
    ),
    stand_in("stage", {"script": "{code}/script.txt"}, {"stage": "{code}/stage.txt"}),
    stand_in("render", {"stage": "{code}/stage.txt"}, {"picture": "{code}/picture"}, "heavy"),
    stand_in("compare", {"picture": "{code}/picture"}, {"compared": "{code}/compared.json"}),
    stand_in(
        "narrate",
        {"script": "{code}/script.txt"},
        {"takes": "{code}/takes.txt"},
        "gpu",
        stores=("takes",),
    ),
)
# A chain whose assemble reads the selection that select writes, as the engine's table has it.
SELECTING = (
    stand_in("select", {"script": "{code}/script.txt"}, {"selected": "{code}/selected.txt"}),
    stand_in("assemble", {"selected": "{code}/selected.txt"}, {"timeline": "{code}/timeline.json"}),
)

# What each stand-in command writes.
WRITES = {
    "assemble": lambda root, code: {
        "timeline": "timeline of "
        + (maybe(root, f"{code}/selected.txt") or read(root, f"{code}/script.txt"))
    },
    "check-sound": lambda root, code: {"gate": "gate of " + read(root, f"{code}/timeline.json")},
    "package-film": lambda root, code: {"package": "package of " + read(root, f"{code}/gate.json")},
    "entry": lambda root, _: {
        "page": "page of " + ", ".join(read(root, f"{code}/timeline.json") for code in CODES)
    },
    "stage": lambda root, code: {"stage": "stage of " + read(root, f"{code}/script.txt")},
    "render": lambda root, code: {"picture": "picture of " + read(root, f"{code}/stage.txt")},
    "compare": lambda root, code: {"compared": "pass for " + read(root, f"{code}/picture")},
    "narrate": lambda root, code: {"takes": "takes of " + read(root, f"{code}/script.txt")},
    "select": lambda root, code: {"selected": "selected of " + read(root, f"{code}/script.txt")},
}


def read(root, name):
    """A file's text, where the place rule puts it."""
    return places.resolve(root / name).read_text()


def maybe(root, name):
    """A file's text where it stands, else nothing: the selection, which not every table has."""
    return read(root, name) if places.resolve(root / name).is_file() else ""


def scratch(root):
    """A film root of both editions' scripts, whose node table is the stand-in one; the table."""
    for code in CODES:
        (root / code).mkdir()
        (root / code / "script.txt").write_text(f"the {code} script")
    return nodes.load(TABLE, CODES)


def ran(name, code="zh", *, refuse=None, whole=True):
    """Run a stand-in command as the chain runs it, after the last one has ended."""
    time.sleep(0.005)
    with runs.run(code, name, whole=whole):
        if refuse:
            raise SystemExit(refuse)
        wrote(name, code)


def run_stand(root, block=lambda run: None, **options):
    """Run the one stand-in node of `conftest.one_node` through the seam: it sets a setting,
    writes out.txt in a phase `work`, then runs `block` with the run."""
    with runs.run("zh", "stand", **options) as run:
        run.settings["count"] = 2
        with run.phase("work"):
            (root / "out.txt").write_text("out")
            # A run that records nothing opens no node's run.
            expected = "stand:zh" if options.get("record", True) else None
            assert os.environ.get(opens.NODE) == expected
        block(run)


def wrote(name, code):
    """What a stand-in command writes, each output from what it read; a film-wide one's, of no
    edition."""
    node = runs.table()[name]
    written = WRITES[name](repository.ROOT, code)
    for output, path in node.outputs(code and Edition(code)).items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(written[output])


def owner(name):
    """A stand-in node's owner, as its run calls it: it writes what the node writes."""
    return lambda edition: wrote(name, edition and edition.code)


def chain(*codes):
    for code in codes or ("zh",):
        for name in ("assemble", "check-sound"):
            ran(name, code)


def judging(monkeypatch, reasons):
    """The engine's table over the sample, each node judged by the stand-in reasons
    `reasons(key)` gives it, fresh where it gives none, with every input standing and the
    narration's checks before its first effect finding nothing (`foreseeing_nothing`)."""
    monkeypatch.setattr(
        plan,
        "judged",
        lambda s, running, full: reasons(nodes.key(s.node.name, s.edition and s.edition.code)),
    )
    monkeypatch.setattr(plan, "exists", lambda path: True)
    foreseeing_nothing(monkeypatch)
    return engine_chain.table()


def foreseeing_nothing(monkeypatch):
    """The narration's checks before its first effect stood in by ones that find nothing
    (`admission.foreseen`), for a table whose narration has no script, cast or receipt standing
    to read."""
    monkeypatch.setattr(admission, "foreseen", lambda *_: admission.Foreseen([], []))


def selecting(monkeypatch):
    """Load the chain that selects (`SELECTING`) in place of the stand-in one; the table."""
    monkeypatch.setattr(runs, "table", lambda: {node.name: node for node in SELECTING})
    return nodes.load(SELECTING, CODES)


def entries(table, *targets):
    """Each entry of the plan of `targets` over a table, by its key."""
    return {entry.key: entry for entry in plan.plan(table, targets).entries}


def texts(entry):
    """The texts of an entry's reasons, in order."""
    return [reason.text for reason in entry.reasons]
