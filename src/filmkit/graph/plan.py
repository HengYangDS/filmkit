"""The plan: for the nodes asked for and every node upstream of them, each node's state and its
reasons, its host class as measured and as the table expects it, its last seconds and whether it
is ready, judged from the run records and the files as they stand. It runs nothing and writes
nothing (design decisions 5, 6 and 7 of record-every-run).

A node is `stale` when its own record judges stale (`records.judge`: size and time first, the
digest where either differs), with each reason; `behind` when it is fresh by its own record and a
node upstream of it by a path is stale or behind, so that it will likely run when that node has;
`waiting` when it is fresh by its own record, nothing upstream of it by a path is stale or
behind, and a gate it waits for holds it, directly or through a node upstream of it by a path
(design decision 4 of build-a-film-by-its-verbs); and `fresh` otherwise. A gate that is not
fresh holds every node that waits for it, but the film-wide gate, the source check, which holds
a node through what the node reads (`holds`, design decision 3 of
bind-the-part-each-node-reads). A node that the
table declares a gate whose verdict depends only on what its record states (`Node.judges`),
stale only because its last run refused with nothing it reads changed since, and with every node
upstream of it by a path fresh, so that nothing will change what it reads before its turn, is
stale and not ready, and states that run's line (`Entry.standing`): run again, it would refuse
the same. A caller that keeps no record and reads a set of places, a preview, is held by each
node that writes one of them and is not fresh, and by the source check as it holds a node that
never ran (`reads_held`). The four are
judged in one pass over the order derived over paths and waits together, so every gate is judged
before every node that waits for it. A node is ready when every node upstream of it by a path is
fresh, no gate it waits for holds it, and every input of its way exists; a waiting node names
each gate that holds it with that gate's state. A node without a record is `unmeasured`, beside
the class the table expects of it.

Each place has one writer (design decision 3 of key-outputs-by-their-inputs). Where a node's
partial record ended after its record, each output that the partial record states is compared
with it, the run that wrote it last; a node whose partial record ended after its record, with
other outputs than that record states, is stale, changed by a partial run (decision 8).

An input that a record states in another node's key folder is judged by that node's standing
record, which states the same place with the recorded digest or not, and no file is hashed for
it; the way's declared inputs are compared with the recorded ones as of today (design decisions 1
and 2 of key-outputs-by-their-inputs). So an upstream run of new inputs that writes equal bytes
into a new folder leaves its readers fresh.

A node no node upstream of which is stale or behind is `kept` where its inputs as they stand give
the key of a record of its that passed and whose outputs stand as it states them, compared as
freshness compares them: a replaced record that a refused or interrupted build left, or its
standing record where only inputs that kept nodes restore make it stale (design decision 8 of
key-outputs-by-their-inputs). An input that a kept node writes is taken as that node's kept record
states it, and every other input another node writes as its writer's standing record states it,
no file hashed for either (`restored`). A build adopts a kept node without running it
(`filmkit.graph.build`), so a kept node is ready and no work that will run, and it neither holds a
node that waits for it nor keeps a node after it from being ready; a node whose standing record
the kept nodes upstream of it leave as it stands is fresh, and one they change is behind.

Each reason has a kind. `unaccounted` (bytes no record of its writer accounts for) and `blind` (a
file whose size and time held while its digest changed, which only `full` sees) are the two that
`filmkit verify` refuses; the others (`record`, `input`, `missing`, `partial`, `kept`) it lists.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.repository as repository
from filmkit.graph import chain, nodes, records, runs
from filmkit.graph import places as place_rule
from filmkit.production import Edition

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

FRESH, STALE, BEHIND, WAITING, UNMEASURED = "fresh", "stale", "behind", "waiting", "unmeasured"
KEPT = "kept"
READS = "reads"
# The kinds of reason that `filmkit verify` refuses.
REFUSED = ("unaccounted", "blind")


@dataclass(frozen=True)
class Reason:
    """Why a node is stale: its kind, the words, and the path it concerns, if one."""

    kind: str
    text: str
    path: str | None = None


@dataclass
class Entry:
    """One node of one edition as the plan judged it."""

    key: str
    state: str
    reasons: list[Reason]
    host_class: str
    expected: str
    seconds: float | None
    ready: bool
    # When the node's last whole run started and ended, where one is recorded.
    span: tuple[datetime, datetime] | None = None
    # The gates that hold the node, each with its state.
    held: dict[str, str] = field(default_factory=dict)
    # The line its last run refused with, for a node whose refusal stands (`Node.judges`) where
    # that refusal alone makes it stale.
    standing: str | None = None
    # The record a build adopts for a kept node, which the plan does not print.
    kept: records.RunRecord | None = None

    def stated(self) -> dict:
        """The entry as `filmkit plan --json` prints it."""
        return {
            "node": self.key,
            "state": self.state,
            "reasons": [reason.text for reason in self.reasons],
            "class": self.host_class,
            "expected": self.expected,
            "seconds": self.seconds,
            "ready": self.ready,
            "waits": [{"node": gate, "state": state} for gate, state in self.held.items()],
            "standing": self.standing,
        }


@dataclass(frozen=True)
class Standing:
    """What stands for one run of a node, of an edition or of the film: its record and its partial
    record, each read or the reason it cannot be, and the way its inputs are judged by."""

    node: nodes.Node
    edition: Edition | None
    record: records.RunRecord | records.Unreadable | None
    partial: records.PartialRecord | None
    way: str

    @property
    def whole(self) -> records.RunRecord | None:
        return self.record if isinstance(self.record, records.RunRecord) else None


@dataclass(frozen=True)
class Planned:
    """A plan: its entries in the derived order, how many files it hashed, and every entry it
    judged, in the same order, those it does not list (`unlisted`) among them."""

    entries: list[Entry]
    hashed: int
    closure: list[Entry]


def found(path: Path) -> records.RunRecord | records.PartialRecord | records.Unreadable | None:
    """The record at a path, the reason it cannot be read, or None where none stands."""
    try:
        return records.read(path)
    except FileNotFoundError:
        return None
    except records.Unreadable as error:
        return error


def standing(table: nodes.Table, key: str) -> Standing:
    """A node's records as they stand, and the way its inputs are judged by: the recorded way."""
    node, edition = table.node(key)
    code = edition.code if edition else None
    whole = found(records.place(node.name, code))
    partial = found(records.place(node.name, code, partial=True))
    if isinstance(whole, records.PartialRecord):
        whole = records.Unreadable(f"{records.place(node.name, code)} is a partial record")
    recorded = whole.settings.get("way") if isinstance(whole, records.RunRecord) else None
    partial = partial if isinstance(partial, records.PartialRecord) else None
    return Standing(node, edition, whole, partial, node.way(edition, recorded))


