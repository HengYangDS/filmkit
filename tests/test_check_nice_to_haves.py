"""Red tests for the check nice-to-haves (Finding 28)."""

import filmkit.check as check
import filmkit.picture.anchor_reads as anchor_reads


def test_the_check_s_questions_are_asked_of_the_root_the_caller_names(copied, monkeypatch):
    # Finding 28: words() hardcoded repository.ROOT for written(); asked(root) must pass the
    # caller's root through to written() rather than always using repository.ROOT.
    roots_seen: list = []
    real_written = check.written

    def spy_written(root):
        roots_seen.append(root)
        return real_written(root)

    monkeypatch.setattr(check, "written", spy_written)
    monkeypatch.setattr(anchor_reads, "check", lambda **_: [])
    # Pass a root different from repository.ROOT so the spy distinguishes them.
    caller_root = copied
    check.asked(caller_root, write=True)
    assert roots_seen, "written() was never called by words(); spy did not fire"
    assert all(r == caller_root for r in roots_seen), (
        f"words() passed a root other than the caller's to written(): {roots_seen}"
    )
