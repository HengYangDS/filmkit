"""Each packaged film names the picture it shows, and its encode reads that picture's file."""

import json

import pytest
import test_packaging

import filmkit.delivery.packaging as delivery_packaging
import filmkit.delivery.verification as delivery_verification
import filmkit.picture.rendering as picture_rendering
import filmkit.production as production
import filmkit.repository as repository
import filmkit.review.record as review_record
import filmkit.script as film_script
import filmkit.specification as specification
from filmkit.delivery.verification import VerificationError

# The packaging tests' root, with FFmpeg and ExifTool simulated, under its own name.
packaging_root = test_packaging.packaging_root
CAPTIONED = "sample-reel-final-picture.mp4"
UNCAPTIONED = "sample-reel-final-picture-uncaptioned.mp4"


def shown(edition) -> list[tuple[str, str]]:
    """Each film of the edition's package with the picture it names."""
    package = json.loads(edition.film_package.read_text())
    return [(m["path"], m["picture"]) for m in package["editions"]]


def test_each_film_reads_the_picture_it_shows(packaging_root):
    _, edition, calls = packaging_root
    delivery_packaging.package_film(edition)
    assert shown(edition) == [
        ("sample-reel-zh-uhd.mp4", "captioned"),
        ("sample-reel-zh-1080p-captioned.mp4", "captioned"),
        ("sample-reel-zh-uhd-uncaptioned.mp4", "uncaptioned"),
        ("sample-reel-zh-1080p-uncaptioned.mp4", "uncaptioned"),
    ]
    encodes = [command for command, _ in calls if command[0] == "ffmpeg" and "-f" in command]
    read = [command[command.index("-i") + 1].rsplit("/", 1)[-1] for command in encodes]
    assert read == [CAPTIONED, CAPTIONED, UNCAPTIONED, UNCAPTIONED]


@pytest.mark.usefixtures("unleveled")
def test_the_sample_builds_its_picture_from_modules_and_a_review_binds_the_composed_digest(copied):
    root, edition = copied, production.Edition("zh")
    # The picture is the film's modules: no tracked script stands in its tree, and the composed
    # script lives at the place staging copies from.
    assert not (root / "picture/film.js").exists()
    composed = root / picture_rendering.COMPOSITION_SCRIPT
    assert composed.is_file()
    members = dict(picture_rendering.staged_members())
    assert members["film.js"] == picture_rendering.COMPOSITION_SCRIPT
    stage = root / "build/runtime/work/stage-check"
    member = picture_rendering.copy_member(stage, "film.js", members["film.js"])
    assert member == {
        "source": str(picture_rendering.COMPOSITION_SCRIPT),
        "path": "film.js",
        "sha256": repository.sha(composed),
    }
    assert (stage / "film.js").read_bytes() == composed.read_bytes()
    # The shot plan records the composed file's SHA-256 as the picture's composition.
    script = film_script.read("zh")
    timeline = {
        "duration": 60,
        "fps": specification.FPS,
        "segments": [
            {
                "id": scene["id"],
                "title": scene["title"],
                "text": scene["text"],
                "start": 0.0,
                "end": 1.0,
                "voice_start": 0.0,
                "voice_end": 1.0,
                "gap_kind": "opening",
            }
            for scene in script["segments"]
        ],
        "captions": [],
    }
    repository.write(edition.timeline, timeline)
    delivery_packaging.refresh_shot_plan(edition, timeline)
    plan = repository.read(edition.shot_plan)
    assert plan["composition_sha256"] == repository.sha(composed)
    assert plan["composition_owner"] == str(picture_rendering.COMPOSITION_SCRIPT)
    # A review binds the composed script's digest; verification reads that digest from the
    # composed file and refuses a release whose composed script differs from the reviewed one.
    files = sorted(edition.films)
    for film in files:
        film.parent.mkdir(parents=True, exist_ok=True)
        film.write_bytes(film.name.encode())
    report = production.review_report(edition.production_review)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("# Review\n", encoding="utf-8")
    review = {
        "schema_version": review_record.SCHEMA_VERSION,
        "language": edition.code,
        "reviewer": "independent reviewer",
        "media": [
            {"path": repository.relative(film), "sha256": repository.sha(film)} for film in files
        ],
        "script_sha256": repository.sha(root / edition.script),
        "composition_sha256": repository.sha(composed),
        "scores": dict.fromkeys(review_record.DIMENSIONS, 96),
        "overall": 96.0,
        "findings": [],
        "human_listening": {"state": "performed"},
        "report": {"path": repository.relative(report), "sha256": repository.sha(report)},
    }
    repository.write(edition.production_review, review)
    accepted = delivery_verification.verify_review(edition, files)
    assert accepted["overall"] == 96.0
    composed.write_text(composed.read_text(encoding="utf-8") + "// changed\n", encoding="utf-8")
    with pytest.raises(VerificationError, match="Review does not cover the current delivered"):
        delivery_verification.verify_review(edition, files)
