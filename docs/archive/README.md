# Archive: historical, not authoritative

Everything in this folder is a historical record: earlier designs, plans, investigations and session handoffs. It is
kept intact (moved from `docs/wip/` on 2026-11-20 with `git mv`, so `git log --follow` shows its history) and is
**not authoritative for the current implementation**. Do not cite it as current behaviour; confirm against the source
and the current documents below.

Current documents: [README](../../README.md) · [architecture KB](../architecture/INDEX.md) ·
[engineering](../engineering/conventions.md) · [constraints](../engineering/constraints.md) ·
[validation](../engineering/validation.md) · [decisions](../adr/README.md).

Links inside archived files are left as written; a few were already broken before the move
([doc-debt DD-21](../engineering/doc-debt.md)).

## Index

| Document | Purpose | Status | Use instead |
|---|---|---|---|
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Architecture overview, Fabric learnings, decision log | **Historical.** Self-declared as lagging the code; its "no recycling pool" decision is superseded | [KB `INDEX.md`](../architecture/INDEX.md); [decision status](../adr/README.md) |
| [`REQUIREMENTS.md`](REQUIREMENTS.md) | Original requirements specification | **Historical.** Describes a cross-platform target; only iOS is implemented (`CF-037`) | README "Support"; [constraints](../engineering/constraints.md) |
| [`PLAN.md`](PLAN.md) | Milestone plan; record of completed milestones | **Historical** | Product backlog: [`../wip/BACKLOG.md`](../wip/BACKLOG.md) (requires validation) |
| [`L2_PLAN.md`](L2_PLAN.md) | ListDemo expansion plan | **Historical** | — |
| [`BENCHMARKS.md`](BENCHMARKS.md) | Riff vs FlashList measurements, iPhone 15 Pro | **Historical results** at their recording date; not re-run | — |
| [`README-internal.md`](README-internal.md) | Earlier internal README | **Superseded** | [README](../../README.md) |
| [`session_riff_handout.md`](session_riff_handout.md), [`session_riff_sneak_peek.md`](session_riff_sneak_peek.md) | Engineer training session material (2026-06) | **Historical** (point-in-time teaching material) | [KB](../architecture/INDEX.md) |
| [`archived-plans/`](archived-plans/) | `cursor-plan.md`, `ethereal-seeking-willow.md`, `PERF-PLAN.md`, `perf-opti-claude.md` | **Historical** (already archived before 2026-11) | — |
| [`ContextExchange/`](ContextExchange/) | 15 session handoff notes (2026-03 to 2026-05), including the B1.1 injection handoff | **Historical.** The B1.1 injection it describes was reverted in `44f3014` (`KB-062`) | KB entries cited in each topic |
