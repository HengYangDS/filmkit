"""The pinned speech models placed below a film's root as `filmkit supply models` leaves them for
the narration's checks before a model loads: each snapshot's weights files, of a few bytes, and
beside each the hub's record of its revision and pinned SHA-256 (`filmkit.narration.snapshots`).
The weights' bytes are not the pins', so a loader that hashes them refuses them; every test that
loads a model stands in for its loader."""

from pathlib import Path

from filmkit.narration.snapshots import ALIGNER, DOWNLOAD_RECORDS, RECOGNIZER, VOICE


def place(root: Path) -> None:
    """Place each pinned snapshot's weights and their hub records below a film's root."""
    for snapshot in (VOICE, RECOGNIZER, ALIGNER):
        folder = root / snapshot.folder
        for name, digest in snapshot.weights.items():
            record = folder / DOWNLOAD_RECORDS / f"{name}.metadata"
            for path in (folder / name, record):
                path.parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_bytes(b"weights")
            record.write_text(f"{snapshot.revision}\n{digest}\n")
