FILE: docs/architecture/kb/findings.md (successor of the A0-003 v4 findings inbox; provenance only, see `../INDEX.md`)
STATUS: SUCCESSOR S1.1 of A0-003 v4 · AS_IMPLEMENTED (`7d2acbe`) · A0 conditionally accepted; S1 corrections reviewed 2026-11-20; S1.1 corrections (2026-11-23, last section) are drafts pending review. Nothing is runtime-verified. See `../INDEX.md`.
SOURCE PIN: `rn-collection-view` @ `7d2acbe` · React 19.2.0 · RN 0.83.4
LOCAL DEPENDENCIES: E (`KB` evidence), G (`RV`/`SC`/`COQ`). PROVENANCE ONLY (lab, not needed to use this file): A (dispositions). NOT LOCALLY REPRODUCIBLE: lab unit results (`V`, `T1`, `SC-nn` outcomes) and the six rows tagged "Historical (S1.1)" (`../INDEX.md`, "Evidence and provenance"). *(S1.1 closure; was "DEPENDS ON: A (dispositions), E, G".)*

# F. Findings inbox (consolidated, deduplicated, lossless)

## How to read

**Status:**

| Status | Meaning |
|---|---|
| CONFIRMED | Mechanism `SOURCE_OBSERVED`. The effect is `RUNTIME_UNVERIFIED` unless stated otherwise. |
| INFERRED | Outcome `INFERRED_FROM_SOURCE` |
| UNRESOLVED | `NOT_CHECKED` or `RUNTIME_UNVERIFIED`, carried forward |
| RETRACTED | History only |

**Category:** defect, risk (hazard without a demonstrated failure), drift (documentation or comments), gap (missing capability or test), or info (needed for the model, no defect).

**Lossless rule:** every historical finding ID appears in §3 and maps to a `CF`, a `KB` (info), or RETRACTED. Gemini `CLM-*`/`FND-*` and Opus `L-*` map transitively through A §4.2–§4.8 to the INB entries indexed here.

---

## 1. Consolidated findings

### 1.1 Vertical list: identity, pooling and windowing

