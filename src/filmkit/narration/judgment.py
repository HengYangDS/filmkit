"""Judge a take of one thought by every line the film holds for a take.

A take is one recording of one thought: the take a narration receipt holds, or a candidate
generated beside it. `measured` takes its measures once, with the functions the assembly and
the gates use: how it begins (`take_edges.opening`) and ends (`take_edges.ending`), the phrase
ends it cuts (`take_edges.phrase_ends` at the aligned phrase joins), the sound it holds after
its last aligned item (`take_edges.sound_after`), its unmarked pauses against the film's flow
limits (`flow.take_flow`), the first vowel of every declared term it says against the term's
reference (`terms.take_terms`), and how its transcript differs from its text, by unit and by
reading (`recognition`). `judge` adds its clarity, where the film declares a floor for the
edition, and its verdict on each line:

  length   it is longer than the second under which the engine refuses a recording
           (`group_generation.too_short`);
  ending   it ends naturally, or the film's pause contract declares a release for the
           thought's join (`take_edges.kept_ending`, which the assembly asks too);
  phrase   it cuts no phrase end; a take whose alignment misses its text fails here;
  tail     it holds no sound after its last word once its voice has decayed, voiced or not
           (`take_edges.sound_after`); a take with no aligned item has it not judged;
  opening  a thought that opens its recording (`take_edges.opens_recording`) begins in quiet,
           as the assembly begins its clip;
  pause    it holds no unmarked pause above its limit that the film does not keep;
  terms    every declared term it says is said within its reference's bounds, and its own
           reference within those of the median of the edition's other occurrences;
  units    its transcript holds its text: no unit differs by reading (`UNIT_LIMIT`). The
           record names each unit of the transcript that stood for a declared term in other
           letters (`terms_in_other_letters`, `recognition.stands_for`);
  clarity  it reads at or above the film's line for a single thought
           (`review.clarity.under_its_line`, which the sound gate asks too). A take under
           its line is not refused but named for the owner's ear (`FOR_THE_EAR`, decision D-46
           of 24 November 2026): it waits for his hearing and gets no candidate. A film that
           declares a floor and no line for a single thought has its takes' clarity recorded
           and not judged;
  rate     no caption cue of it that the film does not declare reads above its language's
           reading rate, its cues timed as the sound gate will time them (`caption_rate`). No
           hearing settles it; a language that declares no rate, or a script that declares no
           caption timing or no pause contract, has it recorded and not judged;
  speaking_rate
           its speaking rate, its syllables over the summed durations of its aligned words as
           the narration's flow measures a thought (`flow.take_flow`), is at or under the line
           the film declares for the edition (`[narration.flow] speaking_rate_limit`). No hearing
           settles it; an edition without a line has it recorded and not judged.

A take's phrase ends and its caption cues are measured on the take as the assembly decodes a
recording, by the function it decodes with (`media.decoded_recording`, through `media.decoded`):
16-bit stereo at the film's rate, each channel of a mono take 3.01 dB below it, the samples from
which the assembly builds the soundtrack that the sound gate judges. The take is decoded once for
both. Its phrase ends are judged on the first channel, at the film's rate and at the gains
`take_edges.FALL_GAINS`, each placed by the take's own alignment, so that a stop's `end_sample`
counts samples at the film's rate. Every other measure reads the take at its own rate, or the
recognizer's or the clarity measure's reading of it.

Every limit but `UNIT_LIMIT` is the film's declaration or the engine's constant in the module
named. A take is refused when a line fails, and `failed` names every failing line at once. The
owner's hearing of one take passes the lines it settles for that take alone
(`filmkit.narration.hearings`).

Two lines are measured on another basis than the gates that judge the bound take later, and a
caller that binds a take asks those gates too (`gate_refused`): a take is aligned alone with
its spoken text and its pauses are measured against its own speech, where the selection aligns
the segment with its display text; and a take's clarity is the voice-clarity measure
(`filmkit.review.clarity`) on the whole take, over the 16 frame grids a thought is measured
on, against the take's own loudness threshold, where the sound gate measures the thought from
its first word to before its last on the assembled soundtrack against the soundtrack's
threshold. `margin` therefore orders a choice. A take's cues are timed on the take alone, its
last cue held only by the least quiet the pause contract gives after it, and `gate_refused` times
them again on each segment of the narration's alignment, as the sound gate will (`gate-rate`).

`choose` picks among takes: of those no line refuses, the one with the widest margin, then the
quietest ending, then the lowest seed. A take's margin is its narrowest distance from a line
that has one, each as a share of that line: its clarity above the line it is judged by, or
above the edition's floor where a single thought has no line, its unmarked pause nearest its
limit below that limit, and its fastest caption cue that the film does not declare below its
language's reading rate.
"""

