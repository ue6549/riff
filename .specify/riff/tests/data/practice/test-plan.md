# Test Plan: Cached item count

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Revision of source examined**: @SHA@

## Verification Matrix (every FR/NFR/AC maps to at least one row)

| Test ID | Covers | Layer | Oracle | Existing test to reuse, or NEW | Setup / data | Expected result | Environment | Automation | Command or procedure | Status | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TP-001 | AC-001, FR-001 | Unit | `count('a')` returns 3, not the total of 4, and `items` is unchanged | NEW in `packages/lib/test/cache.test.js` | add 3 items to section `a` and 1 to section `b` | 3 | Node 18+ | automated | `node --test packages/lib/test/cache.test.js` | PLANNED | developer |
| TP-002 | AC-002, FR-002 | Unit | `count` of an unused name is 0 and no section is created | NEW in `packages/lib/test/cache.test.js` | empty cache | 0 | Node 18+ | automated | `node --test packages/lib/test/cache.test.js` | PLANNED | developer |

## Does this plan detect a wrong design? (challenge the plan)

| Failure class | Test ID that would detect it (or gap) |
|---|---|
| Correct logic, wrong execution path or wrong instance | TP-001 (reads what `add` stored on the same object; the item in `b` catches a count that totals every section) |
| Wrong resource selection or default behavior | TP-002 (unused name) |
| Interface or contract failure between components | not applicable: one module |
| State, ownership, lifecycle failure | TP-002 (reading must not create a section) |
| Concurrency, ordering, reentrancy failure | not applicable: synchronous, one thread |
| Compatibility, performance or regression of existing callers | the two existing tests of `items` keep passing |

## Layer Coverage Summary

| Layer | Status | Reason if not PLANNED | Risk of gap | Owner |
|---|---|---|---|---|
| Unit | PLANNED | | | developer |
| Integration | NOT_APPLICABLE | one class with no collaborator | none | developer |
| Contract | NOT_APPLICABLE | no native or external boundary | none | developer |
| Manual/UAT | NOT_APPLICABLE | the unit tests observe the whole behavior | none | developer |
| E2E | NOT_APPLICABLE | no application uses the module | none | developer |
| Device/runtime | NOT_APPLICABLE | runs on Node only | none | developer |
| Accessibility | NOT_APPLICABLE | nothing is displayed | none | developer |
| Performance/resource | NOT_APPLICABLE | no budget is required | none | developer |
| Failure injection | NOT_APPLICABLE | no failure path to inject | none | developer |
| Logging/telemetry verification | NOT_APPLICABLE | no instrumentation | none | developer |

## Requirement → Test Traceability

| Requirement / AC | Test IDs | Gap? |
|---|---|---|
| FR-001, AC-001 | TP-001 | none |
| FR-002, AC-002 | TP-002 | none |

## Known-Red Baseline and Verification Limits

None relevant.

## Coverage Gaps and Risks

| Gap | Requirement / AC affected | Risk | Owner | Disposition |
|---|---|---|---|---|
| none | | | | |

## Test Infrastructure Prerequisites

None. `node --test` is built into Node 18 and later; the existing tests pass at this revision.

## Execution Log *(filled during implementation; empty at G2)*

| Test ID | Command / procedure | Source SHA | Environment | Result | Observed outcome |
|---|---|---|---|---|---|

## Not Verifiable / Manual-Only

Nothing.
