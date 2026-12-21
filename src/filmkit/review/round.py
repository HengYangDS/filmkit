"""Prepare and record one independent review round of every edition.

A round prepares its directory, build/evidence/reviews/round-<n>/, with one command, and records
the finished reviews as the production reviews that `filmkit.delivery.verification` accepts.

`prepare` writes what the round's reviewers read: the register check's report on the film's
words (`filmkit.register`), the members a delivery would hold laid out in the round's folder of
films, build/artifacts/review/round-<n>/, with their binding and the real-browser readback of
their players (`filmkit.delivery.folder`), the listening plan
(`filmkit.review.listening_plan`), the measurements (`filmkit.review.measurement`), the changes
note and the dispositions it was given, and each edition's sentences and reviewer prompt with
the films in the round's folder of films and their SHA-256, the outputs the prompt names with
the list of their places beside the prompts, and the previous round's findings with the
disposition of each, or the statement that the round is the first (`filmkit.review.prompts`).
The round's folder of films stands while the round is open; each preparation removes the
folder of a round that holds each edition's review (design decision 6 of
key-outputs-by-their-inputs). It checks what it reads
before it derives anything, writes the note and the dispositions first and the prompts last,
and prepares a round again only while the round holds nothing but a preparation and its prompts
name the current films (design decision 10 of key-outputs-by-their-inputs).

Recording is planned and checked in full before anything is written, and --dry-run stops after
the plan. A refused input raises `ReviewError`, which each command
reports as its refusal in one line. `prepare` reports the same way the refusals of the owners
it asks (`OWNER_REFUSALS`); a fault, such as a tool's failed process or a missing record of the
engine's own, is not caught and shows in full.

Usage: filmkit review prepare --round <n>
           [--previous <dir> --dispositions <file>] [--changes <file>] [--json]
       filmkit review record --round-dir <dir> [--dry-run] [--json]
"""

from __future__ import annotations

import argparse
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import NamedTuple

import filmkit.delivery.folder as delivery_folder
import filmkit.media as media
import filmkit.register as register
import filmkit.repository as repository
import filmkit.surface as surface
import filmkit.review.listening_plan as review_listening_plan
import filmkit.review.measurement as review_measurement
import filmkit.review.prompts as round_prompts
import filmkit.review.record as review_record
import filmkit.soundtrack.level as soundtrack_level
import filmkit.sources as sources
from filmkit.film import MATERIAL
from filmkit.graph import verify as graph_verify
from filmkit.narration.spoken_units import AlignmentError
from filmkit.picture import composition
from filmkit.picture.errors import PictureError
from filmkit.production import CODES, Edition, UnassembledError, review_report
from filmkit.review import ReviewError
from filmkit.review.files import (
    FILMS,
    REVIEWS,
    edition_review,
    present,
    review_files,
    round_directory,
    round_films,
)
from filmkit.review.record import DIMENSIONS, SCHEMA_VERSION, overall
from filmkit.soundtrack import SoundError

# The round's files that a preparation names besides those the prompts name and write
# (`filmkit.review.prompts`): the players' readback and the copies of the changes note and the
# dispositions. The screenshots that the player check writes beside the readback are named by
# the check alone, and the round reads their names from the readback (`listed_screenshots`).
READBACK = "player-check.json"
CHANGES, DISPOSITIONS = "changes.md", "dispositions.json"
# The classes by which the owners a preparation asks refuse. `prepare` reports an exception of
# one of them as the round's refusal in one line, and catches no other: any other exception is
# a fault and shows in full. So this tuple is where a new owner's refusal is admitted.
OWNER_REFUSALS = (
    delivery_folder.DeliveryRefusedError,
    PictureError,
    media.MediaError,
    soundtrack_level.LevelError,
    AlignmentError,
    sources.SourceError,
    register.RegisterError,
    SoundError,
    UnassembledError,
)

