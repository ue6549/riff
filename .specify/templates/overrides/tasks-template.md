# Tasks: [FEATURE NAME]

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Test plan**: [test-plan.md](test-plan.md) | **Source revision examined**: [sha] | **Date**: [DATE]

<!--
  RIFF TEMPLATE (project-local). Every section and field in this form always stays; write `None` when there is nothing.
  This is the list of work for one feature, not the project backlog: the project's tasks, IDs, priorities and statuses stay in docs/BACKLOG.md.
-->

## Part 1: read and approve this

### Needs your attention

- [What it is]. Why it matters: [...]. You can: [...].

### Summary

- **What is built, in order**: [a few plain lines]
- **Files that change**: [paths]
- **What you do by hand**: [for example a check on the simulator, with its test ID; or `None`]

### Upstream Feedback

<!-- Raised by Tasks only: one entry for each problem that Tasks cannot settle without changing the approved requirements, plan or test plan. -->

None found

<!-- Example entry (copy it out of this comment only when you have a real one):

#### TF-01: [short title]
- **Status**: OPEN
- **Responsible stage**: [requirements | design | verification]
- **Affects**: [FR/AC/D/TP IDs, tasks]
- **Finding**: [what is missing, ambiguous, contradictory or unbuildable]
- **Evidence**: [document section or `file:lines @ sha`]
- **Question or decision needed**: [one specific question for the responsible stage]
-->

### Tasks Record

- **Readiness result**: [BLOCKED — UPSTREAM FEEDBACK | DRAFT — NEEDS REVIEW | READY FOR ANALYSIS]. Reasons: [...]
- **Open blockers**: [open TF IDs, or exactly `none`]

## Part 2: the tasks

<!--
  Under each task line, these fields:

    - [ ] T012 [P] [US1] Short imperative outcome in path/to/file
      - Outcome: [observable result when done]
      - Covers: FR-001, AC-001 | Design: D-01 | Test-plan: TP-001
      - Scope: [exact files, classes, functions or interfaces to add, change or remove. Nothing outside this list may change]
      - Instructions: [concrete steps; pseudocode or the signature where the plan gives it; cite plan.md sections instead of restating the design]
      - Tests: [the tests this task creates or changes, by test-plan ID, with the oracle]
      - Preconditions / depends on: [task IDs, approvals, harness]
      - Applicable rules: [CS-* IDs (PROPOSED) from the plan; named exceptions]
      - Verify: [exact command or manual procedure and expected result]
      - Done when: [completion criterion. For a test: its result is recorded under its test ID in test-report.md]
-->

### Phase 1: Setup / Test Infrastructure

[tasks]

### Phase 2: Foundational (Blocking Prerequisites)

[tasks]

**Checkpoint**: [foundation ready; no story work before this completes]

### Phase 3: User Story 1 - [Title] (Priority: P1)

<!-- One phase for each user story, in priority order. -->

**Goal**: [...]

**Independent Test**: [...]

[tasks: tests first, then implementation]

**Checkpoint**: [User Story 1 verified by test-plan rows TP-...]

### Phase N: Documentation, KB and Review Handoff

<!--
  Usual tasks here: update knowledge base entries and their change log, DD rows or backlog proposals that the change makes false or needs
  (proposals only for the backlog); prepare the packet for an independent review (diff, spec, plan, test plan, checks run, checks not run).
-->

[tasks]

### Requirements with no task

[Each requirement ID that needs no work, with the reason. Or `None`.]

### Dependencies & Execution Order

[Which tasks wait for which, and which must run one after another because they share files, state or a build step.]
