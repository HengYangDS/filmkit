"""The date every packed film carries: its edition's declared release date, not the run's clock."""

import json
import subprocess
from pathlib import Path

import pytest

import filmkit.delivery.packaging as delivery_packaging
import filmkit.production as production
import filmkit.repository as repository
from filmkit.delivery.packaging import PackagingError
from test_packaging import packaging_root, packaging_tree  # noqa: F401  (pytest fixtures)


@pytest.mark.parametrize(
    ("declared", "message"),
    [
        (None, r"content/zh/film-script\.json declares no release\.date"),
        ("2026-13-01", r"declares release\.date '2026-13-01', which is not a date"),
    ],
    ids=["missing", "malformed"],
)
def test_a_release_without_its_date_refuses_to_package(packaging_root, declared, message):
    # A film's creation date is its declared release date, so a script that states none is
    # refused before any encode begins, naming the script and the key.
    _, edition, calls = packaging_root
    script = repository.read(edition.script)
    release = {key: value for key, value in script["release"].items() if key != "date"}
    if declared is not None:
        release["date"] = declared
    repository.write(edition.script, {**script, "release": release})
    with pytest.raises(PackagingError, match=message):
        delivery_packaging.package_film(edition)
    assert calls == []
    assert not edition.film_package.exists()


def test_packaging_ignores_the_clock(packaging_root, monkeypatch):
    # The same content packaged by two runs, the second later than the first, gives the same
    # commands and the same bytes: every member stands under the declared release date.
    root, edition, calls = packaging_root

    def stamping(command, timeout=120):
        calls.append((command, timeout))
        Path(command[-1]).write_text("\n".join(command), encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, b"", b"")

    monkeypatch.setattr(delivery_packaging, "run", stamping)
    script = repository.read(edition.script)
    delivery_packaging.package_film(edition)
    first = json.loads(edition.film_package.read_text())["editions"]
    first_calls = [command for command, _ in calls]
    calls.clear()
    root.rename(root.with_name(f"{root.name}-first-run"))
    packaging_tree(root, monkeypatch, script)
    delivery_packaging.package_film(production.Edition("zh"))
    assert [command for command, _ in calls] == first_calls
    again = json.loads(production.Edition("zh").film_package.read_text())["editions"]
    assert [member["sha256"] for member in again] == [member["sha256"] for member in first]
