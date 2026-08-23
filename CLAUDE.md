# sales-pipeline — scope for Claude Code

This is a live-workshop demo repo. When working autonomously (Ralph
loop or `/goal`), stay inside these boundaries:

- Only edit files under `pipeline/`, `checks/`, `monitoring/`, and
  `data/analytics/`. Everything under `data/raw/` and `data/customers.csv`
  is fixture data — you may *move* files within `data/raw/` (e.g. to
  archive them) but never edit their contents.
- Never edit `tasks.json`'s `description` or `verify` fields — only the
  `passes` boolean, and only right after you've actually run that
  task's verify command yourself and watched it succeed.
- No network access is needed for this task and none should be used.
- No destructive shell commands (`rm -rf`, `git reset --hard`, force
  pushes). If something needs removing, `git rm` a specific tracked
  file, or leave it for the human operator.
- `python checks/quality_checks.py`, run from the repo root, is the
  only source of truth for "is this fixed" — trust it over your own
  read of the code.
