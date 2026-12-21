"""`filmkit adopt`: a film's engine pins written to a release from the release's record at its tag
(`filmkit.adopt`), read from the repository the film's `pyproject.toml` names, and the refusals
that write nothing."""

import json
from pathlib import Path

import pytest
from sourced import git

import filmkit.adopt as adopt
import filmkit.released as released
import filmkit.repository as repository
from filmkit.graph import cli

# The record at the release adopted, and one package per table the film writes.
RECORD = {
    "npm": {
        "@napi-rs/canvas": {"version": "1.2.1", "integrity": "sha512-canvas"},
        "@puppeteer/browsers": {"version": "3.3.1", "integrity": "sha512-browsers"},
        "puppeteer-core": {"version": "26.0.0", "integrity": "sha512-core"},
    },
    "python": {"fonttools": "4.60.0", "mlx": "0.32.5", "mlx-audio": "0.6.8"},
    "vale": "3.31.0",
}
TAG = "v0.48.0"


def commit(folder: Path, record: object, tag: str) -> None:
    """Write the record at the engine repository's path and commit and tag it."""
    path = folder / released.SOURCE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record), encoding="utf-8")
    git(folder, "add", ".")
    git(folder, "-c", "user.name=t", "-c", "user.email=t@example.test", "commit", "-qm", tag)
    git(folder, "tag", tag)


@pytest.fixture
def engine(tmp_path):
    """The engine's repository, holding the record at the release adopted."""
    folder = tmp_path / "engine"
    folder.mkdir()
    git(folder, "init", "-q")
    commit(folder, RECORD, TAG)
    return folder


@pytest.fixture
def film(tmp_path, engine):
    """A film pinned at v0.45.0, its manifest and documents behind the release adopted."""
    root = tmp_path / "film"
    root.mkdir()
    (root / "pyproject.toml").write_text(
        '[project]\nname = "film"\ndependencies = ["filmkit"]\n\n'
        f'[tool.uv.sources]\nfilmkit = {{ git = "{engine.as_uri()}", tag = "v0.45.0" }}\n'
    )
    (root / "package.json").write_text(
        json.dumps(
            {
                "name": "film",
                "devDependencies": {
                    "@napi-rs/canvas": "1.2.0",
                    "@puppeteer/browsers": "3.3.0",
                    "esbuild": "0.28.2",
                    "prettier": "3.10.2",
                    "puppeteer-core": "25.19.0",
                },
            },
            indent=2,
        )
        + "\n"
    )
    (root / "uv.lock").write_text("lock sentinel\n")
    (root / "package-lock.json").write_text('{"lockfileVersion": 3}\n')
    (root / "NOTICE").write_text(
        "- filmkit 0.44.1, the film engine;\n"
        "- puppeteer-core 25.19.0 and @puppeteer/browsers 3.3.0, from npm;\n"
        "- esbuild 0.28.2, from npm;\n"
        "- Prettier 3.10.1, from npm;\n"
        "- mlx-audio 0.6.8 and MLX 0.32.5, under the MIT License.\n"
    )
    (root / "README.md").write_text("The build uses `fonttools` 4.50.0 for its fonts.\n")
    return root


def snapshot(root: Path) -> dict[str, bytes]:
    """Every file of a film's root as it stands."""
    return {path.name: path.read_bytes() for path in root.iterdir() if path.is_file()}


def manifest(root: Path) -> dict:
    return json.loads((root / "package.json").read_text())


