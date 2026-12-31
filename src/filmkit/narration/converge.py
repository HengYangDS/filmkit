"""Narrate an edition until every thought holds a take that the film's lines accept.

The command needs no targets file, no phrase and no seed from a person:

1. It narrates what is missing (`filmkit.narration.narrate`): nothing, when the receipt holds
   every segment's recording for the cast as it stands and both checks' outputs are of it,
   unless the plan calls the node `narrate` stale, as after the next engine version or an edit
   of what the narration reads of the script that no take's request covers (its pause policy):
   it then narrates once, reusing every take it can, so that the node's record is fresh after
   it.
2. It judges every thought's take by every line the film holds for a take, its captions'
   reading rate the tenth (`filmkit.narration.judgment`), and asks the selection's own gates
   about the narration as they will measure it, its caption cues as the sound gate will time
   them (`filmkit.narration.judge`).
3. For each refused thought it generates --takes candidates a round, at the audition's seeds
   (`filmkit.narration.candidates`: the segment's seed + k * 7919, k counted on from 11 across
   the rounds), judges each by the same lines, its own term reference held to the median of the
   edition's other occurrences on the receipt's takes (`judgment.with_medians`), and chooses
   among those no line refuses the one with the widest margin (`judgment.choose`). It binds
   the choices into the cast's retakes as `audition apply` does, narrates again and judges
   again. A segment's request names its thoughts' seeds, so that narration generates each
   segment that holds a retaken thought whole and reuses every other; a thought the gates then
   refuse goes to the next round. It does so for --rounds rounds, or until none is refused. A
   thought refused alike after round 1, its take and each plain candidate of the round, two or
   more, failing `units` with one place of its text heard otherwise in each (`refused_alike`),
   gets no candidate in a later plain round. A thought the `speaking_rate` line refuses takes
   its candidates from its cast's rate references, the tempo nearest 1 first, and moves to the next
   only where every candidate at the present one is still too fast (`rate_for`); a thought that
   line does not refuse takes them from the reference its take was narrated from.
4. For what is still refused, a thought refused alike included, it tries one round of run-on
   takes: the thought narrated on into the thought that follows it and cut in the quiet between
   them (`narration.run_on`).
5. When no thought is refused or waits for the ear it counts the settled edition by the
   assembly's own count (`filmkit.narration.fitting`): it selects the recordings and counts them
   as the node `select` and `python -m filmkit.soundtrack.fit` do, replaces no take and changes
   no pause policy. An edition lasts as long as its narration, so the count states its runtime
   and never misses one.

Before its first narration, the command releases each retake of the cast that no longer binds
its thought's speech in the current script through the current pronunciation, by the rule the
edit releases by (`filmkit.narration.retakes.stale_retakes`), as after a change of the
pronunciation alone that respells a retaken thought or the words a run-on reads into, so that
the narration makes those thoughts' takes anew. Before its first narration too, and after any
narration that fails, it releases each run-on retake of the cast whose thought's current request
stands refused: synthesis refuses a run-on take whose recorded cut does not hold on the take its
seed makes, as after a move of the voice library (`jobs.refused`). It then narrates
again, the thought at its segment's seed. A narration that fails, its process exiting other than
0, with no such request, ends the run with its failure, as any other error of a narration does;
each release removes a retake from the cast, so the run ends.

A thought whose take reads under its clarity line, with no hearing of that take that settles it,
is for the owner's ear (`judgment.for_the_ear`): it is refused by no line, so it gets no candidate,
and it is not settled; the convergence names it with its take's path, audio SHA-256, clarity and
line, records it apart (`for_the_ear`) and exits 1 while it waits. So does a thought that only
`units` keeps refused after its last round, its take and every candidate the run judged failing
`units` and one or more of them `units` alone (`by_units`): only the owner's hearing settles that
line. It is named with the take the convergence would choose among those that `units` alone
refuses, were `units` to pass, with that take's path, audio SHA-256, transcript and each place
heard otherwise with its window, and the cast is left as it is. A record of hearing of that take
settles `units` for it, so the next run binds it as a choice of its kind is bound, generating no
candidate. Each entry under `for_the_ear` names the lines that hold it under `held_by`: `clarity`,
`units`, or both where the take named by `units` also reads under its clarity line with no hearing
that settles its clarity, with its clarity and line, so that one hearing settles both.

The record, convergence.json beside the receipt, binds the receipt, the script and the cast it
was made from, states the rounds and takes asked for and names each retake the run released, in
the order of its release (`retakes_released`). It names each term reference heard or to be
heard and counts those to be heard, as `judge`'s record does (`judge.heard_references`), with
no change of the exit status. It holds for each thought that was ever refused the take it had,
every candidate with its request, its measures and the lines it failed, each choice, and the
take it has now. It names under `later_refusals` each take the thought held when a later round
began, a later run's round 1 among them, with that round and the lines that refused it, and each
take the run's last narration refused after the thought's last round, with no round. Each take
and its lines are named once, by the take it had or by one item, so that a run that meets a
refusal its entry names adds nothing (`refused_again`). A thought that is still refused after
its candidates, and waits for no ear, is named there as not narratable as written: no line is
lowered for it, and the text or the film's declarations are its owner's to change. A thought
first refused by the last narration, when no round is left, is named as refused with no
candidate tried. The command then exits 1 and names each such thought with what each candidate
failed and each later refusal its entry names. The record of an ended run holds its `fit`: the
runtime the count gives and the seconds of the rounding's fraction that the gaps and the credits
take, or why the count was not asked. The command also exits 1, with one line, for a settled
edition that the selection or the assembly refuses, with that reason. A fault of the count that
is no refusal keeps its traceback, after the record is ended with it. A cast that declares
`runtime_fit`, which nothing reads, is refused with the film as the engine loads
(`filmkit.withdrawn`), before the command runs.

A run that changes nothing is a no-op: with nothing missing and nothing refused it narrates
nothing and leaves the cast as it is, and a candidate whose recording a former run left in
build/runtime/work/convergence/<language>/ under the same request is judged again from it and
not generated again. A request to end follows the engine's rules (`filmkit.child_processes`):
the running narration is ended first, and the record, which says `running` from the run's
first effect on, names no thought as unsettled. A narration ended between two thoughts is
taken up by the next run, which narrates what the cast holds. One ended inside a thought
leaves that thought's request started and unresolved, which the engine refuses to replay; the
next run names the file and stops until it is inspected and removed. When it ends, the record
states the run's measurement (`run`, from `filmkit.graph.runs`): its start, its seconds, the host's
load at both ends, and the seconds of its narrations, its judgments, its candidates and its count
of the runtime as phases, and that it completed only where the edition ends settled and is not
refused. A run that is refused before its first effect writes nothing (`admitted`). Each
narration it starts writes the narration's own run record. What a run asks before its first
effect, and the releases and the due narration before its first narration, are the admission's
(`filmkit.narration.admission`), which loads no model; this module imports them.

Run by `filmkit narrate [--edition CODE|all] [--rounds 2] [--takes 3]`, one edition after the
other (`converged`).
"""

