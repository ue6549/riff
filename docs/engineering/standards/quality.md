# Quality standards: verification, API, documentation, enforcement and exceptions

> **PROPOSED, PENDING MAINTAINER REVIEW.** Part of the [engineering standards](../conventions.md); read the index first for authority, policy states and the loading contract. A rule's basis says where it comes from (SOURCE FACT, APPROVED DECISION, PROPOSED CONSTRAINT, EXISTING, PROPOSED, UNVERIFIED; definitions in index §3); none of them makes a `CS-*` rule approved. Observations were made at source `7d2acbe`.

Load for tests and test infrastructure, API or compatibility changes, performance work, documentation changes, security and dependency changes, and whenever you need the enforcement status of a rule. Contents: testing, API, accessibility, documentation, security, **enforcement matrix (the single authoritative copy)**, exceptions and legacy, agent responsibility.

## Testing and verification-driven development

Universal TDD is not mandated. The method follows the change category (CS-TEST-01, MUST JUSTIFY, PROPOSED):

| Change | Expected verification |
|---|---|
| Deterministic bug | Failing regression test before the fix where feasible |
| Core C++ algorithm | Focused unit test; test-first preferred |
| Uncertain legacy behaviour | Characterization tests before redesign |
| React state/recycling change | Isolated behaviour tests plus relevant React integration |
| Native UI/gesture issue | Reproducible runtime scenario with an observable oracle |
| Concurrency issue | Thread checks; targeted stress/reentrancy testing where feasible |
| Performance optimisation | Recorded baseline, hypothesis, controlled benchmark |
| API change | Type/contract tests, compatibility analysis, approved defaults |
| Mechanical refactor | Existing behaviour-preserving baseline |
| Documentation-only change | Links, IDs, references and contract-consistency checks |

Test quality (CS-TEST-02, MUST unless noted): deterministic setup; explicit expected behaviour; minimal wall-clock
dependence; controlled fixtures; a test fails for the intended defect and not because infrastructure is broken; no
snapshot where a behaviour assertion is clearer (SHOULD); no brittle tests of private details when a public check
suffices (SHOULD); a test that was not executed is not reported as passing; known-red failures are distinguished from new
regressions (see [`validation.md`](../validation.md): `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes`, V-01).

**Evidence record (CS-TEST-03, MUST for a change that claims verification).** Per check: command; source SHA and
working-tree state; toolchain versions; exit code; per-test outcomes (pass/fail/not run); known-red tests named; limitations. For a test-first regression test, the **red**
result against pre-fix source and the **green** result after the fix, when feasible and applicable. Where red/green evidence is not
feasible or not applicable (no deterministic test, device or runtime-only behaviour, pre-fix source cannot be built, characterization-first
work), record the reason and the alternative verification evidence, or state that the behaviour is unverified. Test-first stays the
preference for deterministic defect fixes (CS-TEST-01, CS-TEST-04). The template
and infrastructure are **V-05** and **V-02**, not built here. B3.7 owns the full per-list-type catalogue; SDD-S3b owns the
minimum cases for the first selected change.

**Worked decision** (CS-TEST-04, example):

| Candidate | Why | Approach |
|---|---|---|
| B1.15 MVC default and omitted = `false` disables mutation and size-change MVC | Contract approved; deterministic observable | **Test-first**: write cases for default, `true`, `false` against the C++ cache and prop plumbing, record red at `7d2acbe`, then fix |
| B1.16 slot retention by item key | Approach not approved; today's rebinding behaviour only partly characterised; no continuity guarantee | **Characterization-first**: record what `SlotManager` does (needs V-12 harness) before any redesign; reuse/retention/continuity cases are characterization only |

Existing test assets: gtest suites for `LayoutCache`, `SpatialIndex`, `ScrollAlignment`, `ListLayout`, `GridLayout` (112
tests, one known red); Jest files under `example/` that currently fail to run. Test case matrices: `cpp/tests/TEST_CATALOG.md`.

