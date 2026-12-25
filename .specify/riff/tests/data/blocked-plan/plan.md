# Implementation Plan: Cached item count

## Summary

Add a read-only `itemCount(section)` accessor to `LayoutCache`. Design stops at the lock and the return type: the behavior for an empty or out-of-range section is not decided by the specification (see RF-01), and the threading and test layers depend on it.

## Technical Context

- Language: C++17 (`LayoutCache.h`, `LayoutCache.cpp`); JS exposure not designed yet.
- Reads would take the existing cache mutex (SRC `LayoutCache.cpp:112`); whether a shared lock is enough is **not yet investigated** (TBD after RF-01).

## Requirements Traceability

| Requirement | Design element | Test IDs | Notes |
|---|---|---|---|
| FR-001 | `LayoutCache::itemCount(section)` under the cache mutex | TP-001 (planned) | |
| FR-002 | pending RF-01 | none yet | cannot be designed until the empty-section answer exists |

## Design Decisions

| ID | Decision | Rationale | Status | Requirements |
|---|---|---|---|---|
| D-01 | read under the existing mutex | SRC `LayoutCache.cpp:112` | PROVISIONAL | FR-001 |
| D-02 | return type and empty-section behavior | blocked by RF-01 | OPEN | FR-002 |

## Human Decisions Required

| ID | Question | Options | Impact | Status |
|---|---|---|---|---|

## Requirements Feedback

### RF-01: Empty and out-of-range section behavior is not specified

- **Status**: OPEN
- **Affects**: FR-002, AC-002
- **Finding**: FR-002 says an empty section "MUST report 0" but a section index outside the list is not covered.
- **Evidence**: spec.md FR-002; `LayoutCache.cpp:140` returns early for unknown sections.
- **Question or decision needed**: What must the count be for a section index the list does not have: 0, or an error?

## G2 Record

- **Readiness result**: BLOCKED — REQUIREMENTS CLARIFICATION. Reasons: RF-01 is OPEN; design of FR-002, threading and tests waits for it.
- **Verification plan**: test-plan.md is a skeleton; only FR-001 has a planned row.
- **Open blockers**: RF-01
- **Awaiting G2 decision**: none

## Revision History

| Date | Change |
|---|---|
| 2026-12-22 | partial plan, blocked on RF-01 |