from __future__ import annotations

import gc
import subprocess
import sys
import time

import filmkit.child_processes as child_processes
import filmkit.graph.runs as seam
import filmkit.narration.admission as admission
import filmkit.narration.candidates as candidates
import filmkit.narration.fitting as fitting
import filmkit.narration.flow as flow
import filmkit.narration.group_generation as group_generation
import filmkit.narration.judge as judge
import filmkit.narration.judgment as judgment
import filmkit.repository as repository
from filmkit import surface
from filmkit.declared_sources import rate_references
from filmkit.narration.admission import (
    RECORD,
    admitted,
    entries,
    first_cast,
    leftovers,
    speech_jobs,
    without_refused_run_ons,
)
from filmkit.narration.candidates import FIRST, STRIDE, bind
from filmkit.narration.narrate import evidence_paths
from filmkit.narration.pronunciation import read_spoken
from filmkit.narration.run_on import following_spoken_text, receipt_thoughts
from filmkit.places import rate_reference
from filmkit.production import Edition

WORK = "build/runtime/work/convergence"
# The command's name in its measurement, which names no node of the table, and the record's key
# that states the measurement.
COMMAND, MEASURED = "converge", "run"
# The record's key that names the retakes a run released.
RELEASED = "retakes_released"
RUN_ON = "run-on"
# The key of an entry that names each later refusal of its thought (`refused_again`).
LATER = "later_refusals"
NOT_NARRATABLE = "not narratable as written"
UNTRIED = "refused by the last narration, with no round left: no candidate was tried"
CARRIED = ("run_on", "thought_end", "next_start", "run_on_take")

