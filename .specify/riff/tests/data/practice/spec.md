# Feature Specification: Cached item count

**Feature Branch**: `001-mini-count`

**This is a practice feature** for the Riff workflow's runtime checks. `packages/lib` is a standalone JavaScript module in this scratch
repository, not the Riff library: the knowledge base and `docs/BACKLOG.md` do not cover it, and no backlog entry is needed.

## Problem and Intent

**Provider's request**: "Let a caller ask how many items a section has cached."

**Requested behavior**: a read-only count for one section.

**Plain-language summary**: `SectionCache` keeps a list of items per named section. A caller can read the list but has no method that
returns only its size.

## Current Behavior (Evidence, Not Intent)

| Observation | Label | Source | Revision | Verified at runtime? |
|---|---|---|---|---|
| `items(section)` returns a copy of the section's list, empty when nothing is cached | SRC | `packages/lib/src/cache.js:14-16` | @SHA@ | yes, `packages/lib/test/cache.test.js` |
| There is no method that returns a count | SRC | `packages/lib/src/cache.js:4-17` | @SHA@ | no |

## Scope

- **In scope**: reading the number of cached items of one section.
- **Out of scope / exclusions**: removing items, totals across sections.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read the count (Priority: P1)

**Actor / trigger / outcome**: a caller of `SectionCache` asks for a section's count and gets a whole number.

**Independent Test**: cache items, read the count, compare.

1. **AC-001** (covers FR-001): **Given** 3 items cached in a section, **When** its count is read, **Then** it is 3.
2. **AC-002** (covers FR-002): **Given** a section that has never had an item, **When** its count is read, **Then** it is 0.

### Edge Cases

- A section name that was never used counts as 0 (FR-002). Reading a count never creates a section or changes its items (FR-001).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A caller MUST be able to read the number of items cached in a section, without changing the cache.
- **FR-002**: A section with no cached item MUST report 0.

## Requirements Readiness Assessment *(mandatory, G1 input)*

| ID | Dimension | Applicability | Reason / decision | FR / NFR / AC refs |
|---|---|---|---|---|
| D01 | Purpose, domain, actors | APPLICABLE | one caller, one read | FR-001, AC-001 |
| D02 | Functional paths | APPLICABLE | filled and never-used section | FR-001, FR-002, AC-001, AC-002 |
| D03 | Data and API | APPLICABLE | one added method; existing methods unchanged | FR-001 |
| D04 | Screen adaptability | NOT_APPLICABLE | the module draws nothing | - |
| D05 | Localization and accessibility | NOT_APPLICABLE | returns a number to code, not text to a person | - |
| D06 | Interaction | NOT_APPLICABLE | no gestures or scrolling | - |
| D07 | Lifecycle and recovery | NOT_APPLICABLE | an in-memory object with no background work | - |
| D08 | Concurrency and ownership | NOT_APPLICABLE | synchronous JavaScript on one thread; the caller owns the object | - |
| D09 | Failure and error model | APPLICABLE | an unknown section is normal input, not an error | FR-002, AC-002 |
| D10 | Network, storage, offline | NOT_APPLICABLE | nothing is stored or sent | - |
| D11 | Performance and resources | NOT_APPLICABLE | reading one list's length; no budget requested | - |
| D12 | Logging, telemetry, operability | NOT_APPLICABLE | no new instrumentation required | - |
| D13 | Security, privacy, compliance | NOT_APPLICABLE | only the size of the caller's own data | - |
| D14 | Compatibility and rollout | APPLICABLE | additive method; no existing behavior changes | FR-001 |
| D15 | Verification strategy | APPLICABLE | unit tests with `node --test` | AC-001, AC-002 |

## Contract Conflicts

none found (checked: the module has no earlier contract beyond its two methods)

## Open Decisions

None.

## Success Criteria *(mandatory)*

- **SC-001**: For any section, the count equals the length of `items(section)`.

## Assumptions

None.

## G1 Record

- **Readiness result**: READY FOR G1 REVIEW. Reasons: all checks pass
- **Requirements checklist**: 3/3 items passing
- **Open blockers**: none
- **Awaiting G1 confirmation**: none
