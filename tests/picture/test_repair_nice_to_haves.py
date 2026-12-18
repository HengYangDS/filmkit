"""Red tests for the picture repair nice-to-haves (Finding 30)."""

import test_repair

import filmkit.picture.repair as picture_repair

pair = test_repair.pair


def test_next_attempt_survives_a_folder_its_listing_missed(pair, monkeypatch):
    # Finding 30: next_attempt computed max(numbered) + 1 and then mkdir(), so a session that
    # listed before another session created a folder claimed the same number and failed; the
    # interleaving is reproduced by hiding an existing numbered folder from the first listing
    # only, as a session that listed before that folder was created sees it.
    repairs = pair.picture_repairs
    (repairs / "1").mkdir(parents=True)
    seen: list[str] = []
    real = picture_repair.re.fullmatch

    def once(pattern, name):
        seen.append(name)
        return None if seen.count("1") == 1 else real(pattern, name)

    monkeypatch.setattr(picture_repair.re, "fullmatch", once)
    assert picture_repair.next_attempt(pair) == repairs / "2"
