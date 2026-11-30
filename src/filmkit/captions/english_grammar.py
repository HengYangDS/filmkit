"""Set a passage as caption lines that break at English's grammatical boundaries: the phrasing
`english-grammar`, which a language's declaration chooses (`filmkit.languages`), as English does.

Each sentence, and each long independent clause, is kept together, as is a short quotation of
several sentences, and its lines take the cheapest breaks: after a phrase mark or before a
clause, phrase or predicate, never after a word that binds to what follows, at a comfortable
line length, and never inside a declared term where the term fits on a line. Where a judge of each
line's reading time is given, a sentence keeps those lines unless lines that end where they end or
at a phrase boundary leave fewer read too fast; a line the judge rules out is never taken, and a
sentence whose own lines hold one keeps them. A caption sentence says a term where its words, read
as the lines read them, hold the term's in a row (`said`).
"""

from __future__ import annotations

import re
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING

from filmkit.captions import CaptionError
from filmkit.languages import pattern, quotation
from filmkit.narration.spoken_units import (
    CLOSING_MARKS,
    PHRASE_BREAKS,
    SEMICOLONS,
    SENTENCE_ENDS,
    quotation_open,
)

if TYPE_CHECKING:
    from collections.abc import Callable

_ENDS, _CLOSERS, _SEMICOLONS = (
    re.escape(marks) for marks in (SENTENCE_ENDS, CLOSING_MARKS, SEMICOLONS)
)
# Abbreviations such as "e.g." and decimal points do not end a sentence.
_PROTECTED_DOTS = re.compile(rf"\b(?:[{pattern('latin')}]\.){{2,}}|(?<=\w)\.(?=\w)")
# A possessive ends in either apostrophe and an s.
_POSSESSIVE = re.compile(f"[{pattern('apostrophes')}]s$")
# A sentence runs through its end marks, the closing marks after them and the spaces after
# those; the passage's last sentence may have no end mark.
_SENTENCE = re.compile(rf"[^{_ENDS}]*[{_ENDS}]+(?:[{_CLOSERS}]+[{_ENDS}]*)*[ \t]*|[^{_ENDS}]+$")
_CLAUSE = re.compile(rf"[^{_SEMICOLONS}]*[{_SEMICOLONS}][{_CLOSERS}]*[ \t]*|[^{_SEMICOLONS}]+$")
# A clause of fewer than 16 characters or three words introduces its continuation and stays
# with it.
INTRODUCTION_CHARACTERS = 16
INTRODUCTION_WORDS = 3
# The strength of a break that falls inside a phrase (`_break_strength`).
INSIDE_A_PHRASE = 36


def _long_sentence_clauses(sentence: str) -> list[str]:
    """Divide a sentence at its semicolons; a short introductory instruction stays whole."""
    clauses, buffer = [], ""
    for clause in _CLAUSE.findall(sentence):
        buffer += clause
        if (
            len(buffer.rstrip()) >= INTRODUCTION_CHARACTERS
            and len(buffer.split()) >= INTRODUCTION_WORDS
        ):
            clauses.append(buffer)
            buffer = ""
    if buffer:
        clauses.append(buffer)
    return clauses


def _join_open_quotations(text: str, sentences: list[str], limit: int, code: str) -> list[str]:
    """Join each sentence that begins inside an open quotation to the unit before it while the two
    fit the caption limit, so a short quotation of several sentences stays whole. Each straight
    quote opens or closes one by the role the pairing reads over the whole text, in the language
    of `code` (`filmkit.languages.quotation`)."""
    joined: list[str] = []
    position, roles = 0, quotation.roles(text, code)
    for sentence in sentences:
        if (
            joined
            and quotation_open(text[:position], roles)
            and len((joined[-1] + sentence).rstrip()) <= limit
        ):
            joined[-1] += sentence
        else:
            joined.append(sentence)
        position += len(sentence)
    return joined


