FILE: docs/architecture/kb/hld.md (successor of the A0-003 v4 HLD; provenance only, see `../INDEX.md`)
STATUS: SUCCESSOR S1.1 of A0-003 v4 · AS_IMPLEMENTED (`7d2acbe`) · A0 conditionally accepted; S1 corrections reviewed 2026-11-20; S1.1 corrections (2026-11-23, last section) are drafts pending review. Nothing is runtime-verified. See `../INDEX.md`.
SOURCE PIN: `rn-collection-view` @ `7d2acbe` · React 19.2.0 · RN 0.83.4 (Fabric, JSI, Hermes) · iOS only
LOCAL DEPENDENCIES: B (schema, coverage), E, F, G. PROVENANCE ONLY (lab, not needed to use this file): A (dispositions). NOT LOCALLY REPRODUCIBLE: lab unit results (`V`, `T1`, `SC-nn` outcomes) and the six rows tagged "Historical (S1.1)" (`../INDEX.md`, "Evidence and provenance"). *(S1.1 closure; was "DEPENDS ON: A (dispositions), B (schema, coverage)".)* Claims are referenced as `KB-nnn` (E), findings as `CF-nnn` (F), questions and validation as `COQ-nn` / `RV-nn` (G).

# C. High-level design (consolidated; knowledge depth KD-1, presented as C4-1 to C4-3 views)

**Revision v3 (A0-003 human review).**
- The title read "C4 Level 1". That conflated our knowledge-depth scale with the C4 model. The C4 model's levels are C4-1 System Context, C4-2 Container, C4-3 Component and C4-4 Code. This document uses C4-1 (§2), C4-2 (§3) and C4-3 (§4), and has no C4-4 (code) diagrams.
- Our own scale is the knowledge depth of a subsystem: **KD-1** (component knowledge, formerly "Level 1") and **KD-2** (mechanism/runtime knowledge, formerly "Level 2"), as defined in B §4.
- §1, §4, §7, §9 and §11 were relabelled. Section numbering and every claim/finding reference are unchanged.

**How to read this.** This document explains *what the parts are and how they talk*. Mechanism detail for the vertical list is in D. Evidence lives in E, so a sentence here carries a `KB` link rather than a line span unless the span is needed to understand it.

| Marker | Meaning |
|---|---|
| (no marker) | Source-established at `7d2acbe` (`SOURCE_OBSERVED` / `FRAMEWORK_SOURCE_OBSERVED`) |
| **[inferred]** | Follows from source, but is not observed |
| **[intent]** | Documented design intent |
| **[open]** | Unresolved; see G |

Nothing in this document is runtime-verified; no device or simulator run exists (A `EV-T8`).

---

## 1. Scope

| In scope | Out of scope |
|---|---|
| The library package `packages/rn-collection-view` (`riff`, private, v0.1.0): JS/TS `src/`, C++ `cpp/`, iOS `ios/` | Example app internals (only cited as evidence of usage); Android (no sources exist, `KB-085`); upstream RN internals beyond the cited call chains |

KD-2 exists only for the iOS vertical list (D). Every other family is described here at KD-1 only, i.e. at component level in C4-3 terms (B §4).

---

## 2. System context (C4-1)

```mermaid
flowchart LR
  Dev["App developer<br/>(consumer code: data, renderItem, layout factory)"] -->|"props, layout descriptor, snapshot.apply()"| Riff
  User["End user"] -->|"touch / scroll"| iOS["UIKit<br/>(UIScrollView)"]
  Riff["Riff library<br/>(JS + C++ + iOS)"] -->|"React elements"| React["React 19.2 reconciler<br/>(Activity, transitions)"]
  React -->|"commit (completeRoot)"| Fabric["RN 0.83.4 Fabric<br/>(ShadowTree, Yoga, mounting)"]
  Fabric -->|"mount instructions"| iOS
  Riff -->|"JSI (sync): computeSections, processScroll"| Engine["Riff C++ engine + LayoutCache<br/>(not part of Fabric)"]
  Fabric -->|"ShadowNode layout(): applyMeasurements"| Engine
  iOS -->|"scroll events, state updates"| Riff
```

