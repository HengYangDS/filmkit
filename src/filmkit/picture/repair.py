"""Render again only the pictures that hold attributed one-frame faults, within an attempt limit.

`repair_pictures` starts from the edition's comparison record (`filmkit.picture.equivalence`),
which must bind the current pictures and inputs; a record that passed leaves both pictures as
they are. It reads the record's faults by the picture that holds each (`faults.repairable`),
which refuses any finding that rendering one picture again cannot repair, and checks each named
picture's stage and gate record as `render-picture` would, before it moves anything.

Each attempt takes the next number below the edition's repairs (`Edition.picture_repairs`), so a
later run continues the numbering. It keeps there a copy of the refused record and, moved, each
named picture and its receipt, renders each named picture again (`rendering.render_picture`) and
compares the two pictures again; its attempt.json records the faults, each kept file's SHA-256,
the receipts of the pictures rendered again and the comparison's verdict and findings. The repair
stops at the first comparison that passes, and refuses when the last attempt still finds faults
or a later comparison holds a finding it cannot repair, naming the attempts it made. A render or
comparison that fails inside an attempt is recorded there with the receipts so far, and the
refusal names the attempt's folder and the commands that bring the edition back: `render-picture`
for each picture not rendered again, then `compare-pictures`. A render that could not finish, or
another cause that `child_processes.unfinished` names, ends the command with status 2 in one line,
as `filmkit build` ends.
A faulty render is evidence of a fault rather than a reproducible artifact, so the kept pictures
stay with the edition's evidence. Each
render and comparison runs as the node whose work it does again (`filmkit.graph.runs.node`), so
those nodes' run records bind the repaired pictures and the new comparison.

Usage: python -m filmkit.picture.repair --language <code> [--attempts <n>]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import signal
import sys
from pathlib import Path

import filmkit.child_processes as child_processes
import filmkit.graph.runs as seam
import filmkit.picture.derivation as derivation
import filmkit.picture.equivalence as equivalence
import filmkit.picture.faults as faults
import filmkit.picture.rendering as rendering
import filmkit.repository as repository
from filmkit.graph import target
from filmkit.media import MediaError
from filmkit.picture import renderer
from filmkit.picture.errors import PictureError
from filmkit.production import CODES, Edition, UnassembledError

# The attempts of one run, unless it is given another number, and the command that compares the
# two pictures again once an attempt stopped.
ATTEMPTS = 2
# What a render or comparison inside an attempt refuses with.
REFUSALS = (PictureError, MediaError)


def current_record(edition: Edition) -> dict:
    """The edition's comparison record, refused unless it binds the current pictures, the
    composition, the timeline and the engine."""
    path = edition.caption_equivalence
    if not path.is_file():
        again = target("compare-pictures", edition.code)
        msg = f"The {edition.code} pictures have no comparison record; run {again}"
        raise PictureError(msg)
    record = repository.read(path)
    try:
        current = equivalence.current_bindings(edition)
    except FileNotFoundError as error:
        missing = repository.relative(Path(error.filename))
        msg = f"The {edition.code} comparison record cannot be checked: missing {missing}"
        raise PictureError(msg) from error
    stale = [key for key, value in current.items() if record.get(key) != value]
    if stale:
        msg = (
            f"The {edition.code} comparison record does not bind the current {', '.join(stale)}; "
            f"run {target('compare-pictures', edition.code)}"
        )
        raise PictureError(msg)
    return record


def require_renderable(edition: Edition, named: dict[str, list[dict]]) -> None:
    """Refuse unless each named picture can be rendered as it stands: the renderer, the passing
    gate record and the picture's current stage that `render_picture` requires."""
    renderer.require_renderer()
    rendering.require_passing_gates(edition)
    for name in named:
        rendered = edition.rendered(name == "captioned")
        rendering.require_current_stage(edition, rendered.stage, captions=rendered.captions)


def next_attempt(edition: Edition) -> Path:
    """The edition's next attempt folder, numbered one above the highest, created empty."""
    repairs = edition.picture_repairs
    found = repairs.iterdir() if repairs.is_dir() else ()
    numbered = (int(path.name) for path in found if re.fullmatch("[0-9]+", path.name))
    number = max(numbered, default=0) + 1
    folder = repairs / str(number)
    # A session that listed before another created a folder claims the same number; claim the
    # next free slot instead of failing.
    while True:
        try:
            folder.mkdir(parents=True)
            return folder
        except FileExistsError:
            number += 1
            folder = repairs / str(number)


def keep(edition: Edition, named: dict[str, list[dict]], folder: Path) -> dict[str, str]:
    """Copy the refused record and move each named picture and its receipt into an attempt
    folder; each kept file's SHA-256 by its path below the root."""
    repository.copy_placed(edition.caption_equivalence, folder / edition.caption_equivalence.name)
    for name in named:
        rendered = edition.rendered(name == "captioned")
        for path in (rendered.file, rendered.receipt):
            shutil.move(path, folder / path.name)
    return {repository.relative(path): repository.sha(path) for path in sorted(folder.iterdir())}


def made(edition: Edition, numbers: list[int]) -> str:
    """The attempts a repair made and where it kept them, as its refusals name them."""
    attempts = "attempt" if len(numbers) == 1 else "attempts"
    kept = repository.relative(edition.picture_repairs)
    return f"{len(numbers)} {attempts}, kept in {kept} as {attempts} {', '.join(map(str, numbers))}"


def completed(receipt: dict | None) -> bool:
    """Whether a render receipt records a render that exited 0 within its deadline."""
    return receipt is not None and receipt.get("exit") == 0 and receipt.get("timed_out") is False


