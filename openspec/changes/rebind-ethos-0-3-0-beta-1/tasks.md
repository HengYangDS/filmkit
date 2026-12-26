## 1. Pin and shared rule

- [ ] 1.1 Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.2.0 to
      0.3.0-beta.1 and regenerate `.config/mise/mise.lock` with native `mise lock`; done when the
      lock holds 0.3.0-beta.1 for the five declared platforms with checksums equal to the
      release's `SHA256SUMS` and `mise lock --check --json` reports no problem.
- [ ] 1.2 Move the third-party tools to their latest stable releases admitted by the 24-hour age;
      done when `mise lock --check --json` passes and `mise install --locked` installs the locked
      set.
- [ ] 1.3 Update the npm dependencies and `uv.lock`; done when `package-lock.json` and `uv.lock`
      name the new versions, `npm ls --all` and `uv lock --python 3.14 --check --offline` pass.
- [ ] 1.4 Apply `ethos lane repair-paradigm --apply` so `openspec/config.yaml` carries the new
      shared design rule on derived measures and protected outcomes; done when the paradigm
      report has no required gap and `openspec/config.yaml` carries the rule in its design rules.
- [ ] 1.5 Rebind the repository runtime to 0.3.0-beta.1 with `ethos hook install` and record the
      rollback digest; done when `ethos status --json` reports 0.3.0-beta.1 with no required gap.
- [ ] 1.6 Record the move under `Unreleased` in `CHANGELOG.md`; done when
      `npm run format:markdown:check` passes.

## 2. Verification

- [ ] 2.1 Check the repository on 0.3.0-beta.1; done when `mise run check` passes and
      `ethos prove --readiness --execute` passes.
