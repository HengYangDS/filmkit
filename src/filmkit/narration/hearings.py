"""The owner's hearings of takes, which a film records in its declaration as `[[narration.heard]]`
(`filmkit.film.Heard`).

A record says that the film's owner, the author it declares, heard one take of a thought, named by
the SHA-256 of the take's audio, and that the take says its words (`units`) or is clear (`clarity`)
to his ear. It settles those lines of that take alone (`filmkit.narration.judgment`): any other take
of the thought, and every other line, is judged as if no record stood, and no hearing settles a
soundtrack or a segment (`filmkit.soundtrack.gates` reads no record). The declaration binds no
take's request, so a record narrates nothing again.

A record is refused when the declaration loads where it names an edition the film does not
declare, a take that is no SHA-256, no line or another, a line twice, a listener other than the
film's author, or a take that another record names; the selection refuses one whose take is not
its thought's selected take (`stale`), and binding an audition names, before any narration, each
record whose thought it gives another take (`replaced`). The sound gate counts a thought's
selected take as heard only where the soundtrack was assembled from that selection
(`filmkit.soundtrack.gates.thought_findings`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from filmkit.film import Heard, Narration, NarrationTerm

# The line a record of hearing names for the term reference its take holds, which settles none.
REFERENCE = "reference"


def refusals(narration: Narration, author: str) -> list[str]:
    """What the declaration's records of hearing are refused with when it loads: a line named
    twice, a listener who is not the film's author, a second record of one take, and `reference`
    named on a thought that holds no term reference of the record's edition."""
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
        f"narration.heard {record.edition} {record.thought} names {REFERENCE}, but no term "
        f"declares an {record.edition} reference in {record.thought}"
        for record in heard
        if REFERENCE in record.lines and (record.edition, record.thought) not in places
    ]
    return found


# What a line's record says of a hearing that its take passes without.
NOT_NEEDED = "not needed"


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


def selected_takes(records: Sequence[dict]) -> dict[str, str]:
    """Each thought's selected take by its audio SHA-256, among the selected segments'
    `records` (`narration-selected.json`)."""
    return {
        f"{record['id']}.{child['index']}": child["wav_sha256"]
        for record in records
        for child in record.get("utterance_groups", {}).get("records", [])
    }


def stale(heard: Sequence[Heard], records: Sequence[dict]) -> list[str]:
    """Each record of an edition whose take is not its thought's selected take, among the
    selected segments' `records`, in one line each: a record of another take, and one of a
    thought the script does not hold."""
    selected = selected_takes(records)
    found = []
    for record in heard:
        take = selected.get(record.thought)
        if take == record.take:
            continue
        said = (
            f"the script holds no thought {record.thought}"
            if take is None
            else "the take it names is not the thought's selected take"
        )
        found.append(
            f"narration.heard {record.edition} {record.thought} {record.take}: {said}; remove the "
            "record or record the hearing of the selected take"
        )
    return found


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
        f"narration.heard {record.edition} {record.thought} {record.take}: the binding gives the "
        f"thought the take of seed {bound[record.thought][0]}; remove the record or record the "
        "hearing of that take"
        for record in heard
        if record.thought in bound and record.take != bound[record.thought][1]
    ]


def revoiced(heard: Sequence[Heard], terms: Sequence[NarrationTerm], code: str) -> dict:
    """What a new voice of an edition replaces (design decision 3 of bind-a-reference-recording),
    in one line each: under `hearings`, each record of the owner's hearings of the edition, and
    under `term_references`, each term's reference occurrence in it; each rests on a take that
    the edition's narration makes anew with the new voice, and the film removes it or records it
    again on the new take."""
    return {
        "hearings": [
            f"narration.heard {record.edition} {record.thought} {record.take}: the edition's voice "
            "changes, so its narration makes this take anew; remove the record or record the "
            "hearing of the new take"
            for record in heard
            if record.edition == code
        ],
        "term_references": [
            f"narration.terms {term.term} reference {code} {reference.thought} "
            f"[{reference.index}]: a person heard it on a take of the former voice; remove it or "
            "record it again on the new take"
            for term in terms
            if (reference := term.reference.get(code)) is not None
        ],
    }
