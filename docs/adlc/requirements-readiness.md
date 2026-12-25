# Riff Requirements Readiness Rubric — v0.3

**Status:** proposed, pending maintainer review (like the rest of `docs/adlc/`). **Use with:** Spec Kit `specify` → `clarify` → generated requirements checklist, before requirements approval G1. Both procedures are wrapped by the project preset `riff-requirements` (`.specify/preset-src/riff-requirements/`), which tells the agent to read this file. **Scope:** mobile/web application platform engineering; for today's Riff implementation, **only iOS native behavior is a shipping target** (`docs/engineering/constraints.md`). Android/Web functionality is never assumed to exist.

This rubric is a **framework for assessment, not a questionnaire**. It says what to investigate; the agent decides which parts matter for the feature and asks the requirements provider only what it cannot establish from evidence.

## 1. Applicability protocol

For each of the 15 dimensions in §2 choose one state and record it in the spec's Readiness table (`spec.md` → *Requirements Readiness Assessment*):

| State | Meaning | Required record |
|---|---|---|
| `APPLICABLE` | The feature can affect this dimension. | Reason + the FR/NFR/AC IDs that specify it (numbered, testable). |
| `NOT_APPLICABLE` | The dimension cannot be affected by this feature. | Reason, tied to the feature's scope (not "N/A" alone). |
| `DEFERRED` | Applies, but is consciously left for later. | Reason, risk, **owner**, and who accepted it. |
| `CLARIFY` | Whether the dimension applies at all is not known. | The Open Decision (`OD-nnn`) that will resolve it. A `CLARIFY` row blocks G1. If it applies but a value or behavior is missing, mark it `APPLICABLE` with the FR/NFR it needs and put the missing value in an Open Decision. |

Rules:
- Do not ask irrelevant questions. A `NOT_APPLICABLE` row with a sound reason needs no question.
- Optional platforms and extended features may be excluded by the provider. **Approved baseline contracts, applicable security/accessibility obligations and invariant safety requirements cannot be waived by a casual exclusion**: a request that would drop one is a contract conflict (section 6).
- **A request to skip, exclude or defer something ("skip diagnostics", "don't care about accessibility") is a request, not evidence that nothing is needed.** Record it as a `PROVIDER` statement, then assess: is it a mandatory obligation, does an existing capability already cover it (check source/KB), does this feature change what it covers? Classify it as a valid exclusion (`NOT_APPLICABLE` with reason), an explicit deferral (`DEFERRED`: reason, risk, **owner**, accepted by the provider) or a contract conflict. The row stays `CLARIFY` only while the assessment cannot be completed (you cannot tell whether a mandatory obligation applies); the ordinary case is settled by the next bullet. "No new work needed" is valid only once the provider has stated or confirmed it with a reason (for example "existing diagnostics X already cover it"); never infer it from disinterest, and do not invent work nobody asked for.
- **An explicit scope exclusion needs nothing more unless a risk test is met.** When the provider says X is out of scope for this feature, record it under Scope as a `PROVIDER` decision (their words, date). The provider owns it: no separate reason, owner or Open Decision is required. The affected dimension rows become `NOT_APPLICABLE` (or `APPLICABLE` for the in-scope part only) with a reason that cites the exclusion; do not mark them `CLARIFY` and do not ask "why" merely because something was excluded. An explicit narrowing of the provider's own earlier statement is their resolution of it, not a contradiction. Ask for a reason, record a `DEFERRED` row (reason, risk, owner, acceptor) or open a conflict (section 6) only if a test is met: (1) X is an Approved contract, a mandatory security/accessibility obligation or an invariant safety requirement; (2) the exclusion leaves an in-scope requirement unsatisfiable or contradicts something the provider has not resolved; (3) this feature changes the behavior of X or depends on it (excluded is not the same as untouched); (4) the provider or the sources name a concrete risk to users, data or compatibility in X.
- **Planning notes.** A technical question whose answer would not change what is being agreed or how acceptance is judged (algorithm, internal structure, scheduling choice) is not an Open Decision. List it under *Planning notes* in the spec for G2. Anything that changes behavior, scope, defaults, compatibility, a measurable target or the test oracle is not a planning note.
- **State each behavior once.** One behavior, one requirement ID. If an FR and an NFR (or two FRs) have the same trigger and outcome, keep one, make the other a reference to it or remove it, and record the removal in the Clarifications log. Keep two only when each adds something the other lacks (an FR for the behavior, an NFR for a measurable quality of it) and say what.
- Observability is never silently dropped. "No new instrumentation required" is a valid recorded answer; no answer is not.
- A dimension is only `APPLICABLE` once requirements exist. Marking it without FR/NFR/AC refs is a FAIL in the checklist.
- iOS-only: if a feature mentions Android/Web, record the platform as excluded or as a provider-owned scope expansion; never infer parity.

