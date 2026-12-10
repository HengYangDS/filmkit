"""The cast's retakes: the seeds that narrate each segment and thought, bound to exact text.

A segment's retake may declare its seed and temperature. A thought's retake is an entry
`{"seed", "text_sha256", "spoken_sha256"}` under its segment's "groups", keyed by the thought's
1-based index, and may add the "run_on" that its take reads on into and is cut from (see
run_on), and the "tempo" of the cast's rate reference it was narrated from, which synthesis then
narrates it from (`rated`, design decision 4 of control-the-speaking-rate). It binds while the
thought's text and spoken text have those SHA-256: an audition binds
it to the text and the speech it narrated, synthesis refuses it for any other text or speech, and
a script edit keeps it on its own thought, moves it with its exact text or releases it (`rebind`).
An entry bound before filmkit 0.6.0 records no spoken text and binds by its text alone.

A run-on retake also holds only while its run-on is the spoken text that follows its thought in
the edition, by the one rule of what follows a thought (`run_on.following_spoken_text`). One rule
names each retake that no longer binds its thought's speech (`stale_retakes`): an edit and a
convergence release each, so that narration makes the thought's take anew, and a binding
refuses a proposal's run-on by it.
"""

from __future__ import annotations

import copy
import re
from collections import Counter

import filmkit.repository as repository
from filmkit.narration.pronunciation import pronunciation_text
from filmkit.narration.run_on import following_spoken_text, script_thoughts, valid_run_on
from filmkit.places import rate_reference

# A segment's seed is the cast's full-narration seed plus the segment number.
DEFAULT_SEED = 227
DEFAULT_TEMPERATURE = 0.46
# The keys every thought retake holds, and those it may add.
ENTRY_KEYS = {"seed", "text_sha256"}
OPTIONAL_KEYS = {"spoken_sha256", "run_on", "tempo"}


def retake_entry(
    seed: int,
    text: str,
    run_on: dict | None = None,
    *,
    spoken_text: str | None = None,
    tempo: float | None = None,
) -> dict:
    """A thought's retake: its seed, bound to its text and auditioned speech, any run-on, and the
    tempo of the rate reference it was narrated from (`filmkit.narration.references`)."""
    entry = {"seed": seed, "text_sha256": repository.content_sha(text)}
    if spoken_text is not None:
        entry["spoken_sha256"] = repository.content_sha(spoken_text)
    if tempo is not None:
        entry["tempo"] = tempo
    return entry if run_on is None else {**entry, "run_on": dict(run_on)}


def apply_retakes(plans: list[dict], takes: dict, seed: int, segment: str = "") -> list[dict]:
    """Apply declared per-thought retake seeds and run-ons, each bound to its exact text.

    A retake that records the spoken text it was auditioned on also binds that speech; the
    segment names the refused thought.
    """
    if not takes:
        return plans
    if not isinstance(takes, dict) or len(plans) < 2:
        msg = "Group retakes require authored utterance groups"
        raise ValueError(msg)
    plans = [dict(plan) for plan in plans]
    for key, take in takes.items():
        if not re.fullmatch(r"[1-9][0-9]*", key) or int(key) > len(plans):
            msg = "Group retake index differs"
            raise ValueError(msg)
        plan = plans[int(key) - 1]
        if (
            not isinstance(take, dict)
            or not ENTRY_KEYS <= set(take) <= ENTRY_KEYS | OPTIONAL_KEYS
            or type(take["seed"]) is not int
            or take["seed"] == seed
            or take["text_sha256"] != repository.content_sha(plan["text"])
            or ("run_on" in take and not valid_run_on(take["run_on"]))
            or ("tempo" in take and not _a_tempo(take["tempo"]))
        ):
            msg = "Group retake differs from its declared thought"
            raise ValueError(msg)
        if "spoken_sha256" in take and take["spoken_sha256"] != repository.content_sha(
            plan["spoken_text"]
        ):
            msg = (
                f"{segment}.{key}: the retake was auditioned on other spoken text; "
                "audition the thought again"
            )
            raise ValueError(msg)
        plan["seed"] = take["seed"]
        if "run_on" in take:
            plan["run_on"] = dict(take["run_on"])
        if "tempo" in take:
            plan["tempo"] = take["tempo"]
    return plans


def _a_tempo(tempo: object) -> bool:
    """Whether a retake's tempo is one a rate reference may take: a number above 0 and below 1."""
    return type(tempo) in (int, float) and 0 < tempo < 1


def _held(cast: dict) -> dict[float, object]:
    """The cast's rate references, each's SHA-256 by its tempo."""
    rates = cast.get("rate_references", [])
    rates = rates if isinstance(rates, list) else []
    return {
        r["tempo"]: r.get("reference_sha256") for r in rates if isinstance(r, dict) and "tempo" in r
    }