# The names that the tests read here beside the command's own: the seeds' rule, and what the
# admission gives (`filmkit.narration.admission`).
__all__ = [
    "FIRST",
    "STRIDE",
    "converge",
    "converged",
    "evidence_paths",
    "leftovers",
    "speech_jobs",
]


def narrate(code: str) -> None:
    """Narrate the edition as a child: it generates what the receipt lacks and checks it.

    The narration waits for its synthesis, which waits for its model processes, so a request
    to end gives the narration twice the time it may itself wait before anything is killed.
    """
    started = time.monotonic()
    command = [sys.executable, "-B", "-m", "filmkit.narration.narrate", "--language", code]
    # The verb asked the plan before the convergence's first model loaded (`narrate.judged`).
    command.append("--converging")
    with seam.phase("narration"):
        child_processes.run(
            command,
            cwd=repository.ROOT,
            seconds=4 * child_processes.STOP_SECONDS,
            stdout=subprocess.DEVNULL,
        )
    report(code, step="narration", seconds=round(time.monotonic() - started, 1))


def narrate_releasing(code: str, released: list[str]) -> list[str]:
    """Narrate the edition (`narrate`) and return the retakes it released before a narration
    passed. After a narration whose process fails (`subprocess.CalledProcessError`), release each
    run-on retake whose thought's current request stands refused (`without_refused_run_ons`),
    name each in a `release` line and in the run's record after `released`, those the run
    released before, and narrate again; end with the failure where none stands refused."""
    freed = []
    while True:
        try:
            narrate(code)
            return freed
        except subprocess.CalledProcessError:
            cast, more = without_refused_run_ons(code)
            if not more:
                raise
            freed += more
            path = Edition(code).ear_first / RECORD
            repository.write(path, {**repository.read(path), RELEASED: [*released, *freed]})
            repository.write(Edition(code).cast, cast)
            report(code, step="release", released=more)


def report(code: str, **said: object) -> None:
    surface.log("narrate.report", edition=code, **said)


class Session:
    """One run's models and counts: each model loaded when needed and let go before a narration."""

    def __init__(self, code: str) -> None:
        self.code, self.voice, self.models = code, None, None
        self.generated = self.reused = 0
        self.folder = repository.ROOT / WORK / code

    def release(self) -> None:
        """Let every model go: a narration starts processes that each load their own."""
        self.voice = self.models = None
        gc.collect()

    def judge(self) -> tuple[list[dict], list[dict], judgment.Bench, judgment.Held]:
        """Judge the current receipt's thoughts; the term standards follow its takes."""
        started = time.monotonic()
        with seam.phase("judgment"):
            records = judge.current(self.code)
            bench, held = judgment.studio(self.code, records, models=self.models)
            self.models = (bench.asr, bench.aligner)
            rows = judge.judged(self.code, records, bench, held)["thoughts"]
            bench = judgment.with_medians(bench, rows)
        refused = sum(1 for row in rows if row["failed"])
        report(
            self.code, step="judge", refused=refused, seconds=round(time.monotonic() - started, 1)
        )
        return records, rows, bench, held

    def candidate(self, record, child, k, run_on, known, bench, held, reference=None) -> dict:
        """One candidate of a thought at the k-th seed, generated or found, and judged; from the
        rate reference that `reference` names where the thought is spoken too fast, its kind
        naming the reference's tempo."""
        seed = candidates.seed_at(record, k)
        name = candidates.file_stem(record, child, seed) + ("-on" if run_on else "")
        kind = "plain" if run_on is None else RUN_ON
        if reference:
            name, kind = (f"{name}-at-{reference['tempo']}", f"{kind} at {reference['tempo']}")
        path, thought = self.folder / f"{name}.wav", f"{record['id']}.{child['index']}"
        request = candidates.request_sha256(child, seed, run_on, reference)
        stored = known.get((seed, kind))
        if stored and stored.get("request_sha256") != request:
            stored = None
        # A run-on take that found no cut was measured whole, and its record names that file.
        kept = stored and repository.ROOT / stored["path"]
        if kept and kept.is_file() and repository.sha(kept) == stored["wav_sha256"]:
            self.reused += 1
            take = {
                **judgment.measured(kept, thought, child["spoken_text"], bench),
                **{key: stored[key] for key in CARRIED if key in stored},
            }
        else:
            self.voice = self.voice or group_generation.load_voice_model()
            self.folder.mkdir(parents=True, exist_ok=True)
            take = candidates.taken(
                self.voice, path, child, thought, seed, run_on, bench, reference
            )
            self.generated += 1
        if run_on is not None and take["run_on"] is None:
            take["natural"] = False
        row = {"seed": seed, "k": k, "kind": kind, "request_sha256": request}
        if reference:
            row["tempo"] = reference["tempo"]
        row |= judgment.judge(take, record["id"], child["index"], held)
        spread = judgment.margin(row)
        row["margin"] = None if spread == float("inf") else round(spread, 4)
        report(self.code, thought=thought, seed=seed, kind=kind, failed=row["failed"])
        return row


