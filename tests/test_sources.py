"""The pinned source as the supply placed it, and the source check: each document against its
receipt and the manifest, and each section a segment names against its document's headings
(design decisions 4, 5 and 7 of check-the-source-at-its-pin)."""

import json

import pytest
import sourced

import filmkit.repository as repository
import filmkit.sources as sources
import filmkit.supply as supply
from filmkit.sources import SourceError

# The stand-in source's documents: a README with an opening and a glossary.
DOCUMENTS = {
    "README.md": "# Guide\n\nOpening words.\n\n## Rebuilding the films\n\nText.\n",
    "docs/reference/glossary.md": "---\ntitle: Glossary\n---\n\n# Glossary\n\n## Work Lane ##\n",
}
PATHS = list(DOCUMENTS)


@pytest.fixture
def pinned(tmp_path, monkeypatch):
    """A film below a new root whose manifest pins a stand-in source."""
    root = tmp_path / "film"
    root.mkdir()
    monkeypatch.setattr(repository, "ROOT", root)
    source = sourced.served(tmp_path / "stand-in", DOCUMENTS)
    sourced.pin(root, source, PATHS)
    return root, source


def sections(*named: list[str]) -> dict[str, list[str]]:
    """The sections each segment names, by its id, one list a segment."""
    return {f"0{n}": names for n, names in enumerate(named, 1)}


# Every segment names a heading, the opening or a closed heading that stands.
STANDING = sections(["README:opening"], ["README:Rebuilding the films", "glossary:Work Lane"])


def refusal(named: dict[str, list[str]]) -> list[str]:
    """The source check's findings, one a line."""
    with pytest.raises(SourceError) as refused:
        sources.check(named)
    return str(refused.value).splitlines()


def test_no_source_supplied_is_one_finding_that_names_the_supply(pinned):
    _root, source = pinned
    assert refusal(STANDING) == [
        f"The source {source.repository} at {source.commit} is not supplied: run filmkit supply"
    ]
    assert sources.location() == f"{source.repository}/tree/{source.commit}"


def test_a_supplied_source_is_read_whole_and_named_as_the_reader_s_source(pinned):
    root, source = pinned
    supply.supply_source()
    # Three section names, each read once whatever the segments that name it.
    assert sources.check(STANDING) == {"commit": source.commit, "documents": 2, "sections": 3}
    assert sources.location() == str(root / sources.folder(source.commit))
    texts = sources.documents(sources.manifest())
    assert texts == DOCUMENTS


def test_a_document_altered_after_the_supply_is_named_with_the_supply(pinned):
    root, source = pinned
    supply.supply_source()
    readme = root / sources.folder(source.commit) / "README.md"
    readme.write_text(readme.read_text() + "more\n")
    assert refusal(STANDING) == [
        f"README.md was altered since the supply of {source.commit}: run filmkit supply"
    ]
    assert sources.documents(sources.manifest()) is None
    readme.unlink()
    assert refusal(STANDING) == [
        f"The source {source.repository} at {source.commit} is not supplied whole, README.md "
        "missing: run filmkit supply"
    ]


def test_a_digest_the_pinned_commit_does_not_hold_is_named_with_both(pinned):
    root, source = pinned
    stated = json.loads((root / sources.MANIFEST).read_text())
    held = stated["members"][1]["sha256"]
    stated["members"][1]["sha256"] = "0" * 64
    (root / sources.MANIFEST).write_text(json.dumps(stated))
    supply.supply_source()
    assert refusal(STANDING) == [
        f"docs/reference/glossary.md at {source.commit} holds the SHA-256 {held}, where the "
        f"manifest states {'0' * 64}: {sources.REPIN}"
    ]
    assert sources.REPIN == (
        "pin in the source manifest the commit and SHA-256 of the document the film explains"
    )


@pytest.mark.parametrize(
    ("named", "finding"),
    [
        (["README:Layout"], "README:Layout: README.md holds no such heading at {commit}"),
        (
            ["glossary:opening"],
            "glossary:opening: docs/reference/glossary.md holds no text "
            "before its first heading at {commit}",
        ),
        (["guide:Work Lane"], "guide:Work Lane: guide names no document of the source"),
        (["README"], "README: a section is named as <document>:<heading>"),
    ],
    ids=["heading", "opening", "document", "form"],
)
def test_a_section_that_does_not_stand_is_named_once_with_its_segment(pinned, named, finding):
    _root, source = pinned
    supply.supply_source()
    said = finding.format(commit=source.commit[:12])
    assert refusal(sections(["README:opening"], named)) == [f"02: {said}"]


def test_one_file_name_for_two_members_is_named_with_both(tmp_path, monkeypatch):
    root = tmp_path / "film"
    root.mkdir()
    monkeypatch.setattr(repository, "ROOT", root)
    two = {"README.md": "# Guide\n\nWords.\n", "docs/README.txt": "# Other\n\nWords.\n"}
    sourced.pin(root, sourced.served(tmp_path / "stand-in", two), list(two))
    supply.supply_source()
    found = refusal({"01": ["README:opening"]})
    assert found == ["01: README:opening: README names two documents: README.md, docs/README.txt"]


def test_headings_are_read_outside_front_matter_and_fenced_code_without_closing_marks():
    text = "---\ntitle: x\n# Not\n---\n\n# Title\n\nWords.\n\n```\n# Code\n```\n\n## *Last* ##\n"
    assert sources.headings(text) == (["Title", "Last"], True)
    # Text before the first heading, or after a lone title, is the opening; none after a second.
    assert sources.headings("Words.\n\n## One\n") == (["One"], True)
    assert sources.headings("# Title\n\n## One\n\nWords.\n") == (["Title", "One"], False)
    assert sources.headings("# Title\n\n# Two\n\nWords.\n") == (["Title", "Two"], False)
    # A fence line with an info string does not close the fence.
    fenced = "```js\n# Inside\n```js\n# Still Inside\n```\n# Out\n"
    assert sources.headings(fenced) == (["Out"], False)


def test_a_manifest_that_pins_no_document_is_refused(pinned):
    root, _source = pinned
    stated = json.loads((root / sources.MANIFEST).read_text())
    (root / sources.MANIFEST).write_text(json.dumps({**stated, "members": []}))
    with pytest.raises(SourceError, match="pins no canonical document"):
        sources.manifest()


@pytest.mark.parametrize(
    "written",
    [
        "{",
        "[]",
        json.dumps({"commit": "c", "members": [{"path": "README.md", "sha256": "0"}]}),
        json.dumps({"repository": "r", "commit": 1, "members": [{"path": "README.md"}]}),
        json.dumps({"repository": "r", "commit": "c", "members": [{"sha256": "0" * 64}]}),
        json.dumps({"repository": "r", "commit": "c", "members": ["README.md"]}),
    ],
)
def test_a_manifest_that_cannot_be_read_as_pins_is_refused_as_a_source_finding(pinned, written):
    root, _source = pinned
    (root / sources.MANIFEST).write_text(written)
    with pytest.raises(SourceError, match="Source manifest"):
        sources.manifest()
    with pytest.raises(supply.SupplyError, match="Source manifest"):
        supply.supply_source()