| ID | Title | Cat. | Sev. (proposed) | Status | Evidence | Antecedents | Validation |
|---|---|---|---|---|---|---|---|
| CF-001 | Inserting or deleting above (or inside) the window releases **every shifted survivor** and LIFO-rebinds them. **S1.1:** consumer `useState`/`useRef` *may* then migrate between items (RISK, `RUNTIME_UNVERIFIED`): Riff keeps the slot-keyed Fibers (`KB-003`), and whether consumer state survives depends on what `renderItem` returns. *(S1 title, superseded in S1.1: "…consumer `useState`/`useRef` migrate between items".)* **Decision 2026-11-23:** reuse is the intended contract and consumer state is the consumer's responsibility (constraints #2). The remaining issues are the breadth of the rebind (every shifted slot, `D-09`; backlog B1.16 retains slots by key) and the missing reset hook (backlog B3.6). | defect / risk | High | CONFIRMED (release and rebind mechanism); visible state migration UNRESOLVED; **v3:** release-and-rebind of every shifted slot UNIT-CONFIRMED (SC-02 T05–T08); pairing = reverse release order, not index reversal; state migration still UNRESOLVED (RV-03a) | KB-003, KB-023, KB-025 | `INB-002`, `INB-003`, `INB-004`; retracts `Opus/review-01/LLD-S6` and `Gemini/review-01` virt row 11; A0-002 OQ §2 | SC-02, RV-03a |
| CF-002 | The Phase 4 trim deletes the mapping by a pooled slot's **stale** `dataKey` without the Case B guard. If that key was re-mapped to a live slot, the live mapping is lost and a later sync allocates a **second slot** for the same item. Trigger: `maxPoolSize` shrinks while a stale key re-enters. | defect | Medium | INFERRED (mechanism CONFIRMED); **v3:** duplicate live slot UNIT-CONFIRMED (SC-03 invariant FAIL: k0 on `slot_4` + `slot_5`); reachability in the component UNRESOLVED; **v4:** the mechanism and the deterministic unit outcome were re-derived by the audit. Negative controls show no duplicate when P is unchanged, or when P shrinks but the pooled stale key does not re-enter. The precondition is broader than "re-enters in the shrinking sync": a stale key that re-entered in an **earlier** sync (A4), or a pool merge from `setCrossSectionRecycling(false→true)` (A5, KB-096), also yields duplicates (`audit/ts/sc03-controls.test.cjs`). The isolated class was driven by synthetic sequences; component reachability and visible effect are still UNRESOLVED (RV-18). | KB-027, KB-027a, KB-029, KB-096 | `A0-003/NEW-02` (related `INB-007`) | SC-03 |
| CF-003 | With `crossSectionRecycling=false`, hidden retention grows with sections × types (up to P per key), and each section change cold-mounts | risk | Low–Medium | CONFIRMED (bound INFERRED); **v3:** cold-mount rule corrected: entrants whose (s,t) pool is empty after release, not "each section change" (SC-02 T11: 3,0,2,5); bound unchanged | KB-028, KB-029 | `INB-006`; correction 4 | RV-06 |
| CF-004 | V-only measurement bumps only `_vVersion`, which the stable band, JS polling, the synthetic `onScroll` and the sticky refresh ignore, so the window can stay stale after corrections (blank area or overlap) | defect / risk | High | CONFIRMED (mechanism); blank area UNRESOLVED; **v3:** premise UNIT-CONFIRMED: V batch leaves `version()` and the snapshot unchanged (SC-06); band skip NOT_RUN (JSI); blank area UNRESOLVED (RV-01); **v4:** premise strengthened. The real `ListLayout::applyMeasurements` under `beginBatch`/`endVBatch` (the ShadowNode order at `CollectionViewContainerShadowNode.cpp:592-600`) leaves `version()` unchanged and bumps `vVersion` by 1, and an `endBatch` control moves `version()` (`audit/cpp/SC06_RealApplyMeasurements.cpp`). The ShadowNode, the band (JSI) and threading were not executed, so the band skip and the visible effect stay UNRESOLVED. | KB-010, KB-011, KB-012, KB-018 | `INB-022`, `023`, `024`; `L-03`, `L-04`; `Opus/initial/H-3`, `Q-4`; `Opus/review-01/OQ-01` | RV-01, SC-06 |
| CF-007 | A slot rebound across V↔H or H↔H parents is a React **remount**, which `lastColdMounts` does not count | risk | Low–Medium | INFERRED | KB-026, KB-037 | `INB-008` | RV-06 |
| CF-052 | **v4: RETRACTED (history only; ID retired, never reused).** The premise is false: `list.ts:244` calls `this._cache.clearStash()` unconditionally after every `computeSections` (lifecycle documented at `LayoutCache.h:143`). The SC-04 probe that produced 10 omitted that call. The faithful sequence gives the fresh seed, 99 (`runs/A0-003-validation/audit/cpp/CF052_FaithfulReproduction.cpp`). Stash precedence holds only *within* the prepare that filled the stash (KB-097). *(v3 text, superseded in v4:)* **v3 (new).** The V list stash is never cleared (`list.ts` never calls `clearStash`, and `clear()` keeps it), and after the prepare-time clear the stash is consulted **before** the index-seeded height. So on any later prepare without a fingerprint change, an item whose key was in the last stash gets that **stale** height as its first-frame estimate, even if it has been re-measured since. | defect | — (v3 proposal was Low–Medium) | **RETRACTED (v4).** *(v3: CONFIRMED (mechanism, and UNIT-CONFIRMED by the SC-04 probe: 10 instead of 99); visible effect UNRESOLVED.)* The SC-04 probe is INVALID AS PRODUCTION EVIDENCE (`audit/cpp/invalid/`). | KB-093 (REFUTED), KB-097; KB-006d, KB-006e (corrected) | `A0-003/NEW-15` (→ RETRACTED) | SC-04 probe invalid; the RV-01 stale-stash add-on is withdrawn |
| CF-012 | Flat mode uses positional cache keys, so `getItemLayoutAt` returns null and `apply()` remove is a no-op; sectioned headers and footers also miss. **2026-12-27:** in flat mode with the list layout, `scrollToItem(key)` with a `keyExtractor` key also does nothing: the key is not in the cache, so no scroll target is found and the call ends silently (`CollectionView.tsx:2049-2060`, `cpp/ScrollAlignment.cpp:32-33`; read from source @ `2f491da`, not run; grid, masonry and flow not checked). Not fixed | defect | Medium | CONFIRMED; **v3:** positional keys and lookup miss UNIT-CONFIRMED (SC-04); `getItemLayoutAt` and `apply()` miss re-read R3 (`CollectionView.tsx:2106-2112, 2165-2169`) | KB-001, KB-002 | `INB-033`, `INB-034`; `Opus/review-01/OQ-11`; A0-002 OQ §4 | SC-04 |
| CF-013 | Prepare cost and height-following: a full clear, O(n) JSI measured reads and debug reads on every prepare. Same-count reorders and flat prepends inherit heights **by position**. | risk | Medium | CONFIRMED (cost unmeasured; position-following INFERRED); **v3:** flat-prepend position-following UNIT-CONFIRMED at the C++ layer (SC-04); same-count reorder refined by stash precedence (KB-006e, CF-052); **v4:** the v3 refinement is withdrawn with CF-052. The stash is cleared at the end of every prepare (KB-097), so stash precedence applies only in a prepare whose fingerprint changed. Same-count reorders and flat prepends without a fingerprint change still follow heights by position (KB-006e as corrected). | KB-006, KB-007, KB-008, KB-064a | `INB-032`, `INB-039`; `A0-003/NEW-13`; `Opus/initial/G-10`; A0-002 OQ §4 | SC-04, RV-13 |
| CF-017 | **S1.1 (title hedged and scoped):** on the `Activity`-enabled path, the only one reachable on supported versions, `measureAhead` cells are **likely** pre-rendered without being pre-measured: `display:none` is expected to give height 0, which the container ignores. The auto pool also excludes the measure range, so a disjoint jump discards and cold-mounts M slots. *(Was: "`measureAhead` pre-renders without pre-measuring (`display:none` gives height 0, which is ignored)…", which read as established.)* The full chain is in `KB-100`. The fragment fallback that would measure is unreachable on supported versions. Comments, `measureAhead` docs and backlog B1.11 all assume hidden cells are measured; that is drift if `RV-02` confirms. | defect / risk | Medium | CONFIRMED (mechanism); measurement outcome UNRESOLVED | KB-016, KB-029, KB-030, KB-032, KB-033 | `INB-005`, `INB-019`; `L-06`, `L-08`; `Opus/review-01/OQ-02`; correction 3 | RV-02 |
| CF-018 | Pooled and measure-only hosts stay mounted, empty, at old or estimated frames | risk | Low | CONFIRMED (visibility UNRESOLVED) | KB-031 | `INB-017`; `Opus/review-01/OQ-12` | RV-07 |
| CF-019 | Hit-testing does not exclude empty pooled hosts | risk | Low | CONFIRMED (interaction effect UNRESOLVED) | KB-060 | `A0-003/NEW-09`; `Gemini/initial/LLD-2` | RV-07 |
| CF-022 | Without Activity, the fragment fallback renders pooled cells **visibly**; REQUIREMENTS states `typeof Activity === 'function'` (it is a symbol) | defect / drift | Low | CONFIRMED | KB-034 | `INB-020`, `INB-021` | SC-05 |
| CF-023 | SlotManager hygiene: Case A's pooled branch is dead; Case A does not update `itemType`; `reset()` is never called and is incomplete; the header comment's "default 4 per type" is wrong | defect / drift | Low–Medium | CONFIRMED; **v3:** Case A unreachability premise, `itemType` and `reset()` fields UNIT-CONFIRMED (SC-02 T04, T14, T17) | KB-024, KB-029, KB-072 | `INB-001`, `011`, `012`, `018`; `L-07`; A0-002 OQ §2 (intent) | SC-02, COQ-17 |
| CF-025 | A same-length update with the same keys and no data-reference or `extraData` change leaves `slot.item` stale | defect | Low–Medium | CONFIRMED (effect UNRESOLVED); **v3:** stale `slot.item` UNIT-CONFIRMED (SC-02 T15); visible effect UNRESOLVED | KB-071 | `INB-013` | SC-02 |
| CF-027 | The stable band ignores `renderMult`, `mws`/memory multiplier, `measureAhead`, viewport and item count; `effectiveCols` is truncated to `int` | defect | Low–Medium | CONFIRMED; **v3:** `int cols` truncation UNIT-CONFIRMED (SC-01); list magnitude ≤ 1 item (KB-015a); band parameters part still source-only | KB-015, KB-018 | `INB-025`, `INB-026` | SC-01, SC-06 |
| CF-029 | Prefetch/evict emit `__h_`/`__f_` keys and use the estimated stride | defect | Low | CONFIRMED | KB-025a | `INB-029` | — |
| CF-032 | The content extent does not shrink after measurement until the next prepare | defect | Low–Medium | CONFIRMED | KB-009 | `INB-035` | RV-01 |

