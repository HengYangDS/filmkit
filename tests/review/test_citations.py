"""The check that a round's changes note cites evidence that exists and is bound to the current
build (`filmkit.review.citations`)."""

import pytest

import filmkit.repository as repository
import filmkit.review.citations as citations
from filmkit.production import Edition
from filmkit.review import ReviewError

PREFIX = "the changes note cites evidence that is missing or not current: "


def refused(note):
    with pytest.raises(ReviewError) as raised:
        citations.refuse(note)
    return str(raised.value)


def test_a_cited_evidence_file_that_is_missing_is_refused(root):
    note = "- Repairs: see `build/evidence/picture/ink-scan-zh.txt`.\n"
    assert refused(note) == PREFIX + "build/evidence/picture/ink-scan-zh.txt: cited and missing"


def test_a_bound_composition_must_be_the_current_file(root, put):
    put(root / "picture/film.js", "export const film = 1;\n")
    now = repository.sha(root / "picture/film.js")
    scan = put(
        root / "build/evidence/picture/ink-scan-zh.txt",
        f"subject: picture/film.js {now[:16]}, scanned\nframes 1\n",
    )
    citations.refuse("- `build/evidence/picture/ink-scan-zh.txt`\n")
    scan.write_text("subject: picture/film.js deadbeefcafe, scanned\n")
    assert refused("- `build/evidence/picture/ink-scan-zh.txt`\n") == (
        PREFIX
        + "build/evidence/picture/ink-scan-zh.txt: bound to picture/film.js deadbeef, current "
        + now[:8]
    )


def test_a_bound_timeline_must_be_the_current_file(root, put):
    timeline = Edition("zh").timeline
    now = repository.sha(timeline)
    record = put(
        root / "build/evidence/picture/frames.txt",
        f"subject: build/artifacts/film/zh/timeline.json {now[:16]} on this build\n",
    )
    citations.refuse("- `build/evidence/picture/frames.txt`\n")
    record.write_text("subject: build/artifacts/film/zh/timeline.json 0000000000000000\n")
    assert refused("- `build/evidence/picture/frames.txt`\n") == (
        PREFIX
        + "build/evidence/picture/frames.txt: bound to build/artifacts/film/zh/timeline.json "
        + f"00000000, current {now[:8]}"
    )


def test_a_subject_line_binds_the_composition_and_the_timeline_both(root, put):
    put(root / "picture/film.js", "film\n")
    composition = repository.sha(root / "picture/film.js")
    timeline = repository.sha(Edition("en").timeline)
    put(
        root / "build/evidence/picture/scan.txt",
        f"subject: picture/film.js {composition[:16]} on build/artifacts/film/en/timeline.json "
        f"{timeline[:16]}, scanned\n",
    )
    citations.refuse("- `build/evidence/picture/scan.txt`\n")


def test_a_bare_file_name_in_the_folder_of_a_cited_path_is_cited(root, put):
    put(root / "picture/film.js", "film\n")
    now = repository.sha(root / "picture/film.js")
    put(root / "build/evidence/picture/ink-scan-zh.txt", "frames 1\n")
    put(
        root / "build/evidence/picture/ink-scan-en.txt",
        "subject: picture/film.js deadbeef01, scanned\n",
    )
    note = "- `build/evidence/picture/ink-scan-zh.txt`, `ink-scan-en.txt`\n"
    stale = "build/evidence/picture/ink-scan-en.txt: bound to picture/film.js deadbeef"
    assert refused(note) == f"{PREFIX}{stale}, current {now[:8]}"


def test_a_backticked_name_outside_the_evidence_folder_is_no_citation(root, put):
    put(root / "build/evidence/picture/notes.txt", "scanned by hand\n")
    citations.refuse(
        "- see `changes.md` and `ink-scan-en.txt` and `build/evidence/picture/notes.txt`\n"
    )


def test_a_cited_folder_and_an_unbound_record_pass(root, put):
    put(root / "build/evidence/reviews/round-41/changes.md", "- earlier round\n")
    put(root / "build/evidence/picture/notes.txt", "scanned by hand\n")
    citations.refuse(
        "- reviewed `build/evidence/reviews/round-41/` and `build/evidence/reviews/round-41` "
        "and `build/evidence/picture/notes.txt`\n"
    )


def test_a_bound_subject_the_film_lacks_is_refused(root, put):
    put(root / "build/evidence/picture/scan.txt", "subject: picture/film.js deadbeef01\n")
    assert refused("- `build/evidence/picture/scan.txt`\n") == (
        PREFIX
        + "build/evidence/picture/scan.txt: bound to picture/film.js deadbeef, which does not "
        "exist"
    )


def test_a_first_line_that_is_no_subject_line_binds_nothing(root, put):
    put(root / "picture/film.js", "film\n")
    put(root / "build/evidence/picture/scan.txt", "note: picture/film.js deadbeef01\n")
    citations.refuse("- `build/evidence/picture/scan.txt`\n")


def test_every_problem_is_named_once_in_one_refusal(root, put):
    put(root / "picture/film.js", "film\n")
    now = repository.sha(root / "picture/film.js")
    put(root / "build/evidence/picture/a.txt", "subject: picture/film.js 0000000000000000\n")
    note = (
        "- `build/evidence/picture/a.txt` and `build/evidence/picture/b.txt` and again "
        "`build/evidence/picture/a.txt`\n"
    )
    assert refused(note) == (
        PREFIX
        + f"build/evidence/picture/a.txt: bound to picture/film.js 00000000, current {now[:8]}; "
        "build/evidence/picture/b.txt: cited and missing"
    )
