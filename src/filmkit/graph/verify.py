"""`filmkit verify`: every input and output of every standing record hashed, partial records
included, and the build refused unless every node of the table is fresh and passed and every
byte is accounted for (design decision 6 of record-every-run, 11 of build-a-film-by-its-verbs).

It refuses, each named in one line: bytes that no record of its writer accounts for,
which a writer the table does not know left, and a file whose size and time held while its
digest changed, which the plan's comparison by size and time cannot see, each with every node
whose record binds it; the nodes of the table without a record, together; and each other node
that is not fresh, stale with its reasons (a run that did not pass among them), kept until a
build adopts it, behind, or waiting with the gates that hold it. It writes no file; the verb's
one file is the report that `--report` names, written after the comparison
(`filmkit.delivery.reproduction`).

A review round's preparation and a release's record run `check` before they write anything.
"""

from __future__ import annotations

from dataclasses import dataclass

from filmkit.graph import narrate_command, nodes, plan, target

# What a refusal says of a path, by the kind of reason it refuses.
SAYS = {
    "unaccounted": "its bytes are accounted for by no record of its writer",
    "blind": "it changed while keeping its size and time",
}


class VerifyError(ValueError):
    """Bytes that no record accounts for, or a change that kept a file's size and time."""


@dataclass(frozen=True)
class Verified:
    """What `verify` found: its refusals, each in one line, and how many files it hashed."""

    refusals: tuple[str, ...]
    hashed: int


def unfinished(entry: plan.Entry) -> str:
    """A node that is not fresh, in one line: its state and why."""
    if entry.state == plan.WAITING:
        held = ", ".join(f"{gate} ({state})" for gate, state in entry.held.items())
        return f"{entry.key}: waiting for {held}"
    why = "; ".join(reason.text for reason in entry.reasons)
    return f"{entry.key}: {entry.state}" + (f": {why}" if why else "")


def to_build(entry: plan.Entry, table: nodes.Table) -> str:
    """A node of `table` that is not fresh, in one line with the verb that runs it, as a verb that
    the plan holds names it (`filmkit narrate` and `filmkit preview`): a node the build runs by
    `filmkit build`, a narration, which the build does not run, by `filmkit narrate`."""
    node, code = nodes.split(entry.key)
    runs = table.node(entry.key)[0].run is not None
    return f"{unfinished(entry)} ({target(node, code) if runs else narrate_command(code)})"


def verify(table: nodes.Table | None = None) -> Verified:
    """Hash every file every standing record states, and judge the build by decision 6."""
    planned = plan.plan(table, full=True)
    refused = dict.fromkeys(
        (reason.kind, reason.path)
        for entry in planned.entries
        for reason in entry.reasons
        if reason.kind in plan.REFUSED and reason.path
    )
    refusals = []
    for kind, path in refused:
        binders = {e.key for e in planned.entries for r in e.reasons if r.path == path}
        refusals.append(f"{path}: {SAYS[kind]}; it is bound by {', '.join(sorted(binders))}")
    unrecorded = [e.key for e in planned.entries if [r.text for r in e.reasons] == ["no record"]]
    if unrecorded:
        refusals.append(f"no record: {', '.join(unrecorded)}")
    refusals += [
        unfinished(e) for e in planned.entries if e.state != plan.FRESH and e.key not in unrecorded
    ]
    return Verified(tuple(refusals), planned.hashed)


def check(table: nodes.Table | None = None) -> Verified:
    """Verify, refusing with its lines where it refuses."""
    verified = verify(table)
    if verified.refusals:
        raise VerifyError("filmkit verify refuses: " + "; ".join(verified.refusals))
    return verified


def run(table: nodes.Table | None = None, *, as_json: bool = False) -> int:
    """Verify, then render what it found, as the frame or under `as_json` the document, and
    return the command's exit status: 1 where it refuses."""
    return report(verify(table), as_json=as_json)


def report(
    verified: Verified,
    *,
    as_json: bool = False,
    editions: list[dict] | None = None,
    release: str | None = None,
) -> int:
    """Render what `verify` found, as the frame or under `as_json` the document, with each
    edition's report that `--technical-only` gave and the release's version that `--release`
    compared, and return the command's exit status: 1 where it refuses."""
    from filmkit import surface

    files = f"{verified.hashed} files hashed"
    if verified.refusals:
        count = len(verified.refusals)
        surface.problem(
            surface.Problem(
                title=f"filmkit verify refuses the build ({count} refusal{'s' * (count != 1)})",
                evidence="\n".join(verified.refusals),
                impact="the build is not verified, so no delivery or release may be made from it",
                fix="run `filmkit plan` for each node's state and why; `filmkit build` makes "
                "the nodes fresh",
            ),
            command="filmkit verify",
            as_json=as_json,
            status=1,
        )
    fields = {"verdict": "pass", "hashed": verified.hashed, "refusals": []}
    rows = [
        ("hashed", files),
        ("state", "every node is fresh and passed, every byte is accounted for"),
    ]
    if editions is not None:
        fields["editions"] = editions
        rows.append(
            (
                "editions",
                ", ".join(
                    f"{each['language']} {each['verdict']} ({each['scope']})" for each in editions
                ),
            )
        )
    if release is not None:
        fields["release"] = release
        rows.append(("release", release))
    if as_json:
        surface.document(fields)
    else:
        surface.frame("filmkit verify", "pass", rows=rows)
    return 0
