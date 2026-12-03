"""One-process setup for the narration models: the tokenizer pool suppressed, no progress-bar
thread or lock, and MLX's threads started while the requests to end are held back.

Each process that loads a narration model calls mlx-audio's loader through `loaded`. Before the
loader it sets `TOKENIZERS_PARALLELISM=false` through `serial_tokenizers`, so that no tokenizer
starts a pool of threads, and keeps tqdm from starting a thread or creating a multiprocessing
lock through `without_progress_threads`. It makes MLX's first work in that process inside
`held_back` once, so that MLX's threads start holding the requests back (design decision 4 of
hold-each-request-while-the-handlers-change).
"""

from __future__ import annotations

import os
import tempfile
import threading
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


def without_progress_threads() -> None:
    """Keep tqdm from starting a thread and from creating a multiprocessing lock.

    mlx-audio's generators construct a tqdm even for a bar they disable. The construction starts
    the monitor thread, which takes requests that the main thread holds back, and creates a lock
    on a multiprocessing semaphore, which a command that ends by `os._exit` leaves for the
    resource tracker to report on standard error after the command's one line.
    """
    from tqdm import tqdm

    tqdm.monitor_interval = 0
    tqdm.set_lock(threading.RLock())


_warmed_up = False


def loaded(load: Callable, *args: Any, **kwargs: Any) -> Any:
    """Call mlx-audio's loader, after the settings that keep threads that take requests from
    starting, and with MLX's first work made inside `held_back` once a process.

    MLX's threads start holding the requests back when they are started inside the hold, as a
    child of a holding thread does. The save and load of a small file is the work that starts
    the thread that takes a request; the evaluations after it, on the GPU and on the CPU
    stream, start none (measured with mlx 0.32.5). The tokenizer starts no pool of threads and
    tqdm no monitor thread. Importing this module alone imports no module of MLX.
    """
    global _warmed_up
    serial_tokenizers()
    without_progress_threads()
    if not _warmed_up:
        with child_processes.held_back():
            import mlx.core as mx

            with tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, "warm-up.safetensors")
                mx.save_safetensors(path, {"w": mx.ones((8, 8))})
                mx.eval(mx.load(path)["w"] + 1)
        _warmed_up = True
    return load(*args, **kwargs)
