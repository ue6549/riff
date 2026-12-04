# Riff: Claude Code adapter

Shared instructions live in `AGENTS.md` and are imported here (Claude Code expands `@path` imports when it loads this file):

@AGENTS.md

If the import above did not load (check `/memory`), read `AGENTS.md` at the repository root before doing anything else.

Claude-specific notes only:

- Coding standards are **proposed, pending maintainer review**; entry point `docs/engineering/conventions.md`. Load only the standards
  the task needs (see `AGENTS.md`). Do not present proposed rules as approved.
- Machine-local auto-memory for this project: `~/.claude/projects/-Users-rajatgupta-Dev-rn-new-arch-pocs-collection-view/memory/MEMORY.md`.
  Memory is context, not a source of truth; the KB and `docs/engineering/` win on conflict.
- The old session rituals of this file (check out `main` and pull, merge and push, delete branches, write handoff files) are
  **retired by maintainer decision** (`docs/engineering/policy-decisions.md` PD-13). Do not restore them. The old text is in git
  history at `a9d8151`; its pointers to `ethereal-seeking-willow.md`, `docs/wip/PLAN.md`, `docs/wip/ARCHITECTURE.md` and
  `docs/ContextExchange/` were stale (files moved to `docs/archive/`).
