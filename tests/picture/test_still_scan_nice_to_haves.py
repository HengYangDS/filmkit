"""Red tests for the picture still-scan nice-to-haves (Finding 29)."""

import json

import numpy as np
import pytest

import filmkit.picture.still_scan as still_scan

# One grey frame, the same for every decoded take, as the scan reads.
frame = np.full((still_scan.HEIGHT, still_scan.WIDTH), 15, dtype=np.uint8)


def test_a_limit_below_reported_speech_seconds_refuses(tmp_path, monkeypatch):
    # Finding 29: judged() accepted a limit below REPORTED_SPEECH_SECONDS (1 s), but
    # reported() filters out runs whose speech is below that floor, so such a limit could
    # never return any finding; it must be refused.
    monkeypatch.setattr(still_scan.repository, "ROOT", tmp_path)
    monkeypatch.setattr(still_scan.repository, "sha", lambda _path: "digest")
    monkeypatch.setattr(still_scan, "frame_rate", lambda _movie: 30)
    monkeypatch.setattr(still_scan, "decode", lambda _movie, **_kw: iter([frame, frame]))
    (tmp_path / "film.mp4").write_bytes(b"film")
    (tmp_path / "timeline.json").write_text(json.dumps({"segments": [{"words": []}]}))
    with pytest.raises(still_scan.StillScanError, match="limit"):
        still_scan.judged(
            tmp_path / "film.mp4",
            tmp_path / "timeline.json",
            limit=still_scan.REPORTED_SPEECH_SECONDS - 0.5,
        )
