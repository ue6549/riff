# V-List Manual Test Checklist (List ↕)

**Catalog:** [`cpp/tests/TEST_CATALOG.md`](../../../cpp/tests/TEST_CATALOG.md)  
**C++ case matrix:** [`cpp/tests/LIST_LAYOUT_SPEC.md`](../../../cpp/tests/LIST_LAYOUT_SPEC.md)  
**In-app copy:** [`VListManualTestsContent.ts`](VListManualTestsContent.ts) — paste from this file after edits  

**Screen:** App → Riff Demo → **List ↕**  
**C++ gate (run first):** from `packages/rn-collection-view`: `yarn test:cpp:vlist`

Turn **MVC: ON** for prepend/resize stability tests. Compare with MVC OFF to see the jump.

---

## Setup

1. Launch example app (Metro port **8082**, Xcode scheme `CollectionViewExample`).
2. Open **Riff Demo → List ↕**.
3. Tap **? Tests** in the control bar to reopen this checklist anytime.

---

## Control bar map

| Control | What it exercises |
|---------|-------------------|
| **→ Top / → #42 / → Bot** | Programmatic scroll (Cat 18) |
| **+Insert / +1Top** | Prepend 3 or 1 row (Cat 5.2, 8.3, SN Phase 4) |
| **+Append** | Append 3 rows at bottom (feed pagination) |
| **Snap+3** | Snapshot API append (F1.2) |
| **×Delete / -1Top** | Remove top 3 or 1 row (Cat 5.8/5.9) |
| **↕S0[0] / ↕S1[0] / ↕S2[-1]** | Invalidate + resize; cross-section cascade (Cat 5.4, 12.6) |
| **MVC ON/OFF** | `maintainVisibleContentPosition` |
| **Sep ON/OFF** | Separators + spacing (Cat 3.6, 10.3) |
| **Y / Pf / Ev / Deco** | Scroll offset + prefetch/evict + decoration count |

---

## Procedures

### 1. Prepend + MVC (Cat 8.3, 21.1)

1. **MVC: ON**
2. Scroll S0 until item ~15 is at the top of the viewport.
3. Tap **+Insert**.
4. **Pass:** visible content does not jump; new rows appear above.
5. **MVC: OFF**, repeat — content **should** jump (expected contrast).

### 2. Append / pagination (Cat 5.1, F1.2)

1. Scroll near bottom of S0.
2. Tap **+Append** — rows added at end; scroll position stable if not at exact bottom.
3. Tap **Snap+3** — same via snapshot API; no crash, count grows.

### 3. Delete top rows (Cat 5.8)

1. Tap **×Delete** three times or once (removes top 3).
2. **Pass:** no double-gap between first two survivors; sticky header still correct.

### 4. Resize / self-sizing (Cat 5.4, M4.3)

1. **MVC: ON**, scroll mid-list.
2. Tap **↕S0[0]** — first S0 cell toggles tall copy.
3. **Pass:** no scroll jump; cells below shift down.
4. Repeat **↕S1[0]** (cross-section) and **↕S2[-1]**.

### 5. Tap-to-expand (Yoga resize)

1. **MVC: ON**, scroll so item ~10 is visible.
2. **Tap any S0 cell** — toggles extra lines (intrinsic height).
3. **Pass:** layout updates; if expanded cell is above viewport, visible rows stay pinned (MVC).

### 6. Async image height (download → resize)

1. Find S0 rows labeled **Image row** (every 7th item).
2. **Pass:** placeholder → image loads → cell grows without overlap/gap artifacts.
3. With **MVC ON**, scroll past an image row, wait for load — no jump.

### 7. Touch while scrolling

1. Fling-scroll S0, tap a cell mid-fling.
2. **Pass:** tap registers on the intended cell; no stuck scroll; sticky headers still track.

### 8. Sticky + push (F2.2, F2.3)

1. Scroll through S0 → S1 → S2 boundaries slowly.
2. **Pass:** sticky headers/footers push correctly; S0 shimmer timer keeps running after scroll-off (identity).

### 9. Separators (Cat 3.6)

1. **Sep: ON** — visible separator lines between items; item spacing still applied.
2. **Sep: OFF** — separators gone; spacing unchanged.

### 10. Section decorations (Cat 10)

1. Watch **Deco:N** while resizing **↕S0[0]**.
2. **Pass:** section background grows with section; z-order behind cells.

### 11. Prefetch window (F1.3)

1. Scroll down through S0/S1; watch **Pf** increment.
2. Scroll back up quickly; **Ev** may increment after **Pf** has fired once.
3. **Pass:** prefetch leads render (Pf grows before you reach distant items).

### 12. Scroll-to (Cat 18)

1. Scroll to middle, tap **→ Top**, **→ #42**, **→ Bot**.
2. **Pass:** lands on expected rows without crash.

---

## Not covered here (XCTest backlog)

- Automated prepend-while-scrolled contentOffset assertion (CI).
- Inverted / chat-style list (Cat 21 — feature backlog).

---

## Related screens (legacy — prefer List ↕)

These flows are now integrated into List ↕. Old entries under **Tests** in the app menu can be removed later.

| Former screen | Now in List ↕ |
|---------------|---------------|
| M4.3 Self-Sizing | Tap-to-expand + ↕ buttons |
| F1.2 Snapshot | Snap+3 button |
| F1.3 Prefetch | Pf / Ev counters |
| SN Phase 4 MVC | +Insert / +1Top / -1Top + MVC toggle + Y metric |
| F2.3 Sticky Push | stickyMode="push" on sections |

**FlashList Comparison** remains a separate perf feed benchmark, not a layout correctness gate.
