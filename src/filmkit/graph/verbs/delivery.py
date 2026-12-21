"""The delivery's verbs of the `filmkit` command: `verify`, `deliver`, `release` and `publish`
(`filmkit.graph.cli` describes each verb)."""

from __future__ import annotations

import sys
from pathlib import Path

from filmkit import surface


def verified(
    technical: bool,
    release: str | bool | None,
    clean_clone: bool,
    report: str | None,
    as_json: bool = False,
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
    judged. Its document states each edition's report with `--technical-only` and the release's
    version with `--release`."""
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
    outcome = verify.verify()
    if outcome.refusals:
        verify.report(outcome, as_json=as_json)
    editions = release = None
    if technical:
        import filmkit.delivery.verification as delivery_verification

        editions = delivery_verification.verify_editions(technical_only=True)
    if folder is not None:
        compared = reproduction.compared(folder)
        if written is not None:
            reproduction.write_report(compared, written, checkout)
        release = reproduction.judge(compared)["release"]
    return verify.report(outcome, as_json=as_json, editions=editions, release=release)


def delivered(to: str | None, dry_run: bool, as_json: bool = False) -> int:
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
        document = report
        rows = [
            ("destination", report["destination"]),
            ("destination rule", report["destination_rule"]),
            ("changes", str(len(report["changes"]))),
        ]
        state = "dry-run"
    else:
        document = {
            "destination": report["destination"],
            "destination_rule": report["destination_rule"],
            "members": len(report["members"]),
            "all_match": report["all_match"],
            "predecessors": report["predecessors"],
        }
        rows = [
            ("destination", report["destination"]),
            ("destination rule", report["destination_rule"]),
            ("members", str(len(report["members"]))),
            ("all match", "yes" if report["all_match"] else "no"),
            ("predecessors", str(report["predecessors"])),
        ]
        state = "ok" if report["all_match"] else "failed"
    if as_json:
        surface.document(document, ok=state != "failed")
    else:
        surface.frame("filmkit deliver", state, rows=rows)
    return 0


def released(replace: bool, dry_run: bool, as_json: bool = False) -> int:
    """`filmkit release`: the record written and its assets staged, or the first refusal."""
    import filmkit.delivery.release as release
    from filmkit.delivery.reproduction import ReproductionError

    try:
        release.write(replace=replace, dry_run=dry_run, json_output=as_json)
    except ReproductionError as error:
        sys.exit(str(error))
    return 0


def published(
    tag: str, title: str, intro: str, chosen: str, dry_run: bool, as_json: bool = False
) -> int:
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
    state = "dry-run" if dry_run else "ok"
    if as_json:
        surface.document(report)
    else:
        rows = [
            ("tag", report["tag"]),
            ("set", report["set"]),
            ("assets", ", ".join(report["assets"])),
        ]
        if dry_run:
            rows.append(("notes", report["notes"]))
        else:
            rows += [
                ("uploaded", ", ".join(report["uploaded"])),
                ("skipped", ", ".join(report["skipped"])),
                ("published", "yes" if report["published"] else "no"),
            ]
        surface.frame("filmkit publish", state, rows=rows)
    return 0
