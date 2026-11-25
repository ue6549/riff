FILE: docs/architecture/kb/open-questions.md (successor of the A0-003 v4 open questions; provenance only, see `../INDEX.md`)
STATUS: SUCCESSOR S1.1 of A0-003 v4 · AS_IMPLEMENTED (`7d2acbe`) · A0 conditionally accepted; S1 corrections reviewed 2026-11-20; S1.1 corrections (2026-11-23, last section) are drafts pending review. Nothing is runtime-verified. See `../INDEX.md`.
SOURCE PIN: `rn-collection-view` @ `7d2acbe` · React 19.2.0 · RN 0.83.4 · iOS
LOCAL DEPENDENCIES: D, E, F. PROVENANCE ONLY (lab, not needed to use this file): A. NOT LOCALLY REPRODUCIBLE: lab unit results (`V`, `T1`, `SC-nn` outcomes) and the six rows tagged "Historical (S1.1)" (`../INDEX.md`, "Evidence and provenance"). *(S1.1 closure; was "DEPENDS ON: A, D, E, F".)*

# G. Open questions and runtime validation

## Scope

This file collects three things:
1. Every open question from all passes: `Opus/review-01/OQ-01..12`, `Opus/initial/Q-1..8`, the `Gemini/initial` open-questions draft (`runs/A0-002/open-questions-draft.md`, read in full; cited as "A0-002 OQ §1–§5"), and the v2 items.
2. A prioritised **runtime** validation plan (`RV-nn`).
3. **Cheap static or unit-level** checks (`SC-nn`) that can settle questions without a device.

**Constraints carried from the human decisions:**
- Fabric Delete/Create ordering and all device-dependent behaviour remain `RUNTIME_UNVERIFIED` until an RV is run.
- The six NOT_CHECKED INB entries are open (CF-041..046).

---

## 1. Open questions