def test_adopting_a_release_writes_the_tag_the_npm_packages_and_documents(film, engine):
    report = adopt.adopt(film, TAG)
    assert report["tag"] == TAG and report["repository"] == engine.as_uri()
    assert report["dry_run"] is False
    pyproject = (film / "pyproject.toml").read_text()
    assert 'tag = "v0.48.0"' in pyproject and "v0.45.0" not in pyproject
    declared = manifest(film)["devDependencies"]
    assert declared == {
        "@napi-rs/canvas": "1.2.1",
        "@puppeteer/browsers": "3.3.1",
        "esbuild": "0.28.2",
        "prettier": "3.10.2",
        "puppeteer-core": "26.0.0",
    }
    assert (film / "NOTICE").read_text() == (
        "- filmkit 0.48.0, the film engine;\n"
        "- puppeteer-core 26.0.0 and @puppeteer/browsers 3.3.1, from npm;\n"
        "- esbuild 0.28.2, from npm;\n"
        "- Prettier 3.10.2, from npm;\n"
        "- mlx-audio 0.6.8 and MLX 0.32.5, under the MIT License.\n"
    )
    assert (film / "README.md").read_text() == (
        "The build uses `fonttools` 4.60.0 for its fonts.\n"
    )
    assert (film / "uv.lock").read_text() == "lock sentinel\n"
    assert (film / "package-lock.json").read_text() == '{"lockfileVersion": 3}\n'
    assert {"file": "pyproject.toml", "package": "filmkit", "from": "v0.45.0", "to": TAG} in (
        report["changes"]
    )
    assert {
        "file": "package.json",
        "package": "puppeteer-core",
        "from": "25.19.0",
        "to": "26.0.0",
    } in report["changes"]
    assert {
        "file": "NOTICE",
        "line": 1,
        "package": "filmkit",
        "from": "0.44.1",
        "to": "0.48.0",
    } in report["changes"]
    assert {
        "file": "NOTICE",
        "line": 4,
        "package": "prettier",
        "from": "3.10.1",
        "to": "3.10.2",
    } in report["changes"]
    assert {
        "file": "README.md",
        "line": 1,
        "package": "fonttools",
        "from": "4.50.0",
        "to": "4.60.0",
    } in report["changes"]


def test_a_film_already_at_the_release_reports_no_change(film, engine):
    adopt.adopt(film, TAG)
    unchanged = snapshot(film)
    report = adopt.adopt(film, TAG)
    assert report["changes"] == []
    assert snapshot(film) == unchanged


def test_a_package_the_film_does_not_declare_is_added_to_dev_dependencies(film, engine):
    stated = manifest(film)
    del stated["devDependencies"]["@napi-rs/canvas"]
    (film / "package.json").write_text(json.dumps(stated, indent=2) + "\n")
    report = adopt.adopt(film, TAG)
    assert manifest(film)["devDependencies"]["@napi-rs/canvas"] == "1.2.1"
    assert {
        "file": "package.json",
        "package": "@napi-rs/canvas",
        "from": None,
        "to": "1.2.1",
    } in report["changes"]


def test_a_package_the_film_declares_runs_is_set_there(film, engine):
    stated = manifest(film)
    stated["dependencies"] = {"puppeteer-core": "25.19.0"}
    del stated["devDependencies"]["puppeteer-core"]
    (film / "package.json").write_text(json.dumps(stated, indent=2) + "\n")
    adopt.adopt(film, TAG)
    edited = manifest(film)
    assert edited["dependencies"]["puppeteer-core"] == "26.0.0"
    assert "puppeteer-core" not in edited["devDependencies"]


def test_a_dry_run_reports_the_changes_and_writes_nothing(film, engine):
    before = snapshot(film)
    report = adopt.adopt(film, TAG, dry_run=True)
    assert report["dry_run"] is True
    assert any(change["file"] == "pyproject.toml" for change in report["changes"])
    assert snapshot(film) == before


def test_the_manifest_is_written_as_npm_writes_it(film, engine):
    stated = manifest(film)
    (film / "package.json").write_text(json.dumps(stated, indent=4) + "\n")
    adopt.adopt(film, TAG)
    text = (film / "package.json").read_text()
    assert text == json.dumps(json.loads(text), indent=2) + "\n"


