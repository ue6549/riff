# Test Plan: [FEATURE NAME]

**Spec**: [link to spec.md] | **Plan**: [link to plan.md] (its G2 Record covers this plan; approval is a workflow gate and a git tag) | **Revision of source examined**: [sha] | **Date**: [DATE]

<!--
  Persona: test architect defining verification methods, scenarios and evidence.
  Writing: follow docs/adlc/ADLC.md#writing-standard-for-sdd-artifacts (plain active English; a readable description next to every ID).
  RIFF template (project-local; no core equivalent). Output of /speckit-plan; mandatory for every change, at proportionate size
  (docs/adlc/ADLC.md G2). There is no separate approval: the G2 gate covers this file together with plan.md.
  This file PLANS verification. It is not evidence. A comprehensive plan is NOT comprehensive execution. Never record a test as
  PASSED unless it was run, with evidence in the Execution Log. At G2 every Status is PLANNED, IMPLEMENTED_NOT_RUN (the test already
  exists and has not been run for this change), BLOCKED, DEFERRED or NOT_APPLICABLE.
  First-milestone minimum: feasible Unit + Integration + Manual verification; every other layer still appears with status, reason, owner.
  Proportional: a small change gets a handful of rows. Do not add rows to fill layers; use the Layer Coverage Summary for N/A.
  Statuses: PLANNED | IMPLEMENTED_NOT_RUN | PASSED | FAILED | BLOCKED | DEFERRED | NOT_APPLICABLE.
  Known-red baselines: docs/engineering/validation.md (name them; never count them as regressions or passes).
  Reuse first: search existing tests for the touched logic and cite them; add a new test only for behavior no existing test oracle covers.
-->

## Verification Matrix (every FR/NFR/AC maps to at least one row)

| Test ID | Covers (FR/NFR/AC) | Layer | Oracle (how a wrong result is recognized) | Existing test to reuse, or NEW | Setup / data | Expected result | Environment / platform | Automation (automated / manual, and why) | Command or procedure | Status | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TP-001 | AC-001 | Unit | | `path::name` or NEW | | | | | | PLANNED | |

Layers: Unit · Integration · Contract (JS↔native/spec/codegen) · Manual/UAT · E2E · Device/runtime · Accessibility · Performance/resource · Failure injection · Logging/telemetry verification. An oracle is an observable expected value or state (not "works correctly"); a performance row needs a measurable target from the spec or `OPEN`.

## Does this plan detect a wrong design? (challenge the plan)

*Local logic can be correct and still be connected to the wrong execution path or instance. For each failure class below, name the test that would fail, or record the gap in Coverage Gaps (and, if it exposes a requirements or design gap, return it to that stage before G2 approval). Not applicable: say why.*

| Failure class | Test ID that would detect it (or gap) |
|---|---|
| Correct logic, wrong execution path or wrong instance | |
| Wrong resource selection or default behavior | |
| Interface or contract failure between components (JS, native, spec, codegen) | |
| State, ownership, lifecycle failure | |
| Concurrency, ordering, reentrancy failure | |
| Compatibility, performance or regression of existing callers | |

## Layer Coverage Summary

| Layer | Status | Reason if not PLANNED/active | Risk of gap | Owner |
|---|---|---|---|---|
| Unit | | | | |
| Integration | | | | |
| Contract | | | | |
| Manual/UAT | | | | |
| E2E | | | | |
| Device/runtime | | | | |
| Accessibility | | | | |
| Performance/resource | | | | |
| Failure injection | | | | |
| Logging/telemetry verification | | | | |

## Requirement → Test Traceability

| Requirement / AC | Test IDs | Gap? (none / described in Coverage Gaps) |
|---|---|---|

## Known-Red Baseline and Verification Limits

[Pre-existing failures that affect this change (name each; cite docs/engineering/validation.md and the revision it was recorded at), harness or toolchain that is broken or missing, and what cannot be verified here (for example runtime/device behavior). "None relevant" if so.]

## Coverage Gaps and Risks

| Gap | Requirement / AC affected | Risk | Owner | Disposition (accepted deferral / blocked by / to be built) |
|---|---|---|---|---|

## Test Infrastructure Prerequisites

[Harness that must exist or be repaired first, with its backlog ID. "None" if none.]

## Execution Log *(filled during implementation/verification; empty at G2. Recording results does not reopen G2)*

| Test ID | Command / procedure | Source SHA | Environment / device | Result | Observed outcome |
|---|---|---|---|---|---|

## Not Verifiable / Manual-Only

[Behavior that can only be checked on device by a human; who and how. Static trace or code review is not runtime proof.]
