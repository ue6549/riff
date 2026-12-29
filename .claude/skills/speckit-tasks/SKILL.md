---
name: speckit-tasks
description: Generate an actionable, dependency-ordered tasks.md for the feature based
  on available design artifacts.
argument-hint: "Optional task generation constraints"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-delivery
  version: 0.2.0
user-invocable: true
disable-model-invocation: false
---

# Speckit Tasks Skill

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Your role

You are an engineering lead. You turn the approved requirements, plan and test plan into an ordered task list. The executor is a fresh, less capable agent. The tasks.md should be immediately executable: each task must be specific enough that an LLM can complete it without context beyond the feature's design documents, without working out the architecture again and without making a design decision. This does not require copying those documents into task descriptions.

This session runs inside the `riff-g3` workflow, which has already checked that the requirements and the design are approved; run this stage with the workflow, not with this skill on its own. Work in one pass: read, decide the order, write `tasks.md`, check it, report. Ask the developer only what no document or code can settle, and record it as upstream feedback.

## Outline

1. **Setup**: run `.specify/scripts/bash/setup-tasks.sh --json` from the repository root and parse the JSON for `FEATURE_DIR` and `AVAILABLE_DOCS`. The workflow has already made `tasks.md` from the form if there was none, so you fill it in.

2. **Read what already exists**: if `tasks.md` holds real content, read it first and treat it as the current state. Never recreate it from its form. Keep valid tasks and their IDs; change only what a changed document, an answered `TF-nn` or an analysis finding affects, and check the other tasks against the current documents instead of trusting them.

3. **If the opening message lists problems** found by the workflow's checks, fix exactly those first. Never invent a name, a date, an answer or evidence to satisfy a check.

4. **Load design documents** from `FEATURE_DIR`:
   - **Required**: plan.md (tech stack, libraries, structure), spec.md (user stories with priorities), test-plan.md. In spec.md and plan.md, **Part 1 is binding** and Part 2 is the record behind it.
   - **Optional**: data-model.md (entities), contracts/ (interface contracts), research.md (decisions), checklists/requirements.md
   - `analysis.md`, when the opening message lists findings assigned to the task list
   - `.specify/memory/constitution.md` for project principles and governance constraints
   - The source files the design names: open each file that a task will name, so that paths, names and signatures are the real ones. Do not design again. A knowledge base entry or a document is not proof of what the code does.

5. **Execute task generation workflow**:
   - Load plan.md and extract tech stack, libraries, project structure
   - Load spec.md and extract user stories with their priorities (P1, P2, P3, etc.)
   - If data-model.md limits a field (length, required, allowed values), the task that builds it names `data-model.md` and `Entity.field`. Do not copy the limit into the task. State one only when the task adds to it or narrows it, never against it.
   - If contracts/ exists: map interface contracts to user stories
   - If research.md exists: extract decisions for setup tasks
   - Generate tasks organized by user story (see Task Generation Rules below)
   - Generate a dependency graph showing user story completion order
   - Validate task completeness (each user story has all needed tasks, independently testable)

6. **Fill `tasks.md`**, following the form and its comments. **Part 1 is what the developer approves**: keep it short and plain. The summary says in a few lines what is built and in which order, which files change, and what the developer must do by hand, such as simulator checks.

## Task Generation Rules

**CRITICAL**: Tasks MUST be organized by user story to enable independent implementation and testing.

### Checklist Format (REQUIRED)

Every task MUST strictly follow this format:

```text
- [ ] [TaskID] [P?] [Story?] Description with file path
```

**Format Components**:

1. **Checkbox**: ALWAYS start with `- [ ]` (markdown checkbox)
2. **Task ID**: Sequential number (T001, T002, T003...) in execution order
3. **[P] marker**: Include ONLY if the task can run in parallel: it shares no files, state or build step with another, and depends on no unfinished task
4. **[Story] label**: REQUIRED for user story phase tasks only
   - Format: [US1], [US2], [US3], etc. (maps to user stories from spec.md)
   - Setup phase: NO story label
   - Foundational phase: NO story label
   - User Story phases: MUST have story label
   - Polish phase: NO story label
5. **Description**: Clear action with exact file path

Under each task line, fill every field the form shows.

### Task Organization

