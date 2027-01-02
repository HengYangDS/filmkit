"""The library holds the functions both films share in law: each module's exports are the table's,
and each module reads the film's values only through the library's palette module."""

import json
import subprocess

import pytest

from filmkit.picture import composition

LIBRARY = {
    "canvas.js": {
        "ctx",
        "layout",
        "sceneFade",
        "wordFade",
        "measuring",
        "setDrawing",
        "resolution",
    },
    "palette.js": {
        "FRAME",
        "FRAME_WIDTH",
        "FRAME_HEIGHT",
        "FRAME_AXIS",
        "FRAME_CY",
        "P",
        "LABEL",
        "TYPE",
        "FACES",
        "CAMERA",
        "HEAD_INK",
        "MEASURING_FONT",
    },
    "timeline.js": {"film", "word"},
    "scenes/registry.js": {"scenes"},
    "timing/easing.js": {"clamp", "mix", "ease", "ramp", "soon", "standard"},
    "timing/stages.js": {"STAGE_CUT", "stageCuts", "stageOut", "stageIn"},
    "timing/pauses.js": {
        "thoughtJoins",
        "pauseHold",
        "thoughtEnd",
        "voiceTime",
        "HOLD",
    },
    "drawing/colour.js": {"contrastOf", "blend"},
    "drawing/strokes.js": {
        "font",
        "labelSize",
        "measure",
        "text",
        "stroke",
        "fill",
        "line",
        "dashed",
        "box",
        "dot",
        "lengthOf",
        "along",
        "typeset",
    },
    "drawing/links.js": {"rounded", "along"},
    "drawing/flows.js": {
        "FLOW_PACE",
        "FLOW_EVERY",
        "FLOW_SOONEST",
        "FLOW_EDGE",
        "flowClock",
        "flowAlong",
    },
    "framing/camera.js": {"cameraOf", "push"},
    "framing/chapters.js": {
        "opensChapter",
        "opening",
        "chapterCard",
        "illustrative",
        "runningHead",
    },
    "framing/measuring.js": {"measuringContext"},
    "naming/lists.js": {"named", "listIn", "speaking"},
    "naming/names.js": {"NAME_GAP", "NOTE", "TERM_STACK", "hangOf"},
    "layout/frame.js": {"FRAME", "frameOf"},
    "layout/kinds.js": {"kinds", "defineKind", "LEADING", "linkEnds"},
    "layout/place.js": {
        "placers",
        "MARGIN_SLACK",
        "ALIGN",
        "ROOT_Y",
        "isGroup",
        "childrenOf",
        "sizesOf",
        "rootTop",
        "place",
    },
    "layout/kiwi.js": {"kiwiPlace"},
    "layout/declared.js": {"declareScene"},
}
PALETTE = "../palette.js"
# The npm package the placer runs on, imported whole by the layout module that places with it.
PACKAGES = ("@lume/kiwi",)


def scan(folder, modules):
    """Each module's exports and import specifiers, as esbuild parses them."""
    script = (
        'import { build } from "esbuild";\n'
        'import { relative, resolve } from "node:path";\n'
        f"const root = resolve({json.dumps(str(folder))});\n"
        f"const modules = {json.dumps(modules)};\n"
        "const r = await build({ entryPoints: modules.map((m) => root + '/' + m), outdir: '/out',"
        " bundle: false, format: 'esm', write: false, metafile: true, logLevel: 'silent' });\n"
        "const out = {};\n"
        "for (const o of Object.values(r.metafile.outputs))\n"
        "  out[relative(root, resolve(o.entryPoint))] ="
        " { exports: o.exports, imports: o.imports.map((i) => i.path) };\n"
        "console.log(JSON.stringify(out));\n"
    )
    done = subprocess.run(
        [composition.node(), "--input-type=module", "-e", script],
        cwd=composition.module().parents[3],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(done.stdout)


@pytest.fixture(scope="module")
def scanned():
    folder = composition.library_dir()
    files = (
        sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*.js"))
        if folder.is_dir()
        else []
    )
    return scan(folder, files) if files else {}


def test_the_library_holds_exactly_the_modules_of_the_table():
    folder = composition.library_dir()
    files = (
        sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*.js"))
        if folder.is_dir()
        else []
    )
    assert files == sorted(LIBRARY)


@pytest.mark.parametrize("name", sorted(LIBRARY))
def test_each_module_exports_exactly_the_functions_of_the_table(name, scanned):
    assert name in scanned, f"the library lacks {name}"
    assert set(scanned[name]["exports"]) == LIBRARY[name]


@pytest.mark.parametrize("name", sorted(LIBRARY))
def test_each_module_imports_the_film_only_as_its_palette(name, scanned):
    assert name in scanned, f"the library lacks {name}"
    folder = composition.library_dir().resolve()
    for spec in scanned[name]["imports"]:
        if spec == PALETTE or spec.startswith(PACKAGES):
            continue
        target = (folder / name).parent.joinpath(spec).resolve()
        assert spec.startswith(".") and target.is_relative_to(folder) and target.is_file(), (
            f"{name} imports {spec!r}, which is neither a library module nor {PALETTE}"
        )