def sentences(text: str, limit: int, code: str) -> list[str]:
    """Keep complete sentences and long independent clauses together.

    A sentence that ends inside an open quotation continues into the next while both fit the
    caption limit; a sentence longer than the caption limit divides at its semicolons. No
    English caption crosses the end of one of these units; they are not the narration's
    thought groups.
    """
    protected = _PROTECTED_DOTS.sub(lambda match: match[0].replace(".", "\0"), text)
    sentences = [text[match.start() : match.end()] for match in _SENTENCE.finditer(protected)]
    if "".join(sentences) != text:
        msg = "English caption sentences must preserve the exact text"
        raise CaptionError(msg)
    sentences = _join_open_quotations(text, sentences, limit, code)
    groups = []
    for sentence in sentences:
        groups.extend([sentence] if len(sentence) <= limit else _long_sentence_clauses(sentence))
    if "".join(groups) != text:
        msg = "English thought groups must preserve the exact text"
        raise CaptionError(msg)
    return groups


CLAUSE_STARTS = frozenset(
    {
        "if",
        "when",
        "while",
        "unless",
        "until",
        "because",
        "although",
        "though",
        "whereas",
        "since",
        "once",
        "whether",
    }
)
# Words that bind to what follows: a line never ends on one unless punctuation closes its
# phrase there.
GLUE = CLAUSE_STARTS | frozenset(
    {
        "a",
        "an",
        "the",
        "and",
        "or",
        "but",
        "nor",
        "of",
        "to",
        "in",
        "on",
        "at",
        "by",
        "for",
        "from",
        "with",
        "without",
        "through",
        "per",
        "as",
        "than",
        "into",
        "across",
        "between",
        "against",
        "during",
        "about",
        "before",
        "after",
        "within",
        "its",
        "their",
        "our",
        "your",
        "his",
        "her",
        "my",
        "whose",
        "this",
        "these",
        "those",
        "each",
        "every",
        "any",
        "some",
        "no",
        "such",
        "another",
        "both",
        "all",
        "either",
        "neither",
        "several",
        "two",
        "three",
        "four",
        "five",
        "six",
        "seven",
        "eight",
        "nine",
        "ten",
        "that",
        "which",
        "who",
        "whom",
        "where",
        "why",
        "how",
        "what",
        "we",
        "they",
        "you",
        "he",
        "she",
        "i",
        "is",
        "are",
        "was",
        "were",
        "be",
        "been",
        "being",
        "can",
        "could",
        "may",
        "might",
        "must",
        "should",
        "will",
        "would",
        "shall",
        "have",
        "has",
        "had",
        "do",
        "does",
        "did",
        "not",
        "cannot",
        "never",
        "only",
        "also",
        "even",
        "just",
        "still",
        "already",
    }
)
QUALIFIED_STARTS = frozenset(
    {
        ("only", "when"),
        ("only", "if"),
        ("even", "if"),
        ("even", "when"),
        ("rather", "than"),
    }
)
CONJUNCTIONS = frozenset({"and", "or", "but", "nor"})
# Modifiers joined by these share the noun after them.
JOINERS = frozenset({"and", "or"})
PHRASE_STARTS = frozenset(
    {
        "of",
        "to",
        "in",
        "on",
        "at",
        "by",
        "for",
        "from",
        "with",
        "without",
        "through",
        "per",
        "as",
        "than",
        "before",
        "after",
        "into",
        "across",
        "between",
        "against",
        "during",
        "about",
        "or",
        "but",
        "nor",
    }
)
PREDICATE_STARTS = frozenset(
    {
        "can",
        "could",
        "may",
        "might",
        "must",
        "should",
        "will",
        "would",
        "shall",
        "is",
        "are",
        "was",
        "were",
        "has",
        "have",
        "had",
        "do",
        "does",
        "did",
    }
)
# A verb stays with the object pronoun or noun phrase it takes, and a modifier with the noun
# it qualifies.
OBJECT_PRONOUNS = frozenset({"it", "them", "him", "her", "us", "me"})
MODIFIER_ENDINGS = ("ible", "able", "ive", "ous", "ful", "ical", "ed")
DETERMINERS = frozenset(
    {
        "a",
        "an",
        "the",
        "this",
        "these",
        "those",
        "its",
        "their",
        "our",
        "your",
        "his",
        "her",
        "my",
        "each",
        "every",
        "any",
        "some",
        "no",
        "such",
        "another",
        "both",
        "all",
        "two",
        "three",
        "four",
        "five",
        "six",
        "seven",
        "eight",
        "nine",
        "ten",
    }
)
# A verb or adjective keeps the particle its sense needs ("lead to", "rests on"),
# and an adjective phrase after its noun ("the person closest to the facts")
# stays with that noun.
BOUND_PAIRS = frozenset(
    (verb, particle)
    for verbs, particle in (
        ("lead leads led need needs closest", "to"),
        ("rest rests depend depends rely relies", "on"),
        ("belong belongs", "with"),
        ("presented treated counted described shown reported recorded regarded", "as"),
    )
    for verb in verbs.split()
)
# A verb of instruction keeps the infinitive it gives its object ("telling an
# Agent to ...").
INSTRUCTIONS = frozenset(
    {
        "tell",
        "tells",
        "telling",
        "told",
        "ask",
        "asks",
        "asking",
        "asked",
        "allow",
        "allows",
        "allowing",
        "allowed",
        "require",
        "requires",
        "requiring",
        "required",
        "expect",
        "expects",
        "expecting",
        "expected",
        "instruct",
        "instructs",
        "instructing",
        "instructed",
        "permit",
        "permits",
        "permitting",
        "permitted",
    }
)
POSTNOMINAL = frozenset({("closest", "to")})
# Punctuation that closes a phrase where a line may end.
_CLOSES_PHRASE = PHRASE_BREAKS + SENTENCE_ENDS


