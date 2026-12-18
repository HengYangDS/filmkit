"""Read media files through FFmpeg: stream metadata, frame cadence, complete decodes, loudness,
and a recording decoded to the film's samples.

Every command runs from the repository root with its input closed and a deadline. A file
that does not meet what a check requires raises `MediaError`.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import wave
from fractions import Fraction
from pathlib import Path

import numpy as np

import filmkit.repository as repository
from filmkit.specification import RATE


class MediaError(ValueError):
    """A media file differs from what its check requires."""


def _run(command: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    """Run a media tool's command from the repository root, its failure a `MediaError` naming the
    tool's last line, or the deadline it ran past."""
    try:
        return repository.run(command, timeout=timeout)
    except subprocess.CalledProcessError as error:
        raise MediaError(repository.last_line(error)) from None
    except subprocess.TimeoutExpired:
        msg = f"{command[0]} did not end within {timeout} s"
        raise MediaError(msg) from None


def _json(command: list[str], timeout: int) -> dict:
    """FFprobe's JSON output for a command, refused in `MediaError` where it is not JSON."""
    stdout = _run(command, timeout).stdout
    try:
        return json.loads(stdout)
    except ValueError as error:
        msg = f"ffprobe printed output that is not JSON: {error}"
        raise MediaError(msg) from None


def probe(path: Path) -> dict:
    """The file's streams, format and chapters as FFprobe reports them."""
    command = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_chapters"]
    return _json([*command, "-of", "json", str(path)], 240)


def video_cadence(path: Path, expected_frames: int, fps: int) -> dict:
    """Qualify every presentation time of the first video stream, including internal splices.

    Each frame must start within one tick of its place on the fps grid and last one frame. The
    record names the frames whose packets are keyframes, in presentation order.
    """
    data = _json(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_packets",
            "-show_streams",
            "-show_entries",
            "stream=time_base:packet=pts,duration,flags",
            "-of",
            "json",
            str(path),
        ],
        240,
    )
    streams = data.get("streams") or []
    try:
        time_base = Fraction(streams[0]["time_base"])
        step = Fraction(1, fps) / time_base
        packets = data.get("packets")
        if not isinstance(packets, list):
            raise TypeError("packets")
        packets = sorted(packets, key=lambda packet: int(packet["pts"]))
    except (IndexError, KeyError, TypeError, ValueError, ZeroDivisionError) as bad:
        msg = f"ffprobe's cadence output names no usable time base and packet pts: {bad}"
        raise MediaError(msg) from None
    if len(packets) != expected_frames:
        msg = f"Unexpected presentation frame count: {len(packets)}"
        raise MediaError(msg)
    for frame, packet in enumerate(packets):
        try:
            pts, duration = int(packet["pts"]), int(packet["duration"])
        except (KeyError, TypeError, ValueError) as bad:
            msg = f"Packet at frame {frame} has no integer pts and duration: {bad}"
            raise MediaError(msg) from None
        if abs(Fraction(pts) - frame * step) > 1:
            msg = f"Presentation cadence differs at frame {frame}: {pts} ticks"
            raise MediaError(msg)
        if abs(Fraction(duration) - step) > 1:
            msg = f"Frame duration differs at frame {frame}: {duration} ticks"
            raise MediaError(msg)
    return {
        "frames": len(packets),
        "time_base": str(time_base),
        "fps": fps,
        "presentation_start": 0,
        "presentation_end": expected_frames / fps,
        "every_frame_checked": True,
        "keyframes": [
            frame for frame, packet in enumerate(packets) if "K" in packet.get("flags", "")
        ],
    }


def decoded_video_frames(path: Path, expected_frames: int, timeout: int) -> int:
    """Decode the complete first video and audio streams and count the decoded frames.

    Any decoder message or exit status refuses the file, as does a count other than the
    expected one.
    """
    try:
        decode = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-nostdin",
                "-i",
                str(path),
                "-map",
                "0:v:0",
                "-map",
                "0:a:0",
                "-progress",
                "pipe:1",
                "-f",
                "null",
                "-",
            ],
            cwd=repository.ROOT,
            capture_output=True,
            check=False,
            stdin=subprocess.DEVNULL,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        msg = f"ffmpeg did not end within {timeout} s"
        raise MediaError(msg) from None
    if decode.returncode != 0 or decode.stderr:
        msg = f"Decoding failed: {decode.stderr.decode()[:600]}"
        raise MediaError(msg)
    counts = re.findall(rb"(?m)^frame=(\d+)$", decode.stdout)
    if not counts or int(counts[-1]) != expected_frames:
        msg = f"Decoded {int(counts[-1]) if counts else 0} of {expected_frames} frames"
        raise MediaError(msg)
    return expected_frames


def frame_psnr(first: Path, second: Path, timeout: int) -> list[float]:
    """Each decoded frame's PSNR between two files' pictures, in one FFmpeg pass over both;
    infinite where the two frames are equal in every sample."""
    stats = _run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(first),
            "-i",
            str(second),
            "-lavfi",
            "[0:v:0][1:v:0]psnr=stats_file=-",
            "-f",
            "null",
            "-",
        ],
        timeout=timeout,
    ).stdout.decode()
    values = [float(value) for value in re.findall(r"psnr_avg:(\S+)", stats)]
    if not values:
        msg = "FFmpeg's PSNR pass reported no frame's PSNR"
        raise MediaError(msg)
    return values