from __future__ import annotations

import dataclasses
import math
import wave
from typing import TYPE_CHECKING

import numpy as np
from mlx_audio.audio_io import write
from mlx_audio.stt.utils import load_model

import filmkit.languages as languages
import filmkit.media as media
import filmkit.narration.caption_rate as caption_rate
import filmkit.narration.flow as flow
import filmkit.narration.hearings as hearings
import filmkit.narration.readings as readings
import filmkit.narration.selection as selection
import filmkit.narration.terms as terms
import filmkit.repository as repository
import filmkit.review.clarity as clarity
from filmkit.film import FILM
from filmkit.narration.alignment import verify_aligner
from filmkit.narration.group_generation import too_short
from filmkit.narration.narrate import ALIGNER
from filmkit.narration.pronunciation import pronunciation, read_spoken
from filmkit.narration.recognition import (
    NO_NAMES,
    Names,
    compared,
    edition_names,
    pronunciations,
    recognition_units,
    unit_distance,
)
from filmkit.narration.retakes import thought_text
from filmkit.narration.run_on import run_on_cut, thought_bounds
from filmkit.narration.selection import validate_voice_record
from filmkit.narration.spoken_units import AlignmentError, phrase_joins, windows
from filmkit.narration.take_edges import (
    ending,
    kept_ending,
    opening,
    opens_recording,
    phrase_ends,
    sound_after,
)
from filmkit.narration.thought_groups import validate_group_inputs
from filmkit.narration.transcription import load_asr, transcribe
from filmkit.production import Edition
from filmkit.soundtrack.policy import designed_pause_policy, segment_releases
from filmkit.specification import RATE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# `tail` is the line of the sound a take holds after its last word once its voice has decayed
# (`take_edges.sound_after`), where the ending's `tail_drop_db` and `tail_voicing` measure how
# its last syllable dies away.
LINES = (
    *"length ending phrase tail opening pause terms units clarity rate".split(),
    flow.SPEAKING_RATE,
)
# The units of a take's transcript that may differ from its text by reading. A take says its
# text: by reading, a homophone, a spelling and a spacing of the recognizer's are no differences
# (`filmkit.narration.recognition`), so a unit that still differs is a word a listener hears as
# another, and no person hears a take before a convergence binds it. Measured on the stored
# first takes of a whole film on 18 November 2026: no Chinese thought of 46 and one or two
# English of 46 differ, a number written in digits and a word heard as another.
UNIT_LIMIT = 0
# What a refusal says of each line.
SAID = {
    "length": "is no longer than the second under which the engine refuses a recording",
    "ending": "ends abruptly where its join declares no release",
    "phrase": "cuts a phrase end, or its alignment misses its text",
    "tail": "holds a sound after its last word",
    "opening": "opens its recording in sound",
    "pause": "holds an unmarked pause above its limit",
    "terms": "says a declared term beyond its reference's bounds",
    "units": "is heard to say other words than its text",
    "clarity": "reads under its clarity line",
    "rate": "shows a caption cue faster than its language's reading rate",
    flow.SPEAKING_RATE: "is spoken at {rate:.2f} syllables a second, above its line of {line:.2f}",
    "gate-pause": "holds an unmarked pause above its limit as the selection measures its segment",
    "gate-terms": "says a declared term beyond its bounds as the selection measures its segment",
    "gate-rate": "shows a caption cue faster than its language's reading rate as the sound gate "
    "will time its segment",
}
# What the clarity line says of a take under its line that no hearing settles: it is neither
# passed nor refused, and waits for the owner's ear.
FOR_THE_EAR = "for the owner's ear: under its line, and no hearing of this take settles it"
# The lines that hold a thought for the owner's ear: its clarity under its line, with no hearing
# that settles it (`for_the_ear`), or `units` alone after a convergence's last round
# (`filmkit.narration.converge`).
CLARITY, UNITS = "clarity", "units"
# What a record says of the selection's gates when the narration's alignment is not at hand.
GATE_NOT_ASKED = "not asked: no alignment of the receipt's recordings stands beside it"
NOT_OPENING = "not judged: the thought does not open its recording"
NO_FLOOR = "not judged: the film declares no clarity floor for the edition"
NO_FRAMES = "not judged: the take keeps no frame to measure"
NO_LAST_WORD = "not judged: no item of the take is aligned"
NO_THOUGHT_LINE = clarity.NO_THOUGHT_LINE


