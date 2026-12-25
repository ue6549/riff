# Feature Specification: [FEATURE NAME]

<!-- Writing: follow docs/adlc/ADLC.md#writing-standard-for-sdd-artifacts (plain active English, readable text next to every ID). -->

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft (gate state lives only in the G1 Record below)

**Input**: User description: "$ARGUMENTS"

**Backlog ID**: [e.g. B1.16, or NONE]. `docs/BACKLOG.md` stays canonical; do not change its status or priority from here.

**Requirements provider (the human who decides intent and reviews G1)**: [name, or UNASSIGNED]

**Requirements checklist**: [checklists/requirements.md] (short yes/no checks; G1 evidence, not approval)

<!--
  RIFF OVERRIDE of the Spec Kit core spec-template (project-local, .specify/templates/overrides/).
  Persona: requirements analyst defining what must be delivered.
  Lifecycle: docs/adlc/ADLC.md. Completeness rubric, evidence labels and questioning protocol: docs/adlc/requirements-readiness.md.
  Rules for the agent:
  - Requirements only: behavior, scope, scenarios, acceptance. No design, no solution selection.
  - Current behavior (source/KB) is EVIDENCE, labelled with KB/CF IDs and source spans. It is not the intended contract.
  - Intended behavior comes only from the requirements provider or approved decisions/contracts. Never invent product decisions.
    Unanswered consequential questions go in the Open Decisions table, not in FR/AC text.
  - iOS is the only supported native target. Do not assume Android/Web.
  - Every Readiness dimension needs an applicability decision and reason. Do not demand answers for irrelevant ones.
  - This spec holds the reasoning (evidence, decisions, gaps, conflicts). checklists/requirements.md holds only short yes/no checks about it.
  - There is no cap on Open Decisions. Never close one with a "reasonable default" for a consequential behavior or number.
  - Keep this document readable: detailed assessment criteria live in the rubric, not here.
-->

## Problem and Intent

**Provider's request (verbatim or close paraphrase)**: [the objective in the provider's own terms]

**Observed problem** *(what is reported as happening; cite how it was observed, or "not reproduced")*: [...]

**Requested behavior** *(what the provider wants; no solution design)*: [...]

**Plain-language summary**: [2-3 sentences an engineer new to this subsystem could follow; define technical terms]

## Clarifications

<!-- Maintained by /speckit-clarify: one `### Session YYYY-MM-DD` per day, one bullet per accepted answer:
     `- Q: ... -> A: ... (OD-nnn; answered by <provider>; basis: <label + ref>)`. For each planning question (RF-nn) also add the line
     `- RF-nn answered: <answer, or where the spec answers it>` (the same for a `TF-nn` from tasks.md or an `AF-nn` from analysis.md). Leave empty until a session runs. -->

## Current Behavior (Evidence, Not Intent)

<!-- Facts from source/KB with IDs and spans, each labelled FACT / RISK / OPEN per docs/engineering/constraints.md.
     State the revision the evidence was read at. Mark anything not runtime-verified. -->

| Observation | Label (SRC / TEST / EXT-DOC / DOC) | Source / KB ID | Revision | Verified at runtime? |
|---|---|---|---|---|
| [fact] | [SRC] | [file:lines or KB-nnn/CF-nnn] | [sha] | [no / yes, how] |

## Scope

