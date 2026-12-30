## 1. Refresh the supply

- [ ] 1.1 Run `uv lock --upgrade` in the lane and confirm `uv.lock` moves only the five listed packages; done when `git diff --stat` shows `uv.lock` only.
- [ ] 1.2 Set vale to 3.33.2 in `.config/mise/config.toml` and run `mise lock`; done when `mise.lock` records 3.33.2 and no other tool moves.
- [ ] 1.3 Run the repository's check command and proof as its governance declares; done when the checks pass on the lane head.