@dataclasses.dataclass(frozen=True)
class Bench:
    """What every take of an edition is measured with.

    The recognizer, the pinned aligner with its identity, each declared term's reference vowel,
    the Chinese words a transcript is compared by (`readings.compared_words`), the film's flow
    limits, the names a transcript's Latin units are read by (`recognition.Names`, with the
    pronunciations they are heard by), what the record names of those pronunciations, or None
    (`pronunciations`), and what its caption cues are timed by (`caption_rate.Plan`).
    """

    code: str
    language: str
    asr: object
    aligner: dict
    standards: list
    words: tuple = ()
    flow: object = None
    names: Names = NO_NAMES
    pronounced: dict | None = None
    captions: caption_rate.Plan = caption_rate.NO_PLAN


@dataclasses.dataclass(frozen=True)
class Held:
    """What a film holds a take to beyond its measures.

    The releases its pause contract declares by thought join, the edition's lines for a single
    thought as `clarity.thought_lines` reads them (its floor, the line no kept thought may read
    under and the thoughts the film keeps between the two), and the owner's hearings of the
    edition's takes (`filmkit.narration.hearings`).
    """

    releases: dict
    lines: clarity.ThoughtLines = clarity.ThoughtLines(None, None, frozenset())
    heard: tuple = ()


def load_aligner() -> dict:
    """Load the pinned forced aligner, which locates each take's phrase ends and run-on cut.

    Returns:
        The aligner's model and its verified identity.
    """
    folder = repository.ROOT / ALIGNER
    return {"identity": verify_aligner(folder), "model": load_model(str(folder))}


def bench(code: str, references: list, *, asr, aligner: dict, film=None, pronounced=None) -> Bench:
    """The edition's bench, its term standards measured on the receipt's reference takes, and
    its Latin units heard by `pronounced`, which `pronunciations` reads where it is not given."""
    film = film or FILM
    pronounced = pronounced or pronunciations(code)
    edition = Edition(code)
    script = read_spoken(edition.script)
    # An edition that reads its Han characters by their pinyin compares its words' readings; one
    # whose language reads Latin script as another hears each Latin unit its texts say as a name.
    pinyin = languages.checks(code, languages.PINYIN_READINGS)
    embeds = "latin" in languages.language(code).embedded
    words, texts = (), []
    if pinyin or embeds:
        contract, _ = pronunciation(code)
        texts = [thought.text for thought in readings.edition_thoughts(script, contract)]
        words = readings.compared_words(contract) if pinyin else ()
    measured_standards = standards(code, references, aligner, edition.language)
    found, named = (pronounced.pronunciations, pronounced.record) if pronounced else (None, None)
    names = edition_names(film.narration.terms, texts, embedded=embeds, pronounced=found)
    flows = film.narration.flow
    captions = caption_rate.plan(code, repository.read(edition.script), film)
    return Bench(
        code,
        edition.language,
        asr,
        aligner,
        measured_standards,
        words,
        flows,
        names,
        named,
        captions=captions,
    )


def held(code: str, script: dict, film=None) -> Held:
    """What the film holds the edition's takes to: its declared releases and clarity lines."""
    # A script that names no pause contract declares no release. The assembly refuses such a
    # film, so its takes are never joined; they can still be judged, each by its own ending.
    performance = script.get("voice_performance")
    releases = (
        segment_releases(designed_pause_policy(performance), script["segments"])
        if performance
        else {}
    )
    film = film or FILM
    heard = tuple(record for record in film.narration.heard if record.edition == code)
    return Held(releases, clarity.thought_lines(code, film=film), heard)


