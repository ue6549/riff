# Validation status

What can be checked today, how, and what the current result is. Re-run a check before claiming its result for a new
revision. Known-red results are baseline facts, not new regressions.

**Last recorded:** 2026-11-20 at `7d2acbe` (this branch changes documentation only). Local toolchain: Node 20.9.0,
Yarn 1.22.22, cmake 4.4.3, Apple clang 17.0.0. The example declares `node >=20.19.4` (`example/package.json`) and
`.nvmrc` says 20.19.0; the checks below ran on 20.9.0.

All commands run from `packages/rn-collection-view/` unless stated.

| Check | Command | Result (2026-11-20) | Notes |
|---|---|---|---|
| Library typecheck | `yarn typecheck` | **pass** | `tsc --noEmit` over `src/` only (`tsconfig.json`) |
| C++ unit tests | `yarn test:cpp` | **111 / 112 pass**; known red: `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes` at `cpp/tests/GridLayoutTest.cpp:66` (286 vs 324) | Ran out of tree (`cmake -S cpp/tests -B <tmp>`), because `build:cpp` deletes `cpp/tests/build`. Same failure as the A0 audit (`KB-086`, `CF-014`); cause undetermined |
| C++ subsets | `yarn test:cpp:vlist`, `test:cpp:grid`, `test:cpp:quick` | not run separately | gtest filters over the same binary |
| Library lint | `yarn lint` | **broken** (exit 2) | No ESLint config covers `src/`; ESLint is configured only in `example/` |
| Example typecheck | `cd example && npx tsc --noEmit` | **20 errors** | Missing `../SlotManager` (removed in `3e3a5be`); FlashList v2 props (`estimatedItemSize`); `performance` undeclared at `src/components/CollectionView.tsx:1230` |
| Example Jest | `cd example && yarn test` | **2 / 2 suites fail, 0 tests run** | `SlotManager.test.ts`: cannot find `../SlotManager`. `App.test.tsx`: Jest transform fails (`Cannot use import statement outside a module`). SlotManager has no working unit test |
| iOS build and run | Xcode, `example/ios/CollectionViewExample.xcworkspace` | not run in this pass | Manual; see [the README](../../README.md#getting-started) |
| Manual V-list checklist | [`VLIST_MANUAL_TESTS.md`](../../packages/rn-collection-view/example/screens/comparison/VLIST_MANUAL_TESTS.md) | not run in this pass | In-app copy: `VListManualTestsContent.ts` (kept in sync by hand) |
| Native sanity checklist | [`docs/wip/native-sanity-checklist.md`](../wip/native-sanity-checklist.md) | not run; document requires validation | |
| CI | — | **none configured** | No `.github/` or other CI in the repository |

## Coverage gaps (from the KB)

- C++ tests cover `LayoutCache`, `SpatialIndex`, `ScrollAlignment`, `ListLayout` and `GridLayout` only. Masonry, Flow,
  Compositional, `DiffEngine`, `WindowController`, the ShadowNodes and the iOS views have no tests (`CF-034`).
- CTest registers 0 tests, so a CTest-only gate reports a false pass; tests build as C++17 while the pod builds C++20;
  a legacy test binary `cpp/tests/rncv_tests` is tracked (`CF-035`).
- Runtime behaviour (scrolling, gestures, H sections, MVC on device) is verified only manually, if at all. Planned
  runtime checks: `RV-nn` in [`open-questions.md`](../architecture/kb/open-questions.md).

Test case matrix and layer roles: [`cpp/tests/TEST_CATALOG.md`](../../packages/rn-collection-view/cpp/tests/TEST_CATALOG.md),
[`cpp/tests/LIST_LAYOUT_SPEC.md`](../../packages/rn-collection-view/cpp/tests/LIST_LAYOUT_SPEC.md).

## Run 2 — SDD verification gaps (reconcile with backlog; S1.1 final)

Trustworthy deterministic checks are a prerequisite for practical SDD. This table maps the baseline above to existing backlog coverage and flags gaps for **Run 2 reconciliation** (no new backlog IDs in S1.1).

| Gap | Current baseline (this file) | Backlog / KB | Run 2 note |
|---|---|---|---|
| Known-red C++ test | `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes` FAIL (`CF-014`, `KB-086`) | **B8.1** (broad C++ coverage); diagnose product vs test | Needs explicit Run 2 task or B8.1 acceptance criterion for this test |
| CTest / binary hygiene | CTest registers 0 tests; C++17 vs C++20; tracked `rncv_tests` (`CF-035`) | **B8.1** partial | Insufficient alone — needs CI gate definition |
| Library ESLint | `yarn lint` broken (no config for `src/`) | **Not named** in `BACKLOG.md` | Run 2: add lint config or scoped check + CI step |
| Example TypeScript | 20 errors (`CF-036` / removed `SlotManager` import path) | **B1.16** mentions harness; **B8.2** TS layout tests | Run 2: repair example imports + align FlashList props |
| Example Jest | 2/2 suites fail, 0 tests run | **B8.2**; SlotManager harness | Run 2: fix transform path; wire SlotManager unit tests |
| Repository CI | None | **B1.13** tier 1 (CI matrix) | Depends on trustworthy unit layer first |
| Runtime / device | Manual checklists only; `RV-nn` not run | **B3.7** catalogue; **B4.22** H gestures | Catalogue ties layers to commands; do not mark RV as passed |
| Native sanity doc | `native-sanity-checklist.md` stale (`DD-17`) | No dedicated item | Run 2: validate or archive steps |
| KB index checker | `scripts/validation/check_kb_index.py` | S1.1 only | Consider CI doc gate in Run 2 |

Nothing in this section marks broken suites as healthy.
