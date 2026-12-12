"""The term references an audition holds to no median (`audition.held_to_medians`): each target
reference whose standard has none, where no judgment of the audition's receipt stands and where
the one that stands gives its term none, as for a term declared after it (design decision 5 of
record-the-hearing-of-a-term-reference)."""

import filmkit.film as film
from filmkit.graph import places as place_rule
import filmkit.narration.audition as narration_audition
import filmkit.narration.judge as narration_judge
import filmkit.narration.judgment as narration_judgment
import filmkit.narration.terms as narration_terms
import filmkit.repository as repository
from filmkit.narration.narrate import evidence_paths
from filmkit.production import Edition

with place_rule.today():
    RECEIPT = evidence_paths("en")["receipt"]
TARGETS = {"26.2", "26.3"}


def standard(word: str, thought: str) -> narration_terms.Standard:
    """A declared term's standard, its English reference its first occurrence in `thought`."""
    reference = {"en": {"thought": thought, "index": 0}}
    term = film.NarrationTerm(term=word, spoken=word, ipa="ˈwɜːd", reference=reference)
    forms, vowel = narration_terms.spoken_forms(term), narration_terms.Vowel(250.0, 2750.0, 6)
    return narration_terms.Standard(term, forms, term.reference["en"], vowel)


def test_a_target_reference_the_receipts_judgment_gives_no_median_is_named_not_held(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    repository.write(RECEIPT, {"records": []})
    # `judge` judged this receipt before the film declared "Second": its takes say "Third" alone.
    said = {"term": "Third", "index": 0, "f1_hz": 300, "f2_hz": 2700, "frames": 6}
    rows = [{"term_occurrences": [said] * 3}]
    record = {"bound": {"receipt_sha256": repository.sha(RECEIPT)}, "thoughts": rows}
    repository.write(Edition("en").ear_first / narration_judge.RECORD, record)
    declared = [standard("Second", "26.2"), standard("Third", "26.3")]
    bench = narration_judgment.Bench("en", "English", None, {}, declared)
    held, unheld = narration_audition.held_to_medians("en", RECEIPT, bench, TARGETS)
    assert [s.median is not None for s in held.standards] == [False, True]
    assert unheld == ["Second 26.2 #0"]
    # With no judgment of the receipt, neither is held to a median.
    (tmp_path / Edition("en").ear_first / narration_judge.RECORD).unlink()
    _, unheld = narration_audition.held_to_medians("en", RECEIPT, bench, TARGETS)
    assert unheld == ["Second 26.2 #0", "Third 26.3 #0"]
