"""A receipt whose work folder another run holds: the narration entry point's one line."""

import subprocess
import sys

import pytest
from test_synthesis import ARGUMENTS, voice, write_sources

import filmkit.narration.processes as narration_processes
import filmkit.narration.synthesis as narration_synthesis
import filmkit.repository as repository

# The fixture that stands in for the voice model, as the synthesis's tests use it.
voice = voice


def test_a_receipt_another_run_holds_is_refused_in_one_line(tmp_path, voice):
    # A second run of one receipt while the first still runs is refused in one line that begins
    # with the edition's code, as the change's spec states, rather than in a traceback.
    write_sources(tmp_path, {"01": ["判断要有依据。", "证据先行。"]})
    narration_synthesis.main(ARGUMENTS)
    work = narration_processes.work_folder(tmp_path / "receipt.json")
    holder = work.with_name(f".{work.name}.holder")
    holding = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        holder.write_text(f"{holding.pid}\n{repository.started(holding.pid)}\n")
        with pytest.raises(SystemExit, match=rf"^zh: .* is held by process {holding.pid}$"):
            narration_synthesis.main(ARGUMENTS)
    finally:
        holding.kill()
        holding.wait(timeout=30)