def ended(record: records.RunRecord | records.PartialRecord) -> datetime:
    """When a record's run ended."""
    return datetime.fromisoformat(record.started_at) + timedelta(seconds=record.seconds)


def judged(s: Standing, running: records.Engine, full: bool) -> list[Reason]:
    """One node's reasons: each output that a partial record which ended after its record states
    is compared with that partial record."""
    places = s.node.inputs(s.edition, s.way).items()
    declared = {name: records.below_root(nodes.place(path)) for name, path in places}
    later = s.partial if s.whole and s.partial and ended(s.partial) > ended(s.whole) else None
    outputs = later.outputs if later else {}
    held = s.whole.inputs if s.whole else {}
    by_writer = {name: (state, place_rule.settled(state)) for name, state in held.items()}
    by_writer = {name: found for name, found in by_writer.items() if found[1] != "own"}
    judgment = records.judge(
        s.record,
        declared=declared,
        running=running,
        full=full,
        settled=frozenset(
            [("output", name) for name in outputs] + [("input", name) for name in by_writer]
        ),
    )
    reasons = [Reason("record", text) for text in judgment.own]
    reasons += [
        Reason("input", f"input {name} {records.SAYS[verdict]}: {state.path}", state.path)
        for name, (state, verdict) in by_writer.items()
        if verdict
    ]
    rewritten = [records.compare("output", n, state, full=full) for n, state in outputs.items()]
    for compared in (*judgment.files, *rewritten):
        if compared.result not in records.SAYS:
            continue
        kind = compared.result if compared.result in ("missing", "blind") else compared.side
        kind = "unaccounted" if kind == "output" else kind
        text = f"{compared.side} {compared.name} {records.SAYS[compared.result]}: {compared.path}"
        reasons.append(Reason(kind, text, compared.path))
    if s.partial is not None and changed_by_part(s.partial, s.whole):
        reasons.append(Reason("partial", "changed by a partial run"))
    return reasons


