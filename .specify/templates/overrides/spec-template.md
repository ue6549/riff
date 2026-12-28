# Feature Specification: [FEATURE NAME]

<!-- Every section and field in this form always stays. If there is nothing to write, write `None`. Never delete one and never leave it blank.
     Say everything once. Part 1 is what the developer approves and what Plan must follow. Part 2 is the record behind it: it adds detail and
     never restates Part 1. If the two disagree, Part 1 wins, and the disagreement is a mistake to fix.
     Label each claim about existing code or rules with the rubric's labels (docs/adlc/requirements-readiness.md section 3). -->

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft (gate state lives only in the G1 Record)

**Input**: User description: "$ARGUMENTS"

**Backlog ID**: [e.g. B1.16, or None]. `docs/BACKLOG.md` stays canonical; do not change its status or priority from here.

**Requirements provider (the human who decides intent and reviews G1)**: [name, or None]

**Requirements checklist**: [checklists/requirements.md] (short yes/no checks; G1 evidence, not approval)

## Part 1: read and approve this

<!-- Aim for one or two pages for a small feature. -->

### Needs your attention

- [What it is]. Why it matters: [...]. You can: [...].

### Summary

**Observed problem** *(what happens today, in plain words; cite how it was observed, or "not reproduced")*: [...]

**Requested behavior** *(what changes and why; no solution design; explain technical words)*: [...]

### What you must confirm

<!-- Everything the developer accepts by approving. The G1 screen lists it. -->

#### Assumptions

<!-- One line for every assumption, and every suggestion of yours, that the spec relies on (rubric section 4 says what may be assumed).
     Everything Riff must do is written in a requirement, also when it began as an assumption; the line names that requirement.
     `- A-001 (`ASSUMED` or `REC`): <what was assumed> (FR-nnn). Why: <reason>. If false: <what goes wrong>. Confirmed by <name>, <YYYY-MM-DD> | UNCONFIRMED: <who must confirm>` -->

- [assumption]

#### Accepted Risks and Deferrals

<!-- Postponed decisions. One row each. The ID column holds that Open Decision's ID. Only the provider or developer accepts, never the agent.
     Never make up a name or a date: without them the decision stays OPEN. Date as YYYY-MM-DD. -->

| ID | Item | Reason | Risk | Owner | Accepted by | Date |
|---|---|---|---|---|---|---|

#### Contract Conflicts

<!-- Conflicts and rule exceptions. Only a real contradiction with an existing rule (rubric section 6). Status: OPEN | DECIDED (G1 confirmation
     pending) | G1-CONFIRMED (only a person) | WITHDRAWN. Unless OPEN, the choice column says when (YYYY-MM-DD), who, and what was chosen and why,
     or what changed. With no conflict, write `None` and one line on what was checked. -->

| ID | New requirement | Existing rule (ID, authority) | Conflict (one line, plain language) | Options | Developer's choice and rationale (PROVIDER) | Status | KB / ADR update needed |
|---|---|---|---|---|---|---|---|

### Scope

- **In scope**: [...]
- **Out of scope / exclusions**: [each as the provider's decision: their words and the date]
- **Platforms**: iOS [versions per constraints.md #6]; Android/Web: [excluded, not assumed]

### User Story 1 - [Brief Title] (Priority: P1)

<!-- Prioritized user journeys (P1 most important), each testable on its own, in a sentence or two. "User" may be a developer using the library
     or an end user of an app built on Riff; name which. Add more stories in the same shape. -->

**Actor / trigger / outcome**: [...]

### Requirements

#### Functional Requirements

<!-- A requirement with an open question carries the mark on its own line, with the Open Decision's ID: `[NEEDS CLARIFICATION: question, OD-001]`.
     End each requirement with where it came from: the Open Decision's ID, `request`, or an approved decision's ID. Do not repeat its label,
     date or name. Under each requirement, one short, real example. The full checks are in Part 2. -->

- **FR-001**: [Actor] MUST [observable behavior]. *(OD-nnn)*
  Example: [one real case: what is called or done, and what happens]

#### Non-Functional Requirements

- **NFR-001**: [measurable speed, memory, threading or diagnostics requirement]
  Example: [one real case]

#### Key Entities (key terms)

- **[Entity]**: [meaning, identity rules, ownership. No implementation]

### Success Criteria

- **SC-001**: [What a user or developer can observe. Numbers only from the provider or an approved decision; otherwise `target TBD` with its OD-nnn.]

### G1 Record

- **Readiness result**: [NOT READY | READY FOR G1 REVIEW]. Reasons: [...]
- **Open blockers**: [OD and CON IDs still OPEN, or exactly `none`]
- **Awaiting G1 confirmation**: [IDs of decided conflicts and postponed decisions, or None]

<!-- The script checks these against the spec. Approval is a workflow step and a git tag, never a line in this file. -->

## Part 2: the record

### Acceptance Checks

<!-- For each user story: why it has its priority, how to test it on its own, and its checks (stable IDs; each observable and testable). -->

**User Story 1**

**Why this priority**: [...]

**Independent Test**: [...]

1. **AC-001** (covers FR-001): **Given** [state], **When** [action], **Then** [observable outcome]

### Edge Cases

<!-- Only cases that no acceptance check covers, each tied to an FR or an Open Decision. -->

- [boundary, duplicate, reorder, repeated or reentrant call, partial completion, cancel, late callback]

### Open Decisions

<!-- One record for each decision, and nowhere else: the question, why it matters, the options in a few words, the developer's answer in their own
     words, who and when. Status: OPEN | ANSWERED | ACCEPTED-DEFERRAL | WITHDRAWN. OPEN blocks G1. An answered row writes the last column as
     `2026-01-31, <name>: <their answer>`. -->

| ID | Question | Why it matters (acceptance / scope / compat / safety / oracle) | Options and consequences | Status | Answer, answerer, date |
|---|---|---|---|---|---|

### Current Behavior (Evidence, Not Intent)

<!-- What the code does today. It is evidence, not what is wanted. Only facts that a requirement or decision depends on, one row each, with the
     short commit ID you read, and say what was not run. -->

| Observation | Label | Source / KB ID | Revision | Verified at runtime? |
|---|---|---|---|---|

### Requirements Readiness Assessment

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

### Planning notes

<!-- Only what Plan would not find by itself: technical questions that would not change what is agreed, and, with the prefix `Obligation:`, review,
     migration or test work that a rule adds. -->

- [note]

### Clarifications

<!-- Answers to later stages, one line each: `- RF-nn answered: <answer, or where the spec answers it>` (the same for a `TF-nn` from tasks.md or
     an `AF-nn` from analysis.md). Also one line for each requirement merged or removed. The developer's answers are in Open Decisions, not here.
     Write `None` until there is something. -->
