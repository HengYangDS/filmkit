"""One-process setup for the narration models: the tokenizer pool suppressed and MLX threads
started while the requests to end are held back.

Each process that loads a narration model calls mlx-audio's loader through `loaded`, which makes
MLX's first work in that process inside `held_back` once and sets `TOKENIZERS_PARALLELISM=false`
through `serial_tokenizers` before it, so that MLX's threads start holding the requests back and
no tokenizer starts a pool of threads (design decision 4 of
hold-each-request-while-the-handlers-change).
"""

from __future__ import annotations

import os
import tempfile
from typing import TYPE_CHECKING

import filmkit.child_processes as child_processes

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Any

# The environment variable that prevents a fast tokenizer from starting a pool of threads at its
# first encoding; set before transformers loads one.
_PARALLELISM = "TOKENIZERS_PARALLELISM"


def serial_tokenizers() -> None:
    """Prevent the fast tokenizer from starting a pool of threads at its first encoding."""
    os.environ[_PARALLELISM] = "false"


_warmed_up = False


def loaded(load: Callable, *args: Any, **kwargs: Any) -> Any:
    """Call mlx-audio's loader, making MLX's first work inside `held_back` once a process
    and setting `TOKENIZERS_PARALLELISM=false` before transformers loads a tokenizer.

    MLX's threads start holding the requests back when they are started inside the hold, as
    a child of a holding thread does; the tokenizer starts no pool of threads.
    Importing this module alone imports no module of MLX.
    """
    global _warmed_up
    serial_tokenizers()
    if not _warmed_up:
        with child_processes.held_back():
            import mlx.core as mx

            mx.eval(mx.zeros((1024,)) + 1)
            with mx.stream(mx.cpu):
                mx.eval(mx.ones((4, 4)) * 2)
            with tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, "warm-up.safetensors")
                mx.save_safetensors(path, {"w": mx.ones((8, 8))})
                mx.eval(mx.load(path)["w"] + 1)
        _warmed_up = True
    return load(*args, **kwargs)