### 1.2 Concurrency, lifetime and MVC

| ID | Title | Cat. | Sev. | Status | Evidence | Antecedents | Validation |
|---|---|---|---|---|---|---|---|
| CF-005 | Main-thread `constraintLayout` commits run Riff `layout()` concurrently with JS-thread cache writes. The shared `_batchDepth` can misattribute version bumps, and `clear → rewrite` is visible to main-thread readers. | risk | Medium | CONFIRMED (paths); outcomes INFERRED; frequency UNRESOLVED | KB-041, KB-048, KB-049, KB-050, KB-051 | `INB-045`, `047`, `048`; `L-11`, `L-14`; `Opus/initial/H-2` (refined), `G-7`; `Opus/review-01/OQ-04`; `#8` | RV-04 |
| CF-006 | The optimistic `layout()` runs outside the commit lock. Cache writes, and `setStateData` applied in place, from a **failed** attempt persist. | risk | Medium | CONFIRMED (framework); consequence INFERRED | KB-044, KB-045 | `INB-046`; `A0-003/NEW-10`; `Gemini/review-01/THR-1`; `Opus/initial/Q-6` | RV-04 |
| CF-009 | Stash getters and `clearStash` are unlocked; the setters' comments are stale ("No mutex needed" contradicts the lock) | risk / drift | Low–Medium | CONFIRMED; **v4:** the "risk" framing assumed the stash is JS-thread-only (`LayoutCache.cpp:221-222`). That premise is REFUTED at the call-graph level: see CF-053. | KB-048 | `INB-043`; `L-15`; `#9`; `Gemini/initial/LLD-5` (its "no mutex" claim is retracted) | RV-04 |
| CF-053 | **v4 (new).** The stash is not JS-thread-only. The native measurement path reads it with no lock: `GridLayout::applyMeasurements` (`GridLayout.cpp:775`) reaches `computeSectionFromCache` (`:864`, `:945`) → `getStashedMeasuredSize` (`:431`). `CompositionalLayout::applyMeasurements` (`:454`) reaches `invalidateSectionsFrom` (`:508`) → leaf `computeSectionFromCache` (`:95-109`) → `ListLayout.cpp:974` and `GridLayout.cpp:431`. The callers are `CollectionViewContainerShadowNode.cpp:593` and `CollectionSubContainerShadowNode.cpp:702`. JS fills and clears the stash inside one synchronous `prepare()` (`list.ts:228-244`, `grid.ts:167-169`, `compositional.ts:560-664`). A race needs a Fabric layout that runs concurrently with a JS prepare. The vertical `ListLayout::applyMeasurements` path does not read the stash. | risk | Low (proposal) | INFERRED (call graph SOURCE_OBSERVED; whether the two can overlap on different threads is RUNTIME_UNVERIFIED) | KB-048b; CF-009 | A0-003 negative-claim audit (`runs/A0-003-validation/results/negative-claim-audit.md`, NC-04) | RV-04 |
| CF-010 | Cache lifetime: StrictMode / Fast Refresh destroy without recreating; raw `[this]` JSI captures; double-initializer orphan; fallback to the default instance | risk | Medium | CONFIRMED (code); use-after-free UNRESOLVED | KB-052 | `INB-053`, `054`, `055`; `L-21`; `Opus/review-01/OQ-08`; `Opus/initial/Q-5` (part) | RV-05 |
| CF-011 | MVC contract: `_mvcEnabled` is dead (size-change MVC always on; the flag-off test `MVCCorrectionTest.cpp:201-215` is vacuous, `KB-053b`, located in S1.1). **S1.1 clarification:** the prop is honoured for mutation MVC in JS. Only the C++ member is unused. Size-change MVC was made always-on on purpose (backlog B1.7), and the test asserts the older behaviour (`KB-053`). **Decision (final 2026-11-24, `COQ-10`):** default/omitted = `false` (both off); `true` = both on. Not implemented at `7d2acbe` (B1.15). **Kept separate:**<br>- FACT: size-change path ignores the prop today.<br>- CONTRACT: as above.<br>- GAP: B1.15.<br>- VALIDATION: moving-anchor unit test + `RV-03b`. Full statement: `KB-053`. A stale `updateState:` can consume the anchor, and the absolute target overwrites the user's delta (hazard, `RV-03b`). | defect / risk | Medium | CONFIRMED (dead flag); hazards INFERRED | KB-053, KB-054 | `INB-049`, `050`, `051`; `L-13`; `Opus/review-01/OQ-03`; A0-002 OQ §3 | RV-03b, SC-07, COQ-10 |
| CF-021 | `prepare` mutates the cache in the render phase while `apply()` commits in `startTransition`, so discarded renders can leave cache side effects | risk | Medium | INFERRED | KB-005, KB-007 | `A0-003/NEW-12`; `Opus/initial/G-8`, `Q-5` | RV-09 |
| CF-040 | Surface start runs on a global queue (a third commit context; no Riff layout expected) | info | — | CONFIRMED (framework) | KB-042 | `A0-003/NEW-01`; `Gemini/review-01` §2.1 | — |

