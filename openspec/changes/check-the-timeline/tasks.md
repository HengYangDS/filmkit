## 1. The refusal

- [x] 1.1 Refuse an alignment whose items are not an ordered timeline in `validate_aligned_recording`, naming
      the item's index and the property it broke (design decisions 1 and 3). Done when
      `tests/narration/test_selection.py` holds the scenarios of "An alignment's timeline is ordered": a
      start that goes backwards, a span that begins before the previous item ends, a span that ends before it
      starts and a time that is not finite are each refused, and an ordered timeline passes.
- [x] 1.2 Keep a zero-length span accepted (decision 2). Done when the same test file holds the scenario
      "A zero-length span stands", with an item whose start and end are equal, and the selection passes it.

## 2. The measure

- [x] 2.1 Record the films' measurement that the Change rests on, and rerun it after the check lands. Done when
      the command in `design.md` under Evidence prints no `negative`, `start_back` or `overlap` count on the
      four caches, with its figure kept in `build/evidence/check-the-timeline/`.
