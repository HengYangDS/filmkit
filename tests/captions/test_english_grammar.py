"""Caption phrasing by English grammar: its sentences and clauses, its lines, the terms they
keep whole and the quotations they keep together."""

import json

import pytest

import filmkit.captions.english_grammar as english_grammar
import filmkit.captions.phrasing as captions_phrasing
import filmkit.languages as languages
import filmkit.repository as repository

# The fixed terms of the English script that the phrasing cases below come from, as that
# film declares them for its English edition.
SCRIPT_TERMS = (
    "source of truth",
    "sources of truth",
    "decision owner",
    "task lead",
    "release owner",
    "work cycle",
    "permission or compliance",
    "resource limits",
    "publication time",
    "price snapshots",
    "goes back to the member",
    "make up for",
    "fabricated selectively hidden or unverified facts",
    "agent output",
    "standing in for",
    "fact authorization or responsibility",
    "data department work guidelines",
    "operational delivery",
    "the problem scope or completion condition",
)


class Terms:
    """The caption terms the English phrasing binds in a case, as an edition declares them."""

    declared: tuple[str, ...] = ()


TERMS = Terms()
# English's caption limit.
LIMIT = languages.language("en").captions.limit


def english_sentences(text: str) -> list[str]:
    """English's caption sentences at its caption limit."""
    return english_grammar.sentences(text, LIMIT, "en")


def english_phrases(text: str) -> list[str]:
    """English's caption lines at its limit, binding the case's terms."""
    return english_grammar.phrases(text, LIMIT, "en", TERMS.declared)


@pytest.fixture
def script_terms(monkeypatch):
    """Phrase captions with the fixed terms of the script the cases come from."""
    monkeypatch.setattr(TERMS, "declared", SCRIPT_TERMS)
    monkeypatch.setattr(captions_phrasing, "caption_terms", lambda code: SCRIPT_TERMS)


def test_a_caption_term_declared_with_capitals_stays_on_one_line(monkeypatch):
    # The captions compare their words in lowercase, so a term binds whatever the case the film
    # declares it in; the declaration keeps the term as written.
    text = (
        "An agent that writes to the repository first opens a Work Lane and then writes only "
        "the paths it was admitted."
    )
    monkeypatch.setattr(TERMS, "declared", ())
    assert english_phrases(text)[0].endswith("opens a Work ")
    phrased = {}
    for declared in ("Work Lane", "work lane"):
        monkeypatch.setattr(TERMS, "declared", (declared,))
        phrased[declared] = english_phrases(text)
    assert not any(line.rstrip().endswith("Work") for line in phrased["Work Lane"])
    assert phrased["Work Lane"] == phrased["work lane"]
    assert english_grammar.caption_term_words(("Work Lane", "Agent’s Work")) == (
        ("work", "lane"),
        ("agent’s", "work"),
    )


def test_a_caption_term_stays_whole_where_its_only_break_ends_on_a_function_word(monkeypatch):
    # The ETHOS film's round-2 review (M3-04): the one break that keeps the expanded name whole
    # ends a line on "for" and leaves a short line, and the split inside the name won on cost.
    name = "Evidence-grounded Trust for Human-Agent Operational Stewardship"
    text = f"Its name stands for {name}."
    monkeypatch.setattr(TERMS, "declared", ())
    assert english_phrases(text) == [
        "Its name stands for Evidence-grounded Trust ",
        "for Human-Agent Operational Stewardship.",
    ]
    monkeypatch.setattr(TERMS, "declared", (name,))
    assert english_phrases(text) == [
        "Its name stands for ",
        f"{name}.",
    ]


def test_a_caption_term_longer_than_a_line_is_split_once(monkeypatch):
    term = "every request that a member raises with the department and every answer it receives"
    text = f"The register keeps {term}."
    monkeypatch.setattr(TERMS, "declared", (term,))
    phrases = english_phrases(text)
    assert "".join(phrases) == text
    assert all(len(phrase) <= 66 for phrase in phrases)
    assert len(phrases) == 2