### 1.3 Other layout families and visual paths (Level 1 only)

| ID | Title | Cat. | Sev. | Status | Evidence | Antecedents | Validation |
|---|---|---|---|---|---|---|---|
| CF-008 | Sticky views: no `prepareForRecycle` and no RN base layer reset, so a recycled sticky can keep a stale transform; the element type flips under a stable key | defect / risk | Low–Medium | CONFIRMED (stale transform INFERRED) | KB-038, KB-039 | `INB-064`, `INB-009`; `L-10` | RV-08 |
| CF-014 | `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes` fails at the pin: total content height 286 vs 324 (`:66`); per-item stash assertions pass | test failure (cause undetermined) | Medium if a product defect, Low if a test expectation | CONFIRMED (test fails: SC-09 `T9`, audit re-run); product defect UNRESOLVED. INFERRED: 324 matches a uniform max-cross-height model (`GridLayout.cpp:719-720`); 286 = second item's bottom edge | KB-086 | `INB-041`; `L-24`; `Opus/initial/H-13`, `Q-7`; `Opus/review-01/OQ-06`; `Gemini/initial/HLD-7`; A0-002 OQ §5 | RV-10 |
| CF-015 | Masonry and Flow never stash, and the JSI wrapper clears, so measured sizes are lost on every prepare | defect | Medium | CONFIRMED (mechanism; partly extraction) | KB-067 | `INB-038`; `A0-003/NEW-08`; `Gemini/initial/HLD-3` | RV-17 |
| CF-016 | Visual attributes: the main container applies them only when the frame differs; sub-containers never apply them (C++ gate false); the main 3D matrix is transposed; there is no reset when the layout switches | defect | Medium | CONFIRMED (no-reset INFERRED) | KB-055, KB-056 | `INB-056`, `057`, `058`, `059`; `L-17`, `L-18`; `Opus/initial/H-1`, `H-5`, `G-5`, `Q-2`; `A0-003/NEW-14` | RV-14 |
| CF-038 | Non-enum layout types fall back to `ListLayout`/`item-0-`; the native enum lacks `custom`; `customLayout` is JS-only (native ranges and frames are empty) | defect / gap | Medium | CONFIRMED | KB-058 | `INB-061`, `INB-062`; `Opus/initial/H-2`, `Q-3` | RV-14 |
| CF-039 | No C++ engine implements `processScroll`, and the main container never calls `layout.processScroll` (JS radial implements one) | gap | Low | CONFIRMED | KB-057 | `INB-060`; `Opus/initial/G-6` | — |
| CF-033 | Dead code: `RNOrthogonalSectionView` is never rendered; `SizingState::Dirty` is never assigned; `computeVariableRanges` is unused | drift | Low | CONFIRMED | KB-063, KB-066, KB-021 | `INB-065`, `INB-028`; `L-27`; `A0-003/NEW-07`; `Gemini/initial/LLD-1` | — |

### 1.4 API, instrumentation and documentation

