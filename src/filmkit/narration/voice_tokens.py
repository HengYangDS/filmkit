"""What the voice is given for a thought, divided as the voice divides it: the tokens of its own
tokenizer (design decision 1 of carry-each-reading-to-the-voice).

The voice, Qwen3-TTS through mlx-audio, is given a thought's spoken text, followed by its run-on's
where a retake reads on (`filmkit.narration.group_generation`). mlx-audio wraps that text as
`PREFIX` and `SUFFIX` say, encodes it with the tokenizer that transformers' `AutoTokenizer` loads
from the voice snapshot's folder, and gives the model the ids between the wrapper's first three
and last five. That tokenizer is a byte-level BPE, which merges characters within a run of Han
characters and never across a mark, so a token may join two words, as 形成长期 is given as
形 | 成长 | 期, and may join a thought's last character to its run-on's first.

This module loads the same tokenizer from the snapshot's three tokenizer files alone, each first
checked against its pin (`filmkit.narration.snapshots.Snapshot.tokenizer`), with no network, and
gives each token's span in what the voice is given. It imports transformers, which the lock pins
through mlx-audio, when a tokenizer is first asked for, so a check reads the version the voice
runs and a reader that asks for none pays no import. transformers' advisories while it imports and
loads, that PyTorch is not found and, where the folder holds the whole snapshot, that its
configuration names another model, say nothing of the tokenizer, so they are held back while it
loads and transformers' logging is put back after. A file that is missing or holds other bytes
than its pin is refused in one line that names it and `filmkit supply tokenizer`
(`TokenizerError`), which places the files.
"""

from __future__ import annotations

import functools
import os

import filmkit.repository as repository
from filmkit.narration import model_runtime
from filmkit.narration.snapshots import VOICE

# How mlx-audio wraps the text it gives the voice, before and after it.
PREFIX = "<|im_start|>assistant\n"
SUFFIX = "<|im_end|>\n<|im_start|>assistant\n"
# The wrapper's tokens before and after the text, which mlx-audio drops.
BEFORE, AFTER = 3, 5
# The command that places the tokenizer, which a refusal names.
SUPPLY = "filmkit supply tokenizer"
# The variable that holds back transformers' advisories, as its warning on import.
ADVISORIES = "TRANSFORMERS_NO_ADVISORY_WARNINGS"


class TokenizerError(ValueError):
    """The voice's tokenizer files are not in its folder as their pins hold them."""


def tokenizer():
    """The voice's tokenizer, loaded from its three files in the voice's folder below the film's
    root once a process, once each file is checked against its pin.

    Raises:
        TokenizerError: a file is missing or differs from its pin, named in one line with
            `filmkit supply tokenizer`.
    """
    differs = VOICE.tokenizer_differs()
    if differs is not None:
        msg = f"the voice's tokenizer: {differs}; run {SUPPLY}"
        raise TokenizerError(msg)
    return _loaded(str(repository.ROOT / VOICE.folder))


@functools.cache
def _loaded(folder: str):
    """The tokenizer that transformers loads from a folder as mlx-audio loads the voice's, read
    from the folder alone, its advisories and warnings held back while it imports and loads."""
    held = os.environ.get(ADVISORIES)
    os.environ[ADVISORIES] = "1"
    try:
        model_runtime.serial_tokenizers()
        from transformers import AutoTokenizer
        from transformers.utils import logging

        level = logging.get_verbosity()
        logging.set_verbosity_error()
        try:
            return AutoTokenizer.from_pretrained(folder, local_files_only=True)
        finally:
            logging.set_verbosity(level)
    finally:
        if held is None:
            del os.environ[ADVISORIES]
        else:
            os.environ[ADVISORIES] = held


def spans(text: str, run_on: str = "", divider=None) -> list[tuple[int, int]]:
    """Each token's span, start and end, in what the voice is given for a thought: its spoken text
    `text`, followed by its run-on's `run_on`, in their order, the wrapper's tokens left out. The
    divider is the voice's tokenizer (`tokenizer`) unless another is given."""
    divider = divider or tokenizer()
    encoded = divider(
        PREFIX + text + run_on + SUFFIX, return_offsets_mapping=True, add_special_tokens=False
    )
    offsets = encoded["offset_mapping"][BEFORE:-AFTER]
    return [(max(0, start - len(PREFIX)), end - len(PREFIX)) for start, end in offsets]
