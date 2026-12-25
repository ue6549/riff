# Requirements Checklist: LayoutCache per-section entry count

**Spec**: [spec.md](../spec.md) | **Assessed**: 2026-12-22 by speckit-specify
**Marking**: `[x]` = the current spec satisfies the condition. `[ ]` = it does not yet. Evidence for G1 review, not approval.

## Checks
- [x] CHK001 All 15 dimensions have an applicability state. (D01-D15)
- [x] CHK002 All 15 dimensions have a feature-specific reason. (D01-D15)
- [x] CHK003 Every APPLICABLE row cites existing FR/NFR/AC IDs. (D01-D03, D08, D09, D11, D12, D14, D15)
- [x] CHK004 No dimension row is CLARIFY. (D01-D15)
- [x] CHK005 Observed problem and requested behavior are stated separately. (D01)
- [x] CHK006 Affected actors are named. (D01)
- [x] CHK007 Every FR has an actor, trigger and outcome. (FR-001 to FR-005)
- [ ] CHK008 Every FR traces to a PROVIDER or APPROVED source. (FR-002, FR-005)
- [x] CHK009 No two requirements state the same behavior. (FR-001 to FR-005, NFR-001)
- [x] CHK010 Every FR and NFR has at least one AC. (FR-001 to FR-005, NFR-001, AC-001 to AC-006)
- [ ] CHK011 Every AC is observable with a named oracle. (AC-002, AC-004 to AC-006)
- [x] CHK012 In scope and not-requested items are explicit. (Scope)
- [x] CHK013 Platform scope is explicit (iOS only; no Android/Web assumed). (Scope, D14)
- [ ] CHK014 No Open Decision is OPEN. (OD-001 to OD-006)
- [ ] CHK015 No [NEEDS CLARIFICATION] marker remains outside accepted deferrals. (FR-001, FR-002, FR-004, FR-005, NFR-001)
- [x] CHK016 Each assumption names who confirms it. (A-001 to A-003)
- [x] CHK017 Every active conflict with an existing contract is recorded. (Contract Conflicts)
- [x] CHK018 No obligation is recorded as a conflict. (Planning notes)
- [ ] CHK019 Boundary, empty, unknown-section and cleared-cache cases are specified. (D02, FR-002, OD-001, OD-002)
- [ ] CHK020 Defaults and compatibility behavior are specified. (D03, D14, FR-004, OD-003)
- [ ] CHK021 Threading behavior is specified. (D08, FR-005, OD-005)
- [ ] CHK022 Failure behavior for an invalid section is specified. (D09, FR-002, OD-002)
- [ ] CHK023 A measurable performance target exists. (D11, NFR-001, OD-006)
- [x] CHK024 The diagnosability need is stated. (D12, FR-001)
- [ ] CHK025 The oracle and verification layer of each AC are identified. (D15, AC-001 to AC-006)

## Summary
- **Passing**: 15/25 | **Readiness**: NOT READY
- **Open blockers**: CHK008, CHK011, CHK014, CHK015, CHK019, CHK020, CHK021, CHK022, CHK023, CHK025; OPEN ODs: OD-001 to OD-006; OPEN conflicts: none
- **Awaiting G1 confirmation**: none
