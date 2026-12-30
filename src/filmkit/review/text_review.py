"""The text review record: each edition's script digest that an independent recheck judged, and
its verdict.

A film that declares `[text_review] required = true` narrates an edition only after a passing
entry covers its current script (design decision 5 of decide-before-heavy-work). The record is
the tracked source `content/review/text-review.json`, which a film's session writes after the
recheck: `schema_version` 1 and `editions`, keyed by the film's declared edition codes, each
entry holding `script_sha256`, 64 lowercase hexadecimal digits as `repository.sha` gives the
script, and `verdict`, `pass` or `fail`.
"""

from __future__ import annotations

import json
import re

import filmkit.repository as repository
from filmkit import film
from filmkit.places import TEXT_REVIEW
from filmkit.production import Edition

SCHEMA_VERSION = 1
VERDICTS = ("pass", "fail")
SHA = re.compile(r"\A[0-9a-f]{64}\Z")
RECORD_KEYS = ("schema_version", "editions")
ENTRY_KEYS = ("script_sha256", "verdict")


class TextReviewError(ValueError):
    """The text review record is missing, unreadable or of another form."""


def refusal_problem(data: object, codes: tuple[str, ...]) -> str | None:
    """The line that refuses a record of another form (`TextReviewError`), naming the record and
    the problem; None where the record has the form the film-engine specification states."""
    if not isinstance(data, dict):
        return f"{TEXT_REVIEW} is not a JSON object"
    extra = sorted(set(data) - set(RECORD_KEYS))
    if extra:
        return f"{TEXT_REVIEW} holds an unknown key {extra[0]!r}"
    version = data.get("schema_version")
    if type(version) is not int or version != SCHEMA_VERSION:
        return f"{TEXT_REVIEW} has schema_version {version!r}; it must be {SCHEMA_VERSION}"
    editions = data.get("editions")
    if not isinstance(editions, dict):
        return f"{TEXT_REVIEW} holds no editions object"
    for code, entry in editions.items():
        if code not in codes:
            return f"{TEXT_REVIEW} names edition {code!r}, which the film does not declare"
        if not isinstance(entry, dict) or set(entry) != set(ENTRY_KEYS):
            return f"{TEXT_REVIEW} entry for {code} must hold exactly {' and '.join(ENTRY_KEYS)}"
        digest, verdict = entry["script_sha256"], entry["verdict"]
        if not isinstance(digest, str) or not SHA.match(digest):
            return (
                f"{TEXT_REVIEW} entry for {code} has script_sha256 {digest!r}, "
                "not 64 lowercase hexadecimal digits"
            )
        if verdict not in VERDICTS:
            return (
                f"{TEXT_REVIEW} entry for {code} has verdict {verdict!r}; "
                f"it must be {' or '.join(VERDICTS)}"
            )
    return None


def entries(record: dict | None = None) -> dict[str, dict]:
    """The record's entries, refusing a missing, unreadable or malformed record with
    `TextReviewError`; `record` is the record's parsed object where a caller already holds it."""
    if record is None:
        path = repository.ROOT / TEXT_REVIEW
        try:
            record = json.loads(path.read_text())
        except FileNotFoundError:
            raise TextReviewError(f"{TEXT_REVIEW} is missing") from None
        except OSError as error:
            raise TextReviewError(f"{TEXT_REVIEW} cannot be read: {error}") from None
        except ValueError as error:
            raise TextReviewError(f"{TEXT_REVIEW} cannot be read as JSON: {error}") from None
    problem = refusal_problem(record, tuple(film.FILM.editions))
    if problem:
        raise TextReviewError(problem)
    return record["editions"]


def refusal(code: str) -> str | None:
    """The line that refuses an edition's narration when the film declares the text review
    required and the record holds no passing entry for the script's SHA-256 now; None otherwise
    or where the film does not declare it."""
    if not film.FILM.text_review.required:
        return None
    try:
        found = entries()
    except TextReviewError as error:
        return f"{error}: narration of {code} requires a passed text review of its current script"
    if code not in found:
        return (
            f"{TEXT_REVIEW} has no entry for {code}: "
            "narration requires a passed text review of its current script"
        )
    entry = found[code]
    if entry["verdict"] != "pass":
        return (
            f"{TEXT_REVIEW} records verdict {entry['verdict']} for {code}: "
            "narration requires a passed text review of its current script"
        )
    current = repository.sha(Edition(code).script)
    if entry["script_sha256"] != current:
        return (
            f"{TEXT_REVIEW} records script_sha256 {entry['script_sha256']} for {code}, "
            f"but the script's is {current} now: the text changed after the review"
        )
    return None