def rated(plans: list[dict], cast: dict, reference: str) -> list[dict]:
    """A segment's thoughts as synthesis narrates them (design decision 4 of
    control-the-speaking-rate): each whose retake states a tempo (`apply_retakes`) with the cast's
    rate reference of that tempo in its place, its tempo, its recording's place beside the
    edition's reference at `reference` (`filmkit.places.rate_reference`) and its SHA-256, which
    the thought's request names; every other as it was. A tempo the cast holds no rate reference
    at is refused before any plan (`unheld_tempos`)."""
    held = _held(cast)
    return [
        plan
        if "tempo" not in plan
        else {
            **{key: value for key, value in plan.items() if key != "tempo"},
            "rate_reference": {
                "tempo": plan["tempo"],
                "reference_audio": rate_reference(reference, plan["tempo"]),
                "reference_sha256": held[plan["tempo"]],
            },
        }
        for plan in plans
    ]


def unheld_tempos(cast: dict, reference: str) -> list[str]:
    """Each thought retake of a cast whose tempo names no rate reference the cast holds, a line
    each naming its thought, its segment and where that rate reference would stand beside the
    edition's reference at `reference`; a tempo that is no tempo is refused with its entry
    (`apply_retakes`)."""
    held = _held(cast)
    return [
        f"thought {sid}.{key} of segment {sid}: its retake states tempo {take['tempo']:g}, and the "
        f"cast holds no rate reference at it, {rate_reference(reference, take['tempo'])}"
        for sid, retake in cast.get("retakes", {}).items()
        for key, take in retake.get("groups", {}).items()
        if isinstance(take, dict) and _a_tempo(take.get("tempo")) and take["tempo"] not in held
    ]


def segment_take(segment: dict, cast: dict, thoughts: list[dict]) -> tuple[int, float, list[dict]]:
    """The seed and temperature that narrate a segment, and its thoughts with retake seeds.

    The segment's retake may declare its seed and temperature; otherwise the cast's
    full-narration seed plus the segment number and the cast's temperature apply.
    """
    retake = cast.get("retakes", {}).get(segment["id"], {})
    seed = retake.get("seed", cast.get("full_narration_seed", DEFAULT_SEED) + int(segment["id"]))
    temperature = retake.get(
        "temperature", cast.get("full_narration_temperature", DEFAULT_TEMPERATURE)
    )
    return seed, temperature, apply_retakes(thoughts, retake.get("groups", {}), seed, segment["id"])


def thought_text(script: dict, segment: str, index: int) -> str | None:
    """The current text of a segment's thought (1-based), or None if it has none."""
    for item in script["segments"]:
        if item["id"] == segment:
            groups = item.get("utterance_groups", [])
            return groups[index - 1] if 1 <= index <= len(groups) else None
    return None


def stale_retakes(cast: dict, thoughts: list[tuple[str, int, str]]) -> list[tuple[str, str]]:
    """The thought retakes of a cast that no longer bind their thought's speech, each as its
    segment and its key, in the cast's order: the one rule by which an edit and a convergence
    release a retake, and a binding refuses a proposal's run-on.

    `thoughts` are the edition's thoughts in narration order, each its segment, its index and its
    spoken text (`run_on.receipt_thoughts` or `run_on.script_thoughts`). A retake of a segment
    they hold is stale where its key names no thought of its segment among them; where it records
    a spoken text whose SHA-256 is not that of its thought's spoken text; or, where it reads on,
    where no thought follows its own, where its run-on is no run-on in form
    (`run_on.valid_run_on`) or where its run-on is not the spoken text that follows its thought
    among them (`run_on.following_spoken_text`). A retake that records no spoken text is held to
    the rest, as synthesis binds it by its text alone. The retakes of a segment they do not hold,
    which nothing narrates, are not read.
    """
    places = {(sid, str(index)): place for place, (sid, index, _) in enumerate(thoughts)}
    held = {sid for sid, _, _ in thoughts}
    stale = []
    for sid, retake in cast.get("retakes", {}).items():
        if sid not in held:
            continue
        for key, take in retake.get("groups", {}).items():
            place = places.get((sid, key))
            if place is None or not _binds(take, thoughts, place):
                stale.append((sid, key))
    return stale


