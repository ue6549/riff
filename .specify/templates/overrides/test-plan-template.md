# Test Plan: [FEATURE NAME]

**Spec**: [link to spec.md] | **Plan**: [link to plan.md] (approved together) | **Revision of source examined**: [sha] | **Date**: [DATE]

<!-- Every section and field in this form always stays; write `None` when there is nothing. This file plans checking; it is not proof of anything.
     Statuses: PLANNED | IMPLEMENTED_NOT_RUN (the test exists and has not been run for this change) | PASSED | FAILED | BLOCKED | DEFERRED |
     NOT_APPLICABLE. Before the change is built, nothing is PASSED. Say everything once: cite IDs, do not repeat a row. -->

## Part 1: read and approve this

### Coverage Gaps and Risks

<!-- What this plan does not prove. -->

| Gap | Requirement / AC affected | Risk | Owner | Disposition (accepted deferral / blocked by / to be built) |
|---|---|---|---|---|

### Not Verifiable / Manual-Only

[What only a person can check on a device, who does it and how. Reading the code is not proof that it runs.]

### Known-Red Baseline and Verification Limits

[Tests that already fail and affect this change (name each; cite docs/engineering/validation.md and the revision recorded there), and tools that are broken or missing. Or `None`.]

## Part 2: the record

### Verification Matrix

| Test ID | Covers (FR/NFR/AC) | Layer | Oracle (how a wrong result is seen) | Existing test to reuse, or NEW | Setup / data | Expected result | Environment / platform | Automation (automated or manual, and why) | Command or procedure | Status | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TP-001 | AC-001 | Unit | | `path::name` or NEW | | | | | | PLANNED | |

### Does this plan detect a wrong design?

<!-- For each row, the test that would fail, or the gap; if it does not apply, why. -->

| Failure class | Test ID that would detect it (or gap) |
|---|---|
| Correct logic, wrong execution path or wrong instance | |
| Wrong resource selection or default behavior | |
| Interface or contract failure between components (JS, native, spec, codegen) | |
| State, ownership, lifecycle failure | |
| Concurrency, ordering, reentrancy failure | |
| Compatibility, performance or regression of existing callers | |

### Layer Coverage Summary

| Layer | Status | Reason if not planned | Risk of gap | Owner |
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

### Test Infrastructure Prerequisites

[What must exist or be repaired first, with its backlog ID. Or `None`.]

### Baseline runs

<!-- Only runs made while planning, before the change, each marked "baseline, before the change". Nobody writes in this file after it is
     approved: what happens to each planned test is recorded in test-report.md under its test ID. -->

| Test ID | Command / procedure | Source SHA | Environment / device | Result | Observed outcome |
|---|---|---|---|---|---|
