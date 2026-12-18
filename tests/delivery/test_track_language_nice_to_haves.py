"""Red tests for the track-language nice-to-haves (Finding 27)."""

import struct

import pytest

from filmkit.delivery.track_language import TrackLanguageError


def test_a_truncated_extended_size_box_raises_track_language_error():
    # Finding 27: boxes() read data[at+8:at+16] without checking length first; a box whose
    # 4-byte size field is 1 (meaning extended size) but whose payload ends before byte 16
    # raises struct.error instead of TrackLanguageError.
    from filmkit.delivery.track_language import boxes as _boxes

    # 12 bytes: size=1 (extended), kind, plus only 4 of the 8 required extended-size bytes.
    partial_ext = struct.pack(">I4sI", 1, b"mdat", 0)
    with pytest.raises(TrackLanguageError):
        list(_boxes(partial_ext, 0, len(partial_ext)))