| ID | Question | Type | Antecedents | Answered by | Blocks |
|---|---|---|---|---|---|
| COQ-01 | After V-only corrections with no scroll, does the render range stay stale and leave blank area or overlap? | runtime | `OQ-01`, `Opus/initial/Q-4`, `L-03` | RV-01, SC-06 | CF-004 severity; D §4 |
| COQ-02 | Does `measureAhead > 0` produce any measurement before a cell enters the render range? | runtime | `OQ-02`, `L-06` | RV-02 | CF-017 |
| COQ-03 | Can `updateState:` for commit N run after the JS snapshot anchor for N+1? | runtime | `OQ-03`, `L-13`, `Opus/initial/Q-6` | RV-03b (was RV-03) | CF-011 |
| COQ-04 | How often do non-JS commits (constraint, synchronous events) run `layout()` in normal use? | runtime | `OQ-04`, `L-14`, `L-15` | RV-04 | CF-005, CF-006, CF-009 severity |
| COQ-05 | What sets `EventBeat::isSynchronousRequested_` on iOS 0.83? | runtime | `OQ-05` | RV-04 (breakpoint) | KB-047 scope |
| COQ-06 | Is the Grid H stash failure a regression or a stale expectation? | runtime + git | `OQ-06`, `Opus/initial/Q-7`, A0-002 OQ §5 | RV-10 | CF-014 |
| COQ-07 | Are container `onScroll` events coalesced by Fabric? | runtime | `OQ-07` | RV-11 | JS load model |
| COQ-08 | Is Riff StrictMode / Fast Refresh safe? | runtime | `OQ-08`, `L-21`, `Opus/initial/Q-5` | RV-05 | CF-010 |
| COQ-09 | Is JS ownership of the render range (`processScroll` on JS) an intended constraint? | **maintainer** | `OQ-09`, Opus `HLD-D3` | Statement | C `D-03` rationale |
| COQ-10 | Should `maintainVisibleContentPosition={false}` disable size-change MVC, or only mutation MVC? **Decided (maintainer, 2026-11-23; default semantics final 2026-11-24):** the prop gates **both** paths. JS default and omitted prop = **false** → both off; **true** → both on. Intentionally disables today's always-on size-change MVC when the prop is false/omitted. At `7d2acbe` size-change MVC still ignores the flag (`KB-053` FACT). Implementation: backlog **B1.15**. Authoritative contract: `KB-053`; tests: `KB-053b`, `RV-03b`. | **maintainer** — decided | A0-002 OQ §3, `INB-051`, `INB-052` | Statement; SC-07 history | CF-011, CF-024 |
| COQ-11 | Should `prepare` preserve Measured `sizingState` rather than clear and rewrite as Placeholder? | **maintainer** | `OQ-10` | Statement | CF-013, KB-007 |
| COQ-12 | Are pooled or measure-only hosts (empty, at old frames) ever visible or hit-testable? | runtime | `OQ-12`, `NEW-09` | RV-07 | CF-018, CF-019 |
| COQ-13 | Do discarded concurrent renders (transition, StrictMode) leave cache side effects from `prepare`? | runtime | `NEW-12`, `Opus/initial/G-8`, `Q-5` | RV-09 | CF-021 |
| COQ-14 | Within one mount transaction, are Fabric Deletes executed before Creates, so that a freed view is dequeued by a create in the same commit? | runtime (framework) | A §8 item 2; Opus `LLD-S1` | RV-12 | D §6, §7 RN-pool columns |
| COQ-15 | MVC edge cases: deleted anchor, UIKit offset clamping, pending scroll target | runtime | `Gemini/initial/LLD-7` | RV-03b (was RV-03) | CF-011 |
| COQ-16 | Are positional keys (no `keyExtractor`, or flat mode without `itemKeys`) acceptable for production lists? | **maintainer** | `OQ-11`, A0-002 OQ §4 | Statement; SC-04, SC-07 history (`f77040f`) | CF-012, CF-013 |
| COQ-17 | Should a pooled slot keep its `dataKey` mapping (so the dead Case A branch was intended), or is pure LIFO intended? | **maintainer** | A0-002 OQ §2 | SC-07 history; statement | CF-023, CF-001 |
| COQ-18 | B1.1's injection was reverted in `44f3014`, but its removal of `std::ceil`, the 2 pt hysteresis and the iOS gesture-time deferred-frame guard was not. Should the injection be re-landed, or the ceil/hysteresis and guard restored? Do H sections oscillate in the current state (`RV-15`)? **S1.1 (maintainer, 2026-11-23):** H lists work without gesture loss. That is a **maintainer observation, not an automated runtime verification**; which mechanism provides it is not remembered. Leave the code as is, and verify with logs and UI automation (backlog B4.22). The pre-B1.1 content-size fixes are listed in `CF-047`. | maintainer + runtime | A0-002 OQ §1, `INB-075`, `Gemini/initial/H-1` | RV-15; SC-07 history | CF-047 |
| COQ-19 | Do radial and carousel3D show transforms and alpha at runtime (top level vs sub-container)? Does `customLayout` crash? | runtime | `Opus/initial/Q-2`, `Q-3`, `H-2` | RV-14 | CF-016, CF-038, CF-045 |
| COQ-20 | Must the `frameDataRef` gate match both `renderGen` and the cache version? | static | `Gemini/initial/LLD-6` | SC-11 | — |
| COQ-21 | Does `useLayoutEffect` run after ShadowNode `layout()` in the same tick (React-internal order)? | static (framework) | `Gemini/review-01/THR-5` | SC-12 | D §4 timing |
| COQ-22 | Upstream history (`387e79f8`, docs #3919, RFC 0744) and `enableImmediateUpdateModeForContentOffsetChanges` | static (upstream) | `THR-6`, `THR-7`, `INB-081` | SC-12 (tag mapping) | None for 0.83.4 facts |
| COQ-23 | Android Hidden-trait handling; the `weak_ptr` registry lines (`CollectionViewModule.cpp:45, 92-98`); `PLAN.md:40` | static | A §8 item 7 | SC-11 | Android is out of scope |
| COQ-24 | Who calls `setMainThreadCPUCallback`? Can `dispatch_sync(main)` deadlock? | static + runtime | `Opus/initial/Q-8`, `H-11`, `INB-083` | SC-10, RV-16 | CF-044 |

The **six NOT_CHECKED INB entries** (CF-041 `INB-040`, CF-042 `INB-074`, CF-043 `INB-082`, CF-044 `INB-083`, CF-045 `INB-084`, CF-046 `INB-087`) are open. SC-10 lists the cheapest checks for each.

---

## 2. Runtime validation plan (prioritised)

**Priority** = impact on the D/C model × cheapness.

**Common setup:**
- example app on iOS simulator (and device where marked);
- Metro on port **8082** (`CLAUDE.md`);
- debug flags flipped only temporarily, and only with approval: `RNCV_DEBUG_LOGS`, `RNCV_ENABLE_NATIVE_LOGS`.

**None of these runs may modify committed source.** Instrumentation means temporary local flags or debugger breakpoints.

| ID | P | Hypothesis (falsifiable) | Setup / input | Observation | Pass / fail | Settles | Effort |
|---|---|---|---|---|---|---|---|
| RV-01 | **1** | After the first V correction with an over-estimate (300 vs 60), with no scroll, visible content ends above the viewport bottom and `renderLast` is below the corrected need | 200 items, `estimatedItemHeight = 300`, content height 60; open and do not touch | Screenshot plus logged `processScroll` ranges, `version()` and `vVersion` per commit | Confirmed if a blank region persists ≥ 500 ms without scroll | COQ-01, CF-004, CF-026, CF-032 | Low |
| RV-02 | **1** | Measure-only cells produce no measurement deltas before entering the render range | `measureAhead = 2`; native logs; slow scroll. **S1.1, made discriminating:**<br>- Use a deliberately wrong estimate (for example `estimatedItemHeight = 300` for real heights around 60), so a real measurement must produce a delta.<br>- Log once at startup whether `React.Activity` is defined (Activity path or fragment fallback).<br>- Per commit and per cache key, log: membership in the measure range and in the render range; the child's Yoga height in `layout()`, including zeros; and the cache `sizingState` transitions (Placeholder → Measured). | Phase-2 deltas keyed by index vs range membership; S1.1: per-key Yoga height, `sizingState` transition, and the commit at which the key entered each range | Confirmed if, on the Activity path, measure-only keys show Yoga height 0 and stay Placeholder until the commit that makes them visible. Refuted if any measure-only key reaches Measured, or shows a non-zero Yoga height, before it enters the render range. Inconclusive if the estimate is correct or the path is not recorded. | COQ-02, CF-017, KB-100 | Low |
| RV-03 | **2** | **Historical umbrella (S1.1 closure).** It is kept for traceability and is not run as itself. It was split into two independently addressable records, `RV-03a` and `RV-03b` (rows below; details in §2.1). The original combined plan is kept verbatim in the columns to the right. *(Was: "…and consumer state then migrates (hypothesis; S1.1 wording, was "(consumer state migrates)"), and the MVC anchor is never consumed by an older revision".)* | *(original)* Cell with a visible local counter (`useState`); rapid inserts at index 0; MVC on; also a delete-anchor case | *(original)* Counter values vs item IDs; logged revision in `snapshotAnchor*`, `computeCorrection`, `updateState:` | *(original)* Migration confirmed if counters move with slots; MVC fail on a mismatched revision | → `RV-03a`, `RV-03b` | — |
| RV-03a | **2** | **Consumer state under recycling (option A).** Rebinds pass the new item to `renderItem` (I1). Item-keyed consumer roots start fresh (I2). Unkeyed consumer state is reused by whichever item the slot is bound to next, so it is not continuous per item (C1–C3). | §2.1: a list with a per-row `useState` counter, a mount token and a `useRef` value. Scenarios: scroll, insert above, delete above, reorder, leave and return, pool overflow. Unkeyed and item-keyed variants. | Per transition: item ID, slot key, mount token, state, transition type (§2.1) | Acceptance I1–I3 may fail a build. Characterization C1–C3 is recorded only. | CF-001, COQ-17; constraints #2; backlog B3.6, B1.16 | Medium |
| RV-03b | **2** | **MVC ordering, anchor lifetime and correction.** No `updateState:` from an older layout revision consumes the one-shot anchor taken for a newer one (`KB-054`). The applied target is the snapshot-time absolute offset. A deleted anchor gives no correction. | §2.1: V list with MVC on; rapid inserts at index 0 during a user scroll; delete the anchor item; animated `scrollTo` in flight; a size-change settle with the prop off (B1.15 regression) | Per commit: the revision at `snapshotAnchor` / `snapshotAnchorIfNeeded`, `computeCorrection` and `updateState:`; `_snapshotScrollPrimary`, correction, target, the applied `contentOffset`, and the user's scroll delta | Fail if an older revision consumes the anchor, or the user's in-flight delta is overwritten by more than 1 pt. Deleted anchor: correction 0. With the prop off, no size-change anchor is taken (only after B1.15). | COQ-03, COQ-15, CF-011, KB-053, KB-054 | Medium |
| RV-04 | **2** | `layout()` runs on main during constraint changes; under fast scroll, rotation and `apply()`, TSan reports races on `LayoutCache` | Log `pthread_main_np()` in `layout()` (temporary). Thread Sanitizer simulator build. Rotate during scroll. Breakpoint on `executeSynchronouslyOnSameThread_CAN_DEADLOCK`. | Thread IDs, TSan reports, retry count | Any main-thread `layout()` confirms the path; any TSan report on `LayoutCache` confirms a race. **v4:** include a Grid or Compositional screen whose data changes while it is measuring. A TSan report on the stash maps (`_stashedHeights` / measured-size stash) confirms CF-053. | COQ-04, COQ-05, CF-005, CF-006, CF-009, CF-053 | Medium |
| RV-05 | 3 | StrictMode double-invoke destroys the live cache, giving a use-after-free or fallback to the default cache | `<React.StrictMode>`, Debug build with ASan, V list, scroll | ASan report, or a fallback log | Confirmed on a report or fallback | COQ-08, CF-010 | Low–Medium |
| RV-06 | 3 | With `crossSectionRecycling = false`, hidden retention grows per section; V↔H moves remount without counting | Multi-section demo with two types; flag off vs on; count `activeSlots`, pooled, `lastColdMounts`, and React mount effects in the cell | Counts per section change | Retention grows with sections (off) and stays bounded (on); React mounts exceed `lastColdMounts` at the H boundary | CF-003, CF-007 | Low |
| RV-07 | 3 | Empty pooled hosts at old frames are invisible and are not hit-test targets | Scroll away, then inspect the view hierarchy (Xcode debugger) and tap where old frames were | Host frames, `hidden`, alpha; touch routing | Fail if a host overlaps visible content and intercepts touches | COQ-12, CF-018, CF-019 | Low |
| RV-08 | 4 | A recycled sticky view keeps a stale transform | Rapid section changes with sticky headers; inspect the layer transform after reuse | Transform vs expected | Confirmed on a non-identity stale transform at first display | CF-008 | Low |
| RV-09 | 4 | A discarded transition render leaves a cleared or partially rewritten cache visible to the next commit or the main thread | Rapid `apply()` during scroll, with StrictMode; log `prepare` entry and exit per render and the commit IDs | Prepare without a matching commit, followed by wrong frames | Confirmed on wrong frames correlated with a discarded render | COQ-13, CF-021 | Medium |
| RV-10 | 4 | A post-`71d7ff2` Grid change caused the H-stash failure; also: is the product or the test expectation (`GridLayoutTest.cpp:66`) wrong? | Out-of-tree builds at `71d7ff2`, `9606b06`, `2729016`, `dd20ea4`. **Needs approval: a temporary `git worktree` or a `git archive` export to `/tmp`.** | Pass/fail per commit | Decisive on a single transition | COQ-06, CF-014 | Low–Medium |
| RV-11 | 5 | Fabric coalesces `onScroll` | Count native emits vs JS handler calls over a 2 s fling | Ratio | Coalesced if JS calls < native emits | COQ-07 | Low |
| RV-12 | 5 | Within one transaction, Deletes run before Creates, so a discarded host is reused by a fresh Case C slot in the same commit | Breakpoints or logs in `RCTComponentViewRegistry` enqueue/dequeue (debugger only) during a disjoint jump with `recyclePoolSize = 10` | Order of enqueue vs dequeue per transaction | Confirmed if enqueue precedes dequeue for the same component type | COQ-14, D §7 Case 2a | Medium |
| RV-13 | 5 | `RNCV_DEBUG_CALLBACKS = true` and the per-prepare debug reads have a measurable JS cost | Profile JS frame time during a fling, with the flag on vs off (local toggle) | Frame time, render count | Material if > 5% JS time | CF-020, CF-013 | Low |
| RV-14 | 6 | Radial and carousel3D visuals appear at top level, but not inside compositional sub-containers; `customLayout` with `layoutType = 'custom'` aborts or shows an empty native range | Demo tabs; minimal custom screen | View-hierarchy transforms; crash log | As stated | COQ-19, CF-016, CF-038, CF-045 | Low |
| RV-15 | 6 | H sections oscillate or cancel gestures at bounce at `7d2acbe` (no injection, no ceil, no hysteresis, no gesture-time frame deferral; `KB-062a`; S1.1: the 0.5 pt gates and the frame clamp of `KB-099` remain) | `CompositionalLab` / `StorefrontDemo` on a **device**, with H-sub logs | Wrapper height trace | Confirmed on oscillation | COQ-18, CF-047 | Medium |
| RV-16 | 6 | The example's `dispatch_sync(main)` CPU callback deadlocks under load | Example under heavy JS load | Hang | Confirmed on a hang | COQ-24, CF-044 | Low |
| RV-17 | 7 | Masonry and Flow visibly jump after every re-prepare (measured sizes lost) | Masonry demo; trigger a data change after measurement | Frame deltas | Confirmed on a visible jump | CF-015 | Low |
| RV-18 | 3 | **(v3)** In normal use, `maxPoolSize` falls between syncs while a stale key at the bottom of a pool re-enters, so a duplicate live slot appears (SC-03 reachability) | Example list scrolled to the end and back; viewport rotation; toggling an H section's window; a `recyclePoolSize` prop change. Temporary JS assertion (local only): after each `sync`, count live slots per `dataKey`. | Duplicate count; P before/after; overdraw at one cache key | Confirmed if any duplicate is observed; otherwise "not reached in these scenarios". **v4:** the hypothesis is widened. The stale key may have re-entered in an **earlier** sync before P falls. Toggling `crossSectionRecycling` false → true merges pools beyond P (KB-096). Add a scenario that toggles that prop after scrolling across sections. | CF-002 | Low |

**v3 narrowing from the unit results** (the hypotheses above are unchanged):
- **RV-01:** the premise (`endVBatch` does not move `version()`) is now unit-backed. Still needed: the stale range and blank area on screen. ~~Add a variant for CF-052: re-measure an item, then trigger a prepare with an unchanged fingerprint, and watch for a first-frame jump.~~ **v4: the CF-052 add-on is withdrawn.** CF-052 is RETRACTED because `list.ts:244` clears the stash on every prepare (KB-097). v4 also strengthened the premise: the real `ListLayout::applyMeasurements` under `beginBatch`/`endVBatch` leaves `version()` unchanged. The band skip itself was still not executed.
- **RV-03:** SlotManager rebinding on a top insert is unit-confirmed (every slot is rebound; pairing is the reverse of release order). Still needed: visible state migration through `useState`, and every MVC anchor/revision question. *(S1.1 closure: now `RV-03a`, where migration is a characterization case, not an assumed outcome, and `RV-03b`.)*
- **RV-03a:** the S1.1 regression-coverage list moved to §2.1 (S1.1 closure).
- **RV-02, RV-07:** unaffected. No unit seam exists: they depend on ShadowNode measurement and the iOS view hierarchy.

**Recommended first batch** (one session, simulator, no source change beyond temporary flags): RV-01, RV-02, RV-07. Then RV-03 and RV-04 with a TSan build. (v3: RV-18 can join the first batch; it reuses the RV-03 setup.) *(S1.1 closure: "RV-03" here means `RV-03a` and `RV-03b`; RV-18 reuses the `RV-03a` list.)*

### 2.1 RV-03a and RV-03b records (split from RV-03, S1.1 closure)

None of this has been run. It is a future verification requirement. No case may modify committed source: instrumentation means temporary local flags, logs or debugger breakpoints.

#### RV-03a: consumer state and recycling behaviour

**Objective.** Check that Riff meets the option-A contract (`docs/engineering/constraints.md` #2), and characterize what consumers actually see, without presupposing continuity.

**Setup.**
- Example app, V list of at least 200 items with a stable `keyExtractor`, one item type, small `recyclePoolSize` (for example 4) so eviction is reachable.
- Each row renders its item ID and:
  - a `useState` counter, incremented by tap;
  - a **mount token**, a per-instance ID fixed in a `useState` initializer, which identifies the consumer component instance;
  - a `useRef` value set on first render.
- Two variants: **unkeyed** (`renderItem` returns `<Row …/>`) and **item-keyed** (`<Row key={item.id} …/>`). After B3.6, a third variant uses the reset utility.
- `slotKey` is not passed to `renderItem` (`RiffRenderItemInfo`, `src/types/protocol.ts:718-726`). Record it with a temporary local log of `SlotManager.sync` results (slot key, `dataKey`, Case A/B/C, pooled, discarded) behind a local debug flag.

**Scenarios.**
1. Scroll down and back.
2. Insert above the window.
3. Delete above the window.
4. Reorder.
5. Leave and return: scroll item X out until its slot is pooled, scroll further so the pool is popped by other items, then return to X.
6. Pool overflow and Phase 4 trim (small pool, fast scroll).

**Observations, per item and per transition:**
- logical item ID (`dataKey`);
- slot key;
- mount token;
- counter value and `useRef` value;
- the transition: rebind (Case B), pooled, Case A promotion of a live slot, discarded (overflow or Phase 4), fresh mount (Case C), or consumer remount (key change).

**Classify every observed state value** as one of:
- **intentionally reused:** a consumer that keeps non-item state in the row on purpose (for example a player instance it resets on item change) and gets it back;
- **correctly reset:** fresh state after an item-keyed remount, a Case C mount, or the reset utility;
- **accidental migration:** state set for item X shown for item Y in an unkeyed, unhandled row;
- **unguaranteed continuity:** item X shows its own earlier state again. This may happen only by coincidence, for example the LIFO pool returning X's old slot before anyone else took it.

**Acceptance (contract; may fail a build):**
- **I1.** On every rebind, `renderItem` receives the new item's `item` and `index`.
- **I2.** An item-keyed root shows fresh initial state, and a new mount token, after a rebind in scenarios 1–5.
- **I3.** Once backlog B3.6 exists, the reset utility resets item-scoped state in scenarios 1–5 and leaves the slot reused (same slot key).

**Characterization (recorded, not enforced; maintainer final 2026-11-24: C2 and C3 are not acceptance requirements and must not gate CI):**
- **C1.** An unkeyed row keeps its mount token and state across a rebind in scenarios 1–4, so the state is now displayed for another item. This documents option-A reuse, and the accidental-migration risk for unhandled consumer state.
- **C2.** An item that stays bound to its own live slot (including a same-key data update) keeps its slot key, mount token and state.
- **C3.** Leave and return (scenarios 5 and 6). Release deletes X's `dataKey → slot` mapping (`SlotManager.ts:216`), so return does not route through Case A. Record:
  - which slot X gets on return: LIFO pop (Case B) or new (Case C);
  - whether that slot is X's old slot;
  - whether X's old slot was rebound to another item, or discarded, in between;
  - the mount token and state X then shows.

  The expected observations are any of these: X gets another item's instance and state (Case B, unkeyed); X gets fresh state (Case C, or item-keyed); X gets its old slot and state back by coincidence. None of these is a contract. *(Superseded C3: "An item that leaves the window and returns keeps its state only while its pooled slot survives … After eviction it remounts fresh." That presupposed continuity, which the source does not provide.)*

**Continuity** (state persisting for the *same* item) is not a Riff guarantee. C2 and C3 may not become acceptance criteria unless the maintainer approves a continuity contract (B1.16 could make C2 hold across index shifts). A legitimate reset is not a regression. *(S1.1 drafts, superseded: each case "checks that per-item state … stays with its logical item"; then an undivided list of seven cases that treated persistence as expected.)*

**Settles:** `CF-001` (user-visible effect), `COQ-17` (evidence for the maintainer). It also supplies cases to backlog B3.6, B1.16 and B3.7.

#### RV-03b: MVC ordering, anchor lifetime and correction

**Objective.** Determine whether the one-shot MVC anchor can be consumed by an `updateState:` from an older layout revision (`KB-054`), and characterize the anchor lifetime and correction in the edge cases of `COQ-15`.

**Setup.** V list with `maintainVisibleContentPosition` on. Temporary local logs record a layout revision (for example the cache `version()` and a commit counter) at:
- `snapshotAnchor` (JS mutation path, `CollectionView.tsx:1742-1744`);
- `snapshotAnchorIfNeeded` (size-change path, called from `CollectionViewContainerShadowNode.cpp:583` and `CollectionSubContainerShadowNode.cpp:696`);
- `computeCorrection` (`LayoutCache.cpp:841-865`);
- `updateState:` (`ios/RNCollectionViewContainerView.mm:330-345`).

**Scenarios.**
1. Rapid inserts at index 0 while the user is scrolling.
2. Delete the anchor item.
3. Animated `scrollTo` in flight (`_programmaticScrollActive`).
4. Content shrink near the bottom (UIKit offset clamping).
5. A height settle with the prop **off**.

**Observations, per commit:**
- the revision at each logged call;
- `_anchorKey`, `_snapshotScrollPrimary`, the correction and the absolute target;
- the `contentOffset` applied, and the user's scroll delta in the same interval.

**Pass / fail.**
- Fail if an `updateState:` with an older revision consumes the anchor of a newer snapshot.
- Fail if the applied target discards more than 1 pt of the user's in-flight delta.
- Scenario 2: correction 0 (`LayoutCache.cpp:845-849`).
- Scenario 5: at `7d2acbe` a size-change anchor **is** taken. That is the recorded current behaviour (FACT, `KB-053`). After backlog B1.15, no anchor may be taken, and that becomes the regression check. It pairs with the rewritten flag-off unit test, whose anchor must move.

**Settles:** `COQ-03`, `COQ-15`, `CF-011` (hazard part), `KB-054`. It also supplies the B1.15 regression case.

---

## 3. Cheap static and unit checks (no device)

These can run out of tree (as `EV-T1` did) or as read-only inspection. Running them needs approval only where they create files outside `/tmp` or touch Git metadata.

| ID | Check | Method | Settles | Effort |
|---|---|---|---|---|
| SC-01 | `WindowController` budget/measure and `findDualRangeByPrimary` boundaries (an item ending exactly at `lo`, or starting at `hi`, is excluded; `int cols` truncation) | Out-of-tree GoogleTest against the header and `LayoutCache.cpp` (pattern of `EV-T1`) | KB-014..016, CF-027, CF-034 | Low |
| SC-02 | SlotManager behaviour: LIFO pairing on a 2-item reversal; mass rebind on insert at 0; Case A for live slots only; stale `item` on same-key updates | Standalone TS test harness importing `src/components/SlotManager.ts`. The broken example test shows the import path issue (`INB-078`). | CF-001, CF-023, CF-025, CF-036 | Low |
| SC-03 | **Phase 4 stale-key duplicate.** Sync with P = 4, scroll so that slot X (key K) is pooled; on the next sync re-introduce K (Case B assigns slot Y) while shrinking `maxPoolSize` so X is trimmed; on the following sync check whether two slots carry `dataKey` K | Same harness as SC-02 | CF-002 (confirm or refute) | Low |
| SC-04 | Flat-mode keys: cache keys vs `keyExtractor`; `getItemLayoutAt` null; a prepend inherits the old item-0 height | C++ test or a JS harness with the JSI stub; read `ScrollAlignment.cpp:11-26` for `item-` prefix dependence | CF-012, CF-013 | Low |
| SC-05 | Activity detection and fallback path; correct the documented `typeof` | Read-only grep of the detection code and REQUIREMENTS | CF-022 | Very low |
| SC-06 | `processScroll` band vs `_vVersion`: after `beginBatch → apply → endVBatch` (v3 naming fix: there is no `beginVBatch`), assert that `version()` is unchanged and the band skips | Out-of-tree test against `CollectionViewModule.cpp` (needs the JSI stub; feasibility NOT_CHECKED) | CF-004 (unit level), CF-027 | Medium |
| SC-07 | Maintainer-intent history: `git log -S "dataKeyToSlot.delete"`, `git log -S "_mvcEnabled"`, `git show f77040f`, `git show ba9869b 461168a 44f3014` | Read-only Git | COQ-10, COQ-16, COQ-17, COQ-18 | Very low |
| SC-08 | Doc drift: `COLLECTIONVIEW_INTERNALS.md` paths; README Flow 1/2; sticky comment; ARCHITECTURE pooling | Read-only | CF-030 | Low |
| SC-09 | Fresh C++ baseline at HEAD (re-run `EV-T1` in `/tmp`, compiling from `git archive 7d2acbe` instead of the working tree; record the GoogleTest version) | Out-of-tree build | KB-080 freshness, CF-035 | Low |
| SC-10 | The six NOT_CHECKED INB entries: `INB-040` (Grid V path), `INB-074` (`CompositionalLayout.cpp` locks), `INB-082` (doc claims D-5/D-7), `INB-083` (`setMainThreadCPUCallback` callers), `INB-084` (regenerate codegen in `/tmp` and inspect `Props.h`), `INB-087` (section-background frame computation) | Read-only or `/tmp` codegen | CF-041..046 | Low each |
| SC-11 | Small reads: `frameDataRef` gate; radial mount-all (`CollectionSubContainer.tsx` ≈200–211); `LIST_LAYOUT_SPEC.md` row 5.4; `stickyMode` source of truth; `ConcreteComponentDescriptor` adopt hook; `weak_ptr` registry; `PLAN.md:40` | Read-only | COQ-20, COQ-23, CF-048..051 | Low |
| SC-12 | React commit order vs `useLayoutEffect` in `ReactFabric-prod.js`; upstream tag mapping for `387e79f8` | Read-only | COQ-21, COQ-22 | Medium |

### 3.1 Execution status (v3)

Details, inputs and actual-vs-expected values are in the lab's `runs/A0-003-validation/results/results.md` (historical provenance; the harness is not in this repository, so these outcomes cannot be re-run here).

| SC | Status | Outcome | Effect on what it was meant to settle |
|---|---|---|---|
| SC-01 | PASS (10/10) | Budget, measure range, strict inclusion, `int cols` truncation and the default ranges reproduced | KB-014..016 and KB-019 test-backed; CF-027's truncation part confirmed (≤ 1 item for the list); CF-034 partly addressed out of tree |
| SC-02 | PASS (17/17, run 2) | Characterization holds. Run 1 had one harness assertion error, recorded. | CF-001 release/rebind, CF-023 and CF-025 unit-confirmed; D §7 corrected (pairing, section-change cold mounts) |
| SC-03 | FAIL of the invariant = **hypothesis confirmed** | k0 has two live slots | CF-002 unit-confirmed; reachability → RV-18. **v4:** negative controls and broader preconditions are in audit A1–A6, 7/7. |
| SC-04 | PASS (3/3 + 1 extra probe) | Positional keys; prepend inherits by position; ~~**the stale stash wins**~~ | CF-012 and CF-013 test-backed. ~~new CF-052~~ **v4:** the probe is INVALID AS PRODUCTION EVIDENCE because it omits `clearStash()`. CF-052 is RETRACTED; the faithful sequence gives 99. |
| SC-05, 07, 08, 10, 11, 12 | NOT_RUN | Not in this request | — |
| SC-06 | PASS (version layer 5/5); NOT_RUN (band execution, cross-thread timing) | `endVBatch` is invisible to `version()` and the snapshot; the misattribution is reproduced sequentially | CF-004 premise test-backed; skip still inferred; cross-thread → RV-04 |
| SC-09 | PASS (build); 111/112 (1 FAIL); CTest FAIL | Identical to `EV-T1` from a clean archive; GoogleTest 1.14.0 | KB-080/086 freshness `T9`; CF-014, CF-035. **v4:** the recorded CTest output ("No test configuration file found!", exit 1) belongs to a directory without CTest files. `ctest --test-dir <build>` gives "No tests were found!!!", exit 0. 0 registered tests either way. |

---

## 4. Validation of this artifact

- **Completeness.** Every `Opus/review-01/OQ-01..12` maps to COQ-01..12 (OQ-11 → COQ-16, OQ-10 → COQ-11). `Opus/initial/Q-2, 3, 5, 6, 8` map to COQ-19, 08/13, 03, 24 (Q-1, Q-4 and Q-7 are resolved or merged per A §4.7). A0-002 OQ §1–§5 map to COQ-18, 17, 10, 16, 06. The Opus/review-01 next-validations V1–V5 map to RV-01, RV-02, RV-03/04, RV-05 and RV-10. The v2 items are COQ-15, COQ-20..22. The six INB entries are in SC-10.
- **No answers presented as facts.** Hypotheses are stated as falsifiable; nothing is marked verified.
- **Permissions.** RV-10 and SC-09 flag the Git or worktree approval need. No plan step modifies committed source.
- **Cross-references.** Every COQ, RV and SC cited in C, D and F is defined here (checked mechanically).
- **Revision v3 (A0-003 human review).**
  - Added: §3.1 execution status, RV-18, and the RV-01/RV-03 narrowing notes.
  - The SC-06 row naming was fixed (`beginVBatch` → `beginBatch`).
  - No question, RV or SC was removed or renumbered. SC-01..09 keep their original wording as the plan of record.
- **Revision v4 (A0-003 audit corrections).**
  - The RV-01 CF-052 add-on is withdrawn and struck through.
  - RV-18 is widened: earlier re-entry, and the `crossSectionRecycling` merge.
  - §3.1 annotations: SC-03 controls, the SC-04 probe marked invalid, the SC-06 strengthening, and the SC-09 CTest pairing.
  - RV-04 now also covers CF-053: stash reads on the Grid/Compositional native measurement path versus a JS prepare.
  - The evidence is in the lab's `runs/A0-003-validation/audit/` (historical provenance; reproducible only in the lab). *(S1.1 closure; was "The reproducible evidence is in …".)* Nothing was removed or renumbered.

## S1 successor corrections (2026-11-20)

Applied from the lab's `runs/A1/A1.3/KB-RECONCILIATION.md` Part C (commit `0b3503d`) and `KB-RECONCILIATION-ADDENDUM-1.md` (commit `bafff5c`). Corrected spans were re-read at `7d2acbe` on 2026-11-18/20; every other entry is unchanged from A0-003 v4 and was written against `7d2acbe` only. *(S1 wording, superseded in S1.1: "verified at `7d2acbe` only".)*

- `COQ-18`, `RV-15`: three-part B1.1 state.
- `RV-10`: also asks whether the product or the test expectation is wrong.

## S1.1 successor corrections (2026-11-23)

These are drafts pending review. No question was closed or renumbered.

- `RV-03` (RISK): the hypothesis wording no longer asserts migration. The required regression coverage is listed under the v3 narrowing. It was re-expressed after the maintainer's 2026-11-23 decision (reuse; consumer responsibility).
- `RV-15` (OPEN): it now names the remaining gates (`KB-099`).
- **Independent review round (2026-11-23):**
  - `RV-03` is split into `RV-03a` (state under rebind) and `RV-03b` (MVC anchor ordering) under the historical ID.
  - The RV-03a cases are separated into isolation acceptance (I1–I3) and characterization (C1–C3). Continuity is not a guarantee.
  - `RV-02` was redesigned to be discriminating: a wrong estimate, per-key Yoga height and `sizingState`, range membership, and a record of which path ran.
- **S1.1 closure (2026-11-23):**
  - `RV-03` is kept as a historical umbrella. `RV-03a` and `RV-03b` are independently addressable rows (§2), each with its own objective, setup, observations and criteria (§2.1).
  - RV-03a C3 is rewritten. Release deletes the `dataKey → slot` mapping, so leave-and-return is characterized by slot assignment, mount token, state and transition, not presumed continuity.
  - `COQ-03` and `COQ-15` now point to `RV-03b`.
  - `COQ-18`'s H-section report is labelled a maintainer observation.
  - The header separates local dependencies from provenance; §3.1 and the v4 audit paths are marked lab-only.
- `COQ-10` is decided: the prop gates both MVC paths; implementation is backlog B1.15. `COQ-18` records the maintainer's observation and stays open pending backlog B4.22.

## S1.1 final maintainer decisions (2026-11-24)

- **MVC (`COQ-10`, `KB-053`, B1.15):** default and omitted `maintainVisibleContentPosition` = **false** disables mutation and size-change MVC; **true** enables both. Intentional behaviour change from always-on size-change MVC. Implementation deferred.
- **State continuity:** no extra guarantee approved. Option A (`constraints.md` #2) stands. `RV-03a` C2 and C3 remain **characterization only**, not acceptance.
- **README (`CF-054`, `DD-23`):** root README pool/recycle section corrected; drift addressed in documentation (2026-11-24). B3.6 hook **not** implemented.
- **SDD verification:** gaps catalogued in `docs/engineering/validation.md` § "Run 2" for backlog reconciliation; nothing marked healthy without evidence.
- **Acceptance:** S1.1 recommended complete for KB baseline; Run 2 handles backlog consolidation and verification gates.
