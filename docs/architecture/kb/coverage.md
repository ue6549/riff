FILE: docs/architecture/kb/coverage.md (successor of the A0-003 v4 structure-and-coverage file; provenance only, see `../INDEX.md`)
STATUS: SUCCESSOR S1.1 of A0-003 v4 · AS_IMPLEMENTED (`7d2acbe`) · A0 conditionally accepted; S1 corrections reviewed 2026-11-20 (none touched this file); S1.1 corrections (2026-11-23, last section) are drafts pending review. Nothing is runtime-verified. See `../INDEX.md`.
SOURCE PIN: `rn-collection-view` @ `7d2acbe` · React 19.2.0 · RN 0.83.4
DEPENDS ON: nothing outside this repository for use. Claim identities and dispositions originate in lab artifact A (v2), which is provenance only (`../INDEX.md`, "Evidence and provenance"). *(S1 header, superseded in S1.1: "Lab @ `c07e272` (with uncommitted A0-003 files)"; "DEPENDS ON: `input-provenance-and-claim-dispositions.md` (artifact A, v2)".)*

# B. Knowledge structure and coverage

This file defines how the Riff knowledge base is organised: which documents exist, what each one may contain, how claims are identified and labelled, and where source coverage stands. It makes no technical claims of its own beyond the coverage statements in §5.

---

## 1. Document set and responsibilities

| Doc | File | Owns | Must not contain |
|---|---|---|---|
| A | `input-provenance-and-claim-dispositions.md` (**lab only; not in this repository; provenance**) | Input inventory; the disposition of every historical claim (namespaced IDs); retractions; test freshness | New architecture prose |
| B | this file | Schema, IDs, knowledge-depth (KD-1/KD-2) criteria, coverage matrix | Behavioural claims |
| C | `hld.md` | KD-1 for every subsystem, presented as C4-1 system context, C4-2 containers and C4-3 components, plus interfaces, the thread/commit-context overview and decisions | Line-level mechanism (that belongs in D); finding lists (F) |
| D | `lld-vertical-list.md` | KD-2 for the **iOS vertical list only**: identity, prepare, ranges, SlotManager, resource layers, the quantitative lifecycle model, threading, MVC, stickies, failure paths, test seams | Other layout families; duplicated ledger rows (it links to `KB-nnn` instead) |
| E | `ledger.md` | Atomic, citable claims `KB-nnn` with label, evidence, freshness, counterexample/invalidation, change impact | Narrative |
| F | `findings.md` | Every defect/risk/drift candidate `CF-nnn`, deduplicated and lossless, including RETRACTED history | Fixes |
| G | `open-questions.md` | Open questions `COQ-nn`, runtime validation plan `RV-nn`, cheap static checks `SC-nn` | Answers presented as facts |
| H | `a0-consolidation-assessment.md` (**lab only; not in this repository; provenance**) | Pass assessment, acceptance gates, A1 questions | New claims |

**Cross-link rule.** C and D cite `KB-nnn` (E), `CF-nnn` (F) and `COQ-nn`/`RV-nn` (G) instead of restating them. A line citation appears in C or D only when the mechanism is explained there; the authoritative evidence sits in E.

**Canonical location (S1.1).** The canonical files are B–G in `docs/architecture/kb/` of this repository, indexed by `docs/architecture/INDEX.md`. References to A or H, and "A §n" citations, identify historical provenance. They are not needed to use B–G. *(A0-003 operational text, superseded: "These drafts stay in `runs/A0-003/`. Nothing is written to `context/architecture/` … Promotion to `context/` is a human decision (H, gate G7).")*

---

## 2. Identifier scheme

| Prefix | Scope | Example | Stability |
|---|---|---|---|
| `KB-nnn` | Consolidated ledger claim (E) | `KB-014` | Stable from this draft onward. Never renumbered; retire by status. |
| `CF-nnn` | Consolidated finding (F) | `CF-007` | Same |
| `COQ-nn` | Consolidated open question (G) | `COQ-03` | Same |
| `RV-nn` / `SC-nn` | Runtime validation / static check (G) | `RV-01` | Same |
| `Model/pass/ID` | Historical antecedent (A §4) | `Opus/review-02/INB-017`, `Gemini/review-01/FND-018` | Immutable; history only |
| `A0-003/NEW-nn` | Candidate first raised in A0-003 (A §4.9–4.10) | `A0-003/NEW-02` | Immutable; mapped into `CF-nnn` |

