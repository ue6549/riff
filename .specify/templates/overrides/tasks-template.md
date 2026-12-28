---

description: "Riff task list template for feature implementation"
---

# Tasks: [FEATURE NAME]

**Input**: Design documents from `/specs/[###-feature-name]/`

**Prerequisites**: spec.md (G1 approved), plan.md and test-plan.md (G2 approved), `.specify/memory/constitution.md`

**Ownership**: This file is the feature-local implementation breakdown. It is NOT a project backlog. `docs/BACKLOG.md` remains the
system of record for project tasks, IDs, priorities and statuses; never change them from here.

**Tests**: REQUIRED by the Riff constitution and `test-plan.md`. This overrides the core rule "tests are optional unless requested":
the approved `test-plan.md` is the request. Every test-plan row with status PLANNED for this milestone (at minimum feasible Unit,
Integration and Manual) MUST have a task that creates or runs it. Layers marked BLOCKED/DEFERRED/NOT_APPLICABLE get no task but stay
in the test plan with owner.

**Organization**: Grouped by user story for independent implementation and testing. Parallelize ONLY tasks that touch different files
and share no state, interface or build step. Do not mark strongly coupled files [P].

## Needs your attention

- [What it is]. Why it matters: [...]. You can: [...].

## Format

Checklist line (strict, as the core tasks command requires):

```text
- [ ] T012 [P] [US1] Short imperative outcome in path/to/file
```

Each task is followed by indented fields. A fresh agent must be able to execute the task from these fields, the approved artifacts
and the cited sources, without rediscovering the architecture:

```text
  - Outcome: [observable result when done]
  - Covers: FR-001, AC-001 | Design: D-01 | Test-plan: TP-001
  - Scope: [subsystem; exact files, classes, functions or interfaces to add, change or remove. Nothing outside this list may change]
  - Instructions: [concrete steps the executor follows; pseudocode or the signature where the plan gives it; cite plan.md sections instead of restating the design]
  - Tests: [the tests this task creates or changes, by test-plan ID, with the oracle]
  - Preconditions / depends on: [task IDs, approvals, harness]
  - Applicable rules: [CS-* IDs (PROPOSED) from plan; named exceptions]
  - Verify: [exact command or manual procedure and expected result]
  - Done when: [completion criterion, including what evidence is recorded in test-plan.md Execution Log]
```

Task generation records the design; it never invents a consequential design decision. If a task cannot be written without one, record it
under *Upstream Feedback* and stop at BLOCKED. Do not restate the design; cite plan.md sections. Do not add refactors outside Scope. Stop and ask when a task needs a new
behavioral/API/default/architecture/threading decision.

<!--
  ============================================================================
  The phases/tasks below are SAMPLES. /speckit-tasks MUST replace them with real tasks from spec.md user stories, plan.md,
  test-plan.md, data-model.md and contracts/. DO NOT keep sample tasks. Order: setup/harness → failing test (red) where feasible →
  implementation → verification/manual → docs/KB updates → independent-review handoff.
  Every task MUST map to at least one FR/AC and one test-plan row (infrastructure tasks may cite the prerequisite instead).
  ============================================================================
-->

## Phase 1: Setup / Test Infrastructure

- [ ] T001 [Sample] Establish baseline: run [command] at [sha] and record known-red results in test-plan.md Execution Log

## Phase 2: Foundational (Blocking Prerequisites)

**Checkpoint**: Foundation ready; no story work before this completes.

## Phase 3: User Story 1 - [Title] (Priority: P1)

**Goal**: [...]

**Independent Test**: [...]

### Tests for User Story 1

- [ ] T010 [US1] Add failing test for AC-001 in [test file]

### Implementation for User Story 1

- [ ] T011 [US1] [Outcome] in [file]

**Checkpoint**: User Story 1 verified per test-plan rows [TP-...].

## Phase N: Documentation, KB and Review Handoff

- [ ] TXXX Update KB entries/change log, DD-nn rows or backlog proposals made false or needed by this change (proposals only for backlog)
- [ ] TXXX Prepare independent-review packet: diff, spec/plan/test-plan, executed-check log, NOT_RUN list

---

## Dependencies & Execution Order

[Phase and task dependency graph; call out tasks that must be serialized because they share files or state.]

## Implementation Strategy

[Smallest verifiable increment first; stop at each checkpoint for the verification recorded in test-plan.md.]

## Notes

- [P] = different files, no shared state, no unfinished dependency
- Verification evidence = command, source SHA, result, run/not run. Never mark a task done on unexecuted verification
- Commits and merges need separate authorization (AGENTS.md, PD-13)

## Upstream Feedback

<!-- Raised by /speckit-tasks only. Write `None found` when there is none. Otherwise one entry per problem that Tasks cannot settle without changing approved requirements,
     the plan or the test plan. Tasks never edits those files. Later, when the receiving stage has fixed it, Tasks re-enters, closes the entry as `RESOLVED (<date>, tasks session: what changed)` and revises the tasks. -->

None found

<!-- Example entry (delete the comment markers only when you have a real entry):

### TF-01: [short title]
- **Status**: OPEN
- **Responsible stage**: [requirements | design | verification]
- **Affects**: [FR/AC/D/TP IDs, tasks]
- **Finding**: [what is missing, ambiguous, contradictory or unbuildable]
- **Evidence**: [artifact section or `file:lines @ sha`]
- **Question or decision needed**: [one specific question for the responsible stage]
-->

## Tasks Record

- **Readiness result**: [BLOCKED — UPSTREAM FEEDBACK | DRAFT — NEEDS REVIEW | READY FOR ANALYSIS]. Reasons: [...]
- **Open blockers**: [open TF IDs, or exactly `none`]
<!-- BLOCKED: at least one TF entry is OPEN. DRAFT: the breakdown is incomplete (name what is missing). READY FOR ANALYSIS: every approved requirement and every PLANNED
     test-plan row is covered by a task, dependencies are explicit, and no TF entry is OPEN. The tasks record has no approval field; G3 approval is a workflow gate and a git tag. -->