def require_terms(code: str, records: list[dict], film=None) -> None:
    """Refuse, in one line each, a name that a receipt's thoughts say, that the edition's
    normalization respells in other letters and that the film declares no term for
    (`terms.respelling_failures`). It is asked before any model loads: a complete receipt
    narrates nothing, so no readings check runs before a judgment or an audition."""
    contract, _ = pronunciation(code)
    said = [
        (f"{record['id']}.{child['index']}", child["spoken_text"])
        for record, child in thoughts(records)
    ]
    failures = terms.respelling_failures((film or FILM).narration.terms, contract, said, code)
    if failures:
        raise SystemExit("\n".join(failures))


def studio(
    code: str, records: list[dict], *, models: tuple | None = None, film=None
) -> tuple[Bench, Held]:
    """The bench and the held lines of an edition whose receipt holds `records`.

    The receipt's term references, the terms its respelled names need (`require_terms`) and the
    pronunciations its Latin units are heard by (`pronunciations`) are read before any model
    loads; `models`, a recognizer and an aligner already loaded, are used in place of loading
    them again.
    """
    film = film or FILM
    references = terms.receipt_references(code, film.narration.terms, records)
    script = read_spoken(Edition(code).script)
    require_terms(code, records, film)
    pronounced = pronunciations(code)
    lines = held(code, script, film)
    asr, aligner = models or (load_asr(), load_aligner())
    measured_on = bench(
        code, references, asr=asr, aligner=aligner, film=film, pronounced=pronounced
    )
    return measured_on, lines


def thoughts(records: list[dict]) -> Iterator[tuple[dict, dict]]:
    """Each thought take of a receipt's records, with its segment's record."""
    for record in records:
        for child in record.get("utterance_groups", {}).get("records", []):
            yield record, child


def holds_script(script: dict, records: list[dict]) -> None:
    """Refuse a receipt that does not hold exactly the script's thoughts, by segment and place."""
    scripted = {
        (segment["id"], index)
        for segment in script["segments"]
        for index, _ in enumerate(segment.get("utterance_groups") or [segment["text"]], 1)
    }
    held = {(record["id"], child["index"]) for record, child in thoughts(records)}
    if scripted != held:
        lacking = sorted(f"{segment}.{index}" for segment, index in scripted - held)
        beyond = sorted(f"{segment}.{index}" for segment, index in held - scripted)
        msg = "The receipt does not hold the script's thoughts: " + "; ".join(
            f"{said} {', '.join(names)}"
            for said, names in (("it lacks", lacking), ("the script lacks", beyond))
            if names
        )
        raise ValueError(msg)


def checked(
    script: dict, cast: dict, records: list[dict], targets: dict, reference: str
) -> list[tuple]:
    """The receipt's target thoughts, each checked against the script, its recording and cast.

    Returns:
        Each target's record, thought, and what `targets` holds for it.
    """
    found = [
        (record, child, targets[record["id"], child["index"]])
        for record, child in thoughts(records)
        if (record["id"], child["index"]) in targets
    ]
    if len(found) != len(targets):
        msg = "Every target must name a thought of the receipt"
        raise ValueError(msg)
    for record, child, _ in found:
        if thought_text(script, record["id"], child["index"]) != child["text"]:
            msg = (
                f"{record['id']}.{child['index']}: the receipt does not hold the "
                "current thought; narrate the segment first"
            )
            raise ValueError(msg)
    sections = {segment["id"]: segment for segment in script["segments"]}
    for record in {record["id"]: record for record, _, _ in found}.values():
        validate_group_inputs(record, root=repository.ROOT, section=sections[record["id"]])
        validate_voice_record(record, cast, reference)
    return found


def standards(code: str, references: list, aligner: dict, language: str) -> list:
    """Each declared term's reference vowel, measured on the receipt's thought take that says it.

    A reference that shows no two formants there stops the command in one line, which says to
    declare another occurrence: no take could be held to it.
    """
    found_standards = []
    for term, forms, reference, child in references:
        path = repository.ROOT / child["path"]
        found = aligner["model"].generate(str(path), text=child["spoken_text"], language=language)
        words = terms.said_after(
            flow.timed([dataclasses.asdict(item) for item in found.items]), forms
        )
        vowel = None
        if len(words) > reference.index:
            word, after = words[reference.index]
            vowel = terms.first_vowel(flow.Recording.read(path), word["start"], word["end"], after)
        if vowel is None:
            msg = (
                f"{code}: the {term.term} reference {terms.named(reference)} shows no two formants "
                f"on its take; {terms.another_reference(term, code)}"
            )
            raise SystemExit(msg)
        found_standards.append(terms.Standard(term, forms, reference, vowel))
    return found_standards