@pytest.mark.parametrize(
    ("opening", "closing"),
    [('"', '"'), ("“", "”")],
)
def test_a_short_quotation_of_two_sentences_stays_on_one_caption(opening, closing):
    # The ETHOS film's round-2 review (M3-05): the caption sentences ended at "Done." inside the
    # quotation, so the reply spanned two captions although its sentence fits one line.
    quoted = f"An Agent hands back one sentence: {opening}Done. All tests pass.{closing} "
    text = quoted + "How much does that sentence actually say?"
    assert english_sentences(text) == [
        quoted,
        "How much does that sentence actually say?",
    ]
    phrases = english_phrases(text)
    assert phrases[0] == quoted
    assert not any(phrase.rstrip().endswith("Done.") for phrase in phrases)


@pytest.mark.parametrize("quote", ['"', "'"])
def test_one_role_for_every_reader(quote):
    # A quotation that the first thought opens and the second closes is open across the
    # sentence mark between them, as the display copy reads it.
    text = f"She said {quote}Wait. Not yet.{quote} and left"
    assert english_sentences(text) == [f"She said {quote}Wait. Not yet.{quote} ", "and left"]


def test_a_quotation_longer_than_a_line_divides_at_its_sentences():
    text = (
        'The reply read: "Every check in the suite passed. '
        'The release can go out today, as planned." Then it stopped.'
    )
    assert english_sentences(text) == [
        'The reply read: "Every check in the suite passed. ',
        'The release can go out today, as planned." ',
        "Then it stopped.",
    ]


def test_initials_and_a_possessive_read_every_latin_letter():
    # Initials beyond ASCII end no sentence; a possessive takes either apostrophe.
    assert english_sentences("Read É.D. Durkheim first. Then stop.") == [
        "Read É.D. Durkheim first. ",
        "Then stop.",
    ]
    assert all(english_grammar._possessive(word) for word in ("Zoë's", "Zoë’s"))


def test_english_caption_cues_preserve_connected_text_and_punctuation():
    copy = (
        "Before temporary work enters production, verify meaning, quality, "
        "permissions, and reproducibility for that use. "
        "Limited use still requires evidence and permission."
    )
    cues = captions_phrasing.segment_caption_phrases({"text": copy}, "en")
    assert "".join(cues) == copy
    assert all("\n" not in cue and len(cue) <= 66 for cue in cues)
    assert all(cue[0].isalpha() for cue in cues)
    with pytest.raises(ValueError, match="complete exact"):
        captions_phrasing.segment_caption_phrases(
            {"text": copy, "caption_phrases": ["Unrelated caption."]}, "en"
        )


def test_english_captions_keep_complements_and_rebalance_short_tails():
    passages = [
        # The third sentence of the Clarity item of the shared rules' definition of 信、达、雅
        # (section 「信、达、雅与外部状态核验」), word for word.
        (
            "The meaning arrives whole, in fluent, natural, idiomatic language, "
            "without word-for-word rendering of another language, piled jargon, "
            "or stock and templated phrasing. "
        ),
        "Writing applies these aims: titles name subject, purpose, and status. ",
        (
            "Define terms; use precise verbs, concrete nouns, a measured tone, "
            "and one point per paragraph. "
        ),
    ]
    for passage in passages:
        cues = english_phrases(passage)
        assert "".join(cues) == passage
        assert all(len(cue) <= 66 and "\n" not in cue for cue in cues)
        assert all(len(cue.split()) >= 3 for cue in cues)
        assert not any(cue.rstrip().endswith(("without", "and", "per")) for cue in cues)
        assert not any(
            cue.strip() in {"status.", "per paragraph.", "Define terms;"} for cue in cues
        )