def test_a_tag_the_engine_repository_does_not_hold_is_refused_in_one_line(film, engine):
    before = snapshot(film)
    with pytest.raises(adopt.AdoptError) as refusal:
        adopt.adopt(film, "v9.9.9")
    line = str(refusal.value)
    assert "\n" not in line and "v9.9.9" in line and engine.as_uri() in line
    assert snapshot(film) == before


def test_a_tag_of_another_form_is_refused(film, engine):
    before = snapshot(film)
    with pytest.raises(adopt.AdoptError, match="vX.Y.Z"):
        adopt.adopt(film, "0.48.0")
    assert snapshot(film) == before


def test_a_pin_by_a_branch_is_refused(film, engine):
    text = (film / "pyproject.toml").read_text()
    (film / "pyproject.toml").write_text(
        text.replace('tag = "v0.45.0" }', 'branch = "dev" }'.replace(" }}", " }"))
    )
    before = snapshot(film)
    with pytest.raises(adopt.AdoptError, match=r"\{ git, tag \}"):
        adopt.adopt(film, TAG)
    assert snapshot(film) == before


def test_a_pin_written_across_lines_is_refused(film, engine):
    text = (film / "pyproject.toml").read_text()
    (film / "pyproject.toml").write_text(
        text.replace(
            f'filmkit = {{ git = "{engine.as_uri()}", tag = "v0.45.0" }}',
            f'filmkit = {{ git = "{engine.as_uri()}",\n  tag = "v0.45.0" }}',
        )
    )
    before = snapshot(film)
    with pytest.raises(adopt.AdoptError) as refusal:
        adopt.adopt(film, TAG)
    assert "\n" not in str(refusal.value)
    assert snapshot(film) == before


def test_a_pin_whose_fields_stand_in_another_order_is_still_written(film, engine):
    text = (film / "pyproject.toml").read_text()
    (film / "pyproject.toml").write_text(
        text.replace(
            f'{{ git = "{engine.as_uri()}", tag = "v0.45.0" }}',
            f'{{ tag = "v0.45.0", git = "{engine.as_uri()}" }}',
        )
    )
    adopt.adopt(film, TAG)
    assert 'tag = "v0.48.0"' in (film / "pyproject.toml").read_text()


def test_a_record_that_states_no_versions_is_refused(film, engine):
    commit(engine, {"npm": {}, "python": {}, "vale": "3.31.0"}, "v0.47.0")
    before = snapshot(film)
    with pytest.raises(adopt.AdoptError) as refusal:
        adopt.adopt(film, "v0.47.0")
    line = str(refusal.value)
    assert released.SOURCE in line and "v0.47.0" in line and "\n" not in line
    assert snapshot(film) == before


def test_a_film_without_package_json_is_refused(film, engine):
    (film / "package.json").unlink()
    before = snapshot(film)
    with pytest.raises(adopt.AdoptError, match="package.json"):
        adopt.adopt(film, TAG)
    assert snapshot(film) == before


def test_a_document_absent_is_not_written(film, engine):
    (film / "NOTICE").unlink()
    (film / "README.md").unlink()
    report = adopt.adopt(film, TAG)
    assert not (film / "NOTICE").exists() and not (film / "README.md").exists()
    assert all(change["file"] in ("pyproject.toml", "package.json") for change in report["changes"])


def test_the_verb_prints_the_report_and_refuses_in_one_line(film, engine, monkeypatch, capsys):
    monkeypatch.setattr(repository, "ROOT", film)
    cli.main(["adopt", TAG, "--dry-run", "--json"])
    report = json.loads(capsys.readouterr().out)
    assert report["tag"] == TAG and report["dry_run"] is True
    with pytest.raises(SystemExit) as refusal:
        cli.main(["adopt", "v9.9.9", "--json"])
    assert refusal.value.code == 1
    said = capsys.readouterr()
    assert said.err.splitlines()[0] == "filmkit adopt: refused"
    assert json.loads(said.out)["problem"]["title"].startswith("filmkit adopt: ")