| ID | Title | Cat. | Sev. | Status | Evidence | Antecedents | Validation |
|---|---|---|---|---|---|---|---|
| CF-020 | `RNCV_DEBUG_CALLBACKS = true` ships the HUD, render and decoration counts and `onBlankArea` | defect | Medium | CONFIRMED (cost UNRESOLVED) | KB-064 | `A0-003/NEW-04`; `Opus/initial/G-9`; refines `L-26` | RV-13 |
| CF-024 | Untyped JSI surface; dead native props (`columns`, `columnSpacing`, `maintainVisibleContentPosition`); JS/native MVC default mismatch; `layoutType as any` | defect / drift | Low | CONFIRMED | KB-053, KB-065 | `INB-052`, `INB-085`; `L-22`, `L-30` | — |
| CF-026 | Blank-area values are not measurements (0 on the spatial path, geometric on the sorted path) | defect | Low | CONFIRMED | KB-020 | `INB-027`; `L-26` | RV-01 |
| CF-028 | Public size APIs lack the mandated `estimated` prefix (`headerHeight`, `heightForHeader`) | drift (policy) | Low | CONFIRMED | KB-090 | `A0-003/NEW-03`; `Gemini/initial/DOC-2` | — |
| CF-054 | **S1.1.** Root README claimed recycled-slot hits reset cell-internal state (`README.md:301`, pre–2026-11-24). **FACT:** Riff does not reset consumer state on rebind (`KB-003`); option-A contract in `docs/engineering/constraints.md` #2. **S1.1 final (2026-11-24):** README §pool lifecycle and §5 corrected; `DD-23` addressed in docs. Historical claim quoted in `DD-23` and S1.1 change logs. | drift (docs) | Medium (consumer-facing) | CONFIRMED (source); **docs corrected** 2026-11-24; user-visible reuse still `RUNTIME_UNVERIFIED` (`RV-03a`) | KB-003, KB-023 | S1.1 | RV-03a |
| CF-030 | Documentation and comment drift: README package name and import; the `CLAUDE.md` plan path; README Flow 1/2; the `setAttributesBatch` handoff; the "Fabric background thread" comment; B1.1 comments describing the reverted injection or the removed deferral as active (`CompositionalLayout.cpp:201-202`, `:279-280`; `CollectionViewContainerShadowNode.cpp:191-192`; `RNCollectionSubContainerView.mm:73-75`, `:774-775`, `:802`, `:822`, `:1046-1049`); compositional headers describing the pre-sub-container design (`src/layouts/compositional.ts:8`; `cpp/layouts/CompositionalLayout.h:20-22`); ARCHITECTURE pooling statement; stale sticky comment; "96 tests"; `COLLECTIONVIEW_INTERNALS.md` (NOT_CHECKED) | drift | Low | CONFIRMED (except as noted) | KB-092, KB-062 | `INB-069`, `INB-080`, `INB-082` (the D-8 part); `A0-003/NEW-11`; `Gemini/initial/DOC-1,3,4,5,6,7`, `D-8`; `Opus/initial/H-4`, `H-7`, `H-8` | SC-08 |
| CF-031 | `invalidate*` ignore their arguments; `remeasureOnItemChange` never evicts; V `invalidateFrom` uses estimates | defect | Medium | CONFIRMED | KB-070 | `INB-036`, `INB-037` | — |

### 1.5 Build, test and packaging

| ID | Title | Cat. | Sev. | Status | Evidence | Antecedents | Validation |
|---|---|---|---|---|---|---|---|
| CF-034 | No tests for `WindowController`, `processScroll`, the ShadowNodes or the iOS views. The window logic is verified only by static reading. | gap | High (process) | CONFIRMED; **v3:** partially addressed outside the repo: A0-003 harness covers `WindowController` + range search (SC-01); `processScroll`, ShadowNodes, iOS still untested | B §5; KB-080 | B §5.5 | SC-01, SC-06 |
| CF-035 | CTest registers 0 tests (a CTest-only gate reports a false pass); tests are C++17 while production is C++20; a legacy binary is tracked; **there is no CI** | gap | High (process) | CONFIRMED; **v3:** CTest "No test configuration file found!" reproduced (SC-09); **v4:** corrected pairing. That message, with exit 1, is what `ctest` prints in a directory with no CTest files. The reconstructed command `ctest --test-dir build-sc09` prints "No tests were found!!!" and exits 0. Both outputs come from the same cause: `cpp/tests/CMakeLists.txt` has no `enable_testing()`/`add_test` (`audit/logs/2026-11-11-rerun/sc09-ctest-*.log`). The 0-registered-tests conclusion stands. | KB-081, KB-084 | `INB-076`; `L-25`; `EV-T6`, `EV-T7`; `A0-003/NEW-05`; `Opus/initial/G-1` | SC-09 |
| CF-036 | The example typecheck has 20 errors; the example `SlotManager.test.ts` imports a missing module, so SlotManager has no working unit test | gap | Medium | CONFIRMED (`EV-T5`); **v3:** an external harness (not in repo) now characterizes SlotManager (SC-02); the repo test is still broken | KB-083 | `INB-077`, `INB-078` | SC-02 |
| CF-037 | Android is declared (`files` lists `android`; the Android CMake builds only the module) but `android/` is absent | defect (packaging) | Medium | CONFIRMED | KB-085 | `INB-079`; `A0-003/NEW-06`; `Opus/initial/H-9`, `G-2`; `Gemini/initial/HLD-4` | — |

### 1.6 Unresolved carry-forward (explicit human decision: not promoted, not closed)