@pytest.mark.parametrize(
    ("passage", "connected_phrase"),
    [
        (
            (
                "Local tests pass, but a report joins on the old identifier "
                "and may mismatch or lose entities."
            ),
            "old identifier",
        ),
        (
            (
                "Checked Agent output becomes a durable team fact only when its "
                "underlying source and limits enter the work’s authoritative system."
            ),
            "team fact",
        ),
        (
            "Retirement needs verified consumer migration or authorized withdrawal.",
            "consumer migration",
        ),
    ],
)
def test_english_caption_reflow_preserves_phrases_at_clause_boundaries(passage, connected_phrase):
    cues = captions_phrasing.segment_caption_phrases({"text": passage}, "en")
    assert "".join(cues) == passage
    assert all(len(cue) <= 66 and "\n" not in cue for cue in cues)
    assert any(connected_phrase in cue for cue in cues)
    assert all(len(cue.split()) >= 3 for cue in cues)


@pytest.mark.parametrize(
    ("passage", "closing_punctuation"),
    [
        (
            (
                "Answer first; honestly say “I don’t know.” "
                "Revise immediately when evidence overturns a position."
            ),
            ".”",
        ),
        (
            (
                "Use checkable statements: “Tests passed; the release owner must "
                "confirm the target environment before release.” "
                "Contrast “actively progressing,” which gives no next action."
            ),
            ".”",
        ),
        (
            'Answer honestly: "Is this current?" Verify the bound source.',
            '?"',
        ),
        (
            "Check its identity (including version!). Verify use.",
            "!).",
        ),
    ],
)
def test_english_caption_reflow_keeps_closing_punctuation_with_its_sentence(
    passage, closing_punctuation
):
    cues = captions_phrasing.segment_caption_phrases({"text": passage}, "en")
    assert "".join(cues) == passage
    assert any(closing_punctuation in cue for cue in cues)
    assert all(len(cue) <= 66 and "\n" not in cue for cue in cues)
    assert all(any(character.isalnum() for character in cue) for cue in cues)
    assert not any(cue.lstrip().startswith(("”", ")", "]", "}")) for cue in cues)
    thoughts = english_sentences(passage)
    assert "".join(thoughts) == passage
    assert not any(group.lstrip().startswith(("”", ")", "]", "}")) for group in thoughts)


def test_english_caption_reflow_preserves_every_current_paragraph():
    script = json.loads((repository.ROOT / "content/en/film-script.json").read_text())
    for segment in script["segments"].values():
        cues = english_phrases(segment["text"])
        assert "".join(cues) == segment["text"]
        assert all(len(cue) <= 66 and "\n" not in cue for cue in cues)
        assert all(any(character.isalnum() for character in cue) for cue in cues)
        assert (
            captions_phrasing.segment_caption_phrases(
                {"text": segment["text"], "caption_phrases": cues}, "en"
            )
            == cues
        )


def test_english_captions_keep_bound_words_with_their_phrase():
    # Round-9 review EN9-11: no line ends on a word that binds to what follows, and a
    # function word that closes its own phrase stays on the line it closes.
    sentences = {
        "Prefer the smallest experiment that separates the likely explanations. ": ("that"),
        "A feed that is accurate today cannot prove what was available back then. ": ("cannot"),
        "Development and verification are two activities within one responsibility. ": ("two"),
        "Even checked output becomes a lasting team fact only once its source "
        "and limits are recorded in the authoritative record. ": "only",
    }
    for sentence, bound in sentences.items():
        cues = english_phrases(sentence)
        assert "".join(cues) == sentence
        assert len(cues) > 1
        assert not any(cue.split()[-1] in {bound, "once"} for cue in cues), cues
    stranded = (
        "The guidelines bind members, and the Agents that members delegate to: "
        "AI systems that search, reason and act toward a goal. "
    )
    cues = english_phrases(stranded)
    assert any(cue.rstrip().endswith("delegate to:") for cue in cues), cues


