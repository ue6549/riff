# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [spec.md](spec.md)

**Verification plan**: [test-plan.md](test-plan.md) (approved together with this plan). **Evidence**: [research.md](research.md), or `None`

<!-- Every section and field in this form always stays. If there is nothing to write, write `None`; for a part of the design the change does not
     touch, write `Not affected: <reason>`. Never delete one and never leave it blank. Replace every [bracketed placeholder].
     Say everything once. Part 1 is what the developer approves and what Tasks must follow. Part 2 is the record behind it: it adds detail and
     never restates Part 1. Evidence lives in research.md and tests in test-plan.md: cite their IDs. If the two parts disagree, Part 1 wins,
     and the disagreement is a mistake to fix. -->

## Part 1: read and approve this

### Needs your attention

<!-- One list for the plan and the test plan. -->

- [What it is]. Why it matters: [...]. You can: [...].

### Summary

[What will change and how, in a few plain sentences, naming the requirements. Explain technical words.]

### Human Decisions Required

<!-- Choices that are a person's to make. Status: OPEN | DECIDED (<YYYY-MM-DD>, <name>: <what was chosen>) | WITHDRAWN (why). -->

| ID | Question | Options and what each costs | Impact | Needed by | Status |
|---|---|---|---|---|---|

### Design Decisions

<!-- What you propose; approving the plan accepts it. Status: PROPOSED | HUMAN-DECIDED (<name>, <YYYY-MM-DD>) | WITHDRAWN (why; the row stays). -->

| ID | Decision (readable summary) | Reason, evidence, rejected alternatives (one line) | Status | Requirements served |
|---|---|---|---|---|

### Assumptions Relied On

<!-- Only what the code, a test or official documentation must prove. Do not repeat a spec assumption that is the developer's decision; if it rests
     on a fact about the code, list that fact.
     Status: Verified | Challenged | Unverified. Verified counts only when the evidence column says what proves it: a research row E-nn,
     `file:lines @ sha`, a test file or an ADR. A research row counts only if it rests on code that was read, a test that ran, an approved
     decision (for what was decided) or official platform documentation. A knowledge base entry alone proves nothing. -->

| ID | Assumption (source: spec A-nnn or design) | Status | Evidence, and what follows if it is false |
|---|---|---|---|

### Rule Breaks (Complexity Tracking)

<!-- Only when the design breaks the constitution or a constraint. Each break is also a Human Decision above. -->

| Rule broken | Why the break is needed | Simpler option rejected, and why | Human decision (HD-nn) |
|---|---|---|---|

### Risks and Open Questions

[Risks the developer accepts by approving, technical questions `TQ-nn` (say whether each blocks the design), proposed `COQ-nn`, `RV-nn` or backlog entries. Or `None`.]

### G2 Record

- **Readiness result**: [DRAFT — NEEDS REVIEW | BLOCKED — REQUIREMENTS CLARIFICATION | READY FOR G2 REVIEW]. Reasons: [...]
- **Verification plan**: [every requirement mapped in test-plan.md: yes or no; its gaps by ID, or None]
- **Open blockers**: [OPEN RF-nn; OPEN HD-nn; blocking TQ-nn; or exactly `none`]
- **Awaiting G2 decision**: [IDs of proposed decisions and accepted gaps, or None]

<!-- The script checks these against the plan. Approval is a workflow step and a git tag, never a line in this file. -->

## Part 2: the record

### Requirements Traceability

| Requirement (FR/NFR/AC) | Design element (section or component) | Test IDs (test-plan.md) | Notes |
|---|---|---|---|

### Technical Context

[Languages and runtimes touched, the constraints and `CS-*` rules (proposed) that bound the design, known failing tests. Only what the design depends on.]

### Constitution Check

| Rule (constitution principle or constraint) | Before design | After design |
|---|---|---|

### Affected Modules and Boundaries

[Per area (TypeScript/React, C++, Objective-C++/UIKit, the JavaScript-to-native boundary): the path the code really takes and what is reused.]

### Implementation Design

<!-- Enough that a fresh, less capable engineer can implement it without a consequential new decision. Where they apply: the exact files,
     classes, functions and interfaces; what is added, changed and removed; the chosen approach; interface contracts (inputs, defaults, returns,
     failure and error behavior); algorithm or pseudocode where the logic is not obvious; data structures, how an instance is chosen, state
     changes and ownership; threading and lifecycle; how each boundary is joined; compatibility and risk for existing callers; the order of
     work and what must exist before what. -->

| File | Class / function / interface | Add / change / remove | What changes and why (cite D-nn) |
|---|---|---|---|

### Cross-Cutting Design

| Concern | Design (what changes and why it is safe) | Verified by (TP-nnn) |
|---|---|---|
| Concurrency, ownership, lifecycle (shared state across threads; thread affinity; cancellation; stale callbacks) | | |
| Failure and error model; debug-time assertions | | |
| Diagnostics, logging, telemetry | | |
| Performance and resources (how measured; unmeasured claims marked as not verified) | | |
| Compatibility, migration, fallback, rollout (public API, defaults, flags, revert) | | |
| Accessibility | | |

### Requirements Feedback (for the G1 workflow)

<!-- `spec.md` is never edited from here. One entry for each gap or conflict; an OPEN entry blocks the plan, and the G1 workflow finds it by itself.
     ### RF-01: [readable title]
     - **Status**: OPEN | RESOLVED (<YYYY-MM-DD>, <who>: what the spec now says)
     - **Affects**: [requirement IDs with a short description]
     - **Finding**: [what is missing, unclear or in conflict]
     - **Evidence**: [label and source, or spec text]
     - **Why it matters for the design**: [what changes depending on the answer]
     - **Question or decision needed**: [one specific question] -->

None found

### Project Structure

[The files of this feature that exist, and the source files the change touches.]

### Revision History

<!-- One line for each material change after the first draft. -->

| Date | Change | Reason |
|---|---|---|
