package ci

// The installed verification is the whole pipeline: hosted CI runs the portable full proof on
// Apple-silicon macOS, after it supplies the sample's pinned source alone
// (`mise run sample:supply-source`), which the proof's gate `sample-sources` checks. The sample
// film's build needs the supplied models and the browser build, so it runs only locally.
