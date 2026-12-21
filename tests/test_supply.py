"""The supply task: the parts a run names, or every part where it names none, the pinned source
it fetches, the browser build and model snapshots it installs and checks, and the whole fonts of
the declared subsets it places."""

import contextlib
import dataclasses
import http.server
import json
import os
import socket
import subprocess
import threading
from collections.abc import Iterator
from pathlib import Path

import pronounced
import pytest
import sourced
from declaring import declare_subsets

import filmkit.child_processes as child_processes
import filmkit.declared as declared
import filmkit.film as film
import filmkit.film_picture as film_picture
import filmkit.narration.cmudict as cmudict
import filmkit.picture.browser as picture_browser
import filmkit.repository as repository
import filmkit.sources as sources
import filmkit.supply as supply
from filmkit.graph import cli
from filmkit.narration.snapshots import DOWNLOAD_RECORDS, Snapshot

# The stand-in source's documents, and the members its manifest pins: the third is no member.
DOCUMENTS = {
    "README.md": "# Readme\n\nWords.\n",
    "docs/guide.md": "# Guide\n\nOpening words.\n\n## Rebuilding\n\nText.\n",
    "docs/other.md": "other\n",
}
MEMBERS = ["README.md", "docs/guide.md"]
# The download the supply makes, before a test stands another in its place.
FETCH = supply.fetch


def refused(capsys, *argv):
    """Run a supply verb that refuses, with `--json`: its exit status and the problem it states
    in its refusal document, its frame written to standard error."""
    with pytest.raises(SystemExit) as stopped:
        cli.main([*argv, "--json"])
    said = capsys.readouterr()
    assert said.err.splitlines()[0] == "filmkit supply: refused"
    document = json.loads(said.out)
    assert (document["schema_version"], document["ok"]) == (1, False)
    return stopped.value.code, document["problem"]


# The stand-in whole font: the sample's tracked regular subset, taken as a whole font (design
# decision 8 of cut-a-films-font-subsets), and the subset a copy declares with it.
FONT = film.FILM.picture.fonts[0]
WHOLE = (repository.ROOT / FONT).read_bytes()


@pytest.fixture
def stand_in(tmp_path) -> sourced.Source:
    """A stand-in source served over file://, which the film below `tmp_path` pins."""
    source = sourced.served(tmp_path / "stand-in", DOCUMENTS)
    sourced.pin(tmp_path, source, MEMBERS)
    return source


@pytest.fixture
def root(tmp_path, monkeypatch, stand_in):
    """A repository root whose source is a stand-in, and whose browser installer, voice's
    tokenizer and model downloads are stand-ins."""
    del stand_in
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    (tmp_path / "node_modules").mkdir()
    monkeypatch.delenv("FILM_CHROMIUM_PATH", raising=False)
    calls = []
    browser = b"browser build"
    tokenizer = {
        name: name.encode() for name in ("vocab.json", "merges.txt", "tokenizer_config.json")
    }

    def install(command, **_options):
        calls.append(("install", command))
        path = picture_browser.supplied_browser()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(browser)

    def download(repo, *, revision, allow_patterns, local_dir):
        calls.append(("download", repo, revision, allow_patterns, local_dir))
        if allow_patterns == list(tokenizer):
            local_dir.mkdir(parents=True, exist_ok=True)
            for name in allow_patterns:
                (local_dir / name).write_bytes(tokenizer[name])
            return
        (local_dir / DOWNLOAD_RECORDS).mkdir(parents=True, exist_ok=True)
        (local_dir / "model.safetensors").write_bytes(repo.encode())
        digest = repository.content_sha(repo.encode())
        (local_dir / DOWNLOAD_RECORDS / "model.safetensors.metadata").write_text(
            f"{revision}\n{digest}\n"
        )

    monkeypatch.setattr(repository, "run", install)
    monkeypatch.setattr(supply, "snapshot_download", download)
    monkeypatch.setattr(picture_browser, "BROWSER_SHA256", repository.content_sha(browser))
    snapshots = tuple(
        Snapshot(
            name,
            f"org/{name}",
            "c" * 40,
            ("*.safetensors",),
            f"build/runtime/tool-cache/narration-{name}",
            {"model.safetensors": repository.content_sha(f"org/{name}".encode())},
        )
        for name in ("voice", "recognizer")
    )
    monkeypatch.setattr(supply, "SNAPSHOTS", snapshots)
    pins = {name: repository.content_sha(data) for name, data in tokenizer.items()}
    monkeypatch.setattr(supply, "VOICE", dataclasses.replace(snapshots[0], tokenizer=pins))
    served = {"bytes": pronounced.RAW}

    def fetch(url, place, *, deadline):
        calls.append(("dictionary", url, deadline))
        place.write_bytes(served["bytes"])

    monkeypatch.setattr(supply, "fetch", fetch)
    monkeypatch.setattr(cmudict, "SHA256", repository.content_sha(pronounced.RAW))
    monkeypatch.setattr(cmudict, "BYTES", len(pronounced.RAW))
    declare_subsets(monkeypatch)
    return tmp_path, calls, served


