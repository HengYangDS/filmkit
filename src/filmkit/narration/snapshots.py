"""The pinned speech models: each snapshot's hub repository, revision, files and weights, and the
voice's tokenizer files.

The supply task places each snapshot in its folder below the repository root through
huggingface_hub, which records every downloaded file's hub revision and hash beside it. A
snapshot whose weights or recorded revision differ from its pins is refused before a model
loads from it. Whether each weights file and its record stand at the pins is found without
hashing the weights (`placed`), so that a narration's checks before its first effect read it;
the weights are hashed where the model loads (`verify`). The voice also pins the SHA-256 of
the three files its tokenizer loads from, which the readings check reads before any model loads
(`filmkit.narration.voice_tokens`) and the supply's part `tokenizer` places alone
(`filmkit.supply`); the pins are the one fact of their bytes, and the hub's record of their
revision is not read.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import filmkit.repository as repository

if TYPE_CHECKING:
    from pathlib import Path

# Where a download into a folder records each file's hub revision and hash, below that folder.
DOWNLOAD_RECORDS = ".cache/huggingface/download"


class SnapshotError(ValueError):
    """A model folder is not its pinned snapshot."""


@dataclass(frozen=True)
class Snapshot:
    """A model at one hub revision: the files to fetch, its folder, each weights' SHA-256 and, for
    the voice, each tokenizer file's."""

    name: str
    repo: str
    revision: str
    files: tuple[str, ...]
    folder: str
    weights: dict[str, str]
    tokenizer: dict[str, str] = field(default_factory=dict)

    def tokenizer_differs(self, folder: Path | None = None) -> str | None:
        """The first tokenizer file, in the pins' order, that the folder lacks or that holds other
        bytes than its pin, said with its place below the film's root; None where each holds its
        pin. The folder is the snapshot's own unless another is named."""
        place = folder or self.folder
        for name, digest in self.tokenizer.items():
            path = repository.ROOT / place / name
            if not path.is_file():
                return f"{place}/{name} is missing"
            if repository.sha(path) != digest:
                return f"{place}/{name} differs from its pinned SHA-256"
        return None

    def placed(self, folder: Path | None = None) -> list[str]:
        """A line for each weights file that the folder lacks and for each hub record beside one
        that is missing or names another revision or SHA-256 than the pins, read without hashing
        the weights; none where the snapshot stands placed at its revision. The folder is the
        snapshot's own unless another is named."""
        place = repository.ROOT / (folder or self.folder)
        found = []
        for name, digest in self.weights.items():
            record = place / DOWNLOAD_RECORDS / f"{name}.metadata"
            if not (place / name).is_file():
                found.append(f"The {self.name} weights are not placed: {name}")
            elif not record.is_file():
                found.append(f"The {self.name} snapshot does not record its hub revision")
            elif record.read_text().splitlines()[:2] != [self.revision, digest]:
                found.append(f"The {self.name} snapshot is not hub revision {self.revision}")
        return found

    def verify(self, folder: Path | None = None) -> None:
        """Refuse a folder whose snapshot is not placed at its revision, with the first line of
        `placed`, or whose weights differ from the pinned SHA-256.

        The folder is the snapshot's own unless another is named.
        """
        missing = self.placed(folder)
        if missing:
            raise SnapshotError(missing[0])
        place = repository.ROOT / (folder or self.folder)
        for name, digest in self.weights.items():
            if repository.sha(place / name) != digest:
                msg = f"The {self.name} weights differ from the pinned SHA-256: {name}"
                raise SnapshotError(msg)


VOICE = Snapshot(
    "voice",
    "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16",
    "a6eb4f68e4b056f1215157bb696209bc82a6db48",
    ("*.json", "*.txt", "*.safetensors", "README.md"),
    "build/runtime/tool-cache/narration-voice",
    {
        "model.safetensors": "81fb76175ff74e69be25fef2cc3e54f016df3034f1514c8e1c89da06a3510cff",
        "speech_tokenizer/model.safetensors": (
            "836b7b357f5ea43e889936a3709af68dfe3751881acefe4ecf0dbd30ba571258"
        ),
    },
    tokenizer={
        "vocab.json": "ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910",
        "merges.txt": "599bab54075088774b1733fde865d5bd747cbcc7a547c5bc12610e874e26f5e3",
        "tokenizer_config.json": "dc3c31c3bdaedd5016382bb3cbe07323026775ad51f5a4fb564505992ae4a670",
    },
)
RECOGNIZER = Snapshot(
    "recognizer",
    "mlx-community/Qwen3-ASR-0.6B-bf16",
    "eae2b51f96265328f1e7beced788adb0e4536f92",
    ("*.json", "*.txt", "*.safetensors", "*.model", "*.tiktoken", "README.md"),
    "build/runtime/tool-cache/narration-recognizer",
    {"model.safetensors": "a6e635fd9c8dfd5cdd7465db9bd8c947ab30737b90b83b6b09c304e836bb8a7f"},
)
ALIGNER = Snapshot(
    "aligner",
    "mlx-community/Qwen3-ForcedAligner-0.6B-bf16",
    "53c8c0e46733eec430e4b53dd6471d0e5dee45f8",
    ("*",),
    "build/runtime/tool-cache/narration-aligner",
    {"model.safetensors": "9d0728e17e28ee122c366bfaa9748ccbbb8fc3df4c0ce09dd8a5eac8202989e8"},
)
