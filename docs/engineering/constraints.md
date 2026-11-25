# Riff engineering constraints

**Status: proposed (Stage 1), pending maintainer approval.** Each constraint is labelled:

- **FACT**: established at `7d2acbe` by source or tests (KB ID cited). Changing it is a design change; say so in the spec.
- **CONTRACT**: intended behaviour a change must preserve. Documented intent, not proof that the code complies.
- **CONVENTION**: a documented working rule.
- **OPEN**: an unverified assumption. Never treat it as a rule; check it.
- **RISK**: a hazard the source makes possible but nobody has observed at runtime. Design against it; do not cite it as observed behaviour.

KB IDs resolve through [`../architecture/INDEX.md`](../architecture/INDEX.md). Re-check any FACT whose cited files changed
after `7d2acbe`.

| # | Constraint | Label | Evidence |
|---|---|---|---|
| 1 | **Consumer sizes are estimates; Yoga measures the real size.** Every public size API carries the `estimated` prefix (`estimatedItemHeight`, `estimatedHeightForItem`, `estimatedSizeForItem`). Optimisations gate on measured state (`sizingState == Measured`) or cache version, never on prop values. | CONTRACT (naming is mostly FACT) | `KB-090`, `CLAUDE.md` before Stage 1; `src/types/protocol.ts:279`, `:285`, `:291`. Known exceptions: `headerHeight`, `heightForHeader` (`CF-028`). The "never gate on props" rule has not been audited in code |
| 2 | **Slot identity is not item identity (option A: slot-based reuse, decided by the maintainer on 2026-11-23, similar in intent to FlashList v2).** Riff owns and recycles the outer cell, and the consumer supplies content through `renderItem`. This is an intentional design choice, not a confirmed product defect.<br>**FACT** (mechanism at `7d2acbe`):<br>- A cell's React key is its slot key (`slot_n`), and Riff adds no item key below it.<br>- A slot is rebound to another `dataKey` by Case B (a LIFO pop from the pool for its type and section).<br>- An index shift (insert, delete or reorder above or inside the window) releases and rebinds every shifted survivor.<br>- On release, the item's `dataKey → slot` mapping is deleted. A returning item therefore does not route back to its old slot; it takes whatever slot is on top of the pool, or a new one.<br>- A pooled slot stays mounted, renders its old item hidden, and keeps its Fibers until it is rebound or discarded (pool overflow, or the Phase 4 trim).<br>- On a rebind, `renderItem` is called again with the new `item` and `index`. `MemoizedCellContent` is `React.memo` over those props.<br>**CONTRACT** (decided):<br>- (a) Riff preserves slot-owned React identity across recycling: the outer Riff-owned Fibers follow the slot key.<br>- (b) Riff does not automatically reset consumer-local state when a slot is rebound.<br>- (c) Whether a consumer subtree is reused is decided by React reconciliation of what `renderItem` returns, by element type and key. Same type and no key change means reuse; an item-keyed root means remount (FACT of React semantics).<br>- (d) Consumers own item-specific state: reset it on item change, use an item-keyed boundary, or keep it outside the row. A Riff reset utility is planned (`docs/wip/BACKLOG.md` B3.6); none exists today.<br>- (e) Continuity is **not guaranteed**: an item keeping its local state across leaving the window, eviction, remount or reacquiring a slot. Any observed persistence is characterization only.<br>**RISK** (`RUNTIME_UNVERIFIED`): accidental migration. A consumer that keeps item state in the row without handling it shows a previous item's state after a rebind.<br>Coverage: future `RV-03a`. Acceptance cases test the contract (new `item` passed, item-keyed roots start fresh, later the reset utility). Reuse, retention and continuity cases are characterization only. *(S1.1 proposal, superseded by the decision: "item-specific state must not migrate to another logical item when a recycled slot is rebound")* | FACT (mechanism); CONTRACT (a)–(e), decided; RISK (unhandled consumer state) | `KB-003`, `KB-023a`, `CF-001`, `D-09`, `RV-03a`; `src/components/SlotManager.ts:210-231` (release; `dataKeyToSlot.delete` `:216`; pooled slot keeps rendering `:224-225`), `:241-265` (Case A), `:277-296` (Case B), `:321-330` (Phase 4). *(S1.1; the earlier wording "so consumer `useState` / `useRef` follow the slot … local state can migrate", labelled FACT, overstated the evidence)* |
| 3 | **A height change from a cell's local state needs an explicit signal.** Fabric does not re-clone the container for in-cell `setState`. Use `extraData` (documented as the reliable path). `invalidateItem` (`@unstable`) ignores its arguments: it bumps a trigger that re-renders the whole window. That a resized cell is then re-measured, or its cached height evicted, is not established. `remeasureOnItemChange` does not evict cached heights. *(S1.1; was "Use `extraData` … or `invalidateItem` (`@unstable`)", which implied a targeted remeasure.)* | FACT (trigger behaviour); OPEN (remeasurement through `invalidateItem`) | `src/components/CollectionView.tsx:419-434`, `:461-464`; `KB-070`, `CF-031` |
| 4 | **Positions come from the C++ engine and are applied natively by Fabric tag.** The engine computes every frame during render through JSI (`computeSections`). During the commit's layout pass, Yoga sizes the cells, and the container ShadowNode feeds deltas above 0.5 pt back through the engine's `applyMeasurements` cascade. The resulting positions are published as Fabric state and applied by tag identity, not child order. (Vertical list traced; other families unverified.) | FACT | `KB-005`, `KB-098`, `KB-099`, `KB-004`; HLD §6.3; `ios/RNCollectionViewContainerView.mm:571-587`. *(S1.1; was "Layout runs in C++ inside the container ShadowNode")* |
| 5 | **The LayoutCache is shared across threads.** Riff `layout()` runs on the JS thread for React commits and on the main thread for `constraintLayout` commits; main-thread readers exist; stash getters and `clearStash` take no lock; multi-step sequences are not atomic. Do not assume single-threaded cache access. | FACT (consequences partly INFERRED) | `KB-040`, `KB-041`, `KB-048a`, `KB-048b`, `KB-050`, `KB-051`, `CF-005`, `CF-053` |
| 6 | **Support envelope:** New Architecture only; `react-native >=0.83.0`, `react >=19.2.0`; iOS 15.1+; native implementation for iOS only (no `android/`). Hermes is the configured engine (example configuration); no execution evidence in the KB shows it as *tested*. *(S1.1; was "Hermes is the tested engine".)* | FACT (envelope); Hermes: configured, not test-evidenced | `package.json:48-51`; `Riff.podspec:12`; `KB-085`, `CF-037`; `example/android/gradle.properties` |
| 7 | **Native specs live only in `src/specs/`** (codegen `RiffSpec`, `jsSrcsDir: src/specs`). The example imports library code through `@riff/*`, without wrapper components. | CONVENTION + FACT (codegen config) | `package.json:58-74`; `example/tsconfig.json`; former `CLAUDE.md` import rules |
| 8 | **Horizontal sections have none of the B1.1-era damping at the pin**: no Yoga-dimension injection, no `ceil` or 2 pt hysteresis, no gesture-time frame deferral. Comments saying otherwise are stale. What remains are the 0.5 pt measurement and iOS view-write gates and the frame clamp; the wrapper height itself has no tolerance. Whether that is enough to stop H sections oscillating is unknown. | FACT (mechanism); OPEN (effect) | `KB-062`, `KB-062a`, `KB-099`, `CF-047`, `RV-15` |
| 9 | **New layout math should stay testable without React Native.** `LayoutCache`, `SpatialIndex`, `ScrollAlignment`, `ListLayout` and `GridLayout` build as C++17 with a JSI stub (`cpp/tests/CMakeLists.txt`). | FACT for those files; CONTRACT (proposed) for new code | `cpp/tests/CMakeLists.txt`, `compile_flags.txt` |

