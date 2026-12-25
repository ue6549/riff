# Test Plan: LayoutCache per-section entry count

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) (its G2 Record covers this plan; approval is a workflow gate and a git tag) | **Revision of source examined**: `016754f` | **Date**: 2026-12-23

This plan describes verification. Nothing here has been run. Every Status is `PLANNED` or `BLOCKED`.

## Verification Matrix

| Test ID | Covers | Layer | Oracle | Existing test to reuse, or NEW | Setup / data | Expected result | Environment | Status | Owner |
|---|---|---|---|---|---|---|---|---|---|
| TP-001 | FR-001, FR-004 (C++), AC-001, AC-004 (C++ leg) | Unit | `sectionEntryCount(s)` equals the number inserted for `s` | NEW `cpp/tests/LayoutCacheTest.cpp::SectionCount.CountsEveryEntryKind` | Section 2: 3 plain items, 1 header, 1 footer, 1 other supplementary kind, 1 decoration (5+ kinds covered per E-03); section 3: 3 items | Section 2 = 7 (items+header+footer+other+decoration), section 3 = 3 | macOS C++17 gtest (`yarn test:cpp`) | PLANNED | implementer |
| TP-002 | FR-001, FR-003 | Unit | Count after each mutation matches a hand-kept expected value | NEW `SectionCount.FollowsMutations` | Same-key replace in same section (no change); replace into another section (old -1, new +1); `removeAttributes`; `setAttributesBatch` of N | Counts as listed; no double count | as TP-001 | PLANNED | implementer |
| TP-003 | FR-002, AC-002 (C++) | Unit | Result is empty optional | NEW `SectionCount.AbsentForUnheldSections` | Unknown section; negative section; any section after `clear()` | `std::nullopt` each time, never 0 | as TP-001 | PLANNED | implementer |
| TP-004 | FR-002, AC-002 (C++) | Unit | Result is the number 0 (not empty) | NEW `SectionCount.ZeroForHeldEmptySection` | Insert one entry for section 4, remove it | `0` (has value); changes if RF-01 changes the meaning of "held" | as TP-001 | PLANNED | implementer |
| TP-005 | FR-003, AC-003 | Unit | `getAll()`, `version()`, `hMvcVersion()`, `vVersion()` equal before and after 3 count calls | NEW `SectionCount.IsObservationOnly` | Populated cache | Identical | as TP-001 | PLANNED | implementer |
| TP-006 | FR-005, AC-005 | Unit (concurrent) | Every value the reader sees is in the set of counts the writer produced | NEW `SectionCount.ConcurrentReadWhileWriting` | Writer: repeated `setAttributesBatch` of B entries for section S and `removeAttributes` back to 0; reader loops 100k reads | Each read is a member of the writer's produced counts; no crash; a ThreadSanitizer build (`-fsanitize=thread`) reports no race | macOS, gtest, plus TSan build (not in current CMake; implementer adds a flag, not a new target) | PLANNED | implementer |
| TP-007 | NFR-001, AC-006 | Unit/perf (loose) | Time per call on a cache with 50k extra entries in other sections stays within a generous multiple of the small cache's time | NEW `SectionCount.CostIndependentOfOtherSections` | Cache A: 100 entries in S. Cache B: same plus 50k in other sections. Median of 10k calls each | Ratio B/A below 5 (tolerance chosen to avoid noise; fixed at G2) | as TP-001 | PLANNED | implementer |
| TP-008 | FR-004 (JS), AC-004 (JS leg) | Unit (JS, stubbed native) | The ref method returns a Promise; resolves the stub's number; passes `(section, ownCacheId)` | NEW | Mounted list handle with stubbed `nativeMod.layoutCacheSectionEntryCount` | Promise resolves 5; stub saw `(2, <id>)` | JS test runner | BLOCKED (HD-01) | implementer |
| TP-009 | FR-002, FR-004, AC-002 (JS leg) | Unit (JS, stubbed native) | Resolved value is `undefined`; stub not called for bad input | NEW | Inputs: `-1`, `1.5`, `NaN`; stub returns `undefined` for a missing section | Resolves `undefined` | JS test runner | BLOCKED (HD-01) | implementer |
| TP-010 | FR-006, AC-007 (ref states) | Unit (JS, stubbed native) | Promise rejects with `error.code` | NEW | Unmounted handle; stub that rejects `CACHE_NOT_FOUND`; stub missing the method | Codes `UNMOUNTED`, `CACHE_NOT_FOUND`, `NATIVE_UNAVAILABLE`; no number returned | JS test runner | BLOCKED (HD-01) | implementer |
| TP-011 | FR-006, AC-007 (native, unknown id) | Manual/device | Rejection, and the number differs from the default cache's | NEW manual step | iOS build, call `layoutCacheSectionEntryCount(3, 99999)` from the example app debug hook while the default cache holds entries | Promise rejects `CACHE_NOT_FOUND`; no count returned | iOS device or simulator, Hermes | PLANNED | maintainer |
| TP-012 | FR-004, FR-006, AC-004 (native leg), TQ-01 | Manual/device | JS result equals a known count; rejected after unmount | NEW manual step | iOS **release** build; example list with known sections; call the ref method; then unmount | Same number as the C++ expectation; after unmount rejects `UNMOUNTED`. Also record whether sub-container (horizontal) entries appear in the count (A-004, E-17) | iOS release build | PLANNED | maintainer |
| TP-013 | FR-004 | Static | The new method type-checks on `RiffHandle` | Existing `yarn typecheck` | Run from `packages/rn-collection-view/` | Exit 0 (pass at `7d2acbe`; not re-run here) | Node 20 | PLANNED | implementer |

