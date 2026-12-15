## 1. A delivery refuses another film's folder

- [x] 1.1 Red: in `tests/delivery/test_folder.py`, a destination whose `index.html` is another film's page is refused in one line naming folder and film, and no file in it changes.
- [x] 1.2 Read the destination's page title in `src/filmkit/delivery/folder.py` and refuse before the first write; 1.1 passes, and the existing destination tests pass unchanged.

## 2. A narration holds its receipt's work folder

- [x] 2.1 Red: in `tests/narration/test_processes.py`, a second run of one receipt while the first holds the folder is refused naming the first's process, and a holder whose process ended does not refuse.
- [x] 2.2 Add the holder to `src/filmkit/narration/processes.py` above `clear_work`; 2.1 passes and `tests/narration/` passes.

## 3. One build of a film at a time

- [x] 3.1 Red: in `tests/graph/test_build.py`, a second build of one film refuses in one line naming the first's process, and no file below `build/` changes.
- [x] 3.2 Take the film's build holder in `src/filmkit/graph/build.py` before the first node; 3.1 passes.

## 4. The comparison survives what it cannot decode

- [x] 4.1 Red: in `tests/delivery/test_reproduction.py`, a truncated rebuilt film yields a failed layer naming the decoder's error, the report is written, and the command exits non-zero without a traceback.
- [x] 4.2 Catch the decode error where `reproduction.py` decodes and return the failed layer; 4.1 passes.

## 5. A missing release record is the release command's refusal

- [x] 5.1 Red: in `tests/delivery/test_reproduction.py`, a film with no `content/release.json` is refused in one line naming the path and no film is decoded.
- [x] 5.2 Read the record through the release command's loader, or catch `FileNotFoundError` beside `ValidationError`; 5.1 passes.

## 6. An importer that fails is a refusal

- [x] 6.1 Red: in `tests/delivery/test_verification_spotlight.py` (the suite the importer's checks are split into), a failing `mdimport` is refused in one line naming the tool and its last line.
- [x] 6.2 Wrap the import in `src/filmkit/delivery/spotlight.py` in a `VerificationError`; 6.1 passes.

## 7. A report cannot overwrite the release record

- [x] 7.1 Red: in `tests/delivery/test_reproduction.py`, `--report content/release.json` is refused and the record is unchanged.
- [x] 7.2 Refuse that path in `reproduction.report_file`; 7.1 passes.

## 8. Each outside stretch by its own speed

- [x] 8.1 Red: in `tests/picture/test_detail_gates.py`, one text moving at 380 then 1,150 px/s in one scene under a 900 px/s limit is recorded, then refused.
- [x] 8.2 Carry the row's speed through `detail_gates.rows()` and delete the `(scene, text)` table; 8.1 passes and `tests/picture/` passes.

## 9. The still limit is the scan's

- [x] 9.1 Red: in `tests/picture/test_gates.py`, a still run of 3.50 s of speech is refused and one of 3.49 s is recorded.
- [x] 9.2 Compare at or above the limit in `src/filmkit/picture/gates.py`; 9.1 passes.

## 10. The build runs what the plan says is ready

- [x] 10.1 Red: in `tests/graph/test_build.py`, a build told a node whose input is missing holds it as waiting with the plan's reason and runs no part of it.
- [x] 10.2 Hold a not-ready entry before `run_node` in `src/filmkit/graph/build.py`; 10.1 passes.

## 11. A refused retained recording is one line

- [x] 11.1 Red: in `tests/narration/test_synthesis.py`, a retained take whose request differs exits 1 with one line beginning in the edition's code.
- [x] 11.2 Add `RetainedUtteranceError` to the caught tuple in `src/filmkit/narration/synthesis.py`; 11.1 passes.

## 12. A record outside the plan is retired

- [x] 12.1 Red: in `tests/graph/test_keep.py`, moving `[picture] qualified` from `zh` to `en` retires the `zh` record and its key folders and keeps the node's `en` record.
- [x] 12.2 Compare `(name, code)` sets in `src/filmkit/graph/keep.py`; 12.1 passes.

## 13. A build's cleanup never changes its outcome

- [x] 13.1 Red: in `tests/graph/test_build.py`, an unreadable `outputs.json` leaves the build at exit 0, says the cleanup did not finish, and the file stays.
- [x] 13.2 Guard the cleanup call in `src/filmkit/graph/build.py` and the read in `src/filmkit/graph/keep.py`; 13.1 passes.

## 14. Acceptance

- [x] 14.1 `openspec validate --changes close-the-guards` passes and `openspec status --change close-the-guards` reports four of four artifacts. Non-strict: a restated requirement longer than 500 characters warns under `--strict`, and each block this change restates is that long in the main spec.
- [x] 14.2 `mise run check` passes on the change: the Node tests, the Markdown check and the Python suite.
- [x] 14.3 A full proof passes under one host ticket on the landed head. Proven on `6cad303f`: thirteen gates pass,
      `native-behavior` 391 s and `sample-sources` 7.9 s among them, exit 0.