@pytest.mark.parametrize(
    ("passage", "phrases"),
    [
        (
            (
                "High-risk use admission, permission changes, production releases, "
                "deletion or overwrite, and irreversible actions need the authorized "
                "decision owner's approval. "
            ),
            ["irreversible actions", "decision owner's"],
        ),
        (
            (
                "Stop and escalate, too, when another person's unrecognized or "
                "uncommitted work, or work of unknown ownership, appears; or when "
                "continuing would hide a failure, pollute a source of truth, make the "
                "harm worse, or present a guess as fact. "
            ),
            ["unrecognized or uncommitted work", "source of truth"],
        ),
        (
            (
                "When a data error, a production failure, or a permission or compliance "
                "breach threatens people, data, production, downstream use or "
                "compliance, whoever finds it contains it within their authority and "
                "tells the responsible owner. "
            ),
            ["permission or compliance breach", "contains it"],
        ),
        (
            (
                "A target without time, cost, compliance, technical and resource limits "
                "is not yet an executable commitment. "
            ),
            ["technical and resource limits"],
        ),
        (
            (
                "Changes to production, shared assets or critical management chains "
                "also need a defined subject, impact, task lead and authority; "
                "replayable inputs, logic, versions and outputs; tests, acceptance "
                "against agreed criteria and operational observation; and a release "
                "window with a rollback or degradation path. "
            ),
            ["agreed criteria"],
        ),
        (
            (
                "Checking the vendor's publication time separates two explanations: "
                "did the vendor publish late, or did our job start late? "
            ),
            ["publication time", "separates two explanations"],
        ),
        (
            (
                "An authorized person and a clear subject lead to a commitment and its "
                "boundary; then bounded action. "
            ),
            ["lead to a commitment"],
        ),
        (
            (
                "Within the stated boundaries, the responsible person closest to the "
                "facts chooses the method, tools and path. "
            ),
            ["person closest to the facts"],
        ),
        (
            (
                "Instead of “actively progressing”, say: the tests pass, and the "
                "release owner still needs to confirm the target environment. "
            ),
            ["needs to confirm"],
        ),
        # A modifier that takes a complement keeps the infinitive whole.
        (
            "And leave the system better able to catch and handle the next occurrence. ",
            ["to catch and handle the next occurrence"],
        ),
        # Round-13 review EN13-7: modifiers joined by "and" share their noun, a verb
        # keeps the "as" phrase it takes, and an instruction keeps the infinitive it
        # gives its object.
        (
            "For example: compare the vendor's earlier and revised price snapshots, read-only. ",
            ["the vendor's earlier and revised price snapshots"],
        ),
        (
            (
                "No fluency, effort or Agent efficiency offsets risks like these: "
                "fabricated, selectively hidden or unverified facts presented as "
                "established, completion claimed without current verification, Agent "
                "output standing in for fact, authorization or responsibility. "
            ),
            ["fabricated, selectively hidden or unverified facts", "presented as established"],
        ),
        (
            "Telling an Agent to “just handle it” does not set an authorization boundary. ",
            ["Telling an Agent to “just handle it”"],
        ),
        # Round-20 review EN20-13: a compound noun, a verb with its destination and a
        # listed phrase each stay in one cue.
        (
            (
                "For example: compare the vendor's earlier and revised price snapshots "
                "without changing anything. "
            ),
            ["price snapshots"],
        ),
        (
            (
                "If the agreed conditions are unmet, the work goes back to the member for "
                "revision within the delegation boundary. "
            ),
            ["goes back to the member"],
        ),
        (
            (
                "Fluency, effort and Agent efficiency never make up for risks like these: "
                "fabricated, selectively hidden or unverified facts presented as "
                "established, completion claimed without current verification, Agent "
                "output standing in for fact, authorization or responsibility, high-risk "
                "or irreversible action beyond authority, hidden blockers and failures. "
            ),
            ["Agent output", "standing in for fact, authorization or responsibility"],
        ),
        (
            (
                "This film follows the Data Department Work Guidelines in seven parts. "
                "It starts with why the work matters, then covers how to do it. "
            ),
            ["Data Department Work Guidelines"],
        ),
        (
            (
                "With the problem, scope or completion condition still missing, work is "
                "unframed. With a route and an owner but no action yet, it is planned. "
            ),
            ["the problem, scope or completion condition"],
        ),
    ],
)
@pytest.mark.usefixtures("script_terms")
def test_english_captions_keep_modifiers_terms_and_objects_whole(passage, phrases):
    # Round-11 review EN11-1: a modifier stays with its noun, a fixed term stays
    # whole, and a verb keeps its particle and the object it takes.
    cues = english_phrases(passage)
    assert "".join(cues) == passage
    assert all(len(cue) <= 66 and "\n" not in cue for cue in cues)
    for phrase in phrases:
        assert any(phrase in cue for cue in cues), cues


