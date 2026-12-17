"""The verifier's complete decode of a delivered film against its delivery contract."""

import subprocess

import pytest

import filmkit.delivery.packaging as delivery_packaging
import filmkit.delivery.verification as delivery_verification
import filmkit.languages as languages
import filmkit.media as media
import filmkit.production as production
import filmkit.repository as repository
import filmkit.specification as specification
from filmkit.delivery.verification import VerificationError
from filmkit.film import FILM

# The runtime the edition's timeline states: an odd number of seconds, so the 1080p film's last
# keyframe group is half a group.
RUNTIME = 1477
FRAMES = RUNTIME * specification.FPS
SAMPLE_FRAMES = RUNTIME * specification.RATE


def probe(changes: dict) -> dict:
    """A probe of a delivered UHD film that meets the delivery contract, with changes.

    Each change names its field by keys and list indices joined by slashes; None removes it.
    """
    seconds = f"{RUNTIME:.6f}"
    language = languages.language("zh").iso639_2
    video = {
        "codec_type": "video",
        "avg_frame_rate": "60/1",
        "nb_frames": str(FRAMES),
        "has_b_frames": 0,
        "duration": seconds,
        "field_order": "progressive",
        "color_primaries": "bt709",
        "color_transfer": "bt709",
        "color_space": "bt709",
        "width": 3840,
        "height": 2160,
        "level": specification.H264_LEVELS[2160],
        "tags": {"language": language, "handler_name": "画面"},
    }
    audio = {
        "codec_type": "audio",
        "sample_rate": str(specification.RATE),
        "channels": 2,
        "duration": seconds,
        "tags": {"language": language, "handler_name": "中文旁白"},
    }
    release = delivery_packaging.delivered_tags(
        production.Edition("zh"), production.RENDITIONS["uhd"]
    )
    chapters = {"codec_type": "data", "tags": {"language": language, "handler_name": "Chapters"}}
    data = {
        "streams": [
            video,
            audio,
            {"codec_type": "video", "disposition": {"attached_pic": 1}},
            chapters,
        ],
        "format": {"duration": seconds, "tags": {**release, "author": specification.AUTHOR}},
        "chapters": [{}] * len(FILM.chapters),
    }
    for keys, value in changes.items():
        place = data
        *path, last = keys.split("/")
        for key in path:
            place = place[int(key)] if key.isdigit() else place[key]
        if value is None:
            del place[last]
        else:
            place[last] = value
    return data


@pytest.fixture
def decoded(tmp_path, monkeypatch):
    """A delivered UHD film whose decodes succeed, and a check of it under a changed probe."""
    script = repository.read(production.Edition("zh").script)
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    repository.write(
        production.Edition("zh").script, {"title": script["title"], "release": script["release"]}
    )
    (tmp_path / "VERSION").write_text("1.3.0\n")
    film = production.Edition("zh").film("uhd")
    film.parent.mkdir(parents=True)
    film.write_text("film\n")
    repository.write(production.Edition("zh").timeline, {"duration": RUNTIME})
    monkeypatch.setattr(media, "video_cadence", lambda *_: {})
    monkeypatch.setattr(media, "decoded_video_frames", lambda *_: FRAMES)
    monkeypatch.setattr(media, "decoded_audio_frames", lambda _path: SAMPLE_FRAMES)

    def check(changes=None):
        monkeypatch.setattr(media, "probe", lambda _path: probe(changes or {}))
        uhd = production.RENDITIONS["uhd"]
        return delivery_verification.verify_media(production.Edition("zh"), film, uhd)

    return film, check


def test_a_delivered_film_meeting_its_contract_is_decoded_completely(decoded):
    film, check = decoded
    assert check() == {
        "path": "build/artifacts/film/zh/sample-reel-zh-uhd.mp4",
        "sha256": repository.sha(film),
        "bytes": film.stat().st_size,
        "dimensions": [3840, 2160],
        "video_frames": FRAMES,
        "audio_sample_frames_decoded": SAMPLE_FRAMES,
    }
    # The QuickTime author tag stands in for the author tag, and an unknown field order passes.
    quicktime = {
        "format/tags/author": None,
        "format/tags/com.apple.quicktime.author": specification.AUTHOR,
        "streams/0/field_order": "unknown",
    }
    assert check(quicktime)["video_frames"] == FRAMES
    # The creation date that ExifTool writes beside the release keys passes.
    created = {"format/tags/com.apple.quicktime.creationdate": "2026-11-09T22:00:00+00:00"}
    assert check(created)["video_frames"] == FRAMES


