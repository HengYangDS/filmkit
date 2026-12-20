"""Media probes, frame cadence and complete decodes through FFmpeg."""

import subprocess
import wave

import pytest
from PIL import Image

import filmkit.media as media
import filmkit.repository as repository


@pytest.mark.ffmpeg
def test_the_cadence_names_the_keyframes(tmp_path):
    film = tmp_path / "keyed.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-f",
            "lavfi",
            "-i",
            "testsrc2=s=64x36:r=60",
            "-frames:v",
            "240",
            "-c:v",
            "libx264",
            "-bf",
            "0",
            "-g",
            "120",
            "-sc_threshold",
            "0",
            str(film),
        ],
        check=True,
        capture_output=True,
        timeout=30,
    )
    assert media.video_cadence(film, 240, 60)["keyframes"] == [0, 120]


@pytest.mark.ffmpeg
def test_mixed_time_base_splice_requires_native_cadence(tmp_path):
    first, second = tmp_path / "first.mp4", tmp_path / "second.mp4"
    for target, scale, color in [(first, 90000, "black"), (second, 15360, "white")]:
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-f",
                "lavfi",
                "-i",
                f"color={color}:s=64x36:r=60",
                "-frames:v",
                "60",
                "-c:v",
                "libx264",
                "-bf",
                "0",
                "-video_track_timescale",
                str(scale),
                str(target),
            ],
            check=True,
            capture_output=True,
            timeout=30,
        )
    manifest = tmp_path / "segments.txt"
    manifest.write_text(f"file '{first}'\nfile '{second}'\n")
    bad = tmp_path / "bad.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(manifest),
            "-c",
            "copy",
            str(bad),
        ],
        check=True,
        capture_output=True,
        timeout=30,
    )
    with pytest.raises(media.MediaError, match=r"cadence|duration"):
        media.video_cadence(bad, 120, 60)
    normalized = tmp_path / "normalized.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(second),
            "-c",
            "copy",
            "-video_track_timescale",
            "90000",
            str(normalized),
        ],
        check=True,
        capture_output=True,
        timeout=30,
    )
    manifest.write_text(f"file '{first}'\nfile '{normalized}'\n")
    good = tmp_path / "good.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(manifest),
            "-c",
            "copy",
            str(good),
        ],
        check=True,
        capture_output=True,
        timeout=30,
    )
    assert media.video_cadence(good, 120, 60)["every_frame_checked"]


def test_long_film_decode_finishes_and_rejects_partial_or_corrupt_results(
    tmp_path,
    monkeypatch,
):
    """Keep complete decode mandatory when its runtime exceeds the old limit."""
    movie = tmp_path / "current-film.mp4"
    outputs = [
        (0, b"frame=36000\nprogress=continue\nframe=72000\nprogress=end\n", b""),
        (0, b"frame=71999\nprogress=end\n", b""),
        (0, b"frame=72000\nprogress=end\n", b"decode error"),
        (1, b"frame=72000\nprogress=end\n", b""),
    ]

    def slower_complete_decode(command, *, timeout, **kwargs):
        assert command == [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-nostdin",
            "-i",
            str(movie),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-progress",
            "pipe:1",
            "-f",
            "null",
            "-",
        ]
        assert kwargs["stdin"] == subprocess.DEVNULL
        if timeout < 620:
            raise subprocess.TimeoutExpired(command, timeout)
        return subprocess.CompletedProcess(command, *outputs.pop(0))

    monkeypatch.setattr(media.subprocess, "run", slower_complete_decode)
    assert media.decoded_video_frames(movie, 72000, 1200) == 72000
    for _ in range(3):
        with pytest.raises(media.MediaError):
            media.decoded_video_frames(movie, 72000, 1200)
    assert not outputs


