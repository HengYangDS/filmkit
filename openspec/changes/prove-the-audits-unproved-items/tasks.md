## 1. The comparison with no sample

- [ ] 1.1 `tests/picture/test_equivalence.py`: a frame whose excluded rows leave no sample is reported as different, and `samples` counts the compared pixels
- [ ] 1.2 `picture/equivalence.py`: `frame_measures` returns `samples`; `differs` treats zero samples as different

## 2. The count the frame audit states

- [ ] 2.1 `tests/picture/frame-audit.test.mjs`: a stretch with a frame that threw, a `--at` probe, and a drawn loop each report the frames exercised
- [ ] 2.2 `picture/frame-audit.mjs` and `frame-audit/report.mjs`: the loop counts, `frameReport` takes the count

## 3. A recognition outside the selection

- [ ] 3.1 `tests/review/test_measurement.py`: an ASR record whose id the selection lacks raises `ReviewError` naming the id
- [ ] 3.2 `review/measurement.py`: the lookup raises `ReviewError`

## 4. A tree with no birth time

- [ ] 4.1 `tests/delivery/test_clean_clone.py`: a tree whose files carry no birth time is refused in one line naming the tree
- [ ] 4.2 `delivery/clean_clone.py`: the check refuses when `st_birthtime` is absent

## 5. A member path the filter cannot express

- [ ] 5.1 `tests/delivery/test_folder.py`: a path holding a newline is refused; a name with an inner and a trailing space round-trips through rsync
- [ ] 5.2 `delivery/folder.py`: `rules()` refuses a path holding a newline or carriage return

## 6. Proof

- [ ] 6.1 The five packages' tests pass; `mise run check` passes; `ethos prove` passes