@pytest.mark.parametrize(
    "changes",
    [
        {"streams/0/avg_frame_rate": "30/1"},
        {"streams/0/nb_frames": "89999"},
        {"streams/0/has_b_frames": 2},
        {"streams/0/duration": "1499.900000"},
        {"format/duration": "1500.100000"},
        {"streams/0/field_order": "tt"},
        {"streams/0/color_primaries": "bt2020"},
        {"streams/0/color_transfer": None},
        {"streams/0/color_space": "smpte170m"},
        {"streams/0/width": 1920},
        {"streams/0/level": 51},
        {"streams/1/sample_rate": "44100"},
        {"streams/1/channels": 1},
        {"streams/1/duration": "1499.000000"},
        {"streams/2/disposition": {}},
        {"format/tags/artist": "Someone else"},
        {"format/tags/author": "Someone else"},
        {"format/tags/genre": None},
        {"format/tags/com.apple.quicktime.title": "Another film"},
        # Spotlight lists every author-bearing QuickTime key, so only Author names the author.
        {"format/tags/com.apple.quicktime.artist": specification.AUTHOR},
        {"format/tags/hd_video": "2"},
        {"streams/0/tags": {"language": "zho", "handler_name": "VideoHandler"}},
        {"streams/0/tags": {"language": "eng"}},
        {"streams/1/tags": {}},
        # The chapter track speaks the edition's language too.
        {"streams/3/tags": {"language": "eng", "handler_name": "Chapters"}},
        {"chapters": []},
        {"streams/1/codec_type": "data"},
    ],
    ids=",".join,
)
def test_a_delivered_film_outside_its_contract_is_refused(decoded, changes):
    film, check = decoded
    with pytest.raises(VerificationError, match=f"delivery contract: {film.name}"):
        check(changes)


@pytest.mark.parametrize(("every", "passes"), [(2 * specification.FPS, True), (12, False)])
def test_a_delivered_1080p_film_holds_a_keyframe_every_2_seconds(
    decoded, monkeypatch, every, passes
):
    film, _ = decoded
    viewing = {
        "streams/0/width": 1920,
        "streams/0/height": 1080,
        "streams/0/level": specification.H264_LEVELS[1080],
        "format/tags/hd_video": "2",
    }
    monkeypatch.setattr(media, "probe", lambda _path: probe(viewing))
    keyframes = list(range(0, FRAMES, every))
    if passes:
        # 88,620 frames: the last keyframe stands 60 frames, half a group, before the end.
        assert (FRAMES, keyframes[-1]) == (88620, 88560)
    monkeypatch.setattr(media, "video_cadence", lambda *_: {"keyframes": keyframes})
    edition, rendition = production.Edition("zh"), production.RENDITIONS["1080p-captioned"]
    if passes:
        assert (
            delivery_verification.verify_media(edition, film, rendition)["video_frames"] == FRAMES
        )
    else:
        with pytest.raises(VerificationError, match=f"delivery contract: {film.name}"):
            delivery_verification.verify_media(edition, film, rendition)


def test_a_delivered_film_names_the_repositorys_version(decoded):
    film, check = decoded
    information = "format/tags/com.apple.quicktime.information"
    assert check({information: "版本号 1.3.0"})["video_frames"] == FRAMES
    with pytest.raises(VerificationError, match=f"delivery contract: {film.name}"):
        check({information: "版本号 1.2.0"})


def test_a_decoded_soundtrack_of_another_length_is_refused(decoded, monkeypatch):
    film, check = decoded
    monkeypatch.setattr(media, "decoded_audio_frames", lambda _path: SAMPLE_FRAMES + 1025)
    with pytest.raises(VerificationError, match=f"Decoded audio length differs: {film.name}"):
        check()
    # AAC encoder padding up to one frame of 1024 samples is distinct from the sample domain.
    monkeypatch.setattr(media, "decoded_audio_frames", lambda _path: SAMPLE_FRAMES + 1024)
    assert check()["audio_sample_frames_decoded"] == SAMPLE_FRAMES + 1024


def test_a_film_with_only_a_cover_picture_is_refused(decoded):
    _, check = decoded
    with pytest.raises(VerificationError, match="no video stream besides a cover picture"):
        check({"streams/0/codec_type": "data"})


def test_a_probe_that_fails_is_a_media_refusal_naming_its_last_line(decoded, monkeypatch):
    film, _ = decoded

    def refused(command, timeout=120):
        raise subprocess.CalledProcessError(
            command,
            command,
            stderr=b"moov atom not found\nsample-reel-zh-uhd.mp4: Invalid data found\n",
        )

    monkeypatch.setattr(repository, "run", refused)
    with pytest.raises(media.MediaError, match=r"^sample-reel-zh-uhd\.mp4: Invalid data found$"):
        delivery_verification.verify_media(
            production.Edition("zh"), film, production.RENDITIONS["uhd"]
        )


def test_a_probe_that_runs_past_its_deadline_is_a_media_refusal(decoded, monkeypatch):
    film, _ = decoded

    def ran_out(command, timeout=120):
        raise subprocess.TimeoutExpired(command, timeout)

    monkeypatch.setattr(repository, "run", ran_out)
    with pytest.raises(media.MediaError, match=r"^ffprobe did not end within 240 s$"):
        delivery_verification.verify_media(
            production.Edition("zh"), film, production.RENDITIONS["uhd"]
        )


def test_a_failed_media_read_refuses_the_edition_in_one_line(decoded, monkeypatch):
    film, _ = decoded
    monkeypatch.setattr(delivery_verification, "verify_bindings", lambda edition: {})
    monkeypatch.setattr(
        delivery_verification,
        "verify_films",
        lambda edition, files, renditions: delivery_verification.verify_media(
            edition, film, renditions[film.name]
        ),
    )

    def refused(command, timeout=120):
        raise subprocess.CalledProcessError(
            command,
            command,
            stderr=b"sample-reel-zh-uhd.mp4: Invalid data found when processing input\n",
        )

    monkeypatch.setattr(repository, "run", refused)
    with pytest.raises(SystemExit) as stopped:
        list(delivery_verification.qualified(technical_only=True))
    assert (
        stopped.value.code == "zh: sample-reel-zh-uhd.mp4: Invalid data found when processing input"
    )
