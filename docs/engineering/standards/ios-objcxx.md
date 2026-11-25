# Objective-C++, UIKit and Fabric standards

> **PROPOSED, PENDING MAINTAINER REVIEW.** Part of the [engineering standards](../conventions.md); read the index first for authority, policy states and the loading contract. A rule's basis says where it comes from (SOURCE FACT, APPROVED DECISION, PROPOSED CONSTRAINT, EXISTING, PROPOSED, UNVERIFIED; definitions in index §3); none of them makes a `CS-*` rule approved. Observations were made at source `7d2acbe`.

Load for changes under `ios/` (Fabric component views, the TurboModule) and for any native boundary that touches UIKit, together with [`core.md`](core.md). Contents: file naming, naming, access, ordering, UIKit, Fabric and lifecycle.

## File naming (Objective-C++)

Applies to **new** files. Do not rename existing files to satisfy these rules.

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-FILE-11 | Objective-C++: file name matches the primary class (`RNCollectionViewContainerView.mm`). `.h` exposes only what callers need; `.mm` holds the implementation; `.m` only when no C++ is involved. | MUST JUSTIFY | EXISTING (all 8 `.mm`; no `.m` exists) |
| CS-FILE-13 | New globally visible Objective-C class names carry a collision-resistant project prefix (see [Objective-C naming](ios-objcxx.md#naming)). | MUST | PROPOSED |

**Legacy exception (not remediated):** `ios/CollectionViewModule.mm` declares class `RiffModule`.

## Naming

| ID | Construct | Rule | Level | Basis |
|---|---|---|---|---|
| CS-NAME-OBJC-01 | classes | `PascalCase`. **New internal classes prefer the `RNCV` prefix.** Exceptions: names required by React Native codegen or framework registration; existing names governed by compatibility contracts; explicitly approved public or integration-facing naming. Do not rename existing classes. | MUST JUSTIFY | PROPOSED; **maintainer direction PD-07 (2026-11-25)**, rule text pending approval. Existing names are **mixed**: `RN*` (`RNCollectionViewContainerView`, `RNMeasuredCellView`; bound by codegen `componentProvider`), `RNCV*` (`RNCVContentView`, `RNCVScrollObserver`), `RiffModule`, and unprefixed `HGestMainThreadDetector`, `HGestWorkAggregator` (`RNOrthogonalSectionView.mm:30`): LEGACY, not remediated. |
| CS-NAME-OBJC-02 | public properties | `camelCase`, no underscore | MUST | EXISTING (`shadowNodePositioned`, `cacheKey`) |
| CS-NAME-OBJC-03 | private ivars | `_camelCase` | MUST | EXISTING (`_scrollView`, `_hasReceivedFirstState` in `RNCollectionViewContainerView.mm:62-96`) |
| CS-NAME-OBJC-04 | locals | `camelCase` | MUST | EXISTING |
| CS-NAME-OBJC-05 | methods | Cocoa selector naming; read as action or query. Boolean getters follow Cocoa (`isApplyingLayout`). | MUST | PROPOSED (matches Cocoa guidelines) |
| CS-NAME-OBJC-06 | constants | typed, with project prefix (`kRNCVMinimumHeightPt`) | MUST JUSTIFY | EXISTING (`kRNCVEnableSignposts`, `CollectionViewModule.mm:30`) |
| CS-NAME-OBJC-07 | new private method names | **no** leading underscore merely to imitate ivar naming. Apple reserves `_`-prefixed method names for framework-private use, and a collision with a UIKit superclass method is silent. | MUST | PROPOSED; maintainer direction PD-07. **LEGACY EXCEPTION**: `_scrollToX:y:animated:`, `_clearProgrammaticScrollFlag` and others (2 in `RNCollectionViewContainerView.mm`, 5 in `RNCollectionSubContainerView.mm`), and the file-static `_hScrollKey`. Do not rename automatically. |
| CS-NAME-OBJC-08 | preprocessor macros | avoid for values; a typed constant is safer | SHOULD | PROPOSED. Logging gate macros are the existing mechanism ([logging](diagnostics.md#logging-and-diagnostics)). |

## Access and encapsulation

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-ACC-OBJC-01 | Public declarations in `.h` only when callers need them. | MUST | EXISTING (headers hold small property sets) |
| CS-ACC-OBJC-02 | Private state lives in the `.mm`: ivars in the `@implementation { … }` block or a class-extension ivar block. Both are `@private` by default (a subclass access is rejected by Xcode's clang: "instance variable is private"; compile-checked 2026-11-25), so no marker is needed. Add `@private` only for ivars declared in an `@interface` ivar block, which default to `@protected`. | MUST | EXISTING (all private ivars are in the implementation block; no `@private` appears) |
| CS-ACC-OBJC-03 | Use a private property when Objective-C property semantics are needed; do not wrap every ivar in a property. Never declare the same backing storage twice, and do not declare an ivar named like a property's synthesised ivar (`foo` synthesises `_foo`). | SHOULD | PROPOSED |
| CS-ACC-OBJC-04 | Use `readonly` in the public header where external mutation must be prohibited; redeclare `readwrite` in the class extension if the implementation mutates it. | MUST JUSTIFY | EXISTING (`contentView` is `readonly` in `RNCollectionSubContainerView.h:31`) |
| CS-ACC-OBJC-05 | Do not assume class-extension methods are runtime-private; unlike C++ `private`, selectors remain dispatchable by name. | n/a (guidance) | PROPOSED |

For new public APIs a documented compatibility contract is required ([API compatibility](quality.md#api-compatibility-and-generated-code)).

## Declaration and method ordering

Do not reorder legacy files and do not make a bulk-move commit.

**CS-ORD-OBJC-01 · Objective-C++ header and implementation (SHOULD, PROPOSED):** imports and forward declarations → public protocols/types → `@interface` →
public properties → class methods → initialisers → public instance methods. **`.mm`:** imports → file-local constants
and logging gate macros → class extension (private properties, declarations) → `@implementation` (with the ivar block) →
methods grouped by `#pragma mark`. Existing `.mm` files contain **no** `#pragma mark` (0 in all 8); this convention is
new and applies to new or substantially rewritten files only. Each mark names a genuine responsibility (not one method
per mark):

```objc
#pragma mark - Initialization and Lifecycle
#pragma mark - Public API
#pragma mark - Overrides and Delegates
#pragma mark - Private - Layout and Rendering
#pragma mark - Private - Scroll Coordination
#pragma mark - Private - Diagnostics
```

```objc
// RNCVScrollCoordinator.h  (illustrative; not an existing class)
@interface RNCVScrollCoordinator : NSObject
@property (nonatomic, readonly) UIScrollView *scrollView;
- (instancetype)initWithScrollView:(UIScrollView *)scrollView NS_DESIGNATED_INITIALIZER;
- (void)applyPendingLayout;
@end

// RNCVScrollCoordinator.mm
static const CGFloat kRNCVMinimumHeightPt = 0.5;
@interface RNCVScrollCoordinator ()
@property (nonatomic, readwrite) UIScrollView *scrollView;     // redeclared readwrite privately
@end
@implementation RNCVScrollCoordinator {
  BOOL _isApplyingLayout;                                       // private by default in this block
}
#pragma mark - Initialization and Lifecycle
#pragma mark - Public API
- (void)applyPendingLayout { /* … */ }
#pragma mark - Private - Layout and Rendering
- (void)flushLayoutIfNeeded { /* no leading underscore */ }
@end
```

## UIKit, Fabric and lifecycle

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-IOS-01 | UIKit view mutation occurs on the main thread. A native boundary that touches UIKit documents that requirement (CS-THR-01) and establishes **main-thread affinity** through one shared Riff-owned assertion rather than per-file platform-specific code. The mechanism is a **preferred design pending implementation approval** (`RNCVAssertMainThread()`, see [Main-thread assertion](#main-thread-assertion-preferred-design-not-implemented)). The assertion is a diagnostic, not a substitute for correct scheduling. | MUST | PROPOSED; maintainer direction PD-10 (design only). The assertion part binds only once the approved mechanism exists; the documentation part applies now. **No assertion exists in `ios/` today** (grep for `RCTAssertMainQueue`, `NSAssert`, `isMainThread`: none). Runtime thread evidence is B4.7 / V-08. |
| CS-IOS-02 | Do not silently `dispatch_async` to the main queue without considering ordering, cancellation and object lifetime. | MUST | PROPOSED. Existing sites: `CollectionViewModule.mm:51-64`, `RNCollectionViewContainerView.mm:262` (not audited here). |
| CS-IOS-03 | Choose block capture semantics deliberately. Where a block can outlive its owner, be stored, or form a retain cycle, capture `weak` and re-check `strong`. A short-lived block that must keep its target alive may capture strongly, with a comment saying so. Never capture dangling C++ references or unretained objects. | MUST | EXISTING pattern (`__weak RiffModule *weakSelf`, `CollectionViewModule.mm:48`) |
| CS-IOS-04 | Every observer/subscription has a teardown owner. Do not retain native views beyond their component lifecycle. | MUST | PROPOSED |
| CS-IOS-05 | Respect Fabric state propagation and the view/ShadowNode split. Component code must not bypass the layout engine's ownership of positions (constraint #4: positions come from the C++ engine and are applied by tag). | MUST | SOURCE FACT (#4; vertical list traced, other families unverified) |
| CS-IOS-06 | Do not assume ShadowNodes run on the main thread (`layout()` runs on the JS thread for React commits and on the main thread for `constraintLayout` commits; constraint #5). | MUST | SOURCE FACT (#5) |
| CS-IOS-07 | Do not block the JS or UI thread on heavy computation or mutex contention. A synchronous hop to the main queue from the JS thread needs justification. | MUST JUSTIFY | PROPOSED. Existing site to validate, not a finding: `dispatch_sync(dispatch_get_main_queue(), …)` in the main-thread-CPU callback, `CollectionViewModule.mm:80`. |
| CS-IOS-08 | Document any deliberate deviation from Fabric positioning or native layout conventions. | MUST | PROPOSED |

### Main-thread assertion: preferred design, not implemented

**Status: preferred design pending implementation approval (PD-10).** No `RNCVAssertMainThread()` exists. Nothing in `ios/` asserts thread
affinity today. This section does not change any existing code and does not mandate a React Native macro. B4.7 / V-08 validate the
mechanism, thread semantics, diagnostic behaviour and the boundaries where it applies.

Proposed contract for `RNCVAssertMainThread()`:

- Lives in the iOS platform/integration layer (`ios/`; file name and macro-versus-inline-function form are open).
- No React Native assertion macro (`RCTAssertMainQueue()`, `RCTAssertMainThread()`) appears in its public contract.
- Established with an Apple/Foundation primitive for main-thread affinity (`NSThread.isMainThread` / `+[NSThread isMainThread]`, or an equivalent platform facility; the choice is validated under B4.7).
- It checks **thread affinity**, not **dispatch-queue identity**. The main queue always runs on the main thread, but code can run on the main thread outside the main queue. Where queue identity is the actual requirement (for example before a `dispatch_sync` to the main queue, which deadlocks if already on it), use a **separate explicit check** with its own name; do not widen the thread assertion.
- It does not dispatch work and does not hide or suppress a violation.
- It is never used from portable C++ layout algorithms (`cpp/`, constraint #9). Thread-affine C++ entry points document their required context (CS-THR-01); the Objective-C++ caller asserts.
- Debug and release behaviour are documented where it is defined. A debug build fails loudly. Whether a release build compiles it out or emits a non-fatal diagnostic is an open decision; either way it must not change scheduling.
- A UIKit boundary invokes it in one line, with no repeated platform-specific code at each site.

```objc
// Illustrative. RNCVAssertMainThread() is a proposed API and does not exist yet.
- (void)applyPreparedLayout {
    RNCVAssertMainThread();

    // UIKit mutations
}
```

Code paths needing validation rather than a thread-safety claim: `invokeScrollHandler` reaching `setContentOffset:animated:`,
other JSI call sites that touch UIKit, and the metric callbacks (backlog **B4.7**; **V-08**). Do not describe them as safe.

```objc
// Illustrative: a safe hop to the main queue (not a thread assertion).
- (void)reloadOnMainQueue                      // safe hop: weak/strong, no state captured by reference
{
  __weak __typeof(self) weakSelf = self;
  dispatch_async(dispatch_get_main_queue(), ^{
    __strong __typeof(weakSelf) strongSelf = weakSelf;
    if (strongSelf == nil) { return; }         // owner torn down before the block ran
    [strongSelf applyPendingLayout];
  });
}
```
