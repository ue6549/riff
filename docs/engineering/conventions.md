# Riff engineering conventions

How work is done in this repository: existing conventions as observed at `7d2acbe`. Architectural facts belong in
[`../architecture/`](../architecture/INDEX.md); constraints are in [`constraints.md`](constraints.md). No lint or
format rule is enforced repository-wide yet. Follow the existing style of the file you touch, and apply any new check
to changed code first.

## Layout

| Path | Holds |
|---|---|
| `packages/rn-collection-view/src/` | TypeScript library: `components/` (`CollectionView.tsx` exports `Riff`, `SlotManager.ts`), `layouts/`, `types/`, `specs/` (codegen) |
| `packages/rn-collection-view/cpp/` | C++ layout core, LayoutCache, Fabric ShadowNodes and state; `layouts/` engines; `tests/` gtest |
| `packages/rn-collection-view/ios/` | Objective-C++ Fabric component views and the TurboModule |
| `packages/rn-collection-view/example/` | Example app (`CollectionViewExample`), Yarn workspace of the package |
| `packages/rn-collection-view/lib/` | Generated `bob build` output (tracked; do not edit by hand) |

## TypeScript

- `strict` is on (`tsconfig.json`); `yarn typecheck` must stay green.
- Library code in `src/` uses **relative imports**. Example code imports the library through `@riff/*`
  (`example/tsconfig.json` `paths` and `example/metro.config.js` `resolveRequest`). Do not add wrapper components.
- New native specs go in `src/specs/` only; copy the pattern of `RNCollectionViewContainerNativeComponent.ts`.
- Formatting: the only Prettier config is `example/.prettierrc.js` (`singleQuote`, `trailingComma: 'all'`,
  `arrowParens: 'avoid'`); the only ESLint config is `example/.eslintrc.js` (`@react-native`). The library's
  `yarn lint` has no config (see [`validation.md`](validation.md)).

## C++ and Objective-C++

- The pod builds C++20 (`Riff.podspec`); the tests build C++17. Keep code compiled by `cpp/tests/CMakeLists.txt`
  C++17-compatible.
- No `.clang-format` or `.clang-tidy` exists. Match the surrounding style.
- After adding a `.cpp` file, run `pod install` (CMake discovers files only then), then clean-build in Xcode.

## Debug flags

- JS: `RNCV_DEBUG_LOGS`, `RNCV_LAYOUT_DEBUG_LOGS` in `src/components/CollectionView.tsx`. Native: `RNCV_ENABLE_NATIVE_LOGS`,
  `RNCV_ENABLE_STICKY_TRACE` and similar per-file `#define`s. Keep them off in commits.
- Known exception: `RNCV_DEBUG_CALLBACKS = true` at `CollectionView.tsx:825` ships the debug HUD and callbacks (`CF-020`).

## Workflow

- Work on a feature branch; never commit directly to `main`. If a task names a branch or revision, stay on it: do not
  switch branches, pull or rebase unless asked.
- Plan before any non-trivial change and get sign-off. Keep changes small.
- Commit subjects follow `type(scope): summary` (for example `fix(logs): …`, `test(v-list): …`).
- Metro must run on port **8082** (`example`: `yarn start`; the Xcode scheme sets `RCT_METRO_PORT=8082`). Port 8081 is
  used by other apps on the maintainer's machine. Reset the cache with `yarn start --reset-cache` if behaviour is unexpected.

## Documentation

- Current: `README.md`, `AGENTS.md`, `docs/engineering/`, `docs/architecture/` and the test docs under
  `cpp/tests/` and `example/screens/comparison/`.
- Requires validation: `docs/wip/`. Historical: `docs/archive/` (never cite as current).
- Correcting a KB entry: edit its row, add a line to that document's S1 change log, keep IDs stable, then run
  `python3 scripts/validation/check_kb_index.py docs/architecture/INDEX.md docs/architecture`.
- Stale code comments and known doc inaccuracies are tracked in [`doc-debt.md`](doc-debt.md); fix them in source
  through a reviewed change, not as part of documentation moves.