def _participle(word: str) -> bool:
    return len(word) > 4 and word.endswith("ed") and not word.endswith("eed")


def _possessive(word: str) -> bool:
    return _POSSESSIVE.search(word) is not None


def _word(token: str) -> str:
    """A token's word: lowercased, without the punctuation around it."""
    return re.sub(r"^[^\w]+|[^\w]+$", "", token.strip()).lower()


def caption_term_words(terms: tuple[str, ...]) -> tuple[tuple[str, ...], ...]:
    """Each declared caption term as the words a caption line compares with its own: each of
    its words as `_word` reads a caption's, so a term binds whatever case it is declared in."""
    return tuple(tuple(_word(word) for word in term.split()) for term in terms)


def _tokens(sentence: str) -> tuple[list[str], list[str]]:
    """A caption sentence's tokens, each a run of characters and the white space after it, and
    each token's word as `_word` reads it: one reading of a caption's words, for its lines and
    for the terms it says."""
    tokens = re.findall(r"\S+\s*", sentence)
    if "".join(tokens) != sentence:
        msg = "English caption tokens must preserve exact spacing"
        raise CaptionError(msg)
    return tokens, [_word(token) for token in tokens]


def said(text: str, limit: int, code: str, terms: tuple[str, ...]) -> set[str]:
    """The terms of `terms` that a caption sentence of `text` says, at the caption limit `limit` of
    the language of `code`: the term's words in a row, each read as a caption's
    (`caption_term_words`). A term with no non-empty word keeps nothing whole and is said by none.
    The white space that opens a sentence, such as a no-break space after a full stop, holds no
    word and is read past.
    """
    bound = {
        term: words
        for term, words in zip(terms, caption_term_words(terms), strict=True)
        if any(words)
    }
    found = set()
    for sentence in sentences(text, limit, code):
        words = _tokens(sentence.lstrip())[1]
        found |= {
            term
            for term, held in bound.items()
            if any(tuple(words[at : at + len(held)]) == held for at in range(len(words)))
        }
    return found


