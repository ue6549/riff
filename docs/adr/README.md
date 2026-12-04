# Architecture decisions

No formal ADR files exist yet. Decisions are recorded in two places:

1. **Current, as implemented:** the `D-nn` table in the KB, [`hld.md` §8](../architecture/kb/hld.md#8-decisions-as-implemented-with-labelled-rationale)
   (C §8 in [`INDEX.md`](../architecture/INDEX.md)). Each row separates what the code does from the recorded intent.
2. **Historical:** the decision log in the archived [`ARCHITECTURE.md` §7](../archive/ARCHITECTURE.md#7-key-decisions-log).
   Its entries are not authoritative. Their current status, checked against the code at `7d2acbe`:

| Archived decision | Status | Evidence |
|---|---|---|
| Identity-based rendering over cell recycling ("no recycling pool") | **SUPERSEDED**: `SlotManager` pools and rebinds slots | `KB-023b`, `D-06`, `D-09` |
| C++ layout engines over pure JavaScript | **ACCEPTED** for built-in layouts; JS layouts (radial, spiral, carousel3D, hex, custom) also exist | `cpp/layouts/`; C §7 |
| All heights are estimates (no `isVariableHeight`) | **ACCEPTED** | `KB-090`; [constraint 1](../engineering/constraints.md) |
| ShadowNode for measurement correction | **ACCEPTED** in substance; its phase status ("Phases 5–6 remaining") is historical | C §3 |
| Approach A: ShadowNode owns the scroll container | **REQUIRES VALIDATION**: component names have changed (`RNCollectionViewContainer`) | `package.json` `codegenConfig` |
| H-grid is always adaptive | **REQUIRES VALIDATION**: the H-grid content-height test fails | `KB-086`, `CF-014` |
| `onContentSizeChange` synthesised in JS | **REQUIRES VALIDATION**: the prop exists; the synthesis was not re-read | `src/components/CollectionView.tsx:577` |
| `scrollViewProps` bag over direct scroll props | **ACCEPTED**; `onContentSizeChange` is also accepted at top level | `CollectionView.tsx:575-577`, `:710` |
| Scroll offset correction is opt-in, "default `true`" | **SUPERSEDED in part**: the JS default is `false`, and native defaults differ | `CollectionView.tsx:1205`; `KB-053c` |
| One layout protocol for all layouts | **ACCEPTED** in substance (`RiffLayout`, `src/types/protocol.ts`); `customLayout` has native gaps | `CF-038` |

New decisions: add `docs/adr/ADR-nnnn-<slug>.md` with a status line (proposed, accepted, superseded by …). The format
may change when the spec process is adopted (roadmap Stage 4).