Oracles that depend on RF-01: TP-003 (partly), TP-004, TP-009 value for "empty list section".

## Layer Coverage Summary

| Layer | Status | Reason if not PLANNED/active | Risk of gap | Owner |
|---|---|---|---|---|
| Unit | PLANNED (C++); BLOCKED (JS) | JS has no working harness (HD-01) | JS Promise/error shapes unchecked in automation | implementer |
| Integration | NOT_APPLICABLE | Host function is not buildable outside RN; no C++ test target links `CollectionViewModule` | Native leg covered only by TP-011, TP-012 | maintainer |
| Contract | PLANNED | TP-013 type check; no codegen spec change (plan D-05) | Host function and JS cast can drift (nothing checks both) | implementer |
| Manual/UAT | PLANNED | TP-011, TP-012 | Not repeatable; verified only if someone runs them | maintainer |
| E2E | NOT_APPLICABLE | Same device runs as Manual | none beyond Manual | n/a |
| Device/runtime | PLANNED | Covered by TP-011, TP-012 (Hermes Promise behavior) | TQ-01 stays open until run | maintainer |
| Accessibility | NOT_APPLICABLE | No UI | none | n/a |
| Performance/resource | PLANNED (loose) | TP-007 uses a ratio, not a numeric budget; the spec has none (NFR-001) | Ratio test is noise-prone | implementer |
| Failure injection | PLANNED | Covered by TP-010, TP-011 | none | implementer |
| Logging/telemetry verification | NOT_APPLICABLE | No new instrumentation (plan D-08) | none | n/a |

## Requirement → Test Traceability

| Requirement / AC | Test IDs | Gap? |
|---|---|---|
| FR-001 | TP-001, TP-002 | none |
| FR-002 | TP-003, TP-004, TP-009 | G-01, depends on RF-01 |
| FR-003 | TP-002, TP-005 | none |
| FR-004 | TP-001, TP-008, TP-009, TP-010, TP-012, TP-013 | G-01 |
| FR-005 | TP-006 | G-03 |
| FR-006 | TP-010, TP-011, TP-012 | G-01, G-04 |
| NFR-001 | TP-007 | G-02 |
| AC-001 | TP-001 | none |
| AC-002 | TP-003, TP-004, TP-009 | G-01 |
| AC-003 | TP-005 | none |
| AC-004 | TP-001, TP-008, TP-012 | G-01 |
| AC-005 | TP-006 | G-03 |
| AC-006 | TP-007 | G-02 |
| AC-007 | TP-010, TP-011 | G-01, G-04 |

Requirements mapped: 14 of 14 (7 FR/NFR + 7 AC).

## Known-Red Baseline and Verification Limits

- `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes` fails (286 vs 324); recorded in `docs/engineering/validation.md` at `7d2acbe` (unresolvable in this clone), not re-run. It is unrelated to this change; do not count it as a regression or a pass.
- Library lint is broken; example Jest runs 0 tests (same document, same revision). `yarn test:cpp` runs `build:cpp`, which deletes `cpp/tests/build`; the document says to run cmake out of tree.
- gtest is fetched by URL at configure time: a sandboxed or offline run may fail to configure.
- Device and Hermes behavior (TP-011, TP-012) can be verified only manually.
- CTest registers 0 tests (`CF-035`); run `rncv_tests` directly.

## Coverage Gaps and Risks

| ID | Gap | Affected | Risk | Owner | Disposition |
|---|---|---|---|---|---|
| G-01 | JS-layer tests have no harness | AC-002 (JS), AC-004 (JS), AC-007, FR-006 | Promise and error shapes unverified in automation | maintainer | Blocked by HD-01 |
| G-02 | "No blocking longer than one read" has no deterministic oracle; TP-007 measures only per-call cost | NFR-001, AC-006 | A long lock hold would go unnoticed | implementer | Accepted: held for one hash lookup by construction; review the diff for any loop under the lock |
| G-03 | TSan is not in the current CMake | FR-005, AC-005 | Races not detected without it | implementer | To be built (flag in a local run; no CI exists) |
| G-04 | "Cache not yet created" cannot be reached through a ref | AC-007, FR-006 | None: the state does not occur (E-14, E-15) | n/a | Accepted; record in the report |
| G-05 | Native host function not testable outside RN | AC-007 (native), AC-004 (native) | Regression there is seen only on device | maintainer | Accepted; TP-011, TP-012 manual |

## Test Infrastructure Prerequisites

- JS test harness for the library (HD-01). None for C++: reuse `rncv_tests`; add `LayoutCacheTest.cpp` to `add_executable` in `cpp/tests/CMakeLists.txt`.

## Execution Log *(empty at G2)*

| Test ID | Command / procedure | Source SHA | Environment / device | Result | Observed outcome |
|---|---|---|---|---|---|

## Not Verifiable / Manual-Only

- Hermes and iOS behavior of the Promise-returning host function, the release-build call, and the sub-container numbering (A-004, E-17): a maintainer runs TP-011 and TP-012 on an iOS build. Code review of the C++ or a static trace is not runtime proof.
