---
subject: filmkit:install
role: how-to
state: canonical
relations:
  projects: ../openspec/specs/engine-distribution/spec.md
---

# Installing the engine in a film

A film's build needs the host below, and the film pins one release of the engine.

## Prepare the host

- An Apple-silicon Mac: the speech models run on MLX.
- [Mise](https://mise.jdx.dev), which installs the film's locked Node, CPython and uv, and [Vale](https://vale.sh) at the version the engine's record states; the register check refuses any other.
- FFmpeg with libx264, ExifTool and rsync 3, from Homebrew: `brew install ffmpeg exiftool rsync`.
- Network access for `filmkit supply` and `filmkit adopt` alone, which fetch the documents the film's source manifest pins from the source's repository with Git, anonymously and the documents alone, over https, http or file and reading none of the host's Git configuration, so that a proxy for it comes from the environment (`https_proxy`), and installs the browser build of the checks, the pinned CMUdict, the voice's pinned tokenizer, the three speech models and the whole font of each font subset the film declares; `filmkit supply source` reaches the source's repository alone, and `HF_ENDPOINT` names a Hugging Face mirror where the hub is unreachable.

## Pin a release

A film pins a release tag in its Python project and locks it:

```toml
[project]
dependencies = ["filmkit"]

[tool.uv.sources]
filmkit = { git = "https://github.com/HengYangDS/filmkit", tag = "v0.49.0" }
```

## Adopt a release

`filmkit adopt TAG` moves the film to the engine release the tag names: the tag `pyproject.toml`
pins, each npm package the release's record states in `package.json`, and each version the film's
`NOTICE`, `README.md` and `CONTRIBUTING.md` states for a package whose adopted version the record
or the manifest holds. It fetches the release's record alone from the repository the film's pin
names, anonymously over https, http or file reading none of the host's Git configuration, and
writes no lock and runs no other tool. After it, the film locks its Python pin (`uv lock`),
refreshes its npm lock (`npm install --package-lock-only --include=dev`), bootstraps
(`mise run bootstrap`) and runs `filmkit check`, which holds the film to the adopted release's
own record.

## Declare the npm packages

A film's `package.json` declares the npm packages the engine runs, `@napi-rs/canvas`, `esbuild`, `puppeteer-core` and `@puppeteer/browsers`, each at the version the engine's own `package.json` names under `dependencies`, the one source of those versions; `filmkit check` names a package the film holds at another version.
