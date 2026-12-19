## 1. The edition's table

- [ ] 1.1 Red: in `tests/test_film_picture.py`, the sample's declaration loads with no `uncaptioned_picture` in either edition's table; a table that states `uncaptioned_picture` is refused at load in one line naming `editions.<code>.uncaptioned_picture` and saying to remove it; `[picture] capture` and `native_uncaptioned` are refused saying to remove them.
- [ ] 1.2 `film.Edition` holds no `uncaptioned_picture`, `withdrawn.py` names it with its line and rewords the two picture keys, and the sample's `content/film.toml` states none; 1.1 passes.

## 2. One way for the uncaptioned picture

- [ ] 2.1 Red: in `tests/graph/test_nodes.py`, `render-picture-uncaptioned` and `validate-picture-uncaptioned` of each sample edition have one way, which binds that edition's uncaptioned stage and no captioned picture; in `tests/picture/test_uncaptioned.py`, the uncaptioned render's receipt states no way, and a receipt that states `derived` is refused by validation as one that binds no stage.
- [ ] 2.2 `picture/derivation.py`, `picture/ground.py`, `picture/band-audit.mjs`, the tool `band-audit` and the derivation's tests are removed; the graph, the rendering's validation, the equivalence, the repair and the faults read every uncaptioned picture as a render; 2.1 passes, with `tests/picture`, `tests/graph` and `tests/test_tools.py`.

## 3. Packaging, verification and release

- [ ] 3.1 Red: in `tests/delivery/test_packaging.py`, every film of an edition is recorded as read from the file of the picture it shows.
- [ ] 3.2 Packaging encodes each film from its own picture; the verifier's picture record and the release's reasons name no derived picture; 3.1 passes, with `tests/delivery`.

## 4. Documents and acceptance

- [ ] 4.1 `docs/film-layout.md` states the edition's four values; `CHANGELOG.md` records the withdrawal under `[Unreleased]` as a breaking change; no docstring or comment of `src/` names the derivation.
- [ ] 4.2 Each production film's current `content/film.toml` and uncaptioned picture receipts are read: none states `uncaptioned_picture` and each receipt is a render's; the reading is kept in `build/evidence/draw-both-pictures/`.
- [ ] 4.3 An independent review of the whole Change, by a session that has not seen it, is answered in code or in this Change's design.
- [ ] 4.4 The full proof passes on the archived head.
