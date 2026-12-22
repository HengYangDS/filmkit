## 1. Pin and declaration

- [ ] 1.1 Raise the ETHOS pin in `.config/mise/config.toml` from `0.2.0-beta.15` to
      `0.2.0-beta.18` and regenerate `.config/mise/mise.lock` with a full `mise lock`. Done when
      each ETHOS entry names a beta.18 archive with `provenance = "github-attestations"`, every
      other entry keeps its version and checksum, and `mise lock --check` exits 0.
- [ ] 1.2 Declare `modules = ["src/filmkit/surface.py", "src/filmkit/surface.mjs"]` under `[screen]`
      in `.ethos/profile.toml`. Done when `mise install --locked` installs 0.2.0-beta.18 and the
      paradigm scan reports no `screen-output` or `structured-logging` gap on the lane.
- [ ] 1.3 Update the `screen-surface` specification: the requirement states the declaration and
      the scan scenario drops the deferral. Done when `openspec validate --strict` passes on the
      Change.
- [ ] 1.4 Record the pin and the declaration under `Changed` in the Changelog's `Unreleased`
      section. Done when `npm run format:markdown:check` passes.
- [ ] 1.5 Run `mise run check` on the lane head. Done when it passes.

## Workflow follow-up

- Archive this Change and prove the archived head once under one host ticket; land, close out,
  publish `dev` and `main`, read the hosted run back, and retire the lane.