def restored(
    s: Standing, way: str, known: dict[str, records.State], kept: dict[str, records.RunRecord]
) -> dict[str, records.State]:
    """The inputs of a way as a run of it would state them (`runs.stated`), each that another node
    writes as that node's kept record states it where `kept` holds one, else as its writer's
    standing record states it, no file hashed for either; every other input that stands, its
    digest taken from `known` where it still holds."""
    with place_rule.today():
        today = s.node.inputs(s.edition, way)
    inputs = {}
    for name, place in s.node.inputs(s.edition, way).items():
        writer = place_rule.writer(nodes.place(today[name]))
        if writer is not None:
            node, code, output, below = writer
            record = kept.get(nodes.key(node, code)) or place_rule.standing(node, code)
            stated = place_rule.output_of(record, output, below)
            if stated is not None:
                inputs[name] = stated
                continue
        if records.file_of(place).exists():
            inputs[name] = records.stated(place, known.get(name))
    return inputs


def keepable(
    s: Standing,
    running: records.Engine,
    kept: dict[str, records.RunRecord],
    restoring: bool,
    full: bool,
) -> records.RunRecord | None:
    """The record a build would adopt for a node (design decision 8 of
    key-outputs-by-their-inputs): of its replaced records, and of its standing record where kept
    nodes upstream of it restore inputs (`restoring`), the first that passed, whose key its inputs
    as they stand give (`restored`) with the record's way, the running engine and its attempt, that
    no later partial run changed, and whose outputs stand as it states them; None where none."""
    code = s.edition.code if s.edition else None
    folder = records.replaced(s.node.name, code, "").parent
    candidates = [found(path) for path in sorted(folder.glob("*.json"))] if folder.is_dir() else []
    for record in [s.whole, *candidates] if restoring else candidates:
        if not isinstance(record, records.RunRecord) or record.outcome != "pass" or not record.key:
            continue
        if s.partial is not None and changed_by_part(s.partial, record):
            continue
        way = s.node.way(s.edition, record.settings.get("way"))
        inputs = restored(s, way, record.inputs, kept)
        attempt = record.settings.get("attempt")
        if place_rule.key(s.node.name, code, way, inputs, running, attempt) != record.key:
            continue
        if outputs_stand(record, full):
            return record
    return None


def outputs_stand(record: records.RunRecord, full: bool) -> bool:
    """Whether every output a record states stands as it states it: by size and time, hashed only
    where either differs, or with `full` hashed always."""
    compared = (records.compare("output", n, o, full=full) for n, o in record.outputs.items())
    return all(one.result not in records.SAYS for one in compared)


def changed_by_part(partial: records.PartialRecord, whole: records.RunRecord | None) -> bool:
    """Whether a partial run changed the node: it ended after the node's record, and the outputs
    it left differ from the ones that record states. A stage written elsewhere, or made again
    from the same sources, leaves the node as its record states it."""
    if whole is None:
        return True
    if ended(partial) <= ended(whole):
        return False
    left = {name: state.sha256 for name, state in partial.outputs.items()}
    return left != {name: state.sha256 for name, state in whole.outputs.items()}


# The target that names every node of the table but those `chain.NOT_IN_ALL` names.
ALL = "all"


def named(table: nodes.Table, target: str) -> list[str]:
    """The keys a target names: a node or a group of nodes (`Table.groups`), for one edition or
    for `all` of them, `<name>:<code>`; a film-wide node by its name alone; none where it names
    nothing of the table."""
    name, code = nodes.split(target)
    grouped = name in table.groups
    members = table.groups.get(name, (name,))
    found = []
    for member in members:
        node = table.nodes.get(member)
        if node is None:
            return []
        if node.per == nodes.FILM:
            if code is None or (grouped and (code == ALL or code in table.codes)):
                found.append(member)
            continue
        every = node.codes(table.codes)
        found += [nodes.key(member, c) for c in every] if code == ALL else [nodes.key(member, code)]
    return [key for key in found if key in table.edges] if grouped else found


def unlisted(table: nodes.Table, targets: Iterable[str]) -> set[str]:
    """The nodes a plan judges and does not list: for `all`, those `chain.NOT_IN_ALL` names, which
    `filmkit narrate` runs, unless another target names them."""
    targets = list(targets)
    if ALL not in targets:
        return set()
    left = {k for k in table.edges if nodes.split(k)[0] in chain.NOT_IN_ALL}
    return left - {k for t in targets if t != ALL for k in named(table, t)}


