# Implementation Plan: LayoutCache per-section entry count

**Branch**: `trial/final` (no feature branch) | **Date**: 2026-12-23 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-layoutcache-section-count/spec.md` (G1 approved before planning; the workflow verifies this)

**Verification plan**: [test-plan.md](test-plan.md) (covered by this plan's G2 Record). **Evidence**: [research.md](research.md).

## Summary

Add a per-section entry counter inside `LayoutCache` (FR-001, FR-002, FR-005, NFR-001), expose it as a read-only C++ method, a JSI host-object method that returns a Promise, and a Promise-returning method on the public list ref (FR-004, FR-006). All of this is `PROPOSED` until G2.

One requirements question stops a final design: what "held" means for a section with no entries (RF-01). The rest of the design does not depend on the answer except two test oracles.

## Requirements Traceability

| Requirement | Design element | Tests (test-plan.md) | Notes |
|---|---|---|---|
| FR-001 every entry kind counted | D-01 counter in `_setAttributesLocked`, `removeAttributes`, `clear` | TP-001, TP-002 | Kinds: plain, header, footer, other supplementary, decoration (R: E-03) |
| FR-002 0 vs absent | D-01, D-02 (held rule), D-04 (JS input checks) | TP-003, TP-004, TP-009 | Depends on RF-01 |
| FR-003 read only | D-01 (`const`, no version bump) | TP-005 | |
| FR-004 C++ and JS, release | D-02, D-03, D-04, D-05 | TP-001, TP-008, TP-009, TP-010, TP-012, TP-013 | JS tests need HD-01 |
| FR-005 any thread, whole value | D-01 (one mutex, one lookup) | TP-006 | |
| FR-006 reject with reason | D-03, D-04, D-06 | TP-010, TP-011, TP-012 | "Not yet created" is unreachable through a ref (R-02) |
| NFR-001 cost independent of other sections | D-01 (O(1) lookup, short lock) | TP-007 | Blocking limit has no deterministic oracle (test-plan gap G-02) |
| AC-001 | D-01 | TP-001 | |
| AC-002 | D-01, D-02, D-04 | TP-003, TP-004, TP-009 | |
| AC-003 | D-01 | TP-005 | |
| AC-004 | D-02, D-03, D-04 | TP-001, TP-008, TP-010, TP-012 | |
| AC-005 | D-01 | TP-006 | |
| AC-006 | D-01 | TP-007 | |
| AC-007 | D-03, D-04, D-06 | TP-010, TP-011, TP-012 | |

## Technical Context

- **Languages touched**: C++17 (`LayoutCache`, test build), C++20 in the pod (`CollectionViewModule.cpp`), TypeScript (`CollectionView.tsx`). Objective-C++/UIKit: not touched.
- **Bounding constraints** (`constraints.md`, PROPOSED/FACT as labelled there): #5 cache shared across threads; #9 portable C++ stays free of RN and UIKit; #7 native specs only in `src/specs/` (see D-05); invariant "no new mutable global state" (the counter is a member, not a global).
- **Applicable `CS-*` (PROPOSED, none approved)**: CS-CPP-05 (document the counter invariant), CS-CPP-06 (state synchronisation), CS-CPP-07 (stay valid C++17), CS-ACC-CPP-01/02/04/06 (private member, `const` method, `[[nodiscard]]`), CS-NAME-CPP-02/03 (`camelCase`, `_camelCase`), CS-FILE-08 (`LayoutCacheTest.cpp` in `cpp/tests/`), CS-NAME-TS-07 (Promise-returning name must say it is async), CS-NAME-TS-02, CS-ACC-TS-05 (do not export for testing), CS-RN-04/05 (effect teardown, async stale guard), CS-LOG-01/05 (no new logging).
- **Known-red baseline**: `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes` (recorded at `7d2acbe`, unresolvable here; not re-run). Library lint is broken; example Jest fails to run (E-19).
- **Source revision**: `016754f`; evidence in [research.md](research.md).

## Affected Modules and Boundaries

**C++ (`LayoutCache`)** — `packages/rn-collection-view/cpp/LayoutCache.h`, `LayoutCache.cpp`
- New private member `std::unordered_map<int, size_t> _sectionCounts` (guarded by `_mutex`).
- New public `std::optional<size_t> sectionEntryCount(int section) const` (`[[nodiscard]]`, takes `_mutex`, one lookup; empty optional = absent).
- Edit `_setAttributesLocked`: new key increments; replaced key whose section changed decrements the old section and increments the new.
- Edit `removeAttributes`: decrement, keep the key at 0 (R-01, RF-01).
- Edit `clear`: `_sectionCounts.clear()`.

**JS to native (JSI host object)** — `packages/rn-collection-view/cpp/CollectionViewModule.cpp`
- New `prop == "layoutCacheSectionEntryCount"` host function `(section, cacheId?)`, placed near `layoutCacheById`. Resolves the cache with `CollectionViewModule::getLayoutCacheForId(id)`; an omitted id uses the default cache. **No fallback** for an unknown id (E-12).
- Returns a Promise made with the global `Promise.resolve` / `Promise.reject` (alternative E, fallback F in research.md).
- Validates `section` at this trust boundary: a non-number, NaN, non-integer, negative, or out-of-`int32` value resolves `undefined` (FR-002).

**TypeScript/React** — `packages/rn-collection-view/src/components/CollectionView.tsx`
- Add the method to `RiffHandle` and to `useImperativeHandle` (~`:239`, `:2004`); add the new method to the local `nativeMod` cast type (`:82`).
- Add a `isMountedRef` (set true in an effect body, false in cleanup) so the `UNMOUNTED` reason is known on the JS side and survives a StrictMode double effect.
- `src/index.ts` already re-exports `RiffHandle`; no edit.

**Objective-C++/UIKit**: Not affected (no view or Fabric component involved).

**Spec/codegen** — `src/specs/NativeCollectionViewModule.ts`: **not edited** (D-05).

**Tests** — `cpp/tests/LayoutCacheTest.cpp` (new file) added to `add_executable` in `cpp/tests/CMakeLists.txt`; JS test location waits on HD-01.

## Design Decisions

*Proposed (`REC`) until a human approves the plan at G2.*

| ID | Decision | Reason, evidence, rejected alternatives | Status | Serves |
|---|---|---|---|---|
| D-01 | Keep a `_sectionCounts` map under the existing `_mutex`; update it in every mutation path (insert, section change on replace, remove, clear). Read it with one lookup. | The cache has no per-section record (E-01) and existing indexes miss kinds (E-02, E-03). A scan breaks NFR-001; per-section atomics add nothing over one short lock (research Alternatives A–D). | PROPOSED | FR-001, FR-003, FR-005, NFR-001 |
| D-02 | A section is "held" from its first inserted entry until `clear()`; removing its last entry leaves it held with count 0. | Only way a held-empty section can exist (E-21); matches FR-002 ("held when the cache has recorded it"). Meaning needs provider confirmation: RF-01. | PROPOSED (depends on RF-01) | FR-002 |
| D-03 | New JSI host function `layoutCacheSectionEntryCount(section, cacheId?)` returning a Promise; unknown id rejects, never falls back. | Matches the existing host-object pattern (E-13); explicit no-fallback is required by FR-006 and contradicts the existing `layoutCacheById` behaviour (E-12), which stays unchanged. | PROPOSED | FR-004, FR-006 |
| D-04 | The JS ref method checks the input first: a non-integer or negative section resolves `undefined` without a native call; the native function repeats the check. | The bridge is a trust boundary (spec D13); one check at each side costs nothing. | PROPOSED | FR-002, FR-004 |
| D-05 | Do not edit the TurboModule `Spec`; type the new method in the local `nativeMod` cast, as every existing method does. | `Spec` declares only `ping()`; the real surface is the host object (E-13). Adding a method to `Spec` is untested and would differ from all existing methods. Differs from the spec's Planning note; see TQ-02. | PROPOSED | FR-004 |
| D-06 | Error shape: `Error` whose `code` is one of `UNMOUNTED`, `CACHE_NOT_FOUND`, `NATIVE_UNAVAILABLE`, with a readable message. `UNMOUNTED` is decided in JS; the other two come from native or from a missing method. | These are the states the code can tell apart (research Q-06). "Not yet created" cannot occur through a ref (E-14, E-15). | PROPOSED | FR-006 |
| D-07 | Public ref method name: `fetchSectionEntryCount(section: number): Promise<number \| undefined>`. | The spec fixes the kind (async method on the ref) but not the name. CS-NAME-TS-07 asks a Promise-returning name to read as async. | PROPOSED (public API addition; G2 reviews it) | FR-004 |
| D-08 | No new logging, telemetry or debug flag. | The feature is itself the diagnostic; spec D12 asks only for the count (CS-LOG-01, CS-LOG-05). | PROPOSED | FR-001 |
| D-09 | New tests in a new `cpp/tests/LayoutCacheTest.cpp`. | No test file for bare `LayoutCache` exists (E-09); `MVCCorrectionTest.cpp` is MVC-specific. CS-FILE-08 names the pattern. | PROPOSED | AC-001 to AC-006 |

## Cross-Cutting Design

| Concern | Design | Verified by |
|---|---|---|
| Concurrency, ownership, lifecycle | Counter is guarded by the same `_mutex` as `_map`; the reader takes it for one lookup. `setAttributesBatch` holds it across the batch, so a reader sees a batch as one instant. The method never calls out while locked, so no lock-order issue. JS side: host function runs on the JS thread; the mounted flag is cleared in cleanup; a Promise that resolves after unmount is acceptable (value is a past count). | TP-006, TP-007 |
| Failure and error model | Expected states return values (`undefined`) or reject with a coded `Error`. No exception crosses the JSI boundary other than through a Promise rejection. No debug assertion added (no new invariant a caller can break). | TP-004, TP-010, TP-011 |
| Diagnostics, logging, telemetry | No new instrumentation (D-08). | n/a |
| Performance and resources | One `unordered_map<int,size_t>` per cache (bytes per section, no per-entry cost); one hash lookup per request. Unmeasured at device level; a loose C++ ratio test is planned. | TP-007 |
| Compatibility, migration, fallback, rollout | Additive: one method on `RiffHandle`, one host-object property, one C++ method. No default changes. A new JS against an old native binary rejects with `NATIVE_UNAVAILABLE`. Revert = remove those additions. Public API addition needs human approval at G2. | TP-008, TP-012 |
| Accessibility and lifecycle | Not affected: no UI. | n/a |

## Human Decisions Required

| ID | Question | Options | Impact | Needed by | Status |
|---|---|---|---|---|---|
| HD-01 | How are the JavaScript-layer ACs (AC-002 JS half, AC-004 JS half, AC-007) verified automatically? The library has no Jest setup and the example's Jest does not run (E-19). | (a) Add a minimal Jest config and dev-dependencies to the library (new tooling, maintainer approval). (b) Wait for backlog B8.2 to repair the example Jest, then add the tests there. (c) Verify the JS layer only by `yarn typecheck` and the manual iOS run; record the gap. | (a) automated JS tests now, widens scope to tooling; (b) delays JS tests, no scope growth; (c) smallest change, JS Promise and error shapes checked only on device. | G2 | OPEN |

## Risks and Open Questions

- **R-01**: If RF-01 changes the meaning of "held", D-02 and the tests TP-002, TP-004, TP-009 change; D-01 stays.
- **R-02**: AC-007's "cache not yet created" cannot be built through a ref (E-14, E-15). Test-plan gap G-04 records it; planning cannot test a state that cannot occur.
- **TQ-01** (non-blocking): Does Hermes accept a host function that builds a Promise from `rt.global()["Promise"]`? Not run. Fallback is option F in research.md. Manual device row TP-012.
- **TQ-02** (non-blocking): D-05 differs from the spec's Planning note ("spec goes only in `src/specs/`"). Evidence says that file declares no real method (E-13). G2 reviewer confirms.
- **TQ-03** (non-blocking): Confirm the default cache (the omitted-id case) is in the registry `getLayoutCacheForId` reads; if not, resolve it through the same path `getLayoutCacheObject` uses. Implementer check; not read.
- **TQ-04** (non-blocking): `useEffect` cleanup runs on a StrictMode double effect and destroys the cache while the stable id persists (E-14). This is existing behaviour; the new mounted flag is set in the effect body so it stays correct. Possible `DD-nn`/`COQ-nn` proposal: "StrictMode destroys the cache and never recreates it". Not verified.
- **Proposed rows (not written)**: KB: no KB claim becomes false by this change (KB not loaded). No `DD-nn` for this change.

## Requirements Feedback (for the G1 workflow)

### RF-01: Meaning of a "held" section with no entries
- **Status**: OPEN
- **Affects**: FR-002 (0 versus absent), AC-002, Edge Cases ("held section with no entries"), spec Planning notes ("G1 needs the meaning of 'held' confirmed").
- **Finding**: The cache records a section only through its entries; it has no section list (E-21, research Findings). So "held" can only mean "has had at least one entry since the last `clear()`". Under that rule: (1) a list section with no items and no header, footer or decoration entry reads absent, not 0; (2) a section whose last entry is removed reads 0 until the next `clear()`; (3) because the cache is cleared on every insert/delete that changes the item-count fingerprint, every section reads absent between the clear and the repopulation.
- **Evidence**: SRC `cpp/LayoutCache.cpp:119-210` @ 016754f; `cpp/LayoutCache.h:399-430` @ 016754f. Whether layout engines emit entries for empty sections: not read.
- **Why it matters for the design**: It fixes D-02 and the oracles of TP-002, TP-004 and TP-009. If the provider expects 0 for a list's declared-but-empty section, the cache needs the list's section count from the layout engine, which is a different design and a new input to the cache.
- **Question or decision needed**: Is "held" = "the cache holds at least one entry for it since the last clear" (so an empty list section reads absent), or must a section that the list declares but that has no entries read 0?

## Project Structure

```text
specs/001-layoutcache-section-count/
├── spec.md              # requirements (G1)
├── plan.md              # this file; owns the G2 Record
├── test-plan.md         # verification plan, covered by G2
├── research.md          # investigator's evidence record
├── checklists/          # requirements checklist (G1)
└── tasks.md             # /speckit-tasks (after G2)
```

No `data-model.md` (one counter map, described in D-01) and no `contracts/` (the JS signature and error codes are in D-03, D-06, D-07).

Source files this change touches:

```text
packages/rn-collection-view/cpp/LayoutCache.h
packages/rn-collection-view/cpp/LayoutCache.cpp
packages/rn-collection-view/cpp/CollectionViewModule.cpp
packages/rn-collection-view/src/components/CollectionView.tsx
packages/rn-collection-view/cpp/tests/LayoutCacheTest.cpp          (new)
packages/rn-collection-view/cpp/tests/CMakeLists.txt               (add the new test file)
```

## G2 Record

- **Readiness result**: BLOCKED — REQUIREMENTS CLARIFICATION. Reasons: RF-01 is OPEN (meaning of a "held" section decides the 0-versus-absent behavior). HD-01 (how to verify the JS layer) is also OPEN.
- **Verification plan**: test-plan.md: every applicable FR/NFR/AC mapped, gaps and deferrals owned: yes
- **Open blockers**: RF-01; HD-01
- **Awaiting G2 decision**: D-01 to D-09 (all PROPOSED), including the public ref method D-07; TQ-01 to TQ-04; the gaps in test-plan.md (G-01 to G-05).

## Revision History

| Date | Change | Reason |
|---|---|---|
| 2026-12-23 | First draft | Initial planning pass |
