/** One rule for a run of samples, which every audit that keeps a run by its length reads (design decision 3 of
 * read-the-space-around-a-label). The samples are taken every `step` seconds; a run holds its first sample's time
 * `start`, the end of its last sample `end` (that sample's time and one step) and its count of `samples`. Only the
 * sample right after a run's last follows it, so a gap of even one sample ends the run. A run lasts a limit when it
 * holds as many samples as the limit makes at the step, and runs longer than the limit when it holds more. The samples
 * are counted, not timed from the first to the last, because the gate's step of 0.0333333 s makes 60 samples
 * 1.999998 s, short of the 2 s that they span. Each caller keeps its own condition, its key among it, for a sample to
 * extend a run, and its own fields on the run. */
export function sampledRuns(step) {
  // The samples a limit makes: its seconds over the step, the whole number when within a thousandth of one.
  const made = (seconds) => {
    const count = seconds / step;
    return Math.abs(count - Math.round(count)) < 1e-3 ? Math.round(count) : count;
  };
  return {
    follows: (run, t) => run != null && Math.abs(run.end - t) < step / 2,
    open: (t, fields = {}) => ({ ...fields, start: t, end: t + step, samples: 1 }),
    extend(run, t) {
      run.end = t + step;
      run.samples++;
      return run;
    },
    lasts: (run, seconds) => run.samples >= made(seconds),
    exceeds: (run, seconds) => run.samples > made(seconds),
  };
}
