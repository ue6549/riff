# TypeScript and React standards

> **PROPOSED, PENDING MAINTAINER REVIEW.** Part of the [engineering standards](../conventions.md); read the index first for authority, policy states and the loading contract. A rule's basis says where it comes from (SOURCE FACT, APPROVED DECISION, PROPOSED CONSTRAINT, EXISTING, PROPOSED, UNVERIFIED; definitions in index §3); none of them makes a `CS-*` rule approved. Observations were made at source `7d2acbe`.

Load for TypeScript, TSX, React component, hook, state, effect and TS class changes, together with [`core.md`](core.md). Contents: import style, file naming, naming, access and encapsulation, ordering, React and hooks.

## Import style

**Library code in `src/` uses relative imports** (34 `../` and 9 `./` import sources, zero `@riff/*`, at `7d2acbe`). **Example code** imports the library through `@riff/*` (`example/tsconfig.json` `paths`, `example/metro.config.js` `resolveRequest`). Do not add wrapper components. Decision PD-02 is open. *(The pre-Run-3 root `CLAUDE.md` said to use `@riff/*` for all `src/` imports; that was incorrect for library code and is retired.)*

## File naming (TypeScript)

Applies to **new** files. Do not rename existing files to satisfy these rules.

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-FILE-01 | React component file: `PascalCase.tsx` (`ProductCard.tsx`). | MUST JUSTIFY | EXISTING (`CollectionView.tsx`, `CollectionSubContainer.tsx`) |
| CS-FILE-02 | File exporting a class implementation: `PascalCase.ts` (`SlotManager.ts`). | MUST JUSTIFY | EXISTING (`SlotManager.ts`, `CollectionSnapshot.ts`, `LayoutCache.ts`) |
| CS-FILE-03 | Custom hook: `useCamelCase.ts` (`.tsx` only if it contains JSX). | MUST JUSTIFY | PROPOSED (no custom hook file exists in `src/`) |
| CS-FILE-04 | General utility: descriptive `camelCase.ts` (`computeCacheKey.ts`). Layout-family modules keep lowercase names (`list.ts`, `grid.ts`). | MUST JUSTIFY | layout names EXISTING; utility rule PROPOSED |
| CS-FILE-05 | File name reflects the primary responsibility. Avoid `utils2.ts`, `helpers.ts`, `misc.ts`, `common.ts` when a narrower name exists. | SHOULD | PROPOSED |
| CS-FILE-06 | Test file: `Name.test.ts` / `Name.test.tsx`, co-located with its subject; `.spec` only where a suite convention requires it. Test helpers and fixtures live in a clearly named file or folder (`testing/`, `fixtures/`) and are never re-exported from production entry points. | MUST JUSTIFY | `.test` suffix EXISTING; co-location PROPOSED |

**Legacy exceptions (not remediated):** `CollectionView.tsx` exports `Riff` (file name ≠ primary export; CS-FILE-05). `example/components/__tests__/SlotManager.test.ts` and `example/__tests__/App.test.tsx` use Jest `__tests__/` folders (CS-FILE-06).

## Naming