def measured(path: Path, thought: str, spoken_text: str, bench: Bench) -> dict:
    """A written take's waveform hash, its opening, ending, phrase ends and the sound after its
    last word, and what was heard.

    The take's alignment places its first item for the opening, its phrase ends and its last
    item, after which the sound is read (a take with no aligned item records no such key), and
    gives its flow and the terms it says; its transcript is compared with its text by unit and
    by reading, each place heard otherwise named with its window in the take; and its alignment
    with its display text times its caption cues (`caption_rate`).
    Its phrase ends and its cues are measured on its one decode, as the module's docstring says.
    """
    with wave.open(str(path)) as source:
        rate = source.getframerate()
        pcm = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
    decoded = media.decoded(path)
    heard = transcribe(bench.asr, path, bench.language)
    found = bench.aligner["model"].generate(str(path), text=spoken_text, language=bench.language)
    items = [dataclasses.asdict(item) for item in found.items]
    last_end = items[-1]["end_time"] if items else None
    words, recording = flow.timed(items), flow.Recording.of(pcm, rate)
    by_reading = compared(spoken_text, heard, bench.words, bench.names)
    stood = [{"term": term, "unit": unit} for term, unit in by_reading.stood_for]
    return {
        "path": str(path.relative_to(repository.ROOT)),
        "wav_sha256": repository.sha(path),
        **opening(pcm, rate, items[0]["start_time"] if items else None),
        **ending(pcm, rate),
        "phrase_stops": _phrase_stops(decoded[:, 0], RATE, items, spoken_text),
        **({} if last_end is None else {"sound_after_last_word": sound_after(pcm, rate, last_end)}),
        "heard": heard,
        "differing_units": unit_distance(recognition_units(spoken_text), recognition_units(heard)),
        "differing_units_by_reading": by_reading.distance,
        **({"terms_in_other_letters": stood} if stood else {}),
        **_heard_otherwise(by_reading.places, spoken_text, items, len(pcm) / rate),
        **flow.take_flow(bench.code, thought, spoken_text, words, recording, bench.flow),
        **terms.take_terms(bench.standards, words, recording, thought),
        "short": too_short(len(pcm), rate),
        "caption_rate": caption_rate.measured(
            bench.captions, thought, decoded, _shown(path, thought, spoken_text, items, bench)
        ),
    }


def _heard_otherwise(places: tuple, spoken_text: str, items: list[dict], length: float) -> dict:
    """Each place of a take's text heard otherwise (`recognition.compared`), with its window in
    the take, or none where the alignment does not cover the text; no key where none is."""
    if not places:
        return {}
    spans = [(place.start, place.end) for place in places]
    try:
        timed = windows(spoken_text.lower(), items, spans, length)
    except AlignmentError:
        timed = [None] * len(places)
    return {
        "heard_otherwise": [
            {"index": place.index, "unit": place.unit, "added": place.added, "window": window}
            for place, window in zip(places, timed, strict=True)
        ]
    }


def _shown(path: Path, thought: str, spoken_text: str, items: list[dict], bench: Bench) -> list:
    """The take's alignment with its thought's display text: its own where it says that text."""
    shown = caption_rate.display_text(bench.captions, thought)
    if shown is None or shown == spoken_text:
        return items
    found = bench.aligner["model"].generate(str(path), text=shown, language=bench.language)
    return [dataclasses.asdict(item) for item in found.items]


def _phrase_stops(pcm, rate: int, items: list[dict], spoken_text: str):
    """The take's phrase ends that it cuts, or None when its alignment misses its text."""
    try:
        joins = phrase_joins(spoken_text, items, [spoken_text])
    except AlignmentError:
        return None
    ends = [round(items[join.left]["end_time"] * rate) for join in joins]
    return [end for end in phrase_ends(pcm, rate, ends) if end["stops"]]