def wanted(table: nodes.Table, targets: Iterable[str]) -> set[str]:
    """The nodes the targets name (`named`), or for `all` every node but those `chain.NOT_IN_ALL`
    names, and every node upstream of them by a path or by a wait, which the plan judges; every
    node where none is asked for. A target that names nothing is refused in one line, naming the
    groups and the nodes."""
    asked = set()
    for target in targets:
        if target == ALL:
            asked |= set(table.edges) - unlisted(table, [ALL])
            continue
        keys = named(table, target)
        if not keys or any(k not in table.edges for k in keys):
            groups = ", ".join(table.groups) or "none"
            msg = (
                f"{target} names no node or group of the plan; its groups are {groups}, each as "
                f"<group>:<code> or <group>:all; its nodes are {', '.join(table.nodes)}, each as "
                "<node>:<code> or <node>:all but a film-wide node, which is named alone; or all"
            )
            raise ValueError(msg)
        asked |= set(keys)
    asked = asked or set(table.edges)
    return asked | {up for key in asked for up in table.closure(key)}


def resolved(path: str | Path) -> Path:
    """The file or folder a path below the root names, as a record states it, resolved: a part's
    source for a part."""
    return (Path(repository.ROOT) / str(path).partition("#")[0]).resolve()


def reads_anew(
    places: nodes.Places, whole: records.RunRecord | None, reasons: list[Reason], path: str
) -> bool:
    """Whether a reader of `places`, a node's inputs, reads anew a gate's changed input, which the
    gate's record states at `path`: it binds a place at that file, within it or holding it, and
    its last whole run, `whole`, did not pass, or did not state that place as it declares it, or
    a reason of its own concerns such a place. A node whose last passing run read each such place
    as it stands now reads what the gate last judged; a reader that keeps no record has no last
    run."""
    changed = resolved(path)
    bound = {
        name: records.below_root(nodes.place(place))
        for name, place in places.items()
        if nodes.overlaps(records.file_of(place).resolve(), changed)
    }
    if not bound:
        return False
    if whole is None or whole.outcome != "pass":
        return True
    if any(getattr(whole.inputs.get(name), "path", None) != at for name, at in bound.items()):
        return True
    return any(r.path is not None and nodes.overlaps(resolved(r.path), changed) for r in reasons)


def judged_alone(stand: dict[str, Standing], gate: str, said: list[Reason]) -> bool:
    """Whether a film-wide gate is stale by a changed input at which no other node binds a place:
    one that the gate alone judges, as the source check alone judges the film's npm and Python
    manifests and locks, which the narration and the renders run on."""
    changed = [resolved(reason.path) for reason in said if reason.kind == "input" and reason.path]
    if not changed:
        return False
    places = [
        records.file_of(place).resolve()
        for key, other in stand.items()
        if key != gate
        for place in other.node.inputs(other.edition, other.way).values()
    ]
    return any(not any(nodes.overlaps(place, path) for place in places) for path in changed)


def holds(
    table: nodes.Table,
    gate: str,
    state: str,
    said: list[Reason],
    anew: Callable[[str], bool],
    alone: bool,
) -> bool:
    """Whether a gate in a state, stale for the reasons `said`, holds a node that waits for it
    (design decision 3 of bind-the-part-each-node-reads). A fresh gate holds no node, nor a kept
    one, which passes once a build adopts it; a gate of an edition that is neither holds every
    node that waits for it. The film-wide gate holds a node while a reason of its own is no
    changed input, as a refusal, a missing record or another engine is not, since which question
    that bears on is its verdict's to say; while it is stale by an input that it alone judges
    (`alone`, `judged_alone`); and otherwise while the node reads anew an input it is stale by,
    which `anew` says of the input's path (`reads_anew`), so an edit of the picture holds the
    picture's gates and renders and leaves the narration ready."""
    if state in (FRESH, KEPT):
        return False
    if table.nodes[nodes.split(gate)[0]].per != nodes.FILM:
        return True
    changed = [reason.path for reason in said if reason.kind == "input" and reason.path]
    if not said or len(changed) < len(said) or alone:
        return True
    return any(anew(path) for path in changed)


def exists(path: object) -> bool:
    return os.path.lexists(records.file_of(path))


