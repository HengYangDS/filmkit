## 1. The edition's table

- [x] 1.1 Red: in `tests/test_film_picture.py`, the sample's declaration loads with no `uncaptioned_picture` in either edition's table; a table that states `uncaptioned_picture` is refused at load in one line naming `editions.<code>.uncaptioned_picture` and saying to remove it; `[picture] capture` and `native_uncaptioned` are refused saying to remove them.
- [x] 1.2 `film.Edition` holds no `uncaptioned_picture`, `withdrawn.py` names it with its line and rewords the two picture keys, and the sample's `content/film.toml` states none; 1.1 passes.

## 2. One way for the uncaptioned picture

- [x] 2.1 Red: in `tests/graph/test_nodes.py`, `render-picture-uncaptioned` and `validate-picture-uncaptioned` of each sample edition have one way, which binds that edition's uncaptioned stage and no captioned picture; each node's run calls the rendering's own owner; in `tests/picture/test_uncaptioned.py`, a receipt that a derivation wrote is refused by validation as one that names no canvas.
- [x] 2.2 `picture/derivation.py`, `picture/ground.py`, `picture/band-audit.mjs`, the tool `band-audit` and the derivation's tests are removed; the graph, the rendering's validation, the equivalence, the repair and the faults read every uncaptioned picture as a render; 2.1 passes, with `tests/picture`, `tests/graph` and `tests/test_tools.py`.

## 3. Packaging, verification and release

- [x] 3.1 Red: in `tests/delivery/test_package_sources.py` and `tests/delivery/test_real_films.py`, every film of an edition names the picture it shows and its encode reads that picture's file, and each real film of a pair of rendered pictures passes packaging's check and the verifier's.
- [x] 3.2 Packaging encodes each film from its own picture; the verifier's picture record and the release's reasons name no derived picture; 3.1 passes, with `tests/delivery`.

## 4. Documents and acceptance

- [x] 4.1 `docs/film-layout.md` states the edition's four values; `CHANGELOG.md` records the withdrawal under `[Unreleased]` as a breaking change; no docstring or comment of `src/` names the derivation.
- [x] 4.2 Each production film's engine pin, `content/film.toml` and newest uncaptioned receipts are read into `build/evidence/draw-both-pictures/consumers-2026-12-19.md`, and the proposal, the design and `CHANGELOG.md` say which film's uncaptioned films change bytes when it adopts the release.
- [x] 4.3 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this Change's design (`build/evidence/draw-both-pictures/review.md`).
- [ ] 4.4 The full proof passes on the archived head.