## 2. Dimensions

| ID | Dimension | What to investigate (when relevant) |
|---|---|---|
| D01 | **Purpose, domain, actors** | The problem and desired outcome in plain words; observed behavior vs requested behavior; who is affected (library consumer developer, end user of an app built on Riff, maintainer); business rules, permissions, invariants; success and failure outcomes. |
| D02 | **Functional paths** | Happy path; empty/loading/error states; boundary values; duplicates; reorder; reentrancy; partial completion; rollback/cancel; state transitions and their triggers; user-visible feedback. |
| D03 | **Data and API** | Data ownership, freshness, **identity/keys**, consistency between updates, pagination, ordering, versioning, public API and contract shape, schema/codegen parity, compatibility and defaults, retries/idempotency. |
| D04 | **Screen adaptability** | Small/large screens, tablets, foldables and hinge/posture transitions, multi-window/split-screen, orientation changes, safe areas/insets, cutouts, dynamic viewport size, keyboard/IME. |
| D05 | **Localization and accessibility** | RTL and mixed-direction content, long translations, dynamic type / font scaling, screen readers, focus and keyboard navigation, contrast, reduced motion, large targets, semantic order. |
| D06 | **Interaction** | Gestures and gesture conflicts, nested scrolling, animation and its cancellation, momentum/overscroll, pointer/keyboard interaction where applicable, touch during layout or data updates. |
| D07 | **Lifecycle and recovery** | Foreground/background, view recreation, unmount/remount, navigation away/back, app/process termination and restoration, memory pressure and OS eviction, configuration changes, state reconstruction, stale callbacks. For Riff: React component lifecycle vs Fabric view lifecycle vs UIKit view lifecycle. |
| D08 | **Concurrency and ownership** | Execution threads/queues (JS, main/UI, background layout), thread confinement, synchronization and locks, reentrancy, cancellation and callback races, ordering, lifetimes, retained resources, JSI/Fabric/C++ boundary ownership, thread-assert diagnostic points and debug-vs-release differences. |
| D09 | **Failure and error model** | Expected failures vs programming errors; debug-only assertions vs runtime reporting; typed error categories; return/error propagation; when to throw or reject; recoverable fallback; retries/backoff; JS/native boundary behavior (no assumption that exceptions cross it); crash policy. |
| D10 | **Network, storage, offline** | Offline/poor connectivity, timeouts, partial responses, cache invalidation, disk pressure, persistence/migration, reconnection, conflict handling. Often `NOT_APPLICABLE` for a UI library; say why. |
| D11 | **Performance and resources** | Response/load time, frame smoothness, CPU, memory and allocations, JS work, view count, cold/warm behavior, low-end devices, energy impact. Measurable budgets and benchmark setup. **Do not invent numbers:** if no budget exists, it is an Open Decision. |
| D12 | **Logging, telemetry, operability** | What must be diagnosable; log/trace/event taxonomy and levels; correlation IDs; latency/error/health metrics; debug vs production; sampling, runtime overhead, cardinality, privacy and retention; observability tests; rollout/rollback signals. |
| D13 | **Security, privacy, compliance** | Sensitive data, permissions, PII/secret redaction in logs and telemetry, authorization, trust boundaries (including JS-supplied data reaching native code), consent, dependency/supply-chain risk. |
| D14 | **Compatibility and rollout** | Supported platforms and minimum versions, RN/Fabric/Hermes compatibility, backward API and default behavior, migration, feature flags, gradual rollout, safe fallback and recovery, release/revert path. |
| D15 | **Verification strategy** | Requirement-to-test links; UT, IT, contract, manual/UAT, E2E, device/runtime, accessibility, performance, failure injection, observability checks; test data, **oracle**, devices and environments; planned/blocked/deferred status. |

