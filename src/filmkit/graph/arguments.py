"""The `filmkit` command's parser: its verbs, their options and the withdrawn ones."""

from __future__ import annotations

import argparse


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
        "adopt",
        help="move the film's engine pins to a release from the release's record at TAG",
    )
    adopting.add_argument("tag", metavar="TAG", help="the engine release tag to adopt, as v0.48.0")
    adopting.add_argument(
        "--dry-run", action="store_true", help="report the changes, write nothing"
    )
    editing = verbs.add_parser(
        "edit",
        help="apply exact edits, an edits file's or the sheets', or write renamed keys",
    )
    asked = editing.add_mutually_exclusive_group(required=True)
    asked.add_argument("--edits", metavar="FILE", help="the edits file, JSON")
    asked.add_argument(
        "--sheets",
        metavar="FILE",
        help="the film's table of the sheets put to the owner, TOML",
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
        "--edition",
        default="all",
        metavar="CODE|all",
        help="the edition, or every one (all)",
    )
    narrating.add_argument("--rounds", type=int, default=2, help="rounds of candidates")
    narrating.add_argument(
        "--takes",
        type=int,
        default=3,
        help="candidates for a refused thought in a round",
    )
    qualifying = verbs.add_parser(
        "qualify",
        help="narrate an edition once from a candidate reference and record its readings",
    )
    qualifying.add_argument("--edition", required=True, metavar="CODE", help="the edition")
    qualifying.add_argument("--record", required=True, help="the record of the candidate's voice")
    qualifying.add_argument("--recording", required=True, help="the candidate recording")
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
        "targets",
        nargs="*",
        metavar="TARGET",
        help="as plan takes them; all where none",
    )
    previewing = verbs.add_parser(
        "preview",
        help="stage, judge and draw a stretch of an edition at 1080p with its sound",
    )
    previewing.add_argument("code", metavar="CODE", help="the edition")
    stretch = previewing.add_mutually_exclusive_group()
    stretch.add_argument("--chapter", type=int, metavar="N", help="the seconds of chapter N")
    stretch.add_argument("--span", metavar="S-E", help="whole seconds from S to E")
    previewing.add_argument(
        "--audit-only",
        action="store_true",
        help="stage and judge the stretch; draw nothing",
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
        "options",
        nargs=argparse.REMAINDER,
        help="the command's options; --help lists them",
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
        "--replace",
        action="store_true",
        help="replace a release folder that holds other bytes",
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
    for verb, sub in verbs.choices.items():
        if verb != "plan":
            sub.add_argument(
                "--json",
                action="store_true",
                help="write the result as one JSON document",
            )
    for verb, withdrawn in WITHDRAWN.items():
        for option in withdrawn:
            verbs.choices[verb].add_argument(
                option, action="store_true", dest=option, help=argparse.SUPPRESS
            )
    return parser