def _break_strength(words: list[str], last: int, tail_end: str) -> int:
    """How strongly the text breaks before word last; a lower strength is a better line end.

    A phrase mark breaks most strongly, then the opening of a clause, of a phrase and of a
    predicate; any other break falls inside a phrase.
    """
    following = words[last]
    if tail_end in PHRASE_BREAKS:
        return 2
    if (
        following in CLAUSE_STARTS
        or tuple(words[last : last + 2]) in QUALIFIED_STARTS
        or (
            following in CONJUNCTIONS
            and last + 1 < len(words)
            and words[last + 1] in PREDICATE_STARTS
        )
    ):
        return 3
    if following in PHRASE_STARTS or (
        # A participle after its noun opens a phrase of its own
        # ("facts presented as established").
        _participle(following) and last + 1 < len(words) and words[last + 1] in PHRASE_STARTS
    ):
        return 12
    if following in PREDICATE_STARTS | {"cannot"}:
        return 24
    return INSIDE_A_PHRASE


def _binds(words: list[str], last: int, tail_end: str) -> bool:
    """Whether a line that ends before word last ends on a word that binds to what follows, a
    function word or a possessive, with no punctuation closing its phrase there."""
    bound = words[last - 1] in GLUE or _possessive(words[last - 1])
    return bound and tail_end not in _CLOSES_PHRASE


def _phrase_ends(tokens: list[str], words: list[str]) -> set[int]:
    """The tokens before which a line of a sentence may end at a phrase boundary, a break that the
    grammar reads as one (`_break_strength`) after no word that binds to what follows; and its end.
    """
    return {len(tokens)} | {
        last
        for last in range(1, len(tokens))
        if _break_strength(words, last, tail := tokens[last - 1].rstrip()[-1]) < INSIDE_A_PHRASE
        and not _binds(words, last, tail)
    }


def _open_break_penalty(words: list[str], last: int) -> int:
    """What a break before word last costs when no punctuation closes the phrase there."""
    following, penalty = words[last], 0
    if following in OBJECT_PRONOUNS:
        penalty += 60
    elif following in DETERMINERS:
        penalty += 30
    # A modifier before "and" or "or" shares the coming noun ("technical and resource
    # limits"); before another function word it takes a complement instead ("able to").
    if words[last - 1].endswith(MODIFIER_ENDINGS) and (
        following in JOINERS or following not in GLUE
    ):
        penalty += 40
    # Modifiers joined by "and" or "or" after a determiner or a possessive share the noun
    # after them ("the vendor's earlier and revised price snapshots").
    if (
        following in JOINERS
        and 2 <= last < len(words) - 2
        and words[last + 1].endswith(MODIFIER_ENDINGS)
        and words[last + 2] not in GLUE
        and (words[last - 2] in DETERMINERS or _possessive(words[last - 2]))
    ):
        penalty += 40
    if (words[last - 1], following) in BOUND_PAIRS:
        penalty += 60
    if following == "to" and INSTRUCTIONS & set(words[max(0, last - 3) : last]):
        penalty += 30
    if tuple(words[last : last + 2]) in POSTNOMINAL:
        penalty += 30
    return penalty


def _splits_term(words: list[str], last: int, terms: tuple[tuple[str, ...], ...]) -> bool:
    """Whether a line that ends before word last splits a declared caption term."""
    return last < len(words) and any(
        tuple(words[last - offset : last - offset + len(term)]) == term
        for term in terms
        for offset in range(1, len(term))
    )


def _break_cost(tokens: list[str], words: list[str], last: int) -> int:
    """What a line that ends before token last costs for its break, wherever it starts."""
    tail_end = tokens[last - 1].rstrip()[-1]
    cost = 0
    if last < len(tokens):
        cost = _break_strength(words, last, tail_end)
        if tail_end not in _CLOSES_PHRASE:
            cost += _open_break_penalty(words, last)
        # A function word closing its own phrase ("delegate to:") stays with that phrase
        # rather than opening the next line.
        if words[last] in GLUE and tokens[last].rstrip()[-1] in _CLOSES_PHRASE:
            cost += 60
    # A possessive binds to the noun it names, as a determiner does.
    if _binds(words, last, tail_end):
        cost += 90
    return cost