HUMAN_LISTENING = (
    "Audio is scored from automated evidence: recognition, word timings, rate, the "
    "pause hierarchy, quiet edges, thought levels, endings and waveforms. Human "
    "listening is a separate acceptance after delivery and does not affect the scores."
)


class ProductionReview(NamedTuple):
    """One edition's production review record, its place and the report it copies."""

    target: Path
    report: Path
    record: dict


def listed_screenshots(round_dir: Path) -> list[str]:
    """The names of the files that the round's readback lists as its screenshots, that lie in
    the round's directory and that hold the bytes the readback lists.

    The readback is the one statement of what the player check wrote beside it, so the round
    states no screenshot's name of its own. A round without a readback, a readback that is no
    JSON and one that lists no screenshot name none. A listed file that lies elsewhere is not
    the round's, and one whose SHA-256 is not the listed one is not the file the check wrote:
    neither is a preparation's, so a readback that lists another file of the round, by hand or
    by fault, has nothing removed. A readback of another shape, whose `screenshots` is no list
    of entries that each hold a `path` and a `sha256`, is a fault of the engine's own record
    and shows with its traceback.
    """
    readback = repository.read_entry(round_dir / READBACK, ("screenshots",))
    listed = [
        (Path(shot["path"]), shot["sha256"]) for shot in (readback or {}).get("screenshots") or ()
    ]
    return [
        path.name
        for path, sha256 in listed
        if delivery_folder.same_folder(path.parent, round_dir)
        and path.is_file()
        and repository.sha(path) == sha256
    ]


def prepared_names(round_dir: Path) -> list[str]:
    """The name of every file of a preparation in a round's directory: the names the round
    itself gives, whether a given run writes them or not, and the screenshots its readback
    lists (`listed_screenshots`)."""
    each = (round_prompts.SENTENCES, round_prompts.PROMPT)
    return [
        *round_prompts.ROUND_INPUTS,
        round_prompts.OUTPUTS,
        READBACK,
        CHANGES,
        DISPOSITIONS,
        *(name.format(code=code) for code in CODES for name in each),
        *listed_screenshots(round_dir),
    ]


def reviewed_films() -> list[Path]:
    """The folder of films of each round that holds each edition's review: no reviewer reads it
    again, and each preparation removes it (design decision 6 of key-outputs-by-their-inputs)."""
    folder = repository.ROOT / FILMS
    held = sorted(folder.iterdir()) if folder.is_dir() else []
    return [
        films
        for films in held
        if all(
            review_files(repository.ROOT / REVIEWS / films.name, code)[0].is_file()
            for code in CODES
        )
    ]


def names_films(text: str, code: str) -> bool:
    """Whether a prompt names each of an edition's current films as `round_prompts.prompts`
    writes it, a line `- <folder>/<name> (SHA-256 <digest>)` however indented, wherever its
    folder lies: a round of an earlier engine names the films at their places of today."""
    lines = [line.strip() for line in text.splitlines()]
    for film in Edition(code).films:
        tail = f"/{film.name} (SHA-256 {repository.sha(film)})"
        if not any(line.startswith("- ") and line.endswith(tail) for line in lines):
            return False
    return True


def given(path: Path | None) -> bytes | None:
    """The bytes of a file the caller names, refused when it is missing; None when none is
    named."""
    return None if path is None else present([path])[0].read_bytes()


