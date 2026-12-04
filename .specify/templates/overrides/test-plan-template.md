# Test Plan: [FEATURE NAME]

**Spec**: [link to spec.md] | **Plan**: [link to plan.md] | **Revision of source examined**: [sha] | **Date**: [DATE]

<!--
  RIFF template (project-local; no core equivalent). Mandatory for every change, at proportionate size (docs/adlc/ADLC.md G2).
  A comprehensive plan is NOT comprehensive execution. Never record a test as PASSED unless it was run, with evidence.
  First-milestone minimum: feasible Unit + Integration + Manual verification. Every other layer must still appear with a status,
  reason and owner.
  Statuses: PLANNED | IMPLEMENTED_NOT_RUN | PASSED | FAILED | BLOCKED | DEFERRED | NOT_APPLICABLE.
  Known-red baselines: docs/engineering/validation.md (name them; do not count them as regressions or as passes).
-->

## Verification Matrix (every AC maps to at least one row)

| Test ID | Covers (FR/NFR/AC) | Layer | Oracle (how a wrong result is recognized) | Setup / data | Expected result | Environment / platform | Automation | Status | Owner | Evidence ref |
|---|---|---|---|---|---|---|---|---|---|---|
| TP-001 | AC-001 | Unit | | | | | | PLANNED | | |

Layers: Unit · Integration · Contract (JS↔native/spec/codegen) · Manual/UAT · E2E · Device/runtime · Accessibility · Performance/resource · Failure injection · Logging/telemetry verification.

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

| Requirement / AC | Test IDs | Gap? |
|---|---|---|

## Test Infrastructure Prerequisites

[e.g. harness that must exist or be repaired first, with its backlog ID; known-red baseline and its effect on this change]

## Execution Log *(filled during implementation/verification; empty at G2)*

| Test ID | Command / procedure | Source SHA | Environment / device | Result | Observed outcome |
|---|---|---|---|---|---|

## Not Verifiable / Manual-Only

[Behavior that can only be checked on device by a human; who and how. Static trace or code review is not runtime proof.]