def test_english_caption_reflow_refuses_straddled_complete_thoughts():
    passage = (
        "Use the smallest sufficient model, revising it as evidence changes. "
        "Before collecting information, state which judgment it could change."
    )
    straddled = [
        "Use the smallest sufficient model, ",
        "revising it as evidence changes. Before collecting information, ",
        "state which judgment it could change.",
    ]
    with pytest.raises(ValueError, match="cross a caption sentence"):
        captions_phrasing.segment_caption_phrases(
            {"text": passage, "caption_phrases": straddled}, "en"
        )

    clauses = (
        "Admission sets acceptance criteria, permissions, limits, veto and exit; "
        "lineage records data sources and transformations."
    )
    cues = captions_phrasing.segment_caption_phrases({"text": clauses}, "en")
    assert "".join(cues) == clauses
    assert all(len(cue) <= 66 and "\n" not in cue for cue in cues)
    assert all(";" not in cue.rstrip()[:-1] for cue in cues)

    qualified = "Compare e.g. records and entities at ratio 1.5: units matter. Verify use."
    cues = english_phrases(qualified)
    assert "".join(cues) == qualified
    assert any("e.g." in cue for cue in cues)
    assert any("1.5:" in cue for cue in cues)
    assert not any("matter. Verify" in cue for cue in cues)


HEAD = (
    "It holds. "
    "Whether the result goes into the internal report is the head of research's own decision."
)
INFERENCE = "The inference is that the vendor can correct a value more than once."


def test_a_judge_breaks_a_sentence_again_at_a_phrase_boundary_where_fewer_lines_read_too_fast():
    # The judge names each line read too fast by where it starts and ends in the whole text. A
    # sentence keeps the grammar's lines unless lines that end where they end or at a phrase
    # boundary leave fewer read too fast; it then takes the cheapest of those.
    grammar = english_phrases(HEAD)
    assert grammar[1:] == [
        "Whether the result goes into the internal report is the head ",
        "of research's own decision.",
    ]
    fast = {"of research's own decision.", "Whether the result goes "}
    assert english_grammar.phrases(HEAD, LIMIT, "en", judge=lambda a, b: HEAD[a:b] in fast) == [
        "It holds. ",
        "Whether the result goes into the internal report ",
        "is the head of research's own decision.",
    ]
    # A judge that finds no line too fast keeps the grammar's lines, as no judge does.
    assert english_grammar.phrases(HEAD, LIMIT, "en", judge=lambda a, b: False) == grammar


def test_a_judge_never_takes_a_break_inside_a_phrase():
    # Only a break before the adjunct "more than once", which the grammar reads as inside a
    # phrase, would leave no line read too fast; the grammar's lines stay.
    kept = {"The inference is that the vendor can correct a value ", "more than once."}
    judged = english_grammar.phrases(
        INFERENCE, LIMIT, "en", judge=lambda a, b: INFERENCE[a:b] not in kept
    )
    assert (
        judged
        == english_phrases(INFERENCE)
        == [
            "The inference is that the vendor ",
            "can correct a value more than once.",
        ]
    )
