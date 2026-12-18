"""The `filmkit` console command: a film's build by its verbs (design decision 10 of
record-every-run, 17 of build-a-film-by-its-verbs, 1 and 7 of preview-a-stretch).

Usage: filmkit supply [PART...]
       filmkit check [--read-only]
       filmkit adopt TAG [--dry-run]
       filmkit edit (--edits FILE | --sheets FILE | --successors) [--dry-run]
       filmkit subset [--dry-run]
       filmkit narrate [--edition CODE|all] [--rounds N] [--takes N]
       filmkit plan [TARGET...] [--json]
       filmkit build [TARGET...]
       filmkit preview CODE [--chapter N | --span S-E] [--audit-only]
       filmkit verify [--technical-only] [--release [DIR] [--clean-clone] [--report FILE]]
       filmkit review prepare|record ...
       filmkit deliver [--to DIR] [--dry-run]
       filmkit release [--replace] [--dry-run]
       filmkit publish TAG --title TITLE --intro FILE [--set viewing|all] [--dry-run]

Run in a film's folder, where the engine finds the film. Each verb calls the owner of what it
does:

- `supply` fetches the documents the source manifest pins at their commit, and installs the
  browser build, the dictionary and the speech models the engine pins and the whole font of each
  font subset the film declares, the one step that reaches the network (`filmkit.supply`); a
  run that names parts after the verb supplies those alone, in the order of the supply's table of
  parts (`filmkit.supply.PARTS`), and refuses a word that names none.
- `check` asks every question of the film's sources at once, the pinned source as `supply`
  placed it among them (`filmkit.check`), as the run of the film-wide node `check`, which writes
  its record, its verdict and each edition's occurrence plan; with `--read-only` it prints each
  finding and writes no file. Either exits 1 where a question found anything.
- `adopt` moves the film's engine pins to the release `TAG` names, as the release's record
  at that tag in the repository the film's `pyproject.toml` names states it: the tag, each
  npm package the record names in `package.json`, and each version `NOTICE`, `README.md` and
  `CONTRIBUTING.md` state for a package whose adopted version is known (`filmkit.adopt`); it
  writes no lock and runs no other tool, and `--dry-run` reports each change and writes
  nothing. Locks and environments stay the film's own steps: `uv lock`, `npm install
  --package-lock-only --include=dev`, `mise run bootstrap`, then `filmkit check`.
- `edit` applies an edits file's exact edits to the editions' sources, or with `--dry-run`
  reports them (`filmkit.narration.script_edits`); with `--sheets` in its place, the edits that
  the rows of the sheets put to the owner derive, which the film's table of sheets names
  (`filmkit.narration.sheets`). With `--successors` instead, it writes in the
  declaration and each edition's sources the new name of each renamed key or value that the
  loader refuses, and removes each removable key it refuses, as a segment's spoken text, from the
  sources the engine writes whole, on a film that does not load for them, or with `--dry-run`
  reports each (`filmkit.declared_sources.successors`).
- `subset` cuts each font subset the film declares to the characters the film draws, from the
  whole font that `supply` placed, and writes each whose bytes change, or with `--dry-run`
  reports each cut (`filmkit.picture.subsets`).
- `narrate` converges each edition asked, every one by default
  (`filmkit.narration.converge`): the GPU work that no build runs. It is refused, before any
  model loads, while the plan calls an edition's narration not ready, as while the source check
  is refused, has no record or is stale by a reason other than a changed input, is stale by an
  input it alone judges, or is stale by an input the narration reads anew
  (`filmkit.graph.plan.holds`), and before its first effect by each refusal that its inputs
  hold where every run or its first narration reads them (`filmkit.narration.admission`), every
  edition asked before any converges, but of a thought's own files left inside a segment that the
  first narration generates only a request left started; the convergence's record states its
  seconds and phases.
- `plan` prints, for the nodes a target names (`<node>:<code>`, `<node>:all`, a group, or `all`;
  every node where none is named) and every node upstream of them, each node's state and
  reasons, its host class as measured and as expected, its last seconds and whether it is ready
  (`filmkit.graph.plan`); under `refusals`, each line that the build of its targets refuses with
  (`filmkit.graph.build.refusals`), or gives a node whose refusal stands without running it
  (`filmkit.graph.build.standing_line`), and that `narrate` refuses each edition it lists with;
  under `hearings`, each record of hearing that the next selection refuses, whose take the next
  narration makes anew, or whose take it keeps as it narrates the record's segment anew
  (`filmkit.narration.hearings.ahead`); and each host program that the tools of the heavy work
  that will run name and the host lacks (`filmkit.graph.build.missing_tools`); it writes nothing.
- `build` makes the targets fresh, `all` where none is named (`filmkit.graph.build`): it prints
  each node it ran, each kept node it adopted without a run and those it held, and each refusal
  on standard error.
- `preview` stages a stretch of an edition at 1920 x 1080, the whole seconds that contain a
  chapter, a span of whole seconds or the whole edition, judges its frames as the picture gate
  does, draws it at 60 fps with its sound and scans it for still runs, below
  `build/runtime/work/preview/` (`filmkit.picture.preview`); with `--audit-only` it stages and
  judges alone. It is refused while the plan holds what it reads, names before a draw each of
  FFmpeg and ffprobe that the host lacks, and exits 1 where a gated finding or a still run at the
  limit stands.
- `verify` hashes every file a run record states and exits 1 where it refuses
  (`filmkit.graph.verify`); only once the records pass, `--technical-only` runs the verifier's
  technical checks of each edition's delivered films, which decode them
  (`filmkit.delivery.verification`), and `--release` compares the build with the release's
  assets in the folder it names, the release folder where it names none
  (`filmkit.delivery.reproduction`). With `--release`, `--clean-clone` first refuses a checkout
  that is not a clean clone of a tag built in place (`filmkit.delivery.clean_clone`), and `--report`
  writes the comparison's whole report to the file it names, the one file the verb writes.
- `review` prepares or records a review round (`filmkit.review.round`).
- `deliver` asks the records, then each edition's films and recorded review, before it fills the
  film's delivery folder or the one `--to` names, or with `--dry-run` plans the copy
  (`filmkit.delivery.folder`).
- `release` records the release of the reviewed, delivered build and stages its assets, its
  sources from the declaration (`filmkit.delivery.release`).
- `publish` publishes the release that `TAG` names on the GitHub release page, from the record the
  tag holds and the assets `filmkit release` staged, verifies every remote asset against the
  manifest, and reads the page back (`filmkit.delivery.publish`); the page carries the viewing set
  by default, or every asset with `--set all`, and `--dry-run` asks the local facts and sends
  nothing.

A refusal is one line on standard error, and the command exits 1, a declaration that the loader
refuses among them (`declaration_refused`). A command that cannot finish exits 2: a tool the
host lacks, or no film where it runs, is named in one line, any other exception printed with its
traceback; an interrupted
one exits with the status that names its request (design decision 19). A target that names no
node is refused in one line that names the nodes. A withdrawn option stands in no help and is
refused, wherever it stands among the verb's words, in one line that names what replaced it,
before the verb runs (`WITHDRAWN`).
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.child_processes as child_processes

if TYPE_CHECKING:
    from filmkit.graph import plan
    from filmkit.graph.nodes import Table
    from filmkit.narration.admission import Foreseen


# The review's commands, whose options `filmkit.review.round` states.
REVIEW_COMMANDS = ("prepare", "record")


# Each option that a verb withdrew and the command that replaced it. The verb still takes the
# option, out of its help, and refuses it in one line that names the replacement, with the status
# of a retired module command (`filmkit.retired`), so that a task or gate that still passes it
# fails and says what to write (design decision 2 of run-the-cmudict-test-in-every-proof).
WITHDRAWN = {"supply": {"--source-only": "filmkit supply source"}}


def arguments() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="filmkit", description="Build a film from its sources, verb by verb."
    )
    verbs = parser.add_subparsers(dest="verb", required=True, metavar="VERB")
    supplying = verbs.add_parser(
        "supply",
        help="fetch the pinned source; install the pinned browser build, dictionary, models and "
        "whole fonts",
    )
    supplying.add_argument(
        "parts",
        nargs="*",
        metavar="PART",
        help="a part of the supply, by its key in the supply's report (filmkit.supply.PARTS); "
        "every part where none is named",
    )
    checking = verbs.add_parser(
        "check",
        help="ask every question of the film's sources and its supplied source at once; exit 1 "
        "on a finding",
    )
    checking.add_argument(
        "--read-only", action="store_true", help="print the findings and write no file"
    )
    adopting = verbs.add_parser(
        "adopt", help="move the film's engine pins to a release from the release's record at TAG"
    )
    adopting.add_argument("tag", metavar="TAG", help="the engine release tag to adopt, as v0.48.0")
    adopting.add_argument(
        "--dry-run", action="store_true", help="report the changes, write nothing"
    )
    editing = verbs.add_parser(
        "edit", help="apply exact edits, an edits file's or the sheets', or write renamed keys"
    )
    asked = editing.add_mutually_exclusive_group(required=True)
    asked.add_argument("--edits", metavar="FILE", help="the edits file, JSON")
    asked.add_argument(
        "--sheets", metavar="FILE", help="the film's table of the sheets put to the owner, TOML"
    )
    asked.add_argument(
        "--successors",
        action="store_true",
        help="write the new name of each renamed key or value that the loader refuses, and remove "
        "each removable key it refuses",
    )
    editing.add_argument("--dry-run", action="store_true", help="report the edits, write nothing")
    subsetting = verbs.add_parser(
        "subset",
        help="cut each declared subset to the characters the film draws, from its whole font",
    )
    subsetting.add_argument("--dry-run", action="store_true", help="report the cuts, write nothing")
    narrating = verbs.add_parser(
        "narrate", help="narrate each edition asked until its takes are accepted"
    )
    narrating.add_argument(
        "--edition", default="all", metavar="CODE|all", help="the edition, or every one (all)"
    )
    narrating.add_argument("--rounds", type=int, default=2, help="rounds of candidates")
    narrating.add_argument(
        "--takes", type=int, default=3, help="candidates for a refused thought in a round"
    )
    planning = verbs.add_parser(
        "plan",
        help="each node's state, reasons, class, last seconds and readiness; writes nothing",
    )
    planning.add_argument(
        "targets",
        nargs="*",
        metavar="TARGET",
        help="<node>:<code> or <node>:all, with every node upstream; every node where none",
    )
    planning.add_argument("--json", action="store_true", help="print the plan as JSON")
    building = verbs.add_parser("build", help="make the targets fresh from the run records")
    building.add_argument(
        "targets", nargs="*", metavar="TARGET", help="as plan takes them; all where none"
    )
    previewing = verbs.add_parser(
        "preview", help="stage, judge and draw a stretch of an edition at 1080p with its sound"
    )
    previewing.add_argument("code", metavar="CODE", help="the edition")
    stretch = previewing.add_mutually_exclusive_group()
    stretch.add_argument("--chapter", type=int, metavar="N", help="the seconds of chapter N")
    stretch.add_argument("--span", metavar="S-E", help="whole seconds from S to E")
    previewing.add_argument(
        "--audit-only", action="store_true", help="stage and judge the stretch; draw nothing"
    )
    verifying = verbs.add_parser(
        "verify",
        help="hash every file a run record states and judge every node; exit 1 for a node that "
        "is not fresh and passed and for bytes no record of its writer accounts for; writes no "
        "file but the report --report names",
    )
    verifying.add_argument(
        "--technical-only",
        action="store_true",
        help="then decode and check each edition's delivered films, the review aside",
    )
    verifying.add_argument(
        "--release",
        nargs="?",
        const=True,
        metavar="DIR",
        help="then compare the build with the release's assets in DIR, where none is named the "
        "folder that filmkit release stages, under the reproduction standard",
    )
    verifying.add_argument(
        "--clean-clone",
        action="store_true",
        help="before the records, refuse unless the film's checkout is a clean clone of a tag "
        "built in place; needs --release",
    )
    verifying.add_argument(
        "--report",
        metavar="FILE",
        help="write the comparison's whole report to FILE as JSON before its verdict; needs "
        "--release",
    )
    reviewing = verbs.add_parser("review", help="prepare or record a review round")
    reviewing.add_argument("command", choices=REVIEW_COMMANDS)
    reviewing.add_argument(
        "options", nargs=argparse.REMAINDER, help="the command's options; --help lists them"
    )
    delivering = verbs.add_parser(
        "deliver", help="fill the film's delivery folder once the build verifies"
    )
    delivering.add_argument("--to", metavar="DIR", help="another folder to fill")
    delivering.add_argument("--dry-run", action="store_true", help="plan the copy only")
    releasing = verbs.add_parser(
        "release", help="record the release of the delivered build and stage its assets"
    )
    releasing.add_argument(
        "--replace", action="store_true", help="replace a release folder that holds other bytes"
    )
    releasing.add_argument("--dry-run", action="store_true", help="print the record only")
    publishing = verbs.add_parser(
        "publish", help="publish a release's assets on its GitHub release page"
    )
    publishing.add_argument("tag", metavar="TAG", help="the release tag to publish, as v2.0.1")
    publishing.add_argument("--title", required=True, help="the release page's title")
    publishing.add_argument(
        "--intro",
        required=True,
        metavar="FILE",
        help="a Markdown file that opens the release notes",
    )
    publishing.add_argument(
        "--set",
        dest="chosen",
        default="viewing",
        metavar="SET",
        help="the assets the page carries: viewing (the default: every asset that is not a film, "
        "and each edition's 1080p captioned film) or all",
    )
    publishing.add_argument(
        "--dry-run",
        action="store_true",
        help="check the local facts and print the notes and the asset set; send nothing",
    )
    for verb, withdrawn in WITHDRAWN.items():
        for option in withdrawn:
            verbs.choices[verb].add_argument(
                option, action="store_true", dest=option, help=argparse.SUPPRESS
            )
    return parser


def line(entry: plan.Entry) -> str:
    """One node of the plan in words."""
    seconds = "no seconds" if entry.seconds is None else f"{entry.seconds:.1f} s"
    ready = "ready" if entry.ready else "not ready"
    measured = f"{entry.host_class} (expected {entry.expected})"
    text = f"{entry.key}: {entry.state}, {ready}, {measured}, {seconds}"
    stands = [f"  its refusal stands, so no build runs it: {entry.standing}"] * bool(entry.standing)
    return "\n".join([text, *(f"  {reason.text}" for reason in entry.reasons), *stands])


def timed(entries: list[plan.Entry]) -> str:
    """The seconds of the listed nodes' last runs, summed, and their span from the first start to
    the last end; nothing where no listed node has a record."""
    spans = [entry.span for entry in entries if entry.span is not None]
    if not spans:
        return ""
    summed = sum(entry.seconds or 0.0 for entry in entries if entry.span is not None)
    first, last = min(start for start, _ in spans), max(end for _, end in spans)
    spanned = (last - first).total_seconds()
    return (
        f"{len(spans)} last runs: {summed:.1f} s summed, spanning {spanned:.1f} s "
        f"from {first.isoformat(timespec='seconds')} to {last.isoformat(timespec='seconds')}"
    )


def checked(read_only: bool) -> int:
    """`filmkit check`: the node's run, which records it, or with `read_only` the findings
    printed and no file written; the exit status, 1 where a question found anything. A pass is
    one line that states what it read of the source and names what was not judged
    (`filmkit.check.passed`). The
    declaration is read before the node table loads: where the loader finds a problem in it, the
    check refuses as the read-only mode does and writes nothing, since no node table loads."""
    import filmkit.check as source_check
    import filmkit.repository as repository

    if read_only or source_check.loaded(repository.ROOT):
        verdict = source_check.asked(repository.ROOT, write=False)
        for name, texts in verdict["findings"].items():
            print("\n".join(f"{name}: {text}" for text in texts), end="\n" if texts else "")
        count = sum(map(len, verdict["findings"].values()))
        if count:
            refused = f"filmkit check refuses the sources: {count} finding{'s' * (count != 1)}"
            print(refused, file=sys.stderr)
            return 1
    else:
        from filmkit.graph import runs

        with runs.run(None, "check"):
            verdict = source_check.run()
    print(source_check.passed(verdict))
    return 0


def verified(
    technical: bool, release: str | bool | None, clean_clone: bool, report: str | None
) -> int:
    """`filmkit verify`: the records, and once they pass, with `technical` the verifier's
    technical checks of each edition's delivered films and with `release` the comparison with the
    published release, its assets in the folder `release` names, or the release folder where it
    is `True`, each refusing in its own words. With `clean_clone`, which belongs to `release`, the
    film's checkout is first held to be a clean clone of a tag built in place
    (`filmkit.delivery.clean_clone`); it, a folder that does not stand and a report's file that
    cannot be written are refused before the records are read, and a refusal of the records stops
    before any film is decoded. The verb writes no file but, with `report`, which also belongs to
    `release`, the comparison's whole report, once the comparison ends and before its verdict is
    judged."""
    from filmkit.graph import verify

    for option, asked in (("--clean-clone", clean_clone), ("--report", report is not None)):
        if asked and release is None:
            sys.exit(f"filmkit verify: {option} needs --release")
    folder = checkout = written = None
    if release is not None:
        import filmkit.delivery.reproduction as reproduction

        if clean_clone:
            import filmkit.delivery.clean_clone as clean_clones

            checkout = clean_clones.checked()
        folder = reproduction.assets_folder(None if release is True else release)
        written = None if report is None else reproduction.report_file(report)
    status = verify.run()
    if status == 0 and technical:
        import filmkit.delivery.verification as delivery_verification

        delivery_verification.verify_editions(technical_only=True)
    if status == 0 and folder is not None:
        compared = reproduction.compared(folder)
        if written is not None:
            reproduction.write_report(compared, written, checkout)
        reproduction.judge(compared)
    return status


def adopted(tag: str, dry_run: bool) -> int:
    """`filmkit adopt`: the film's pins and documents written to the release the tag names, from
    the release's record at the tag, or with `dry_run` reported alone; or the refusal of one that
    cannot be adopted."""
    import filmkit.adopt as adoption
    import filmkit.repository as repository

    try:
        report = adoption.adopt(repository.ROOT, tag, dry_run=dry_run)
    except adoption.AdoptError as error:
        sys.exit(f"filmkit adopt: {error}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def supplied(parts: list[str]) -> int:
    """`filmkit supply`: what was supplied of the parts named, every part where none is named,
    or the refusal of a word that names no part, of what differs from its pin or of what could not
    be fetched."""
    import filmkit.supply as supply

    try:
        report = supply.supply(parts)
    except supply.SupplyError as error:
        sys.exit(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def edited(edits: str | None, sheets: str | None, successors: bool, dry_run: bool) -> int:
    """`filmkit edit`: the edits of an edits file, or those the sheets of the film's table
    derive, applied or reported; or with `successors` each renamed key's new name written in the
    film's sources and each removable key removed from them, or reported, before the film loads,
    since importing `script_edits` loads it; or the refusal of one that does not apply."""
    import filmkit.repository as repository

    try:
        if successors:
            import filmkit.declared_sources as declared_sources

            report = declared_sources.successors(repository.ROOT, dry_run=dry_run)
        elif sheets is not None:
            from filmkit.narration import sheets as derivation

            report = derivation.apply_sheets(sheets, dry_run=dry_run)
        else:
            from filmkit.narration import script_edits

            report = script_edits.apply_edits(repository.read(str(edits)), dry_run=dry_run)
    except (OSError, ValueError) as error:
        sys.exit(f"filmkit edit: {error}")
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


def subsetted(dry_run: bool) -> int:
    """`filmkit subset`: each declared subset cut and written where its bytes change, or with
    `dry_run` reported alone; or the refusal of a subset that cannot be cut."""
    import filmkit.film as film
    from filmkit.picture import subsets

    try:
        report = subsets.cut(film.FILM.picture, dry_run=dry_run)
    except subsets.SubsetError as error:
        sys.exit(f"filmkit subset: {error}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def editions(asked: str) -> tuple[str, ...]:
    """The editions a verb is asked for: one the film declares, or every one for `all`."""
    from filmkit.production import CODES

    if asked == "all":
        return CODES
    if asked not in CODES:
        sys.exit(f"The film declares no edition {asked}: it declares {', '.join(CODES)}, or all")
    return (asked,)


def foreseeing(code: str, readiness: str | None, stale: bool) -> Foreseen:
    """What an edition's narration meets before its first effect, as the verb and the plan state
    it: the plan's readiness line alone where the plan calls the narration not ready
    (`narrate.refusal`), since a missing input of its way is that line's; else what the
    narration's inputs refuse (`admission.foreseen`), `stale` being the plan's word that its node
    is stale."""
    from filmkit.narration import admission

    return admission.Foreseen([readiness], []) if readiness else admission.foreseen(code, stale)


def narrated(asked: str, rounds: int, takes: int) -> int:
    """`filmkit narrate`: refused, before any model loads and before any edition converges, with
    every line of every edition asked (`foreseeing`): the plan's readiness line where it calls an
    edition's narration not ready, else each refusal of its inputs that the admission foresees
    (`admission.foreseen`); else each edition asked converged in turn, as one run each, narrated
    once where the plan calls its node stale, and every edition's refusal, in lines, once all
    have run."""
    if rounds < 0 or takes < 1:
        sys.exit("filmkit narrate: --rounds is 0 or more and --takes is 1 or more")
    from filmkit.narration import narrate

    codes = editions(asked)
    judged = {code: narrate.judged(code) for code in codes}
    refusals = [line for code in codes for line in foreseeing(code, *judged[code]).refusals]
    if refusals:
        sys.exit("\n".join(refusals))
    from filmkit.narration import converge

    with child_processes.ending(converge.STOPPED):
        refused = [
            converge.converged(code, rounds=rounds, takes=takes, stale=judged[code][1])
            for code in codes
        ]
    if any(refused):
        sys.exit("\n".join(filter(None, refused)))
    return 0


def narrations(table: Table, judged: plan.Planned) -> tuple[list[dict], list[dict]]:
    """For each edition whose narration a plan judges, in the table's order, what its narration
    meets (`foreseeing`), its readiness asked of the closure that the plan judged
    (`narrate.refusal`): each line that `filmkit narrate` refuses with, under its command, where
    the plan lists the narration; and each record of hearing ahead of the selection, where the
    plan calls the narration ready, since `all` judges the narrations it does not list."""
    from filmkit.graph import narrate_command, nodes, plan
    from filmkit.narration import narrate

    listed = {entry.key for entry in judged.entries}
    refusals, heard = [], []
    for entry in judged.closure:
        name, code = nodes.split(entry.key)
        if name != "narrate":
            continue
        readiness = narrate.refusal(code, table, judged.closure)
        stated = foreseeing(code, readiness, entry.state == plan.STALE)
        if entry.key in listed:
            refusals += [
                {"command": narrate_command(code), "line": line} for line in stated.refusals
            ]
        heard += stated.hearings
    return refusals, heard


def planned(targets: list[str], as_json: bool) -> int:
    """`filmkit plan`: each node of the targets' closure; then, under the command that builds
    the targets, `all` where none is named, each line that build refuses with, over the closure
    it judges (`build.scope`, `build.refusals`), or, where it refuses none and the host lacks no
    program its heavy work names, each refusal that stands among those nodes, in the line the
    build gives it at that node's turn without running it (`build.standing_line`); under `filmkit
    narrate` of each edition whose narration it lists, each line that the verb refuses with; each
    record of hearing that the next selection refuses, whose take the next narration makes anew,
    or whose take it keeps (`narrations`); and each host program that its heavy work's tools name
    and the host lacks (`build.missing_tools`), printed last; it writes nothing."""
    from filmkit.graph import build, build_command, chain, plan
    from filmkit.narration import admission

    try:
        table = chain.table()
        judged = plan.plan(table, targets)
        asked, keys = build.scope(table, targets)
    except ValueError as error:
        sys.exit(f"filmkit plan: {error}")
    building = [entry for entry in judged.closure if entry.key in keys]
    command = build_command(asked)
    refused = build.refusals(table, building)
    missing = build.missing_tools(table, building)
    if not (refused or missing):
        refused = [build.standing_line(e.key, e.standing) for e in build.standing(building)]
    refusals = [{"command": command, "line": said} for said in refused]
    said_by_narrations, heard = narrations(table, judged)
    refusals += said_by_narrations
    if as_json:
        stated = [entry.stated() for entry in judged.entries]
        found = {"nodes": stated, "hashed": judged.hashed, "refusals": refusals}
        print(json.dumps({**found, "hearings": heard, "missing_tools": missing}, indent=2))
        return child_processes.FINISHED
    for entry in judged.entries:
        print(line(entry))
    said = [f"{refusal['command']} refuses: {refusal['line']}" for refusal in refusals]
    said += [f"{row['edition']}: {admission.AHEAD[row['state']]}: {row['line']}" for row in heard]
    hashed = f"{judged.hashed} files hashed"
    print("\n".join(filter(None, [*said, timed(judged.entries), hashed, *missing])))
    return child_processes.FINISHED


def built(targets: list[str]) -> int:
    """`filmkit build`: each node it ran, adopted and held, each refusal and failure on standard
    error, and the build's status (`build.Built.status`)."""
    from filmkit.graph import build, chain

    stopped = "The build was stopped by {request}; the node it was running was ended with it"
    with child_processes.ending(stopped):
        try:
            done = build.build(chain.table(), targets)
        except ValueError as error:
            sys.exit(f"filmkit build: {error}")
    for key in done.ran:
        print(f"ran {key}")
    for key in done.adopted:
        print(f"adopted {key}")
    if done.held:
        print(f"held, behind a node that did not pass: {' '.join(done.held)}")
    for line in done.waiting:
        print(line)
    for said in (*done.refused, *done.failed):
        print(said, file=sys.stderr)
    return done.status


def previewed(code: str, chapter: int | None, span: str | None, audit_only: bool) -> int:
    """`filmkit preview`: the preview's exit status, or its refusal in one line
    (`filmkit.picture.preview`)."""
    from filmkit.media import MediaError
    from filmkit.picture import preview
    from filmkit.picture.errors import PictureError

    codes = editions(code)
    if len(codes) != 1:
        sys.exit(f"filmkit preview takes one edition of {', '.join(codes)}")
    try:
        return preview.preview(codes[0], chapter, span, audit_only)
    except (PictureError, MediaError) as error:
        sys.exit(str(error))


def delivered(to: str | None, dry_run: bool) -> int:
    """`filmkit deliver`: the records, then each edition's films and recorded review, asked
    before anything is copied or planned; then the delivery, or its plan."""
    import filmkit.delivery.folder as delivery_folder
    import filmkit.delivery.verification as delivery_verification
    import filmkit.repository as repository
    from filmkit.graph import verify
    from filmkit.production import UnassembledError

    try:
        verify.check()
    except verify.VerifyError as error:
        sys.exit(str(error))
    for _ in delivery_verification.qualified(technical_only=False):
        pass
    try:
        folder, rule = delivery_folder.delivery_destination(to)
        report = delivery_folder.deliver(repository.ROOT, folder, dry_run=dry_run, rule=rule)
    except (delivery_folder.DeliveryRefusedError, UnassembledError) as error:
        sys.exit(str(error))
    if dry_run:
        print(json.dumps(report, ensure_ascii=False))
        return 0
    summary = {key: report[key] for key in ("destination", "destination_rule")}
    summary |= {key: report[key] for key in ("all_match", "predecessors")}
    print(json.dumps({"members": len(report["members"]), **summary}, ensure_ascii=False))
    return 0


def released(replace: bool, dry_run: bool) -> int:
    """`filmkit release`: the record written and its assets staged, or the first refusal."""
    import filmkit.delivery.release as release
    from filmkit.delivery.reproduction import ReproductionError

    try:
        release.write(replace=replace, dry_run=dry_run)
    except ReproductionError as error:
        sys.exit(str(error))
    return 0


def published(tag: str, title: str, intro: str, chosen: str, dry_run: bool) -> int:
    """`filmkit publish`: the release published on its GitHub release page and read back, or the
    first refusal."""
    import filmkit.delivery.publish as publish
    import filmkit.repository as repository

    try:
        text = Path(intro).read_text(encoding="utf-8")
    except OSError as error:
        sys.exit(f"The intro file {intro} cannot be read: {error.strerror}")
    try:
        report = publish.publish(repository.ROOT, tag, title, text, chosen=chosen, dry_run=dry_run)
    except publish.PublishError as error:
        sys.exit(str(error))
    print(json.dumps(report, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> None:
    """Run the verb asked and exit with the status that says how it ended
    (`child_processes.FINISHED`, `REFUSED`, `UNFINISHED`), or refuse a withdrawn option
    (`WITHDRAWN`) before any word that the verb does not take."""
    parser = arguments()
    options, extra = parser.parse_known_args(argv)
    for option, replacement in WITHDRAWN.get(options.verb, {}).items():
        if getattr(options, option):
            sys.exit(f"filmkit {options.verb} {option} is withdrawn: run {replacement}")
    if extra:
        parser.error(f"unrecognized arguments: {' '.join(extra)}")
    try:
        status = ran(options)
    except Exception as error:
        refused = declaration_refused(error)
        if refused is not None:
            print(refused, file=sys.stderr)
            sys.exit(child_processes.REFUSED)
        cause = child_processes.unfinished(error)
        if cause is not None:
            print(cause, file=sys.stderr)
        else:
            traceback.print_exc(file=sys.stderr)
        sys.exit(child_processes.UNFINISHED)
    if status:
        sys.exit(status)


def declaration_refused(error: Exception) -> str | None:
    """The loader's refusal of the film's declaration (`filmkit.film.FilmError`), its problems
    in one line; None for any other error. The loader's module stands loaded once it raised one,
    and is not imported here, since loading it outside a film is itself refused."""
    loader = sys.modules.get("filmkit.film")
    if loader is None or not isinstance(error, loader.FilmError):
        return None
    return "; ".join(line for line in str(error).splitlines() if line)


def ran(options: argparse.Namespace) -> int:
    """Run the verb the options name: its status, where it returns one."""
    verb = options.verb
    if verb == "review":
        from filmkit.review import round as review_round

        review_round.run([options.command, *options.options], prog="filmkit review")
        return child_processes.FINISHED
    done = {
        "supply": lambda: supplied(options.parts),
        "check": lambda: checked(options.read_only),
        "adopt": lambda: adopted(options.tag, options.dry_run),
        "edit": lambda: edited(options.edits, options.sheets, options.successors, options.dry_run),
        "subset": lambda: subsetted(options.dry_run),
        "narrate": lambda: narrated(options.edition, options.rounds, options.takes),
        "build": lambda: built(options.targets),
        "preview": lambda: previewed(
            options.code, options.chapter, options.span, options.audit_only
        ),
        "verify": lambda: verified(
            options.technical_only, options.release, options.clean_clone, options.report
        ),
        "deliver": lambda: delivered(options.to, options.dry_run),
        "release": lambda: released(options.replace, options.dry_run),
        "publish": lambda: published(
            options.tag, options.title, options.intro, options.chosen, options.dry_run
        ),
    }.get(verb)
    if done is not None:
        return done()
    return planned(options.targets, options.json)


if __name__ == "__main__":
    from filmkit.retired import refuse

    refuse(__spec__.name)