Every `KB`/`CF`/`COQ` entry lists its **antecedents** (namespaced IDs). Bare `FND-013`, `L-09` or `INB-017` is not allowed in C–H prose when ambiguity is possible. Inside a table whose header names the namespace, the short form is acceptable.

---

## 3. Evidence labels and the claim record

**Labels** (from A §0, unchanged): `SOURCE_OBSERVED`, `FRAMEWORK_SOURCE_OBSERVED`, `TEST_FRESH_AT_HEAD`, `TEST_STALE`, `UPSTREAM_TAGGED_SOURCE`, `DOCUMENTED_INTENT`, `INFERRED_FROM_SOURCE`, `RUNTIME_UNVERIFIED`, `NOT_CHECKED`, `REFUTED`.

**Required distinction.** Five kinds of statement are kept apart, and every C/D statement belongs to exactly one:

| Kind | Labels allowed | Example phrasing |
|---|---|---|
| Source-established mechanism | `SOURCE_OBSERVED`, `FRAMEWORK_SOURCE_OBSERVED` | "Phase 2 releases a slot when …" |
| Inferred outcome | `INFERRED_FROM_SOURCE` | "This **implies** …" / "Expected: …" |
| Runtime-tested behaviour | `TEST_FRESH_AT_HEAD` (unit level only; no device evidence exists) | "The Opus/review-01 out-of-tree run shows …" |
| Design intent | `DOCUMENTED_INTENT` | "The spec states …" |
| Unresolved | `RUNTIME_UNVERIFIED`, `NOT_CHECKED` | "Unknown: … (COQ-nn)" |

A mechanism can be `SOURCE_OBSERVED` while its user-visible effect is `RUNTIME_UNVERIFIED`. When that is the case, both labels are given.

**Ledger record (E).** **S1.1:** this list is aligned to the actual table columns. The ledger columns are:
- `ID`
- `Claim`
- `Kind`: M / I / T / D / U. This encodes the evidence label; mixed rows say so, for example "M (outcome I)".
- `Evidence`: path:lines at `7d2acbe` or in the installed framework.
- `Fresh`: the freshness code, legend in E.
- `Antecedents`
- `Re-verify when`: this one field combines "invalidated if" and "change impact".

*(The superseded schema listed separate `Label(s)`, `Invalidated if` and `Change impact` fields that the table never had.)*

**Finding record (F).** The findings columns are:
- `ID`
- `Title`
- `Cat.` (defect / risk / drift / gap / info)
- `Sev. (proposed)`
- `Status`: CONFIRMED / INFERRED / UNRESOLVED / RETRACTED. Its prose carries the evidence classification, for example "mechanism CONFIRMED; effect UNRESOLVED".
- `Evidence`: `KB-nnn` references.
- `Antecedents`
- `Validation`: an `RV`/`SC` link.

§1.6 uses the shorter columns `ID | Item | Status | Antecedents | Next step`. *(The superseded schema listed a separate `Label(s)` field and a "test-infra" category.)*

---

## 4. Knowledge-depth criteria (KD-1 / KD-2)

**v3 terminology correction.** Earlier drafts called these "Level 1" and "Level 2" and glossed Level 1 as "C4 context, containers, components". That conflated two unrelated scales:

| Scale | Values | What it measures | Where used |
|---|---|---|---|
| **Knowledge depth** (ours) | **KD-1** (formerly "Level 1"), **KD-2** (formerly "Level 2") | How deep and how well-evidenced the description of a subsystem is | B §4 gate; C §7 and component table; D scope |
| **C4 diagram level** (Simon Brown's C4 model) | C4-1 System Context, C4-2 Container, C4-3 Component, C4-4 Code | Zoom level of an architecture diagram | C §1–§3 views |

There is no mapping between the two. In particular, KD-1 is not "C4 Level 1": a KD-1 description *uses* C4-1 to C4-3 views. KD-2 is an arc42 runtime view plus mechanism detail. It is closest to C4-3/C4-4 for one path, but it is defined by evidence requirements, not by zoom. Old "Level 1/2" wording that remains in historical text means KD-1/KD-2.

**KD-1 (component knowledge)** covers every shipped subsystem, using C4-1 (context), C4-2 (containers) and C4-3 (components) views. It names responsibilities, interfaces and data ownership, and links to evidence. It is allowed with partial source reading if gaps are marked.

**KD-2 (mechanism / runtime knowledge: arc42 runtime view, LLD)** is allowed only when all of the following hold:
1. The core path is `SOURCE_OBSERVED` end to end at `7d2acbe` (JS → C++ → Fabric → iOS mount).
2. The claims it relies on have been dispositioned, so no unread historical claim can contradict it. **S1.1:** the operative record of dispositions is this repository's ledger (E) and findings, including the lossless index (F §3). A is provenance only. *(Was: "dispositioned in A".)*
3. Its quantitative statements are reproducible from cited formulas, or are labelled ILLUSTRATIVE.
4. It was in the A0-003 scope. The successor keeps that scope: only the iOS vertical list is at KD-2. *(S1.1; was "It is in scope for A0-003 (prompt §2)". "Prompt excludes" below means "excluded from the A0-003 scope".)*

| Subsystem | KD-1 | KD-2 | Reason |
|---|---|---|---|
| iOS vertical list (List layout, flat and sectioned, sticky headers, `measureAhead`, SlotManager, MVC) | C | **D** | Meets 1–4 |
| H sub-container (orthogonal section) | C | **No** | Prompt excludes; `processHScroll` and `RNCollectionSubContainerView.mm` only partly read |
| Grid | C | No | Partial read; failing test (`EV-T1`) |
| Masonry, Flow | C | No | Partial read; prompt excludes |
| Compositional | C | No | Partial read; prompt excludes |
| JS layouts (radial, spiral, carousel3D, hex, custom, interludes) | C (one row) | No | Out of scope; mostly `NOT_READ` |
| Android | C (absence) | No | No Android sources exist at `7d2acbe` (`CF` drift item) |

---

## 5. Coverage matrix

**Status values** (as defined for A0-003; unchanged):
- `NOT_READ`: no pass dispositioned a claim from this module.
- `READ_PARTIAL`: specific spans are cited.
- `SOURCE_CONFIRMED`: the spans the KD-2 path relies on were re-read in A0-003 or Opus/review-02.
- `TEST_FRESH`: covered by `EV-T1` (historical, out of tree, unit level).
- `RUNTIME_UNVERIFIED`: always true for runtime behaviour, so it is not repeated per row.

Line counts are at `7d2acbe` (`wc -l`).

### 5.1 JS/TS (`src/`)

| Module | Lines | Status | Spans relied on (examples) | Used by |
|---|---|---|---|---|
| `components/CollectionView.tsx` | 3710 | READ_PARTIAL (~45%); KD-2 spans SOURCE_CONFIRMED | 825, 1029–1040, 1183, 1296–1331, 1656–1768, 1933–1938, 2126–2127, 2164–2169, 2354–2486, 2780–3108, 3230–3233, 3678 | C, D |
| `components/SlotManager.ts` | 430 | SOURCE_CONFIRMED (Phases 1–4, `_poolKey`); unit test **stale/broken** (`EV-T5`) | 91, 191–334, 410–412 | D |
| `components/CollectionSnapshot.ts` | 250 | READ_PARTIAL (prior passes) | mutation API | C |
| `components/CollectionSubContainer.tsx` | 220 | READ_PARTIAL | — | C |
| `LayoutCache.ts` | 95 | READ_PARTIAL | JSI wrapper | C |
| `index.ts` | 46 | READ_PARTIAL (extraction) | 16, 44–45 | C |
| `layouts/list.ts` | 327 | SOURCE_CONFIRMED (prepare, stash, debug read) | 115–139, 210–231, 247–249 | D |
| `layouts/grid.ts`, `masonry.ts`, `flow.ts` | 234 / 226 / 269 | READ_PARTIAL (stash presence or absence only) | — | C |
| `layouts/compositional.ts` | 756 | READ_PARTIAL | 476–477 | C |
| `layouts/radial.ts`, `spiral.ts`, `carousel3D.ts`, `custom.ts` | 197 / 191 / 194 / 109 | READ_PARTIAL (`writesVisualAttributes` only) | — | C |
| `layouts/hex.ts`, `interludes.ts`, `index.ts` | 156 / 179 / 20 | NOT_READ | — | — |
| `specs/*` (6 files) | 17–98 | READ_PARTIAL | `NativeCollectionViewModule.ts:17` | C |
| `types/protocol.ts` | 758 | READ_PARTIAL | 294–307 | C, F |
| `types/layout.ts`, `plugin.ts`, `window.ts`, `geometry.ts`, `index.ts` | 205 / 75 / 122 / 74 / 9 | NOT_READ | — | — |

### 5.2 C++ (`cpp/`)

| Module | Lines | Status | Spans relied on | Used by |
|---|---|---|---|---|
| `LayoutCache.cpp` / `.h` | 1366 / 481 | SOURCE_CONFIRMED (batch, stash, range search, sizing state); TEST_FRESH (`EV-T1`, HeightStash plus indirect) | 58–107, 221–223, 618–719, 977–992; `.h:417-418` | C, D |
| `CollectionViewModule.cpp` / `.h` | 1622 / 233 | READ_PARTIAL; `processScroll` band and range spans SOURCE_CONFIRMED; **no tests** | 404–445, 600–721 | D |
| `WindowController.h` | 202 | SOURCE_CONFIRMED; **no tests** | 156–199 | D |
| `layouts/ListLayout.cpp` / `.h` | 1177 / 196 | SOURCE_CONFIRMED (compute from cache, JSI clear); TEST_FRESH (`EV-T1`: 94 + 2 + 11) | 362–446, 962–995, 1151–1160 | D |
| `layouts/GridLayout.cpp` | 1087 | READ_PARTIAL; TEST_FRESH with **1 failure** | 491–495 | C |
| `layouts/MasonryLayout.cpp`, `FlowLayout.cpp`, `CompositionalLayout.cpp` | 892 / 704 / 602 | NOT_READ beyond single facts (`MasonryLayout.cpp:874`, extraction only); S1.1: `CompositionalLayout::applyMeasurements` change filter and wrapper height (`KB-099`) | S1.1: `CompositionalLayout.cpp` 203, 281–288, 454–492 | C |
| `CollectionViewContainerShadowNode.cpp` | 770 | READ_PARTIAL; **S1.1:** `layout()`, `correctChildPositionsIfNeeded`, `updateStateIfNeeded` SOURCE_CONFIRMED (`KB-098`, `KB-099`) | 236–244, 544; S1.1: 187–768 | C, D |
| `CollectionSubContainerShadowNode.cpp` | 936 | READ_PARTIAL (LCV skip; S1.1: cell delta threshold) | S1.1: 622–666 | C |
| `LayoutEngine.h` | 128 | READ_PARTIAL | 105–107, 125 | C |
| `SpatialIndex.*`, `ScrollAlignment.*` | 156 / 130 | TEST_FRESH (compiled into `EV-T1`); logic NOT_READ | — | — |
| `DiffEngine.*`, `MetricCollector.h`, `Geometry.h` | 153 / 66 / 19 | NOT_READ | — | — |
| `LayoutCacheRegistry.h` | 46 | READ_PARTIAL; `weak_ptr` lines NOT_CHECKED | — | C |
| `*State.h`, `*ComponentDescriptor.h` | 92–103 / 19–20 | READ_PARTIAL | — | C |
| `tests/*` | — | `EV-T1` historical; CTest registers 0 (`EV-T6`); C++17 vs C++20 (`EV-T7`). Local reproduction: `yarn test:cpp` (`docs/engineering/validation.md`) | S1.1: `MVCCorrectionTest.cpp` 20–32, 201–215 (`KB-053b`) | E, G |

### 5.3 iOS (`ios/`)

| Module | Lines | Status | Spans relied on | Used by |
|---|---|---|---|---|
| `RNCollectionViewContainerView.mm` | 703 | READ_PARTIAL (scroll delegate, synthetic `onScroll`) | 275–377 | D |
| `RNMeasuredCellView.mm` | 365 | READ_PARTIAL | — | D |
| `RNScrollCoordinatedViewView.mm` | 364 | READ_PARTIAL (sticky transform, no recycle reset) | 311–312, 352–355 | D |
| `RNCVContentView.mm` | 30 | SOURCE_CONFIRMED (full) | 5–24 | D |
| `RNCollectionSubContainerView.mm` | 1081 | READ_PARTIAL (visual attributes, matrix; S1.1: view-write gates and frame clamp, `KB-099`) | S1.1: 664–698, 806–820 | C |
| `RNOrthogonalSectionView.mm`, `RNCVScrollObserver.mm`, `CollectionViewModule.mm` | 496 / 69 / 229 | NOT_READ | — | — |

### 5.4 Framework (installed `node_modules`, RN 0.83.4 / React 19.2.0)

Every cited span is `FRAMEWORK_SOURCE_OBSERVED`: `ReactFabric-prod.js` (5451–5512, 10402–10412), `ConcreteViewShadowNode.h`, `ConcreteShadowNode.h:138-142`, `sliceChildShadowNodeViewPairs.cpp:57-67`, `UIManagerBinding.cpp:445-470`, `SurfaceHandler.cpp`, `RCTFabricSurface.mm`, `Scheduler.cpp`, `RuntimeScheduler_Modern.cpp`, `EventQueue.cpp`, `EventBeat.cpp`, `ShadowTree.cpp:296-339`, `SchedulerToolbox.h`, `RCTComponentViewRegistry.mm`, `RCTViewComponentView.mm:613-631`.

**Not traced:**
- the mount-transaction ordering of Delete vs Create, which stays `RUNTIME_UNVERIFIED` per the human decision;
- React's internal commit-phase order relative to `useLayoutEffect`;
- the Android mounting layer.

### 5.5 Coverage summary

| Area | Read for KD-2 | Fresh tests (historical → v3 A0-003 validation) | Runtime |
|---|---|---|---|
| Vertical-list JS path | Yes (targeted) | None (SlotManager test broken) → **SlotManager: 17 characterization tests + 1 invariant test in an external harness** (`SC-02`, `SC-03`) | None |
| Vertical-list C++ path | Yes | LayoutCache, ListLayout only → **re-run from a clean archive (`SC-09`)**, plus flat identity / stash and version-layer tests (`SC-04`, `SC-06`) | None |
| Window/range C++ | Yes | **None** → **10 harness tests (`SC-01`)**. `processScroll` itself is still untested (needs a JSI runtime). | None |
| iOS mount/views | Partial | None | None |
| Other families | No | Grid 2 tests (1 fail) | None |

**The largest risks of misinformation in C and D** come from three gaps: (1) `CollectionView.tsx` is only about 45% read; (2) `WindowController` and `processScroll` have no tests (v3: `WindowController` and the range search now have external harness tests; `processScroll` still has none); (3) there is no device evidence. D compensates by labelling every count as a static calculation.

---

## 6. Validation of this artifact

- **Revision v3 (A0-003 human review).**
  - §1 and §4 were renamed from "Level 1/Level 2" to knowledge depths KD-1/KD-2, and separated from C4 diagram levels. The old §4 gloss "Level 1 (C4 context, containers, components)" is superseded: those are C4-1 to C4-3 *views* used by KD-1.
  - §5.5 gained the A0-003 validation results.
  - The §2 ID scheme is unchanged. One E-specific rule was added: split claims use letter suffixes (`KB-010a`) and keep the parent row, and never-issued numbers are recorded as VOID (E §0).
- **Completeness.** It covers schema, IDs, knowledge-depth criteria, and a coverage matrix for every tracked module under `src/`, `cpp/` and `ios/` (line counts from `git ls-files` at `7d2acbe`).
- **Consistency with A.** The coverage statuses match A §2, §3.1, §5 and §8. No claim is promoted.
- **Unsupported certainty.** It makes no behavioural claims. Coverage for modules relied on only through extraction is marked "(extraction)".

## S1.1 successor corrections (2026-11-23)

These are drafts pending review.

- Header and §1 (CONVENTION): this file no longer depends on lab artifacts A and H. They are marked as provenance only.
- The A0-003 operational instructions are quoted and marked superseded: the canonical location in `runs/A0-003/`, the promotion gate G7, and the references to prompt §2 and §6.
- §5.2 and §5.3 (FACT): the S1.1 re-reads are recorded (`KB-053b`, `KB-098`, `KB-099`). No status was promoted beyond the spans actually re-read.
- §5.5 and §6 are unchanged.
- **Independent review round (2026-11-23):**
  - §3 record schemas are aligned to the actual table columns (CONVENTION).
  - §4 criterion 2 now names the local ledger and findings as the operative disposition record, with A as provenance.