class Serving(http.server.BaseHTTPRequestHandler):
    """Answer every request with the body, or with the status a test asks, noting whether it
    carried a credential."""

    body: bytes
    status: int
    carried: list[bool]

    def do_GET(self) -> None:
        self.carried.append("Authorization" in self.headers)
        self.send_response(self.status)
        if self.status == 401:
            self.send_header("WWW-Authenticate", 'Basic realm="stand-in"')
        data = self.body if self.status == 200 else b""
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_arguments: object) -> None:
        pass


@contextlib.contextmanager
def serving(body: bytes, status: int = 200) -> Iterator[tuple[str, list[bool]]]:
    """A pinned file's address on the loopback address, which answers with the body or the
    status, and whether each request it was sent carried a credential."""
    carried: list[bool] = []
    handler = type("Handler", (Serving,), {"body": body, "status": status, "carried": carried})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/fonts/whole-regular.otf", carried
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture
def fonted(root, monkeypatch):
    """The root of the supply's cases with its dictionary in place and the supply's own
    download: a declared whole font is fetched from the loopback address."""
    folder, _calls, _ = root
    (folder / cmudict.PLACE).parent.mkdir(parents=True)
    (folder / cmudict.PLACE).write_bytes(pronounced.RAW)
    monkeypatch.setattr(supply, "fetch", FETCH)
    return folder


def whole_font(monkeypatch, url: str) -> str:
    """Declare the stand-in whole font at the address, pinned to its own bytes, as the subset of
    `FONT`; a declaration pins an `https` address, which the loopback stand-in does not serve.
    Its place below the tool cache."""
    sha256 = repository.content_sha(WHOLE)
    pin = declared.Pin.model_construct(url=url, bytes=len(WHOLE), sha256=sha256)
    declare_subsets(monkeypatch, film_picture.Subset(font=FONT, whole=pin))
    return f"build/runtime/tool-cache/fonts/{sha256}/whole-regular.otf"


def test_the_supply_installs_and_checks_the_browser_and_every_model(root, stand_in, capsys):
    folder, calls, _ = root
    cli.main(["supply", "--json"])
    product, version = picture_browser.BROWSER
    install = calls[0][1]
    assert install[0] == str(folder / "node_modules/.bin/browsers")
    assert install[1:] == [
        "install",
        f"{product}@{version}",
        "--path",
        str(folder / "build/runtime/tool-cache/browsers"),
    ]
    # The dictionary is placed before the voice's tokenizer, and that before the models.
    assert calls[1] == ("dictionary", cmudict.URL, supply.DEADLINE)
    tokenizer = ["vocab.json", "merges.txt", "tokenizer_config.json"]
    assert [call[1:4] for call in calls[2:]] == [
        ("org/voice", "c" * 40, tokenizer),
        ("org/voice", "c" * 40, ["*.safetensors"]),
        ("org/recognizer", "c" * 40, ["*.safetensors"]),
    ]
    report = json.loads(capsys.readouterr().out)
    # With no part named, every part, each under its key in the supply's order.
    assert list(report) == [
        "schema_version",
        "ok",
        "source",
        "browser",
        "dictionary",
        "tokenizer",
        "fonts",
        "models",
    ]
    assert (report["schema_version"], report["ok"]) == (1, True)
    assert report["tokenizer"]["kept"] is False
    assert report["browser"]["build"] == f"{product}@{version}"
    assert report["dictionary"] == {
        "url": cmudict.URL,
        "file": cmudict.PLACE,
        "bytes": len(pronounced.RAW),
        "sha256": cmudict.SHA256,
        "kept": False,
    }
    assert [model["repo"] for model in report["models"]] == ["org/voice", "org/recognizer"]
    assert (folder / cmudict.PLACE).read_bytes() == pronounced.RAW
    # A film that declares no subset has no whole font to place.
    assert report["fonts"] == []
    assert report["source"] == {
        "repository": stand_in.repository,
        "commit": stand_in.commit,
        "documents": 2,
        "kept": False,
    }


