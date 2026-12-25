# Requirements Checklist: LayoutCache per-section entry count

**Spec**: [spec.md](../spec.md) | **Assessed**: 2026-12-23 by speckit-clarify (session 1)
**Marking**: `[x]` = the current spec satisfies the condition. `[ ]` = it does not yet. Evidence for G1 review, not approval.

## Checks
- [x] CHK001 All 15 dimensions have an applicability state. (D01-D15)
- [x] CHK002 All 15 dimensions have a feature-specific reason. (D01-D15)
- [x] CHK003 Every APPLICABLE row cites existing FR/NFR/AC IDs. (D01-D03, D08, D09, D11-D15)
- [x] CHK004 No dimension row is CLARIFY. (D01-D15)
- [x] CHK005 Observed problem and requested behavior are stated separately. (D01)
- [x] CHK006 Affected actors are named. (D01)
- [x] CHK007 Every FR has an actor, trigger and outcome. (FR-001 to FR-006)
- [x] CHK008 Every FR traces to a PROVIDER or APPROVED source. (FR-001 to FR-006)
- [x] CHK009 No two requirements state the same behavior. (FR-001 to FR-006, NFR-001)
- [x] CHK010 Every FR and NFR has at least one AC. (FR-001 to FR-006, NFR-001, AC-001 to AC-007)
- [x] CHK011 Every AC is observable with a named oracle. (AC-001 to AC-007)
- [x] CHK012 In scope and not-requested items are explicit. (Scope)
- [x] CHK013 Platform scope is explicit (iOS only; no Android/Web assumed). (Scope, D14)
- [x] CHK014 No Open Decision is OPEN. (OD-001 to OD-007)
- [x] CHK015 No [NEEDS CLARIFICATION] marker remains outside accepted deferrals. (spec-wide)
- [x] CHK016 Each assumption names who confirms it. (A-001 to A-005)
- [x] CHK017 Every active conflict with an existing contract is recorded. (Contract Conflicts)
- [x] CHK018 No obligation is recorded as a conflict. (Planning notes)
- [x] CHK019 Boundary, empty, unknown-section and cleared-cache cases are specified. (D02, FR-002, AC-002)
- [x] CHK020 Defaults and compatibility behavior are specified. (D03, D14, FR-004, FR-006, A-005)
- [x] CHK021 Threading behavior is specified. (D08, FR-005, AC-005)
- [x] CHK022 Failure behavior for an invalid section is specified. (D09, FR-002, AC-002)
- [x] CHK023 A measurable performance target exists. (D11, NFR-001, AC-006)
- [x] CHK024 The diagnosability need is stated. (D12, FR-001)
- [x] CHK025 The oracle and verification layer of each AC are identified. (D15, AC-001 to AC-007)

## Summary
- **Passing**: 25/25 | **Readiness**: READY FOR G1 REVIEW
- **Open blockers**: none; OPEN ODs: none; OPEN conflicts: none
- **Awaiting G1 confirmation**: no conflicts or deferrals; provider to confirm agent readings A-005, FR-006 no-fallback, NFR-001 wording
