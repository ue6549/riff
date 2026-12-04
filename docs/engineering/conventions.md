# Riff engineering standards: index and policy entry point

> **Standards v1: PROPOSED, PENDING MAINTAINER REVIEW** (Stage 1 Run 3 r2, SDD-S1.4; 2026-11-25). **No `CS-*` rule is approved yet.**
> The maintainer has confirmed five *directions* (PD-01, PD-07, PD-13, PD-14, PD-17) and a preferred design (PD-10); a direction is
> not approval of every affected rule's text. Do not cite a proposed rule as justification for editing existing production code,
> and do not present it as an approved contract. Open decisions and approval bundles: [`policy-decisions.md`](policy-decisions.md).

This file is the index. The rules live in [`standards/`](standards/core.md), once each. Architecture facts belong in
[`../architecture/`](../architecture/INDEX.md); validation commands and the known-red baseline in [`validation.md`](validation.md).

## 1. Purpose and authority

Two questions have two authorities. **What the system does today** is answered by source code and tests. **What it is meant to do** is
answered by approved maintainer decisions and contracts. Order when documents disagree:

1. **Current behaviour: source code** and what tests demonstrate (at the pinned SHA).
2. **Approved intent: explicit maintainer decisions and approved contracts** (protected backlog entries, ADRs, [`policy-decisions.md`](policy-decisions.md) directions, decided constraint rows such as #2 option A).
3. **[`constraints.md`](constraints.md)**: the file is itself "proposed, pending maintainer approval until SDD-S4a". FACT rows are source-established; CONTRACT and CONVENTION rows are proposed unless they record a decision under item 2.
4. **Approved `CS-*` rules** (policy state `APPROVED_*`, see §2). None exist yet.
5. **Proposed `CS-*` rules**: guidance for new or materially changed code; binding only where an approved decision or constraint already says the same.
6. The architecture KB ([`INDEX.md`](../architecture/INDEX.md)) is evidence about the source at `7d2acbe`, not a rule source.

**Implementation drift.** Source and approved intent can disagree; neither silently overrides the other. Describe current behaviour as
current and the decision as intended, in the same breath. Do not "correct" code toward the intent, and do not rewrite documents to
present the code as intended, unless the task you hold is the change that closes the drift. Record unrecorded drift (backlog proposal,
`COQ-nn`, `DD-nn`) and ask the maintainer; with no recorded decision, source describes what exists and nothing says what is wanted.
Example, **B1.15**: at `7d2acbe` size-change `maintainVisibleContentPosition` is always on (source); the maintainer decided on 2026-11-24 that an
omitted or `false` prop turns it off (`KB-053` CONTRACT; implementation is future work). A test must not assert the old behaviour as a
requirement, a doc must not claim the new default as shipped, and the code changes only under the backlog task that owns B1.15.

`docs/wip/` and `docs/archive/` are never authority. Task IDs, priorities and statuses are in [`../BACKLOG.md`](../BACKLOG.md).

## 2. Policy states (PD-17)

Policy authority and enforcement mechanism are separate. A rule can be binding with no tool to check it.

| Policy state | Meaning |
|---|---|
| `PROPOSED` | Not binding, unless a separate approved constraint covers it. Every `CS-*` rule is in this state today. |
| `APPROVED_MANUAL` | Binding through human review, supported by AI analysis where appropriate. An approved `MUST` can block review with no automated checker. |
| `APPROVED_AUTOMATED` | Binding and checked deterministically; humans still review the semantic remainder. |

These are approval states, not claims that CI exists. The separate **tooling status** vocabulary (`ENFORCED`, `AVAILABLE_NOT_ENFORCED`,
`CONFIGURED_NOT_RUN`, `BROKEN`, `PROPOSED`, `MANUAL_REVIEW`) lives in the [enforcement matrix](standards/quality.md#enforcement-matrix); a row is `ENFORCED`
only when a blocking mechanism exists (none does). **AI review is not proof that a semantic or runtime requirement is satisfied.**
Approval is recorded per bundle in [`policy-decisions.md`](policy-decisions.md#approval-bundles-proposal-none-approved).

## 3. Rule levels and evidence classes

Each rule has an **ID**, a **level** and a **basis**.

| Level | Meaning once the rule is approved |
|---|---|
| **MUST** | Required. Violation blocks review. |
| **MUST JUSTIFY** | Default. An exception needs a rationale in the change. |
| **SHOULD** / **SHOULD REVIEW** | Preferred practice and review heuristic. Not an automatic rejection. |
| **LEGACY EXCEPTION** | Existing code that deviates. Not remediated automatically; do not copy the pattern. |

| Basis | Meaning |
|---|---|
| **EXISTING** | Followed by current code or configuration (evidence cited). |
| **SOURCE FACT** | Established at the pinned SHA by source or tests ([`constraints.md`](constraints.md) FACT row, KB ID cited). Says what exists, not what is wanted. |
| **APPROVED DECISION** | An explicit, recorded maintainer decision (for example option-A slot recycling, constraint #2, decided 2026-11-23). |
| **PROPOSED CONSTRAINT** | A [`constraints.md`](constraints.md) CONTRACT or CONVENTION row that records no decision; awaits SDD-S4a. |
| **PROPOSED** | New policy to review; no constraint or decision backs it yet. |
| **UNVERIFIED** | Cannot presently be established. |

An observed habit is not a policy. Where a proposed rule conflicts with substantial existing code, it applies **prospectively** to new
or materially changed code, and the conflict is stated in the rule. No mass renaming, reordering or refactoring is authorised.

## 4. Always-applicable invariants

Pointers, not a restatement: the linked rule text governs. They apply to every code change, whichever standards you load.

| Invariant | Rule IDs / source |
|---|---|
| Consumer sizes are estimates; Yoga measures | CS-NAME-TS-13; constraint #1 |
| Slot identity is not item identity; Riff does not reset consumer state on rebind (option A) | CS-RN-09, CS-RN-10; constraint #2 |
| `LayoutCache` is shared across threads; lock scope and callbacks | CS-CPP-06, CS-THR-02 to CS-THR-05; constraint #5 |
| No new mutable process-global singleton or service locator | CS-DI-01, CS-DI-05 (PD-14) |
| Portable layout math stays free of UIKit/React and valid C++17 | CS-FILE-09, CS-CPP-07; constraint #9 |
| Native specs only in `src/specs/`; generated output is never hand-edited | constraint #7; CS-API-07 |
| Public API, defaults, architecture and thread-model changes need maintainer approval | CS-API-01, CS-CONST-06, CS-AGT-08 |
| Errors are not swallowed; logging is off by default and never carries sensitive data | CS-ERR-02, CS-LOG-02, CS-LOG-04 |
| Report each check as run or not run; no unmeasured performance claims | CS-AGT-05, CS-TEST-03, CS-DOC-03 |
| Stay in scope; legacy code is not rewritten to match a standard | CS-AGT-07, [exceptions](standards/quality.md#exceptions-and-legacy-policy) |

## 5. Which standards to load

Load the named documents (or the sections you need), not everything. If investigation shows the change touches another language or
subsystem boundary, load that standard too. **Reading a standard is not satisfying it.**

| Agent task | Required standards |
|---|---|
| Any production-code change | [core](standards/core.md) + the relevant language standard + the applicable verification guidance in [quality](standards/quality.md#testing-and-verification-driven-development) |
| TypeScript / React component | core + [typescript-react](standards/typescript-react.md) |
| C++ layout / cache algorithm | core + [cpp](standards/cpp.md) |
| Objective-C++ / UIKit component | core + [ios-objcxx](standards/ios-objcxx.md) |
| JS-to-native, JSI or Fabric cross-boundary change | core + every affected language standard + quality ([API compatibility](standards/quality.md#api-compatibility-and-generated-code)) + core threading and ownership rules |
| Logging / observability change | core + [diagnostics](standards/diagnostics.md) + the affected language standard |
| Tests / test infrastructure | core + [quality](standards/quality.md) + the affected language standard |
| Performance optimisation | core + quality (benchmark and evidence rules) + the affected language standard |
| Requirements or specification work (`/speckit-specify`, `/speckit-clarify`, G1) | [`AGENTS.md`](../../AGENTS.md) + the [requirements rubric](../adlc/requirements-readiness.md) (applied by the installed Spec Kit wrappers); load KB entries and constraints on demand; no language standard until planning |
| Documentation-only task | [`AGENTS.md`](../../AGENTS.md) workflow + quality [Comments and documentation](standards/quality.md#comments-and-documentation) (CS-DOC-*) and CS-AGT-*; no language standard required |
| Independent code review | The applicable standards for every changed file and every subsystem boundary the change affects |

Before editing code, list the `CS-*` IDs that apply to the change. In the change report, name each exception and each check you did not run.

## 6. Standards documents

| Document | Holds | ID prefixes |
|---|---|---|
| [`standards/core.md`](standards/core.md) | Repository context, Git and handoff workflow, architectural boundaries, constants, modularity, dependencies and global state, threading | `CS-FILE-09`, `CS-FILE-12`, `CS-CONST`, `CS-MOD`, `CS-DI`, `CS-THR` |
| [`standards/typescript-react.md`](standards/typescript-react.md) | Import style, TS file naming, naming, access, ordering, React and hooks | `CS-FILE-01` to `06`, `CS-NAME-TS`, `CS-ACC-TS`, `CS-ACC-REACT`, `CS-ORD-TS`, `CS-ORD-REACT`, `CS-RN` |
| [`standards/cpp.md`](standards/cpp.md) | C++ file naming, naming, access, ordering, ownership | `CS-FILE-07`, `08`, `10`, `CS-NAME-CPP`, `CS-ACC-CPP`, `CS-ORD-CPP`, `CS-CPP` |
| [`standards/ios-objcxx.md`](standards/ios-objcxx.md) | Objective-C++ file naming, naming, access, ordering, UIKit/Fabric, proposed main-thread assertion | `CS-FILE-11`, `13`, `CS-NAME-OBJC`, `CS-ACC-OBJC`, `CS-ORD-OBJC`, `CS-IOS` |
| [`standards/diagnostics.md`](standards/diagnostics.md) | Debug flags, logging, error handling | `CS-LOG`, `CS-ERR` |
| [`standards/quality.md`](standards/quality.md) | Testing, API compatibility, accessibility, documentation, security, **enforcement matrix**, exceptions and legacy, agent responsibility | `CS-TEST`, `CS-API`, `CS-A11Y`, `CS-DOC`, `CS-SEC`, `CS-AGT` |

Every `CS-*` ID is defined in exactly one of these documents. The per-rule mapping from the first Run 3 layout is in the review packet (`RULE-ID-MAPPING.csv`).

## 7. Enforcement overview

The authoritative matrix is [`standards/quality.md#enforcement-matrix`](standards/quality.md#enforcement-matrix). In summary, as of 2026-11-25:
nothing is `ENFORCED` (no CI, no git hook, no pre-merge gate); `yarn typecheck`, the C++ tests and the KB index checker are
`AVAILABLE_NOT_ENFORCED` (executed, works); example lint and formatting are `CONFIGURED_NOT_RUN` (never executed here);
library `yarn lint`, the example typecheck and CTest registration are `BROKEN`; formatters, static analysis,
thread assertions and relative-link checks are `PROPOSED`; semantic rules are `MANUAL_REVIEW`. Commands and known-red tests: [`validation.md`](validation.md).

## 8. Exceptions and legacy

Apply proposed rules prospectively. Record an exception (rule ID, scope, rationale, consequences, verification, approver, duration) in the
change description or review note; the template and the legacy register are in
[`standards/quality.md#exceptions-and-legacy-policy`](standards/quality.md#exceptions-and-legacy-policy). A legacy exception never triggers automatic refactoring.

## 9. Decisions and approval path

[`policy-decisions.md`](policy-decisions.md) holds the decision register (PD-01 to PD-17) and the approval bundles. Rules move to
`APPROVED_MANUAL` or `APPROVED_AUTOMATED` only when the maintainer accepts the reviewed rule text for a bundle. The first substantive approval
review is intended to finish before the first production-code SDD change (PD-01): the rules that apply to that change must be formally accepted first. The absence of CI or a checker does not make an approved rule optional (§2: an approved `MUST` binds through review).

## 10. Required examples

All examples are illustrative; types such as `LayoutCoordinator`, `SlotCoordinator`, `RNCVScrollCoordinator`, `RiffLogger` and `RNCVAssertMainThread()` do not exist in Riff.

| # | Example | Location |
|---|---|---|
| 1 | TypeScript class: names, visibility, fields, constructor, methods | [typescript-react](standards/typescript-react.md#access-modifiers-and-encapsulation) |
| 2 | React component and hook | [typescript-react](standards/typescript-react.md#react-native-react-and-hooks) |
| 3 | C++ header and implementation outline, constants | [cpp](standards/cpp.md#naming), [core](standards/core.md#constants-configuration-and-magic-numbers) |
| 4 | Objective-C++ `.h`/`.mm`: ivars, properties, `#pragma mark` | [ios-objcxx](standards/ios-objcxx.md#declaration-and-method-ordering) |
| 5 | Module-local versus subsystem-shared constants | [core](standards/core.md#constants-configuration-and-magic-numbers) |
| 6 | Good and bad dependency injection | [core](standards/core.md#dependencies-and-global-state) |
| 7 | Main-thread assertion (proposed) and safe threading boundary; scoped mutex guard | [ios-objcxx](standards/ios-objcxx.md#uikit-fabric-and-lifecycle), [core](standards/core.md#threading-and-synchronisation) |
| 8 | Categorised logging | [diagnostics](standards/diagnostics.md#logging-and-diagnostics) |
| 9 | Test-first versus characterization-first | [quality](standards/quality.md#testing-and-verification-driven-development) |
| 10 | Exception record | [quality](standards/quality.md#exceptions-and-legacy-policy) |

## Change log

- 2026-11-25, Run 3 r2 corrections (independent review): authority order split into current behaviour versus approved intent with an
  implementation-drift rule (§1, `AGENTS.md`); basis `APPROVED CONTRACT` replaced by SOURCE FACT / APPROVED DECISION / PROPOSED CONSTRAINT on the
  ten B0 rules; CS-LOG-08 now MUST JUSTIFY; CS-TEST-03 red/green evidence conditional; tooling status `CONFIGURED_NOT_RUN` added; CS-ACC-TS-01
  text revised (awaiting maintainer text approval). No rule ID added or removed; no bundle membership changed.
- 2026-11-25, Run 3 r2: converted from a single 777-line document to this index plus `standards/`. IDs preserved; ordering and agent-responsibility
  rules received new IDs (`CS-ORD-*`, `CS-AGT-*`); corrections to CS-NAME-OBJC-01, CS-ACC-OBJC-02, CS-IOS-01, CS-IOS-03, CS-RN-06, CS-DI-01 and
  clarifications to CS-CPP-07, CS-LOG-02 are itemised in the r2 review note.
- 2026-11-25, Run 3: first draft (SDD-S1.4).
