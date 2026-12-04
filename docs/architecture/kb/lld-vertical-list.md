FILE: docs/architecture/kb/lld-vertical-list.md (successor of the A0-003 v4 vertical-list LLD; provenance only, see `../INDEX.md`)
STATUS: SUCCESSOR S1.1 of A0-003 v4 · AS_IMPLEMENTED (`7d2acbe`) · A0 conditionally accepted; S1 corrections reviewed 2026-11-20 (none touched this file); S1.1 corrections (2026-11-23, §13 "Revision S1.1") are drafts pending review. Nothing is runtime-verified. See `../INDEX.md`.
SOURCE PIN: `rn-collection-view` @ `7d2acbe` · React 19.2.0 · RN 0.83.4 · iOS
REVISION: v3 (A0-003 human review), v4 (audit), S1.1 (successor). Corrections are listed in §13, and each replaced statement is quoted there. Unit evidence (`SC-*`) is historical lab provenance (`../INDEX.md`, "Evidence and provenance"). Still not runtime-verified.
SCOPE: Knowledge depth **KD-2** (mechanism / arc42 runtime view; formerly "Level 2", see B §4; not a C4 diagram level) for the **iOS vertical list** only: `list()` layout, flat and sectioned data, sticky headers, `measureAhead`, SlotManager, MVC. Other families and H-section internals are out of scope (B §4). They appear only where they cross the vertical list's boundary.
LOCAL DEPENDENCIES: B, C, E, F, G. PROVENANCE ONLY (lab, not needed to use this file): A (v2). NOT LOCALLY REPRODUCIBLE: lab unit results (`V`, `T1`, `SC-nn` outcomes) and the six rows tagged "Historical (S1.1)" (`../INDEX.md`, "Evidence and provenance"). *(S1.1 closure; was "DEPENDS ON: A (v2), B, C".)* Evidence is in E (`KB-nnn`); findings are in F (`CF-nnn`); questions and validation are in G (`COQ-nn`, `RV-nn`, `SC-nn`).

# D. Vertical list: low-level design (consolidated)

**Conventions.**
- Plain statements are source-established at `7d2acbe` (labels in E).
- **[inferred]** marks an outcome that follows from the source but is not observed.
- **[static]** marks a number computed from the formulas in §4 for the stated geometry. It is not a measurement.
- **[open]** links to G.
- Nothing here is runtime-verified (A `EV-T8`).

---

## 1. Actors and boundaries

| Actor | Role in the vertical list |
|---|---|
| `Riff` (`CollectionView.tsx`) | Builds the layout context, runs `prepare`, holds `renderRange` / `measureRange` state, calls `SlotManager.sync`, renders cells and stickies |
| `list()` descriptor (`src/layouts/list.ts`) | Seeds heights, fingerprints, stashes, calls the JSI `computeSections` |
| C++ `ListLayout` and `LayoutCache` | Frames for every item, header and footer; the sorted range index; V/H versions |
| `CollectionViewModule::processScroll` and `WindowController` | Stable band, ranges, budget, measure range |
| `CollectionViewContainerShadowNode` | Places children from the cache; writes measured heights back |
| `RNCollectionViewContainerView`, `RNMeasuredCellView`, `RNScrollCoordinatedViewView`, `RNCVContentView` | Scrolling, positioning by tag, sticky transforms, hit-testing |
| React 19.2 `<Activity>` and Fabric | Hidden subtrees; mounting; the component-view recycle pool |

Boundary crossings:
- **H sections**: items excluded from SlotManager via `excludeIndices`; parent changes (§7.7).
- **Visual attributes**: not used by `list()`.

---

## 2. Identity model

Eight identities are in play. Confusing them caused most of the historical errors (A §7). **S1.1:** the former "Fiber / host view" row is split into React/Fiber identity, Fabric tag / ShadowNode family, and the native `UIView` instance. The last two follow different lifecycles (React Native framework source re-read at 0.83.4).

| Layer | Identity | Flat mode (`data`) | Sectioned mode (`sections`) | Lifetime | Evidence |
|---|---|---|---|---|---|
| Data | `dataKey` | `keyExtractor(item, i)` | `sectionedKeyExtractorCb` | The consumer's | `KB-001`, `KB-002` |
| Position | `dataIndex` / `flatIndex` | `i` | Flattened over headers, items and footers | Changes on every insert or delete | `KB-002` |
| Cache | `cacheKey` | **Positional**: `item-0-${i}`; no `itemKeys` are passed | `computeCacheKey` from section key plus item key | Rewritten on every prepare | `KB-001`, `KB-002` |
| Slot | `slotKey` = React `key` of the cell | `slot_${n}` | same | From creation (Case C) until discard (overflow or Phase 4) | `KB-003` |
| React / Fiber | Fibers of `RNMeasuredCell` → `CellWrapper` (`<Activity>`) → `MemoizedCellContent` → the consumer's `renderItem` output. Only the outer element is keyed (by `slotKey`). | Follows `slotKey`; a rebind passes new `item`/`index` props to the same Riff-owned Fibers. Consumer Fibers below are reused or replaced according to the type and key that `renderItem` returns. | same | Riff-owned Fibers: same as the slot. Consumer Fibers: consumer-determined. | `KB-003` |
| Fabric tag / ShadowNode family | Tag of the outer `RNMeasuredCell` host. A ShadowNode is cloned on commits, and a clone keeps its source's `family_` and so its tag (`ShadowNode.cpp:105-121`, `:202`, RN 0.83.4). | Follows the slot's host Fiber | same | While the host Fiber stays mounted. Not a guarantee beyond that. | `KB-004`, `KB-031` |
| Native component view (`UIView` instance) | The `UIView` that `RCTComponentViewRegistry` binds to a tag | Bound on the Create mutation by **dequeuing** from a per-component-type recycle pool, or created if the pool is empty. Unbound on Delete: `prepareForRecycle`, tag reset to 0, back to the pool. | same | From the tag's Create to its Delete only. A `UIView` instance can serve **different tags** over time, and a tag can get a different `UIView` after Delete/Create. It equals the slot lifetime **only if** the host is never deleted while the slot lives (S1.1, conditional). | `RCTComponentViewRegistry.mm:43-69`, `:90-122` (pool max 1024, `shouldBeRecycled`); `RCTMountingManager.mm:55`, `:67`; §6; `KB-036` |
| Content views | UIViews of the consumer's subtree | Exist only while the cell's Activity is visible | same | Shorter than the host | `KB-030` |

