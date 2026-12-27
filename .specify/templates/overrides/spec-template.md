# Feature Specification: [FEATURE NAME]

<!-- Every section and field in this form always stays. If there is nothing to write, write `None`. Never delete one and never leave it blank.
     Label each claim with the rubric's labels (SRC, DOC, TEST, PROVIDER and so on: docs/adlc/requirements-readiness.md section 3). -->

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft (gate state lives only in the G1 Record below)

**Input**: User description: "$ARGUMENTS"

**Backlog ID**: [e.g. B1.16, or None]. `docs/BACKLOG.md` stays canonical; do not change its status or priority from here.

**Requirements provider (the human who decides intent and reviews G1)**: [name, or None]

**Requirements checklist**: [checklists/requirements.md] (short yes/no checks; G1 evidence, not approval)

## Problem and Intent

**Provider's request (verbatim or close paraphrase)**: [the objective in the provider's own terms]

**Observed problem** *(what is reported as happening; cite how it was observed, or "not reproduced")*: [...]

**Requested behavior** *(what the provider wants; no solution design)*: [...]

**Plain-language summary**: [2-3 sentences an engineer new to this subsystem could follow; define technical terms]

## Clarifications

<!-- Written by the Clarify stage: one `### Session YYYY-MM-DD` per day, one bullet per accepted answer:
     `- Q: ... -> A: ... (OD-nnn; answered by <provider>; basis: <label + ref>)`. For each planning question (RF-nn) also add the line
     `- RF-nn answered: <answer, or where the spec answers it>` (the same for a `TF-nn` from tasks.md or an `AF-nn` from analysis.md).
     Write `None` until a session runs. -->

## Current Behavior (Evidence, Not Intent)

<!-- What the code does today. It is evidence, not what is wanted. One row per fact. Give the short commit ID you read, and say what was not run. -->

| Observation | Label | Source / KB ID | Revision | Verified at runtime? |
|---|---|---|---|---|

## Scope

- **In scope**: [...]
- **Out of scope / exclusions**: [each as the provider's decision: their words and the date]
- **Platforms**: iOS [versions per constraints.md #6]; Android/Web: [excluded, not assumed]

## User Scenarios & Testing *(mandatory)*

<!-- Prioritized user journeys (P1 most important), each testable on its own. "User" may be a developer using the library or an end user of an
     app built on Riff; name which. -->

### User Story 1 - [Brief Title] (Priority: P1)

**Actor / trigger / outcome**: [...]

**Why this priority**: [...]

**Independent Test**: [...]

**Acceptance Scenarios** (stable IDs; each observable and testable):

1. **AC-001** (covers FR-001): **Given** [state], **When** [action], **Then** [observable outcome]

---

[Add stories as needed, each with a priority.]

### Edge Cases

- [boundary, duplicate, reorder, repeated or reentrant call, partial completion, cancel, late callback: each tied to an FR/AC or an Open Decision]

## Requirements *(mandatory)*

### Functional Requirements

<!-- A requirement with an open question carries the mark on its own line, with the Open Decision's ID: `[NEEDS CLARIFICATION: question, OD-001]`. -->

- **FR-001**: [Actor] MUST [observable behavior]. *(Source: the provider's answer or an approved decision ID.)*

### Non-Functional Requirements

- **NFR-001**: [measurable speed, memory, threading or diagnostics requirement]

### Key Entities

- **[Entity]**: [meaning, identity rules, ownership. No implementation]

## Requirements Readiness Assessment *(mandatory, G1 input)*

<!-- One row for each of the 11 areas of the question list. Keep the area IDs. Status: `covered` (name the FR, NFR or AC IDs), `open` (name the
     Open Decision OD-nnn) or `not applicable` (give the reason for this feature). `None` is not allowed in this table. -->

| Area | Status | Requirements, open decision or reason |
|---|---|---|
| purpose | | |
| behaviour | | |
| target | | |
| inputs | | |
| lifecycle | | |
| threads | | |
| interaction | | |
| failures | | |
| performance | | |
| compatibility | | |
| verification | | |

## Contract Conflicts

<!-- Only a real contradiction with an existing rule (rubric section 6). Status: OPEN | DECIDED (G1 confirmation pending) | G1-CONFIRMED (only a
     person) | WITHDRAWN. Unless OPEN, the choice column says what was chosen and why, or what changed. With no conflict, write `None` and one line
     on what was checked. -->

| ID | New requirement | Existing rule (ID, authority) | Conflict (one line, plain language) | Options | Developer's choice and rationale (PROVIDER) | Status | KB / ADR update needed |
|---|---|---|---|---|---|---|---|

## Open Decisions

<!-- One row per question for the provider. Status: OPEN | ANSWERED | ACCEPTED-DEFERRAL | WITHDRAWN. OPEN blocks G1. For ANSWERED or WITHDRAWN,
     the last column says what, who and when. -->

| ID | Question | Why it matters (acceptance / scope / compat / safety / oracle) | Options and consequences | Status | Answer, answerer, date |
|---|---|---|---|---|---|

## Planning notes

<!-- Technical questions for G2 that would not change what is agreed or how it is accepted. Use the prefix `Obligation:` for review, migration or
     test work that a rule adds without contradicting the requirement. -->

- [note]

## Accepted Risks and Deferrals

<!-- One row for each postponed decision. The ID column holds that Open Decision's ID. Only the provider or developer accepts, never the agent.
     Never make up a name or a date: without them the decision stays OPEN. Date as YYYY-MM-DD. -->

| ID | Item | Reason | Risk | Owner | Accepted by | Date |
|---|---|---|---|---|---|---|

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: [What a user or developer can observe. Numbers only from the provider or an approved decision; otherwise `target TBD` with its OD-nnn.]

## Assumptions

<!-- One line for every assumption, and every suggestion of yours, that the spec relies on. Plain words: the G1 approval screen shows each one.
     `- A-001 (`ASSUMED` or `REC`): <text>. If false: <what goes wrong>. Confirmed by <who, when> | UNCONFIRMED: <who must confirm>` -->

- [assumption]

## G1 Record

- **Readiness result**: [NOT READY | READY FOR G1 REVIEW]. Reasons: [...]
- **Open blockers**: [OD and CON IDs still OPEN, or exactly `none`]
- **Awaiting G1 confirmation**: [conflicts decided and postponed decisions, or None]

<!-- The script checks these against the spec. Approval is a workflow step and a git tag, never a line in this file. -->
