# riff-requirements (Spec Kit preset)

Project-local preset. Source of truth for the Riff changes to `speckit.specify` and `speckit.clarify` (M1, requirements engineering).
`speckit.specify` uses `strategy: replace`: its text is a trimmed copy of the upstream 1.5.1 procedure with the Riff rules in place. After a Spec Kit
upgrade, read what changed in the upstream original and copy what is useful.
`speckit.clarify` still uses `strategy: wrap` (Part 3 has not reached it): the upstream procedure is embedded unchanged at `{CORE_TEMPLATE}`.
The rubric content lives in `docs/adlc/requirements-readiness.md`, not here.

Install / reinstall (the installed copy under `.specify/presets/` and the generated skills are outputs, never hand-edited):

```bash
specify preset remove riff-requirements        # if installed
specify preset add --dev .specify/preset-src/riff-requirements --priority 5
# `preset add` renders skills for the DEFAULT integration only. Re-render the other integration:
specify integration use cursor-agent && specify integration use claude   # (default stays claude)
# If integration manifests report stale hashes after a preset change (specify/clarify skills), run
#   specify integration upgrade claude --force && specify integration upgrade cursor-agent --force
#   specify integration use cursor-agent && specify integration use claude
# then recompute every manifest hash with a read-only script. Never edit hashes by hand; never run `specify init --here --force`.
specify preset resolve speckit.specify && specify preset resolve speckit.clarify
```

Check in both `.claude/skills` and `.cursor/skills`: `speckit-specify/SKILL.md` contains "This skill runs inside the Riff workflow" and no upstream
"informed guesses" text; `speckit-clarify/SKILL.md` contains "Riff requirements-engineering rules".
`description:` in each command file must match the upstream skill description (a wrapper `description` replaces it).