| ID | Item | Status | Antecedents | Next step |
|---|---|---|---|---|
| CF-041 | Whether V-grid measured heights are preserved | UNRESOLVED (`NOT_CHECKED`) | `INB-040` | SC-10 |
| CF-042 | CompositionalLayout per-item lock granularity | UNRESOLVED (`NOT_CHECKED`) | `INB-074` | SC-10 |
| CF-043 | Initial-report doc claims D-5 and D-7 (D-8 is resolved in CF-030) | UNRESOLVED (`NOT_CHECKED`) | `INB-082` | SC-10 |
| CF-044 | `getMainThreadCPU` / `dispatch_sync` deadlock (example only) | UNRESOLVED (`NOT_CHECKED`) | `INB-083`; `L-20`; `#10`; `Opus/initial/H-11`, `Q-8`; `Opus/review-01/OQ-05` | RV-16 |
| CF-045 | `customLayout` enum `abort()` in generated `Props.h` (untracked) | UNRESOLVED (`NOT_CHECKED`, parked) | `INB-084`; `Opus/initial/H-2` (part) | RV-14 |
| CF-046 | Whether the section background includes the header and footer | UNRESOLVED (`NOT_CHECKED`) | `INB-087` | SC-10 |
| CF-047 | **S1.1 (corrected; retitled): H-section stability risk following partial removal of B1.1 protections.** *(Was titled: "Sub-pixel H-section wrapper-height oscillation at `7d2acbe`"; no oscillation has been observed.)* B1.1 (`ba9869b`) had three parts: (a) pre-Yoga dimension injection; (b) removal of `std::ceil` and of the 2 pt wrapper hysteresis; (c) removal of the iOS gesture-time deferred-frame guard. `44f3014` reverted (a) only, so none of the three mechanisms is present at the pin: no injection, no `ceil` or 2 pt hysteresis, and no gesture-time frame deferral. **FACT:** the wrapper height (`CompositionalLayout.cpp:288`) has no tolerance of its own. Other gates remain: 0.5 pt measurement-delta filters, iOS 0.5 pt view-write gates with scroll-axis-only `contentSize` writes, and the frame clamp (`KB-099`). **OPEN:** whether these remaining gates prevent oscillation. *(S1 title, superseded in S1.1:)* ~~…so nothing at the pin damps sub-pixel wrapper-height changes or defers mid-gesture frame writes~~ | mechanism CONFIRMED: B1.1 parts absent and wrapper has no tolerance (`KB-062`, `KB-062a`, `KB-099`); sufficiency of the remaining gates and oscillation UNRESOLVED (`RUNTIME_UNVERIFIED`). **Maintainer observation (2026-11-23, informal, no logs):** H lists work and do not lose the gesture mid-scroll. **FACT (git):** the content-size and frame fixes predate B1.1 (2026-05-21) and are still present: `5e847f3` (2026-05-13; "stop H bounce snap … from sub-container churn"), `a34d675` (2026-05-13; "never collapse contentSize"), `9606b06` (2026-05-14; the frame clamp), `d87abc6` (2026-05-16; scroll-axis-only `contentSize` writes). **OPEN hypothesis:** these, not B1.1, are what keep H sections stable. Verification is in backlog B4.22. | `INB-075`; A0-002 OQ §1; `Gemini/initial/H-1` | RV-15, COQ-18 |
| CF-048 | Radial and 3D layouts are unwindowed and mount every item | UNRESOLVED (`NOT_CHECKED`) | `Opus/initial/H-12`, `G-11` | SC-11 |
| CF-049 | `LIST_LAYOUT_SPEC.md` row 5.4 wording looks inverted | UNRESOLVED (`NOT_CHECKED`) | `Opus/initial/H-14` | SC-11 |
| CF-050 | Whether `RiffListConfig.stickyMode` or `RiffProps.stickyMode` drives behaviour | UNRESOLVED (`NOT_CHECKED`) | `Gemini/initial/LLD-8` | SC-11 |
| CF-051 | `ConcreteComponentDescriptor` without an adopt hook ("not a demonstrated defect") | UNRESOLVED (`NOT_CHECKED`) | `Opus/review-01 #18` | SC-11 |

---

## 2. Retracted findings (history only)

| Historical ID(s) | Retracted claim | Refuted by |
|---|---|---|
| `INB-010`; `Gemini/review-01/FND-017`, `CLM-017` | Stickies are unwindowed; the sticky view has `prepareForRecycle` | KB-038 |
| `INB-016`; Gemini review-01/review-02 lifecycle; `Opus/review-01` §1.3, `LLD-S2` | Hidden content means `UIView.hidden = YES` | KB-030 |
| `INB-030`; `Gemini/review-01/FND-016` | `onPrefetch` never fires in sectioned mode | A §7 item 9 |
| `INB-031`; `Gemini/review-02/FND-013-REV` | `ListLayout` never clears | KB-007 |
| `INB-042`; `Gemini/review-01/FND-009` | Wrong Grid test failure; 4 test files missing | KB-080, KB-086 |
| `INB-044`; `Gemini/review-01/FND-002` | `beginBatch` is unlocked; `_batchDepth` is a `bool` | KB-048 |
| `INB-063`; `Gemini/review-01` D8.2 | `custom` writes the cache | KB-058 |
| `INB-070`; D8.1 | `injectDimensionFromCache` exists | A §7 item 12 |
| `INB-071`; `FND-005` | ScrollCoordinatedShadowNode `localY<0` branch | A §7 item 13 |
| `INB-072`; `FND-007` | compositional uses `new LayoutCache()` | A §7 item 10 |
| `INB-073`; part of `Gemini/initial/CLM-006` | The sub-container skip ignores `layoutCacheVersion` | A §7 item 14 |
| `Gemini/initial/HLD-1`, `LLD-4`; comment `CollectionView.tsx:1784-1789` | Fabric background layout thread | KB-043 |
| `Gemini/initial/HLD-2` | Phase 4 trims LIFO | KB-027 |
| `Gemini/initial/LLD-5` | `stashHeights` takes no mutex | KB-048 |
| `Opus/review-01/LLD-S6`; `Gemini/review-01` virt row 11 | Survivors keep their slots across insert/delete | KB-023 |
| `Gemini/review-01` (pool) | `crossSectionRecycling` defaults to false; the separator is `:` | KB-028 |
| `Opus/review-01/LLD` lines 243, 322 | "At most 1024" (precision correction to 1025) | KB-036 |
| `Opus/initial/G-5` | The visual gate is false for radial and 3D everywhere (refined) | KB-055 |
| Others in A §7 (items 2, 15–17, 19) | Non-existent files, tests or mappings | A §7 |
| **v4:** CF-052; `A0-003/NEW-15`; the SC-04 stale-stash probe | "The V list stash is never cleared, so a later prepare uses a stale stashed height" | KB-097 (`list.ts:244`); `runs/A0-003-validation/audit/cpp/CF052_FaithfulReproduction.cpp` |

---

## 3. Lossless index

**`Opus/review-02/INB-001..087`**

