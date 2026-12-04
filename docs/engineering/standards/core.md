# Core engineering standards

> **PROPOSED, PENDING MAINTAINER REVIEW.** Part of the [engineering standards](../conventions.md); read the index first for authority, policy states and the loading contract. A rule's basis says where it comes from (SOURCE FACT, APPROVED DECISION, PROPOSED CONSTRAINT, EXISTING, PROPOSED, UNVERIFIED; definitions in index §3); none of them makes a `CS-*` rule approved. Observations were made at source `7d2acbe`.

Loaded for any production-code change. Language-specific forms of the shared rules (for example CS-CONST-07 to CS-CONST-09) stay here so each rule has one location. Contents: repository context, Git and handoff workflow, architectural boundaries, constants, modularity, dependencies and global state, threading and synchronisation.

## Repository context (facts, not rules)

| Path | Holds |
|---|---|
| `packages/rn-collection-view/src/` | TypeScript library: `components/` (`CollectionView.tsx` exports `Riff`; `SlotManager.ts`, `CollectionSnapshot.ts`, `CollectionSubContainer.tsx`), `layouts/`, `types/`, `specs/` (codegen), `LayoutCache.ts`, `index.ts` |
| `packages/rn-collection-view/cpp/` | C++ layout core, `LayoutCache`, Fabric ShadowNodes and state, JSI module; `layouts/` engines; `tests/` gtest |
| `packages/rn-collection-view/ios/` | Objective-C++ Fabric component views and the TurboModule (`RiffModule`) |
| `packages/rn-collection-view/example/` | Example app (`CollectionViewExample`), Yarn workspace of the package |
| `packages/rn-collection-view/lib/` | Generated `bob build` output (tracked; do not edit by hand) |

- Package name is `riff` (`private: true`, `package.json`). Peer dependencies: `react >=19.2.0`, `react-native >=0.83.0`.
- TypeScript: `strict` is on (`tsconfig.json`, `include: ["src"]`). `yarn typecheck` must stay green (it is green at HEAD).
- New native specs go in `src/specs/` only; copy the pattern of `RNCollectionViewContainerNativeComponent.ts`.
- Pod builds C++20 (`Riff.podspec`); portable tests build C++17 (`cpp/tests/CMakeLists.txt`). Keep code compiled by the
  test CMake C++17-compatible.
