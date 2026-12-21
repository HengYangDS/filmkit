"""The `filmkit` console command: a film's build by its verbs (design decision 10 of
record-every-run, 17 of build-a-film-by-its-verbs, 1 and 7 of preview-a-stretch).

Usage: filmkit supply [PART...] [--json]
       filmkit check [--read-only] [--json]
       filmkit adopt TAG [--dry-run] [--json]
       filmkit edit (--edits FILE | --sheets FILE | --successors) [--dry-run] [--json]
       filmkit subset [--dry-run] [--json]
       filmkit narrate [--edition CODE|all] [--rounds N] [--takes N] [--json]
       filmkit qualify --edition CODE --record FILE --recording FILE [--json]
       filmkit plan [TARGET...] [--json]
       filmkit build [TARGET...] [--json]
       filmkit preview CODE [--chapter N | --span S-E] [--audit-only] [--json]
       filmkit verify [--technical-only] [--release [DIR] [--clean-clone] [--report FILE]] [--json]
       filmkit review [--json] prepare|record ...
       filmkit deliver [--to DIR] [--dry-run] [--json]
       filmkit release [--replace] [--dry-run] [--json]
       filmkit publish TAG --title TITLE --intro FILE [--set viewing|all] [--dry-run] [--json]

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
- `qualify` narrates every thought of an edition once from a candidate reference recording, in a
  copy of the film outside it, and records what the edition's lines say of its first takes, its
  fit and its pitch below `build/evidence/qualification/` (`filmkit.narration.qualification`):
  heavy work that writes nothing else of the film. It exits 1 where the reference does not
  qualify; the `reference` edit binds only a recording that qualified.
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

Without `--json`, a verb prints a frame on standard output: the command and its state, then
labelled rows, then the reasons; with `--json`, standard output holds one JSON document and
nothing else (`filmkit.surface`). A refusal is a problem frame on standard error, and under
`--json` its refusal document on standard output as well; the command exits 1, a declaration that
the loader refuses among them (`declaration_refused`). A command that cannot finish exits 2: a
tool the host lacks, or no film where it runs, is named in one line, and any other exception is
logged with its traceback and named in the problem; an interrupted one exits with the status
that names its request (design decision 19). A target that names no node is refused in one line
that names the nodes. A withdrawn option stands in no help and is refused, wherever it stands
among the verb's words, in one line that names what replaced it, before the verb runs
(`WITHDRAWN`).
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from typing import TYPE_CHECKING, Any

import filmkit.child_processes as child_processes
from filmkit import surface
from filmkit.graph.arguments import WITHDRAWN, arguments
from filmkit.graph.verbs import delivery, narration

if TYPE_CHECKING:
    from filmkit.graph import plan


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


def shown(value: Any) -> str:
    """A report's value as a frame shows it: a string as it stands, anything else as JSON."""
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def reported(command: str, report: dict, *, as_json: bool, state: str = "ok") -> int:
    """A verb's report as the document under `as_json`, else as a frame with one row per key."""
    if as_json:
        surface.document(report)
    else:
        surface.frame(command, state, rows=[(key, shown(value)) for key, value in report.items()])
    return child_processes.FINISHED


def checked(read_only: bool, as_json: bool = False) -> int:
    """`filmkit check`: the node's run, which records it, or with `read_only` the questions
    asked and no file written; the exit status, 1 where a question found anything. A pass states
    what it read of the source and names what was not judged (`filmkit.check.passed`). The
    declaration is read before the node table loads: where the loader finds a problem in it, the
    check refuses as the read-only mode does and writes nothing, since no node table loads."""
    import filmkit.check as source_check
    import filmkit.repository as repository

    if read_only or source_check.loaded(repository.ROOT):
        verdict = source_check.asked(repository.ROOT, write=False)
    else:
        from filmkit.graph import runs

        with runs.run(None, "check"):
            verdict = source_check.run()
    if verdict["outcome"] != "pass":
        findings = [
            f"{name}: {text}" for name, texts in verdict["findings"].items() for text in texts
        ]
        count = len(findings)
        surface.problem(
            surface.Problem(
                title=f"filmkit check refuses the sources: {count} finding{'s' * (count != 1)}",
                evidence="\n".join(findings),
                impact="a build refuses the film's sources while a finding stands",
                fix="fix each finding and run `filmkit check` again",
            ),
            command="filmkit check",
            as_json=as_json,
            status=child_processes.REFUSED,
        )
    passed = source_check.passed(verdict)
    if as_json:
        surface.document({"verdict": "pass", "passed": passed, "findings": verdict["findings"]})
    else:
        surface.frame("filmkit check", "pass", rows=[("state", passed)])
    return child_processes.FINISHED