*S1.1:* the diagram previously drew `Riff <-->|"JSI (sync)"| Fabric`. JSI is the synchronous call boundary from Riff's JS into its own C++ engine. Fabric reaches the same engine separately, through the container ShadowNode's `layout()`. See §6.3.

- **Consumers** supply data, `renderItem` and a layout factory (`list`, `grid`, `masonry`, `flow`, `compositional`, `customLayout`; `src/index.ts:45`), and import the `Riff` component (`src/index.ts:16`).
- The README documents a different package name and component (`@riff/collection-view`, `CollectionView`); that is documentation drift (`CF-030`).
- **Yoga** is the only authority for actual sizes. Every consumer size is an estimate **[intent]** (`CLAUDE.md`). The code supports this for V cells by locking width only (`KB-061`), but the public API partly violates the naming rule (`CF-028`).

---

## 3. Containers (C4-2)

```mermaid
flowchart TB
  subgraph JS["JS/TS (src/) — JS thread"]
    CV["Riff component<br/>CollectionView.tsx"]
    SM["SlotManager"]
    LD["Layout descriptors<br/>list/grid/masonry/flow/compositional/JS layouts"]
    SNAP["CollectionSnapshot<br/>(mutation API)"]
  end
  subgraph CPP["C++ core (cpp/) — any thread that calls it"]
    MOD["CollectionViewModule<br/>(TurboModule + JSI; processScroll)"]
    WC["WindowController<br/>(budget, measure range)"]
    LC["LayoutCache<br/>(per instance; mutex; V/H versions)"]
    ENG["Layout engines<br/>List/Grid/Masonry/Flow/Compositional"]
    SN["ShadowNodes<br/>Container / SubContainer"]
  end
  subgraph IOS["iOS component views (ios/) — main thread"]
    CONT["RNCollectionViewContainerView<br/>(UIScrollView host)"]
    CELL["RNMeasuredCellView"]
    STICKY["RNScrollCoordinatedViewView"]
    SUB["RNCollectionSubContainerView (H sections)"]
  end
  CV --> SM
  CV --> LD
  LD -->|"JSI computeSections"| ENG
  ENG --> LC
  CV -->|"JSI processScroll"| MOD
  MOD --> WC
  MOD --> LC
  SN -->|"layout(): read frames, write measured"| LC
  CONT -->|"main-thread reads"| LC
  STICKY -->|"getAttributes"| LC
```

| Container | Runs on | Responsibility | Key evidence |
|---|---|---|---|
| JS/TS library | JS thread | Props, layout descriptors, render/measure range state, slot assignment, React element construction, snapshot mutations | `KB-005`, `KB-022`–`KB-029` |
| C++ core | The caller's thread; it owns no thread of its own | Layout computation, frame cache, scroll-window computation, ShadowNode layout (applies frames, records measured sizes) | `KB-007`, `KB-013`–`KB-016`, `KB-040`–`KB-044` |
| iOS views | Main thread | Scroll hosting, positioning by tag, sticky transforms, hit-testing, H-section hosting | `KB-012`, `KB-038`, `KB-060` |
| RN Fabric (external) | JS / main / global queue (§6) | ShadowTree commit, Yoga, mount, component-view recycling | `KB-036`, `KB-040`–`KB-047` |

---

## 4. Components (C4-3)