def refuse_more_than_a_preparation(number: int, round_dir: Path) -> None:
    """Refuse a round that holds an entry a preparation does not write, and one whose prompts
    name films other than the current ones.

    A review, a reviewer's working folder or any other entry says that the round is under way:
    preparing it again would change what its reviewers read. An entry that bears a prepared
    file's name and is no file, a folder for one, is such an entry too, and so is an image that
    the round's readback does not list (`prepared_names`). A prompt names each of its edition's
    films by name and SHA-256 (`round_prompts.prompts`): where the current films are others, they
    are the next round's (design decision 10 of key-outputs-by-their-inputs). Finder's
    `.DS_Store` is no entry, as in a delivery.
    """
    written = {*prepared_names(round_dir), delivery_folder.FINDER_METADATA}
    held = sorted(round_dir.iterdir()) if round_dir.is_dir() else []
    others = [entry.name for entry in held if entry.name not in written or not entry.is_file()]
    if others:
        msg = (
            f"{repository.relative(round_dir)} holds {', '.join(others)}, which a preparation "
            "does not write; a round is prepared again only while it holds nothing else"
        )
        raise ReviewError(msg)
    for code in CODES:
        prompt = round_dir / round_prompts.PROMPT.format(code=code)
        if prompt.is_file() and not names_films(prompt.read_text(encoding="utf-8"), code):
            msg = (
                f"round {number}'s prompts name films other than the current {code} ones; "
                f"prepare round {number + 1}"
            )
            raise ReviewError(msg)


def prepare(
    number: int,
    previous: Path | None = None,
    changes: Path | None = None,
    dispositions: Path | None = None,
) -> dict:
    """Prepare a round: write everything its reviewers read into its directory.

    What only reads comes first, so that a refusal there changes no file and leaves a round
    without a directory as it was. First of all `filmkit verify` judges the build by its run
    records (`filmkit.graph.verify`): a round binds no film whose bytes no record of its writer
    accounts for. A round's number is 0 or more (`round_directory`). The
    changes note and the dispositions are read, since either may be the round's own copy of an
    earlier preparation. Then everything the prompts read is read and checked
    (`filmkit.review.prompts.read_round`): the template's fields, each edition's passing still
    scan, the previous round's reviews, reports and dispositions, a dispositions file that is no
    JSON being refused by name, the note's text, the program levels and each edition's
    timeline. Then the film's words are asked of the register check (`filmkit.register.check`),
    once: a film whose words it refuses gets no round, and its report is kept for the round.
    Then the films and the other members a delivery would hold, and the round itself
    (`refuse_more_than_a_preparation`).

    Every file of an earlier preparation is then removed (`prepared_names`), and so is the folder
    of films of each round that holds each edition's review (`reviewed_films`), and the round is
    written in this order: the copies of the note and the dispositions from what was read, the
    register report as the check gave it, the delivery's members laid out in the round's folder
    of films (`delivery_folder.lay_out`) and their binding, the listening plan, the
    measurements, the real-browser readback of the members' players with its screenshots, and
    each edition's sentences, the list of the outputs the prompts name and the prompts. The
    copies come first: they may be
    the only ones, so they are back before anything that can refuse. The measurements come
    before the browser starts, so what they refuse is known first. The prompts come last: a
    round without prompts binds no film and starts no reviewer, so a preparation that stops
    leaves nothing that can be taken for a round.
    """
    round_dir = round_directory(number)
    try:
        graph_verify.check()
    except graph_verify.VerifyError as error:
        raise ReviewError(str(error)) from None
    copies = {CHANGES: given(changes), DISPOSITIONS: given(dispositions)}
    round_prompts.read_round(previous, round_dir, changes, dispositions)
    words = register.check()
    members = delivery_folder.plan(repository.ROOT)
    present([source for source, _ in members])
    refuse_more_than_a_preparation(number, round_dir)
    for name in prepared_names(round_dir):
        (round_dir / name).unlink(missing_ok=True)
    for films in reviewed_films():
        shutil.rmtree(films)
    kept = {name: round_dir / name for name, body in copies.items() if body is not None}
    for name, copy in kept.items():
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(copies[name])
    repository.write(round_dir / round_prompts.REGISTER, words)
    films = round_films(round_dir)
    delivery_folder.lay_out(members, films)
    binding = delivery_folder.bind_players(films, members, round_dir / round_prompts.BINDING)
    review_listening_plan.listening_plan(round_dir / round_prompts.LISTENING_PLAN)
    review_measurement.write(round_dir / round_prompts.MEASUREMENTS)
    delivery_folder.read_bound_players(repository.ROOT, binding, round_dir / READBACK, outcome="")
    written = round_prompts.prompts(previous, round_dir, kept.get(CHANGES), kept.get(DISPOSITIONS))
    return {"round": repository.relative(round_dir), "members": len(members), **written}