def test_the_parts_named_are_supplied_alone_in_the_supplys_order(
    root, stand_in, monkeypatch, capsys
):
    # The supply's own download fetches the dictionary's pinned address from the loopback
    # address, which serves it as pinned; the stand-in source is served over file://.
    folder, calls, _ = root
    with serving(pronounced.RAW) as (url, carried):

        def loopback(address, place, *, deadline):
            calls.append(("dictionary", address, deadline))
            FETCH(url, place, deadline=deadline)

        monkeypatch.setattr(supply, "fetch", loopback)
        cli.main(["supply", "dictionary", "source", "--json"])
    report = json.loads(capsys.readouterr().out)
    assert list(report) == ["schema_version", "ok", "source", "dictionary"]
    assert report["source"] == {
        "repository": stand_in.repository,
        "commit": stand_in.commit,
        "documents": 2,
        "kept": False,
    }
    assert report["dictionary"]["kept"] is False
    assert (folder / cmudict.PLACE).read_bytes() == pronounced.RAW
    # The dictionary's one request carried no credential; no installer or model download ran.
    assert (calls, carried) == ([("dictionary", cmudict.URL, supply.DEADLINE)], [False])
    assert not (folder / "build/runtime/tool-cache/browsers").exists()


def test_a_word_that_names_no_part_is_refused_before_any_part_is_supplied(root, capsys):
    folder, calls, _ = root
    status, problem = refused(capsys, "supply", "source", "dictionaries")
    assert status == child_processes.REFUSED
    said = problem["title"]
    assert "\n" not in said and "dictionaries" in said
    assert all(part in said for part in ("source", "browser", "dictionary", "fonts", "models"))
    assert calls == []
    assert not (folder / sources.SUPPLIED).exists()


@pytest.mark.parametrize(
    "words",
    [["--source-only"], ["source", "--source-only"], ["source", "--source-only", "dictionary"]],
)
def test_the_withdrawn_source_only_flag_is_refused_naming_its_replacement(root, capsys, words):
    folder, calls, _ = root
    status, problem = refused(capsys, "supply", *words)
    assert status == child_processes.REFUSED
    assert problem["title"] == (
        "filmkit supply --source-only is withdrawn: run filmkit supply source"
    )
    assert calls == []
    assert not (folder / sources.SUPPLIED).exists()


def test_a_download_of_other_bytes_is_refused_and_leaves_nothing_in_the_place(root, capsys):
    folder, calls, served = root
    served["bytes"] = pronounced.RAW + b"zebra Z IY1 B R AH0\n"
    status, problem = refused(capsys, "supply")
    assert status == child_processes.REFUSED
    assert "differs from the pinned SHA-256" in problem["title"]
    assert not (folder / cmudict.PLACE).exists()
    assert list((folder / cmudict.PLACE).parent.iterdir()) == []
    # Nothing after the dictionary is supplied.
    assert [call[0] for call in calls] == ["install", "dictionary"]


def test_a_file_in_place_that_holds_the_pin_is_kept_without_a_download(root, capsys):
    folder, calls, _ = root
    place = folder / cmudict.PLACE
    place.parent.mkdir(parents=True)
    place.write_bytes(pronounced.RAW)
    cli.main(["supply", "--json"])
    assert "dictionary" not in [call[0] for call in calls]
    assert json.loads(capsys.readouterr().out)["dictionary"]["kept"] is True


def test_a_file_in_place_of_other_bytes_is_replaced_by_the_pinned_one(root):
    folder, calls, _ = root
    place = folder / cmudict.PLACE
    place.parent.mkdir(parents=True)
    place.write_bytes(b"an older file\n")
    cli.main(["supply"])
    assert "dictionary" in [call[0] for call in calls]
    assert place.read_bytes() == pronounced.RAW