| Component | Container | Responsibility | Interfaces | KD-2? | Evidence / risks |
|---|---|---|---|---|---|
| `Riff` (`CollectionView.tsx`, 3710 lines) | JS | Owns props normalisation (defaults differ from JSDoc, `KB`/L-05 in A), creates one `LayoutCache` per instance, runs `prepare` in the render phase, holds render/measure ranges in state, calls `SlotManager.sync`, builds cell elements (`RNMeasuredCell` host outside `<Activity>`), renders stickies separately | Public props/handle; JSI to the cache and module; Fabric specs | D | `KB-005`, `KB-031`, `KB-038`; `CF-012`, `CF-020` |
| `SlotManager` | JS | Maps data indices to stable React keys (`slotKey`); per-key LIFO pool; release-before-acquire | `sync(...)` → slot map | D | `KB-022`–`KB-029`; `CF-001`, `CF-002`, `CF-003` |
| `CollectionSnapshot` | JS | Mutation API (`apply()`), committed in `startTransition` | Public handle | Partial (D §9) | `KB-005`, `KB-001`; `CF-021` |
| Layout descriptors (`src/layouts/*`) | JS | Translate config into `prepare()` calls. C++-backed: list, grid, masonry, flow, compositional. JS-only: radial, spiral, carousel3D, hex, custom, interludes | `prepare(context)`, `writesVisualAttributes` | list only | `KB-006`, `KB-055`, `KB-058`, `KB-067` |
| `LayoutCache` | C++ | Per-instance frame store keyed by `cacheKey`. Has `_version` / `_vVersion`, a height stash, a sorted range index and a spatial index; guarded by a mutex with per-call locking | JSI bindings (raw `[this]`), C++ API for the module and ShadowNodes, main-thread readers | D | `KB-010`, `KB-014`, `KB-048`–`KB-052`; `CF-005`, `CF-006`, `CF-010` |
| Layout engines (`cpp/layouts/*`) | C++ | `computeSections` (the JSI wrapper clears the cache first), measured-size application | Called via JSI from descriptors | List only | `KB-007`, `KB-086`; `CF-015` |
| `CollectionViewModule` | C++ | TurboModule plus JSI functions. `processScroll` reads the scroll snapshot, applies the stable band, computes render/visible/measure ranges, blank area and prefetch | Called synchronously from JS `onScroll` | D | `KB-013`–`KB-021`; `CF-004`, `CF-026` |
| `WindowController` | C++ (header-only) | Budget trimming and measure-range extension | Used by the module | D | `KB-015`, `KB-016`; **no tests** (`CF-034`) |
| `CollectionViewContainerShadowNode` | C++ | Main-container `layout()`: places children from cache frames, writes measured sizes back (zero-height guard), publishes state (`setStateData`, in place) | Fabric `layout()`; state to the iOS view | D | `KB-032`, `KB-045`, `KB-058` |
| `CollectionSubContainerShadowNode` | C++ | H-section layout; skips work when the cache version is unchanged | Fabric | No | `KB-055` |
| `RNCollectionViewContainerView` | iOS | UIScrollView host; scroll events (throttled emission, offset written every callback); synthetic `onScroll` on `layoutRevision`; MVC correction; visual-attribute application | Fabric component view; events to JS | D | `KB-012`, `KB-053`–`KB-055`, `KB-068` |
| `RNMeasuredCellView` | iOS | Cell host; positioned by tag | Fabric | D | `KB-004`, `KB-031` |
| `RNScrollCoordinatedViewView` | iOS | Sticky header/footer transforms; no `prepareForRecycle` | Fabric | D | `KB-038`; `CF-008` |
| `RNCVContentView` | iOS | Hit-testing that prefers `zPosition > 0` | UIKit | D | `KB-060`; `CF-019` |
| `RNCollectionSubContainerView` | iOS | H-section scroll host | Fabric | No | `KB-055` |
| `RNOrthogonalSectionView` | iOS | Compiled and imported, never rendered | — | No | `KB-063`; `CF-033` |

---

## 5. Interfaces and data ownership

**Public JS API** (`src/index.ts`):
- `Riff`, `RiffProps`, `RiffHandle`;
- layout factories;
- the types;
- `LayoutCache` and a default `layoutCache` instance;
- `CollectionViewModule`.

