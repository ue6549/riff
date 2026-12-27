# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/[###-feature-name]/spec.md` (G1 must be approved before planning; the workflow verifies this)

**Verification plan**: [test-plan.md](test-plan.md) (covered by this plan's G2 Record). **Evidence**: [research.md](research.md) when it exists.

<!--
  RIFF OVERRIDE of the Spec Kit core plan-template (project-local). Persona: software architect documenting the selected design.
  Lifecycle: docs/adlc/ADLC.md. Full procedure: the /speckit-plan skill (preset riff-design). This comment is the short form.
  - Never edit spec.md or checklists/. Requirements problems go under "Requirements Feedback" (any OPEN entry makes the outcome BLOCKED).
  - Keep the plan short and proportional. Evidence, alternatives and long reasoning go in research.md; cite them by ID here, do not repeat them.
    Fill a section only if the change affects it; otherwise one line: "Not affected: <reason>".
  - Label each non-trivial claim with the rubric labels (docs/adlc/requirements-readiness.md section 3): SRC (`file:lines @ sha`), DOC, TEST, PROVIDER,
    APPROVED, EXT-DOC, REC, ASSUMED, OPEN. Design choices are `REC` (proposed) until a human approves the plan at G2. Do not decide product behavior,
    public API, defaults, architecture or thread model: those are Human Decisions.
  - MANDATORY ARTIFACT: test-plan.md. No quickstart.md: verification lives there.
  - There is no approval field. G2 approval is a native workflow gate and a git tag; the agent never records it.
  - Writing: docs/adlc/ADLC.md#writing-standard-for-sdd-artifacts (plain active English; readable text next to every ID).
  - Re-entry: revise affected sections in place; never regenerate this file. Record material decision changes in Revision History.
  - Replace every [bracketed placeholder]. A script rejects a plan that still contains one.
-->

## Summary

[Primary requirement (FR/AC IDs) and the chosen approach in a few sentences. Mark proposals as PROPOSED until G2.]

## Requirements Traceability

| Requirement (FR/NFR/AC) | Design element (section / component) | Test IDs (test-plan.md) | Notes |
|---|---|---|---|

## Technical Context

[Languages and runtimes touched, the constraints that bound the design (`constraints.md`, spec NFRs), applicable `CS-*` IDs (PROPOSED), known-red baseline. Keep to what the design depends on.]

## Assumptions Relied On

*Every spec assumption (A-nn) and every technical assumption the design depends on: a resource's identity or selection, a default, who calls what, ownership, threading, whether a mechanism is on the intended path. An approved spec does not prove its technical assumptions. Status: Verified (evidence), Challenged (what the source shows instead; then an RF-nn, HD-nn or a design decision), or Unverified (then it blocks: see Outcome rules in the plan skill). A material question is never deferred to implementation.*

| ID | Assumption (source: spec A-nn or design) | Status | Evidence (research row E-nn or `file:lines @ sha`) and consequence |
|---|---|---|---|

## Affected Modules and Boundaries

[Per area: TypeScript/React, C++ (LayoutCache, engines, ShadowNodes), Objective-C++/UIKit, JS-native boundary (JSI/Fabric/spec/codegen). "Not affected" where true. For each affected path give the **actual execution path** (entry point, callers, control and data flow, state changes, consumers; instance creation, selection, registration, population and destruction; build conditions and flags) with evidence in research.md. Say which existing mechanism the design reuses and why it is on this path.]

## Design Decisions

*Proposed (`REC`) until a human approves the plan at G2. One line of reason and a pointer to the evidence (research.md row or source span). Do not invent alternatives; name the rejected ones that matter.*

| ID | Decision (readable summary) | Reason, evidence, rejected alternatives | Status: PROPOSED / HUMAN-DECIDED (who, when) / WITHDRAWN (why; kept as history) | Requirements served |
|---|---|---|---|---|

## Implementation Design

*Concrete enough that a fresh, less capable executor can implement it without re-deriving the architecture or making a consequential decision. Proportional: a small change needs a few rows. Write `Not affected: <reason>` once instead of padding.*

| File | Class / function / interface | Add / change / remove | What changes and why (cite D-nn) |
|---|---|---|---|

[The selected approach in a few sentences. Interface contracts: signature, inputs, defaults, returns, failure and error behavior. Algorithm or pseudocode where the logic is not obvious. Data structures and state transitions. Instance selection and ownership. Integration across each affected boundary, and the order of implementation with dependencies (what must exist before what). Compatibility and regression risks for existing callers.]

## Cross-Cutting Design

*One row per concern this change affects. Write "Not affected: <reason>" for the rest, or leave a concern out if the spec's Readiness table marks that area `not applicable`.*

| Concern | Design (what changes and why it is safe) | Verified by (TP-nn) |
|---|---|---|
| Concurrency, ownership, lifecycle (LayoutCache is shared across threads; thread affinity; cancellation; stale callbacks) | | |
| Failure and error model; debug-time assertions | | |
| Diagnostics, logging, telemetry (or "no new instrumentation", with reason) | | |
| Performance and resources (measured how; unmeasured claims marked unverified) | | |
| Compatibility, migration, fallback, rollout (public API, defaults, flags, revert) | | |
| Accessibility and lifecycle | | |

## Human Decisions Required

*Anything that changes behavior, public API, defaults, architecture or thread model, plus trade-offs the spec leaves open. Options and consequences; no recommendation presented as a decision. Status: `OPEN`, or `DECIDED (who, date)`.*

| ID | Question | Options | Impact | Needed by | Status |
|---|---|---|---|---|---|

## Risks and Open Questions

[Technical questions `TQ-nn` (say whether each blocks the design), risks, new COQ-nn/RV-nn or backlog proposals. Do not guess; do not record a planned runtime check as executed.]

## Requirements Feedback (for the G1 workflow)

[`spec.md` is not edited from here. One entry per gap, conflict or recommended change; write "None found" if none. Any OPEN entry makes the outcome BLOCKED. The G1 workflow finds OPEN entries by itself and asks the developer; planning marks an entry RESOLVED when it re-enters after the spec changed. Format:]

None found

<!-- Example entry (delete the comment markers only when you have a real entry):

### RF-01: [readable title]
- **Status**: OPEN | RESOLVED (<date>: what the revised spec now says)
- **Affects**: [FR/NFR/AC IDs with a short description]
- **Finding**: [what is missing, ambiguous or in conflict]
- **Evidence**: [label + source reference, or spec text]
- **Why it matters for the design**: [what changes in the design or test oracle depending on the answer]
- **Question or decision needed**: [one specific question for the developer]
-->

## Project Structure

```text
specs/[###-feature]/
├── spec.md              # requirements (G1)
├── plan.md              # this file; owns the G2 Record
├── test-plan.md         # MANDATORY verification plan, covered by G2
├── research.md          # optional: investigator's evidence record
├── data-model.md        # optional: only for new entities or state
├── contracts/           # optional: only for new or changed public interfaces
├── checklists/          # requirements checklist (G1)
└── tasks.md             # /speckit-tasks (feature-local; NOT the project backlog)
```

Source files this change touches (Riff layout: `packages/rn-collection-view/{src,cpp,ios,example}`):

```text
[concrete paths]
```

## G2 Record

<!-- Script-checked against the artifacts. The agent assesses readiness; it never records approval. -->

- **Readiness result**: [DRAFT — NEEDS REVIEW | BLOCKED — REQUIREMENTS CLARIFICATION | READY FOR G2 REVIEW]. Reasons: [...]
- **Verification plan**: [test-plan.md: every applicable FR/NFR/AC mapped, gaps and deferrals owned: yes/no]
- **Open blockers**: [OPEN RF-nn; OPEN HD-nn; blocking TQ-nn; or exactly `none`]
- **Awaiting G2 decision**: [PROPOSED design decisions; accepted risks and deferrals]

## Revision History

*One line per material change after the first draft: date, what changed, why, and who asked (developer feedback, new evidence, revised spec). Formatting-only edits are not listed. Withdrawn decisions also stay in the Design Decisions table.*

| Date | Change | Reason |
|---|---|---|
