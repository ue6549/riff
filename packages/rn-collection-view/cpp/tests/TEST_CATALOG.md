# Riff Test Catalog

Master index of **automated** (C++ gtest) and **manual** (example app) test artifacts. Add a row per layout type as specs and demo screens land.

**Package root:** `packages/rn-collection-view/`

---

## How the layers fit

| Layer | What it proves | When to run |
|-------|----------------|-------------|
| **Case matrix** | Every scenario ID, assertion, gtest name, impl status | Planning / gap triage |
| **C++ unit tests** | Layout math, cache, MVC protocol in isolation | CI / `yarn test:cpp:*` |
| **C++ integration tests** | Multi-step engine order (prepare → measure → correct) | Same as v-list gate |
| **Manual checklist** | Fabric + Yoga + native scroll + gestures | Before release / after native changes |
| **XCTest** (backlog) | Full-stack scroll offset after prepend | Last gate; not in catalog yet |

Manual tests do **not** replace C++ UTs. C++ UTs do **not** replace manual or XCTest for scroll stability.

---

## V-List (1D vertical list)

| Role | Path | Notes |
|------|------|-------|
| **Master case matrix** | [`cpp/tests/LIST_LAYOUT_SPEC.md`](LIST_LAYOUT_SPEC.md) | Cat 1–21; GTest column ↔ `ListLayoutTest.cpp` |
| **Layout unit tests** | [`cpp/tests/ListLayoutTest.cpp`](ListLayoutTest.cpp) | `ListLayout.*` — ~94 tests |
| **Post-Yoga / MVC integration** | [`cpp/tests/ListLayoutIntegrationTest.cpp`](ListLayoutIntegrationTest.cpp) | `ListLayoutIntegration.*` — prepend after measure |
| **MVC correction unit tests** | [`cpp/tests/MVCCorrectionTest.cpp`](MVCCorrectionTest.cpp) | `MVCCorrection.*` — anchor / correction protocol |
| **Manual checklist (source)** | [`example/screens/comparison/VLIST_MANUAL_TESTS.md`](../../example/screens/comparison/VLIST_MANUAL_TESTS.md) | Human-readable; edit here first |
| **Manual checklist (in-app)** | [`example/screens/comparison/VListManualTestsContent.ts`](../../example/screens/comparison/VListManualTestsContent.ts) | Copy of MD for Metro; **keep in sync manually** |
| **Demo screen** | `example/screens/comparison/LayoutsTab.tsx` → `ListDemo` | App → **Riff Demo → List ↕** → **? Tests** |

**Commands** (from `packages/rn-collection-view`):

```bash
yarn test:cpp:vlist    # ListLayout.* + ListLayoutIntegration.* + MVCCorrection.*
yarn test:cpp:quick    # rebuild + same filter (after first build:cpp)
```

**Manual gate:** run C++ v-list first, then List ↕ checklist.

**Not covered yet:** XCTest prepend-while-scrolled; inverted/chat list (Cat 21.1, 21.5–21.6 in spec).

---

## Grid

| Role | Path | Notes |
|------|------|-------|
| **Case matrix** | — | *Not written yet* |
| **Unit tests** | [`cpp/tests/GridLayoutTest.cpp`](GridLayoutTest.cpp) | `GridLayout.*` |
| **Manual checklist** | — | *Use Riff Demo → Grid when matrix exists* |

```bash
yarn test:cpp:grid
```

---

## Horizontal list, masonry, flow

| Layout | Case matrix | C++ UT | Manual |
|--------|-------------|--------|--------|
| Horizontal list | — | partial in `ListLayout` (`horizontal=true`) | Riff Demo → List ↔ |
| Masonry | — | — | Riff Demo → Masonry |
| Flow | — | — | Riff Demo → Flow |

Add spec + manual MD rows here when those layouts get a formal matrix.

---

## Evolving this catalog

1. Add **`LAYOUT_SPEC.md`** (or extend naming like `LIST_LAYOUT_SPEC.md`) per layout type.
2. Link spec ↔ `*Test.cpp` in file headers (see `ListLayoutTest.cpp`).
3. Add **`VLIST_MANUAL_TESTS.md`**-style checklist next to the demo screen; mirror into a `*Content.ts` for the app modal until build-time sync exists.
4. Register commands in `package.json` and a row in this file.