### Riff list-engine addendum

For `collection-view` features, consider explicitly whether relevant (mark each relevant / not relevant with a reason):

- Layout type (vertical/other), item measurement vs estimated dimensions, async size corrections, viewport/container resize, content inset changes.
- Recycling/slot identity vs item identity and React-local state; stable keys, reindex, insert/remove/move, pool behavior, window/overscan boundaries.
- Scroll anchoring and MVC on mutations and size changes; disabled/omitted/true defaults; imperative scroll APIs; sticky headers and gesture contention.
- JS → JSI → C++ → Fabric/ShadowNode → UIKit data flow; scheduling and main-thread boundaries; readiness before RN state connects.
- Platform support: iOS shipping; Android/Web only if specifically in scope, with the exclusion recorded, not parity assumed.
- Existing performance/validation statements are historical or unverified where documented; a static trace is not runtime proof.

### Requirements gap sweep (Specify and Clarify, every feature)

The dimensions say where to look; this sweep says what usually goes missing. Before a spec is READY, and again in every Clarify session, ask each question below of the actual request. For each one that applies, the spec states the intended behavior with a `PROVIDER` or `APPROVED` source, or records an Open Decision. Where it does not apply, say why in the Readiness row. Do not ask every question of the provider: look it up first (sources in section 3), and ask only what the sources cannot settle.

1. **Resource and instance identity.** Which instance, owner or scope does the request act on? How is it named or selected, and who supplies the identifier? What if two exist, or none?
2. **Selection and lookup behavior.** What is returned when the key is missing, unknown, stale or ambiguous? Is there a fallback, and does the provider want it?
3. **Optional, omitted, default and invalid inputs.** What does each optional input mean when omitted? Who decides the default? What happens on a wrong type, range or state? Does an existing default already apply, and is it live (section 3)?
4. **Empty and duplicate states.** Nothing there yet, nothing left, more than one of the same thing.
5. **Initialization, ownership, lifecycle and state transitions.** When does the thing exist, who owns it, what ends it, what happens before first use, after a reset, during a change.
6. **Concurrency and operating conditions.** Which threads or callers, in what order, with what staleness allowed; load, size, build type and platform limits that change the answer.
7. **Existing behavior and compatibility.** What the system does today for this case (read it, label it), what callers depend on, what must not change.
8. **Failure behavior and observable acceptance.** What the caller sees when it fails, and for every behavior an acceptance criterion with a named oracle.

Findings are persisted, not conversational: a settled answer goes into the requirement text, a Clarifications bullet and the checklist; an unsettled behavior question is an Open Decision; a fact about current behavior goes into *Current Behavior* with its label; a technical question that would not change intent or acceptance is a Planning note. Nothing important may exist only in a transcript.

## 3. Knowledge-source protocol

Before stating a fact or recommending an answer, consult what the question needs, in this order, and stop when it is answered. **Do not load the whole KB.**

1. The requirement provider's own description (the intent, in their words).
2. Approved project contracts and decisions (`docs/adr/`, `docs/engineering/policy-decisions.md`, approved items in `docs/BACKLOG.md`; read-only).
3. Architecture KB: `docs/architecture/INDEX.md`, then only the relevant HLD/LLD entries (`KB-nnn`, `CF-nnn`, `COQ-nn`).
4. `docs/engineering/constraints.md` and conventions, **respecting approval status** (`CS-*` standards are proposed unless the maintainer approved them).
5. Source and tests for current behavior, only as the phase allows (below). Re-read spans changed after `926d3d0` (`git diff --stat 926d3d0 -- <files>`).
6. Authoritative external documentation (React Native/Fabric, Apple UIKit, etc.) when a platform contract matters. Name the document and version.
7. General engineering knowledge, only to **surface** risks and options to ask about. It is never a source of project facts.

Label every non-trivial claim written into a spec or question with exactly one of:

