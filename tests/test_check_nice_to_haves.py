"""Red tests for the check nice-to-haves (Finding 28)."""

import filmkit.check as check
import filmkit.repository as repository


def test_the_check_s_questions_are_asked_of_the_root_the_caller_names(copied, monkeypatch):
    # Finding 28: words() hardcoded repository.ROOT; asked(root) asked every question from the
    # caller's root except the script questions, which always came from repository.ROOT.
    # Confirm by passing the real ROOT as root while redirecting repository.ROOT to a directory
    # with no film scripts: the verdict must still find the film at the passed root.
    real_root = repository.ROOT
    monkeypatch.setattr(repository, "ROOT", copied.parent)
    verdict = check.asked(real_root, write=False)
    assert verdict["picture_reads"] != check.SCRIPTS_UNREAD
