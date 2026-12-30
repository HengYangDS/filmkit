"""Where an edition's files stand, each derived from its code and the film's file prefix (design
decision 1 of treat-languages-as-equals): the one place rule, which loads nothing, so that the
declaration's model (`filmkit.film`), its loader's refusals (`filmkit.declared_sources`) and the
table of withdrawn keys (`filmkit.withdrawn`) each read it."""

from __future__ import annotations

from typing import NamedTuple

# The files every edition's folder holds: its script and its cast.
SCRIPT, CAST = "film-script.json", "voice-reference.json"
# The fields of an edition's places whose files the engine writes whole, each as the JSON object it
# holds in the engine's form (`filmkit.repository.serialized`): `filmkit edit` writes the three,
# and the binding of an audition's or a convergence's choices the cast. With the release record
# (`filmkit.repository.RELEASE_RECORD`) they are the sources the engine writes, which `filmkit
# check` holds to that form (design decision 2 of declare-the-sources-the-engine-writes).
WRITTEN = ("script", "cast", "readings")
# The recording every edition's reference derives from, one for the film.
IDENTITY = "assets/audio/narrator-identity.wav"
# The folder of the recordings the sound gate is held to (`filmkit.soundtrack.calibration`).
CALIBRATION = "assets/audio/calibration"
# The folder of a film's own language declarations, below the film's root.
LANGUAGES = "languages"
# The film's text review record: the script digests an independent recheck passed, and its verdict
# (`filmkit.review.text_review`).
TEXT_REVIEW = "content/review/text-review.json"


class Places(NamedTuple):
    """Where an edition's files stand: its folder below `content/`, its script, cast,
    pronunciation, readings and picture there, its reference recording below `assets/audio/` and
    its cover below `assets/cover/`."""

    folder: str
    script: str
    cast: str
    pronunciation: str
    readings: str
    picture: str
    reference: str
    cover: str


def places(code: str, slug: str) -> Places:
    """An edition's places, from its code and the film's file prefix."""
    folder = f"content/{code}"
    return Places(
        folder,
        f"{folder}/{SCRIPT}",
        f"{folder}/{CAST}",
        f"{folder}/pronunciation.json",
        f"{folder}/readings.json",
        f"{folder}/picture.json",
        f"assets/audio/{code}/narration-reference.wav",
        f"assets/cover/{slug}-cover-{code}.png",
    )


def rate_reference(reference: str, tempo: float) -> str:
    """Where an edition's rate reference at `tempo` stands: beside its reference recording, at
    `reference`, named by its tempo (design decision 3 of control-the-speaking-rate)."""
    return f"{reference.removesuffix('.wav')}-tempo-{tempo}.wav"


def calibration(code: str, thought: str) -> str:
    """Where a recording that holds the sound gate to a finding in one of an edition's thoughts
    stands, its record beside it by the same name (`filmkit.soundtrack.calibration`)."""
    return f"{CALIBRATION}/{code}-{thought}.wav"


def language(code: str) -> str:
    """Where a film declares a language the engine does not hold: below `languages/`, by its
    code (`filmkit.languages.admit`)."""
    return f"{LANGUAGES}/{code}.toml"