def _binds(take: dict, thoughts: list[tuple[str, int, str]], place: int) -> bool:
    """Whether a thought's retake binds the speech of the thought at `place` among `thoughts`: the
    spoken text it records, where it records one, and its run-on, where it reads on."""
    sid, index, spoken = thoughts[place]
    if "spoken_sha256" in take and take["spoken_sha256"] != repository.content_sha(spoken):
        return False
    return "run_on" not in take or (
        place + 1 < len(thoughts)
        and valid_run_on(take["run_on"])
        and take["run_on"]["spoken_text"] == following_spoken_text(thoughts, sid, index)
    )


def bind_proposals(
    script: dict, cast: dict, rows: list[dict], contract: dict
) -> tuple[dict, list[str], list[str]]:
    """Bind each proposed seed and its run-on into the cast's thought retakes, refusing stale text.

    Each proposal must record the spoken text its audition narrated, and that text must be the
    one the edition's pronunciation contract derives from the thought's current text; a proposal
    that states the tempo of the rate reference it was narrated from binds that tempo with its
    seed (`filmkit.narration.references`). The entry it would bind must then still bind its
    thought's speech by the one rule (`stale_retakes`), which, with that text checked first,
    refuses only a run-on, in the run-on's words.

    Returns:
        The cast with the bound retakes, the bound "segment.index=seed" entries and the
        thoughts without a proposal.
    """
    cast = copy.deepcopy(cast)
    retakes = cast.setdefault("retakes", {})
    bound, skipped = [], []
    thoughts = script_thoughts(script, contract)
    for row in rows:
        key = f"{row['segment']}.{row['index']}"
        if row["proposed_seed"] is None:
            skipped.append(key)
            continue
        if thought_text(script, row["segment"], row["index"]) != row["text"]:
            msg = f"{key}: the auditioned text is not the current thought"
            raise ValueError(msg)
        if row.get("spoken_text") != pronunciation_text({"text": row["text"]}, contract):
            msg = f"{key}: the auditioned speech is not the current thought's spoken text"
            raise ValueError(msg)
        entry = retake_entry(
            row["proposed_seed"],
            row["text"],
            row.get("proposed_run_on"),
            spoken_text=row["spoken_text"],
            tempo=row.get("proposed_tempo"),
        )
        if stale_retakes(
            {"retakes": {row["segment"]: {"groups": {str(row["index"]): entry}}}}, thoughts
        ):
            msg = (
                f"{key}: the auditioned run-on is not the spoken text that follows the thought; "
                "audition the thought again"
            )
            raise ValueError(msg)
        retakes.setdefault(row["segment"], {}).setdefault("groups", {})[str(row["index"])] = entry
        bound.append(f"{key}={row['proposed_seed']}")
    return cast, bound, skipped


def rebind(bound: dict, before: list[str], after: list[str]) -> tuple[dict[str, str], list[str]]:
    """Keep each bound retake of a segment that an edit changed on its own thought, move it with
    its exact text, or release it.

    `before` and `after` are the segment's plain thoughts before and after the edit. A retake
    that binds its own thought's text stays on that thought while the edit left that text
    (`_left`). Any other retake moves to the one thought the edit wrote that says its exact
    text, where no other retake moves there too. Every other retake is released.

    Returns:
        The index before the edit of each kept retake by its index after it, in index order, and
        the released indices, in the order `bound` holds them.
    """
    left = _left(before, after)
    written = [place for place in range(len(after)) if place not in left.values()]
    texts = [repository.content_sha(text) for text in after]
    places = {}
    for key, take in bound.items():
        at = int(key) - 1 if re.fullmatch(r"[1-9][0-9]*", key) else -1
        if at in left and texts[left[at]] == take["text_sha256"]:
            places[key] = left[at] + 1
            continue
        found = [place + 1 for place in written if texts[place] == take["text_sha256"]]
        if len(found) == 1:
            places[key] = found[0]
    taken = Counter(places.values())
    moves = {str(place): key for key, place in places.items() if taken[place] == 1}
    released = [key for key in bound if key not in moves.values()]
    return dict(sorted(moves.items(), key=lambda item: int(item[0]))), released


def _left(before: list[str], after: list[str]) -> dict[int, int]:
    """Each thought of a segment that an edit left as it was, by its index before the edit and
    after it, from 0: where the segment keeps its number of thoughts, each that says the same text
    at its index; otherwise each before the first thought whose text the edit changed and after
    the last, its index moved by the thoughts the edit added or removed."""
    if len(before) == len(after):
        return {at: at for at, text in enumerate(before) if text == after[at]}
    shared = min(len(before), len(after))
    head = next((at for at in range(shared) if before[at] != after[at]), shared)
    tail = next(
        (at for at in range(shared - head) if before[-1 - at] != after[-1 - at]), shared - head
    )
    shift = len(after) - len(before)
    return {at: at for at in range(head)} | {
        at: at + shift for at in range(len(before) - tail, len(before))
    }