def reads_held(reads: nodes.Places, table: nodes.Table | None = None) -> list[Entry]:
    """What holds a caller that keeps no record and reads the places `reads` (design decision 2 of
    preview-a-stretch), in the derived order: each node that writes one of them, and each node
    upstream of such a writer, that is not fresh; and the source check where it holds such a
    reader as it holds a node that waits for it (`holds`), every changed input among the reads
    being new to it, as to a node whose last whole run did not pass (`reads_anew`)."""
    table = table or chain.table()
    places = [records.file_of(place).resolve() for place in reads.values()]
    writers = {
        key
        for path, by in nodes.written(table.nodes, table.codes).items()
        if any(nodes.overlaps(path, place) for place in places)
        for key, _ in by
    }
    gate = chain.CHECKED.gate
    with records.once():
        stand = {key: standing(table, key) for key in table.order}
        entries = judge_all(table, wanted(table, [*writers, gate]), False, stand)
    check = next(entry for entry in entries if entry.key == gate)
    alone = bool(check.reasons) and judged_alone(stand, gate, check.reasons)
    held = holds(
        table, gate, check.state, check.reasons, partial(reads_anew, reads, None, []), alone
    )
    return [e for e in entries if (e.key == gate and held) or (e.key != gate and e.state != FRESH)]


def plan(
    table: nodes.Table | None = None, targets: Iterable[str] = (), *, full: bool = False
) -> Planned:
    """The entries of the nodes asked for and every node upstream, in the derived order, and
    every entry judged, the unlisted among them; each file that several records state is hashed
    once (`records.once`)."""
    table, targets = table or chain.table(), list(targets)
    keys, hidden = wanted(table, targets), unlisted(table, targets)
    with records.once() as taken:
        judged = judge_all(table, keys, full)
    return Planned([entry for entry in judged if entry.key not in hidden], len(taken), judged)


def judge_all(
    table: nodes.Table, keys: set[str], full: bool, stand: dict[str, Standing] | None = None
) -> list[Entry]:
    """Each node of `keys` judged, in the derived order, from each node's records as they stand,
    read here unless `stand` holds them."""
    stand = stand or {key: standing(table, key) for key in table.order}
    states: dict[str, str] = {}
    said: dict[str, list[Reason]] = {}
    alone: dict[str, bool] = {}
    kept: dict[str, records.RunRecord] = {}
    engines = {name: records.engine(runs.pins(node)) for name, node in table.nodes.items()}
    entries, held = [], {}
    for key in (k for k in table.order if k in keys):
        s = stand[key]
        reasons = said[key] = judged(s, engines[s.node.name], full)
        if s.node.per == nodes.FILM and reasons:
            alone[key] = judged_alone(stand, key, reasons)
        upstream = table.upstream(key)
        behind = any(states[up] in (STALE, BEHIND) for up in table.edges[key])
        restoring = any(states[up] == KEPT for up in table.edges[key])
        adoptable = None
        if (reasons or restoring) and not behind:
            adoptable = keepable(s, engines[s.node.name], kept, restoring, full)
        if adoptable is not None and adoptable is s.whole and not reasons:
            # The kept nodes upstream of it leave its standing record as it stands.
            adoptable, restoring = None, False
        if adoptable is not None:
            kept[key] = adoptable
            text = f"its inputs name the passing key {adoptable.key}, which a build adopts"
            reasons.append(Reason("kept", text))
        inputs = s.node.inputs(s.edition, s.way)
        anew = partial(reads_anew, inputs, s.whole, reasons)
        # The gates that hold the node: its own that hold it (`holds`), and those holding a node
        # upstream of it by a path.
        own = {
            g: states[g]
            for g in sorted(table.waits.get(key, ()))
            if holds(table, g, states[g], said[g], anew, alone.get(g, False))
        }
        held[key] = dict(own)
        for up in table.edges[key]:
            held[key] |= held[up]
        late = behind or restoring
        state = STALE if reasons else BEHIND if late else WAITING if held[key] else FRESH
        states[key] = KEPT if adoptable else state
        gates = not own
        whole = s.whole
        # A refused run's own reason is its outcome, which no other reason joins while nothing
        # it reads has changed; its refusal stands where the table says the node's does and no node
        # upstream of it will run first and change what it reads.
        quiet = all(states[up] == FRESH for up in upstream)
        refused = s.node.judges is not None and whole is not None and whole.outcome == "refuse"
        refusal = None
        if refused and len(reasons) == 1 and quiet:
            refusal = whole.refusal or f"{key}: its run refused"
        # A kept node's key names the inputs it read, which stand where adopting puts them.
        settled = all(states[up] in (FRESH, KEPT) for up in upstream)
        ready = settled and gates and (adoptable is not None or all(map(exists, inputs.values())))
        ready = ready and refusal is None
        entries.append(
            Entry(
                key,
                states[key],
                reasons,
                whole.host_class if whole else UNMEASURED,
                s.node.expected,
                whole.seconds if whole else None,
                ready,
                (datetime.fromisoformat(whole.started_at), ended(whole)) if whole else None,
                held[key],
                refusal,
                adoptable,
            )
        )
    return entries
