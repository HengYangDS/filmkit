"""What the suite asks of its host before it runs the tests that need it."""

from types import SimpleNamespace

import pytest


@pytest.fixture
def suite(request):
    """The suite's configuration module, found by what it holds: two modules are named conftest."""
    plugins = request.config.pluginmanager.get_plugins()
    return [plugin for plugin in plugins if hasattr(plugin, "HOST_CONDITIONS")][0]


class Item:
    """A collected test that carries the markers it is given."""

    nodeid = "tests/narration/test_synthesis.py::evaluates"

    def __init__(self, marked):
        self.marked, self.added, self.user_properties = marked, [], []

    def get_closest_marker(self, name):
        return object() if name in self.marked else None

    def add_marker(self, marker):
        self.added.append(marker)


@pytest.mark.parametrize(("status", "evaluates"), [(0, True), (1, False)])
def test_the_device_is_asked_for_an_evaluation_in_a_child_process(
    suite, monkeypatch, status, evaluates
):
    asked = []

    def run(command, **options):
        asked.append((command, options))
        return SimpleNamespace(returncode=status)

    monkeypatch.setattr(suite, "collect_ignore", [])
    monkeypatch.setattr(suite.subprocess, "run", run)
    assert suite.metal_evaluates() is evaluates
    [(command, options)] = asked
    assert "mx.eval" in command[-1]
    assert options["timeout"] == 120


def test_a_probe_that_does_not_end_is_a_device_that_does_not_evaluate(suite, monkeypatch):
    def run(command, **options):
        raise suite.subprocess.TimeoutExpired(command, options["timeout"])

    monkeypatch.setattr(suite, "collect_ignore", [])
    monkeypatch.setattr(suite.subprocess, "run", run)
    assert suite.metal_evaluates() is False


def test_a_host_whose_speech_runtime_does_not_load_is_not_asked(suite, monkeypatch):
    monkeypatch.setattr(suite, "collect_ignore", ["narration/test_synthesis.py"])
    monkeypatch.setattr(suite.subprocess, "run", lambda *_, **__: pytest.fail("asked"))
    assert suite.metal_evaluates() is False


def test_a_test_marked_metal_is_skipped_where_the_device_evaluates_nothing(suite, monkeypatch):
    absent = suite.HOST_CONDITIONS["metal"]._replace(present=False)
    monkeypatch.setattr(suite, "HOST_CONDITIONS", {"metal": absent})
    evaluates, other = Item({"metal"}), Item({"cmudict"})
    suite.pytest_collection_modifyitems([evaluates, other])
    [skip] = evaluates.added
    assert skip.kwargs["reason"] == "the host Metal evaluation fails"
    assert evaluates.user_properties == [(suite.ABSENT, "metal")]
    assert (other.added, other.user_properties) == ([], [])


def test_the_summary_names_a_skipped_test_under_each_absent_condition_from_its_report(
    suite, monkeypatch
):
    """The summary's lists come from the reports, which the process that prints it reads, those
    of two workers among them, as a worker sends them: properties as lists."""
    monkeypatch.setattr(suite, "host_skipped", {"metal": [], "cmudict": []})
    both = [[suite.ABSENT, "metal"], [suite.ABSENT, "cmudict"]]

    def report(nodeid, properties, *, skipped=True):
        return SimpleNamespace(nodeid=nodeid, skipped=skipped, user_properties=properties)

    suite.pytest_runtest_logreport(report("speaks", both))
    suite.pytest_runtest_logreport(report("evaluates", both[:1]))
    suite.pytest_runtest_logreport(report("skips itself", [["another", "property"]]))
    suite.pytest_runtest_logreport(report("ends the setup", both, skipped=False))
    assert suite.host_skipped == {"metal": ["speaks", "evaluates"], "cmudict": ["speaks"]}


def test_a_test_marked_with_a_tool_runs_on_a_host_that_lacks_every_condition(
    suite, monkeypatch, request
):
    """The markers `ffmpeg`, `exiftool` and `rsync` name what a test runs, and no host condition
    skips it: where its tool is absent, it fails (design decision 4 of one-proof-per-head)."""
    absent = {
        marker: condition._replace(present=False)
        for marker, condition in suite.HOST_CONDITIONS.items()
    }
    monkeypatch.setattr(suite, "HOST_CONDITIONS", absent)
    runs = Item({"ffmpeg", "exiftool", "rsync"})
    suite.pytest_collection_modifyitems([runs])
    assert (runs.added, runs.user_properties) == ([], [])
    registered = {line.partition(":")[0] for line in request.config.getini("markers")}
    assert {"ffmpeg", "exiftool", "rsync", "metal", "cmudict"} <= registered
