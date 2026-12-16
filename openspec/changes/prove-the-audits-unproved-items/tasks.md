## 1. The comparison with no sample

- [x] 1.1 `tests/picture/test_equivalence.py`: a band leaving no row of the picture outside it raises `PictureError` naming the band and the picture's height, and writes no report
- [x] 1.2 `picture/equivalence.py`: `compare_pictures` refuses such a band where it reads the rows for the comparison

## 2. The count the frame audit states

- [x] 2.1 `tests/picture/frame-audit.test.mjs`: a stretch where one frame of two threw reports `frames_checked: 1` and the error, and the audit exits 1
- [x] 2.2 `picture/frame-audit.mjs` and `frame-audit/report.mjs`: the loop counts the frames it rendered; `frameReport` takes the count instead of the range

## 3. A recognition outside the selection

- [x] 3.1 `tests/review/test_measurement.py`: an ASR record whose id the selection lacks raises `ReviewError` naming the id and the command that writes the evidence again
- [x] 3.2 `review/measurement.py`: the lookup raises `ReviewError` in the form of its neighbours

## 4. A tree with no birth time

- [x] 4.1 `tests/delivery/test_clean_clone.py`: a file with no birth time is refused in one line naming the file, and no birth time is asked for where every file is refused anyway
- [x] 4.2 `delivery/clean_clone.py`: `born()` reads a file's birth time; the walk refuses the file that records none

## 5. A member path the filter cannot express

- [x] 5.1 `tests/delivery/test_folder.py`: a path holding a newline or carriage return is refused; a name with an inner and a trailing space round-trips through rsync
- [x] 5.2 `delivery/folder.py`: `rules()` refuses a path holding a newline or carriage return, naming it

## 6. Proof

- [ ] 6.1 The five packages' tests pass; `mise run check` passes; `ethos prove` passes
