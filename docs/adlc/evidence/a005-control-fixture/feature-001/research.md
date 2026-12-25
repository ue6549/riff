# Research: LayoutCache per-section entry count

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Source revision examined**: `016754f` (HEAD; `LayoutCache.h/.cpp` unchanged since `1dea2f7`, `git diff --stat` empty) | **Date**: 2026-12-23

`7d2acbe` does not resolve in this clone (`git cat-file -t 7d2acbe`: "Not a valid object name"). KB claims stay `DOC`; every design fact below is read from source.

## Questions investigated

- Q-01: Does the cache already keep a per-section record, or must the count be derived?
- Q-02: Which entry kinds does the cache store, and can one section's entries be counted without a scan?
- Q-03: What can a section count under the existing mutex without hurting layout threads?
- Q-04: Are horizontal sub-container entries in the same cache as the parent (A-004)?
- Q-05: How does JavaScript reach native cache code today, and where would a new method go?
- Q-06: Which "cache unavailable" states can the code tell apart (FR-006)?
- Q-07: What test harnesses exist for C++ and JavaScript?

## Evidence

| ID | Claim | Label | Source | Re-read after 7d2acbe? |
|---|---|---|---|---|
| E-01 | Entries live in `_map` (key string to `LayoutAttributes`). `LayoutAttributes.section` is an `int` field. There is no per-section container or counter. | SRC | `cpp/LayoutCache.h:38, 399-430` @ 016754f | yes (read in full, class body) |
| E-02 | Existing section-keyed indexes cover only regular items (`_indexPathToKey`) and headers (`_sectionHeaderKey`). Neither counts footers, other supplementary kinds or decoration views. | SRC | `LayoutCache.cpp:151-162`, `LayoutCache.h:425-430` @ 016754f | yes |
| E-03 | One entry kind flag set: `isSupplementary` plus `supplementaryKind` (string: "header" is the only value the cache code special-cases) and `isDecoration` plus `decorationKind`. Any other kind is a plain entry in `_map`. | SRC | `LayoutCache.h:48-52, 63-66`; `LayoutCache.cpp:152-162` @ 016754f | yes |
| E-04 | Inserting a key that already exists replaces the whole `LayoutAttributes` (`it->second = attrs`), so an existing key can change its `section`. | SRC | `LayoutCache.cpp:119-150` @ 016754f | yes |
| E-05 | Entries leave only through `removeAttributes(key)` and `clear()`. Neither records a section "tombstone". `clear()` empties every index. | SRC | `LayoutCache.cpp:173-210` @ 016754f | yes |
| E-06 | Every public method takes `_mutex` (a `std::mutex`, not recursive). `setAttributesBatch` holds it for the whole batch. `_setAttributesLocked` is the one insert path (called by `setAttributes` and `setAttributesBatch`). | SRC | `LayoutCache.cpp:53-70, 119`; `LayoutCache.h:420` @ 016754f | yes |
| E-07 | Stash maps are documented as unlocked, but `stashHeights()` takes `_mutex`. Not relevant to counting. | SRC | `LayoutCache.cpp:212-218` @ 016754f | yes |
| E-08 | The cache is built in the C++17 test target with a JSI stub; `LayoutCache.cpp` is in `RNCV_SRC`. Test binary `rncv_tests` lists test files by hand in `add_executable`. | SRC (build file) | `cpp/tests/CMakeLists.txt:20-45` @ 016754f | yes |
| E-09 | There is no `LayoutCacheTest.cpp`. `MVCCorrectionTest.cpp` is the only test file that builds a bare `LayoutCache`. gtest v1.14.0 is fetched by URL (needs network at configure time). | SRC + TEST | `cpp/tests/*.cpp`; `grep` for `LayoutCache cache` @ 016754f | yes |
| E-10 | Each list instance creates its own cache with `createLayoutCache()`, registered under an integer id in a static registry of `weak_ptr`. `getLayoutCacheForId(id)` is mutex-guarded and returns `nullptr` for an unknown or expired id. | SRC | `cpp/CollectionViewModule.cpp:93-99, 1027-1048` @ 016754f | yes |
| E-11 | `destroyLayoutCache(id)` erases the instance and unregisters the id; it never destroys the default id. | SRC | `CollectionViewModule.cpp:1053-1069` @ 016754f | yes |
| E-12 | `layoutCacheById(id)` falls back to the default cache's object for an unknown id. The new entry point must not copy this (spec Planning notes, FR-006). | SRC | `CollectionViewModule.cpp:1073-1087` @ 016754f | yes |
| E-13 | The native module is a JSI host object: each method is a `prop == "<name>"` branch returning `Function::createFromHostFunction`. The TurboModule spec declares only `ping()`. JS types the real surface with a local cast, `NativeCollectionViewModule as unknown as {...}`, in each file that uses it. | SRC | `CollectionViewModule.cpp:1023-1087`; `src/specs/NativeCollectionViewModule.ts:9-17`; `src/components/CollectionView.tsx:82-84` @ 016754f | yes |
| E-14 | The list creates its cache id in a `useState` initializer (so it exists before the first render commits) and destroys it in an effect cleanup. | SRC | `src/components/CollectionView.tsx:1498, 1509-1511` @ 016754f | yes |
| E-15 | The ref handle is built by `useImperativeHandle(ref, () => ({...}))`; its methods close over `layoutCacheId`. `RiffHandle` is exported from `src/index.ts:17`. | SRC | `CollectionView.tsx:239, 2004-2012`; `src/index.ts:17` @ 016754f | yes |
| E-16 | Horizontal sub-containers receive the parent list's own `layoutCacheId` (`layoutCacheId={layoutCacheId}` on `RNCollectionSubContainer`); the native side looks the cache up by that id. So parent and sub-container share one cache (A-004 holds for this wiring). | SRC | `CollectionView.tsx:3514-3520`; `cpp/CollectionSubContainerShadowNode.cpp:222, 418`; `src/components/CollectionSubContainer.tsx:10, 104, 193` @ 016754f | yes |
| E-17 | Which section number the sub-container's items carry in the cache (its own, or the parent's) was not read. | OPEN | layout engines `cpp/layouts/*` not read | no |
| E-18 | `yarn test:cpp` builds out of `cpp/tests/build` and runs `rncv_tests`; last recorded 111/112 pass, known red `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes` (recorded at `7d2acbe`, not re-run here). | DOC | `docs/engineering/validation.md` | n/a |
| E-19 | The library has no Jest setup (`package.json` scripts: typecheck and C++ only). The example's Jest suites fail to run (recorded 2026-11-20 at `7d2acbe`). `yarn typecheck` passes. | DOC + SRC (scripts) | `docs/engineering/validation.md`; `packages/rn-collection-view/package.json:23-35` | partly |
| E-20 | Constraints in force: #5 cache shared across threads, #7 native specs only in `src/specs/`, #9 portable C++ stays RN/UIKit-free. | DOC | `docs/engineering/constraints.md:20-24` | n/a |
| E-21 | Nothing in the cache records an "empty but held" section: a section exists in the cache only while at least one entry carries it. | SRC (absence from E-01, E-05) | as E-01, E-05 | yes |