## Consumer item state under recycling (constraint #2)

This section is internal guidance until the README gains a how-to (backlog B3.6). When Riff rebinds a slot, the
component returned by `renderItem` is re-rendered with the new `item`. Its `useState`, `useRef` and effects are **not**
reset. Choose one of these patterns for any state that belongs to an item:

```tsx
// 1. Preferred: keep item state out of the row. Derive it from `item`, or lift it to the screen, keyed by ID.
const [liked, setLiked] = useState<Record<string, boolean>>({});
<CollectionView
  data={items}
  keyExtractor={(it) => it.id}
  renderItem={({ item }) => (
    <Row item={item} liked={!!liked[item.id]}
         onLike={() => setLiked((m) => ({ ...m, [item.id]: true }))} />
  )}
/>;

// 2. Reset during render when the item changes (no stale frame, no extra commit).
function Row({ item }: { item: Item }) {
  const [expanded, setExpanded] = useState(false);
  const [shownId, setShownId] = useState(item.id);
  if (shownId !== item.id) { setShownId(item.id); setExpanded(false); }
  // ...
}

// 3. Reset refs and side effects (swipe state, video, nested scroll position) on item change.
useEffect(() => { swipeRef.current?.close(); videoRef.current?.reset(); }, [item.id]);

// 4. Opt a row out of reuse: key the returned root by item ID. React remounts the row on every rebind.
//    This is correct but costs a mount, and the row's native views are rebuilt. Riff still reuses the outer cell.
renderItem={({ item }) => <Row key={item.id} item={item} />}
```

Rules that apply to every pattern:
- Pass a `keyExtractor` that returns a stable, unique ID. Without one, Riff falls back to the index, so item identity follows position.
- Do not use `useEffect` to reset state that is visible on first paint. The effect runs after the commit, so the previous item's value shows for a frame. Use pattern 2 instead.

## Open assumptions (not rules)

- Device runtime behaviour of every `CF` finding (blank areas, overlap, oscillation): unverified (`RV-nn`).
- Whether the Grid H content-height failure is a product or a test defect (`CF-014`, `RV-10`).
- Thread-safety consequences beyond the mechanisms above (`CF-006`, `CF-021`).

## Working conventions

Code-style and workflow conventions are in [`conventions.md`](conventions.md). Validation commands and the known-red
baseline are in [`validation.md`](validation.md).
