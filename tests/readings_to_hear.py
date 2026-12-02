"""What tests of several folders share of the readings to hear (design decisions 6 and 7 of
carry-each-reading-to-the-voice): an assembled Chinese edition whose occurrences its listening
plan lists and the delivery waits for, read through the voice's tokenizer that the bootstrap
supplied."""

from pathlib import Path

import sourced

import filmkit.film as film
import filmkit.narration.readings as readings
import filmkit.narration.voice_readings as voice_readings
import filmkit.repository as repository
import filmkit.review.listening_plan as review_listening_plan
from filmkit.narration.snapshots import VOICE
from filmkit.production import Edition

# The voice is given 逐步 | 形 | 成长 | 期 | 习惯 | 。, whose token 成长 reads 长 of 长期 zhǎng,
# and 以 | 指南 | 原文 | 为准 | 。, whose token 为准 holds no word of the phrase dictionary.
LONG_TERM, AS_STATED = "逐步形成长期习惯。", "以指南原文为准。"
REASON = "长期 is a long term; the voice is given 形 | 成长 | 期."
WORDS = [
    {"term": "长期", "kind": "contextual-mandarin-word", "target_reading": "cháng qī"}
    | {"dictionary_disagreement": "长期 is a long term.", "token_disagreement": REASON},
    {"term": "为准", "kind": "contextual-mandarin-word", "target_reading": "wéi zhǔn"}
    | {"dictionary_disagreement": "为准 takes 为 as 作为; the dictionary reads it wèi."},
]
# The owner's hearing that `assembled` records, but for its take.
HEARD = {"listener": film.FILM.author, "date": "2026-12-03"}


def assembled(
    root: Path,
    monkeypatch,
    thoughts: tuple[str, ...] = (LONG_TERM, AS_STATED),
    *,
    source: str = "s",
    heard: tuple[str, ...] = (),
    rules: tuple[dict, ...] = (),
    words: tuple[dict, ...] = tuple(WORDS),
    heard_as: str | None = None,
) -> Edition:
    """Write below `root`, the engine's root, an assembled Chinese edition whose segment 01 says
    `thoughts`, each character a word of 0.2 s from 0.2 s, its pronunciation declaring `words`
    with the normalization `rules`, and the voice's tokenizer linked where it is not yet. The
    selected take of thought 01.N has the path build/0N.wav and the audio SHA-256 `N` * 64, the
    assembly's source of the segment is `source` * 64, and the film records the owner's hearing
    that names `readings` of each take of 01.1 that `heard` names, with the digest `heard_as` of
    the readings it heard, or else that of the readings 01.1 lists now. Returns the edition."""
    if not (root / VOICE.folder).is_dir():
        sourced.link_tokenizer(root)
    edition = Edition("zh")
    segment = {"id": "01", "text": "".join(thoughts), "utterance_groups": list(thoughts)}
    repository.write(edition.script, {"segments": [segment]})
    repository.write(edition.places.pronunciation, {"normalization": list(rules), "targets": words})
    said = [char for char in segment["text"] if char != "。"]
    aligned = [
        {"text": char, "start": 0.2 + 0.2 * index, "end": 0.4 + 0.2 * index}
        for index, char in enumerate(said)
    ]
    timeline = repository.read(edition.timeline) if edition.timeline.is_file() else {}
    repository.write(edition.timeline, timeline | {"segments": [segment | {"words": aligned}]})
    children = [
        {"index": n, "path": f"build/0{n}.wav", "wav_sha256": f"{n}" * 64}
        for n in range(1, len(thoughts) + 1)
    ]
    record = {"id": "01", "wav_sha256": "s" * 64, "utterance_groups": {"records": children}}
    repository.write(edition.narration_selected, {"records": [record]})
    repository.write(
        edition.audio_assembly, {"records": [{"id": "01", "source_sha256": source * 64}]}
    )
    records = tuple(
        film.Heard(
            edition="zh",
            thought="01.1",
            take=take,
            lines=("readings",),
            readings_sha256=heard_as or listed_sha256("01.1"),
            note="Heard each listed reading as declared.",
            **HEARD,
        )
        for take in heard
    )
    narration = film.FILM.narration.model_copy(update={"heard": records})
    declared = film.FILM.model_copy(update={"narration": narration})
    monkeypatch.setattr(review_listening_plan, "FILM", declared)
    monkeypatch.setattr(readings, "FILM", declared)
    return edition


def listed_sha256(thought: str) -> str:
    """The digest of the readings a thought of the edition lists now, which the listening plan
    gives and a record of hearing that names `readings` states."""
    return voice_readings.heard_sha256(readings.plan_rows("zh"), thought)