`radial`, `spiral`, `carousel3D` and `hex` are not exported, although the example uses them through the internal alias (A §4.10 `Opus/initial/G-3`).

**JSI surfaces** (synchronous; they run on the JS thread when called from JS):
- `LayoutCache` bindings are untyped and capture raw `[this]` (`KB-052`, `KB-065`).
- Layout `computeSections` clears the cache, then computes (`KB-007`).
- `processScroll` returns ranges (`KB-013`).

**Fabric component specs** (`src/specs/`, 6 files): container, sub-container, measured cell, orthogonal section, scroll-coordinated view, and the TurboModule. Several container props are declared but never read natively (`KB-065`, `CF-024`).

**Native → JS:** `onScroll` (throttled emission) and a synthetic `onScroll` after a `layoutRevision` state change (`KB-012`).

**C++ → iOS:** ShadowNode state via `setStateData` (`KB-045`). The iOS view reads frames from the cache by key on the main thread (`KB-051`).

**Data ownership.** One `LayoutCache` per `Riff` instance (Opus `HLD-D4`).

| Writer | Thread | What it writes |
|---|---|---|
| JS `prepare` (via JSI `computeSections`) | JS | Clears all entries, then writes estimated or seeded frames for every item (O(n)) |
| Container ShadowNode `layout()` | Thread of the commit (§6) | Measured sizes |
| Main-thread components | Main | Read only, except `setProgrammaticScrollActive` (`KB-051`) |

The cache has a mutex, but only **per call**. Multi-call sequences are not atomic (`KB-050`).

---

## 6. Runtime and threading overview

### 6.1 Commit contexts

These are the contexts in which Riff C++ layout code runs.

| # | Context | Thread | Riff `layout()` runs? | Evidence | Status |
|---|---|---|---|---|---|
| 1 | React commit (`completeRoot`), the normal path | JS | Yes. The commit is asynchronous to mount (`mountSynchronously=false`), and mount is scheduled via `updateRendering` | `KB-040`, `KB-046` | Source-established |
| 2 | Surface constraint changes (`constraintLayout`: size or rotation) | Caller, i.e. **main** on iOS | Yes, concurrently with JS-thread cache writes | `KB-041` | Mechanism source-established; frequency **[open]** (`COQ-04`) |
| 3 | Surface start | Global dispatch queue | No Riff layout expected (no children yet) **[inferred]** | `KB-042` | Source-established thread; Riff relevance inferred |

There is **no background layout executor** in RN 0.83.4 (`KB-043`). The repository comment at `CollectionView.tsx:1784-1789` and the early Gemini claims of a "Fabric background thread" are retracted (A §7 item 18).

Within any commit, the optimistic `layoutIfNeeded` runs **outside** the ShadowTree commit lock and retries on conflict. LayoutCache writes from a failed attempt are not rolled back (`KB-044`), and `setStateData` mutates state in place (`KB-045`) **[inferred risk]** (`CF-006`).

### 6.2 Main loops

```mermaid
sequenceDiagram
  participant UI as Main thread (UIScrollView)
  participant JS as JS thread (React + Riff JS)
  participant CPP as C++ (LayoutCache / Module)
  participant FAB as Fabric (commit → mount)
  Note over JS: Render: prepare() in useMemo → JSI computeSections (clear + write all)
  JS->>CPP: computeSections
  Note over JS: SlotManager.sync(render range, measure range)
  JS->>FAB: commit (React elements → ShadowTree)
  FAB->>CPP: ShadowNode.layout() on JS thread: Yoga, then >0.5 pt deltas → engine applyMeasurements (§6.3)
  FAB->>UI: mount (scheduled; updateRendering)
  UI->>JS: onScroll (throttled emission)
  JS->>CPP: processScroll() (sync JSI): stable band → ranges
  JS->>JS: setRenderRange → re-render if changed
  UI-->>JS: synthetic onScroll after layoutRevision state change
```