| Label | Meaning |
|---|---|
| `SRC` | Verified by reading the **executable** source yourself (the declaration default, the branch that applies it, the function body), at a named revision (`file:lines @ sha`). Says what the code *does*, not what it should do. Comments, docstrings, README text and KB entries are not `SRC`: they can be stale (example: a prop's doc comment states a default that the code's parameter default contradicts). |
| `DOC` | Stated by a comment, docstring, README or KB entry that you did not verify in executable code. A pointer, not proof; say what would verify it. |
| `TEST` | Test or runtime observed. State what actually ran. KB entries are *not* TEST. |
| `PROVIDER` | A statement by the requirements provider (name, date, question id). The only source of new intent, but not an approved contract: it can conflict with `APPROVED` sources. |
| `APPROVED` | An approved requirement, contract or decision (cite ID). |
| `EXT-DOC` | Documented external contract (cite document/version). |
| `REC` | Engineering recommendation by the agent. Never a requirement until the provider decides. |
| `ASSUMED` | Not verified; state who must confirm. |
| `OPEN` | Unresolved; has an Open Decision. |

**Evidence versus authority.** Labels say where a claim came from. They do not say whether a decision is accepted. Record both when a rule or contract is cited:

| Authority | Meaning | Where it is stated |
|---|---|---|
| Approved | A maintainer decision or accepted contract (ADR `accepted`, backlog decision, a constraint recording a maintainer decision with its date, an `APPROVED_*` policy state) | cite the ID and date |
| Proposed | Written down but not accepted: `constraints.md` rows without a recorded maintainer decision, `CS-*` rules (`PROPOSED`), `PD-*` entries marked `DIRECTION`/`PREFERRED DESIGN` whose rule text is not accepted, KB claims | say "proposed" and what is pending |
| Unconfirmed | Status cannot be established from the sources | say so; ask the developer, do not guess |

Use the status the source itself states. Do not upgrade a proposed rule to approved, do not downgrade an approved decision because the document that records it is still proposed (say which part is approved), and do not treat source behavior as a contract: code shows what is, not what was decided. Never write that something violates an "approved contract" unless the authority is Approved.

**Source inspection depends on the phase.** The KB is the primary interface; it tells you where to look and is not proof of current behavior.
- `speckit-specify` is KB-first. Use the request, KB, constraints, standards, recorded decisions and backlog context. Do not investigate design. Read source narrowly when the request cannot be understood without it: whether an API, prop, mechanism or identifier exists, what its declared default is, and which existing mechanism the request refers to or would build on. Unread KB claims are `DOC`.
- `speckit-clarify` is an **independent critical reviewer** of the requirements, not a processor of the Open Decisions Specify left. It runs the gap sweep itself and may read source and tests as far as it needs to understand or challenge a requirements question: follow references (callers, registrations, bindings, configuration) until the evidence is enough, then stop. It reads to find what the requirement must say, not to design the solution. Typical triggers: the question depends on the current behavior, default, identity or selection of an interface or resource; KB evidence is unverified, contradicted or outdated; two sources disagree; a recommendation depends on behavior no reliable evidence establishes; the spec relies on an assumption about what an existing mechanism does. Record what it read, what it did not read and what the evidence shows.
- Detailed investigation (algorithms, scheduling, performance, alternatives, migration) belongs to planning (G2). If planning shows an approved requirement's intent, scope or acceptance criteria must change, update the spec and bring the affected requirement back to G1. Implementation-only changes do not reopen G1.

When you do read source: label `SRC` only for executable code (a default comes from the declaration, not its doc comment), cite `file:lines @ <short sha>` (`git rev-parse --short HEAD`), and re-read spans changed after `926d3d0`. Comments, docstrings and README text stay `DOC`; if a comment and the code disagree, record both and the drift (candidate `DD-nn`; do not fix it). If you could not read it, write "not verified: <reason>" and keep the claim at `DOC` or `ASSUMED`. Never present an `APPROVED` contract as observed behavior or the reverse.