def settled(row: dict) -> bool:
    """Whether a judged thought is settled: no line refuses it and it waits for no ear."""
    return not row["failed"] and not judgment.for_the_ear(row)


def take_of(row: dict) -> dict:
    """The take a judged thought holds: its seed, its failed lines and, where bound, its run-on."""
    take = {"seed": row["seed"], "failed": row["failed"]}
    if "run_on_bound" in row:
        take["run_on"] = row["run_on_bound"]
    return take


def entry_of(found: dict, row: dict) -> dict:
    """The record's entry of a refused thought, begun with the take it had when first refused."""
    return found.setdefault(
        row["thought"],
        {
            "thought": row["thought"],
            "spoken_sha256": row["spoken_sha256"],
            "first": take_of(row),
            "candidates": [],
            "chosen": [],
        },
    )


def refused_again(entry: dict, row: dict, number: int | str | None) -> None:
    """Name a later refusal of a thought under its entry, which was begun before.

    The refusal is the take the thought holds now and the lines that refuse it, with the round that
    it sends the thought to, or with none after the thought's last round; nothing is named where
    the entry's first refusal or one of its later ones names that take and those lines.
    """
    take = take_of(row)
    named = [entry["first"]]
    named += [{k: v for k, v in item.items() if k != "round"} for item in entry.get(LATER, [])]
    if take not in named:
        entry.setdefault(LATER, []).append(take if number is None else {"round": number, **take})


def refused_alike(row: dict, takes: list[dict]) -> bool:
    """Whether a thought is refused alike after its first round: its take and each plain
    candidate of the round, two or more, fail `units`, and one place of its text is heard
    otherwise in each, by its index and whether a unit is added there."""
    every = [row, *takes]
    if len(takes) < 2 or any(judgment.UNITS not in take["failed"] for take in every):
        return False
    heard = [{(p["index"], p["added"]) for p in take.get("heard_otherwise", [])} for take in every]
    return bool(set.intersection(*heard))


def rate_for(
    cast: dict, reference: str, child: dict, *, fast: bool, takes: list[dict]
) -> dict | None:
    """The rate reference a refused thought's next candidates are narrated from, its tempo, place
    and SHA-256, or None for the edition's reference (design decision 5 of
    control-the-speaking-rate). `fast` says that its speaking rate refuses it, and `takes` are the
    candidates this run judged of it.

    A thought spoken too fast starts at the tempo nearest 1, and one already narrated from a rate
    reference at its own. It moves to the next tempo only where every candidate at the present one
    is still too fast; past the last tempo it stays there, at new seeds."""
    ladder = rate_references(cast)
    own = child.get("rate_reference", {}).get("tempo")
    if not ladder or (own is None and not fast):
        return None
    tried: dict[float, bool] = {} if own is None else {own: fast}
    for take in takes:
        if "tempo" in take:
            still = flow.SPEAKING_RATE in take["failed"]
            tried[take["tempo"]] = tried.get(take["tempo"], True) and still
    steps = [tempo for tempo in ladder if own is None or tempo <= own]
    tempo = next((step for step in steps if not tried.get(step)), steps[-1])
    place = rate_reference(reference, tempo)
    return {"audio": place, "sha256": ladder[tempo], "tempo": tempo}