| INB | → | INB | → | INB | → | INB | → |
|---|---|---|---|---|---|---|---|
| 001 | CF-023 | 023 | CF-004 | 045 | CF-005 | 067 | KB-004 (info) |
| 002 | CF-001 | 024 | CF-004 | 046 | CF-006 | 068 | info (clone constructors exist; A §4.9) |
| 003 | CF-001 | 025 | CF-027 | 047 | CF-005 | 069 | CF-030 / KB-062 |
| 004 | CF-001 (KB-023) | 026 | CF-027 | 048 | CF-005 | 070 | RETRACTED |
| 005 | CF-017 | 027 | CF-026 | 049 | CF-011 | 071 | RETRACTED |
| 006 | CF-003 | 028 | CF-033 | 050 | CF-011 | 072 | RETRACTED |
| 007 | CF-002 (context; KB-022, KB-027) | 029 | CF-029 | 051 | CF-011 | 073 | RETRACTED |
| 008 | CF-007 | 030 | RETRACTED | 052 | CF-024 | 074 | CF-042 |
| 009 | CF-008 | 031 | RETRACTED | 053 | CF-010 | 075 | CF-047 |
| 010 | RETRACTED | 032 | CF-013 | 054 | CF-010 | 076 | CF-035 |
| 011 | CF-023 | 033 | CF-012 | 055 | CF-010 | 077 | CF-036 |
| 012 | CF-023 | 034 | CF-012 | 056 | CF-016 | 078 | CF-036 |
| 013 | CF-025 | 035 | CF-032 | 057 | CF-016 | 079 | CF-037 |
| 014 | KB-035 (info) | 036 | CF-031 | 058 | CF-016 | 080 | CF-030 |
| 015 | KB-036 (info) | 037 | CF-031 | 059 | CF-016 | 081 | KB-043 (info) |
| 016 | RETRACTED | 038 | CF-015 | 060 | CF-039 | 082 | CF-043 (+ CF-030 for D-8) |
| 017 | CF-018 | 039 | CF-013 | 061 | CF-038 | 083 | CF-044 |
| 018 | CF-023 | 040 | CF-041 | 062 | CF-038 | 084 | CF-045 |
| 019 | CF-017 | 041 | CF-014 | 063 | RETRACTED | 085 | CF-024 |
| 020 | CF-022 | 042 | RETRACTED | 064 | CF-008 | 086 | KB-014 (info) |
| 021 | CF-022 | 043 | CF-009 | 065 | CF-033 | 087 | CF-046 |
| 022 | CF-004 | 044 | RETRACTED | 066 | KB-059 (info) | | |

Tally: 11 RETRACTED, which matches A §4.9.

**`A0-003/NEW-01..14`**

| NEW | → | NEW | → |
|---|---|---|---|
| 01 | CF-040 | 08 | CF-015 |
| 02 | CF-002 | 09 | CF-019 |
| 03 | CF-028 | 10 | CF-006 |
| 04 | CF-020 | 11 | CF-030 |
| 05 | CF-035 | 12 | CF-021 |
| 06 | CF-037 | 13 | CF-013 |
| 07 | CF-033 | 14 | CF-016 |
| | | **15 (v3)** | **CF-052 → RETRACTED (v4)** |

**`Opus/initial`**

| ID | → | ID | → | ID | → |
|---|---|---|---|---|---|
| H-1 | CF-016 | Q-1 | resolved (KB-040, KB-041) | G-1 | CF-035 |
| H-2 | CF-038, CF-045 | Q-2 | CF-016 / RV-14 | G-2 | CF-037 |
| H-3 | CF-004 | Q-3 | CF-038, CF-045 / RV-14 | G-3 | KB-087 (info) |
| H-4 | CF-030 | Q-4 | CF-004 | G-4 | KB-025a (info) |
| H-5 | CF-016 | Q-5 | CF-021, CF-010 | G-5 | CF-016 |
| H-6 | KB-013 (info) | Q-6 | CF-006, CF-011 | G-6 | CF-039 |
| H-7 | CF-030 (ARCHITECTURE drift) | Q-7 | CF-014 | G-7 | CF-005 |
| H-8 | CF-030 | Q-8 | CF-044 | G-8 | CF-021 |
| H-9 | CF-037 | | | G-9 | CF-020 |
| H-10 | KB-040, KB-041 (info) | | | G-10 | CF-013 |
| H-11 | CF-044 | | | G-11 | CF-048 |
| H-12 | CF-048 | | | | |
| H-13 | CF-014 | | | | |
| H-14 | CF-049 | | | | |

**`Opus/review-01` items without an INB:** `#2` → KB-013 (info); `#3` → CF-004; `#5` → the D-4 row of A §4.8 (CF-030); `#8` → CF-005; `#9` → CF-009; `#10` → CF-044; `#18` → CF-051. `L-01..L-30` map via A §4.8 to the INB entries and KB rows cited above. `OQ-01..12` go to G.

**`Gemini/initial` v2 items:**

| ID | → |
|---|---|
| HLD-1, HLD-2, LLD-4, LLD-5 | RETRACTED |
| HLD-3 | CF-015 |
| HLD-4 | CF-037 |
| HLD-5 | info (`getEnforcing`, no web) |
| HLD-6 | KB-091 (info) |
| HLD-7 | CF-014 |
| HLD-8 | citation error (A) |
| LLD-1 | CF-033 |
| LLD-2 | CF-019 |
| LLD-3 | KB-068 (info) |
| LLD-6 | COQ-20 |
| LLD-7 | COQ-15 |
| LLD-8 | CF-050 |
| DOC-1, DOC-3, DOC-4, DOC-5, DOC-6, DOC-7 | CF-030 |
| DOC-2 | CF-028 |

**`Gemini/review-01/THR-1..7`:** THR-1 → CF-006; THR-2, THR-3, THR-4 → KB-046, KB-047 (info); THR-5 → COQ-21; THR-6, THR-7 → COQ-22.