@pytest.mark.usefixtures("root")
def test_a_browser_build_of_other_bytes_is_refused(monkeypatch, capsys):
    monkeypatch.setattr(picture_browser, "BROWSER_SHA256", "0" * 64)
    status, problem = refused(capsys, "supply")
    assert status == child_processes.REFUSED
    assert "browser build differs from the pinned SHA-256" in problem["title"]


def test_a_model_download_that_fails_is_refused_in_one_line(root, monkeypatch, capsys):
    def unreachable(repo, *, revision, allow_patterns, local_dir):
        raise OSError("network unreachable")

    monkeypatch.setattr(supply, "snapshot_download", unreachable)
    status, problem = refused(capsys, "supply", "models")
    assert status == child_processes.REFUSED
    said = problem["title"]
    voice = supply.SNAPSHOTS[0]
    assert "\n" not in said and voice.repo in said and voice.folder in said
    assert said.endswith("network unreachable")


@pytest.mark.parametrize("error", ["failed", "deadline"])
def test_a_browser_install_that_fails_is_refused_in_one_line(root, monkeypatch, capsys, error):
    product, version = picture_browser.BROWSER

    def failing(command, **_options):
        if error == "failed":
            raise subprocess.CalledProcessError(1, command, stderr=b"installer stopped\n")
        raise subprocess.TimeoutExpired(command, 3600)

    monkeypatch.setattr(repository, "run", failing)
    status, problem = refused(capsys, "supply", "browser")
    assert status == child_processes.REFUSED
    said = problem["title"]
    assert "\n" not in said and f"{product}@{version}" in said
    assert "build/runtime/tool-cache/browsers" in said
    assert "installer stopped" in said if error == "failed" else "timed out" in said


def test_a_download_that_fails_is_refused_in_one_line_that_names_the_file(
    root, monkeypatch, capsys
):
    folder, calls, _ = root

    def unreachable(url, place, *, deadline):
        raise OSError("[Errno 8] nodename nor servname provided, or not known")

    monkeypatch.setattr(supply, "fetch", unreachable)
    status, problem = refused(capsys, "supply")
    assert status == child_processes.REFUSED
    said = problem["title"]
    assert "\n" not in said and cmudict.URL in said and cmudict.PLACE in said
    assert said.endswith("nodename nor servname provided, or not known")
    assert not list((folder / cmudict.PLACE).parent.iterdir())


def test_a_declared_whole_font_is_placed_by_its_pin_then_kept(fonted, monkeypatch, capsys):
    with serving(WHOLE) as (url, carried):
        file = whole_font(monkeypatch, url)
        cli.main(["supply", "--json"])
        first = json.loads(capsys.readouterr().out)["fonts"]
        cli.main(["supply", "--json"])
        second = json.loads(capsys.readouterr().out)["fonts"]
    said = {"font": FONT, "url": url, "file": file, "bytes": len(WHOLE)}
    said["sha256"] = repository.content_sha(WHOLE)
    assert (first, second) == ([{**said, "kept": False}], [{**said, "kept": True}])
    assert (fonted / file).read_bytes() == WHOLE
    # One request, which carried no credential; the second supply made none.
    assert carried == [False]


@pytest.mark.parametrize(
    ("body", "status", "said"),
    [
        (WHOLE + b"\0", 200, "differs from the pinned SHA-256"),
        (WHOLE, 404, "HTTP Error 404: Not Found"),
        (WHOLE, 401, "HTTP Error 401: Unauthorized"),
    ],
    ids=["other-bytes", "404", "401"],
)
def test_a_whole_font_not_served_as_pinned_is_refused_in_one_line(
    fonted, monkeypatch, capsys, body, status, said
):
    with serving(body, status) as (url, carried):
        file = whole_font(monkeypatch, url)
        code, problem = refused(capsys, "supply")
    assert code == child_processes.REFUSED
    line = problem["title"]
    assert "\n" not in line and url in line and file in line and said in line
    assert not (fonted / file).exists()
    assert list((fonted / file).parent.iterdir()) == []
    assert carried == [False]


def placed(folder, commit: str) -> dict[str, bytes]:
    """Every file of a commit's supplied source, by its path below the commit's folder."""
    base = folder / sources.SUPPLIED / commit
    files = sorted(path for path in base.rglob("*") if path.is_file())
    return {path.relative_to(base).as_posix(): path.read_bytes() for path in files}