def round_of(
    session, state, found, number, ks, *, run_on: bool, alike: set[str], judged: set[tuple]
) -> list[dict]:
    """Candidates for every refused thought in one round, and the proposals of its choices. Round
    1 adds each thought refused alike (`refused_alike`) to `alike`, and such a thought gets no
    candidate in a later plain round. Each thought's candidates are narrated from the reference
    that its own rate and candidates ask for (`rate_for`), at every seed of the round but the one
    its take was narrated at from that same reference. Each candidate judged is added to `judged`
    by its thought, seed and kind."""
    records, rows, bench, held = state
    refused = {(row["segment"], row["index"]): row for row in rows if row["failed"]}
    edition = Edition(session.code)
    script, cast = read_spoken(edition.script), repository.read(edition.cast)
    proposals = []
    checked = judgment.checked(script, cast, records, refused, edition.places.reference)
    for record, child, row in checked:
        if not run_on and row["thought"] in alike:
            continue
        begun = row["thought"] in found
        entry = entry_of(found, row)
        if begun:
            refused_again(entry, row, number)
        following = None
        if run_on:
            thoughts = receipt_thoughts(records)
            try:
                following = following_spoken_text(thoughts, record["id"], child["index"])
            except ValueError as error:
                entry["no_run_on"] = str(error)
                continue
        tried = [
            take
            for take in entry["candidates"]
            if (row["thought"], take["seed"], take["kind"]) in judged
        ]
        fast = flow.SPEAKING_RATE in row["failed"]
        reference = rate_for(cast, edition.places.reference, child, fast=fast, takes=tried)
        own = child.get("rate_reference", {}).get("tempo")
        same = own == (reference or {}).get("tempo")
        known = {(take["seed"], take["kind"]): take for take in entry["candidates"]}
        takes = [
            session.candidate(record, child, k, following, known, bench, held, reference)
            for k in ks
            if not (same and candidates.seed_at(record, k) == child["seed"])
        ]
        judged.update((row["thought"], take["seed"], take["kind"]) for take in takes)
        if number == 1 and refused_alike(row, takes):
            alike.add(row["thought"])
        fresh = {(take["seed"], take["kind"]) for take in takes}
        entry["candidates"] = [
            take for take in entry["candidates"] if (take["seed"], take["kind"]) not in fresh
        ] + [{"round": number, **take} for take in takes]
        choice = judgment.choose(takes)
        if choice is None:
            continue
        # Every choice that was bound stays in the record, a former run's too; the tempo of the
        # rate reference it was narrated from is its candidate's.
        chosen = {"round": number, "seed": choice["seed"], "kind": choice["kind"]}
        if chosen not in entry["chosen"]:
            entry["chosen"].append(chosen)
        proposals.append(
            {
                "segment": record["id"],
                "index": child["index"],
                "text": child["text"],
                "spoken_text": child["spoken_text"],
                "proposed_seed": choice["seed"],
                **({"proposed_run_on": choice["run_on"]} if run_on else {}),
                **({"proposed_tempo": choice["tempo"]} if "tempo" in choice else {}),
            }
        )
    return proposals


def by_units(found: dict, rows: list[dict], judged: set[tuple]) -> dict[str, dict]:
    """Each refused thought that waits for the owner's ear by `units` after its last round, by
    name: its take and every candidate the run judged (`judged`) fail `units`, one or more of them
    `units` alone. Its entry names the take that `judgment.choose` would bind among those that
    `units` alone refuses, were `units` to pass, the thought's own take first, with its transcript
    and each place heard otherwise, and under `held_by` the line `clarity` beside `units`, with its
    clarity and line, where that take also reads under its clarity line with no hearing that
    settles its clarity (`judgment.ear`)."""
    waiting = {}
    for row in rows:
        name = row["thought"]
        tried = [
            take
            for take in found.get(name, {}).get("candidates", [])
            if (name, take["seed"], take["kind"]) in judged
        ]
        takes = [row, *tried] if row["failed"] else []
        alone = [take for take in takes if take["failed"] == [judgment.UNITS]]
        if len(takes) > 1 and alone and all(judgment.UNITS in take["failed"] for take in takes):
            take = judgment.choose([{**take, "failed": []} for take in alone])
            clear = judgment.ear([{**take, "thought": name}]).get(name, {"held_by": []})
            waiting[name] = {
                **clear,
                "held_by": [judgment.UNITS, *clear["held_by"]],
                **{key: take[key] for key in ("path", "wav_sha256", "heard")},
                "heard_otherwise": take.get("heard_otherwise", []),
            }
    return waiting


