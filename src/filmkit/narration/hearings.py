"""The owner's hearings of takes, which a film records in its declaration as `[[narration.heard]]`
(`filmkit.film.Heard`).

A record says that the film's owner, the author it declares, heard one take of a thought, named by
the SHA-256 of the take's audio, and that the take says its words (`units`) or is clear (`clarity`)
to his ear. It settles those lines of that take alone (`filmkit.narration.judgment`): any other take
of the thought, and every other line, is judged as if no record stood, and no hearing settles a
soundtrack or a segment. The declaration binds no take's request, so a record narrates nothing
again.

A record may also name `reference`: the owner heard the take that holds a declared term's
reference occurrence (`filmkit.narration.terms`), the occurrence every other is measured against.
It settles no line, and every terms line keeps the verdict its measures give. Each term reference
is heard where a record names `reference` for the take that holds it, and to be heard until then
(`references`), as `judge`, the convergence and the listening plan name it; no step waits for it.
A record may name `readings`: the owner heard the take say as declared each occurrence of its
thought that the readings to hear list (`filmkit.narration.voice_readings`). It settles no line
either; the readings check admits by it each occurrence of its thought that the voice's token
reads otherwise, whatever its take, since the check reads no take. The listening plan names each
of those occurrences heard where a record names `readings` for the take that holds it, and to be
heard until then (`hearing`); the delivery waits for the hearing of each. Such a record states
`readings_sha256`, the SHA-256 of the declared readings of its thought's listed occurrences, as the
listening plan gives it, so that it binds what the owner heard: where they change, as an edit of
the pronunciation that keeps the take may change them, the record is stale for them as a record of
a replaced take is, and they are to be heard again. A record that names only `units`, `clarity` or
`reference` does not lapse on a changed reading.

A record is refused when the declaration loads where it names an edition the film does not
declare, a take that is no SHA-256, no line or another, a line twice, a listener other than the
film's author, a take that another record names, `reference` on a thought that holds no term
reference of its edition, or `readings` without `readings_sha256` or that digest without
`readings`. A record whose take is not its thought's selected take is stale: the
selection refuses, before it writes anything, one that settles a line or names a thought the
script does not hold (`stale`), and binding an audition names, before any narration, each record
whose thought it gives another take (`replaced`), as a new voice names each record of its edition
(`revoiced`). Before a narration, the plan names each record that the next selection refuses, of a
thought the script no longer holds or settling a line of a take that does not stand, and each that
settles a line of a thought whose segment the narration makes anew, and of those, each whose take
the narration keeps (`ahead`). A stale record whose lines are `reference`, `readings` or both
refuses nothing: each of them names it, with what it heard to be heard on the take that replaces
it. The sound gate counts a thought's selected take as heard only where the soundtrack was
assembled from that selection (`filmkit.soundtrack.gates.thought_findings`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from filmkit.film import Heard, Narration, NarrationTerm

# The line a record of hearing names for the term reference its take holds, and the one for its
# thought's readings to hear; neither settles a line.
REFERENCE = "reference"
READINGS = "readings"
# What each line that settles none heard of its take, as a stale record's report names it.
UNSETTLING = {REFERENCE: "term reference", READINGS: "readings"}


def refusals(narration: Narration, author: str) -> list[str]:
    """What the declaration's records of hearing are refused with when it loads: a line named
    twice, a listener who is not the film's author, a second record of one take, `reference`
    named on a thought that holds no term reference of the record's edition, which the record is
    to drop, and `readings` named without the digest of the readings heard, or that digest
    without `readings`."""
    heard = narration.heard
    takes = [record.take for record in heard]
    found = [
        f"narration.heard {record.edition} {record.thought} names a line twice"
        for record in heard
        if len(set(record.lines)) < len(record.lines)
    ]
    found += [
        f"narration.heard {record.edition} {record.thought} names the listener "
        f"{record.listener}; a record of hearing is the film's author, {author}"
        for record in heard
        if record.listener != author
    ]
    found += [
        f"narration.heard records the take {take} twice"
        for take in dict.fromkeys(takes)
        if takes.count(take) > 1
    ]
    places = {(code, at.thought) for term in narration.terms for code, at in term.reference.items()}
    found += [
        f"{named(record)} names {REFERENCE}, but no term's {record.edition} reference stands in "
        f"{record.thought}; remove {REFERENCE} from its lines"
        for record in heard
        if REFERENCE in record.lines and (record.edition, record.thought) not in places
    ]
    found += [
        f"{named(record)} names {READINGS} without readings_sha256; record the digest that the "
        "listening plan gives its thought's readings to hear"
        for record in heard
        if READINGS in record.lines and record.readings_sha256 is None
    ]
    found += [
        f"{named(record)} states readings_sha256 but names no {READINGS}; remove it"
        for record in heard
        if READINGS not in record.lines and record.readings_sha256 is not None
    ]
    return found


# What a line's record says of a hearing that its take passes without.
NOT_NEEDED = "not needed"
# What the records say of a term reference whose take no hearing names `reference`.
TO_BE_HEARD = "to be heard"


def named(record: Heard) -> str:
    """A record of hearing as the reports name it: its edition, thought and take."""
    return f"narration.heard {record.edition} {record.thought} {record.take}"


def alone(record: Heard) -> bool:
    """Whether a record's lines are within `reference` and `readings`, and so settle no line."""
    return set(record.lines) <= set(UNSETTLING)