**Version split.**
- Measurement writes from `endVBatch` bump only `_vVersion`.
- The `processScroll` stable band and JS polling look at `_version`.
- So vertical-only measurement corrections do not by themselves move the window while the offset stays inside the band (`KB-010`, `KB-011`, `KB-012`). The visible effect (blank area) is **[open]** (`COQ-01`).

### 6.3 Layout pipeline: vertical list (S1.1)

Scope: the vertical `list` layout at `7d2acbe`. Other families share the container `layout()` code but were not traced end to end, and stay at KD-1 (unverified). Every step is a source FACT. Thread placement is given only where the claim cites evidence. Nothing here is runtime-verified.

1. **Estimate (JS → JSI → C++).** During render, `prepare()` runs in `useMemo` on the JS thread (`KB-005`). It calls the JSI `computeSections` (`list.ts:242`). The C++ engine computes **every** item frame from estimates and measured sizes, and writes them to the per-instance `LayoutCache`. JSI is the synchronous call boundary into the C++ engine, so this step is a full layout computation, not dimension forwarding.
2. **Window (JS → JSI → C++).** `processScroll` reads the cache and returns ranges and frames (`KB-013`). JS keeps the frames (`CollectionView.tsx:1923`, `:2349`). For V cells it uses them only to lock the width (`:2959-2966`). H cells take width and height from them (`:2830-2865`).
3. **Commit (JS thread, `KB-040`).** React commits the slot-keyed cells (`KB-003`). The container ShadowNode's `layout()` runs Yoga first. Then it diffs each child's Yoga size against the cached size and keeps deltas above 0.5 pt (`KB-099`). It snapshots the MVC anchor (`snapshotAnchorIfNeeded`; at `7d2acbe` regardless of the prop, a GAP against the decided contract, `KB-053`, B1.15), runs the same C++ engine's `applyMeasurements` cascade inside a V batch, and re-reads the frames (`KB-098`). Layout computation is therefore split between Yoga (cell sizes), the C++ engine via JSI (step 1), and the C++ engine via the ShadowNode (this step). It does not all happen inside the ShadowNode.
4. **Publish.** `layout()` publishes positions, child tags, content size and `layoutRevision` through `setStateData` (`KB-098`).
5. **Apply (iOS view).** `updateState:` sets `contentSize`. On a `layoutRevision` change it applies positions to child views by tag and emits a synthetic `onScroll` (`KB-004`, `KB-012`). The mount thread was not re-read in S1.1.

Constraint-change commits run the same `layout()` on the main thread (`KB-041`, §6.1 row 2). B1.1's pre-Yoga injection is not part of this pipeline: it was reverted, and comments saying otherwise are stale (`KB-062a`).

---

## 7. Layout family capability matrix (KD-1 only)

| Family | Engine | Stashes measured sizes across prepare | Visual attributes | Tests (historical `EV-T1`) | KD-2 |
|---|---|---|---|---|---|
| List (V, sectioned, sticky) | C++ `ListLayout` | Yes (fingerprint plus stash, `KB-006`) | Not applicable | 94 + 2 + 11 MVC + 3 stash | D |
| Grid | C++ `GridLayout` | Yes (H stash test **fails**, `KB-086`) | — | 2 (1 fail) | No |
| Masonry | C++ | **No** (`KB-067`) | — | none | No |
| Flow | C++ | **No** (`KB-067`) | — | none | No |
| Compositional (H sub-containers) | C++ plus JS composition | Per entry | Gate aggregated at top level; **false inside sub-containers** (`KB-055`) | none | No |
| radial / spiral / carousel3D / custom | JS (`setAttributesBatch`) | n/a | Gate true at top level; applied only when the frame differs; 3D matrix transposed (`KB-055`) | none | No |
| `customLayout` | JS only | n/a | — | none; native ranges empty, enum lacks `custom` (`KB-058`) | No |
| RTL, inverted | — | — | — | — | Future work **[intent]** (`KB-091`) |

---