def run_on_measured(
    path: Path, audio: np.ndarray, rate: int, run_on: str, thought: str, spoken_text: str, bench
) -> dict:
    """A run-on take cut in the quiet after its thought, measured as a take of the thought.

    The whole take is retained beside the cut one, and its alignment locates the thought. A
    take without heard quiet before its next words is measured whole and does not end naturally.
    """
    whole = path.with_name(f"{path.stem}-run-on.wav")
    write(str(whole), audio, rate)
    return run_on_judged(whole, path, rate, run_on, thought, spoken_text, bench)


def run_on_judged(
    whole: Path, path: Path, rate: int, run_on: str, thought: str, spoken_text: str, bench
) -> dict:
    """A retained whole run-on take, located, cut into `path` and measured."""
    with wave.open(str(whole)) as source:
        pcm = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
    items = bench.aligner["model"].generate(
        str(whole), text=spoken_text + run_on, language=bench.language
    )
    taken = {
        "run_on_take": {
            "path": str(whole.relative_to(repository.ROOT)),
            "wav_sha256": repository.sha(whole),
        },
    }
    try:
        bounds = thought_bounds(
            [dataclasses.asdict(item) for item in items.items], spoken_text, run_on
        )
    except AlignmentError:
        # The thought cannot be found in the take: no cut, and its phrase ends are not known.
        take = measured(whole, thought, spoken_text, bench)
        return {**take, **taken, "natural": False, "phrase_stops": None, "run_on": None}
    cut = run_on_cut(pcm, rate, *bounds)
    taken |= {"thought_end": bounds[0], "next_start": bounds[1]}
    if cut is None:
        take = measured(whole, thought, spoken_text, bench)
        return {**take, **taken, "natural": False, "run_on": None}
    write(str(path), pcm[:cut], rate)
    return {
        **measured(path, thought, spoken_text, bench),
        **taken,
        "run_on": {"spoken_text": run_on, "cut_sample": cut},
    }


def take_clarity(path: Path, lines: clarity.ThoughtLines) -> dict | None:
    """A take's clarity over the 16 grids of a thought, or None where the film has no floor:
    measured wherever the film declares a floor for the edition, and marked against the floor a
    thought is marked against (`clarity.ThoughtLines.marked`)."""
    if lines.floor is None:
        return None
    samples = np.asarray(clarity.decode(path), dtype=np.float64)
    level = clarity.threshold(samples)
    grids = [clarity.kept_frames(samples, level, phase) for phase in clarity.PHASES]
    return clarity.phased([clarity.within(frames) for frames in grids], lines.marked)


def clarity_line(voice: dict | None, thought: str, held: Held) -> dict:
    """The clarity line of one thought's take: judged only where the film declares a line."""
    lines = held.lines
    if voice is None:
        return {"passes": None, "why": NO_FLOOR}
    if lines.line is None:
        return {"passes": None, "why": NO_THOUGHT_LINE, "floor_db": lines.floor}
    said = {"line_db": clarity.held_to(thought, lines), "floor_db": lines.floor}
    if voice["cpp_db"] is None:
        return {"passes": None, "why": NO_FRAMES, **said}
    return {"passes": not clarity.under_its_line(voice["cpp_db"], thought, lines), **said}


def judge(take: dict, segment: str, index: int, held: Held) -> dict:
    """A measured take with its clarity, its verdict on every line and the lines it fails."""
    voice = take_clarity(repository.ROOT / take["path"], held.lines)
    # A run-on take that found no quiet to be cut in holds the next words: no release keeps it.
    released = index in held.releases.get(segment, {}) and take.get("run_on", True) is not None
    by_reading = take["differing_units_by_reading"]
    thought = f"{segment}.{index}"
    records = hearings.settling(held.heard, thought, take.get("wav_sha256"))
    lines = {
        "length": {"passes": not take["short"]},
        "ending": {
            "passes": kept_ending(released, lambda: take["natural"]),
            "release_declared": released,
        },
        "phrase": {"passes": take["phrase_stops"] == []},
        "tail": {"passes": take["sound_after_last_word"] is None}
        if "sound_after_last_word" in take
        else {"passes": None, "why": NO_LAST_WORD},
        "opening": {"passes": bool(take["clip_opens_quiet"])}
        if opens_recording(index)
        else {"passes": None, "why": NOT_OPENING},
        "pause": {"passes": bool(take["fluent"])},
        "terms": {"passes": bool(take["terms_pass"])},
        "units": hearings.settled(
            {"passes": by_reading <= UNIT_LIMIT, "limit": UNIT_LIMIT}, records.get("units")
        ),
        "clarity": hearings.settled(clarity_line(voice, thought, held), records.get("clarity")),
        "rate": caption_rate.line(take.get("caption_rate")),
        flow.SPEAKING_RATE: flow.rate_line(take.get(flow.SPEAKING_RATE)),
    }
    if lines["clarity"]["passes"] is False:
        lines["clarity"] = {**lines["clarity"], "passes": None, "ear": FOR_THE_EAR}
    failed = [line for line in LINES if lines[line]["passes"] is False]
    return {**take, "clarity": voice, "lines": lines, "failed": failed}


