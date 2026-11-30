"""The one way the engine runs Git: in the environment the engine gives Git alone, reading none of
the host's Git configuration, Git variables, per-user Git files or credential files, with no
askpass program or prompt and over no transport but `TRANSPORTS` (design decision 2 of
check-the-source-at-its-pin; design decision 9 of rebuild-a-release-from-a-clean-clone).

The supply's fetch (`filmkit.supply`) and the clean-clone check (`filmkit.delivery.clean_clone`)
run each Git command through `git`, each with a deadline of its own; this module runs no command
of its own. A person who clones a release's tag by hand gives Git the same environment, as
`docs/build-a-film.md` points here for it: the host's Git variables and `PER_USER` unset, `HOME` a
new empty folder, and the variables of `ALONE`.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

# The transports Git may take, whatever address a command names.
TRANSPORTS = ("https", "http", "file")
# Git's own variables as the engine runs it, in place of every Git variable of the host's
# environment: none of the host's Git configuration, global or system, no askpass program, no
# terminal prompt, no transport but `TRANSPORTS` and no object fetched on the way.
ALONE = {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_ASKPASS": "",
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_ALLOW_PROTOCOL": ":".join(TRANSPORTS),
    "GIT_NO_LAZY_FETCH": "1",
}
# The host's variable beside Git's own through which Git finds its per-user files, its ignore and
# attributes files among them, whatever `GIT_CONFIG_GLOBAL` names: dropped, so that Git looks for
# them below the home folder the runner gives it.
PER_USER = "XDG_CONFIG_HOME"


def git(
    home: Path, *arguments: str, deadline: float, given: bytes | None = None
) -> subprocess.CompletedProcess:
    """A Git command in the environment the engine gives Git: the host's variables but Git's own
    and `PER_USER`, with `ALONE`'s in their place and `home` as Git's home folder, which holds no
    file of the host's (no credential file, no Git configuration); its standard input closed or
    carrying `given` alone; ended past `deadline` seconds (`subprocess.TimeoutExpired`)."""
    feed = {"stdin": subprocess.DEVNULL} if given is None else {"input": given}
    host = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith("GIT_") and name != PER_USER
    }
    return subprocess.run(
        ["git", *arguments],
        env=host | ALONE | {"HOME": str(home)},
        capture_output=True,
        timeout=deadline,
        check=False,
        **feed,
    )
