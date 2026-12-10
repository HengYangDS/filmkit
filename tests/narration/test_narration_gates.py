"""What the gates say of a narration judged whole: each thought's one speaking rate."""

import filmkit.narration.flow as flow
import filmkit.narration.gates as gates


def judged(rate: float, *failed: str, line: float | None = 6.9) -> dict:
    """A thought's row as its take alone judged it."""
    measure = {"rate": rate, **({"why": "no line"} if line is None else {"line": line})}
    return {
        "thought": "28.5",
        flow.SPEAKING_RATE: measure,
        "lines": {flow.SPEAKING_RATE: flow.rate_line(measure)},
        "failed": list(failed),
    }


def test_a_bound_takes_rate_is_its_segments_figure_and_the_line_judges_that_one():
    # 28.5 of the December edition: 6.91 aligned alone, 6.79 in its segment, as the review reads.
    asked = gates.Asked({}, {"28.5": 6.79})
    (row,) = gates.with_gates([judged(6.91, "units", "speaking_rate")], asked)
    assert (row["speaking_rate"]["rate"], row["failed"]) == (6.79, ["units"])
    assert row["lines"]["speaking_rate"] == {"passes": True, "rate": 6.79, "line": 6.9}
    # The other way, a take under its line alone and above it in its segment is refused once.
    (row,) = gates.with_gates([judged(6.88)], gates.Asked({"28.5": ["rate"]}, {"28.5": 6.93}))
    assert row["failed"] == ["speaking_rate", "gate-rate"]


def test_a_rate_no_line_judges_and_a_narration_no_gate_was_asked_of_stand_as_they_were():
    (row,) = gates.with_gates([judged(7.4, line=None)], gates.Asked({}, {"28.5": 7.2}))
    assert (row["lines"]["speaking_rate"]["passes"], row["failed"]) == (None, [])
    (row,) = gates.with_gates([judged(6.91, "speaking_rate")], None)
    assert (row["gate"], row["failed"]) == (gates.NOT_ASKED, ["speaking_rate"])
