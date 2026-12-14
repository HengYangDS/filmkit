"""An edition's script as its readers read it.

Every reader of a script's content reads it here (`read`), but three that read and write the
edition's own file: the loader (`filmkit.declared_sources`), `filmkit edit`
(`filmkit.narration.script_edits`) and `filmkit.edition_texts`.
"""

from __future__ import annotations

import json

import filmkit.repository as repository


def read(code: str) -> dict:
    """The script of the edition `code`, as its readers read it."""
    return read_bound(code)[0]


def read_bound(code: str) -> tuple[dict, str]:
    """The script of the edition `code`, as its readers read it, and the SHA-256 of the exact
    bytes it was read from."""
    from filmkit.production import Edition

    data = (repository.ROOT / Edition(code).script).read_bytes()
    return json.loads(data), repository.content_sha(data)
