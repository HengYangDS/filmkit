"""Assemble the soundtrack with designed pauses, inner quiet and one program level.

The sound gate's measures and the lines it reads live here, so the review depends on the sound and
the sound on nothing of the review. A measure that refuses its input raises `SoundError`, which
each command reports as its refusal.
"""


class SoundError(ValueError):
    """A sound measure's input differs from what it requires."""
