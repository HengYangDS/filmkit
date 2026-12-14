"""The sample film's declaration copied below a new root, which a test may rewrite: the fixture
`declared` (`conftest.py`) for the tests of the declaration; and the subsets that the loaded
declaration names, which a test may set."""

import shutil
from pathlib import Path

import filmkit.declared_sources as declared_sources
import filmkit.film as film
import filmkit.film_picture as film_picture
import filmkit.repository as repository


def copied(root: Path) -> Path:
    """Copy the sample film's declaration and every file it names below `root`; the root."""
    for _field, path in declared_sources.named_files(film.FILM):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repository.ROOT / path, target)
    shutil.copy2(repository.ROOT / film.DECLARATION, root / film.DECLARATION)
    return root


def declare_subsets(monkeypatch, *subsets: film_picture.Subset) -> None:
    """Let the loaded film declare these subsets (`[[picture.subsets]]`), and none where none is
    given."""
    picture = film.FILM.picture.model_copy(update={"subsets": subsets})
    monkeypatch.setattr(film, "FILM", film.FILM.model_copy(update={"picture": picture}))


def edition_values(declared: film.Film, key: str, by_code: dict | None) -> film.Film:
    """The loaded film `declared` with a key of its editions' tables set to the value `by_code`
    gives each edition by its code, and unset in every edition it names not or where it is
    None."""
    editions = {
        code: edition.model_copy(update={key: (by_code or {}).get(code)})
        for code, edition in declared.editions.items()
    }
    return declared.model_copy(update={"editions": editions})


def rewrite(root: Path, old: str, new: str) -> None:
    """Replace the first `old` in the declaration below `root` with `new`; it must hold `old`."""
    path = root / film.DECLARATION
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new, 1))