## 8. Decisions (as implemented, with labelled rationale)

| ID | Decision | Implemented as | Rationale (label) | Antecedents | Consequences |
|---|---|---|---|---|---|
| `D-01` | Yoga is the only size authority; consumer sizes are estimates | V cells lock width only; measured sizes are written back from `layout()` | **[intent]** `CLAUDE.md`; supported by `KB-061` | Opus `HLD-D1`, `L-29` | The first frame uses estimates; correctness depends on the measurement write-back. The naming rule is violated in `protocol.ts` (`CF-028`). |
| `D-02` | Positions are computed in C++ and applied natively | Engines write the cache; ShadowNode/iOS apply frames by key or tag | Source | `HLD-D2`, `INB-067` | Frames survive React re-render; layout cost moves off React |
| `D-03` | The render range lives in React state; `processScroll` is called from JS | `onScroll` → JSI → `setRenderRange` | Mechanism source-established; **why** is **[open]** (`COQ-09`) | `HLD-D3` | Every window change costs a JS render plus commit |
| `D-04` | One `LayoutCache` per instance | Created in component state | Source | `HLD-D4` | Under StrictMode, a double initializer or destroy-without-recreate creates use-after-free risk (`CF-010`) |
| `D-05` | Separate V/H versions | `_vVersion` vs `_version` (`05f1b22`) | **[intent]** commit message: avoid H-section churn | `HLD-D5` | V corrections are invisible to band/polling (`CF-004`) |
| `D-06` | Keep slots instead of unmounting (Activity hidden) | Pooled and measure-only slots render inside `<Activity mode="hidden">`; the host sits outside | Source; rationale (preserve Fibers, cheap rebind) **[intent]** | `HLD-D6` (refined) | Fibers and outer host views persist; **content views are not mounted** while hidden (`KB-030`, `KB-031`) |
| `D-07` | Visual-attribute gate | Main container prop from the JS layout; C++ engine flag inside sub-containers | Source; **[intent]** perf (`05f1b22`) | `HLD-D7`, `NEW-14` | JS-layout visuals are not applied inside sub-containers; applied only when the frame differs at top level (`CF-016`) |
| `D-08` | Pre-Yoga dimension injection (B1.1) was reverted; B1.1's other two parts were not | `ba9869b` added (a) the injection, (b) removal of `std::ceil` and the 2 pt hysteresis, (c) removal of the iOS gesture-time deferred-frame guard; `44f3014` removed (a) only | **[intent]** "violated Yoga authority" (not re-read) | `HLD-D8`, `INB-069` | Stale comments remain (`CF-030`, `KB-062a`). **S1.1:** none of the three B1.1-era mechanisms is present: no injection, no `ceil` or 2 pt hysteresis, no gesture-time frame deferral. The wrapper height has no tolerance of its own. The 0.5 pt measurement and iOS view-write gates and the frame clamp remain (`KB-099`). Whether they prevent oscillation is **[open]** (`CF-047`, `INB-075`). *(S1, superseded: "nothing damps sub-pixel H wrapper-height changes".)* |
| `D-09` | Index-based slot release on data shift | `stillNeeded` requires an unchanged key at the same index | Source; rationale **[open]** | Correction 1, `INB-002` | Insert/delete above the window rebinds every shifted survivor LIFO (FACT). **S1.1:** Riff keeps the slot-keyed Fibers across the rebind, so consumer local state *may* move to another item; this is a RISK, `RUNTIME_UNVERIFIED` (`KB-003`, `CF-001`, `RV-03a`). *(S1, superseded: "consumer local state follows the slot".)* |
| `D-10` | Cross-section recycling on by default | `crossSectionRecycling = true` | Source; perf **[intent]** (`05f1b22`) | Correction 4 | When it is off, retention grows with sections × types (`CF-003`) |

---

## 9. Principal risks (KD-1 view)

Detail and severity proposals are in F, and validation in G.