- After adding a `.cpp` file run `pod install` (CMake discovers files only then), then clean-build in Xcode.
- Formatter and lint configuration that exists today: `example/.prettierrc.js` (`singleQuote`, `trailingComma: 'all'`,
  `arrowParens: 'avoid'`) and `example/.eslintrc.js` (`@react-native`). The library has none; `yarn lint` is broken.
  No `.clang-format`, `.clang-tidy`, `.editorconfig`, CI or git hooks exist. See the [enforcement matrix](quality.md#enforcement-matrix).

## Git and handoff workflow

**Maintainer-decided direction (PD-13, 2026-11-25).** Workflow policy, not a `CS-*` rule; it replaces the session rituals
of the pre-Run-3 root `CLAUDE.md` (check out `main` and pull, merge and push, delete branches, write chronological handoff files).

- Work on the assigned branch. Do not create, switch, delete or pull branches unless the task says so. Never commit to `main`.
- Every Git mutation (stage, commit, stash, merge, push, rebase, reset, clean, branch delete) needs **task-specific
  authorisation**. A task may explicitly authorise staging or commits; otherwise do not perform them. Never automatically
  merge, push, reset, clean, rebase or delete branches.
- A non-trivial task states its context, scope and verification evidence, and gets a plan and maintainer sign-off before
  code is written. Keep changes small and atomic.
- Major stages produce a compact review packet. A packet may live outside the repository.
- Permanent knowledge goes where it is authoritative: architecture in the KB, decisions in ADRs, rules in `docs/engineering/`,
  requirements and task state in `docs/BACKLOG.md`. Do not create chronological handoff files; the deprecated
  `docs/ContextExchange/` workflow is not recreated.
- When a commit is authorised, subjects follow `type(scope): summary` (`fix(logs): …`, `test(v-list): …`).
- Metro must run on port **8082** (`example`: `yarn start`; the Xcode scheme sets `RCT_METRO_PORT=8082`). Port 8081 is used by
  other apps on the maintainer's machine. Reset the cache with `yarn start --reset-cache` if behaviour is unexpected.

## Architectural boundaries

The architectural boundaries are constraints #1–#9 in [`constraints.md`](../constraints.md). The rules below restate only the
file-level ones.

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-FILE-09 | Platform-independent algorithms stay under `cpp/` (and `cpp/layouts/`). Do not add UIKit includes there. Do not add React or Fabric includes to files built by `cpp/tests/CMakeLists.txt` for convenience (constraint #9). | MUST | PROPOSED CONSTRAINT (#9: FACT for the listed files, CONTRACT proposed for new code; awaits SDD-S4a) |
| CS-FILE-12 | No new generic dumping-ground files (`NativeUtils.mm`, `Helpers.h`). | MUST | PROPOSED |

## Constants, configuration and magic numbers

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-CONST-01 | A value lives in the narrowest scope matching its reuse and ownership: function → file → subsystem-owned module/header → deliberately designed library-wide contract. | MUST JUSTIFY | PROPOSED |
| CS-CONST-02 | No catch-all `Constants.ts` / `Constants.h` because a value is used twice. | MUST | PROPOSED |
| CS-CONST-03 | A value that encodes a shared semantic contract (for example a measurement tolerance consumed by more than one translation unit) has one definition. | MUST JUSTIFY | PROPOSED. The 0.5 pt gate appears as a local `kCellMVCThresholdPt` (`CollectionSubContainerShadowNode.cpp:631`) and as literal gates elsewhere (constraint #4, `KB-099`); whether they must be unified is not decided. |
| CS-CONST-04 | A consumer-configurable value is an explicit API/config parameter, not a hidden global. Separate constants from runtime configuration. | MUST | PROPOSED; viewport multipliers such as `renderMultiplier` are already config (EXISTING) |
| CS-CONST-05 | Names or contracts state units: points (`Pt`), pixels, milliseconds (`Ms`), bytes, frame counts, viewport multipliers. | MUST JUSTIFY | PROPOSED (the `Pt` suffix is EXISTING in C++) |
| CS-CONST-06 | Public defaults and backward-incompatible changes need maintainer approval. | MUST | PROPOSED (supported by constraint #1/#6 spirit) |
| CS-CONST-07 | TypeScript: use `as const` / `readonly` where appropriate; `const` is a binding, not deep immutability. | SHOULD | PROPOSED |
| CS-CONST-08 | C++: `constexpr` for compile-time values; keep private constants in the `.cpp` anonymous namespace; expose in a header only when several translation units depend on it. Portable-test code must stay C++17-valid (`inline constexpr` variables are C++17). | MUST JUSTIFY | EXISTING (`inline constexpr kIdentityTransform3D`, `static constexpr` members) |
| CS-CONST-09 | Objective-C++: typed constants (`static const CGFloat`, `static NSString *const`) over `#define`; define each externally visible constant once. | SHOULD | PROPOSED |

```ts
// Module-local: used only in this file.
const MAX_RETRY_COUNT = 3;

// Subsystem-shared: one owner, imported by sibling modules of that subsystem only.
// slotPoolDefaults.ts (hypothetical)
export const DEFAULT_MEASURE_AHEAD = 2;
```

```cpp
// LayoutCache.cpp  – private to one translation unit
namespace { constexpr double kStaleHeightEpsilonPt = 0.01; }   // illustrative

// LayoutContract.h – shared across translation units (only when genuinely shared)
namespace rncv { inline constexpr double kMeasurementTolerancePt = 0.5; }  // illustrative
```

## Function size, file size and modularity

These are **SHOULD REVIEW** triggers, never automatic failures, and never a reason to create abstractions or one-function
files. A long cohesive C++ layout routine can be better than five artificial helpers. Do not refactor legacy files for exceeding
a size (for scale: `CollectionView.tsx` has 3,710 lines, `LayoutCache.cpp` 1,366, `ListLayout.cpp` 1,177).

Triggers (ID CS-MOD-01, SHOULD REVIEW, PROPOSED): function over ~60 lines; file over ~500 lines; more than four
independent parameters; nesting regularly above three levels; unrelated work categories in one function; a change that
touches several unrelated modules; a helper with many callers depending on internal state; a simple algorithm that can
only be tested by mounting the full app.

Reviewers and agents weigh (CS-MOD-02, SHOULD): cohesive responsibility; clear inputs/outputs; explicit side effects;
algorithm separated from platform orchestration; dependency direction; repeated logic; ownership; testability without
excess mocking; whether extraction improves readability or only adds indirection.

## Dependencies and global state

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-DI-01 | **No new mutable process-global singleton or hidden service locator** without an explicitly approved architectural exception. "Global" includes mutable module-level state in TypeScript, mutable namespace-scope or function-local `static` objects in C++, and `static`/`+sharedInstance`-style mutable state in Objective-C. Constants and immutable lookup tables are not global state. Prefer per-instance ownership, explicit injection, factories or component-tree ownership. | MUST | PROPOSED; **maintainer direction PD-14 (2026-11-25)**, rule text pending approval |
| CS-DI-02 | Prefer explicit dependencies via constructors, factories or function arguments. A cohesive context object beats a dozen loose parameters. | SHOULD | PROPOSED |
| CS-DI-03 | React context providers are acceptable where component-tree ownership justifies them. No DI container/framework without demonstrated need. No interface per class solely for mocking. | MUST JUSTIFY | PROPOSED |
| CS-DI-04 | Pure static helpers and immutable shared data are acceptable. | n/a | PROPOSED |
| CS-DI-05 | A platform-level registry (an existing one, or a new one approved under CS-DI-01) documents ownership, thread safety and test isolation. | MUST | PROPOSED |
| CS-DI-06 | Data that belongs to one Riff list/runtime has per-instance ownership (the existing per-list `LayoutCache`). | MUST JUSTIFY | EXISTING / `KB-040` family |
| CS-DI-07 | Tests do not depend on state left by earlier tests. | MUST | PROPOSED |

**Existing behaviour, not a new violation:** `cpp/CollectionViewModule.cpp` keeps a mutex-guarded process-wide map of
`LayoutCache` by `cacheId` (`registryMutex()`, `:39-95`, exposed by `LayoutCacheRegistry.h`) and a scroll-handler
registry. Native views read caches through it. Changing it is a design change (constraint #5, `KB-040`, `KB-041`). **CS-DI-01 does not authorise removing or refactoring these registries** (maintainer direction PD-14); they remain documented existing behaviour.

```ts
// Good: dependency is passed in; each list owns its instance.
class WindowPlanner {
  constructor(private readonly cache: LayoutCacheReader) {}
}
// Bad: hidden mutable global that all lists share and tests inherit.
export const sharedCache = new Map<string, Layout>();            // new code: rejected by CS-DI-01
```

```cpp
// Good: ownership is visible at the call site.
explicit LayoutCoordinator(std::shared_ptr<LayoutCache> cache) : _cache(std::move(cache)) {}
// Bad: hidden global.
static std::shared_ptr<LayoutCache> gCache;                       // new code: rejected by CS-DI-01
```

## Threading and synchronisation

Prospective invariants (all PROPOSED; the shared-cache facts they build on are SOURCE FACT #5):

| ID | Rule | Level |
|---|---|---|
| CS-THR-01 | Document the required execution context of thread-affine operations. | MUST |
| CS-THR-02 | Protect shared mutable state with an explicit synchronisation strategy. | MUST |
| CS-THR-03 | A sequence of individually synchronised operations is **not** an atomic transaction. An operation whose invariant needs atomicity uses an explicitly defined mechanism that covers the whole transaction: a mutex-protected transaction or batch API (as `setAttributesBatch` does), a correctly designed atomic operation, a serial executor or queue with real confinement, or another mechanism where technically justified. A mutex is one option, not the requirement, and holding one across a large multi-step operation is not automatically safe. State the invariant and weigh lock scope and ordering (CS-THR-04), reentrancy, callbacks under the lock (CS-THR-05), object lifetime, and the correctness of the entire transaction. | MUST |
| CS-THR-04 | Define lock ownership and lock order when more than one lock exists. | MUST |
| CS-THR-05 | Do not invoke arbitrary callbacks while holding a lock. | MUST |
| CS-THR-06 | Do not block the main thread waiting for JS or native work. | MUST JUSTIFY |
| CS-THR-07 | Teardown cannot race with callbacks that outlive the owner (weak capture, unregister in `dealloc`/unmount). | MUST |
| CS-THR-08 | Treat reentrancy as a design input for event delivery and native state updates. | SHOULD |
| CS-THR-09 | No new thread hop merely for architectural purity. A thread-affinity assertion neither dispatches work nor suppresses a violation: a failed assertion stays visible in testing (proposed Riff-owned assertion: [`ios-objcxx.md`](ios-objcxx.md#main-thread-assertion-preferred-design-not-implemented), PD-10). | MUST |
| CS-THR-10 | Do not prescribe a global dispatch architecture without understanding the existing implementation. | MUST |

```cpp
// Scoped guard; callback invoked after the lock is released.
void LayoutCache::notifyIfChanged() {                          // illustrative
  std::function<void(uint64_t)> cb;
  uint64_t version;
  {
    std::lock_guard<std::mutex> lock(_mutex);                  // existing member: mutable std::mutex _mutex
    cb = _onVersionChange;
    version = _version;
  }                                                            // lock released here
  if (cb) cb(version);                                         // CS-THR-05
}
```
