package ci

// The installed verification is the whole pipeline: hosted CI runs the full proof on
// Apple-silicon macOS after the supply checks of `verification.toml`. Their bootstrap supplies
// the sample's pinned source, the pinned CMUdict and the voice's pinned tokenizer alone of its
// inputs (`mise run bootstrap`) and composes the sample film's picture, which the proof's gate
// `sample-sources`, the CMUdict test and the tests marked `voice_tokenizer` read. The behaviour
// gates' marked tests run Homebrew's FFmpeg, ExifTool and rsync 3, which GitHub's job first
// installs. The sample film's build needs the supplied models and the browser build, so it runs
// only locally.
