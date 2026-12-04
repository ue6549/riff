# Diagnostics standards: logging and error handling

> **PROPOSED, PENDING MAINTAINER REVIEW.** Part of the [engineering standards](../conventions.md); read the index first for authority, policy states and the loading contract. A rule's basis says where it comes from (SOURCE FACT, APPROVED DECISION, PROPOSED CONSTRAINT, EXISTING, PROPOSED, UNVERIFIED; definitions in index §3); none of them makes a `CS-*` rule approved. Observations were made at source `7d2acbe`.

Load when adding or changing logging, tracing, debug flags, error handling or failure reporting, together with [`core.md`](core.md) and the affected language standard. Contents: debug flags, logging, error handling.

## Debug flags (existing mechanism)

- JS: `RNCV_DEBUG_LOGS`, `RNCV_LAYOUT_DEBUG_LOGS`, `RNCV_MVC_TRACE`, `RNCV_HGEST_DIAG`, `RNCV_HSUB_LOGS`, `RNCV_HEALTH_DIAG`
  in `src/components/CollectionView.tsx` (some re-declared in `src/layouts/list.ts`). Native: per-file `#define`s such as
  `RNCV_ENABLE_NATIVE_LOGS`, `RNCV_ENABLE_MVC_TRACE`, `RNCV_ENABLE_STICKY_TRACE`, `RNCV_ENABLE_HSUB_LOGS`. Keep them off in commits.
- Known exception: `RNCV_DEBUG_CALLBACKS = true` at `CollectionView.tsx:825` ships the debug HUD and callbacks (`CF-020`, `DD-14`).

## Logging and diagnostics

**Current state (EXISTING, not a unified platform):** JS has several module-level boolean flags (`RNCV_DEBUG_LOGS`,
`RNCV_LAYOUT_DEBUG_LOGS`, `RNCV_MVC_TRACE`, `RNCV_HGEST_DIAG`, `RNCV_HSUB_LOGS`, `RNCV_HEALTH_DIAG`, and the always-on
`RNCV_DEBUG_CALLBACKS`) with 16 `console.*` calls in `src/`. Native has per-file `#define` gates (`RNCV_ENABLE_NATIVE_LOGS`
is separately defined in eight source files) and macros (`RNCV_LOG`, `RNSUB_LOG`, `RNHSUB_LOG`, `RNHGEST_LOG`,
`HGEST_LOG`, `RNCV_MVC_TRACE`, `RNCV_IOS_STICKY_LOG`), 23 `NSLog` references outside tests. They compile to nothing when off.
**Do not replace them in this pass; inventory them before choosing a replacement interface (ASDL-004 remainder).**

Proposed contract (all PROPOSED):

| Item | Definition |
|---|---|
| Categories | `layout`, `measurement`, `scroll`, `recycling`, `fabric`, `lifecycle`, `api`, `performance`. Add one only for a distinct diagnostic ownership boundary. |
| Levels | `error` operation/invariant failure needing attention; `warn` degraded behaviour, recoverable unexpected condition or misuse; `info` meaningful lifecycle/configuration event; `debug` development diagnostics; `trace` detailed high-frequency flow. |

| ID | Rule | Level |
|---|---|---|
| CS-LOG-01 | No ad hoc `console.log`, `NSLog` or `printf` in normal production paths without justification. Prefer existing Riff gates until a shared module exists. | MUST JUSTIFY |
| CS-LOG-02 | `debug` and `trace` are disabled by default in production. A disabled hot-path log costs no string formatting or allocation: the guard (flag test, compile-time macro, lazy payload) runs **before** arguments are built. A wrapper that receives an already-formatted string is not a guard. | MUST |
| CS-LOG-03 | Eventual design supports per-category level/filter control. | SHOULD |
| CS-LOG-04 | Use meaningful identifiers (cache instance, slot key, section, revision, operation ID). Do not log raw consumer item content, tokens, payment data or other sensitive data; do not derive a stable user identifier from item keys. | MUST |
| CS-LOG-05 | Correctness never depends on logging being enabled. Logs, assertions, telemetry, tracing and benchmark metrics are distinct things. | MUST |
| CS-LOG-06 | High-frequency events use bounded diagnostics or counters, not unbounded per-cell output. | SHOULD |
| CS-LOG-07 | Every new debug flag has an owner, a default (off) and a cleanup decision, recorded where the flag is declared. | MUST |
| CS-LOG-08 | Existing logging facilities (Riff per-file flags and the platform logging already in use) remain the default. A new logging dependency (third-party library or framework) needs a demonstrated need the existing facilities cannot meet, recorded in the change, and explicit maintainer approval. | MUST JUSTIFY |

A small shared `RiffLogger`-style abstraction is **future work**; its API and implementation need their own review.
Shape only, not an implementation:

```ts
// Illustrative future shape. Not implemented. Do not add it as part of an unrelated change.
type LogCategory = 'layout' | 'measurement' | 'scroll' | 'recycling' | 'fabric' | 'lifecycle' | 'api' | 'performance';
logger.debug('recycling', () => ({ slotKey, section, revision }));   // lazy payload: no formatting when disabled
```

Until then, a new diagnostic follows the existing gate pattern and stays off in commits:

```ts
const RNCV_RECYCLE_LOGS = false;   // owner: SlotManager; default off; remove after RV-03a (CS-LOG-07)
if (RNCV_RECYCLE_LOGS) console.log('[RNCV-RECYCLE]', { slotKey, revision });
```

## Error handling and failure contracts

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-ERR-01 | Validate external and cross-language inputs (consumer props, JSI arguments, native state) at trust boundaries; do not re-validate trusted internal calls. | MUST | PROPOSED |
| CS-ERR-02 | Do not silently swallow errors or exceptions. Do not catch only to log and continue when state may be inconsistent. | MUST | PROPOSED. **LEGACY EXCEPTION**: `@catch (...) {}` at `RNOrthogonalSectionView.mm:201` (KVO removal, diagnostic-only block). |
| CS-ERR-03 | Distinguish invalid consumer input, recoverable runtime failure and internal invariant violation. | MUST | PROPOSED |
| CS-ERR-04 | Use explicit return/error contracts for expected failure. Avoid broad `catch` without meaningful recovery. | MUST JUSTIFY | PROPOSED |
| CS-ERR-05 | No success-shaped default that hides an unexpected failure. Fallbacks are documented, tested where practical and observable (log at `warn` or surface). | MUST | PROPOSED |
| CS-ERR-06 | Assertions are not input validation. Messages stay useful without revealing sensitive values. | MUST | PROPOSED |
| CS-ERR-07 | Document whether an error is synchronous, asynchronous, or delivered by callback/event. | SHOULD | PROPOSED |

A universal result/error wrapper is **not** proposed; assess real need first (PD-12).
