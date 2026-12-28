# riff-design (Spec Kit preset)

Project-local preset. Source of truth for the Riff `speckit.plan` command (M2, design and verification planning).
`strategy: replace`: the command is the upstream 1.5.1 text, trimmed and extended for Riff. After a Spec Kit upgrade, compare it with the new upstream.
It is separate from `riff-requirements` (`specify` and `clarify`); the two touch different commands and do not compose with each other.
Gate-state rules live in `docs/adlc/ADLC.md` ("Gate state and approval records"); the plan and test-plan forms live in
`.specify/templates/overrides/{plan,test-plan}-template.md`. The preflight and the checks on the result are the workflow's scripts.

Install / reinstall (installed copy under `.specify/presets/` and generated skills are outputs, never hand-edited):

```bash
specify preset remove riff-design              # if installed
specify preset add --dev .specify/preset-src/riff-design --priority 6
# `preset add` renders skills for the DEFAULT integration only. Re-render the other integration:
specify integration use cursor-agent && specify integration use claude   # (default stays claude)
# Stale manifest hashes after a preset change: see .specify/preset-src/riff-requirements/README.md (never edit hashes by hand).
specify preset resolve speckit.plan
```

Check `.claude/skills/speckit-plan/SKILL.md` and `.cursor/skills/speckit-plan/SKILL.md` contain "try to break your own plan".
`description:` in the command file must match the upstream skill description (this file's `description` replaces it).