def reviewed_scores(code: str, review: dict) -> dict:
    """A review's scores in record order, which must be exactly the declared dimensions.

    The record derives its overall from them (`filmkit.review.record.overall`); an overall
    that the review states is neither required nor compared.
    """
    if set(review.get("scores", {})) != set(DIMENSIONS):
        msg = f"{code}: a review scores exactly the declared dimensions"
        raise ReviewError(msg)
    return {name: review["scores"][name] for name in DIMENSIONS}


def review_records(round_dir: Path) -> list[ProductionReview]:
    """Each edition's production review record from a finished round, checked, not written.

    Reads each edition's review and report from the round directory (`review_files`) and derives
    the schema 2 record that the film verifier accepts beside a copy of the report: the
    exact reviewed media, script and composition hashes, the declared scores and the
    overall derived from them, every finding and the human-listening state. Both reviews must
    cover the current delivered films and score exactly the declared dimensions.
    For a film that declares review levels, the record carries each level's verdict and each
    sentence's, and a review whose levels do not pass or that leaves a sentence unjudged is
    refused (`filmkit.review.record`). For a film that declares the severities a review may
    hold, a review with a finding of any other severity or of none is refused, by the finding's
    id and severity; a film that does not declare them records its review whatever its findings,
    and the verifier judges them.
    """
    records = []
    for code in CODES:
        edition = Edition(code)
        source, report = present(list(review_files(round_dir, code)))
        review, entry = edition_review(source, code)
        films = present(edition.films)
        current = {repository.relative(film): repository.sha(film) for film in films}
        # The reviewers read the films laid out in the round's folder of films, so a review
        # covers the current films by name and SHA-256 (design decision 6 of
        # key-outputs-by-their-inputs).
        named = sorted((film.name, sha) for film, sha in zip(films, current.values(), strict=True))
        reviewed = sorted(
            (Path(item["path"]).name, item["sha256"]) for item in entry.get("media", [])
        )
        if reviewed != named:
            msg = f"{code}: reviewed media differ from the current delivered films"
            raise ReviewError(msg)
        scores = reviewed_scores(code, entry)
        if review_record.ACCEPTED_SEVERITIES is not None and (
            refused := review_record.refused_findings(entry["findings"])
        ):
            msg = f"{code}: the review holds what the film does not accept: " + "; ".join(refused)
            raise ReviewError(msg)
        problems = review_record.level_problems(entry, scores, entry["findings"])
        if problems:
            msg = f"{code}: the review's levels do not pass: " + "; ".join(problems)
            raise ReviewError(msg)
        problems = review_record.sentence_problems(entry, entry["findings"], edition)
        if problems:
            msg = f"{code}: the review does not judge every sentence: " + "; ".join(problems)
            raise ReviewError(msg)
        judged = (
            {}
            if review_record.LEVELS is None
            else {"levels": entry["levels"], "sentences": entry["sentences"]}
        )
        target = edition.production_review
        record = {
            "schema_version": SCHEMA_VERSION,
            "language": code,
            "reviewer": review["reviewer"],
            "recorded_at": datetime.now(UTC).isoformat(),
            "media": [{"path": path, "sha256": sha} for path, sha in sorted(current.items())],
            "script_sha256": repository.sha(edition.script),
            "composition_sha256": repository.sha(composition.place()),
            "scores": scores,
            "overall": overall(scores),
            "findings": entry["findings"],
            **judged,
            "human_listening": {
                "state": "not_performed",
                "basis": HUMAN_LISTENING,
                "checklist": entry.get("human_listening_checklist", []),
            },
            "report": {
                "path": repository.relative(review_report(target)),
                "sha256": repository.sha(report),
            },
            "source_review": {
                "path": repository.relative(source),
                "sha256": repository.sha(source),
            },
        }
        records.append(ProductionReview(target, report, record))
    return records