@pytest.mark.ffmpeg
def test_native_probe_reads_complete_packaged_subject(tmp_path):
    movie = tmp_path / "probe-subject.mp4"
    video = tmp_path / "probe-video.mp4"
    cover = tmp_path / "cover.png"
    Image.new("RGB", (160, 90), "#10151a").save(cover)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-f",
            "lavfi",
            "-i",
            "color=c=0x10151a:s=160x90:r=60:d=1",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=48000:cl=stereo",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v:0",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-t",
            "1",
            str(video),
        ],
        stdin=subprocess.DEVNULL,
        check=True,
        timeout=30,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(video),
            "-i",
            str(cover),
            "-map",
            "0",
            "-map",
            "1:v:0",
            "-c",
            "copy",
            "-c:v:1",
            "mjpeg",
            "-disposition:v:1",
            "attached_pic",
            str(movie),
        ],
        stdin=subprocess.DEVNULL,
        check=True,
        timeout=30,
    )
    data = media.probe(movie)
    assert float(data["format"]["duration"]) == 1
    assert any(s.get("disposition", {}).get("attached_pic") for s in data["streams"])


def probed(**video):
    """A probe result: a cover picture before the film's video stream, as packaging writes."""
    stream = {
        "codec_type": "video",
        "nb_frames": "120",
        "avg_frame_rate": "60/1",
        "width": 64,
        "height": 36,
        "duration": "2.000000",
        "has_b_frames": 0,
    }
    cover = {"codec_type": "video", "disposition": {"attached_pic": 1}}
    return {"streams": [cover, stream | video], "format": {"duration": "2.000000"}}


def test_the_duration_contract_holds_every_sound_stream_and_the_container_within_tolerance():
    runtime = 2.0
    within = f"{runtime + media.DURATION_TOLERANCE / 2:.9f}"
    beyond = f"{runtime + media.DURATION_TOLERANCE * 2:.9f}"

    def info(container="2.000000", sounds=("2.000000",)):
        streams = [{"codec_type": "video", "duration": container}] + [
            {"codec_type": "audio", "duration": sound} for sound in sounds
        ]
        return {"streams": streams, "format": {"duration": container}}

    assert media.durations_hold(info("2.000000", ("2.000000", within)), runtime)
    assert not media.durations_hold(info(beyond, ("2.000000",)), runtime)
    assert not media.durations_hold(info("2.000000", ("2.000000", beyond)), runtime)
    assert not media.durations_hold(info("2.000000", ()), runtime)
    assert not media.durations_hold(info(None, ("2.000000",)), runtime)


def test_the_video_contract_reads_the_film_stream_not_the_cover():
    contract = {"frames": 120, "fps": 60, "size": (64, 36), "duration": 2}
    assert media.require_video(probed(), **contract)["nb_frames"] == "120"
    for change, field in [
        ({"nb_frames": "119"}, "frame count"),
        ({"avg_frame_rate": "30/1"}, "frame rate"),
        ({"width": 32}, "frame size"),
        ({"has_b_frames": 2}, "B-frames"),
        ({"has_b_frames": None}, "B-frames"),
        ({"duration": "2.100000"}, "stream duration"),
        ({"duration": None}, "stream duration"),
    ]:
        with pytest.raises(media.MediaError, match=field):
            media.require_video(probed(**change), **contract)
    with pytest.raises(media.MediaError, match="no video stream besides a cover picture"):
        media.video_stream({"streams": probed()["streams"][:1]})


def test_cadence_without_a_stream_or_packets_is_a_media_refusal(monkeypatch, tmp_path):
    for data in ({}, {"streams": [], "packets": []}, {"streams": [{"time_base": "1/90000"}]}):
        monkeypatch.setattr(media, "_json", lambda command, timeout, data=data: data)
        with pytest.raises(media.MediaError):
            media.video_cadence(tmp_path / "film.mp4", 120, 60)