def unheard(record: Heard, where: str) -> str:
    """What a report says of a stale record that settles no line (`alone`): it refuses nothing,
    and what it heard of its thought is to be heard on the take `where` names."""
    lines = [line for line in UNSETTLING if line in record.lines]
    heard = " and ".join(UNSETTLING[line] for line in lines)
    verb = "is" if lines == [REFERENCE] else "are"
    return (
        f"it names {' and '.join(lines)} alone and refuses nothing, and its {heard} {verb} to be "
        f"heard on {where}"
    )


def settling(heard: Sequence[Heard], thought: str, take: str) -> dict[str, Heard]:
    """The records that settle a line of one take of a thought, by line: those that name the
    thought and the take's audio SHA-256."""
    return {
        line: record
        for record in heard
        if record.thought == thought and record.take == take
        for line in record.lines
    }


def settled(line: dict, record: Heard | None) -> dict:
    """A line's verdict with the owner's hearing: passed, naming the listener and the date, where
    it failed and a record settles it; said not needed where it passed and a record names it."""
    if record is None or line["passes"] is None:
        return line
    if line["passes"]:
        return {**line, "heard": NOT_NEEDED}
    return {**line, "passes": True, "heard": {"listener": record.listener, "date": record.date}}


def thought_takes(records: Sequence[dict]) -> dict[str, dict]:
    """Each thought's take by its name, with its `path` and `wav_sha256`, among segments'
    `records`, a receipt's or the selection's (`narration-selected.json`)."""
    return {
        f"{record['id']}.{child['index']}": {key: child.get(key) for key in ("path", "wav_sha256")}
        for record in records
        for child in record.get("utterance_groups", {}).get("records", [])
    }


def selected_takes(records: Sequence[dict]) -> dict[str, str]:
    """Each thought's selected take by its audio SHA-256, among the selected segments'
    `records` (`narration-selected.json`)."""
    return {name: take["wav_sha256"] for name, take in thought_takes(records).items()}


def script_records(script: dict, records: Sequence[dict]) -> list[dict]:
    """A receipt's `records` of the script's segments, in the script's order: those the records
    of hearing are compared with, which the selection binds (`selection.select`) and the plan
    reads ahead of it (`admission.heard_ahead`). A segment the receipt holds no record of has
    none here."""
    held = {record["id"]: record for record in records}
    return [held[segment["id"]] for segment in script["segments"] if segment["id"] in held]


