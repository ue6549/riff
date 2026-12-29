# riff-delivery preset (source)

Replaces the upstream text of `speckit.tasks` and `speckit.analyze` for the governed G3 stage (`strategy: replace`). After a Spec Kit upgrade, compare them with the new upstream. Edit here; regenerate the effective skills through the Spec Kit CLI as described in `docs/adlc/adoption-notes.md` (section B): `specify preset remove riff-delivery`, `specify preset add --dev .specify/preset-src/riff-delivery --priority 7`, then the integration upgrade and `integration use` steps for every integration. Never edit the generated `SKILL.md` files by hand.
