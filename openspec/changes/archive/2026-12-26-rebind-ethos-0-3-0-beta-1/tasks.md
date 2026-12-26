## 1. Pin and shared rule

- [x] 1.1 Move
      (2026-12-26: `mise lock` wrote `lockfile_version = 3` over 25 targets; the ETHOS entry names 0.3.0-beta.1 for linux-arm64, linux-arm64-musl, linux-x64, linux-x64-musl and macos-arm64 with checksums `729af4f6…`, `729af4f6…`, `a8ae0f5e…`, `a8ae0f5e…` and `9ac841d7…`, equal to the release's `SHA256SUMS`; `mise lock --check --json` reports 25 targets with no problem; `mise install --locked` completed 7 of 7 tools.) `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.2.0 to
      0.3.0-beta.1 and regenerate `.config/mise/mise.lock` with native `mise lock`; done when the
      lock holds 0.3.0-beta.1 for the five declared platforms with checksums equal to the
      release's `SHA256SUMS` and `mise lock --check --json` reports no problem.
- [x] 1.2 Move
      (2026-12-26: `config.toml` names node 26.15.1, python 3.14.11, uv 0.14.0 and Vale 3.33.1; `mise lock --check --json` passes; `mise install --locked` installed Vale 3.33.1.) the third-party tools to their latest stable releases admitted by the 24-hour age;
      done when `mise lock --check --json` passes and `mise install --locked` installs the locked
      set.
- [x] 1.3 Update
      (2026-12-26: `package.json` and `package-lock.json` name `puppeteer-core` 26.3.0, `@puppeteer/browsers` 3.3.3 and `prettier` 3.10.3; `uv lock --upgrade` moved 16 packages; `python -m filmkit.released` rewrote `src/filmkit/released.json` (npm 5, python 53); `npm ls --all --include=dev` and `uv lock --python 3.14 --check --offline` pass.) the npm dependencies and `uv.lock`; done when `package-lock.json` and `uv.lock`
      name the new versions, `npm ls --all` and `uv lock --python 3.14 --check --offline` pass.
- [x] 1.4 Apply
      (2026-12-26: `ethos lane repair-paradigm --apply` reported `pass repaired` and inserted the shared derived-measures rule after the two existing design rules in `openspec/config.yaml`; readiness and status under 0.3.0-beta.1 report no required gap.) `ethos lane repair-paradigm --apply` so `openspec/config.yaml` carries the new
      shared design rule on derived measures and protected outcomes; done when the paradigm
      report has no required gap and `openspec/config.yaml` carries the rule in its design rules.
- [x] 1.5 Rebind
      (2026-12-26: `ethos hook install --root <lane> --runtime <0.3.0-beta.1 runtime> --reason …` selected digest `afc4dcbfc88c333a…` and wrote the successor receipt `0.2.0.json`; `ethos --version` reads `ethos 0.3.0-beta.1 (0.3.0b1; c007b0881fd4; OpenSpec 2.3.0)`.) the repository runtime to 0.3.0-beta.1 with `ethos hook install` and record the
      rollback digest; done when `ethos status --json` reports 0.3.0-beta.1 with no required gap.
- [x] 1.6 Record
      (2026-12-26: `[Unreleased]` `Changed` has a bullet naming the ETHOS pin 0.3.0-beta.1, the tool moves, npm, `uv.lock`, the release record and the derived-measures rule; `npm run format:markdown:check` and `ethos lane format --check --json` pass.) the move under `Unreleased` in `CHANGELOG.md`; done when
      `npm run format:markdown:check` passes.

## 2. Verification

- [x] 2.1 Check
      (2026-12-26 on commit `e1bc37c4`: `mise run check` passed under host-admission ticket `01798275339045587000-51663`, admitted 17:12:14, released 17:17:27, exit 0, 3871 pytest tests passed in 274.52 s; `ethos prove --readiness --execute` passed with no required gap.) the repository on 0.3.0-beta.1; done when `mise run check` passes and
      `ethos prove --readiness --execute` passes.
