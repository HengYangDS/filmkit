## 1. Parallel uploads in the publish module

- [x] 1.1 Add to `filmkit.delivery.publish`: upload the pending assets of the chosen set on
      `UPLOAD_LANES` connections at once, largest first, each lane reading the page and verifying
      its asset once its upload ends, a failed upload cancelling the uploads not yet started; read
      the page once after every upload ends before the remote check and publish.
- [x] 1.2 State the parallel uploads under `publish` in `docs/verbs.md` and add an entry under
      `[Unreleased]` in `CHANGELOG.md`.

## 2. Tests

- [x] 2.1 `tests/delivery/publishing.py` makes the fake `gh` safe for concurrent calls (a lock
      around its state) and can hold named uploads at a barrier until the others start;
      `tests/delivery/test_publish_page.py` covers uploads in progress at once, the largest first,
      a failed upload cancelling the queue, and the journey and refusals it already covers.
- [x] 2.2 The focused tests pass: `tests/delivery/`.

## 3. Acceptance

- [x] 3.1 `openspec validate publish-uploads-in-parallel --strict` passes.
- [x] 3.2 The sample film's check passes on the lane's code and is recorded in
      `build/evidence/publish-uploads-in-parallel/sample-check.txt`: run `filmkit check --read-only`
      with `FILMKIT_ROOT=examples/sample-film`.
- [ ] 3.3 The full proof passes under a host ticket on the head the lane takes to landing.