def decoded_audio_frames(path: Path) -> int:
    """Decode the first audio stream to 16-bit stereo and count its sample frames."""
    pcm = _run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-ac",
            "2",
            "-f",
            "s16le",
            "-acodec",
            "pcm_s16le",
            "-",
        ],
        240,
    ).stdout
    return len(pcm) // 4


PACKAGING_TAGS = ("encoder", "creation_time", "com.apple.quicktime.creationdate")


def decoded_audio(path: Path, timeout: int) -> str:
    """The SHA-256 of a film's first audio stream, decoded."""
    hashed = _run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ],
        timeout=timeout,
    ).stdout.decode()
    return hashed.strip().removeprefix("SHA256=")


def container(path: Path) -> dict:
    """A film's streams, duration, chapters and tags, apart from its packaging labels."""
    data = probe(path)
    keys = (
        "codec_type",
        "codec_name",
        "width",
        "height",
        "sample_rate",
        "channels",
        "nb_frames",
    )
    return {
        "streams": [
            {key: stream.get(key) for key in keys}
            | {
                "cover": bool(stream.get("disposition", {}).get("attached_pic")),
                "tags": {
                    key: value
                    for key, value in stream.get("tags", {}).items()
                    if key in ("language", "handler_name")
                },
            }
            for stream in data["streams"]
        ],
        "duration": data["format"].get("duration"),
        "chapters": [
            (
                chapter["start_time"],
                chapter["end_time"],
                chapter.get("tags", {}).get("title"),
            )
            for chapter in data.get("chapters", [])
        ],
        "tags": {
            key: value
            for key, value in data["format"].get("tags", {}).items()
            if key not in PACKAGING_TAGS
        },
    }


def decoded_recording(path: Path, work: Path) -> np.ndarray:
    """Decode a recording through FFmpeg to 16-bit stereo at the film's rate, through the WAV
    file `work`, and return its samples."""
    _run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(path),
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            "-f",
            "wav",
            str(work),
        ]
    )
    with wave.open(str(work)) as wave_file:
        return (
            np.frombuffer(wave_file.readframes(wave_file.getnframes()), dtype="<i2")
            .reshape(-1, 2)
            .copy()
        )


def decoded(path: Path) -> np.ndarray:
    """A recording decoded as the assembly decodes it (`decoded_recording`), through a work file
    removed after."""
    with tempfile.TemporaryDirectory(prefix="filmkit-decode-") as work:
        return decoded_recording(path, Path(work) / "recording.wav")


def loudness(path: Path, timeout: int) -> dict:
    """Integrated loudness, loudness range and true peak by FFmpeg's EBU R128 meter."""
    log = _run(
        ["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        timeout=timeout,
    ).stderr.decode()
    summary = log[log.rfind("Summary:") :]
    level = {}
    for key, label in (
        ("integrated_lufs", "I"),
        ("loudness_range_lu", "LRA"),
        ("true_peak_dbtp", "Peak"),
    ):
        found = re.search(label + r":\s+(-?[\d.]+)", summary)
        if found is None:
            msg = f"Loudness measurement returned no {key}"
            raise MediaError(msg)
        level[key] = float(found[1])
    return level


# Two durations agree when they differ by less than this many seconds.
DURATION_TOLERANCE = 1e-6


def durations_hold(info: dict, runtime: float) -> bool:
    """Whether the container and every sound stream last `runtime` within DURATION_TOLERANCE,
    and the file holds at least one sound stream."""
    container = info.get("format", {}).get("duration")
    sounds = [
        stream.get("duration")
        for stream in info.get("streams", [])
        if stream.get("codec_type") == "audio"
    ]
    values = [_parsed(float, value) for value in (container, *sounds)]
    return bool(sounds) and all(
        value is not None and abs(value - runtime) < DURATION_TOLERANCE for value in values
    )


def video_stream(info: dict) -> dict:
    """The probed file's video stream: the first one that is not an attached cover picture."""
    for stream in info.get("streams", []):
        cover = stream.get("disposition", {}).get("attached_pic")
        if stream.get("codec_type") == "video" and not cover:
            return stream
    msg = "The file holds no video stream besides a cover picture"
    raise MediaError(msg)


def require_video(
    info: dict, *, frames: int, fps: int, size: tuple[int, int], duration: float
) -> dict:
    """The probed file's video stream, refused unless it meets the video contract.

    The stream must hold `frames` frames at `fps` and `size`, and both the stream and the
    container must last `duration` within `DURATION_TOLERANCE` seconds. It must hold no B-frames:
    every picture and film is stored in the order it is shown, as the renderer stores its own.
    """
    video, container = video_stream(info), info.get("format", {})
    seconds = {
        "stream duration": _parsed(float, video.get("duration")),
        "container duration": _parsed(float, container.get("duration")),
    }
    held = {
        "frame count": _parsed(int, video.get("nb_frames")) == frames,
        "frame rate": _parsed(Fraction, video.get("avg_frame_rate")) == fps,
        "frame size": (video.get("width"), video.get("height")) == tuple(size),
        "B-frames": video.get("has_b_frames") == 0,
    } | {
        name: value is not None and abs(value - duration) < DURATION_TOLERANCE
        for name, value in seconds.items()
    }
    differing = [name for name, met in held.items() if not met]
    if differing:
        name = container.get("filename", "the file")
        msg = f"Video differs from its contract in {name}: {', '.join(differing)}"
        raise MediaError(msg)
    return video


def _parsed(kind: type, value: object) -> object | None:
    """A probe field read as `kind`, or None when it is absent or not of that kind."""
    try:
        return kind(value)
    except TypeError, ValueError, ZeroDivisionError:
        return None