def unheld(record: Heard) -> str:
    """The line of a record of a thought the script does not hold, which the selection refuses
    whatever the record's lines (`stale`) and the plan names before a narration (`ahead`)."""
    return (
        f"{named(record)}: the script holds no thought {record.thought}; remove the record or "
        "record the hearing of the selected take"
    )


def stale(heard: Sequence[Heard], records: Sequence[dict]) -> tuple[list[str], list[str]]:
    """Each record of an edition whose take is not its thought's selected take, among the
    selected segments' `records`, in one line each: refused, a record of another take that
    settles a line, and one of a thought the script does not hold; named, a record of another
    take that settles no line (`alone`), which refuses nothing."""
    selected = selected_takes(records)
    refused, kept = [], []
    for record in heard:
        take = selected.get(record.thought)
        if take == record.take:
            continue
        if take is None:
            refused.append(unheld(record))
            continue
        said = f"{named(record)}: the take it names is not the thought's selected take"
        if alone(record):
            kept.append(f"{said}; {unheard(record, f'the selected take {take}')}")
        else:
            refused.append(f"{said}; remove the record or record the hearing of the selected take")
    return refused, kept


# What a record of a thought whose segment the next narration makes anew is named with.
ANEW = (
    "its segment is narrated anew, so the selection refuses the record unless the new take holds "
    "the audio it names; remove the record or record the hearing of the new take"
)


# What a record of a take that the next narration keeps, in a segment it makes anew, is named with.
KEPT = (
    "its segment is narrated anew and the narration keeps the take it names, so the record still "
    "settles it"
)


def ahead(
    heard: Sequence[Heard],
    records: Sequence[dict],
    thoughts: set[str],
    anew: Mapping[str, Mapping[str, str]],
) -> tuple[list[str], list[str], list[str]]:
    """Before a narration, each record of an edition that the next selection refuses, whose take
    the narration makes anew, or whose take it keeps, in one line each, in the order of `heard`:
    refused, each of a thought the script no longer holds, among the `thoughts` it holds, whatever
    its lines and its segment (`unheld`), and of the others each that settles a line and that
    `stale` refuses on the takes that stand, the receipt's `records` of the script's segments;
    kept, each that settles a line of a thought in a segment that `anew` names, which the
    narration generates, whose take is the one `anew` gives that segment's narration keeping for
    the thought, by its name (`carry.keeps`); made anew, each other that settles a line of a
    thought in such a segment, whatever take it names, since a take made anew is not yet the take
    a record names; all by the rule that a record settles only the take whose audio it names
    (`settling`). Any other record whose lines settle none (`alone`) refuses nothing and is left
    out, as `stale` names it apart."""
    refused, made, kept = [], [], []
    for record in heard:
        segment = record.thought.rpartition(".")[0]
        if record.thought not in thoughts:
            refused.append(unheld(record))
        elif alone(record):
            continue
        elif segment not in anew:
            refused += stale([record], records)[0]
        elif anew[segment].get(record.thought) == record.take:
            kept.append(f"{named(record)}: {KEPT}")
        else:
            made.append(f"{named(record)}: {ANEW}")
    return refused, made, kept


def replaced(heard: Sequence[Heard], rows: Sequence[dict]) -> list[str]:
    """Each record of an edition's hearings that binding an audition's proposals `rows` makes
    stale, in one line each: a record of a thought the binding gives the take of its proposed
    seed, naming another take than that one's audio (engine finding 14 of 0.34.0). A record of
    the bound take, and one of a thought the binding leaves, stands."""
    bound = {
        f"{row['segment']}.{row['index']}": (
            row["proposed_seed"],
            next(
                (t.get("wav_sha256") for t in row["takes"] if t["seed"] == row["proposed_seed"]),
                None,
            ),
        )
        for row in rows
        if row["proposed_seed"] is not None
    }
    return [
        f"{named(record)}: the binding gives the thought the take of seed "
        f"{bound[record.thought][0]}; "
        + (
            unheard(record, "that take")
            if alone(record)
            else "remove the record or record the hearing of that take"
        )
        for record in heard
        if record.thought in bound and record.take != bound[record.thought][1]
    ]