def for_the_ear(row: dict) -> bool:
    """Whether a judged take waits for the owner's ear: no line refuses it, and it reads under
    its clarity line with no hearing of it that settles its clarity."""
    clear = row.get("lines", {}).get("clarity", {})
    return not row["failed"] and clear.get("ear") == FOR_THE_EAR


def ear(rows: list[dict]) -> dict[str, dict]:
    """Each thought for the ear by its clarity, by name, with that line under `held_by`, its take's
    path, audio SHA-256, clarity and line; `lines` stays a judged row's verdicts by line."""
    return {
        row["thought"]: {
            "held_by": [CLARITY],
            "path": row["path"],
            "wav_sha256": row["wav_sha256"],
            "cpp_db": row["clarity"]["cpp_db"],
            "line_db": row["lines"]["clarity"]["line_db"],
        }
        for row in rows
        if for_the_ear(row)
    }


def waiting(code: str, ear: dict[str, dict], thoughts: int) -> list[str]:
    """What an edition waits for, as `judge` and `converge` say it: a heading of the thoughts for
    the owner's ear among the edition's `thoughts`, and one line for each, naming its take's path
    and audio SHA-256 and what holds it (`held_by`); nothing where none waits."""
    if not ear:
        return []
    lines = [f"{code}: {len(ear)} of {thoughts} thoughts wait for the owner's ear"]
    return lines + [
        f"  {name}: {take['path']} ({take['wav_sha256']}) {held_by(take)}"
        for name, take in ear.items()
    ]


def held_by(take: dict) -> str:
    """What holds a take for the ear, line by line: for `units` its transcript and each place
    heard otherwise (`places_said`), for `clarity` its clarity under its line."""
    said = []
    if UNITS in take["held_by"]:
        heard = take["heard"].strip()
        said.append(f'is heard to say "{heard}": {places_said(take["heard_otherwise"])}')
    if CLARITY in take["held_by"]:
        said.append(f"reads {take['cpp_db']} dB, under its line of {take['line_db']} dB")
    return ", and ".join(said)


def places_said(places: list[dict]) -> str:
    """Each place of a take heard otherwise as a listener finds it: its unit, whether it was
    added, and its window in the take, or that its alignment gives none."""
    return ", ".join(
        f'"{place["unit"]}"'
        + (" added" if place["added"] else "")
        + (
            " with no window"
            if place["window"] is None
            else f" at {place['window'][0]:.2f} to {place['window'][1]:.2f} s"
        )
        for place in places
    )


def with_medians(bench: Bench, takes: list[dict]) -> Bench:
    """The bench whose term standards hold the median of each term's other occurrences on the
    receipt's measured takes (`terms.with_medians`), which every candidate after them is judged
    with."""
    return dataclasses.replace(bench, standards=terms.with_medians(bench.standards, takes))


def judge_thoughts(records: list[dict], bench: Bench, held: Held) -> list[dict]:
    """Every thought take of a receipt, measured and judged, in narration order: each take's own
    term reference is held to the median of the edition's other occurrences on these takes
    (`with_medians`, `terms.held_to_median`)."""
    taken = [
        (record, child, f"{record['id']}.{child['index']}") for record, child in thoughts(records)
    ]
    takes = [
        measured(repository.ROOT / child["path"], name, child["spoken_text"], bench)
        for _, child, name in taken
    ]
    standards = terms.with_medians(bench.standards, takes)
    rows = []
    for (record, child, name), take in zip(taken, takes, strict=True):
        take = {**take, **terms.held_to_median(take, standards)}
        rows.append(
            {
                "thought": name,
                "segment": record["id"],
                "index": child["index"],
                "seed": child["seed"],
                "spoken_sha256": repository.content_sha(child["spoken_text"]),
                **({"run_on_bound": child["run_on"]} if "run_on" in child else {}),
                **judge(take, record["id"], child["index"], held),
            }
        )
    return rows


