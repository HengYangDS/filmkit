"""Red tests for the review measurement nice-to-haves (Finding 31)."""

import numpy as np

import filmkit.review.measurement as review_measurement


def test_chapter_measures_omits_pitch_key_for_a_chapter_with_no_voiced_frames():
    # Finding 31: chapter_measures called np.percentile on an empty f0 array (IndexError in
    # numpy >= 2.5.5) and np.median on an empty levels list (NaN); both must be omitted.
    chapter = {
        "units": 5,
        "articulated": 1.0,
        "nuclei": 2,
        "starts": [],
        "levels": [],
    }
    result = review_measurement.chapter_measures("zh", np.zeros(8000), 8000, chapter)
    assert result == {
        "units_per_articulated_second": 5.0,
        "acoustic_syllables_per_articulated_second": 2.0,
        "acoustic_per_written_syllable": 0.4,
    }