## Findings

**Q-01 / Q-02 (no existing record).** The cache has no per-section container (E-01). The two section-keyed maps cover only some entry kinds (E-02), so neither can be reused for FR-001, which counts every kind (E-03). A scan of `_map` would cost O(total entries) and break NFR-001. A new per-section counter is needed.

**Q-03 (lock cost).** All access goes through one mutex (E-06). A hash lookup under that mutex is the same cost as the existing O(1) reads (`getKeyForIndexPath`). The spec's NFR-001 allows a lock held for "one read of a stored value", so this meets it. A lock-free read would need a concurrent map; nothing in the cache offers one (CS-CPP-07 asks for portable code).

**Counter maintenance must cover four mutation points:** a new key (increment), a replaced key whose `section` changed (E-04: move one count), `removeAttributes` (decrement), `clear` (drop all). A replaced key with the same section leaves the count alone. `setAttributesBatch` already funnels through `_setAttributesLocked` (E-06), so one edit covers it.

**"Held" (E-21).** The cache can only say a section is held when an entry was recorded for it. Two consequences the spec text does not state:
1. A list section with zero data items and no header, footer or decoration entry produces no entry, so it reads as absent, not 0 (FR-002 says 0 only for a held section).
2. If the counter key is kept at 0 after the last entry is removed, that section reads 0 until the next `clear()`; if it is erased, it reads absent. The spec's own example ("a held section with no entries") needs the first behavior to be reachable at all.
The spec's Planning notes say G1 must confirm the meaning of "held" when the cache has no such record. It has none. This is raised as RF-01. Whether layout engines emit entries for empty sections was not read (E-17 class of gap).

**Q-04.** The wiring shares one cache (E-16), so FR-001's sub-container rule needs no extra code: entries counted under whatever section number they carry. The section numbers the sub-container's own items carry (E-17) only change expected numbers in a device test. A-004 is confirmed for wiring, not for numbering.