- **In scope**: [...]
- **Out of scope / exclusions**: [each recorded as the provider's decision (their words, date); add reason, risk, owner and acceptor only when a risk test in rubric section 1 is met. Optional platforms/features only; a mandatory approved contract needs a formal exception, not a casual exclusion]
- **Platforms**: iOS [versions per constraints.md #6]; Android/Web: [excluded, not assumed]

## User Scenarios & Testing *(mandatory)*

<!--
  Prioritized user journeys (P1 most important), each INDEPENDENTLY TESTABLE.
  "User" may be a library consumer (developer) or an end user of an app built on Riff; name the actor.
-->

### User Story 1 - [Brief Title] (Priority: P1)

**Actor / trigger / outcome**: [...]

**Why this priority**: [...]

**Independent Test**: [...]

**Acceptance Scenarios** (stable IDs; each observable and testable):

1. **AC-001** (covers FR-001): **Given** [state], **When** [action], **Then** [observable outcome]
2. **AC-002** (covers FR-002): **Given** [state], **When** [action], **Then** [observable outcome]

---

[Add stories as needed, each with a priority.]

### Edge Cases

- [boundary, duplicate, reorder, reentrancy, partial completion, cancel, stale callback: each tied to an FR/AC or an Open Decision]

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: [Actor] MUST [observable behavior]. *(Intent source: PROVIDER answer / APPROVED decision ID. Never "current behavior" or an agent recommendation.)*
- **FR-002**: [...]

*Unresolved intent:* **FR-00N**: [...] [NEEDS CLARIFICATION: question]. Also add a row to Open Decisions.

### Non-Functional Requirements

- **NFR-001**: [measurable performance/memory/threading/diagnostics requirement, or "no new requirement: reason"]

### Key Entities *(include if feature involves data)*

- **[Entity]**: [meaning, identity rules, ownership. No implementation]

## Requirements Readiness Assessment *(mandatory, G1 input)*

<!-- One row per dimension. Applicability: APPLICABLE | NOT_APPLICABLE | DEFERRED | CLARIFY.
     APPLICABLE rows MUST cite FR/NFR/AC IDs (an FR/NFR with a [NEEDS CLARIFICATION] marker counts: the dimension applies, the value is missing).
     NOT_APPLICABLE rows give a feature-specific reason; DEFERRED rows give reason, risk and owner.
     CLARIFY means "unknown whether this dimension applies": it needs an OD and blocks G1. Do not use it for a known-applicable dimension with a missing value.
     Rank candidate questions by impact on acceptance behavior, platform scope,
     user-visible failure, compatibility/safety and the test oracle; ask only a few at a time.
     Observability is never silently dropped: "no new instrumentation required" is a valid recorded answer. -->

| ID | Dimension | Applicability | Reason / decision | FR / NFR / AC refs or deferral owner+risk |
|---|---|---|---|---|
| D01 | Purpose, domain, actors | | | |
| D02 | Functional paths (edge, reorder, reentrancy, rollback) | | | |
| D03 | Data and API (identity/keys, ordering, compatibility, defaults, codegen parity) | | | |
| D04 | Screen adaptability (sizes, tablets, foldables, orientation, multi-window, insets, keyboard) | | | |
| D05 | Localization and accessibility (RTL, dynamic type, screen reader, reduced motion) | | | |
| D06 | Interaction (gestures, nested scroll, cancellation, touch during layout updates) | | | |
| D07 | Lifecycle and recovery (background, unmount/remount, process death, memory pressure, stale callbacks) | | | |
| D08 | Concurrency and ownership (threads/queues, locks, races, lifetimes, assertions) | | | |
| D09 | Failure and error model (expected vs programming errors, typed errors, JS/native boundary) | | | |
| D10 | Network, storage, offline | | | |
| D11 | Performance and resources (latency, frames, CPU, memory, energy; measurable budgets) | | | |
| D12 | Logging, telemetry, operability | | | |
| D13 | Security, privacy, compliance | | | |
| D14 | Compatibility and rollout (RN/Fabric/Hermes, API behavior, flags, fallback, revert) | | | |
| D15 | Verification strategy (oracles, layers, test data, planned/blocked/deferred) | | | |

### Riff list-engine addendum *(consider; mark each relevant / not relevant with reason)*

- Layout type and measurement (estimated vs measured, async size corrections, container/inset changes): [ ]
- Recycling and slot identity vs item identity, React-local state, stable keys, reindex/insert/remove/move, pool, window/overscan: [ ]
- Scroll anchoring and MVC (mutation and size-change; omitted/false/true defaults), imperative scroll APIs, sticky headers, gesture contention: [ ]
- JS → JSI → C++ → Fabric/ShadowNode → UIKit data flow, scheduling, main-thread boundaries, readiness before RN state connects: [ ]
- Existing performance/validation statements are historical or unverified; a static trace is not runtime proof: [ ]

## Contract Conflicts *(only when a requirement conflicts with an existing rule; otherwise write "none found" and what was checked)*

<!-- Rubric section 6. The developer operating the workflow decides; the agent never records approval. Status: OPEN | DECIDED (G1 confirmation pending) | WITHDRAWN (a later answer removed the contradiction; keep the row as history and say the current requirement complies). Contradiction only: a rule that merely adds work is an `Obligation:` Planning note.
     Authority of the existing rule: Approved | Proposed | Unconfirmed (say which part, cite ID). Link each row to its Open Decision. -->

| ID | New requirement | Existing rule (ID, authority) | Conflict (one line, plain language) | Options | Developer's choice and rationale (PROVIDER) | Status | KB / ADR update needed |
|---|---|---|---|---|---|---|---|
| CON-001 | | | | | | OPEN | |

## Open Decisions *(blocks G1 unless accepted as risk/deferral)*

| ID | Question | Why it matters (acceptance / scope / compat / safety / oracle) | Options and consequences | Status (OPEN / ANSWERED / ACCEPTED-DEFERRAL / WITHDRAWN) | Answer, answerer, date |
|---|---|---|---|---|---|
| OD-001 | | | | OPEN | |

## Planning notes *(not G1 blockers)*

<!-- Technical questions for G2 whose answers would not change what is agreed or how acceptance is judged. Rubric section 1.
     Anything that changes behavior, scope, defaults, compatibility, a measurable target or the oracle belongs in Open Decisions. -->

- [none yet] <!-- Use the prefix `Obligation:` for review/migration/test work a rule requires without contradicting the requirement. -->

## Accepted Risks and Deferrals

| ID | Item | Reason | Risk | Owner | Accepted by (provider/developer; not the agent) / date |
|---|---|---|---|---|---|

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: [Observable, measurable outcome; state measurement setup if performance-related. No invented numbers: use an Open Decision when the budget is unknown]

## Assumptions

- A-001 (`ASSUMED`): [the assumption]. Confirmed by [who, when] | UNCONFIRMED: [who must confirm, and why being wrong would not change behavior, scope, a default, compatibility or acceptance. If it would, this is an Open Decision, not an assumption]

## G1 Record

- **Readiness result**: [NOT READY | READY FOR G1 REVIEW]. Reasons: [...]
- **Requirements checklist**: [n/N items passing; unchecked CHK IDs]
- **Open blockers**: [OD IDs still OPEN; CON IDs still OPEN]
- **Awaiting G1 confirmation**: [CON IDs DECIDED; accepted deferrals; every UNCONFIRMED assumption (A-nn) and every REC the spec relies on; or none]
<!-- Script-checked against the artifacts. The agent assesses readiness; it never records approval. G1 approval is a native workflow gate and a git tag, not a field in this file. -->
