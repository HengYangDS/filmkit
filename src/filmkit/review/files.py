"""The files a review round reads: its directory, the files a step requires and its reviews.

Each step of `filmkit.review.round` refuses a missing input with `ReviewError` before it moves or
writes anything, and the reviewer prompts cite a path below the film's root as ROOT/<path>. A
round's directory is round-<n> below `REVIEWS`, and n is the round's number, 0 or more; its
folder of films bears the same name below `FILMS`.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import filmkit.repository as repository
from filmkit.production import CODES
from filmkit.review import ReviewError

# Below the film's root, the folder that holds each review round's directory.
REVIEWS = Path("build/evidence/reviews")
# Below the film's root, the folder that holds each round's folder of films: the members a
# delivery would hold, laid out as it holds them, which the round's reviewers read (design
# decision 6 of key-outputs-by-their-inputs).
FILMS = Path("build/artifacts/review")
# The name of a round's directory, which holds the round's number.
ROUND_NAME = re.compile(r"round-(\d+)")
# The files of a round's directory that its preparation writes and a build's cleanup reads (design
# decision 9 of key-outputs-by-their-inputs): each edition's reviewer prompt, the binding of the
# delivery members whose players the round read back, and the list of the places that `{outputs}`
# named with their SHA-256 (`filmkit.review.prompts`).
PROMPT = "prompt-{code}.md"
BINDING = "player-check-artifacts.json"
OUTPUTS = "outputs.json"


def cited(path: Path) -> str:
    """A path as the prompts cite it: ROOT/<path> inside the repository."""
    text = repository.relative(path)
    return text if Path(text).is_absolute() else f"ROOT/{text}"


def present(paths: list[Path]) -> list[Path]:
    """The given files, refused when any is missing."""
    missing = [repository.relative(path) for path in paths if not path.is_file()]
    if missing:
        msg = f"missing {', '.join(missing)}"
        raise ReviewError(msg)
    return paths


def round_directory(number: int) -> Path:
    """The directory of the round of that number, refused for a number below 0: no round's
    directory bears such a name (`ROUND_NAME`), so no later step would find the round."""
    if number < 0:
        msg = f"a round's number is 0 or more, not {number}"
        raise ReviewError(msg)
    return repository.ROOT / REVIEWS / f"round-{number}"


def round_films(directory: Path) -> Path:
    """The folder of films of the round whose directory this is."""
    return repository.ROOT / FILMS / directory.name


def round_number(directory: Path) -> int | None:
    """The number of the round whose directory this is, or None for a folder of another name."""
    name = ROUND_NAME.fullmatch(directory.name)
    return None if name is None else int(name[1])


def review_files(directory: Path, code: str) -> tuple[Path, Path]:
    """An edition's review and its report in a round's directory, under the names its reviewer
    writes them: review-<code>.json and <code>-review.md. The one place the engine names them."""
    return directory / f"review-{code}.json", directory / f"{code}-review.md"


def edition_review(path: Path, code: str) -> tuple[dict, dict]:
    """A round's review file and its entry for one edition, refused when either is absent or is
    no object."""
    review = repository.read(present([path])[0])
    editions = review.get("editions") if isinstance(review, dict) else None
    entry = editions.get(code) if isinstance(editions, dict) else None
    if not isinstance(entry, dict):
        msg = f"{repository.relative(path)} reviews no {code} edition"
        raise ReviewError(msg)
    return review, entry


def round_findings(directory: Path) -> dict[str, list[str]]:
    """Each edition's finding identifiers in a round's reviews, in the order its review gives them.

    They are every `findings[].id` of each edition's review (`review_files`). Refused unless both
    reviews exist, each lists its findings as objects with a string `id`, and each identifier
    names one finding, so that a disposition keyed by an identifier answers one finding.
    """
    findings = {}
    for code in CODES:
        listed = edition_review(review_files(directory, code)[0], code)[1].get("findings")
        if not isinstance(listed, list) or not all(
            isinstance(finding, dict) and isinstance(finding.get("id"), str) for finding in listed
        ):
            msg = (
                f"{repository.relative(directory)} lists the {code} edition's findings without a "
                "string id for each"
            )
            raise ReviewError(msg)
        findings[code] = [finding["id"] for finding in listed]
    counts = Counter(name for names in findings.values() for name in names)
    repeated = ", ".join(name for name, count in counts.items() if count > 1)
    if repeated:
        msg = f"{repository.relative(directory)} gives {repeated} to more than one finding"
        raise ReviewError(msg)
    return findings