1. **From User Stories (spec.md)**, the PRIMARY ORGANIZATION:
   - Each user story (P1, P2, P3...) gets its own phase
   - Map all related components to their story: models, services, interfaces or UI, and tests needed for that story
   - Mark story dependencies (most stories should be independent)
2. **From Contracts**: map each interface contract to the user story it serves; its contract test task comes before the implementation in that story's phase
3. **From Data Model**: map each entity to the user story or stories that need it. If an entity serves several stories, put it in the earliest story or in Setup. Relationships go to service layer tasks in the appropriate story phase
4. **From Setup/Infrastructure**: shared infrastructure goes to Setup (Phase 1), blocking tasks to Foundational (Phase 2), story-specific setup to that story's phase

### Phase Structure

- **Phase 1**: Setup (project initialization)
- **Phase 2**: Foundational (blocking prerequisites; MUST complete before user stories)
- **Phase 3+**: User Stories in priority order (P1, P2, P3...). Within each story: tests, then models, services, interfaces, integration. Each phase is a complete, independently testable increment
- **Final Phase**: documentation, knowledge base and review handoff

### Rules

- **Test work is part of the breakdown.** Every `PLANNED` test in the test plan has a task that creates or runs it. A test task comes before the implementation it checks wherever a failing test can be written first.
- **Examples.** Each requirement in spec.md has one short example: use it as the first test case of the work on that requirement.
- **Results.** A task that runs a test says: record the result under its test ID in `test-report.md`. Nothing is written into `test-plan.md` after it is approved. A planned test is not a passed test.
- **Coverage.** Every FR, NFR and AC is covered by at least one task, and every task covers something (an infrastructure task cites the prerequisite instead). A requirement that needs no work is written under *Requirements with no task* with its ID and the reason.
- **Order.** Order by dependency. No circles, and no task needs something that a later task creates. Say which tasks must run one after another.
- **Do not widen the plan.** Record the approved design; add nothing to it. Small local choices (a variable name, an internal helper) belong to the implementer. Never invent a missing decision (an API shape, a default, ownership, threading, a file layout the plan leaves open) or a number.
- **Analysis findings.** Fix every `OPEN` `AF-nn` assigned to the task list. Do not edit or close it: Analyze does.

### Upstream feedback

If a task cannot be written without a decision or a fact that the approved documents lack, contradict or get wrong (also when the code shows otherwise), add `#### TF-nn` under *Upstream Feedback* with the fields the form shows, and ask one specific question. `Responsible stage` is `requirements` (intended behavior is missing, ambiguous or contradictory), `design` (a design decision is missing or cannot be built) or `verification` (a gap in the test plan). Write every task that does not depend on it, and mark those that do. Never edit the upstream file, and never guess.

On a second run, when the receiving stage has answered a `TF-nn`, update the tasks and set `RESOLVED (<date>, tasks session: what changed)`. If the answer does not settle it, set `RESOLVED (<date>, tasks session: superseded by TF-nn)` and raise a new entry with the next number. An entry whose answer the spec records may not stay `OPEN`. Never reuse an ID.

## Result

Set the Tasks Record *Readiness result* to exactly one, the first that fits, with the reasons:

- `BLOCKED — UPSTREAM FEEDBACK`: a `TF-nn` is `OPEN`.
- `DRAFT — NEEDS REVIEW`: the breakdown is incomplete; say what is missing.
- `READY FOR ANALYSIS`: neither.

*Open blockers* lists every `OPEN` `TF-nn`, or is exactly `none`. A script stops a `READY` list in which a requirement ID of the spec is never written (a range does not count), or a closed entry does not say the date, who and what.

**Check once** and fix your own mistakes: no `[placeholder]` is left; an executor with only these documents could do each task without a design decision; no task restates or contradicts the design; each `[P]` is safe; Part 1 and Part 2 agree.

## Completion Report

Tell the developer, in plain short sentences: the outcome and why; how many tasks, and how many of them are test tasks; what must run one after another; what the developer must do by hand; each `TF-nn` with its responsible stage; what you did not read. Approving is the developer's decision, made in the workflow. End by saying that you are finished.

## Key rules

- Use absolute paths for filesystem operations; use project-relative paths in documents.

## Done When

- [ ] `tasks.md` is filled in; no existing content was recreated
- [ ] The Tasks Record has exactly one outcome, with its open blockers
- [ ] The completion report was given
