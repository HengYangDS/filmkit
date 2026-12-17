## 1. A media read that fails is the engine's media refusal

- [x] 1.1 Red: in `tests/test_media.py`, a tool whose command exits non-zero, runs past its deadline, or prints output that is not JSON raises `MediaError` naming the tool's last line or the deadline; in `tests/delivery/test_verification_media.py`, that failure makes `filmkit verify` refuse in one line beginning with the edition's code, with no traceback.
- [x] 1.2 Turn the failures in `src/filmkit/media.py` into `MediaError` through one run helper and one JSON parse helper, and catch the decode's deadline; 1.1 passes and `tests/test_media.py` and `tests/delivery/test_verification_media.py` pass.

## 2. A rebuilt film's container is read inside the decode guard

- [x] 2.1 Red: in `tests/delivery/test_reproduction.py`, FFprobe failing on the rebuilt film's container, or a decode past its deadline, is a failed layer — `container` or `picture` — with the report written and the command exiting non-zero without a traceback.
- [x] 2.2 Move the container read inside the guard with its own layer name and catch `TimeoutExpired` in `src/filmkit/delivery/reproduction.py`; 2.1 passes.

## 3. A picture whose frames were not measured fails its layer

- [x] 3.1 Red: in `tests/test_media.py`, `frame_psnr` refuses a pass that prints no `psnr_avg` value; in `tests/delivery/test_reproduction.py`, such a pass fails the picture layer; in `tests/picture/test_renders.py`, a comparison of two renders records the PSNR as unmeasured with the reason and keeps its own findings.
- [x] 3.2 Raise `MediaError` in `frame_psnr` when no value is found, and catch it in `picture/equivalence.every_frame_psnr`; 3.1 passes.

## 4. A group target includes its film-wide node

- [x] 4.1 Red: in `tests/graph/test_plan.py`, `package:all` and `package:zh` name `entry` by its own name beside the edition's nodes, and `filmkit build package:zh` runs it.
- [x] 4.2 Add a film-wide member to `named()` in `src/filmkit/graph/plan.py` by its own name; 4.1 passes.

## 5. A refused assembly leaves the soundtrack that stood

- [x] 5.1 Red: in `tests/soundtrack/test_assembly.py`, an assembly refused for a clipping peak leaves the edition's soundtrack with the bytes it held and no work file beside it.
- [x] 5.2 Level and measure the audio in a work file in `src/filmkit/soundtrack/assembly.py` and replace the edition's soundtrack once after the clipping check; 5.1 passes.

## 6. The supply holds the source cache

- [x] 6.1 Red: in `tests/test_supply.py`, a supply while another live process holds the cache exits 1 with one line and changes no entry of the cache; a `.fetch-` work folder in the cache is left when the supply cleans up.
- [x] 6.2 Take `repository.hold(cache / "supply")` in `supply_source`, report `HeldError` as `SupplyError`, unlink the holder, and leave dot-prefixed entries in the cleanup; 6.1 passes.

## 7. A run of consecutive full-width marks stays together

- [x] 7.1 Red: in `tests/captions/test_phrasing.py`, `真的吗？！真的。` is phrased as `真的吗？！` and `真的。`, and `他说：“好！！”然后走了。` keeps every character in order.
- [x] 7.2 Cover every character in the clause pattern of `src/filmkit/captions/full_width_punctuation.py`; 7.1 passes and the existing phrasing tests pass.

## 8. Acceptance

- [x] 8.1 `openspec validate --changes close-review-findings` passes and `openspec status --change close-review-findings` reports every artifact complete.
- [x] 8.2 `mise run check` passes on the change: the Node tests, the Markdown check and the Python suite.
- [x] 8.3 The light suite of the touched tests passes: `pytest` on `tests/test_media.py`, `tests/delivery/test_reproduction.py`, `tests/delivery/test_reproduction_report.py`, `tests/delivery/test_verification_media.py`, `tests/graph/test_plan.py`, `tests/soundtrack/test_assembly.py`, `tests/test_supply.py`, `tests/test_supply_source.py`, `tests/captions/test_phrasing.py` and `tests/picture/test_renders.py`; its record is kept under `build/evidence/close-review-findings/`.
- [x] 8.4 A full proof passes under one host ticket on the landed head; its record is kept under `build/evidence/close-review-findings/`.