def adopted(tag: str, dry_run: bool, as_json: bool = False) -> int:
    """`filmkit adopt`: the film's pins and documents written to the release the tag names, from
    the release's record at the tag, or with `dry_run` reported alone; or the refusal of one that
    cannot be adopted."""
    import filmkit.adopt as adoption
    import filmkit.repository as repository

    try:
        report = adoption.adopt(repository.ROOT, tag, dry_run=dry_run)
    except adoption.AdoptError as error:
        sys.exit(f"filmkit adopt: {error}")
    return reported("filmkit adopt", report, as_json=as_json)


def supplied(parts: list[str], as_json: bool = False) -> int:
    """`filmkit supply`: what was supplied of the parts named, every part where none is named,
    or the refusal of a word that names no part, of what differs from its pin or of what could not
    be fetched."""
    import filmkit.supply as supply

    try:
        report = supply.supply(parts)
    except supply.SupplyError as error:
        sys.exit(str(error))
    return reported("filmkit supply", report, as_json=as_json)


def edited(
    edits: str | None,
    sheets: str | None,
    successors: bool,
    dry_run: bool,
    as_json: bool = False,
) -> int:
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
    return reported("filmkit edit", report, as_json=as_json, state="dry-run" if dry_run else "ok")


def subsetted(dry_run: bool, as_json: bool = False) -> int:
    """`filmkit subset`: each declared subset cut and written where its bytes change, or with
    `dry_run` reported alone; or the refusal of a subset that cannot be cut."""
    import filmkit.film as film
    from filmkit.picture import subsets

    try:
        report = subsets.cut(film.FILM.picture, dry_run=dry_run)
    except subsets.SubsetError as error:
        sys.exit(f"filmkit subset: {error}")
    return reported("filmkit subset", report, as_json=as_json, state="dry-run" if dry_run else "ok")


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
    said_by_narrations, heard = narration.narrations(table, judged)
    refusals += said_by_narrations
    if as_json:
        stated = [entry.stated() for entry in judged.entries]
        found = {"nodes": stated, "hashed": judged.hashed, "refusals": refusals}
        surface.document({**found, "hearings": heard, "missing_tools": missing})
        return child_processes.FINISHED
    rows: list[tuple[str, str]] = []
    reasons: list[str] = []
    for entry in judged.entries:
        seconds = "no seconds" if entry.seconds is None else f"{entry.seconds:.1f} s"
        ready = "ready" if entry.ready else "not ready"
        value = f"{entry.state}, {ready}, {entry.host_class} (expected {entry.expected}), {seconds}"
        if entry.standing:
            value += f"; its refusal stands, so no build runs it: {entry.standing}"
        rows.append((entry.key, value))
        reasons += [f"{entry.key}: {reason.text}" for reason in entry.reasons]
    said = [f"{refusal['command']} refuses: {refusal['line']}" for refusal in refusals]
    said += [f"{row['edition']}: {admission.AHEAD[row['state']]}: {row['line']}" for row in heard]
    rows.append(("hashed", f"{judged.hashed} files hashed"))
    spans = timed(judged.entries)
    if spans:
        rows.append(("last runs", spans))
    state = "refused" if refusals or missing else "ok"
    surface.frame("filmkit plan", state, rows=rows, reasons=[*reasons, *said, *missing])
    return child_processes.FINISHED


def built(targets: list[str], as_json: bool = False) -> int:
    """`filmkit build`: each node it ran, adopted and held as rows, each refusal, failure and
    waiting line as a reason, and the build's status (`build.Built.status`)."""
    from filmkit.graph import build, chain

    stopped = "The build was stopped by {request}; the node it was running was ended with it"
    with child_processes.ending(stopped):
        try:
            done = build.build(chain.table(), targets)
        except ValueError as error:
            sys.exit(f"filmkit build: {error}")
    report = {
        "ran": list(done.ran),
        "adopted": list(done.adopted),
        "held": list(done.held),
        "waiting": list(done.waiting),
        "refused": list(done.refused),
        "failed": list(done.failed),
    }
    state = {0: "pass", 1: "refused", 2: "failed"}.get(done.status, "failed")
    if as_json:
        surface.document(report, ok=done.status == 0)
    else:
        rows = []
        if done.ran:
            rows.append(("ran", ", ".join(done.ran)))
        if done.adopted:
            rows.append(("adopted", ", ".join(done.adopted)))
        if done.held:
            rows.append(("held", "behind a node that did not pass: " + " ".join(done.held)))
        surface.frame(
            "filmkit build",
            state,
            rows=rows,
            reasons=[*done.waiting, *done.refused, *done.failed],
        )
    return done.status