def _cheapest_lines(
    tokens: list[str],
    costs: dict[int, int],
    splits: set[int],
    limit: int,
    fast: Callable[[int, int], bool | None] | None = None,
    ends: set[int] | None = None,
) -> tuple[tuple[int, int, float], list[int]]:
    """The cheapest lines of a sentence's tokens, each within the caption limit, by the token
    before which each ends, with what they cost.

    Lines that split fewer declared terms win, the breaks before the tokens in `splits`
    splitting one each; then, where `fast` names each line read too fast by its first token and
    the token it ends before, fewer such lines, and none holds a line it names None; among those,
    a line costs 16, the cost of its break, 90 more when it holds fewer than three tokens or 16
    characters, and the square of its distance from 48 characters over 80. A line ends only
    before a token of `ends`, where given. A tie keeps the shortest early line.
    """
    best: dict[int, tuple[tuple[int, int, float], list[int]]] = {len(tokens): ((0, 0, 0), [])}
    for first in range(len(tokens) - 1, -1, -1):
        candidates = []
        for last in range(first + 1, len(tokens) + 1):
            cue = "".join(tokens[first:last])
            if len(cue) > limit:
                break
            if last not in best or (ends is not None and last not in ends):
                continue
            tail = cue.rstrip()
            weight = False if fast is None else fast(first, last)
            if weight is None:
                continue
            short = 90 if last - first < 3 or len(tail) < 16 else 0
            (split, slow, rest), after = best[last]
            cost = rest + 16 + costs[last] + short + (len(tail) - 48) ** 2 / 80
            candidates.append(((split + (last in splits), slow + weight, cost), [last, *after]))
        if candidates:
            best[first] = min(candidates, key=lambda item: item[0])
    if 0 not in best:
        msg = "An English caption token exceeds its readable slot"
        raise CaptionError(msg)
    return best[0]


def phrases(
    text: str,
    limit: int,
    code: str,
    terms: tuple[str, ...] = (),
    judge: Callable[[int, int], bool | None] | None = None,
) -> list[str]:
    """Prefer grammatical boundaries over equally sized fragments of a phrase. A line holds at
    most `limit` characters, the caption limit of the language of `code`, and a term of `terms`,
    the ones the edition declares as it writes them, stays on one line where it fits.

    `judge`, where given, names each line read too fast by where it starts and ends in `text`,
    and with None each line that may not stand at all. A sentence then keeps its lines unless
    lines that split no more terms, end only where those end or at a phrase boundary
    (`_phrase_ends`) and hold no line that may not stand leave fewer read too fast; it takes the
    cheapest of the lines that leave the fewest. A sentence whose own lines hold a line that may
    not stand keeps them.
    """
    bound, lines, at = caption_term_words(terms), [], 0
    for sentence in sentences(text, limit, code):
        tokens, words = _tokens(sentence)
        costs = {last: _break_cost(tokens, words, last) for last in range(1, len(tokens) + 1)}
        splits = {last for last in range(1, len(tokens)) if _splits_term(words, last, bound)}
        ends = _cheapest_lines(tokens, costs, splits, limit)[1]
        if judge is not None:
            edges = list(accumulate(map(len, tokens), initial=at))

            def fast(first: int, last: int, edges: list[int] = edges) -> bool | None:
                return judge(edges[first], edges[last])

            marks = [fast(first, last) for first, last in pairwise([0, *ends])]
            if None not in marks:
                allowed = _phrase_ends(tokens, words) | set(ends)
                (_, fewer, _), timed = _cheapest_lines(tokens, costs, splits, limit, fast, allowed)
                ends = timed if fewer < sum(marks) else ends
        lines.extend("".join(tokens[first:last]) for first, last in pairwise([0, *ends]))
        at += len(sentence)
    if "".join(lines) != text:
        msg = "English captions must retain exact narration"
        raise CaptionError(msg)
    return lines
