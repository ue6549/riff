# Riff Constitution

This constitution **links to** project authority; it does not copy it. When a link and this text disagree, the linked
document wins and this file is corrected. Lifecycle contract: [`docs/adlc/ADLC.md`](../../docs/adlc/ADLC.md).

## Core Principles

### I. Source and intent are kept separate
Source code and tests state what Riff **does now**. Approved maintainer decisions and contracts state what it is **meant to do**.
Never promote current behavior to the intended contract by default; record the difference (example: B1.15 MVC).
Precedence and evidence labels: [`AGENTS.md`](../../AGENTS.md), [`docs/engineering/constraints.md`](../../docs/engineering/constraints.md)
(FACT / CONTRACT / CONVENTION / OPEN / RISK), KB index [`docs/architecture/INDEX.md`](../../docs/architecture/INDEX.md).
KB entries are evidence written against `7d2acbe`, not runtime proof.

### II. Requirements first
Every change starts with a `spec.md` that has stable IDs (FR-/NFR-/AC-), observable acceptance criteria and explicit scope and
exclusions. Each dimension of the [Requirements Readiness Rubric](../../docs/adlc/requirements-readiness.md) gets an applicability
decision (`APPLICABLE` / `NOT_APPLICABLE` / `DEFERRED` / `CLARIFY`). The agent never invents product decisions; unanswered
consequential questions stay open and visible. Approved baseline contracts cannot be waived by a casual exclusion. iOS is the only
supported native target; Android/Web parity is never assumed.

### III. Human decisions at gates
Humans approve G1 (requirements), G2 (design and test plan), G3 (implementation authorization), G4 (review and acceptance) and G5
(delivery); see [`ADLC.md`](../../docs/adlc/ADLC.md). An agent never advances past a gate on its own, never changes a backlog status or
priority, and stops for any new behavioral, API, default, architecture or threading decision. Git operations (stage, commit, merge,
push, branch deletion) need task-specific authorization ([`AGENTS.md`](../../AGENTS.md), PD-13).

### IV. Progressive disclosure
Read `AGENTS.md`, then only the KB entries, constraints, standards and source spans the task needs (loading matrix:
[`docs/engineering/conventions.md`](../../docs/engineering/conventions.md) section 5). Re-read source changed after `7d2acbe`. Do not
load every document indiscriminately.

### V. Proposed standards stay proposed
The `CS-*` coding standards ([`docs/engineering/standards/`](../../docs/engineering/standards/), register:
[`policy-decisions.md`](../../docs/engineering/policy-decisions.md)) are **PROPOSED** until the maintainer approves rule text. Follow
them for new code, list the applicable rule IDs before editing, name any exception, and do not present them as approved policy or
reformat legacy code to match.

### VI. Compatibility and invariants
Preserve the always-applicable invariants ([`conventions.md`](../../docs/engineering/conventions.md) section 4): consumer sizes are
estimates, slot identity is not item identity (Option A), `LayoutCache` is shared across threads, portable C++ stays UIKit/React-free,
native specs live only in `src/specs/`, no new mutable global state. Public API, defaults and thread-model changes need human
approval and a stated compatibility, migration and fallback story.

### VII. Evidence over assertion
Report, per check: command, source SHA, result, and **run / not run** ([`docs/engineering/validation.md`](../../docs/engineering/validation.md)).
Distinguish known-red baselines from new regressions. Runtime and device behavior is unverified unless it was actually exercised;
never claim a check passed that was not executed. A comprehensive test plan is not executed tests. Statuses: PLANNED,
IMPLEMENTED_NOT_RUN, PASSED, FAILED, BLOCKED, DEFERRED, NOT_APPLICABLE; every deferral has a reason, risk and owner.

### VIII. Small, independently verifiable tasks
Feature-local `tasks.md` items are atomic, traceable to requirements and test-plan entries, and executable by a fresh agent without
re-deriving the architecture. `tasks.md` is **not** a backlog: [`docs/BACKLOG.md`](../../docs/BACKLOG.md) remains the system of record
for project tasks, IDs, priorities and statuses.

## Additional Constraints

- Requirements behavior is defined once, in the [rubric](../../docs/adlc/requirements-readiness.md) (applicability, knowledge sources and evidence labels, questioning, the atomic requirements checklist, contract conflicts), and applied to `specify` and `clarify` by the project preset `riff-requirements` (`.specify/preset-src/riff-requirements/`). This constitution adds only: unanswered consequential questions stay open, never become invented decisions; a conflict with an existing rule is decided by the developer operating the workflow and confirmed by a human at G1 (or G2 for design-only conflicts); `specs/<feature>/checklists/requirements.md` is evidence for G1, not approval; no agent approves or records any approval: G1 and G2 approval are native human gates in the Riff workflows and are recorded only as local git approval tags (ADLC). The standalone `/speckit-checklist` runs after planning and is unchanged.
- Planning (`/speckit-plan`) must not start from a requirements revision that has no valid G1 approval tag, and must produce `test-plan.md` (ADLC G1/G2). **Workflow-enforced for governed runs:** the `riff-g2` workflow verifies G1 before the session, a runtime guard limits the session's writes, and scripts validate the result. A skill run outside the workflow is not governed and relies on the agent and the human operator. The enforcement has been exercised on synthetic fixtures and stub agents, plus live checks of the guard (see adoption notes).
- Every feature has a `test-plan.md` mapping each acceptance criterion to an oracle and verification layer (template and rules:
  [`docs/adlc/ADLC.md`](../../docs/adlc/ADLC.md) G2).
- Plans address threading and ownership, expected failures versus programming errors, diagnostics and their overhead and privacy,
  and compatibility; error signaling respects JS/native boundaries.
- Do not hand-edit generated output (`packages/rn-collection-view/lib/`, codegen output). Stale comments and doc inaccuracies are
  proposed as `DD-nn` rows ([`doc-debt.md`](../../docs/engineering/doc-debt.md)); KB-invalidating changes follow `AGENTS.md`.
- Spec Kit artifacts live in `specs/<feature>/`; durable knowledge goes to the KB, ADRs, `docs/engineering/` or the backlog.

## Governance

This constitution is **proposed, pending maintainer review**, as are the ADLC documents it points to. Amendments need maintainer
approval and a version bump (MAJOR: principle removed or redefined; MINOR: principle or section added; PATCH: wording). Plans and
reviews check compliance with these principles. `AGENTS.md` remains the runtime guidance entry point for all agents.

**Version**: 0.1.3 | **Ratified**: PENDING (maintainer review) | **Last Amended**: 2026-12-22 (PATCH: G1/G2 enforced by native workflows, approval by human gate and git tag; agent-recorded approval removed)