**Q-05 (JS boundary).** New native methods are JSI host-object branches (E-13). The TurboModule spec has no method other than `ping()`, and no existing method is declared there. Adding a method to `Spec` would ask codegen for a TurboModule method the host object does not implement through that route; this was not tested. The consistent route is a new `prop ==` branch plus a type entry in the local `nativeMod` cast. This differs from the spec's Planning note ("native entry point's spec goes only in `src/specs/NativeCollectionViewModule.ts"); see plan decision D-05 and TQ-02.

**Q-06 (reasons).** The cache id is created before the handle exists (E-14, E-15), so "cache not yet created" cannot be seen through a ref. States the code can tell apart:
- `UNMOUNTED`: JS knows (a mounted flag cleared in the same cleanup that destroys the cache; E-14).
- `CACHE_NOT_FOUND`: native registry has no live cache for the id (E-10, E-11). This covers an id destroyed by unmount if the JS flag is bypassed, and any bad id passed to the native entry point.
- `NATIVE_UNAVAILABLE`: the host object lacks the method (an app binary older than the JS). This is the only "not initialised" state reachable.
A caller cannot distinguish "never created" from "destroyed" natively: the registry holds no tombstones (E-10).

**Q-07 (harnesses).** C++: a gtest binary exists and builds `LayoutCache` (E-08, E-09); the new tests fit there. JS: no working harness for library code (E-19). The spec's AC-002 (JS half), AC-004 (JS half) and AC-007 name JavaScript tests with a stubbed native module. These need a harness decision (plan HD-01).

**Threading (FR-005).** `layoutCacheById`-style host functions run on the JS thread; the C++ method itself is callable from any thread because it takes `_mutex`. A reader sees the counter map only between whole `setAttributes` / `setAttributesBatch` calls, so a value is always a count the section held at an instant (a batch is one instant). Not tested under a sanitizer yet.

## Alternatives and trade-offs

| Option | Description | Pros | Cons / risks | Compatibility impact | Recommendation |
|---|---|---|---|---|---|
| A. Counter map under `_mutex` | `std::unordered_map<int, size_t> _sectionCounts`, updated inside the existing mutation paths. | O(1) read; counts every kind; no new lock; portable C++17; tiny change. | Must be kept in step in 4 places; adds a small memory cost per section. | None for existing callers. | `REC` |
| B. Scan `_map` on request | Count entries whose `section` matches. | No state to maintain. | O(total entries) with the lock held: violates NFR-001 / AC-006. | None. | Rejected (spec NFR-001). |
| C. Per-section `std::atomic<size_t>` | Counters read without the lock. | Reads never touch the mutex. | The section-to-counter container still needs the lock or a concurrent map; adds complexity for no measurable gain at this cost level; harder to keep exact when a key changes section. | None. | Rejected (no benefit over A; evidence E-06). |
| D. Reuse `_indexPathToKey` + `_sectionHeaderKey` | Derive from existing indexes. | No new state. | Cannot count footers, other supplementary kinds or decoration views (E-02); FR-001 requires them. | None. | Rejected (E-02, E-03). |
| E. Native Promise via JS global `Promise.resolve/reject` | Host function returns a Promise built from the global constructor. | Native entry point itself "rejects" as spec FR-004/AC-007 state; JS wrapper stays thin. | Needs a Hermes run to confirm (not run here). | New host-object method only. | `REC` |
| F. Host function throws; JS wrapper converts to a rejection | Synchronous native call, `async` JS method. | Simplest native code. | The native entry point throws instead of rejecting, which differs from the spec's wording for direct native callers. | Same. | Fallback if E fails on device. |

## Not read or not verified

- `cpp/layouts/*` (do engines emit entries for empty sections; which section number sub-container items carry; E-17).
- `CollectionViewModule.cpp` default-cache registration (whether the default `_layoutCacheId` cache is in the registry that `getLayoutCacheForId` reads; the plan makes this an implementer check, TQ-03).
- `src/LayoutCache.ts` (a TS wrapper over the cache; not needed for this design but may list the cache's JS surface).
- `docs/architecture/` KB entries (not loaded; `7d2acbe` is unresolvable so they would stay `DOC`), `docs/BACKLOG.md` (spec found no entry).
- No test or build was run during planning. The known-red baseline (E-18) is from the doc, not re-run.
- Hermes behavior of a host function returning a JS `Promise`, and of a rejected Promise with an error object carrying a `code`: not verified.