@pytest.mark.parametrize(
    "packets",
    [
        [{"pts": "abc", "duration": 1500}, {"pts": 0, "duration": 1500}],
        [{"pts": 0}, {"pts": 1500, "duration": 1500}],
    ],
)
def test_a_packet_without_integer_pts_and_duration_is_a_media_refusal(
    monkeypatch, tmp_path, packets
):
    data = {"streams": [{"time_base": "1/90000"}], "packets": packets}
    monkeypatch.setattr(media, "_json", lambda command, timeout: data)
    with pytest.raises(media.MediaError):
        media.video_cadence(tmp_path / "film.mp4", 2, 60)


def finished(stdout: bytes) -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(["ffprobe"], 0, stdout=stdout, stderr=b"")


def test_a_command_that_fails_is_a_media_refusal_naming_its_last_line(monkeypatch, tmp_path):
    def refused(command, timeout=120):
        raise subprocess.CalledProcessError(
            command,
            command,
            stderr=b"opening line\nsample-reel.mp4: Invalid data found when processing input\n",
        )

    monkeypatch.setattr(repository, "run", refused)
    film = tmp_path / "sample-reel.mp4"
    reads = (
        media.probe,
        lambda path: media.video_cadence(path, 120, 60),
        lambda path: media.decoded_audio_frames(path),
        lambda path: media.decoded_audio(path, 30),
        lambda path: media.frame_psnr(path, path, 30),
        lambda path: media.loudness(path, 30),
        lambda path: media.decoded_recording(path, tmp_path / "work.wav"),
    )
    for read in reads:
        with pytest.raises(
            media.MediaError, match=r"^sample-reel\.mp4: Invalid data found when processing input$"
        ):
            read(film)


def test_a_command_that_runs_past_its_deadline_is_a_media_refusal(monkeypatch, tmp_path):
    def ran_out(command, timeout=120):
        raise subprocess.TimeoutExpired(command, timeout)

    monkeypatch.setattr(repository, "run", ran_out)
    film = tmp_path / "sample-reel.mp4"
    for read, said in (
        (media.probe, "ffprobe did not end within 240 s"),
        (lambda path: media.video_cadence(path, 120, 60), "ffprobe did not end within 240 s"),
        (lambda path: media.frame_psnr(path, path, 30), "ffmpeg did not end within 30 s"),
        (lambda path: media.loudness(path, 30), "ffmpeg did not end within 30 s"),
    ):
        with pytest.raises(media.MediaError, match=f"^{said}$"):
            read(film)


def test_a_decode_that_runs_past_its_deadline_is_a_media_refusal(monkeypatch, tmp_path):
    def ran_out(command, *, timeout, **options):
        raise subprocess.TimeoutExpired(command, timeout)

    monkeypatch.setattr(media.subprocess, "run", ran_out)
    with pytest.raises(media.MediaError, match=r"^ffmpeg did not end within 7200 s$"):
        media.decoded_video_frames(tmp_path / "film.mp4", 72000, 7200)


def test_output_that_is_not_the_json_a_read_parses_is_a_media_refusal(monkeypatch, tmp_path):
    monkeypatch.setattr(repository, "run", lambda command, timeout=120: finished(b"not json"))
    for read in (media.probe, lambda path: media.video_cadence(path, 120, 60)):
        with pytest.raises(media.MediaError, match=r"^ffprobe printed output that is not JSON"):
            read(tmp_path / "film.mp4")


def test_a_psnr_pass_that_prints_no_value_is_refused(monkeypatch, tmp_path):
    monkeypatch.setattr(repository, "run", lambda command, timeout=120: finished(b"frame:0\n"))
    with pytest.raises(media.MediaError, match=r"^FFmpeg's PSNR pass reported no frame's PSNR$"):
        media.frame_psnr(tmp_path / "first.mp4", tmp_path / "second.mp4", 7200)


@pytest.mark.ffmpeg
def test_decoded_audio_frames_counts_the_sample_frames_of_a_mono_stream(tmp_path):
    mono = tmp_path / "mono.wav"
    with wave.open(str(mono), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(16000)
        audio.writeframes(b"\x00\x01" * 1600)
    assert media.decoded_audio_frames(mono) == 1600