def write_review_records(records: list[ProductionReview]) -> None:
    """Write each production review record beside a copy of its report."""
    for review in records:
        review.target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(review.report, review_report(review.target))
        repository.write(review.target, review.record)


def record_report(records: list[ProductionReview], *, dry_run: bool) -> dict:
    """Each edition's recorded overall, lowest score and material findings, as printed."""
    return {
        "dry_run": dry_run,
        "editions": [
            {
                "language": review.record["language"],
                "overall": review.record["overall"],
                "minimum": min(review.record["scores"].values()),
                "material": sum(f.get("severity") == MATERIAL for f in review.record["findings"]),
            }
            for review in records
        ],
    }


def run_prepare(options: argparse.Namespace) -> dict:
    try:
        return prepare(
            options.round,
            options.previous.resolve() if options.previous else None,
            options.changes.resolve() if options.changes else None,
            options.dispositions.resolve() if options.dispositions else None,
        )
    except OWNER_REFUSALS as error:
        # An owner's refusal is the round's, in one line whatever lines its own words hold.
        raise ReviewError(" ".join(str(error).split())) from error


def run_record(options: argparse.Namespace) -> dict:
    records = review_records(options.round_dir.resolve())
    if not options.dry_run:
        write_review_records(records)
    return record_report(records, dry_run=options.dry_run)


def command_parser(prog: str | None = None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=prog, description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    prompt = commands.add_parser(
        "prepare", help="write the round's directory: its inputs, its readback and its prompts"
    )
    prompt.add_argument("--round", type=int, required=True, metavar="N")
    prompt.add_argument(
        "--previous",
        type=Path,
        metavar="DIR",
        help="the previous round's review directory; without it the round is the first",
    )
    prompt.add_argument(
        "--changes",
        type=Path,
        metavar="FILE",
        help="Markdown context bullets: the repairs since the previous review; kept in the round",
    )
    prompt.add_argument(
        "--dispositions",
        type=Path,
        metavar="FILE",
        help="the disposition of each finding of the previous round, as JSON; with --previous",
    )
    prompt.add_argument("--json", action="store_true", help="write the result as one document")
    prompt.set_defaults(run=run_prepare)
    recorder = commands.add_parser(
        "record", help="record the round's reviews as production reviews"
    )
    recorder.add_argument("--round-dir", type=Path, required=True, metavar="DIR")
    recorder.add_argument("--dry-run", action="store_true", help="check without writing")
    recorder.add_argument("--json", action="store_true", help="write the result as one document")
    recorder.set_defaults(run=run_record)
    return parser


def rows(command: str, result: dict) -> list[tuple[str, object]]:
    """The frame's rows for one command's result."""
    if command == "prepare":
        return [
            ("round", result["round"]),
            ("members", result["members"]),
            ("prompts", ", ".join(result["prompts"])),
        ]
    return [
        ("dry run", "yes" if result["dry_run"] else "no"),
        *(
            (
                edition["language"],
                f"overall {edition['overall']}, minimum {edition['minimum']}, "
                f"material {edition['material']}",
            )
            for edition in result["editions"]
        ),
    ]


def run(argv: list[str] | None = None, prog: str | None = None) -> dict:
    """Run one command of a review round, `prepare` or `record`, as `filmkit review` does: its
    result written as the frame, or as the document under `--json`, and its refusal raised as
    one message."""
    options = command_parser(prog).parse_args(argv)
    try:
        result = options.run(options)
    except ReviewError as error:
        msg = f"{options.command}: {error}"
        raise SystemExit(msg) from None
    if options.json:
        surface.document(result)
    else:
        state = "dry-run" if getattr(options, "dry_run", False) else "ok"
        command = f"filmkit review {options.command}"
        surface.frame(command, state, rows=rows(options.command, result))
    return result


if __name__ == "__main__":
    from filmkit.retired import refuse

    refuse(__spec__.name)