Rules:
- **Scope each evidence claim to what was read, and keep it consistent.** If a claim spans layers (for example a JS wrapper and the native path behind it), label each layer separately: "`SRC` JS wrapper `file:lines @ sha`; native implementation not inspected (`DOC`/`ASSUMED`)". Never write that a method was "inspected" in one place and "not checked" in another: say which part was read. Before saving, search your own spec and checklist for "not verified/not checked/not inspected" and confirm no `SRC` row contradicts it.
- **Do not invent behavior from names, declarations, comments, legacy mechanisms or unverified knowledge.** That a class, function, flag, comment or registry entry exists does not show it is used, relevant or intended. A claim that something is used, unused, the default or the source of truth needs callers or data flow (`SRC`) or is labelled `DOC`/`ASSUMED`. Before the spec builds on an existing mechanism, establish whether it sits on the path the request concerns.
- **Use only the labels above.** Your own interpretation offered for the provider to confirm is `REC`. A working assumption is `ASSUMED` and appears in *Assumptions* as UNCONFIRMED with who confirms it. Do not invent other labels (for example "agent reading").
- **A material assumption is not a parked assumption.** If being wrong would change intended behavior, scope, a default, compatibility, acceptance or the oracle, it is not left as UNCONFIRMED: ask the provider, or record an Open Decision. UNCONFIRMED assumptions may remain only when being wrong would not change any of those; say why. Every UNCONFIRMED assumption and every `REC` the spec relies on is listed in the G1 Record's *Awaiting G1 confirmation* line, which the approval gate shows to the approver.
- **Requirement intent is never inferred from implementation alone.** Current behavior (`SRC`/`TEST`) goes in *Current Behavior*, not in an FR. An FR needs a provider answer or an `APPROVED` source.
- When evidence is missing or stale, say so ("not verified", "KB written against `926d3d0`"). Do not fill the gap with a plausible guess.
- Uncertain architectural recommendations are stated as `REC` with confidence and what would change them. They are not stated as facts.

## 4. Questioning and recommendation protocol