**Gemini `CLM-*` / `FND-*` (initial, review-01, review-02) and `Gemini/initial` `D-1..D-12`, `H-1`, `H-2`:** these map through A §4.2–§4.6 to the INB entries above, or to A §7. `Gemini/initial/H-1` → CF-047; `H-2` → CF-005 (premise retracted). No Gemini finding ID lacks a disposition in A.

---

## 4. Validation of this artifact

- **Lossless.** Every INB (87), NEW (14), `Opus/initial` H/Q/G item, Opus/review-01 unmapped `#` item, and v2 Gemini positional ID maps to a `CF`, an info `KB`, RETRACTED or a `COQ`. All 11 REFUTED INB entries are RETRACTED here.
- **Deduplicated.** Each mechanism appears in exactly one CF. Related mechanisms cross-reference through `KB`.
- **The six NOT_CHECKED INB entries** are CF-041..046, explicitly UNRESOLVED as decided.
- **Unsupported certainty.** No CF claims a runtime effect. Severities are labelled proposals.
- **CF IDs cited in C and D** (CF-001..CF-036 range) all exist here. CF-040..051 are new to F.
- **Revision v3 (A0-003 human review).**
  - Unit-validation outcomes were *appended* (marked **v3:**) to the Status cells of CF-001, 002, 003, 004, 012, 013, 014, 023, 025, 027, 034, 035 and 036. The original status text is kept in front of each note.
  - New finding **CF-052** (`A0-003/NEW-15`): stale-stash precedence. *(Retracted in v4.)*
  - No finding was closed or retracted, no severity changed, and no antecedent was removed.
  - "UNIT-CONFIRMED" means demonstrated on the exported source in an isolated harness (`runs/A0-003-validation/`). It is not runtime evidence.
- **Revision v4 (A0-003 audit corrections; `runs/A0-003-validation/A0-003-validation-independent-audit-summary.md`).**
  - **CF-052 RETRACTED.** It stays in place as history and its ID is retired. It is added to §2. The SC-04 probe omitted `clearStash()` (`list.ts:244`).
  - **v4 notes appended:**
    - CF-002: broader preconditions and negative controls.
    - CF-004: SC-06 strengthened with the real `applyMeasurements`.
    - CF-009: its premise is refuted.
    - CF-013: the v3 stash refinement is withdrawn.
    - CF-035: the CTest command/output pairing is corrected.
  - **New CF-053:** stash reads on the native measurement path, from the negative-claim audit.
  - No other finding was closed. No severity changed except CF-052's, which was withdrawn with the retraction.
  - The v3 "lossless" count of **NEW (14)** becomes 15: NEW-15 maps to RETRACTED.

## S1 successor corrections (2026-11-20)

Applied from the lab's `runs/A1/A1.3/KB-RECONCILIATION.md` Part C (commit `0b3503d`) and `KB-RECONCILIATION-ADDENDUM-1.md` (commit `bafff5c`). Corrected spans were re-read at `7d2acbe` on 2026-11-18/20; every other entry is unchanged from A0-003 v4 and was written against `7d2acbe` only. *(S1 wording, superseded in S1.1: "verified at `7d2acbe` only".)*

- `CF-014`: retyped "test failure (cause undetermined)"; product defect unresolved.
- `CF-047`: three-part B1.1 state; mechanism CONFIRMED, oscillation UNRESOLVED.
- `CF-030`: stale B1.1 comment spans and the compositional header drift.

## S1.1 successor corrections (2026-11-23)

Spans re-read at `7d2acbe` on 2026-11-23. These are drafts pending review. No status was raised, no severity changed, and no finding was closed or retracted.

- `CF-001` (RISK): consumer-state migration is now stated as possible, not as occurring. The S1 title is quoted in the row. The release-and-rebind mechanism stays CONFIRMED.
- `CF-001` (CONTRACT, maintainer decision 2026-11-23): reuse is intended and consumer state is the consumer's responsibility. A reset hook is in the backlog (B3.6). Status and severity are unchanged.
- `CF-009` / `CF-053` (format): the table cells of `CF-009` (Evidence, Antecedents, Validation) had been appended to the end of the `CF-053` row. They are moved back. No content changed.
- `CF-011` (FACT): the vacuous flag-off test is cited by location (`KB-053b`).
- `CF-047` (FACT + OPEN): "nothing damps" is replaced by the three absent B1.1 mechanisms plus the remaining 0.5 pt gates (`KB-099`). Their sufficiency is UNRESOLVED. The maintainer's no-gesture-loss observation and the pre-B1.1 fix commits were added; verification is backlog B4.22.
- `CF-011` (FACT): the prop is honoured for mutation MVC, and only the C++ member is unused (`KB-053`). The maintainer direction is to honour the flag (backlog B1.15).
- `CF-017` (FACT + OPEN): the full chain and the unreachable fallback are in `KB-100`.
- `CF-054` (new, drift): the README claims state is reset on a recycled-slot hit.
- **S1.1 closure (2026-11-23):**
  - `CF-011` separates FACT / CONTRACT / GAP / VALIDATION and points to `RV-03b`.
  - `CF-001` and `CF-054` point to `RV-03a`.
  - The header separates local dependencies from provenance.
- **Independent review round (2026-11-23):**
  - `CF-047` is retitled as a stability *risk*; the old title is quoted.
  - `CF-017`'s title is hedged ("likely") and scoped to the Activity path.

## Addition (2026-12-27)

- `CF-012`: `scrollToItem` added as another call that misses in flat mode (list layout). Read from source at `2f491da`, not run. No status or severity change.