@pytest.mark.parametrize("case", ["member", "commit", "repository", "climbs", "absolute"])
def test_what_the_supply_cannot_fetch_is_refused_in_one_line(root, stand_in, capsys, case):
    folder, _calls, _ = root
    commit, address = stand_in.commit, stand_in.repository
    if case == "member":
        sourced.pin(folder, stand_in, [*MEMBERS, "docs/absent.md"])
        named = (address, commit, "docs/absent.md")
    elif case == "commit":
        commit = "1" * 40
        pinned = {**sourced.pin(folder, stand_in, MEMBERS), "commit": commit}
        (folder / sources.MANIFEST).write_text(json.dumps(pinned))
        named = (address, commit)
    elif case == "repository":
        address = (folder / "absent").as_uri()
        sourced.pin(folder, stand_in, MEMBERS, address=address)
        named = (address, commit)
    else:
        path = "../escape.md" if case == "climbs" else "/docs/guide.md"
        sourced.pin(folder, stand_in, [MEMBERS[0], path])
        named = (address, commit, path)
    code, problem = refused(capsys, "supply", "source")
    assert code == child_processes.REFUSED
    said = problem["title"]
    assert "\n" not in said and all(part in said for part in named), said
    assert not (folder / sources.SUPPLIED / commit).exists()
    assert not (folder / sources.receipt_path(commit)).exists()


def planted(tmp_path, monkeypatch, config: str) -> None:
    """The test's own Git configuration, as the host's global one, which the supply reads not."""
    (tmp_path / "gitconfig").write_text(config)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def marking(tmp_path, name: str) -> tuple[Path, Path]:
    """A program that writes a marker when it runs, and the marker."""
    program, marker = tmp_path / f"{name}.sh", tmp_path / f"{name}.called"
    program.write_text(f'#!/bin/sh\necho called >> "{marker}"\nexit 1\n')
    program.chmod(0o755)
    return program, marker


def test_a_repository_that_asks_for_a_credential_is_refused_and_asks_nothing(
    root, stand_in, tmp_path, monkeypatch, capsys
):
    # The host's Git configuration, here the test's own, names a credential helper for every
    # address and one for the stand-in's, its port included, as Git matches it, an askpass
    # program, and a header for every address and one for the stand-in's; the environment holds
    # a header of Git's own configuration too, and the home folder a credential file. The supply
    # runs no program and no request carries a credential.
    folder, _calls, _ = root
    programs = {name: marking(tmp_path, name) for name in ("helper", "scoped", "askpass")}
    header = "Authorization: Basic c3RhbmQtaW46aW4="
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    for name, value in {"COUNT": "1", "KEY_0": "http.extraHeader", "VALUE_0": header}.items():
        monkeypatch.setenv(f"GIT_CONFIG_{name}", value)
    with sourced.refusing() as (address, carried):
        scope = address.removesuffix("/source.git")
        planted(
            tmp_path,
            monkeypatch,
            f'[credential]\n\thelper = "!{programs["helper"][0]}"\n'
            f'[credential "{scope}"]\n\thelper = "!{programs["scoped"][0]}"\n'
            f"[core]\n\taskPass = {programs['askpass'][0]}\n"
            f"[http]\n\textraHeader = {header}\n"
            f'[http "{scope}"]\n\textraHeader = {header}\n',
        )
        (home / ".netrc").write_text("machine 127.0.0.1 login stand-in password in\n")
        (home / ".netrc").chmod(0o600)
        sourced.pin(folder, stand_in, MEMBERS, address=address)
        code, problem = refused(capsys, "supply", "source")
    assert code == child_processes.REFUSED
    said = problem["title"]
    assert "\n" not in said and address in said and stand_in.commit in said
    assert carried and not any(carried)
    assert not [name for name, (_, marker) in programs.items() if marker.exists()]


def test_an_address_the_host_rewrites_is_fetched_as_the_manifest_names_it(
    root, stand_in, tmp_path, monkeypatch
):
    # The host's Git configuration, here the test's own, turns the stand-in's address into an
    # SSH one and names an SSH command that writes a marker; the supply reads it not, and fetches
    # from the address the manifest names.
    folder, _calls, _ = root
    ssh, marker = marking(tmp_path, "ssh")
    planted(
        tmp_path,
        monkeypatch,
        f'[url "ssh://stand-in.invalid/source.git"]\n\tinsteadOf = {stand_in.repository}\n'
        f"[core]\n\tsshCommand = {ssh}\n",
    )
    cli.main(["supply", "source"])
    assert placed(folder, stand_in.commit) == {
        path: (stand_in.folder / path).read_bytes() for path in MEMBERS
    }
    assert not marker.exists()