1. **Window staleness after vertical measurement**: a source mechanism with unknown visible impact (`CF-004`, `RV-01`).
2. **Concurrent cache access** from main-thread constraint commits and failed optimistic layouts: mechanisms present; outcomes inferred (`CF-005`, `CF-006`, `RV-04`).
3. **Identity churn on index shifts and V↔H moves**: rebinding and remounts are source FACTs. **S1.1:** user-visible state migration is a RISK, `RUNTIME_UNVERIFIED`. CONTRACT (maintainer decision, 2026-11-23): Riff reuses consumer component instances across rebinds, and item-scoped state is the consumer's responsibility; a reset hook is in the backlog (B3.6) (`CF-001`, `CF-007`, `RV-03a`; `docs/engineering/constraints.md` #2). *(S1, superseded: "user-visible state migration and remounts".)*
4. **Debug instrumentation shipped on** (`RNCV_DEBUG_CALLBACKS = true`, `CF-020`).
5. **Test and CI gaps**: there is no CI; CTest registers 0 tests; the window/scroll C++ is untested; the SlotManager unit test does not compile (`CF-034`, `CF-035`, `CF-036`).

---

## 10. Known gaps in this HLD

- `CollectionView.tsx` is only about 45% read (B §5.1). Component responsibilities outside the cited spans come from prior-pass summaries.
- Masonry, Flow, Compositional, the H sub-container, `RNOrthogonalSectionView`, `DiffEngine`, `MetricCollector` and `RNCVScrollObserver` are not described beyond their names and the facts cited above.
- How often constraint commits run, and all visual or timing behaviour, are **[open]** (G).

---

## 11. Validation of this artifact

- **Completeness against prompt §2.** It has C4-1 context, C4-2 container and C4-3 component views, interfaces, the runtime/thread overview with the three commit contexts, a capability matrix and decisions with labelled rationale. No KD-2 content is given for excluded families.
- **Consistency with A.**
  - Uses A's dispositions: no retracted claim appears as behaviour (checked against A §7 items 1–23).
  - The visual-gate refinement, the RN pool 1025 figure, the threading contexts and the Activity correction match A §4.10 and A §5.
- **Unsupported certainty.** Each inferred or intent statement is marked. Frequencies and visible effects are linked to G as open.
- **Citations.** Line spans appear only where needed for orientation; authoritative spans are in E.

## S1 successor corrections (2026-11-20)

Applied from the lab's `runs/A1/A1.3/KB-RECONCILIATION.md` Part C (commit `0b3503d`) and `KB-RECONCILIATION-ADDENDUM-1.md` (commit `bafff5c`). Corrected spans were re-read at `7d2acbe` on 2026-11-18/20; every other entry is unchanged from A0-003 v4 and was written against `7d2acbe` only. *(S1 wording, superseded in S1.1: "verified at `7d2acbe` only".)*

- `D-08`: three-part B1.1 history and its consequences.

## S1.1 successor corrections (2026-11-23)

Drafts pending review. Spans were re-read at `7d2acbe` on 2026-11-23.

- §6.2 diagram and the new §6.3 (FACT; vertical list only): the layout pipeline. Layout is split between Yoga, the JSI-driven engine and the ShadowNode-driven engine cascade.
- `D-08` (FACT + OPEN): the remaining gates replace "nothing damps".
- S1.1 closure (2026-11-23):
  - §6.3 step 3 marks the size-change anchor as a GAP against the MVC contract (`KB-053`).
  - `D-09` and §9 item 3 cite `RV-03a`.
  - The header separates local dependencies from provenance.
- §2 diagram (FACT; independent review round, 2026-11-23): JSI now points to Riff's C++ engine, not to Fabric. Fabric reaches the engine through ShadowNode `layout()`.
- `D-09` and §9 item 3 (FACT + RISK + CONTRACT): state migration is no longer presented as occurring. §9 item 3 records the maintainer decision of 2026-11-23: reuse, with consumer responsibility.