Consequences:
- **S1.1 (corrected): Riff-owned identity follows the slot, not the item.**
  - FACT: a slot can be rebound to another `dataKey` (Case B). Index shifts release and rebind every shifted survivor (`KB-003`, `KB-023`). Riff adds no item key below the slot key (`KB-003`).
  - FACT: release deletes the item's `dataKey → slot` mapping (`SlotManager.ts:216`), so a returning item gets a LIFO pool slot (Case B) or a new one (Case C), not necessarily its old slot. A pooled slot stays mounted and hidden, with its Fibers, until it is rebound or discarded (`:224-231`, `:321-330`).
  - RISK (`RUNTIME_UNVERIFIED`): accidental migration. Unhandled consumer `useState`/`useRef` in a reused subtree is displayed for another item (`CF-001`, `RV-03a`).
  - CONTRACT (option A, maintainer decision, 2026-11-23): Riff preserves slot-owned React identity and does not reset consumer state on rebind. React type and key reconciliation decides whether a consumer subtree is reused. Consumers own item-specific state: reset it, key by item ID, or externalise it. A reset utility is in the backlog (B3.6). Continuity across eviction, remount or slot reacquisition is not guaranteed. The full statement is `docs/engineering/constraints.md` #2. *(Superseded proposal: "item-specific state must not migrate to another logical item on rebind".)*
  - *(S1, superseded: "Local state follows the slot, not the item… the consumer's `useState`/`useRef` move with it".)*
- **In flat mode the cache key is positional.**
  - `getItemLayoutAt` and `apply()` remove look up by `keyExtractor` and therefore miss (`KB-001`, `CF-012`).
  - Stashed heights follow position, so a prepend inherits the old item 0's height **[inferred]** (`KB-006`, `CF-013`).
- In sectioned mode, headers and footers are not reachable through `getItemLayoutAt` (`KB-002`).

---

## 3. Prepare pipeline (render phase, JS thread)

```mermaid
sequenceDiagram
  participant R as Riff render (useMemo)
  participant L as list.prepare
  participant C as LayoutCache (C++)
  R->>L: layoutContext (sections, widths, measuredHeightForItem)
  L->>C: measuredHeightForItem(i, s) × n (JSI)
  Note over L: heights: measured → estimatedHeightForItem → estimatedItemHeight ?? 44
  L->>C: fingerprint changed? stashHeights() by key
  L->>C: computeSections (JSI wrapper)
  C->>C: clear() then computeSectionFromCache: V items → Placeholder
  L->>C: debug getAttributes('item-0-header'), getTotalContentSize
```

1. `prepare` runs inside `useMemo` during render (`CollectionView.tsx:1730-1768`, `KB-005`). It can run in renders that React later discards; snapshot `apply()` commits in `startTransition` (`2126-2127`), so this can happen **[inferred]** (`CF-021`, `COQ-13`).
2. **Height seeding** (`list.ts:115-133`): measured (JSI `measuredHeightForItem(i, s)`, **by index**) → `estimatedHeightForItem` → `estimatedItemHeight ?? 44`. That is O(n) JSI calls per prepare (`KB-008`).
3. **Stash** (`list.ts:210-231`). The fingerprint is `${width}x${height}` for V (only the width for H), plus per-section count, header and footer heights and decoration flags. It does **not** include item keys. When it changes, measured heights are stashed **by cache key** (`KB-006b`). During compute, once the cleared cache has no `existing` entry, the size is resolved in this order: stash by key, then the step-2 height by index (`ListLayout.cpp:62-82`). **v4:** after `computeSections`, `list.ts:244` calls `clearStash()` on every prepare. `clear()` itself keeps the stash. The lifecycle is `stash → clear → compute → clearStash` (`KB-097`; `LayoutCache.h:143`). *(v3 text, superseded in v4: "`list.ts` never calls `clearStash()` … (`KB-093`)"; and "Without a fingerprint change, a key present in the **last** stash gets that stale stashed height … unit-confirmed (`SC-04` probe; `CF-052`)". KB-093 is REFUTED, CF-052 is RETRACTED, and the probe omitted `clearStash`.)* Consequences:
   - In a prepare **with** a fingerprint change, keys in the stash get their own measured size from before the clear: key-following (`KB-006d`).
   - In a prepare **without** one, the stash is empty, so every key uses the step-2 height by index. Step 2 reads the previous keys, so heights follow **position** (`KB-006e`).
   - In flat mode keys are positional, so on a prepend the new item at index 0 inherits the old item 0's height (unit-confirmed, `KB-006c`).