def margin(take: dict) -> float:
    """A judged take's narrowest margin, as a share of its line; infinite where none has one: its
    clarity above its line or floor, flow's (`flow.margins`) and its captions' reading rate."""
    found = []
    voice, line = take.get("clarity"), take["lines"]["clarity"]
    against = line.get("line_db", line.get("floor_db"))
    if voice is not None and voice["cpp_db"] is not None and against:
        found.append((voice["cpp_db"] - against) / against)
    rate = caption_rate.share(take.get("caption_rate"))
    return min([*found, *flow.margins(take), *([] if rate is None else [rate])], default=math.inf)


def choose(takes: list[dict]) -> dict | None:
    """The take to bind among judged takes, or None when a line refuses each."""
    accepted = [take for take in takes if not take["failed"]]
    return min(
        accepted,
        key=lambda take: (-margin(take), take["end_ratio"], take["seed"]),
        default=None,
    )


def refusal(rows: list[dict]) -> list[str]:
    """One line for each refused thought, naming every line it fails, and beside `units` each
    place heard otherwise (`places_said`)."""
    return [
        f"  {row['thought']}: " + "; ".join(_failing(row, line) for line in row["failed"])
        for row in rows
        if row["failed"]
    ]


def _failing(row: dict, line: str) -> str:
    """What a refusal says of one line that a thought fails, with the figures its verdict names."""
    said = f"{line}: it " + SAID[line].format_map(row["lines"].get(line, {}))
    places = row.get("heard_otherwise") if line == UNITS else None
    return f"{said}: {places_said(places)}" if places else said


def gate_refused(code: str, script: dict, records: list[dict], aligned: dict, film=None) -> dict:
    """The thoughts the selection's gates refuse on the narration's own alignment, by name.

    `aligned` holds each segment's alignment record by id. The pauses and the declared terms
    are judged as `filmkit.narration.selection` judges them before it binds the recordings,
    each segment aligned with its display text and measured against its own speech: the basis
    a bound take is held to, which a take judged alone cannot give. A declared reference that
    gives no first vowel there names no thought, so it stops the command in one line, which
    says to declare another occurrence. The caption cues are timed as the sound gate will time
    each segment (`caption_rate.refused`), on the edition's whole script beside its spoken part
    `script`: its `caption_timing`, and each segment's `caption_phrases` and `chapter`.
    """
    film = film or FILM
    edition = Edition(code)
    by_id = {record["id"]: record for record in records}
    ordered = [by_id[segment["id"]] for segment in script["segments"]]
    narrated = selection.narrated(script, ordered, aligned)
    found = [boundary for item in narrated for boundary in flow.boundaries(item, code)]
    refused: dict[str, list[str]] = {}
    for row in flow.judge(code, found, film.narration.flow).refused:
        refused.setdefault(row["thought"], []).append("pause")
    declared = film.narration.terms
    lost = []
    for term, record in zip(declared, terms.records(edition.code, declared, narrated), strict=True):
        if term.reference.get(code) is not None and record["reference"] is None:
            lost.append(
                f"{record['failures'][0]} as the selection aligns its segment; "
                f"{terms.another_reference(term, code)}"
            )
        for occurrence in record["occurrences"]:
            if not occurrence["passes"]:
                refused.setdefault(occurrence["thought"], []).append("terms")
    if lost:
        raise SystemExit("\n".join(lost))
    plan = caption_rate.plan(code, repository.read(edition.script), film)
    for name in caption_rate.refused(plan, ordered, aligned):
        refused.setdefault(name, []).append("rate")
    return {name: sorted(set(lines)) for name, lines in refused.items()}


def with_gates(rows: list[dict], gate: dict | None) -> list[dict]:
    """Each judged thought with what the selection's gates refuse of it, or that none was asked."""
    for row in rows:
        row["gate"] = GATE_NOT_ASKED if gate is None else gate.get(row["thought"], [])
        if gate is not None:
            row["failed"] = row["failed"] + [f"gate-{line}" for line in row["gate"]]
    return rows