def revoiced(heard: Sequence[Heard], terms: Sequence[NarrationTerm], code: str) -> dict:
    """What a new voice of an edition makes anew (design decision 4 of
    record-the-hearing-of-a-term-reference), in one line each: under `hearings`, each record of
    the owner's hearings of the edition, whose take the edition's narration makes anew with the
    new voice, which the film removes or records again on the new take, or which, settling no
    line, refuses nothing; and under `term_references`, each term's reference
    occurrence in it, whose take is made anew and to be heard, with nothing to remove."""
    anew = "the edition's voice changes, so its narration makes this take anew"
    return {
        "hearings": [
            f"{named(record)}: {anew}; "
            + (
                unheard(record, "the new take")
                if alone(record)
                else "remove the record or record the hearing of the new take"
            )
            for record in heard
            if record.edition == code
        ],
        "term_references": [
            f"narration.terms {term.term} reference {code} {reference.thought} "
            f"[{reference.index}]: the edition's voice changes, so its narration makes the take "
            "that holds it anew, to be heard; nothing to remove"
            for term in terms
            if (reference := term.reference.get(code)) is not None
        ],
    }


def references(
    heard: Sequence[Heard],
    terms: Sequence[NarrationTerm],
    code: str,
    takes: dict[str, dict],
    held: set[str] | None = None,
) -> list[dict]:
    """Each term reference that edition `code` declares, heard or to be heard: its term and
    place, and its thought's `hearing` that names `reference`."""
    return [
        {"term": term.term, "thought": reference.thought, "index": reference.index}
        | hearing(heard, code, reference.thought, REFERENCE, takes, held)
        for term in terms
        if (reference := term.reference.get(code)) is not None
    ]


def hearing(
    heard: Sequence[Heard],
    code: str,
    thought: str,
    line: str,
    takes: dict[str, dict],
    held: set[str] | None = None,
    digest: str | None = None,
) -> dict:
    """A thought's take among `takes` (by thought, each with its `path` and `wav_sha256`), and the
    owner's hearing of that take that names `line`, with the listener and the date, or
    `TO_BE_HEARD`. A record that names `line` for another take of the thought is named under
    `stale`. Where `held` is given, the thoughts whose take the soundtrack holds, a hearing of a
    take it does not hold leaves the thought to be heard. Where `digest` is given, the SHA-256 of
    the declared readings the thought now lists, it is stated as `readings_sha256`, and a record
    that heard other readings is stale too, though it names the take."""

    def current(record: Heard) -> bool:
        return record.take == sha and digest in (None, record.readings_sha256)

    take = takes.get(thought, {})
    sha = take.get("wav_sha256")
    of_thought = [
        record
        for record in heard
        if (record.edition, record.thought) == (code, thought) and line in record.lines
    ]
    record = next((record for record in of_thought if current(record)), None)
    if held is not None and thought not in held:
        record = None
    former = [
        named(record) + (" (it heard other declared readings)" if record.take == sha else "")
        for record in of_thought
        if not current(record)
    ]
    return (
        {"path": take.get("path"), "wav_sha256": sha}
        | ({"readings_sha256": digest} if digest is not None else {})
        | {"heard": {"listener": record.listener, "date": record.date} if record else TO_BE_HEARD}
        | ({"stale": former} if former else {})
    )


def to_be_heard(entries: Sequence[dict]) -> int:
    """How many entries, each with its `hearing`, are to be heard."""
    return sum(entry["heard"] == TO_BE_HEARD for entry in entries)
