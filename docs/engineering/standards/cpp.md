# C++ standards

> **PROPOSED, PENDING MAINTAINER REVIEW.** Part of the [engineering standards](../conventions.md); read the index first for authority, policy states and the loading contract. A rule's basis says where it comes from (SOURCE FACT, APPROVED DECISION, PROPOSED CONSTRAINT, EXISTING, PROPOSED, UNVERIFIED; definitions in index §3); none of them makes a `CS-*` rule approved. Observations were made at source `7d2acbe`.

Load for changes under `cpp/` (layout engines, `LayoutCache`, ShadowNodes, JSI module), together with [`core.md`](core.md). Threading, locking and callback rules are in [`core.md`](core.md#threading-and-synchronisation); constants in [`core.md`](core.md#constants-configuration-and-magic-numbers). Contents: file naming, naming, access, ordering, ownership.

## File naming (C++)

Applies to **new** files. Do not rename existing files to satisfy these rules.

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-FILE-07 | C++: `PascalCase` for classes and significant types; header and implementation share a basename (`LayoutCache.h` / `LayoutCache.cpp`); header-only types are allowed. | MUST JUSTIFY | EXISTING |
| CS-FILE-08 | C++ tests: `ClassOrSubsystemTest.cpp` in `cpp/tests/`. | MUST JUSTIFY | EXISTING (`GridLayoutTest.cpp`, `ListLayoutTest.cpp`, `ListLayoutIntegrationTest.cpp`, `MVCCorrectionTest.cpp`) |
| CS-FILE-10 | New C++ headers use `#pragma once`. | MUST JUSTIFY | EXISTING (21 of 21 headers in `cpp/` and `cpp/layouts/`) |

## Naming

| ID | Construct | Rule | Level | Basis |
|---|---|---|---|---|
| CS-NAME-CPP-01 | types / classes | `PascalCase` | MUST | EXISTING (`LayoutCache`, `SpatialIndex`) |
| CS-NAME-CPP-02 | methods, functions, locals, params | `camelCase` | MUST | EXISTING (`setAttributes`, `clearStash`) |
| CS-NAME-CPP-03 | private members | `_camelCase`; no trailing-underscore variant. A leading underscore followed by a lowercase letter is legal for class members; do not use `_Upper`, double underscores, or a leading underscore at global scope (reserved to the implementation). | MUST | EXISTING (`_map`, `_mutex`, `_version` in `LayoutCache.h:401-431`) |
| CS-NAME-CPP-04 | constants | `kPascalCase` | MUST JUSTIFY | EXISTING (`kRingSize`, `kModuleName`, `kIdentityTransform3D`, `kCellMVCThresholdPt`); unit suffix `Pt` is already used |
| CS-NAME-CPP-05 | namespace | lowercase; `rncv` for Riff code | MUST | EXISTING (`namespace rncv`; Fabric-integration headers also use `facebook::react`, e.g. `LayoutCacheRegistry.h`) |
| CS-NAME-CPP-06 | enum types / values | `enum class`, `PascalCase` type and values | MUST JUSTIFY | EXISTING (`SizingState { Placeholder, Measured, Dirty }`) |
| CS-NAME-CPP-07 | boolean methods | predicate names (`hasPendingCorrection()`, `shouldSkipCorrection()`) | SHOULD | PROPOSED |
| CS-NAME-CPP-08 | file-local helpers | anonymous namespace preferred over `static` | SHOULD | PROPOSED; **LEGACY EXCEPTION**: `static` functions in `LayoutCache.cpp:989`, `CollectionViewModule.cpp:39` |

```cpp
namespace rncv {
constexpr double kMeasurementTolerancePt = 0.5;          // illustrative, not an existing symbol
class LayoutCoordinator {                                 // illustrative type, not part of Riff
 public:
  bool hasPendingCorrection() const;
 private:
  void applyMeasurements();
  std::shared_ptr<LayoutCache> _cache;
  bool _hasPendingCorrection{false};
};
}  // namespace rncv
```

## Access, const-correctness and encapsulation

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-ACC-CPP-01 | Explicit `public`/`protected`/`private` sections. Minimal public API. | MUST | EXISTING (`LayoutCache`: `public:` `:125`, `private:` `:401`) |
| CS-ACC-CPP-02 | Data members private unless the type is a deliberate plain aggregate; use `struct` for such data carriers. | MUST | PROPOSED (matches `LayoutAttributes`-style carriers, unaudited) |
| CS-ACC-CPP-03 | `protected` only for documented extension points. | MUST JUSTIFY | PROPOSED |
| CS-ACC-CPP-04 | Methods that do not modify observable state are `const` (`mutable` only for caches and locks). | MUST | EXISTING (`mutable std::mutex _mutex`, `mutable _sorted`) |
| CS-ACC-CPP-05 | Prefer read-only accessors to returning mutable internal references. | MUST JUSTIFY | PROPOSED |
| CS-ACC-CPP-06 | `[[nodiscard]]` selectively where ignoring the result is likely a correctness error. | SHOULD | PROPOSED (needs C++17; fine in both builds) |
| CS-ACC-CPP-07 | Do not expose concrete implementation dependencies in public headers when a forward declaration suffices. | SHOULD | EXISTING pattern (`LayoutCacheRegistry.h` forward-declares `LayoutCache`) |

## Declaration and method ordering

Do not reorder legacy files and do not make a bulk-move commit.

**CS-ORD-CPP-01 · C++ header and source (SHOULD, PROPOSED; EXISTING loosely):** `#pragma once` → includes and forward declarations → namespace →
public types/constants → class (`public`: types, constructors/destructor, public methods; `protected`: documented
hooks; `private`: helpers, then data members) → namespace close. **`.cpp`:** matching header first → standard library
→ other project/third-party → anonymous-namespace constants and helpers → constructors/destructor → public methods →
protected/private grouped by responsibility. Keep header and implementation method order the same where practical. Use plain
`// ── Section ──` comments (as `LayoutCache.h` does); no `#pragma mark` in portable C++. Split a large anonymous helper
block into its own cohesive module.

## Design and ownership

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-CPP-01 | RAII for resource lifetime. | MUST | PROPOSED |
| CS-CPP-02 | `std::unique_ptr` for exclusive heap ownership; `std::shared_ptr` only when shared lifetime is real, never to paper over uncertain lifetime. | MUST JUSTIFY | PROPOSED. EXISTING shared ownership: `LayoutCache` is held by `shared_ptr` in the registry and views (genuinely shared across threads). |
| CS-CPP-03 | Raw pointers/references only for non-owning relationships with clearly bounded lifetimes. Never return references to temporaries or invalidated storage. | MUST | PROPOSED |
| CS-CPP-04 | Const correctness; avoid copying large layout structures; use move semantics deliberately; avoid hidden allocation in known hot paths. | SHOULD | PROPOSED |
| CS-CPP-05 | Document invariants for caches, slot state, revision counters and ownership transitions. | MUST | PROPOSED |
| CS-CPP-06 | A function that modifies shared state states its synchronisation and lifetime requirements. Do not expose mutable internals across threads. | MUST | SOURCE FACT (#5: the cache is shared across threads; the obligation is derived) |
| CS-CPP-07 | Prefer deterministic, platform-independent algorithms. Code built by `cpp/tests/CMakeLists.txt` stays valid **C++17** (`CMAKE_CXX_STANDARD 17`); the pod builds C++20. C++20-only features (concepts, `std::span`, `std::format`, `<=>`, `consteval`, designated initialisers, `std::jthread`) stay out of such code. Illustrative examples in these standards are C++17-valid. | MUST | SOURCE FACT (the test build is C++17); for new code a PROPOSED CONSTRAINT (#9, awaits SDD-S4a) |
| CS-CPP-08 | Avoid macros where functions/types work. | SHOULD | PROPOSED |