4. **The JSI `computeSections` wrapper clears the cache** (`ListLayout.cpp:1151-1160`), then computes. With `existing == null`, every V item is written as **Placeholder** (`ListLayout.cpp:988-992`) (`KB-007`). `SizingState::Dirty` is never assigned by shipped code (`KB-066`; v4: a consumer's custom layout could assign it through the public TS type).
5. Debug reads on every prepare (`list.ts:247-249`, `KB-064` family, `CF-013`).
6. **During the commit's layout pass** (JS thread for React commits, `KB-040`; main thread for constraint commits, `KB-041`), the container ShadowNode's `layout()` writes measured sizes back (`KB-098`). **S1.1 (corrected):**
   - Yoga lays out the children first.
   - Deltas against the cached size above 0.5 pt are collected (`KB-099`). Zero heights from hidden cells are ignored (`CollectionViewContainerShadowNode.cpp:544`, `KB-032`).
   - The MVC anchor is snapshotted. The engine's `applyMeasurements` cascades the change to later items inside a V batch, and `endVBatch` bumps only `_vVersion` (`KB-010`).
   - The frames are re-read and published as state (`KB-098`).
   - *(S1, superseded: "**After commit**, the container ShadowNode `layout()` writes measured heights back to the cache inside a V batch.")*
7. The content extent does not shrink after measurement until the next prepare (`KB-009`, `CF-032`).

**Cache entry count** after prepare is items + headers + footers (+ decorations) across **all** data. It does not depend on the window. Every prepare rewrites all of it.

---

## 4. Range computation

`processScroll` is called synchronously from JS `onScroll` (`KB-013`). It reads the native scroll snapshot (`L-02` in A) and does the following:
- **Stable band:** it skips recomputation when the offset is inside the band **and `_version` is unchanged**. It does not look at `_vVersion`, `renderMult`, `mws`, `measureAhead`, viewport size or item count (`KB-010`, `KB-018`, `CF-004`, `CF-027`).
- **Range search** (`findDualRangeByPrimary`, `LayoutCache.cpp:618-719`; `KB-014`): it holds the mutex and searches a sorted index that skips decorations.
  - An entry with primary position `pos` and size `size` is in range `[lo, hi)` **iff `pos + size > lo` and `pos < hi`**.
  - The result is the min and max `flatIndex` over the matches.
  - An empty visible result falls back to the render range.
- **Visible range:** `[offset, offset + vp)`.
- **Raw render range at rest:** `[offset − rm·vp, offset + vp + rm·vp)`. While scrolling it is direction-biased; the speed formula is not restated here (A §6 C5 reproduces the results).
- **Budget** (`WindowController.h:156-182`; `KB-015`):
  - `budget = max(visibleCount, ceil(mws · vp · cols / stride))`, with `cols` truncated to `int` (`CF-027`).
  - The trimmed range is centred on `round(visibleMid)` and clipped to the raw render range.
- **Measure range** (`CollectionViewModule.cpp:714-721`; `KB-016`): `ahead = ceil(measureAheadMult · vp / stride)`, so the measure range is `[budgetedFirst − ahead, budgetedLast + ahead]`.
- **JS pad:** ±1 on the render range (`CollectionView.tsx:1933-1938`, `2374-2379`; `KB-017`).
- **Re-render trigger:** `setRenderRange`. On `_lcvChanged`, JS re-renders only if contentSize changed (`KB-011`).

**Worked defaults [static]** (A §6 C5; `KB-019`). Inputs: vp 844, uniform stride 44, offset 10000, `renderMultiplier` 0.5, `mountedWindowSize` 2.0.

| Quantity | At rest | Maximum speed (down) | `measureAhead = 1` |
|---|---|---|---|
| Visible | [227..246] (20) | — | — |
| Raw render | [217..256] | [222..270] | — |
| Budget | 39 | 39 | 39 |
| Budgeted | [218..256] | [222..260] | [218..256] |
| Padded render **R** | [217..257] = **41** | [221..261] = **41** | 41 |
| Measure | — | — | [198..276] = 79, so **M = 38** measure-only |
| Auto pool **P** | max(41, 2·0, 8) = **41** | 41 | **41** (measure range excluded, `KB-029`) |

Variable heights, real velocities and the H window term change these numbers, and none of that has been measured (`COQ-01`, `RV-01`).

---

## 5. SlotManager (`src/components/SlotManager.ts`)

**Inputs to `sync()`:**
- the render range;
- the measure range (or null);
- accessors: `getDataKey`, `getItemType`, `getCacheKey`, `getSectionIndex`, `getKind`, `getItem`;
- `dataLength`;
- `stickySet`;
- `excludeIndices` (H-windowed-out items);
- `renderGen`.

**Pool key:** `itemType` when `crossSectionRecycling` is true (the default, `CollectionView.tsx:1183`, `SlotManager.ts:91`), otherwise `${sectionIndex}|${itemType}` (`410-412`; `KB-028`).

**`maxPoolSize`** is overwritten on every render (`KB-029`):
- `recyclePoolSize`, if the consumer provided one;
- otherwise `max(renderLast − renderFirst + 1, 2 · widestHWindow, 8)` (`CollectionView.tsx:3230-3233`).

It caps **each** pool key separately and **excludes the measure range** (`CF-017`).

| Step | Lines | Behaviour | Evidence |
|---|---|---|---|
| Short-circuit | 163–189 | Returns the previous map if the render range, measure range, length, exclude-set hash and `renderGen` are all unchanged. Phase 4 trims therefore happen only on non-short-circuited syncs. | `KB-022` |
| Phase 1: needed set | 191–203 | `[min(rf, mf) .. max(rl, ml)] ∩ [0, dataLength)`, minus `stickySet`, minus `excludeIndices` | `KB-022` |
| Phase 2: release | 205–233 | For each **non-pooled** slot, `stillNeeded = needed.has(dataIndex) && dataIndex < len && getDataKey(dataIndex) === slot.dataKey`. If not needed: delete the `dataKeyToSlot[slot.dataKey]` mapping. If the pool has room (`pool.length < maxPoolSize`), push the slot, set `isPooled = measureOnly = true` and **keep** the stale `dataKey` and `item`. Otherwise `activeSlots.delete`, which unmounts it. | `KB-023` |
| Phase 3, Case A | 240–266 | The needed `dataKey` is already mapped to a live slot: update index, cacheKey, section, kind, `measureOnly` and item. `itemType` is **not** updated. The pooled-promotion branch (245–253) is **unreachable**, because Phase 2 removed the mapping. | `KB-024`, `CF-023` |
| Phase 3, Case B | 268–299 | Pop (**LIFO**) from the pool of the new index's key. Delete the old mapping only if it still points to this slot (guard 280–286), then rebind everything, including `itemType`, and map. The pool is filled in Phase 2 iteration order, i.e. `activeSlots` insertion order = **slot creation order, not index order**. Phase 3 visits needed indices lo → hi. So the lowest entering index gets the most recently released slot (`SC-02` T02/T03/T05). | `KB-025` |
| Phase 3, Case C | 301–319 | New `slot_${n}`; `lastColdMounts++` | `KB-026` |
| Phase 4: trim | 321–332 | While `pool.length > maxPoolSize`: `shift()` (oldest first) and `activeSlots.delete`. It deletes `dataKeyToSlot[slot.dataKey]` **without** the Case B guard. | `KB-027`, `CF-002` |

**Invariants the code relies on**, and their status:

| Invariant | Status |
|---|---|
| One live slot per `dataKey` | Holds through Phases 2 and 3 because of the Case B guard. Phase 4 can break it (`CF-002`, **[inferred]**, unit-testable `SC-03`). |
| A pooled slot has no mapping | Holds (Phase 2 deletes). This is what makes Case A's pooled branch dead. |
| A pool never exceeds `maxPoolSize` after a non-short-circuited sync | Holds (Phase 4). A pool can only exceed it when `maxPoolSize` shrinks: a smaller render range, a smaller H window, or a prop change. |
| `slot.itemType` matches the item's type | Can be stale after Case A when an item's type changes under the same key (`CF-023`) |
| `reset()` clears all state | It is never called, and it does not reset `_prevExcludeHash` / `_prevRenderGen` (`CF-023`) |

---

## 6. Resource layers per slot state

The slot state determines what exists in each layer.

| Slot state | SlotManager | Fiber | Activity | Outer host (`RNMeasuredCell`) ShadowNode / UIView | Content ShadowNodes | Content UIViews | RN recycle pool | Cache entry |
|---|---|---|---|---|---|---|---|---|
| **Active, in render range** | `activeSlots`, mapped | Yes | visible | Mounted at the measured or estimated frame | Yes | **Mounted** | — | Yes (for all data) |
| **Measure-only** (in the measure range, outside render) | mapped, `measureOnly` | Yes | **hidden** | **Mounted, empty**, at the estimated frame (zero-height guard) | Cloned with `display:none` (Hidden trait) | **Not mounted** (the differ skips Hidden) | — | Yes; stays Placeholder **[inferred]** |
| **Pooled** | `activeSlots`, `isPooled`, unmapped, stale `dataKey` | Yes (old props) | hidden | **Mounted, empty**, at the **old** cacheKey's frame | Hidden | **Not mounted**; previously mounted content views are deleted | Deleted content views are enqueued here if recyclable and the pool count is ≤ 1024 before the push | Yes |
| **Discarded** (overflow or Phase 4) | gone | Unmounted | — | Deleted, then enqueued to the RN pool | Deleted | Deleted, then RN pool | Up to **1025** per component type; LIFO; main thread; cleared on memory warning | Yes |
| **Sticky** (not a slot) | excluded (`stickySet`) | Own key | — | `RNScrollCoordinatedView` | Yes | Mounted when windowed (1 before, 2 after) | No `prepareForRecycle`, and the RN base resets no layer state | Yes |

Evidence: `KB-030`–`KB-036`, `KB-038`.

- Whether empty hosts are visible or hit-testable is **[open]**. Hit-testing excludes only hidden or alpha < 0.01 views (`KB-060`, `COQ-12`, `CF-019`).
- Whether a deleted view is dequeued by a create **in the same mount transaction** (the Delete vs Create order) is **RUNTIME_UNVERIFIED** by human decision (`COQ-14`).

**Why "pre-render, not pre-measure"** (`measureAhead`):
- Measure-only cells reconcile their Fiber subtree, and initial hidden mounts go through OffscreenLane (`ReactFabric-prod.js:5451-5512`).
- The cloned hidden ShadowNodes get `display:none`. Yoga gives them height 0, and the container ignores zero heights (`KB-032`).
- So no measurement reaches the cache before the cell enters the render range **[inferred end-to-end]**, and no content UIViews are created early (`CF-017`, `RV-02`).

---

## 7. Quantitative lifecycle model

**Notation.**

| Symbol | Meaning |
|---|---|
| R | Padded render count |
| M | Measure-only count |
| P | `maxPoolSize` per pool key |
| k | Items shifted per sync |
| c | Content UIViews per cell (the consumer's) |
| N | Number of cache entries (all data) |
| T | Number of item types |
| S | Number of sections |

**Assumptions:**
- one item type and `crossSectionRecycling = true` unless a case says otherwise;
- no sticky items inside the range;
- every sync is non-short-circuited.

**Three mount layers (v3).** "Mount" no longer appears unqualified. The three layers change at different times:

| Layer | Created when | Destroyed when | Not affected by |
|---|---|---|---|
| **Fiber mount** (React subtree under `key = slotKey`) | Case C creates a slot, or React remounts on a parent change (`KB-037`) | The slot is discarded (Phase 2 overflow, Phase 4 trim) | Pooling, measure-only, Case B rebind |
| **Outer host mount** (`RNMeasuredCell` ShadowNode + UIView, one Fabric tag) | With the Fiber mount, because the host is outside `<Activity>` (`KB-031`) | With the Fiber unmount | Pooling, measure-only, Case B rebind: a pooled or measure-only slot keeps an **empty** host |
| **Content-view mount** (consumer UIViews under the host) | The Activity becomes visible at commit: a Case C slot in the render range, a pooled slot popped into the render range, measure-only → render | The Activity becomes hidden at commit (pooled, or render → measure-only), or the slot is discarded | A release and re-pop **within one sync**: the slot ends visible, so there is no Activity flip, and the content is reconciled by the consumer's diff **[inferred]** |

`lastColdMounts` counts Case C only, i.e. Fiber + host mounts originating in SlotManager. It does not count content-view creates or parent-change remounts (`KB-026`, `KB-037`). "Rebind" means a Case B prop change on a live Fiber. RN-pool reuse of created native views is **RUNTIME_UNVERIFIED** (§6).

Formulas follow §5 exactly. Numbers use the §4 defaults (R = 41, P = 41, M = 38) and are **[static]**. Numbers marked ILLUSTRATIVE use made-up inputs.

### 7.1 Summary table (state after the sync completes)

Column 9 counts **Fiber (+ outer host) mounts / unmounts**; content-view creates and deletes are split out in §7.1a.

| Case | Active non-pooled | Pooled-hidden | Fibers | Outer host UIViews | Inner content UIViews | Views deleted to the RN pool | Cache entries | Fiber + host mount / unmount; rebinds |
|---|---|---|---|---|---|---|---|---|
| **1. Incremental scroll** by k ≤ R | R (41) | 0 (k transiently inside the sync) | R | R | R·c | 0 hosts; content per consumer diff **[inferred]** | N (unchanged; no prepare) | 0 / 0; rebinds k |
| **2a. Disjoint jump**, P < R (e.g. `recyclePoolSize = 10`, ILLUSTRATIVE) | R | 0 | R | R (R−P new tags) | R·c | (R−P)·(1+c) = 31·(1+c) | N | (R−P) / (R−P) = 31 / 31; rebinds P = 10 |
| **2b. Disjoint jump**, P = R (auto default) | R | 0 | R | R | R·c | 0 hosts | N | 0 / 0; rebinds R = 41 |
| **2c. Disjoint jump**, P > R (e.g. 60) | R | 0 | R | R | R·c | 0 hosts | N | 0 / 0; rebinds R (identical to 2b) |
| **3a. Contraction** R1 → R2 ⊂ R1 (auto P = R2) | R2 | min(R1−R2, R2) | R2 + pooled | R2 + pooled (pooled hosts empty) | R2·c | Content of pooled cells: pooled·c **[inferred]**; discarded: (R1−R2−pooled)·(1+c) | N | 0 / max(0, R1−2·R2); Activity hide for pooled |
| ILLUSTRATIVE 41 → 30 | 30 | 11 | 41 | 41 (11 empty) | 30·c | 11·c | N | 0 / 0 |
| **3b. Expansion** R2 → R1 (pooled Q available) | R1 | 0 | R1 | R1 | R1·c | 0 | N | max(0, R1−R2−Q) mounts; rebinds min(Q, R1−R2) |
| **4a. Cross-section, 2 types, flag on**: leave {a_A, a_B}, enter {e_A, e_B} | R | Σ_t max(0, a_t − e_t), capped at P per type | R + pooled | same | R·c | 0 while under the cap | N | Σ_t max(0, e_t − a_t − pool_t) mounts |
| ILLUSTRATIVE: leave 3A + 1B, enter 1A + 3B, empty pools | R | 2 (type A) | R + 2 | R + 2 | R·c | 2·c (content of pooled A) | N | 2 mounts (B) |
| **4b. Same, flag off** (pool key `s\|t`) | R | the leaving slots go to **their own** (s, t) pools, each capped at P | R + pooled | same | R·c | pooled·c | N | **Σ over entering (s, t) of max(0, e_{s,t} − pool_{s,t})**, where pool_{s,t} is that pool's length after this sync's Phase 2. It is not "k per section change": it depends on what earlier syncs left in the entering section's pool (`SC-02` T11: cold 3, 0, 2, 5). Retention ≤ P × visited (s, t) keys ≤ S·T·P (`CF-003`). |
| **5. Insert or delete** of j items at index i ≤ renderFirst | R | 0 if P ≥ R | R | R | R·c | 0 hosts | **N ± j, all rewritten** (prepare) | 0 / 0 if P ≥ R; else (R−P) / (R−P) (`SC-02` T08). **Rebinds R**: every slot is released and re-popped. The pairing is the reverse of release (creation) order, not an index reversal; an item keeps its slot only by coincidence (`SC-02` T05: none; T06: one). |
| Same, i inside the range | R | 0 | R | R | R·c | 0 | N ± j | Rebinds ≈ R − (i − renderFirst) (indices ≥ i only); the rest stay Case A |
| **6a. `measureAhead = 1`, steady scroll** by k | R + M (79) | 0 | R + M | R + M (M empty) | **R·c only** | 0 | N | 0 / 0; rebinds k (top releases feed bottom measure-only); k cells become visible, so k·c content views are created **[inferred]** |
| **6b. `measureAhead = 1`, disjoint jump** (auto P = R) | R + M | 0 | R + M | R + M | R·c | M hosts (38) plus c for each discarded slot that was visible | N | **M / M = 38 / 38**; rebinds R = 41. Which slots are discarded follows `activeSlots` insertion order; which new indices get Case B vs Case C follows the needed-set order (lo → hi). So the content-view churn lies between 0 and min(M, R)·c **[inferred]**. |
| **7. Sticky / H boundary** | see §7.2 | — | — | — | — | — | — | — |

### 7.1a Mount accounting by layer (v3)

Content-view counts are per cell (×c) and come from Activity flips only; consumer-internal diffs are excluded **[inferred]**.

| Case | Fiber mount / unmount | Outer host create / delete | Content-view create / delete (Activity) | Unit evidence |
|---|---|---|---|---|
| 1. Incremental by k | 0 / 0 | 0 / 0 | 0 / 0: the k released slots are re-popped in the same sync and stay visible | T02 |
| 2a. Disjoint, P < R | (R−P) / (R−P) | (R−P) / (R−P) | (R−P)·c / (R−P)·c: new Case C slots / discarded slots | T09 (P = 2) |
| 2b/2c. Disjoint, P ≥ R | 0 / 0 | 0 / 0 | 0 / 0 (all re-popped in the same sync) | T09 (P = 5, 10) |
| 3a. Contraction (pooled q) | 0 / discarded | 0 / discarded | 0 / q·c (Activity hides) plus discarded·c | T04 |
| 3b. Expansion (Q pooled) | Case C deficit / 0 | same | (popped + Case C)·c / 0 | — |
| 4a. Flag on, type mismatch | Σ_t deficit_t / 0 | same | deficit·c / surplus·c (surplus pooled) | T13 |
| 4b. Flag off, section change | Σ (s, t) deficits (formula above) / overflow discards | same | cold·c / pooled·c | T11, T12 |
| 5. Insert/delete above the window | 0 / 0 if P ≥ R | 0 / 0 | 0 / 0; every Fiber gets new props (rebind) | T05–T08 |
| 6b. `measureAhead`, disjoint jump | M / M | M / M | ≤ min(M, R)·c, depending on which discarded slots were visible | T10 |

### 7.2 Notes on the cases

- **Case 1.** Phase 2 releases the k slots that left (pool size k ≤ P). Phase 3 Case B pops them **LIFO** for the k entering indices, visited lo → hi. The pairing is therefore the reverse of Phase 2 release order. Release order is slot creation order, which matches index order only before any re-pairing (Opus `LLD-S3` refinement in A, corrected v3). A short reversal does **not** return items to their original slots (`SC-02` T03). Fibers and host tags stay stable. Content reconciliation depends on the consumer's element types **[inferred]**. If frames are skipped and k reaches R, the case becomes Case 2.
- **Case 2.** Release happens before acquire, so with P ≥ R no mount happens even for a full jump. With P < R, R−P cells are unmounted and the same number of fresh slots are mounted in one commit. Whether those creates reuse the just-deleted views is **RUNTIME_UNVERIFIED** (Delete vs Create order, `COQ-14`).
- **Case 3.** A contraction pools the released slots while the pool has room. The auto P shrinks to R2 in the same render (`KB-029`). If pools already held more than the new P (from earlier contractions or a different H window), Phase 4 trims the oldest first (`shift`). That is the trigger condition for the stale-key deletion (`CF-002`). Expansion pops pooled slots LIFO, and their Activity flips to visible, so content views are created only then.
- **Case 4.** With the flag on, mismatched type mixes leave surplus slots of one type pooled while the other type cold-mounts. With the flag off, leaving slots go to the old section's pools and entering items draw from the new section's pools. Cold mounts are the entrants whose (s, t) pool is empty after this sync's releases: a first visit to a section cold-mounts all its entrants, while a revisit reuses what earlier syncs left there (`SC-02` T11: cold 3, 0, 2, 5). Each (section, type) retains up to P (`KB-028`, `CF-003`). Retention is bounded only by P × visited (s, t) keys.
- **Case 5.** Every slot whose index shifted fails `stillNeeded` (its key at its index changed), so it is released and its mapping deleted. Case A then misses, and Case B rebinds in reverse release order. An item that keeps its slot does so only by arithmetic coincidence (`SC-02` T05–T07). Consumer local state whose Fibers survive the rebind would be displayed for another item. This is a RISK, `RUNTIME_UNVERIFIED` (`KB-003`, `CF-001`, correction 1; S1.1, superseding "Consumer local state migrates between items"). The cache is fully rewritten by prepare.
  - In flat mode, positional keys mean measured heights stay at their **positions**, not with items **[inferred]** (`CF-013`).
  - Same-index, same-key updates without a data-reference or `extraData` change can leave `slot.item` stale (`CF-025`).
- **Case 6.** Measure-only slots are full Fibers with empty hosts. The auto pool ignores M, so a disjoint jump discards M slots and cold-mounts M new hidden ones (`CF-017`). `measureAhead` thus costs Fibers plus empty host views, but buys no measurement **[inferred]** (`RV-02`).

**Case 7: sticky and H boundaries.**
- **Stickies.**
  - Sticky indices are excluded from SlotManager (Phase 1). They are rendered separately with stable keys and windowed (1 before, 2 after the current section).
  - The sticky element type can flip under a stable key (`KB-039`).
  - Recycled sticky views keep their layer transform, because no `prepareForRecycle` exists and the RN base resets no layer (`KB-038`, `CF-008`).
- **H boundary.**
  - Items of an H section that are inside the V render range but outside the H window are in `excludeIndices`, so they are released (Phase 1/2).
  - A slot rebound across a V ↔ H or H ↔ H parent boundary changes its React parent. React therefore **remounts** it, while SlotManager counts a Case B rebind **[inferred]** (`KB-037`, `CF-007`).
  - Mount events at the boundary are therefore under-reported by `lastColdMounts`.
  - `2 · widestHWindow` enters P (`KB-029`).

---

## 8. Threading for the vertical list

| Operation | Thread | Locking | Notes |
|---|---|---|---|
| `prepare` (stash → clear → compute) | JS (render phase) | Per call | **Not atomic** as a sequence. A main-thread reader can observe the cleared or partial cache **[inferred]** (`KB-050`, `CF-005`). |
| `SlotManager.sync` | JS | none (JS) | — |
| ShadowNode `layout()`, React commit | JS | Per call. V measurement in `beginBatch` / `endVBatch` (there is no `beginVBatch`; locks; `_batchDepth` is an `int`). | Runs in the optimistic attempt **outside** the ShadowTree commit lock. Writes from a failed attempt persist (`KB-044`, `CF-006`). `setStateData` is applied in place (`KB-045`). |
| ShadowNode `layout()`, constraint commit (rotation, resize) | **Main** | same | Concurrent with JS-thread writes. A cross-thread write inside an open batch can be attributed to the wrong version **[inferred]** (`KB-041`, `KB-049`, `CF-005`). Frequency **[open]** (`COQ-04`). |
| `processScroll` | JS (sync JSI from `onScroll`) | Range search under the mutex | Reads the snapshot (`KB-013`) |
| Sticky `getAttributes`, `getAttributesForKeys`, `setProgrammaticScrollActive` | Main | Per call | `KB-051` |
| Stash getters, `clearStash` | Any. **v4:** JS prepare, and the native Grid/Compositional `applyMeasurements` path (not the V list path) | **Unlocked** | `KB-048`, `CF-009`, `CF-053` |
| Mount / RN recycle pool | Main | — | `KB-036` |

There is no background thread (`KB-043`). The repository comment at `CollectionView.tsx:1784-1789` that claims one is drift (`CF-030`).

---

## 9. Maintain visible content position (MVC)

- **Size-change MVC is always active.** `_mvcEnabled` is never checked; `snapshotAnchorIfNeeded()` and `snapshotAnchor()` ignore it, and the C++ unit test asserting a no-op (`MVCCorrectionTest.cpp:201-215`) is vacuous (`KB-053`, `KB-053b`, `CF-011`).
- **Mutation MVC** is gated in JS: `apply()` → `snapshotAnchor()` runs only if the prop is true. The JS default is `false`, the native spec default is `true`, and the native view never reads the prop (`KB-053`, `CF-024`).
- **Hazards [inferred]:**
  - a stale `updateState:` can consume the one-shot anchor;
  - the absolute correction overwrites the user's in-flight scroll delta (`KB-054`; `COQ-03`, `RV-03b`).
- **Not checked:** deleted anchors, UIKit offset clamping and pending scroll targets (A §4.10 `Gemini/initial/LLD-7`; `COQ-15`, `RV-03b`).
- **CONTRACT (final maintainer decision, 2026-11-24, `COQ-10`, `KB-053`):** default and omitted prop = **false** → both paths off; **true** → both on. Intentionally changes today's always-on size-change path. **GAP:** B1.15. **VALIDATION:** moving-anchor unit test + `RV-03b` prop-off. Bullets above are FACT at `7d2acbe`.
- **Policy questions** are in G: whether `prepare` should preserve Measured state (`COQ-11`). *(S1.1 closure: "whether MVC=false should disable size-change MVC (`COQ-10`)" is decided.)*

---

## 10. Failure paths and edge cases (index)

| Situation | Mechanism | Finding | Validation |
|---|---|---|---|
| Overestimated heights, no scroll after measurement | `_vVersion` is invisible to the band, polling and the synthetic `onScroll`, so the range stays stale | `CF-004` | `RV-01` |
| Insert or delete above the window | Mass LIFO rebind (FACT); possible consumer-state migration (RISK, unverified; S1.1, was "state migrates") | `CF-001` | `RV-03a`, `SC-02` |
| `maxPoolSize` shrinks while stale keys are re-entering | Phase 4 deletes the live mapping, giving duplicate slots (**unit-confirmed**, `SC-03`; reachability open). **v4:** the general precondition is that a pooled slot whose stale key is mapped to a live slot gets trimmed. It is also reached when the key re-entered in an **earlier** sync, or after a `setCrossSectionRecycling(false→true)` pool merge (`KB-027a`, `KB-096`). Negative controls show no duplicate without a trim of such a slot. | `CF-002` | `SC-03` (done); audit A1–A6 (`runs/A0-003-validation/audit/ts/`); runtime reachability (RV-18) |
| ~~Prepare without a fingerprint change, for a key re-measured since the last stash~~ | **v4: row withdrawn.** *(v3: "The stale stash wins over the fresh index-seeded height (unit-confirmed)".)* The stash is cleared on every prepare (`KB-097`), and the faithful sequence uses the fresh seed (99). | `CF-052` (RETRACTED) | `runs/A0-003-validation/audit/cpp/CF052_FaithfulReproduction.cpp` |
| `crossSectionRecycling = false` with many sections | Retention grows | `CF-003` | `RV-06` |
| Rotation during a JS commit | Main-thread `layout()` concurrent with JS writes | `CF-005` | `RV-04` |
| ShadowTree commit retry | Cache writes from the failed attempt persist | `CF-006` | `RV-04` |
| StrictMode / Fast Refresh | Cache destroyed without recreation; raw `[this]` | `CF-010` | `RV-05` |
| Flat mode with `keyExtractor`, imperative APIs | Positional cache keys | `CF-012` | `SC-04` |
| `measureAhead > 0` | No measurement; M discards on jump | `CF-017` | `RV-02` |
| Pooled hosts at old frames | Possibly visible or hit-testable | `CF-018`, `CF-019` | `RV-07` |
| Sticky recycled | Stale transform | `CF-008` | `RV-08` |
| Discarded render in a transition | Cache side effects from `prepare` | `CF-021` | `RV-09` |
| Activity unavailable (fragment fallback) | Pooled cells render visibly | `CF-022` | `SC-05` |

---

## 11. Test seams

| Seam | Exists? | What it can decide | Link |
|---|---|---|---|
| C++ `ListLayout` / `LayoutCache` GoogleTest (out of tree; CTest registers 0) | Yes. Historical `EV-T1`: 94 + 2 + 11 + 3 pass. **v3:** reproduced from a clean `git archive` (`SC-09`, 111/112, Grid H stash red). | Prepare, stash, MVC math | `KB-080`, `CF-035` |
| `WindowController` (header-only) | No repo test. **v3:** the A0-003 harness has 6 tests, all PASS (`SC-01`). | Budget, `int cols` truncation, measure range | `SC-01`, `CF-034` |
| `findDualRangeByPrimary` boundaries | No repo test. **v3:** 4 harness tests, all PASS (`SC-01`). | Strict inclusion at both ends | `SC-01` |
| `processScroll` band vs `_vVersion` | No repo test. **v3:** version layer, 5 PASS; band layer NOT_RUN (needs a JSI runtime) (`SC-06`). | `CF-004` at unit level | `SC-06` |
| `SlotManager` (pure TS) | The example test **does not compile** (imports a missing module). **v3:** the A0-003 standalone harness has 17 characterization tests (PASS) and the SC-03 invariant (FAIL = duplicate confirmed). | Case A/B/C, LIFO pairing, Phase 4 stale key, cross-section | `SC-02`, `SC-03`, `CF-036` |
| ShadowNode `layout()` / zero-height guard | No test | `measureAhead` semantics | `RV-02` |
| iOS views (hit-test, sticky recycle, MVC) | No test | — | `RV-03b`, `RV-07`, `RV-08` |

---

## 12. Validation of this artifact

- **Prompt §3 mandatory corrections**, all reflected:
  1. Index-shift rebinding: §5 Phase 2, §7 Case 5.
  2. Hidden Activity, no content UIViews, host mounted: §6.
  3. Pre-render, not pre-measure; auto pool excludes the measure range: §6, §7 Case 6.
  4. Pool semantics: §5.
  5. Resource layers: §6.
  6. Threading: §8.
  7. Cache and window geometry: §3, §4.
  8. Freshness: header, §11.
  9. Extra findings: §10.
- **Prompt §4 cases**, all present in §7.1: incremental; disjoint below, at and above the cap; contraction and expansion; cross-section on and off with 2 types; insert and delete; `measureAhead` with the auto pool; sticky / H boundary. The formulas are those of §5. Default numbers are [static] and reproduce A §6 C5. Other numbers are ILLUSTRATIVE.
- **Consistency with A.**
  - The RN pool is 1025 (A §4.10).
  - Case A's pooled branch is dead (A §2.4).
  - V items are Placeholder after prepare (A §2.4).
  - The Phase 4 stale key is `A0-003/NEW-02`.
  - Delete vs Create order is RUNTIME_UNVERIFIED (A §8 item 2).
- **Unsupported certainty.** Content-view counts depend on the consumer (c), and their reconciliation is [inferred]. No count is presented as observed.

---

## 13. Revision log (v3, A0-003 human review)

Each entry gives the location, the superseded wording (quoted), the replacement, and the evidence. No claim, finding or retraction ID was removed or renumbered.

| # | Location | Superseded wording | Now | Evidence |
|---|---|---|---|---|
| D3-1 | Header SCOPE | "Level 2 (arc42 runtime view)" | "Knowledge depth KD-2", explicitly not a C4 level | Review item 5; B §4 v3 |
| D3-2 | §3 step 3 | "Otherwise the heights from step 2 are used by index (`KB-006`)." | Stash-by-key is consulted **before** the step-2 height; the stash is never cleared by `list.ts`; the V fingerprint is width×height, not width only | `ListLayout.cpp:62-82`, `list.ts:217-229`, `LayoutCache.cpp:220-263` re-read (R3); `SC-04` probe PASS |
| D3-3 | §5 Case B | (pairing not stated) | Pool order = slot creation order; needed indices visited lo → hi | `SlotManager.ts:206-233, 237-299` (R3); `SC-02` T02/T03/T05 |
| D3-4 | §7 terminology | "'Mount' means a React mount of a cell subtree, which creates Fabric views for the host and content." | Three layers: Fiber, outer host, content view, each with its own create/destroy triggers; `lastColdMounts` = Case C only | Review item 4; `KB-026`, `KB-031`, `KB-030` |
| D3-5 | §7.1 row 4b | "+k per section change … k mounts per step until the new section's pools fill; upper bound on retention 2·S·P" | Σ over entering (s, t) of max(0, e − pool_after_release); retention ≤ P × visited (s, t) keys ≤ S·T·P | `SC-02` T11 (cold 3, 0, 2, 5) |
| D3-6 | §7.1 row 5 | "rebinds R (every survivor shifts; LIFO pairing)" | Rebinds R; the pairing is the reverse of release order, not an index reversal; P < R discards and cold-mounts R−P | `SC-02` T05, T06, T08 |
| D3-7 | §7.2 Case 1 | "so with k > 1 the pairing is reversed" | Reversed relative to **release order**, which drifts from index order after the first re-pairing | `SC-02` T02, T03 |
| D3-8 | §7.2 Case 4 | "Every section change therefore cold-mounts k slots" | Cold mounts = entrants whose (s, t) pool is empty after release; revisits reuse | `SC-02` T11 |
| D3-9 | §7.2 Case 5 | "Case B rebinds LIFO." | "rebinds in reverse release order … coincidence" | `SC-02` T05–T07 |
| D3-10 | §8 | "`beginVBatch` / `endVBatch`" | `beginBatch` / `endVBatch`; no `beginVBatch` exists | `cpp/LayoutCache.h` API (R3); `SC-06` |
| D3-11 | §7.1a (new) | — | Per-layer mount accounting | As cited per row |
| D3-12 | §10, §11 | (no unit evidence) | SC results and `CF-052` added | `runs/A0-003-validation/results/results.md` |

Unit results are about the exported source in isolation. Every visible consequence remains `RUNTIME_UNVERIFIED`.

### Revision v4 (A0-003 audit corrections)

| # | Location | Superseded wording | Now | Evidence |
|---|---|---|---|---|
| D4-1 | §3 step 3 (and the D3-2 clause "the stash is never cleared by `list.ts`") | "`list.ts` never calls `clearStash()` … stale stashed height … unit-confirmed (`SC-04` probe; `CF-052`)" | `clearStash()` is called on every prepare (`list.ts:244`). Stash precedence applies only within a prepare whose fingerprint changed. Without such a change, heights follow position. The rest of D3-2 still stands: stash before seed, and a V fingerprint of width×height. | `KB-097`, `KB-006d/e`; `runs/A0-003-validation/audit/cpp/CF052_FaithfulReproduction.cpp` |
| D4-2 | §10 risk table, stale-stash row | "The stale stash wins over the fresh index-seeded height (unit-confirmed)" | Row withdrawn and struck through; CF-052 RETRACTED | As D4-1 |
| D4-3 | §10 risk table, CF-002 row | "`maxPoolSize` shrinks while stale keys are re-entering" (as the only trigger) | Precondition widened: earlier re-entry, and the `crossSectionRecycling` merge | `KB-027a`, `KB-096`; audit A1–A6 |
| D4-4 | D3-12 | "`CF-052` added" | CF-052 now RETRACTED. The SC-04 probe is INVALID AS PRODUCTION EVIDENCE. | Findings inbox §2 |

### Revision S1.1 (successor corrections, 2026-11-23; drafts pending review)

| # | Location | Superseded wording | Now | Class | Evidence |
|---|---|---|---|---|---|
| S11-1 | §2 table | "Six identities"; a single "Fiber / host view" row | Eight identities: React/Fiber; Fabric tag / ShadowNode family; the native `UIView` instance (recycled across tags by `RCTComponentViewRegistry`) | FACT (framework re-read) | `KB-003`, `KB-004`, `KB-036`; `RCTComponentViewRegistry.mm`, `ShadowNode.cpp` |
| S11-2 | §2 consequences | "Local state follows the slot, not the item … move with it" | Rebinding is a FACT; migration is a RISK; isolation is a proposed CONTRACT | FACT / RISK / CONTRACT | `KB-003`, `CF-001`, `RV-03` |
| S11-3 | §3 step 6 | "**After commit**, the container ShadowNode `layout()` writes measured heights back" | The sequence within the commit's layout pass: Yoga, the 0.5 pt filter, MVC snapshot, the engine cascade in a V batch, re-read, publish | FACT | `KB-098`, `KB-099` |
| S11-4 | §7.2 Case 5, §10 | "Consumer local state migrates between items"; "state migrates" | RISK, unverified | RISK | `CF-001` |
| S11-5 | §9 | "the C++ unit test asserting a no-op is vacuous" (unlocated) | Test located; vacuity stated statically | FACT | `KB-053b` |
| S11-6 | §2 consequences | "Proposed CONTRACT: item-specific state must not migrate …" | Maintainer decision (2026-11-23): reuse; consumer responsibility; hook in backlog B3.6 | CONTRACT | `docs/engineering/constraints.md` #2 |
| S11-7 | §2 consequences, §9 | (no continuity statement); `RV-03` for MVC | Continuity is not guaranteed; MVC ordering references `RV-03b` (independent review round) | CONTRACT / CONVENTION | `RV-03a`, `RV-03b` |
| S11-8 | §2 consequences | "Riff reuses consumer component instances across rebinds" | Slot-owned identity preserved; reuse of a consumer subtree follows React type/key reconciliation; release deletes the mapping, so a returning item gets a LIFO or new slot; continuity not guaranteed (S1.1 closure) | FACT + CONTRACT | `SlotManager.ts:210-231`, `:277-296`; constraints #2 |
| S11-9 | §9 | "Policy questions … whether MVC=false should disable size-change MVC (`COQ-10`)" | Decided: the prop gates both paths. Current behaviour (FACT) is separated from the CONTRACT, GAP (B1.15) and VALIDATION (S1.1 closure) | FACT / CONTRACT | `KB-053`, `COQ-10` |
| S11-10 | §10, §11; header | `RV-03` for state and for MVC; "DEPENDS ON: A (v2), B, C" | `RV-03a` (state), `RV-03b` (MVC); local dependencies vs provenance (S1.1 closure) | CONVENTION | G §2.1 |
