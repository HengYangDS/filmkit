"""The stage the engine writes gives the real-browser check its frame contract.

The geometry check takes a picture's size, seconds and rate from the stage's record and holds the
stage's page to it; the page states no rate. On 19 November 2026 the sample film's page had lost
its rate together with the browser renderer's attributes, and the check, which still read the
page, refused every stage: no test ran it on a stage the engine had made, so a rehearsal of a
build was the first to meet it.
"""

import json
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import filmkit.picture.rendering as picture_rendering
from filmkit.production import STAGE_RECORD, Edition
from filmkit.specification import FPS

# The contract's reader imports no browser, so it runs wherever the engine's Node tools run.
CONTRACT = Path(picture_rendering.__file__).with_name("stage-contract.mjs")
PROGRAM = (
    f"import {{ frameContract }} from {json.dumps(CONTRACT.as_uri())};"
    "try { console.log(JSON.stringify(await frameContract(process.argv[1]))); }"
    "catch (error) { console.error(error.message); process.exit(1); }"
)


def contract(stage: Path) -> subprocess.CompletedProcess:
    node = shutil.which("node")
    assert node, "the engine's Node tools need node on PATH"
    command = [node, "--input-type=module", "-e", PROGRAM, str(stage)]
    return subprocess.run(command, capture_output=True, text=True, check=False, timeout=60)


class DataAttributes(HTMLParser):
    """The `data-` attribute names of a page's start tags; a script's text holds no tag."""

    def __init__(self) -> None:
        super().__init__()
        self.names: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.names |= {name for name, _ in attrs if name.startswith("data-")}


def test_the_geometry_check_reads_its_frame_contract_from_the_engines_own_stage(film_root):
    edition = Edition("zh")
    film_root.staged(edition)
    stage = edition.picture_stage
    read = contract(stage)
    assert read.returncode == 0, read.stderr
    assert json.loads(read.stdout) == [3840, 2160, edition.runtime, FPS]
    page = DataAttributes()
    page.feed((stage / "index.html").read_text(encoding="utf-8"))
    assert sorted(page.names) == [
        "data-duration",
        "data-height",
        "data-width",
    ]
    # A stage restaged at another size and cut short before its record: the page and the record
    # disagree, and the refusal names what to run.
    record = json.loads((stage / STAGE_RECORD).read_text(encoding="utf-8"))
    (stage / STAGE_RECORD).write_text(json.dumps({**record, "width": 1920}), encoding="utf-8")
    apart = contract(stage)
    assert apart.returncode == 1
    page = stage / "index.html"
    assert f"page {page} states a width of 3840 where its record states 1920" in apart.stderr
    assert apart.stderr.rstrip().endswith("run stage-picture again")
