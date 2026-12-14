"""The parts of the declaration each node binds, and the reach of an edit of one (design
decision 3 of hold-the-film-skeleton-once): the skeleton's order and sections, and of the
editions' table the part marked with each table a node binds. Each edit below is an owner's,
made on a copy of the sample as the light suite built it, and the nodes it reaches are read
off the digests a whole build's records state."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import declaring
import pytest

import filmkit.graph.chain as engine_chain
import filmkit.repository as repository
from filmkit.graph import bindings, chain, nodes, opens, records
from filmkit.production import Edition

# Decision 3's table, node by node (hold-the-film-skeleton-once): of the editions' table, the
# part marked with each table a node binds, its own edition's or every edition's for a film-wide
# node; and of the skeleton, its order wherever a node binds a script (`bindings.scripted`) and
# its sections for the package.
MARKED = {
    "narrate": ("narration", "captions", "sound"),
    "select": ("narration",),
    "assemble": ("narration", "captions"),
    "check-sound": ("sound", "captions"),
    "stage-picture": ("picture",),
    "stage-picture-uncaptioned": ("picture",),
    "render-draft": ("picture",),
    "check-picture": ("picture",),
    "render-picture": ("picture",),
    "render-picture-uncaptioned": ("picture",),
    "validate-picture": ("picture",),
    "validate-picture-uncaptioned": ("picture",),
    "qualify-renderer": ("picture",),
    "compare-pictures": ("picture",),
    "geometry-check": ("picture",),
    # The package reads the pictures' comparison, which binds the picture table among its inputs.
    "package-film": ("player", "picture"),
}
ORDERED = {
    "narrate",
    "select",
    "assemble",
    "stage-picture",
    "stage-picture-uncaptioned",
    "render-draft",
    "check-picture",
    "render-picture",
    "render-picture-uncaptioned",
    "validate-picture",
    "validate-picture-uncaptioned",
    "qualify-renderer",
    "compare-pictures",
    "package-film",
}
# The files below a film's root whose parts and tables a node's inputs state.
STATED = ("content/film.toml", "film-script.json")


def test_each_node_binds_the_skeleton_and_its_edition_s_parts_as_decision_three_states():
    table = engine_chain.table()
    assert set(MARKED) | ORDERED <= {nodes.split(key)[0] for key in table.edges}
    for key in table.edges:
        name, code = nodes.split(key)
        node, edition = table.node(key)
        found = {
            place.name
            for place in node.inputs(edition).values()
            if isinstance(place, records.Part)
            and place.name not in bindings.LOADED
            and place.name.partition(".")[0] in ("chapters", "editions")
        }
        wanted = {"chapters.order"} if name in ORDERED else set()
        wanted |= {"chapters.sections"} if name == "package-film" else set()
        wanted |= {
            records.edition_part(each, marked)
            for marked in MARKED.get(name, ())
            for each in ([code] if code else table.codes)
        }
        assert found == wanted, key


def states(table) -> dict[str, dict[str, str]]:
    """Each node's bound input of the declaration or a script, by its name, as its digest stands
    now: what the record of a whole build states of the node, which the plan judges it by."""
    found = {}
    for key in table.edges:
        node, edition = table.node(key)
        found[key] = {
            name: records.stated(place).sha256
            for name, place in node.inputs(edition).items()
            if records.file_of(place).as_posix().endswith(STATED)
        }
    return found


def changed(table, edit) -> set[str]:
    """The keys whose bound input of the declaration or a script `edit` changes: after a whole
    build, whose record states those inputs as they stood, each of these and no other node is
    stale by the edit."""
    before = states(table)
    edit()
    after = states(table)
    return {key for key in table.edges if after[key] != before[key]}


@pytest.fixture
def sampled(built, tmp_path, monkeypatch):
    """A copy of the sample as the light suite built it, made anew for a test that edits its
    declaration or a script."""
    source, _ = built
    root = (tmp_path / "film").resolve()
    shutil.copytree(source, root, symlinks=True)
    monkeypatch.setattr(repository, "ROOT", root)
    return root


# The source check binds the declaration whole, as a file, so an edit of any table or script
# leaves it stale; each test below names the nodes that bind parts beside it, which the edit
# reaches and no other (design decision 3 of hold-the-film-skeleton-once).


def test_a_segment_s_title_and_an_anchor_mark_edited_leave_the_narration_fresh(sampled):
    table = engine_chain.table()

    def edit() -> None:
        path = sampled / Edition("zh").script
        script = repository.read(path)
        segment = script["segments"]["01"]
        segment["title"] = "三类源文件及其定义"
        anchored = segment["anchored_groups"][0]
        segment["anchored_groups"][0] = anchored.replace(
            "{film}影片{/film}怎样", "{film}影片怎{/film}样"
        )
        repository.write(path, script)

    touched = changed(table, edit)
    assert {"assemble:zh", "stage-picture:zh"} <= touched
    # The narration reads the script's spoken part and the skeleton's order, no title and no
    # anchor: the edit leaves it fresh, and the selection, which reads the same part.
    assert {"narrate:zh", "select:zh"} & touched == set()


def test_a_concept_edited_makes_the_source_check_stale_and_no_other_node(sampled):
    table = engine_chain.table()

    def edit():
        return declaring.rewrite(sampled, 'concepts = ["rebuild"]', 'concepts = ["offline"]')

    assert changed(table, edit) == {"check"}


def test_every_reader_of_a_script_is_stale_after_the_segments_order_edited(sampled):
    table = engine_chain.table()
    second = '[[chapters.segments]]\nid = "02"\nsource_sections = ["README:Rebuilding the films"]'
    third = (
        '[[chapters.segments]]\nid = "03"\n'
        'source_sections = ["README:Rebuilding the films"]\nconcepts = ["offline"]'
    )
    ordered = {key for key in table.edges if nodes.split(key)[0] in ORDERED}
    assert changed(
        table, lambda: declaring.rewrite(sampled, f"{second}\n\n{third}", f"{third}\n\n{second}")
    ) == {"check", *ordered}


def test_a_segment_s_source_sections_edited_make_each_package_stale_and_no_render(sampled):
    table = engine_chain.table()

    def edit():
        return declaring.rewrite(
            sampled,
            'source_sections = ["README:Rebuilding the films"]',
            'source_sections = ["README:Layout"]',
        )

    assert changed(table, edit) == {"check", "package-film:zh", "package-film:en"}


def test_an_edition_s_summary_edited_makes_its_package_stale_among_the_part_holders(sampled):
    table = engine_chain.table()

    def edit():
        return declaring.rewrite(
            sampled, 'summary = "A one-minute film', 'summary = "A minute that'
        )

    assert changed(table, edit) == {"check", "package-film:en"}


def test_an_edition_s_speaking_rate_line_edited_makes_its_narration_selection_and_assembly_stale(
    sampled,
):
    table = engine_chain.table()

    def edit():
        return declaring.rewrite(
            sampled, "[editions.en]\n", "[editions.en]\nspeaking_rate_limit = 7.6\n"
        )

    assert changed(table, edit) == {"check", "narrate:en", "select:en", "assemble:en"}


def test_an_edition_s_caption_terms_edited_make_its_narration_assembly_and_sound_gate_stale(
    sampled,
):
    table = engine_chain.table()

    def edit():
        return declaring.rewrite(sampled, '"build folder"', '"build step"')

    assert changed(table, edit) == {"check", "narrate:en", "assemble:en", "check-sound:en"}


def test_an_edition_s_clarity_floor_edited_makes_its_narration_and_sound_gate_stale(sampled):
    table = engine_chain.table()

    def edit():
        return declaring.rewrite(sampled, "clarity_minimum_db = 18.0", "clarity_minimum_db = 17.5")

    assert changed(table, edit) == {"check", "narrate:zh", "check-sound:zh"}


def test_a_review_dimension_s_words_edited_leave_every_sound_gate_fresh(sampled):
    # The sound gate reads its lines from `[sound]` and its edition's floor, and no dimension of
    # the review (design decision 4 of hold-the-film-skeleton-once): an edit of one leaves every
    # check-sound fresh, and the source check alone stale.
    table = engine_chain.table()

    def edit():
        return declaring.rewrite(
            sampled,
            "the stages appear in the order they run.",
            "the stages run in the order stated.",
        )

    assert changed(table, edit) == {"check"}


def test_the_selection_s_run_reads_the_skeleton_through_the_part_it_declares(built, monkeypatch):
    root, log = built
    monkeypatch.setattr(repository, "ROOT", root)
    node, edition = chain.table().node("select:zh")
    bound = {
        place.name for place in node.inputs(edition).values() if isinstance(place, records.Part)
    }
    assert "chapters.order" in bound and "chapters" not in bound
    report = opens.check(log)
    # No unread table: the run reads the skeleton through the part, and the one part reported is
    # its over-binding of the editions' narration (decision 3), not the skeleton's.
    assert report.unread.get("select:zh", []) == ["editions.zh.narration"]
    assert not [finding for finding in report.findings if finding.startswith("select:zh")]


# A child that narrates the Chinese edition from the stand-in voice, as the light suite's
# narration runs the node, with what its run opens recorded.
NARRATING = (
    "import sys\n"
    "sys.path[:0] = sys.argv[1:]\n"
    "import sample_sound\n"
    "from filmkit.graph import runs\n"
    "with runs.run('zh', 'narrate'):\n"
    "    sample_sound.narrate('zh')\n"
)


def narrated_child(root, log):
    """Run a stand-in narration of the Chinese edition in a child of its own, as a node's run."""
    here = Path(__file__).parent
    environment = {
        **os.environ,
        repository.ROOT_VARIABLE: str(root),
        opens.NODE: "narrate:zh",
        opens.VARIABLE: str(log),
    }
    subprocess.run(
        [sys.executable, "-I", "-B", "-c", NARRATING, str(here), str(here.parent)],
        env=environment,
        cwd=root,
        check=True,
        timeout=85,
    )


def test_the_narration_declares_the_sound_gate_s_table_and_its_run_reads_none_of_it(
    built, tmp_path, monkeypatch
):
    # The narration binds the sound gate's table, whose lines the judgment around the run reads
    # (design decision 3 of hold-the-film-skeleton-once), and its run reads no part of the
    # declaration but the ones it narrates from: the check reports the table, as expected.
    source, _ = built
    root = (tmp_path / "film").resolve()
    shutil.copytree(source, root, symlinks=True)
    monkeypatch.setattr(repository, "ROOT", root)
    log = tmp_path / "opens.jsonl"
    narrated_child(root, log)
    report = opens.check(log)
    # The stand-in narration reads no part of the sound gate's table, and no part of its
    # edition's either, which the judgment around a run reads: the check reports the table beside
    # them.
    assert report.unread["narrate:zh"] == [
        "editions.zh.captions",
        "editions.zh.narration",
        "editions.zh.sound",
        "sound",
    ]
