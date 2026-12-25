# Design notes (living; written for continuity). Scope source: maintainer's scope prompt (entered 2026-12-23 via the question tool) + task breakdown T01-T15.

## Decisions taken (from scope prompt)
- Pipeline through G3 in one cycle: Specify/Clarify/Plan skill improvements, Tasks, Analyze, G3, riff-g3, composed riff-sdd with automatic feedback routing, automated regression suite. Engineering quality evaluation (ADLC-03) stays pending. No Implement/Converge, no Spec Kit upgrade, no harness redesign, no commit/stage/push.
- Backlog updates (docs/BACKLOG.md): ADLC-01 accept baseline with documented limits; ADLC-02 improvements done now; ADLC-03 pending; ADLC-04 Tasks/Analyze/G3 now; ADLC-06 G3 now, G4/G5 later; ADLC-07 auto continuation and loops now, 5-question cap deferred; ADLC-08 recovery and run/session id display, auto exit deferred; ADLC-14 evidence labels now; ADLC-20 minimal local web demo -> P0 after G3, dependency changed; ADLC-25 fast regression + focused live checks now; ADLC-29 wording now; new P0 item for deterministic/simulated workflow regression testing (distinct from ADLC-03).

## Architecture decisions (mine; to verify in T10 and record)
- G3 = existing approval mechanism extended: gate `g3` requires `g2`; artifacts and watch set: `tasks.md`, `analysis.md`.
- Stages `tasks` (writes only tasks.md) and `analyze` (writes only analysis.md; never edits upstream).
- Feedback records, same shape as RF: `TF-nn` in tasks.md (Tasks to requirements or design), `AF-nn` in analysis.md (Analyze; severity MATERIAL|ADVISORY; responsible stage requirements|design|verification|tasks). `Status: OPEN | RESOLVED (...)`. Raiser closes its own entries on re-entry (Plan: RF, Tasks: TF, Analyze: AF; analysis.md is revised cumulatively so ids persist).
- Answer record for requirements feedback generalised: `- RF|TF|AF-nn answered: ...` in spec Clarifications; G1 approval blocked while any OPEN requirements-responsible entry lacks it.
- Routing: earliest affected stage: requirements -> G1 (Clarify); design and verification -> G2 (Plan); tasks -> Tasks. Downstream approvals invalidated by the existing supersede cascade (G1 invalidates G2 and G3; G2 invalidates G3; G3 only itself).
- Stale-analysis protection: when the analyze session ends, the launcher side (post-session, outside agent write scope) records `.git/riff/analysis/<feature>.json` with git blob ids of every analysed input and of analysis.md; G3 entry check and approve compare to current files.
- Engineering outcomes that are not tool failures (blocked, draft) end the stage workflow as `completed` with an `outcome` output; failures and rejections still fail. The composed riff-sdd loops on a dispatcher output.