def write_record(
    code: str,
    found: dict,
    state: tuple,
    asked: dict,
    released: list[str],
    *,
    ended: bool,
    fit: dict | None = None,
    waiting: dict | None = None,
) -> dict:
    """Write the convergence record as the thoughts of the last judgment, `state`, stand, with the
    retakes the run released (`converge`) and each term reference heard or to be
    heard (`judge.heard_references`); only an ended run names the unsettled and the thoughts for
    the ear by `units`, `waiting` (`by_units`), and holds `fit`, what the count said of the
    settled edition."""
    _, rows, bench, held = state
    final = {row["thought"]: row for row in rows}
    ear = {**judgment.ear(rows), **(waiting or {})}
    unsettled = {}
    for name, row in final.items():
        if not row["failed"] and name not in found:
            continue
        if row["failed"] and ended and name in found:
            # The run's last narration refused the take after the thought's last round.
            refused_again(found[name], row, None)
        entry = entry_of(found, row)
        entry["final"] = {"seed": row["seed"], "failed": row["failed"]}
        entry["settled"] = settled(row)
        if row["failed"] and ended and name not in ear:
            tried = entry["candidates"] or "no_run_on" in entry
            unsettled[name] = {
                "failed": row["failed"],
                "verdict": NOT_NARRATABLE if tried else UNTRIED,
            }
    record = {
        "edition": code,
        "state": "ended" if ended else "running",
        "asked": asked,
        RELEASED: released,
        "bound": judge.bound(code),
        "thoughts": [found[name] for name in final if name in found],
        "unsettled": unsettled,
        "for_the_ear": {name: ear[name] for name in final if name in ear},
        **judge.heard_references(code, rows, bench, held),
        **({"fit": fit} if fit else {}),
    }
    repository.write(Edition(code).ear_first / RECORD, record)
    return record


def begin(code: str, asked: dict, former: dict, released: list[str]) -> None:
    """Say that a run is under way before its first effect: no thought is unsettled by it yet,
    and it releases the retakes it names (`first_cast`).
    `former` is the record that a former run left (`left`)."""
    # A former run's fit and measurement are not this run's: nothing of the count is kept
    # between runs.
    former.pop("fit", None)
    former.pop(MEASURED, None)
    record = {**former, "state": "running", "asked": asked, RELEASED: released, "unsettled": {}}
    repository.write(Edition(code).ear_first / RECORD, record)


def converge(
    code: str, former: dict, *, rounds: int = 2, takes: int = 3, stale: bool = False
) -> dict:
    """Run the rounds and the run-on round, ask the count, and return the record the run ends
    with. `former` is what the checks gave the caller (`admitted`); `stale`, that the plan calls
    the node `narrate` stale, which a narration makes fresh whether or not a take is due."""
    asked = {"rounds": rounds, "takes": takes}
    cast, released = first_cast(code)
    begin(code, asked, former, released)
    if released:
        # Released before the first narration, which makes those thoughts' takes anew.
        repository.write(Edition(code).cast, cast)
        report(code, step="release", released=released)
    if admission.narrates_first(code, cast, stale):
        released += narrate_releasing(code, released)
    session = Session(code)
    state = session.judge()
    found = entries(former, state[1])
    counted = {"first take": sum(1 for row in state[1] if settled(row))}
    alike: set[str] = set()
    judged: set[tuple] = set()
    for number in [*range(1, rounds + 1), RUN_ON]:
        if not any(row["failed"] for row in state[1]):
            break
        count = rounds if number == RUN_ON else number - 1
        ks = range(FIRST + count * takes, FIRST + (count + 1) * takes)
        with seam.phase("candidates"):
            proposals = round_of(
                session,
                state,
                found,
                number,
                ks,
                run_on=number == RUN_ON,
                alike=alike,
                judged=judged,
            )
        # The candidates are recorded before a narration that a request to end may cut short.
        write_record(code, found, state, asked, released, ended=False)
        if proposals:
            bound, _ = bind(code, proposals)
            report(code, step="bind", round=number, bound=bound)
            session.release()
            released += narrate_releasing(code, released)
            state = session.judge()
        name = RUN_ON if number == RUN_ON else f"round {number}"
        counted[name] = sum(1 for row in state[1] if settled(row))
    waiting = by_units(found, state[1], judged)
    if any(row["failed"] and row["thought"] not in waiting for row in state[1]):
        fit = fitting.not_asked(fitting.UNSETTLED)
    elif waiting or judgment.ear(state[1]):
        fit = fitting.not_asked(fitting.FOR_THE_EAR)
    else:
        try:
            with seam.phase("count"):
                fit = fitting.read(code)
        except Exception as fault:
            # A fault of the count is no refusal and keeps its traceback; the record of the
            # thoughts, which are settled, is ended first.
            write_record(code, found, state, asked, released, ended=True, fit=fitting.failed(fault))
            raise
    record = write_record(code, found, state, asked, released, ended=True, fit=fit, waiting=waiting)
    counts = {
        "thoughts": len(state[1]),
        "settled_after": counted,
        "takes_generated": session.generated,
        "takes_found": session.reused,
        "unsettled": {name: verdict["failed"] for name, verdict in record["unsettled"].items()},
        "for_the_ear": list(record["for_the_ear"]),
        "fit": fitting.summary(fit),
        **{key: fit[key] for key in fitting.COUNTED if key in fit},
    }
    report(code, step="converge", rounds=rounds, takes=takes, **counts)
    return record


