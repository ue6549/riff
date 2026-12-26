# Implementation Plan: Cached item count

**Branch**: `001-mini-count` | **Spec**: [spec.md](spec.md) | **Verification plan**: [test-plan.md](test-plan.md)

**This is a practice feature** (see spec.md). The module is plain JavaScript; the `packages/rn-collection-view` layout, its knowledge base
and its `CS-*` standards do not apply to it.

## Summary

Add `SectionCache.count(section)`, which returns the number of items cached in a section (FR-001, FR-002). PROPOSED until G2.

## Requirements Traceability

| Requirement | Design element | Test IDs | Notes |
|---|---|---|---|
| FR-001, AC-001 | `SectionCache.count(section)` | TP-001 | |
| FR-002, AC-002 | `SectionCache.count(section)` returns 0 for an unused name | TP-002 | |

## Technical Context

JavaScript (CommonJS) on Node 18 or later, no packages. Source: `packages/lib/src/cache.js`. Test: `packages/lib/test/cache.test.js`,
run from the repository root with `node --test packages/lib/test/cache.test.js`. Known-red baseline: none.

## Assumptions Relied On

None. The design uses only the source shown below.

## Affected Modules and Boundaries

One class, `SectionCache` (`packages/lib/src/cache.js:4-17`, SRC @ @SHA@). Its state is the `sections` map (`:6`), filled only by `add`
(`:9-12`) and read by `items` (`:14-16`). The new method reads the same map. No other module and no native boundary is affected.

## Design Decisions

| ID | Decision | Reason, evidence, rejected alternatives | Status | Requirements |
|---|---|---|---|---|
| D-01 | `count` reads the stored list's length, and 0 when the name has no list | No copy is made, unlike `items(section).length` (SRC `packages/lib/src/cache.js:14-16`); it must not create a list for an unused name | PROPOSED | FR-001, FR-002 |

## Implementation Design

| File | Class / function | Change | What and why |
|---|---|---|---|
| `packages/lib/src/cache.js` | `SectionCache.count(section)` | add | a method after `items` (D-01) |
| `packages/lib/test/cache.test.js` | two tests | add | TP-001 and TP-002 |

Signature: `count(section)` takes the same section key as `add` and `items`, and returns a whole number of 0 or more. It never throws for
an unused key and changes nothing. A caller writes:

```js
cache.add('a', 1);
cache.count('a'); // 1
cache.count('b'); // 0
```

Order: write the two tests, see them fail, add the method, see all tests pass.

## Cross-Cutting Design

Not affected: threading, errors beyond D-01, diagnostics, performance, compatibility (the method is new), accessibility.

## Human Decisions Required

None. The method name and its behavior for an unused section come from D-01 and FR-002.

## Risks and Open Questions

None.

## Requirements Feedback (for the G1 workflow)

None found

## Project Structure

```text
packages/lib/
├── package.json
├── src/cache.js
└── test/cache.test.js
```

## G2 Record

- **Readiness result**: READY FOR G2 REVIEW. Reasons: the design uses only existing code and both requirements have a test
- **Verification plan**: test-plan.md maps 2/2 requirements: yes
- **Open blockers**: none
- **Awaiting G2 decision**: D-01

## Revision History

| Date | Change | Reason |
|---|---|---|
| 2026-12-25 | first plan | practice fixture |