def previewed(
    code: str,
    chapter: int | None,
    span: str | None,
    audit_only: bool,
    as_json: bool = False,
) -> int:
    """`filmkit preview`: the preview's exit status, or its refusal in one line
    (`filmkit.picture.preview`)."""
    from filmkit.media import MediaError
    from filmkit.picture import preview
    from filmkit.picture.errors import PictureError

    codes = narration.editions(code)
    if len(codes) != 1:
        sys.exit(f"filmkit preview takes one edition of {', '.join(codes)}")
    try:
        return preview.preview(codes[0], chapter, span, audit_only, as_json=as_json)
    except (PictureError, MediaError) as error:
        sys.exit(str(error))


def main(argv: list[str] | None = None) -> None:
    """Run the verb asked and exit with the status that says how it ended
    (`child_processes.FINISHED`, `REFUSED`, `UNFINISHED`), or refuse a withdrawn option
    (`WITHDRAWN`) before any word that the verb does not take. A refusal is the problem frame on
    standard error, and under `--json` its document on standard output as well."""
    parser = arguments()
    options, extra = parser.parse_known_args(argv)
    as_json = bool(getattr(options, "json", False)) or (
        options.verb == "review" and "--json" in options.options
    )
    command = f"filmkit {options.verb}"
    for option, replacement in WITHDRAWN.get(options.verb, {}).items():
        if getattr(options, option):
            surface.problem(
                surface.Problem(title=f"{command} {option} is withdrawn: run {replacement}"),
                command=command,
                as_json=as_json,
                status=child_processes.REFUSED,
            )
    if extra:
        parser.error(f"unrecognized arguments: {' '.join(extra)}")
    try:
        status = ran(options)
    except SystemExit as stopped:
        if isinstance(stopped.code, str):
            surface.problem(
                surface.Problem(title=stopped.code),
                command=command,
                as_json=as_json,
                status=child_processes.REFUSED,
            )
        raise
    except Exception as error:
        refused = declaration_refused(error)
        if refused is not None:
            surface.problem(
                surface.Problem(
                    title=refused,
                    evidence="the film's declaration content/film.toml does not load",
                    fix="fix the declaration the loader refuses and run the verb again",
                ),
                command=command,
                as_json=as_json,
                status=child_processes.REFUSED,
            )
        cause = child_processes.unfinished(error)
        if cause is not None:
            surface.problem(
                surface.Problem(title=str(cause)),
                command=command,
                as_json=as_json,
                status=child_processes.UNFINISHED,
            )
        surface.log(
            "filmkit.failure",
            level="error",
            verb=options.verb,
            error=f"{type(error).__name__}: {error}",
            traceback=traceback.format_exc(),
        )
        surface.problem(
            surface.Problem(
                title=f"{type(error).__name__}: {error}",
                evidence="the command raised an exception it does not handle",
                fix="the logged traceback on standard error names where it failed",
            ),
            command=command,
            as_json=as_json,
            status=child_processes.UNFINISHED,
        )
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
    as_json = bool(getattr(options, "json", False))
    if verb == "review":
        from filmkit.review import round as review_round

        args = [options.command, *options.options]
        if as_json and "--json" not in args:
            args.append("--json")
        review_round.run(args, prog="filmkit review")
        return child_processes.FINISHED
    done = {
        "supply": lambda: supplied(options.parts, as_json),
        "check": lambda: checked(options.read_only, as_json),
        "adopt": lambda: adopted(options.tag, options.dry_run, as_json),
        "edit": lambda: edited(
            options.edits, options.sheets, options.successors, options.dry_run, as_json
        ),
        "subset": lambda: subsetted(options.dry_run, as_json),
        "narrate": lambda: narration.narrated(
            options.edition, options.rounds, options.takes, as_json
        ),
        "qualify": lambda: narration.qualified(
            options.edition, options.record, options.recording, as_json
        ),
        "build": lambda: built(options.targets, as_json),
        "preview": lambda: previewed(
            options.code, options.chapter, options.span, options.audit_only, as_json
        ),
        "verify": lambda: delivery.verified(
            options.technical_only,
            options.release,
            options.clean_clone,
            options.report,
            as_json,
        ),
        "deliver": lambda: delivery.delivered(options.to, options.dry_run, as_json),
        "release": lambda: delivery.released(options.replace, options.dry_run, as_json),
        "publish": lambda: delivery.published(
            options.tag,
            options.title,
            options.intro,
            options.chosen,
            options.dry_run,
            as_json,
        ),
    }.get(verb)
    if done is not None:
        return done()
    return planned(options.targets, options.json)


if __name__ == "__main__":
    from filmkit.retired import refuse

    refuse(__spec__.name)