## API compatibility and generated code

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-API-01 | Public API changes need maintainer approval. | MUST | PROPOSED |
| CS-API-02 | **New or intentionally changed** API defaults agree across TypeScript, codegen, native state and documentation. Existing behaviour is described as it is (source-established); known drift between layers is documented and tracked (backlog, KB, `DD-nn`), not silently accepted as the intended contract and not a reason for mass remediation of historical inconsistencies. An approved future contract (a maintainer decision) is cited as intended, separately from current behaviour. A change that touches an existing default either aligns it or records the drift. | MUST | PROPOSED. **Live example: B1.15**: the JS default is `false` (`CollectionView.tsx:1205`), the codegen/native defaults differ (`KB-053c`) and size-change MVC runs regardless of the prop at `7d2acbe`; the approved contract (2026-11-24) is that an omitted or `false` prop disables it. The mismatch is tracked under B1.15, to be closed by that change. |
| CS-API-03 | Names accurately reflect behaviour. **Live example: B3.5**, `invalidateItem(section, index)` ignores both arguments and re-renders the window (constraint #3, `CF-031`). Do not "fix" either by changing semantics without approval. | MUST | SOURCE FACT (#3 FACT; `CF-031`). The naming principle is PROPOSED |
| CS-API-04 | Do not change existing parameter semantics silently; do not introduce observable behaviour merely because it simplifies implementation. | MUST | PROPOSED |
| CS-API-05 | Prefer precise types and constrained config options. Do not expose unstable internals as public contracts. | SHOULD | PROPOSED |
| CS-API-06 | Breaking changes ship with deprecation/migration guidance. | MUST | PROPOSED |
| CS-API-07 | Never hand-edit generated output as if it were a source of truth (`lib/` is `bob build` output; codegen output derives from `src/specs/`). Document the generation command and verify the output when it changes. | MUST | EXISTING (`lib/` is generated; DD-11 tracks that it is tracked) |

## Accessibility, localisation and compatibility

For UI-facing changes consider (CS-A11Y-01, SHOULD; MUST consider, not MUST implement): native accessibility labels, roles
and actions; accessibility focus across cell recycling; dynamic type; reduced motion; RTL and coordinate assumptions;
touch targets and hit testing; layout stability under content expansion; platform-version availability (iOS 15.1+);
consistent fallback semantics. **Riff does not currently claim, and no test establishes, support for these.** Do not
document them as supported.

CS-A11Y-02 (MUST JUSTIFY skipping): a change to gesture handling, hit testing, sticky/pinned views, H-section scrolling,
scroll-offset correction or cell recycling is validated on a simulator or device with a recorded procedure
(V-08 / `RV-nn`), not by unit tests alone. Unit tests alone are insufficient for runtime-only behaviour.

## Comments and documentation

| ID | Rule | Level |
|---|---|---|
| CS-DOC-01 | Comments explain intent, constraints, non-obvious invariants or trade-offs. Do not narrate obvious operations. | SHOULD |
| CS-DOC-02 | Update or remove a stale comment when changing the behaviour it describes. Do not claim a reverted optimisation is active. | MUST |
| CS-DOC-03 | No unverified performance claim in an authoritative comment or README. Historical benchmark numbers are labelled historical. | MUST |
| CS-DOC-04 | Document non-obvious thread ownership, lifetime and cache invariants. | MUST |
| CS-DOC-05 | Public APIs have contract documentation (units, defaults, error behaviour, thread). | MUST |
| CS-DOC-06 | Use an ADR (`docs/adr/ADR-nnnn-<slug>.md`) for a meaningful approved architectural trade-off, not an ordinary coding decision. | SHOULD |
| CS-DOC-07 | Keep architecture facts in the KB; do not copy them into standards or agent instructions. | MUST |
| CS-DOC-08 | Link backlog task IDs for unresolved issues; do not silently change status or priority. | MUST |

Documentation debt stays traceable in [`doc-debt.md`](../doc-debt.md) (e.g. DD-01, DD-02, DD-24 stale comments).

Correcting a KB entry: edit its row, add a line to that document's S1 change log, keep IDs stable, then run `python3 scripts/validation/check_kb_index.py docs/architecture/INDEX.md docs/architecture`. Stale code comments and known doc inaccuracies are tracked in [`doc-debt.md`](../doc-debt.md); fix them in source through a reviewed change, not as part of documentation moves.

## Security and dependency hygiene

Proportional to the code being changed (CS-SEC-01, MUST unless noted): no secrets or sensitive material in source,
tests or diagnostics; no dynamic execution of untrusted input; validate cross-boundary data; no unjustified third-party
dependency (assess maintenance, licence, size, platform compatibility before adding; MUST JUSTIFY); dependency or
version upgrades come with regression evidence; no unchecked suppression of compiler, linter or type errors
(`@ts-ignore`, `@ts-expect-error`, `eslint-disable`, `as any`, `-Wno-…` carry a one-line reason; `src/` contains 50
such suppressions/casts today, a LEGACY baseline, not a violation list).

## Enforcement matrix

Status vocabulary: `ENFORCED` (automatically blocks a commit or merge), `AVAILABLE_NOT_ENFORCED` (the command was **executed** and works; nothing requires it),
`CONFIGURED_NOT_RUN` (configuration exists; the command was **not executed** here, so it is not claimed to work), `BROKEN` (the command exists and fails), `PROPOSED` (no mechanism yet), `MANUAL_REVIEW`
(human or AI review only). **Nothing is `ENFORCED`: there is no CI, no git hook and no pre-merge gate in this repository**
(`.git/hooks` has only samples; no `.github/`). Results below were re-run on 2026-11-25 where marked †.

| Rule / category | Severity | Language | Deterministic checker | AI-review responsibility | Human approval | Status | Backlog |
|---|---|---|---|---|---|---|---|
| Strict typing | MUST | TS | `yarn typecheck` (`tsc --noEmit`, `strict`) † exit 0 | Spot unsafe casts hidden from the compiler | none | `AVAILABLE_NOT_ENFORCED` | V-07 |
| Example typecheck | SHOULD | TS | `cd example && npx tsc --noEmit` (20 errors recorded 2026-11-20) | Report, don't fix unrelated | none | `BROKEN` | V-03, V-12 |
| Library lint (hooks rules, style) | MUST | TS/TSX | `yarn lint` † exit 2: no ESLint config covers `src/` | Hooks/effect review manually | none | `BROKEN` | V-06 |
| Example lint | SHOULD | TS/TSX | `example/.eslintrc.js` (`@react-native` preset, which bundles `eslint-plugin-react-hooks`); `yarn lint` in `example/` (not run in Run 3 or r2) | n/a | none | `CONFIGURED_NOT_RUN` | V-06 |
| TS formatting | SHOULD | TS/TSX | Prettier config only in `example/.prettierrc.js`; no formatter command executed; conformance of `src/` not measured | Flag only in changed lines | none | `CONFIGURED_NOT_RUN` (example); `PROPOSED` (library) | V-06 (ESLint only; formatter not named) |
| Rules of Hooks / exhaustive deps | MUST | TSX | `react-hooks` ESLint plugin once `src/` is covered | Effects, teardown, cancellation, derived state | none | `PROPOSED` | V-06 |
| C++ unit tests | MUST | C++ | `yarn test:cpp` (use an out-of-tree build; `build:cpp` deletes `cpp/tests/build`) † 111/112 pass; known red `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes` | Check new logic has a test (CS-TEST-01) | none | `AVAILABLE_NOT_ENFORCED` | V-01, V-02, V-11, B8.1 |
| CTest registration | SHOULD | C++ | CTest registers 0 tests, so a CTest-only gate is a false pass | n/a | none | `BROKEN` | V-11 |
| C++ formatting | SHOULD | C++ | none (no `.clang-format`) | Match surrounding style | maintainer chooses style | `PROPOSED` | none named |
| C++ static analysis | SHOULD | C++ | none (no `.clang-tidy`; `compile_flags.txt` exists for tests only) | const-correctness, ownership, lock scope | none | `PROPOSED` | none named |
| Naming | SHOULD | all | Linter where supported (`@typescript-eslint/naming-convention` possible; not configured); otherwise review | Apply the Naming sections of the language standards to changed code | none | `MANUAL_REVIEW` | V-06 |
| Visibility, ordering, file size/function size | SHOULD | all | none; a numeric size lint is explicitly not wanted | Cohesion judgement ([modularity](core.md#function-size-file-size-and-modularity)) | none | `MANUAL_REVIEW` | none |
| Architecture constraints (#1–#9) | MUST | all | Dependency/import-direction checks are possible; none exist | Compare change against `constraints.md` and KB claims | maintainer for any contract change | `MANUAL_REVIEW` | SDD-S4a |
| Thread affinity (main-thread UIKit, lock scope) | MUST | ObjC++/C++ | A Riff-owned `RNCVAssertMainThread()` is the **preferred design, not implemented** (PD-10); Main Thread Checker (Xcode runtime tool) and targeted tests are possible. **No assertion, checker run or thread test exists today** | Flag unguarded UIKit calls and callbacks under lock | maintainer for any architecture change and for the assertion mechanism | `PROPOSED` | B4.7, V-08 |
| Logging rules (flags default off, no sensitive data) | MUST | all | `grep` for flags set `true`; none automated. `RNCV_DEBUG_CALLBACKS = true` is a known exception | Review new logging | none | `MANUAL_REVIEW` | DOCDEBT-02, ASDL-004 |
| Public API contract, defaults agree across TS/codegen/native/docs | MUST | TS/C++ | Type/contract tests (none exist); `tsc` for type shape only | Cross-check defaults and docs | **maintainer approval required** | `MANUAL_REVIEW` | B1.15, B3.5, B1.3-rename |
| Generated code not hand-edited | MUST | TS/native | `bob build` diff of `lib/`; no check automated | Flag edits to `lib/` or codegen output | none | `MANUAL_REVIEW` | DOCDEBT-02 (DD-11) |
| Docs: KB index and ID integrity | MUST (docs) | MD | `python3 scripts/validation/check_kb_index.py docs/architecture/INDEX.md docs/architecture` † OK | Check claim vs source span | none | `AVAILABLE_NOT_ENFORCED` | V-10 |
| Docs: relative-link check | SHOULD | MD | none in repo (Run 3 used an out-of-tree script; see packet) | n/a | none | `PROPOSED` | none named |
| Dependency additions | MUST JUSTIFY | all | none (lockfile diff by hand) | Assess maintenance, licence, size, platform | maintainer | `MANUAL_REVIEW` | none |
| Benchmarks / performance claims | MUST | all | Reproducible measurements with recorded environment; **not** LLM estimates; no current reproduction of historical numbers | Reject unmeasured claims | maintainer | `MANUAL_REVIEW` | B5.2b, B5.5 |
| CI | n/a | n/a | none configured | n/a | maintainer | `PROPOSED` | V-07 |

**Tooling status is not policy state.** This matrix records whether a mechanism exists and works (`ENFORCED`, `AVAILABLE_NOT_ENFORCED`,
`CONFIGURED_NOT_RUN`, `BROKEN`, `PROPOSED`, `MANUAL_REVIEW`). Whether a rule is binding is its **policy state** (`PROPOSED`, `APPROVED_MANUAL`,
`APPROVED_AUTOMATED`), defined in [the index](../conventions.md#2-policy-states-pd-17). Both vocabularies use the word `PROPOSED`;
the column tells you which. An approved `MUST` rule is binding and can block review even where this matrix says `MANUAL_REVIEW`. A row
changes to `ENFORCED` only when a blocking mechanism actually exists. AI review is not proof that a semantic or runtime requirement holds.

Reading the matrix: deterministic tools come first, and AI review does not substitute for a compiler, test or
measurement ([agent responsibility](quality.md#agent-responsibility)). A rule marked `MANUAL_REVIEW` is not automatically satisfied by an
AI approval; where the right-hand column says "maintainer" a human decision is required.

**Classification of the three kinds of gate** (summary of the table):

- *Deterministic now or cheaply:* typecheck, C++ tests, KB checker; ESLint+hooks, Prettier and clang-format/tidy once configured (V-06 and unnamed follow-ups).
- *AI semantic review:* cohesion, naming quality, comment accuracy, effect/teardown correctness, lock scope, defaults-agreement cross-checks.
- *Human decision:* public API and defaults, architecture constraints, thread-model changes, dependency additions, exceptions, canonical ObjC prefix, import-style policy.

## Exceptions and legacy policy

Apply the proposed rules **prospectively** to new or materially changed code. For existing deviations: do not mass-rewrite;
do not add more of the same without justification; respect existing architecture and compatibility; record material debt in
the backlog or `doc-debt.md` when useful. Do not require justification for trivial untouched legacy lines.

An **exception record** (in the change description or the review note) contains: rule ID; affected scope; rationale;
consequences; verification; approver; temporary or permanent.

```text
Rule:         CS-LOG-07 (new debug flag needs owner/default/cleanup)       [EXAMPLE, not a real approval]
Scope:        ios/RNCollectionViewContainerView.mm, new flag RNCV_ENABLE_FOO_TRACE
Rationale:    One-off investigation of RV-15 needs a native trace gate.
Consequences: Another per-file #define in the existing scatter; no runtime cost when 0.
Verification: Flag defaults to 0; grep shows 0 in the commit.
Approver:     <maintainer>        Duration: temporary; remove when RV-15 closes.
```

**Legacy exception register** (existing, not remediated; each is also a rule row above): `CollectionView.tsx` exporting
`Riff` (CS-FILE-05); Jest `__tests__/` locations (CS-FILE-06); `_`-prefixed `private` members in `SlotManager.ts`
(CS-NAME-TS-10); `_`-prefixed Objective-C private methods (CS-NAME-OBJC-07); mixed and unprefixed Objective-C class
names (CS-NAME-OBJC-01); file-`static` instead of anonymous namespace (CS-NAME-CPP-08); render-phase `prepare()` in
`useMemo` (CS-RN-06); `@catch (...) {}` (CS-ERR-02); scattered per-file logging gates and `RNCV_DEBUG_CALLBACKS = true`
(CS-LOG-07, DD-14); no `#pragma mark` in existing `.mm` (CS-ORD-OBJC-01); files above the size triggers (CS-MOD-01).

## Agent responsibility

Every coding agent (Claude, Cursor, Codex or other). These items were unnumbered in the first Run 3 draft; the IDs are new in r2.

| ID | Rule | Level | Basis |
|---|---|---|---|
| CS-AGT-01 | Identify the applicable rule IDs before changing code: load the standards the [loading matrix](../conventions.md#5-which-standards-to-load) selects, plus `constraints.md`. Loading a standard is not compliance with it. | MUST | PROPOSED |
| CS-AGT-02 | Prefer repository standards over model-specific habits. | MUST | PROPOSED |
| CS-AGT-03 | Explain a proposed exception instead of silently violating a rule. | MUST | PROPOSED |
| CS-AGT-04 | Run the relevant deterministic checks from the [matrix](#enforcement-matrix) when they exist. | MUST | PROPOSED |
| CS-AGT-05 | Report which checks passed, failed or were **not run**. Never report an unexecuted check as passing. | MUST | PROPOSED |
| CS-AGT-06 | Compare the implementation with the approved spec and constraints. | MUST | PROPOSED |
| CS-AGT-07 | Avoid unrelated refactoring. | MUST | PROPOSED |
| CS-AGT-08 | Ask for human approval for behaviour, API or architecture changes. | MUST | PROPOSED |
| CS-AGT-09 | Update the KB or documentation when an accepted change materially alters an established claim. | MUST | PROPOSED |

An AI review does not replace a compiler, test or runtime measurement.