Audience: an engineer or PM who may not know this subsystem. Follow the [writing standard](ADLC.md#writing-standard-for-sdd-artifacts): plain, direct language; define a technical term in the same sentence it appears.

**Which questions, in what order**
- Ask the question whose answer most changes acceptance behavior, platform scope, user-visible failure, compatibility, safety or the test oracle. Ask those first.
- Do not walk the rubric top to bottom. Do not ask what an approved decision or the provider's own text already answers: read first, then ask.
- One question at a time. Fewer, better questions.

**Shape of an important question**
1. **Where we are**: the problem in plain language (1–3 sentences), labelling evidence (`SRC`, etc.).
2. **Question**: one clear interrogative ending in `?`, with its `OD-nnn` id after the `?`.
3. **Why it matters**: what changes in acceptance, scope, risk or testing depending on the answer.
4. **Options**: neutral and meaningfully different, each with what it means and its trade-off. Include "something else". Present in a neutral order; do not put a favored option first, mark it, or phrase one more attractively.
5. **Engineering note**. When verified evidence (`SRC`/`TEST`, an `APPROVED` decision, or an `EXT-DOC` contract) makes one option better supported, give a recommendation here; do not default to "no recommendation" when evidence exists. Only if no evidence justifies one, or the question is pure product intent, write "No recommendation: <why>". The note is a `REC`: never record it as a requirement or call it approved. It states: the recommendation, its **basis** (source label + reference), **confidence** (High/Medium/Low) and what is unverified. It comes *after* the options.
6. The provider decides. Free-text answers are welcome; there is no word limit on answers. A provider may accept the note ("go with your note"); record it as *provider accepted agent recommendation*.

**After every answer**
- Check it against all earlier answers, the FR/NFR/AC text and existing contracts and constraints. If it contradicts an earlier answer, stop, show both statements plainly and ask which holds. If it conflicts with an existing rule, handle it as in section 6. Do not silently pick a side.
- Record the answer with label `PROVIDER` (name or role, date, question id). `PROVIDER` is not `APPROVED`: a provider's answer records a choice; approval of the spec (G1) is a separate human act, and a provider's preference does not by itself override an approved contract (section 6).
- Record it: Clarifications log, the affected FR/NFR/AC/Scope/Readiness rows, and the Open Decision's status and answer/answerer/date.

**Rationale quality.** A rationale for an exception, a deferral, a scope cut or an API/behavior choice must say what consumer need, risk or trade-off it serves. A bare preference or convenience ("because I want to test it", "just to try", "for now") is recorded verbatim as stated but is not a sufficient justification for production API or behavior. Do not reject it and do not decide for the developer. Ask one follow-up: what need or risk does this serve, and would a narrower form serve it (a test-only or debug-only seam, an opt-in, a deferral with owner and acceptor)? Until a sufficient rationale or a narrower form is recorded, the item stays `OPEN` (rationale insufficient); a purely personal-test reason may justify a test-only or debug-only scope, not a public default.

**Scope reductions**: if the provider asks for a simpler scope or to skip something, follow the rule in section 1 (record the request, run the risk tests, classify as an ordinary exclusion, a deferral with owner, or a contract conflict); record any exclusion explicitly.

**Per-invocation limits**: the upstream `clarify` limit of 5 questions per invocation still applies. Unresolved consequential items stay `OPEN` and are reported as G1 blockers; the agent recommends running `/speckit-clarify` again. It never pretends the spec is complete.

## 5. Generated feature requirements checklist (G1 evidence)

`specs/<feature>/checklists/requirements.md` is created by `speckit-specify` and reassessed by `speckit-clarify`. It answers one question: **does `spec.md`, as written now, meet the criteria for G1 review?** It is not the post-plan `speckit-checklist` output, and it is never approval.

**Division of labor.** `spec.md` holds requirements, evidence, Open Decisions, conflicts and their history. The checklist holds short yes/no checks. It does not repeat gaps, evidence narratives, decision histories or Open Decision text; those stay in the spec.

**Item format** (nothing else on the line): `- [ ] CHK004 <one condition, stated as a fact that is true or false>. (D11, NFR-001, OD-003)`. Refs are the dimension and the spec IDs the reviewer should look at.

**Atomic.** Each item tests one condition. Do not join two conditions with "or"/"and". "Targets are defined or recorded as Open Decisions" is two conditions and an Open Decision satisfies neither.

**Pass rule (one rule for every item).** Finding a gap is not resolving it.
- `[x]` only when the current spec text satisfies the condition. Read the content: a heading or a filled cell is not evidence.
- A permitted deferral satisfies a condition only when the spec's *Accepted Risks and Deferrals* row records reason, risk, owner and who accepted it (the provider or developer, from an answer; never the agent).
- `[ ]` when information or a consequential decision is still missing. An Open Decision records that the gap is known; the item stays `[ ]` until it is answered or accepted as a deferral.
- Never tick an item to reach a count, rewrite the spec to turn an item green, or invent a decision to close a gap.

**Proportional, from one common standard.** All 15 dimensions are assessed in the spec's Readiness table; the checklist does not need one item per dimension. Build the list from the baseline below, then add the conditional items for dimensions the Readiness table marks `APPLICABLE`, worded for this feature. Leave out items for dimensions that are `NOT_APPLICABLE` (their reason is in the spec). Do not pad, and do not add a catalog of checks the feature does not need.

| Baseline (always) | Condition checked |
|---|---|
| Readiness | Every dimension has a state and a feature-specific reason (D01-D15) · every `APPLICABLE` row cites existing FR/NFR/AC IDs · every `NOT_APPLICABLE`/`DEFERRED` row has its reason (and risk and owner when `DEFERRED`) · no row is still `CLARIFY` |
| Intent | Observed problem and requested behavior are separate · affected actors are named · every FR has actor, trigger and outcome · every FR traces to a `PROVIDER` or `APPROVED` source · no two requirements state the same behavior |
| Acceptance | Every FR/NFR has at least one AC · every AC is observable with a named oracle |
| Scope | In and out of scope are explicit · each exclusion is recorded as a provider decision · each exclusion that meets a risk test (section 1) is a deferral with reason, risk, owner and acceptor · platform scope is explicit (iOS only; no Android/Web assumed) |
| Open items | No Open Decision is `OPEN` (answered, or an accepted deferral) · no `[NEEDS CLARIFICATION]` marker remains outside accepted deferrals · each assumption names who confirms it · no behavior-affecting assumption is parked as UNCONFIRMED (it is answered or an Open Decision) |
| Gap sweep | Each applicable sweep question (identity, selection, optional/omitted/default/invalid inputs, empty and duplicate states, lifecycle, concurrency, existing behavior, failure behavior) is answered by a requirement or an Open Decision · no claim about existing behavior rests only on a name, declaration or comment |
| Contracts | Every active conflict with an existing contract or constraint is recorded (section 6) · each active conflict has a developer-chosen resolution and a sufficient rationale · no obligation is recorded as a conflict |

| Conditional (when the dimension is `APPLICABLE`) | Example condition |
|---|---|
| D02 functional paths | Boundary, empty, duplicate and error cases are specified |
| D03 / D14 data, API, compatibility | Defaults and compatibility behavior are specified |
| D05-D09 accessibility, interaction, lifecycle, ownership, errors | The behavior for that dimension is specified (one item per applicable dimension) |
| D11 performance | A measurable target exists (a separate item from the NFR existing) |
| D12 diagnostics | Diagnosability need is stated, including a confirmed "no new instrumentation" with reason |
| D15 verification | The oracle and verification layer for each AC are identified |

Each part of a baseline row separated by `·` is its own item. Leave out the items that cannot apply: the "conflict has a developer-chosen resolution" item when no active conflict is recorded, the assumptions item when there are no assumptions. A small bug fix usually yields a short list (reproduction and expected behavior, edge cases, regression oracle). A performance or public API change adds target, compatibility, default and migration items. Both use this same standard.

**File layout.**

```markdown
# Requirements Checklist: [FEATURE NAME]

**Spec**: [spec.md](../spec.md) | **Assessed**: [DATE] by speckit-specify | speckit-clarify (session [n])
**Marking**: `[x]` = the current spec satisfies the condition. `[ ]` = it does not yet. Evidence for G1 review, not approval.

## Checks
- [x] CHK001 All 15 dimensions have a state and a feature-specific reason. (D01-D15)
- [ ] CHK002 Applicable performance targets are measurable. (D11, NFR-001, OD-003)

## Summary
- **Passing**: 1/2 | **Readiness**: NOT READY
- **Open blockers**: [CHK IDs unchecked; OPEN OD IDs; OPEN conflicts]
- **Awaiting G1 confirmation**: [CON IDs the developer decided but G1 has not confirmed]
```

**Updating it (`speckit-clarify`).** After saving the spec: re-read every item against the current spec; set the box; correct refs that changed (renamed, removed or superseded IDs, with the reason in the spec, not here); drop an item that no longer applies and add one only when the changed requirements create a new condition; keep CHK IDs of untouched items; run a duplicate scan: state each FR/NFR as trigger and outcome, compare every pair (not only the ones an item cites or the ones you edited), and merge any pair with the same trigger and outcome (section 1, *State each behavior once*; log the merge in Clarifications, keep the surviving ID, leave no dangling reference); recompute the summary, the date and the G1 record. **Count the `[x]` and total checkbox lines after editing; never carry over the previous summary's numbers** (it may be stale). No second copy of the spec or the checklist.

**Readiness result** (in the checklist summary and the spec's G1 Record): `NOT READY` if any item is `[ ]`, any Open Decision is `OPEN`, or any conflict is `OPEN` (`WITHDRAWN` conflicts do not count). `READY FOR G1 REVIEW` only when none remain. Decided conflicts and accepted deferrals are listed under *Awaiting G1 confirmation*: they do not block review, and **G1 approval is a human decision the agent never records.**

## 6. Conflicts with existing contracts

A *material conflict* is a requirement (or, later, a proposed design) that contradicts an existing rule: a constraint, ADR, approved decision, `PD-*` direction, proposed standard or KB contract. Handle it with the developer operating the workflow. There is no separate SME, architect or owner approval step, and the agent never invents approvers.

**Conflict or obligation?** Test: *can the requirement be delivered exactly as written while obeying the rule?* If no, it is a contradiction: a Contract Conflict. If yes, but obeying the rule adds work, review or documentation (an API review, a migration note, an extra test, a KB update), it is an **obligation**, not a conflict. Obligations are not G1 blockers and do not get a `CON` row. Record them under *Planning notes* (prefix `Obligation:`) for G2. If meeting the obligation changes behavior, defaults, compatibility or acceptance (for example a migration path consumers must be told about), then that content is a requirement: write the FR/NFR and, if its value is unknown, an Open Decision. A provider's request to "do whatever the rules require" is recorded as a `PROVIDER` statement; it does not turn process work (approval, review, documentation) into a functional requirement on a person. Only the product behavior that results (for example what happens to existing callers) becomes an FR/NFR. **Re-run the test after every answer that changes the requirement.** An `Obligation:` note that the changed requirement can no longer satisfy (for example a rule against a silent default, after the provider chooses a silent default) becomes a Contract Conflict and goes through steps 1-6; a conflict the changed requirement no longer triggers becomes `WITHDRAWN` (step 7). When it is unclear whether a rule contradicts or only obliges, say which and ask the developer once; do not default to a conflict.

1. **Identify and cite.** Name the new requirement and the existing rule (ID and source).
2. **Authority.** State whether the rule is Approved, Proposed or Unconfirmed (section 3). Say what is approved when only part of a document is.
3. **Explain in plain language**: what each side would force, and what changes in acceptance behavior, compatibility or risk.
4. **Ask the developer about the rule itself**, with neutral options that include: retain the rule and change the requirement; make an explicit exception for this feature; amend the rule; supersede the rule. For an Approved rule, deviating needs an explicit exception decision. For a Proposed rule, the question is whether to retain, amend or supersede the proposed direction. Both are material and both are asked. Do not hide the rule inside design options (for example "a singleton or a provider"): the developer must be able to see and choose what happens to the rule. Never describe a Proposed rule as approved, and do not skip a Proposed rule because it is only proposed.
5. **Record** in the spec's *Contract Conflicts* table: the requirement, the rule and its authority, the conflict in one line, the options, the developer's choice and rationale (`PROVIDER`), the status, and whether the KB or an ADR needs updating. Keep the matching Open Decision until it is decided. Evaluate the rationale (section 4, *Rationale quality*) before marking `DECIDED`.
6. **Status**: `OPEN` (no developer choice yet, or the rationale is insufficient) → `DECIDED` (the developer chose and gave a sufficient rationale; G1 confirmation pending). Only a human at the gate marks it `G1-CONFIRMED`; the agent never does. A `DECIDED` conflict is a decision awaiting confirmation, not missing information.
7. **Resolved by a later answer.** When a later answer changes the requirement so that it no longer contradicts the rule (or withdraws an exception), set the row to `WITHDRAWN`, keep it, and add one line: what changed, the answer that changed it, and that the *current* requirement complies. A `WITHDRAWN` row is history: it is not active, does not block G1, is not listed under *Awaiting G1 confirmation*, and the spec's current text (Scope, FRs, Readiness, Open Decisions, G1 Record) must not say the requirement violates the rule. A conflict cited by any later text must be an active one.

Timing. A conflict about *what behavior the feature must deliver* is decided during requirements and explicitly confirmed at G1. A conflict that only arises from a *proposed technical solution* is a planning concern for G2: note it under *Planning notes*, do not force a design decision now. A material conflict found after a gate is not implemented silently: the affected artifact goes back to the gate.

Handoff (M1 documents it; nothing is automated). The *Contract Conflicts* table and *Clarifications* log stay in the feature's `spec.md`, so the planner (M2) and the PR reviewer can see each deviation and each "KB/ADR update needed" flag. The KB or ADR is updated by the owning change, not by `specify`/`clarify`.

## 7. G1 acceptance rubric

- All applicable dimensions assessed; functional expectations observable and testable.
- No ambiguous acceptance criteria, undefined defaults or silent architectural decisions.
- Clear target platforms/environments, including explicit exclusions; every active contract conflict decided by the developer (with a sufficient rationale) and listed for explicit G1 confirmation; no obligation presented as a conflict; no behavior stated twice.
- Error, threading/lifecycle, logging/telemetry, nonfunctional and compatibility implications recorded or explicitly not applicable.
- Approval names the requirements owner and records unresolved items as deferred with justification.

**Example (illustrative only, not a decision):** for B1.15, ask whether `maintainVisibleContentPosition` omitted/false disables *both* mutation and size-change anchoring; what is expected during container resize, insert/remove, manual scroll and recycling; and what the platform-specific verification oracle is. Current C++ behavior does not determine intended behavior; use the separately approved B1.15 decision.