def test_an_address_of_another_transport_is_refused_and_runs_no_program_of_it(
    root, stand_in, tmp_path, monkeypatch, capsys
):
    # The manifest names an SSH address, and an `ssh` that writes a marker stands first on the
    # path; the supply fetches over https, http or file alone.
    folder, _calls, _ = root
    tools = tmp_path / "tools"
    tools.mkdir()
    ssh, marker = marking(tmp_path, "ssh")
    (tools / "ssh").symlink_to(ssh)
    monkeypatch.setenv("PATH", f"{tools}{os.pathsep}{os.environ['PATH']}")
    address = "ssh://stand-in.invalid/source.git"
    sourced.pin(folder, stand_in, MEMBERS, address=address)
    code, problem = refused(capsys, "supply", "source")
    assert code == child_processes.REFUSED
    said = problem["title"]
    assert "\n" not in said and address in said and stand_in.commit in said
    assert not marker.exists()


@pytest.mark.parametrize("fault", ["missing", "deadline"])
def test_git_that_cannot_run_or_finish_is_refused_in_one_line(
    root, stand_in, tmp_path, monkeypatch, capsys, fault
):
    folder, _calls, _ = root
    if fault == "missing":
        monkeypatch.setenv("PATH", str(tmp_path / "no-tools"))
        cause = "Git could not be run"
    else:
        run = subprocess.run

        def slow(command, **options):
            if command[0] == "git":
                raise subprocess.TimeoutExpired(command, options["timeout"])
            return run(command, **options)

        monkeypatch.setattr(supply.subprocess, "run", slow)
        cause = f"deadline of {supply.DEADLINE} s"
    code, problem = refused(capsys, "supply", "source")
    assert code == child_processes.REFUSED
    said = problem["title"]
    assert "\n" not in said and stand_in.repository in said and stand_in.commit in said
    assert cause in said
    assert not (folder / sources.SUPPLIED / stand_in.commit).exists()


def test_each_git_call_runs_in_the_environment_the_supply_gives_it(root, stand_in, monkeypatch):
    seen, run = [], subprocess.run
    ids = {sourced.git(stand_in.folder, "rev-parse", f"{stand_in.commit}:{p}") for p in MEMBERS}
    monkeypatch.setenv("GIT_DIR", "/nonexistent")
    monkeypatch.setenv("XDG_CONFIG_HOME", "/nonexistent")

    def recorded(command, **options):
        if command[0] == "git":
            seen.append((command, options))
        return run(command, **options)

    monkeypatch.setattr(supply.subprocess, "run", recorded)
    cli.main(["supply", "source"])
    assert seen
    alone = {
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_ASKPASS": "",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ALLOW_PROTOCOL": "https:http:file",
        "GIT_NO_LAZY_FETCH": "1",
    }
    for command, options in seen:
        assert "-c" not in command
        env = options["env"]
        assert {name: value for name, value in env.items() if name.startswith("GIT_")} == alone
        assert "XDG_CONFIG_HOME" not in env
        assert Path(env["HOME"]).parent == root[0] / sources.SUPPLIED
        given = options.get("input")
        if given is None:
            assert options["stdin"] == subprocess.DEVNULL
        else:
            assert set(given.decode().split()) == ids


def test_the_test_process_neither_connects_to_nor_looks_up_another_host():
    # The suite refuses, in its own process, a connection to an address beyond this host and a
    # lookup of another host's name (`conftest`), so a download that a stub does not catch fails
    # before any packet leaves. Child processes are not guarded; the engine's start none that
    # connects.
    with pytest.raises(ConnectionRefusedError, match="the test process reaches no network"):
        socket.create_connection(("192.0.2.1", 443), timeout=1)
    with pytest.raises(socket.gaierror, match="the test process reaches no network"):
        socket.create_connection(("example.invalid", 443), timeout=1)
    assert socket.getaddrinfo("localhost", 443)