def stopped(edition: Edition, folder: Path, attempt: dict, error: BaseException) -> str:
    """The refusal of an attempt whose render or comparison failed: the attempt, its folder, the
    failure and the commands that bring the edition back."""
    code, rendered = edition.code, attempt["rendered"]
    renders = [
        faults.render_again(code, name)
        for name in attempt["faults"]
        if not completed(rendered.get(name))
    ]
    again = f"render again with {' and '.join(renders)}, then " if renders else ""
    return (
        f"Attempt {folder.name} of the {code} repair stopped, with the faulty pictures kept in "
        f"{repository.relative(folder)}: {error}; {again}run {target('compare-pictures', code)}"
    )


def cut_short(error: BaseException) -> str:
    """What stopped an attempt, in words: the refusal's own, or the request that ended the
    command while the attempt ran."""
    if isinstance(error, child_processes.Terminated):
        return f"stopped by {error.request}"
    if isinstance(error, KeyboardInterrupt):
        return f"stopped by {child_processes.REQUESTS[signal.SIGINT]}"
    return str(error) or type(error).__name__


def render_and_compare(edition: Edition, attempt: dict, deadline: float, number: int) -> dict:
    """Render each picture an attempt names again, keeping each receipt in the attempt as it is
    written, and compare the two pictures; the comparison record. Each render and the comparison
    runs as the node whose work it does again, which writes that node's run record and holds the
    attempt's number in its key."""
    for name in attempt["faults"]:
        captions = name == "captioned"
        try:
            if captions:
                with seam.node(edition.code, "render-picture", attempt=number, refusals=REFUSALS):
                    rendering.render_picture(edition, deadline, captions=True)
            else:
                # The uncaptioned picture's render states why it is rendered and not derived.
                node = "render-picture-uncaptioned"
                with seam.node(
                    edition.code, node, way="rendered", attempt=number, refusals=REFUSALS
                ):
                    derivation.render_uncaptioned(edition, deadline)
        finally:
            receipt = edition.rendered(captions).receipt
            if receipt.is_file():
                attempt["rendered"][name] = repository.read(receipt)
    return compare(edition, number)


def compare(edition: Edition, number: int) -> dict:
    """Compare the two pictures again, as the attempt `number`; the record the comparison wrote,
    which binds them, or the comparison's own refusal where it wrote none."""
    try:
        with seam.node(edition.code, "compare-pictures", attempt=number, refusals=REFUSALS):
            return equivalence.compare_pictures(edition)
    except PictureError as error:
        refusal = error
    try:
        return current_record(edition)
    except PictureError:
        raise refusal from None


def repair_pictures(
    edition: Edition, attempts: int = ATTEMPTS, deadline: float = renderer.DEADLINE
) -> dict:
    """Render again the pictures that hold the faults a refused comparison attributes, and
    compare after each attempt; the passing comparison record."""
    if attempts < 1:
        msg = f"A repair makes at least one attempt, not {attempts}"
        raise PictureError(msg)
    record = current_record(edition)
    if "derived" in record.get("encoded", {}) and record.get("verdict") != "pass":
        msg = (
            f"The {edition.code} pair is derived, which rendering a picture again does not repair: "
            f"{'; '.join(record['findings'])}; run "
            f"{target('render-picture-uncaptioned', edition.code)}, then "
            f"{target('compare-pictures', edition.code)}"
        )
        raise PictureError(msg)
    named = faults.repairable(record, edition.code)
    numbers: list[int] = []
    while named:
        require_renderable(edition, named)
        folder = next_attempt(edition)
        numbers.append(int(folder.name))
        attempt = {"faults": named, "kept": keep(edition, named, folder), "rendered": {}}
        repository.write(folder / "attempt.json", attempt)
        try:
            record = render_and_compare(edition, attempt, deadline, numbers[-1])
        except BaseException as error:
            repository.write(folder / "attempt.json", {**attempt, "error": cut_short(error)})
            if isinstance(error, REFUSALS):
                raise PictureError(stopped(edition, folder, attempt, error)) from error
            raise
        attempt |= {"verdict": record["verdict"], "findings": record["findings"]}
        repository.write(folder / "attempt.json", attempt)
        print(
            json.dumps({"attempt": numbers[-1], "pictures": [*named], "verdict": record["verdict"]})
        )
        try:
            named = faults.repairable(record, edition.code)
        except PictureError as error:
            msg = f"{error}; the repair stopped after {made(edition, numbers)}"
            raise PictureError(msg) from error
        if named and len(numbers) == attempts:
            msg = (
                f"The {edition.code} pictures still hold one-frame faults after "
                f"{made(edition, numbers)}: {'; '.join(record['findings'])}"
            )
            raise PictureError(msg)
    return record


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="python -m filmkit.picture.repair", description=__doc__.splitlines()[0]
    )
    parser.add_argument("--language", choices=CODES, required=True)
    parser.add_argument(
        "--attempts", type=int, default=ATTEMPTS, metavar="N", help="at most this many attempts"
    )
    options = parser.parse_args(argv)
    with (
        child_processes.ending("repair-pictures: stopped by {request}"),
        seam.run(options.language, "repair-pictures"),
    ):
        try:
            repair_pictures(Edition(options.language), options.attempts)
        except (*REFUSALS, UnassembledError) as error:
            msg = f"repair-pictures: {error}"
            raise SystemExit(msg) from None
        except Exception as error:
            cause = child_processes.unfinished(error)
            if cause is None:
                raise
            print(f"repair-pictures: {cause}", file=sys.stderr)
            raise SystemExit(child_processes.UNFINISHED) from None


if __name__ == "__main__":
    main()