| ID | Construct | Rule | Level | Basis | Example / anti-example |
|---|---|---|---|---|---|
| CS-NAME-TS-01 | variables, params, functions, methods | `camelCase` | MUST | EXISTING | `computeVisibleRange` / `ComputeVisibleRange` |
| CS-NAME-TS-02 | components, classes, interfaces, types, enums | `PascalCase` | MUST | EXISTING (`SlotManager`, `RiffLayout`) | `RiffHandle` |
| CS-NAME-TS-03 | hooks | `useSomething`; must call a React hook inside | MUST | PROPOSED (React rule; no custom hook exists yet) | `useScrollPosition` / `scrollPosition()` returning state |
| CS-NAME-TS-04 | booleans | predicate prefix `is/has/can/should/did` | SHOULD | PROPOSED | `isMeasureOnly`, `hasPendingCorrection` / `measureOnly2` |
| CS-NAME-TS-05 | true module-level constants | `UPPER_SNAKE_CASE` | MUST JUSTIFY | EXISTING (`TWO_PI`, `DEG_TO_RAD`, `RNCV_DEBUG_LOGS`) | `DEFAULT_RENDER_MULTIPLIER = 2` |
| CS-NAME-TS-06 | refs | `somethingRef` | SHOULD | EXISTING (`viewportWidthRef`, `diagRef`, `scrollHandledCVRef`) | `listRef` / `list` |
| CS-NAME-TS-07 | asynchronous operations | name conveys async when not obvious from the signature; a Promise-returning function must not read like a sync getter | SHOULD | PROPOSED | `loadNextPage()` returning `Promise` / `nextPage()` |
| CS-NAME-TS-08 | generics | meaningful names for complex generics (`TItem`, `TSection`); `T`, `K`, `V` for simple conventional ones | SHOULD | EXISTING (`SlotManager<T>`) | |
| CS-NAME-TS-09 | interfaces | no `I` prefix | MUST JUSTIFY | EXISTING (none use it) | `RiffLayout` / `IRiffLayout` |
| CS-NAME-TS-10 | privacy | no leading `_` merely to simulate `private` | MUST JUSTIFY | PROPOSED; **LEGACY EXCEPTION**: `SlotManager.ts` uses `private _prevFirst`, `_poolKey()` next to `private activeSlots` (`:69`, `:96-116`, `:410`) | `private releaseSlot()` / `private _releaseSlot()` |
| CS-NAME-TS-11 | vague suffixes | avoid `Impl`, `Manager`, `Helper`, `Handler`, `Util` when a precise name exists | SHOULD | PROPOSED; `SlotManager` is a legacy name (it does own slots) | `SlotPool` (hypothetical) |
| CS-NAME-TS-12 | meaning over type; units in names | `cachedHeightPt`, `layoutRevision`, `elapsedMs`, `shouldPreserveSlot` rather than `h2`, `v`, `time`, `checkSlot`. Short `i` is fine in an obvious bounded loop. | SHOULD | PROPOSED; units rule also in [constants](core.md#constants-configuration-and-magic-numbers) | |
| CS-NAME-TS-13 | public size APIs | carry the `estimated` prefix (`estimatedItemHeight`, `estimatedHeightForItem`, `estimatedSizeForItem`). Never name a consumer-supplied size as final. | MUST | PROPOSED CONSTRAINT (#1 CONTRACT; the naming itself is mostly SOURCE FACT; awaits SDD-S4a). Known exceptions: `headerHeight`, `heightForHeader` (`CF-028`); residual rename is B1.3-rename | |

## Access modifiers and encapsulation

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-ACC-TS-01 | Explicit `public` is optional on new class members (TypeScript members are public by default). Express non-public visibility deliberately: a member not meant for outside use carries `private`, or `protected` as a subclass contract (CS-ACC-TS-02); leaving an internal member unmarked needs a reason. | MUST JUSTIFY | PROPOSED, **text revised after independent review (r2 corrections); awaiting maintainer text approval**; `SlotManager` marks members `private` (EXISTING), public methods are unmarked (LEGACY) |
| CS-ACC-TS-02 | `private` by default; `protected` only as an intentional subclass contract. | MUST JUSTIFY | PROPOSED |
| CS-ACC-TS-03 | Public mutable fields need justification; prefer methods or `readonly` accessors. Use `readonly` for references never reassigned. | MUST JUSTIFY | PROPOSED |
| CS-ACC-TS-04 | Do not expose internal mutable `Map`/array/cache through a public API without an explicit contract. | MUST | PROPOSED |
| CS-ACC-TS-05 | Prefer module-private functions and types over exporting everything. Do not export a symbol solely for testing; test through a boundary or extract a testable module. | MUST JUSTIFY | PROPOSED |
| CS-ACC-TS-06 | Do not mandate TS `private` ↔ `#private` conversion. | n/a | Compatibility decision PD-09 |

TS `private` is compile-time only: the member exists at runtime and is reachable from JS and via `as any`. A `#field`
is enforced by the runtime, is not visible to reflection, needs a target or transform that supports it
(`tsconfig` targets ES2018; how Metro/Babel and Hermes handle it for consumers has not been checked), and cannot be reached by tests. Neither is wrong; a project-wide
switch changes emitted code and is out of scope until decided.

```ts
class SlotCoordinator {                                   // illustrative; not an existing class
  private readonly slots = new Map<string, Slot>();
  private currentRevision = 0;

  constructor(private readonly poolLimit: number) {}

  public getSlot(key: string): Slot | undefined { return this.slots.get(key); }
  public advanceRevision(): void { this.currentRevision += 1; }

  private releaseSlot(key: string): void { this.slots.delete(key); }
}
```

## Declaration and method ordering

No universal template; per language. Do not reorder legacy files and do not make a bulk-move commit.

**CS-ORD-TS-01 · TypeScript module (SHOULD, PROPOSED):** imports (external, internal, type-only) → exported and file-private types →
module constants → main exported API (component or class) → related private hooks/functions → file-local pure
helpers. Helpers that must precede use for initialisation order go earlier; do not create a temporal-dead-zone bug to
satisfy order. One primary responsibility per file; a few tightly related functions are fine.

**CS-ORD-TS-02 · TypeScript class (SHOULD, PROPOSED):** static constants/fields → instance fields → constructor → public methods → protected →
private. Within a group order by responsibility and call flow, not alphabetically. `SlotManager.ts` already groups
private fields first and follows a similar shape (EXISTING, loosely).

**CS-ORD-REACT-01 · React function component (SHOULD, PROPOSED):** props and local identity → hooks/state/refs → derived values → event handlers
and callbacks → effects/subscriptions → JSX. Visual order never overrides the Rules of Hooks (ID CS-ACC-REACT-01, MUST,
React rule): no hooks in conditions, loops or nested functions.

## React Native, React and hooks

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-RN-01 | Components compose and present, and own only appropriate UI lifecycle/state. Hooks hold reusable stateful behaviour, subscriptions or effect orchestration. Pure transformations are plain functions. A new hook states in its doc comment what makes it a hook (uses state, ref, effect or context). | MUST JUSTIFY | PROPOSED |
| CS-RN-02 | No custom hook merely to move three lines of synchronous calculation. | SHOULD | PROPOSED |
| CS-RN-03 | No redundant state for a value derivable from props/state. | MUST JUSTIFY | PROPOSED |
| CS-RN-04 | Effects synchronise with external systems; they do not compute render values. An effect that registers a resource defines its teardown. | MUST | PROPOSED (React guidance) |
| CS-RN-05 | Async work guards against cancellation, obsolete requests and stale ownership. | MUST | PROPOSED |
| CS-RN-06 | Render must be pure: no side effects (subscriptions, I/O, writes to external state or refs that other code reads, pool or cache mutation) during render, including inside a `useMemo` factory or a `useState` initialiser. A `useCallback` body runs when invoked, not in render, and may have effects. | MUST | PROPOSED (React guidance). **LEGACY EXCEPTION / specific investigation, do not redesign now**: `prepare()` runs inside a render-phase `useMemo` at `CollectionView.tsx:1730-1768` (`KB-005`), so it can run in renders React discards. Do not add more such patterns and do not refactor this without its own spec. |
| CS-RN-07 | Memoise to protect a measured bottleneck or a meaningful identity contract, not indiscriminately. | SHOULD | PROPOSED |
| CS-RN-08 | Use stable data keys where logical identity matters. `keyExtractor` should return a stable unique ID (without it Riff falls back to the index). | SHOULD | PROPOSED; not a `constraints.md` row (#2 FACT: slots rebind by `dataKey`); the index fallback is not re-verified |
| CS-RN-09 | Do not assume recycling resets consumer-local state. Preserve the approved option-A contract: Riff owns the outer cell and does not reset consumer state when a slot is rebound; consumers reset item-specific state themselves. | MUST | APPROVED DECISION (#2 (a), (b), (d), (e); option A, decided 2026-11-23) |
| CS-RN-10 | Do not use `useEffect` to repair state that must be correct on first paint (a previous item's value shows for a frame). | MUST | PROPOSED CONSTRAINT (#2 guidance section, internal until B3.6; the first-paint hazard is React semantics) |
| CS-RN-11 | Obey the Rules of Hooks. Do not mutate props or values that must stay immutable during render. | MUST | PROPOSED (React rule) |

```tsx
// Component: composition and presentation; hook: reusable stateful behaviour; pure fn: calculation.
function computeVisibleRange(offsetPt: number, viewportPt: number): VisibleRange { /* pure */ }

/** Hook because it owns a subscription and state. */
function useScrollPosition(ref: React.RefObject<RiffHandle<unknown>>): number {
  const [offsetPt, setOffsetPt] = useState(0);
  useEffect(() => {                                   // external system: subscribe, with teardown
    const sub = subscribeToScroll(ref, setOffsetPt);  // hypothetical API
    return () => sub.remove();
  }, [ref]);
  return offsetPt;
}

function ProductRow({ item }: { item: Item }) {
  // 1. props / identity   2. hooks, state, refs   3. derived values
  const [expanded, setExpanded] = useState(false);
  const [shownId, setShownId] = useState(item.id);
  if (shownId !== item.id) { setShownId(item.id); setExpanded(false); }  // React's documented "adjust state on prop change" pattern: setState of this component during its own render, not an external side effect
  const label = item.title.toUpperCase();
  // 4. handlers   5. effects   6. JSX
  const onPress = useCallback(() => setExpanded(e => !e), []);
  return <Pressable onPress={onPress}><Text>{label}</Text></Pressable>;
}
```