def refusal_said(item: dict) -> str:
    """The command's line for a later refusal of an unsettled thought.

    It names the round that was taken for the refused take, or that the refusal came after the
    thought's last round, and the lines that refuse the take.
    """
    lines = ", ".join(item["failed"])
    if "round" not in item:
        return f"    after its last round, take {item['seed']} fails {lines}"
    taken = "the run-on round" if item["round"] == RUN_ON else f"round {item['round']}"
    return f"    {taken} was taken for take {item['seed']}, which fails {lines}"


def said(code: str, record: dict) -> str:
    """What an unsettled edition is refused with.

    Each thought, what each candidate failed, and each later refusal its entry names
    (`refusal_said`).
    """
    found = {entry["thought"]: entry for entry in record["thoughts"]}
    lines = [f"{code}: {len(record['unsettled'])} thoughts are unsettled"]
    for name, verdict in record["unsettled"].items():
        entry = found.get(name, {})
        lines.append(
            f"  {name}: {verdict['verdict']}; its take fails {', '.join(verdict['failed'])}"
        )
        lines += [
            f"    {take['kind']} candidate {take['seed']}: "
            + (f"fails {', '.join(take['failed'])}" if take["failed"] else "accepted when judged")
            for take in entry.get("candidates", [])
        ]
        lines += [refusal_said(item) for item in entry.get(LATER, [])]
        if "no_run_on" in entry:
            lines.append(f"    no run-on candidate: {entry['no_run_on']}")
    return "\n".join(lines)


def stamp(code: str, record: dict, measured: dict) -> None:
    """Write the record the run ended with again, stating the run's measurement: its start, its
    seconds, the load and memory at both ends, its phases and whether it completed."""
    kept = ("started_at", "seconds", seam.LOAD, seam.MEMORY, "completed", "phases")
    record = {**record, MEASURED: {key: measured[key] for key in kept}}
    repository.write(Edition(code).ear_first / RECORD, record)


# What a command that converges says when a request ends it.
STOPPED = "The convergence was stopped by {request}; what it was running was ended with it"


def converged(code: str, *, rounds: int = 2, takes: int = 3, stale: bool = False) -> str:
    """Converge one edition as one measured run, inside a command's `child_processes.ending`
    (`filmkit narrate`): what refuses it, in lines, or nothing where it settled and fits.
    `stale` is the plan's word that the node `narrate` is stale (`narrate.judged`).

    The run is measured inside the block that answers a request to end; an edition that ends
    unsettled or refused is a run that did not complete, and a run that a request or a fault
    ends states no measurement.
    """
    former = admitted(code, stale)
    with seam.run(code, COMMAND) as run:
        record = converge(code, former, rounds=rounds, takes=takes, stale=stale)
        unsettled = record["unsettled"]
        refused = said(code, record) if unsettled else fitting.said(code, record["fit"])
        # The thoughts the last judgment judged, which it records beside the receipt.
        judged = len(repository.read(Edition(code).ear_first / judge.RECORD)["thoughts"])
        ear = judgment.waiting(code, record["for_the_ear"], judged)
        refused = "\n".join(filter(None, [refused, *ear]))
        if refused:
            run.fail()
        stamp(code, record, run.measured(completed=not refused))
    return refused


if __name__ == "__main__":
    from filmkit.retired import refuse

    refuse(__spec__.name)
