# Documentation debt

Known inaccuracies that need a source, metadata or documentation change. Fix each through a reviewed change; do not fold
them into unrelated work. Spans are at `7d2acbe`, relative to `packages/rn-collection-view/` unless stated. Status
and priority of product work live in the backlog, not here.

## Stale code comments (source changes)

| ID | Location | Problem | Evidence |
|---|---|---|---|
| DD-01 | `cpp/layouts/CompositionalLayout.cpp:201-202`, `:279-280`; `cpp/CollectionViewContainerShadowNode.cpp:191-192` | Describe the reverted B1.1 Yoga-dimension injection as active | `KB-062a` |
| DD-02 | `ios/RNCollectionSubContainerView.mm:73-75`, `:774-775`, `:802`, `:822`, `:1046-1049`; method name `_applyOrDeferScrollViewFrame` (`:806`) | Justify the removed gesture-time frame deferral by the reverted injection; `:1046-1049` and the method name still describe deferral | `KB-062a`, `KB-062` |
| DD-03 | `src/layouts/compositional.ts:8`; `cpp/layouts/CompositionalLayout.h:20-22` | Describe the pre-sub-container design ("Phase 1: vertical only"; `RNOrthogonalSectionView`) | `KB-092`, `CF-030` |
| DD-04 | JSDoc examples: `src/layouts/list.ts:320`, `:322`; `grid.ts:219`; `masonry.ts:208`, `:219`; `compositional.ts:14-15`; `src/components/CollectionView.tsx:385-387` (`CollectionView`, `riff/layouts`, `heightForItem`) | Use pre-rename size names and component name | `src/types/protocol.ts:279-291` |
| DD-05 | `src/components/CollectionView.tsx:1784-1789` | "Fabric background thread" comment; RN 0.83.4 has no background layout executor | `KB-092`, `KB-043` |
| DD-06 | `cpp/LayoutCache.cpp:220-223` | "No mutex needed" next to a line that takes `_mutex` | `KB-048c` |
| DD-07 | `src/components/SlotManager.ts:21`, `:79` | "default 4 per type" is wrong | `CF-023` |
| DD-08 | `src/types/window.ts:4` | Points to `REQUIREMENTS.md`, now historical at `docs/archive/REQUIREMENTS.md` | this move |
| DD-22 | `src/components/CollectionView.tsx:12-18`, `:508-513`, `:2771-2775`, `:2788-2790`; backlog B1.11 premise | Say that `Activity=hidden` measure-range cells are measured by Yoga. The source chain says they lay out at height 0 and are ignored; runtime is unconfirmed. Fix after `RV-02`. | `KB-100`, `CF-017` |
| DD-23 | root `README.md` (pool lifecycle; was `:301`) | **Historical problem (S1.1):** claimed recycled-slot hits reset cell-internal state. **Addressed in docs (2026-11-24 S1.1 final):** README aligned with option A (`CF-054`, `constraints.md` #2). Row kept for traceability; no source change required beyond README. | `CF-054`, `KB-003` |
| DD-24 | `cpp/LayoutCache.h:286-287`; `cpp/LayoutCache.cpp:832`; `src/components/CollectionView.tsx:110`, `:1720-1722` | Say `_mvcEnabled` gates the size-change path, or that `setMVCEnabled(false)` makes `snapshotAnchorIfNeeded()` a no-op. It does not read the flag (`LayoutCache.cpp:824-839`). Fix with backlog B1.15, which will make the comments true. | `KB-053`, `CF-011` |

## Package and repository metadata

| ID | Location | Problem | Evidence |
|---|---|---|---|
| DD-09 | `package.json` `repository`; `Riff.podspec` `homepage`, `source` | `TODO` URLs; the remote is `github.com/ue6549/riff` | files |
| DD-10 | `package.json` `files` | Lists `android`, which does not exist | `KB-085`, `CF-037` |
| DD-11 | `cpp/tests/rncv_tests`; `lib/` (122 files) | Tracked build artefacts; decide whether `lib/` stays tracked | `CF-035` |
| DD-12 | root `yarn.lock` | No root `package.json`; installs run in `packages/rn-collection-view/` (its own `yarn.lock`) | tree |
| DD-13 | `example/.nvmrc` (20.19.0) vs `example/package.json` `engines.node` (`>=20.19.4`) | Inconsistent Node requirement | files |
| DD-14 | `src/components/CollectionView.tsx:825` | `RNCV_DEBUG_CALLBACKS = true` ships debug callbacks and HUD | `CF-020` |

## Documents that need validation

| ID | Document | Problem |
|---|---|---|
| DD-15 | `docs/wip/COLLECTIONVIEW_INTERNALS.md` | Describes `example/components/CollectionView.tsx` (moved to `src/` in `3e3a5be`); line numbers approximate; not reconciled with the KB (`CF-030` lists it NOT_CHECKED) |
| DD-16 | `docs/wip/BACKLOG.md` | Product backlog last updated 2026-06-13; item statuses unverified; links to archived plans |
| DD-17 | `docs/wip/native-sanity-checklist.md` | Refers to `example/components/*NativeComponent.ts` wrappers that were removed; steps not re-run |
| DD-18 | `example/README.md` | React Native template text; `npm start` (port 8081) instead of `yarn start` (8082); `check:riff-link` and `sync:riff` scripts do not exist |
| DD-19 | `cpp/tests/LIST_LAYOUT_SPEC.md` row 5.4 | Wording looks inverted (`CF-049`, NOT_CHECKED) |
| DD-20 | `example/screens/comparison/VLIST_MANUAL_TESTS.md` and `VListManualTestsContent.ts` | Two copies kept in sync by hand |
| DD-21 | `docs/archive/` | Six pre-existing broken relative links (`README-internal.md:14-16`, `archived-plans/PERF-PLAN.md:263`, `:265`, `:274`); left as historical |

*S1.1 closure (2026-11-23):* `DD-22` and `DD-23` were first drafted as a second `DD-15` and `DD-16`, which collided with the entries above. The original `DD-15` and `DD-16` keep their IDs; the S1.1 entries were renumbered, and their references were updated. `DD-24` is new.
