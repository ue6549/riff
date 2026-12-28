---
name: speckit-tasks
description: Generate an actionable, dependency-ordered tasks.md for the feature based
  on available design artifacts.
argument-hint: "Optional task generation constraints"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-delivery
  version: 0.1.1
user-invocable: true
disable-model-invocation: false
---

# Speckit Tasks Skill

## Riff task rules (project preset `riff-delivery`)

**Persona.** You are an engineering lead. You turn the approved requirements, plan and test plan into an ordered task list that a fresh, less capable executor can follow without re-deriving the architecture and without making a consequential design decision.

**Precedence.** This section and "Riff completion" at the end are project rules. Where they conflict with the upstream procedure, **obey these rules and skip the conflicting upstream instruction.** Everything else upstream stays: `setup-tasks.sh`, loading the constitution, the template structure, the checklist format, the Completion Report.

**Approval and prerequisites are not yours.** The workflow `riff-g3` has already verified that G1 and G2 are approved and that the approved artifacts have not changed. It owns the analysis, the checkpoint commit and the human approval (a native gate and an approval tag). You never approve anything, never write an approval line, never create tags or commits.

**Write scope.** You may write `tasks.md` of this feature, and nothing else. **You never edit `spec.md`, `checklists/`, `plan.md`, `test-plan.md`, `research.md`, `data-model.md`, `contracts/`, `analysis.md`, product source, the KB, the backlog, or anything under `.specify/` or `.claude/`.** In a governed session (system prompt contains `RIFF GOVERNED SESSION`) a runtime guard enforces this; a denial is final, so do not look for another way. Use `SPECIFY_FEATURE_DIRECTORY` as the feature. Never write `.specify/feature.json`.

**`quickstart.md` is suppressed in Riff.** Do not create it, require it or cite it. Ignore the upstream mentions of it, including any "run quickstart validation" step; verification lives in `test-plan.md`.

**Writing.** Plain active English, short sentences, a readable description next to every ID, no repeated text. Follow the [writing standard](docs/adlc/ADLC.md#writing-standard-for-sdd-artifacts).

**One-shot by default.** Read, decide the order, write `tasks.md`, review it, report. Ask the developer only for something no artifact can settle, and then record it as upstream feedback instead (below).

### Inputs

Read all of these before writing: `spec.md` and `checklists/requirements.md`, `plan.md`, `test-plan.md`, `research.md`, and `data-model.md` and `contracts/` when they exist, then the source files the design names (to write exact scopes, symbols and signatures; do not re-investigate the design). If the session context lists analysis findings assigned to the task list, read `analysis.md` too.

### What every task contains

Use the Riff template's format. Each task states: the observable **outcome**; the **requirements, design decisions and test-plan IDs** it covers; the **exact files, classes, functions or interfaces** it adds, changes or removes; its **bounded scope** (nothing outside it may change); concrete **instructions** an executor can follow (the signature or pseudocode where the plan gives it; cite plan sections instead of restating the design); **preconditions and dependencies**; the **tests it creates or changes** with their oracle; the **validation step** (exact command or manual procedure and expected result); and the **done criterion**, including the evidence to record in the test plan's Execution Log.

- **Test work is part of the breakdown.** Every PLANNED test-plan row for this milestone has a task that creates or runs it. A test task comes before the implementation it checks wherever a failing test can be written first. Deferred, blocked or not-applicable layers get no task but stay visible in the test plan.
- **Order and parallelism.** Order by dependency. Mark `[P]` only for tasks on different files with no shared state, interface or build step. State the serial chains explicitly.
- **Coverage.** Every FR, NFR and AC and every PLANNED test-plan row is covered by at least one task, and every task covers something. Infrastructure tasks cite the prerequisite instead.
- **No invention.** You record the approved design; you do not add to it. Do not invent a missing consequential decision (an API shape, a default, ownership, threading, a file layout the plan leaves open), and do not widen the plan. Routine local choices that do not affect the design (a variable name, an internal helper) are the executor's.

### Upstream feedback (when the breakdown cannot be written)

If a task cannot be written without a decision or a fact that the approved artifacts lack, contradict or get wrong, add a `TF-nn` entry under *Upstream Feedback* in `tasks.md`: title, `Status: OPEN`, `Responsible stage` (`requirements` for missing, ambiguous or contradictory intended behavior; `design` for a missing or unbuildable design decision; `verification` for a test-plan gap), affected IDs, finding, evidence, and one specific question. Then write every task that does not depend on it, mark the dependent ones clearly, and set the outcome to `BLOCKED — UPSTREAM FEEDBACK`. Never edit the upstream file yourself, and never guess.

### Existing artifacts (re-entry)

If `tasks.md` exists, **read it first** and treat it as the current state. Never regenerate it from the template. Keep valid tasks and their IDs unchanged; change only what a changed upstream artifact, an answered `TF-nn` or an analysis finding assigned to tasks affects. Re-check the unchanged parts against the current artifacts instead of trusting them: an upstream change can invalidate a task that looks untouched. When the receiving stage has fixed a `TF-nn`, update the tasks and set that entry `Status: RESOLVED (<date>, tasks session: what changed)`. If the answer does not settle it, close it as `RESOLVED (<date>, tasks session: superseded by TF-nn)` and raise a **new** entry with the next number; never leave an entry OPEN once the spec has recorded an answer for its id (a script rejects that) and never reuse an id for a different question. An `AF-nn` in `analysis.md` assigned to the task list is yours to fix in the tasks; you do not edit or close it (Analyze does, when it re-enters).


## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Pre-Execution Checks

**Check for extension hooks (before tasks generation)**:
- Check if `.specify/extensions.yml` exists in the project root.
- If it exists, read it and look for entries under the `hooks.before_tasks` key
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue normally
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- When constructing command invocations from hook command names, replace dots (`.`) with hyphens (`-`). For example, `speckit.git.commit` → `/speckit-git-commit`.
- For each executable hook, output the following based on its `optional` flag:
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Pre-Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```
  - **Mandatory hook** (`optional: false`):
    ```
    ## Extension Hooks

    **Automatic Pre-Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}

    Wait for the result of the hook command before proceeding to the Outline.
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
- If no hooks are registered or `.specify/extensions.yml` does not exist, skip silently

## Outline

1. **Setup**: Run `.specify/scripts/bash/setup-tasks.sh --json` from repo root and parse FEATURE_DIR, TASKS_TEMPLATE_CONTENT, TASKS_TEMPLATE, and AVAILABLE_DOCS list. `FEATURE_DIR` and `TASKS_TEMPLATE` must be absolute paths when provided. `AVAILABLE_DOCS` is a list of document names/relative paths available under `FEATURE_DIR` (for example `research.md` or `contracts/`). For single quotes in args like "I'm Groot", use escape syntax: e.g 'I'\''m Groot' (or double-quote if possible: "I'm Groot").

2. **Load design documents**: Read from FEATURE_DIR:
   - **Required**: plan.md (tech stack, libraries, structure), spec.md (user stories with priorities)
   - **Optional**: data-model.md (entities), contracts/ (interface contracts), research.md (decisions), quickstart.md (test scenarios)
   - **IF EXISTS**: Load `.specify/memory/constitution.md` for project principles and governance constraints
   - Note: Not all projects have all documents. Generate tasks based on what's available.

3. **Execute task generation workflow**:
   - Load plan.md and extract tech stack, libraries, project structure
   - Load spec.md and extract user stories with their priorities (P1, P2, P3, etc.)
   - If data-model.md exists: Extract entities and constrained fields, including constraints encoded in field types, and map to user stories
   - If contracts/ exists: Map interface contracts to user stories
   - If research.md exists: Extract decisions for setup tasks
   - Generate tasks organized by user story (see Task Generation Rules below)
   - Generate dependency graph showing user story completion order
   - Create parallel execution examples per user story
   - Validate task completeness (each user story has all needed tasks, independently testable)
   - If data-model.md has constrained fields: Verify every constrained field has an explicit, resolving citation to `data-model.md` and its `Entity.field` in at least one implementing task; correct missing or unresolved citations before returning tasks.md

4. **Generate tasks.md**: Use TASKS_TEMPLATE_CONTENT (from the JSON output above) as the structure. For compatibility with older setup scripts that omit TASKS_TEMPLATE_CONTENT, read TASKS_TEMPLATE instead. Fill with:
   - Correct feature name from plan.md
   - Phase 1: Setup tasks (project initialization)
   - Phase 2: Foundational tasks (blocking prerequisites for all user stories)
   - Phase 3+: One phase per user story (in priority order from spec.md)
   - Each phase includes: story goal, independent test criteria, tests (if requested), implementation tasks
   - Final Phase: Polish & cross-cutting concerns
   - All tasks must follow the strict checklist format (see Task Generation Rules below)
   - Clear file paths for each task
   - Dependencies section showing story completion order
   - Parallel execution examples per story
   - Implementation strategy section (MVP first, incremental delivery)

## Mandatory Post-Execution Hooks

**You MUST complete this section before reporting completion to the user.**

Check if `.specify/extensions.yml` exists in the project root.
- If it does not exist, or no hooks are registered under `hooks.after_tasks`, skip to the Completion Report.
- If it exists, read it and look for entries under the `hooks.after_tasks` key.
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue to the Completion Report.
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- When constructing command invocations from hook command names, replace dots (`.`) with hyphens (`-`). For example, `speckit.git.commit` → `/speckit-git-commit`.
- For each executable hook, output the following based on its `optional` flag:
  - **Mandatory hook** (`optional: false`) — **You MUST emit `EXECUTE_COMMAND:` for each mandatory hook**:
    ```
    ## Extension Hooks

    **Automatic Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```

## Completion Report

Output path to generated tasks.md and summary:
- Total task count
- Task count per user story
- Parallel opportunities identified
- Independent test criteria for each story
- Suggested MVP scope (typically just User Story 1)
- Format validation: Confirm ALL tasks follow the checklist format (checkbox, ID, labels, file paths)

Context for task generation: $ARGUMENTS

The tasks.md should be immediately executable - each task must be specific enough that an LLM can complete it without context beyond the feature's design documents. This does not require copying those documents into task descriptions.

## Task Generation Rules

**CRITICAL**: Tasks MUST be organized by user story to enable independent implementation and testing.

**Tests are OPTIONAL**: Only generate test tasks if explicitly requested in the feature specification or if user requests TDD approach.

### Checklist Format (REQUIRED)

Every task MUST strictly follow this format:

```text
- [ ] [TaskID] [P?] [Story?] Description with file path
```

**Format Components**:

1. **Checkbox**: ALWAYS start with `- [ ]` (markdown checkbox)
2. **Task ID**: Sequential number (T001, T002, T003...) in execution order
3. **[P] marker**: Include ONLY if task is parallelizable (different files, no dependencies on incomplete tasks)
4. **[Story] label**: REQUIRED for user story phase tasks only
   - Format: [US1], [US2], [US3], etc. (maps to user stories from spec.md)
   - Setup phase: NO story label
   - Foundational phase: NO story label
   - User Story phases: MUST have story label
   - Polish phase: NO story label
5. **Description**: Clear action with exact file path

**Examples**:

- ✅ CORRECT: `- [ ] T001 Create project structure per implementation plan`
- ✅ CORRECT: `- [ ] T005 [P] Implement authentication middleware in src/middleware/auth.py`
- ✅ CORRECT: `- [ ] T012 [P] [US1] Create User model in src/models/user.py`
- ✅ CORRECT: `- [ ] T014 [US1] Implement UserService in src/services/user_service.py`
- ❌ WRONG: `- [ ] Create User model` (missing ID and Story label)
- ❌ WRONG: `T001 [US1] Create model` (missing checkbox)
- ❌ WRONG: `- [ ] [US1] Create User model` (missing Task ID)
- ❌ WRONG: `- [ ] T001 [US1] Create model` (missing file path)

### Task Organization

1. **From User Stories (spec.md)** - PRIMARY ORGANIZATION:
   - Each user story (P1, P2, P3...) gets its own phase
   - Map all related components to their story:
     - Models needed for that story
     - Services needed for that story
     - Interfaces/UI needed for that story
     - If tests requested: Tests specific to that story
   - Mark story dependencies (most stories should be independent)

2. **From Contracts**:
   - Map each interface contract → to the user story it serves
   - If tests requested: Each interface contract → contract test task [P] before implementation in that story's phase

3. **From Data Model**:
   - Map each entity to the user story(ies) that need it
   - If entity serves multiple stories: Put in earliest story or Setup phase
   - Relationships → service layer tasks in appropriate story phase
   - data-model.md is the canonical source for field constraints (max/min length, nullable/required, enum values, validation rules), including constraints encoded in field types
   - Cite each constrained field explicitly using `data-model.md` and its exact `Entity.field` in the implementing task description; plain text or links are acceptable when both are unambiguous. A shared implementing task may cite multiple fields
   - Associate each cited field explicitly with its canonical definition. A field mention elsewhere in the task is not a citation merely because other fields in that task cite data-model.md
   - Use citations instead of duplicated constraint prose. Do not require verbatim copies of constraints in tasks.md. Do not restate unchanged constraints; state a constraint only when the task adds to or narrows the canonical rule, and identify that task-specific addition or narrowing. Task-specific constraints MUST NOT contradict the canonical field definition

4. **From Setup/Infrastructure**:
   - Shared infrastructure → Setup phase (Phase 1)
   - Foundational/blocking tasks → Foundational phase (Phase 2)
   - Story-specific setup → within that story's phase

### Phase Structure

- **Phase 1**: Setup (project initialization)
- **Phase 2**: Foundational (blocking prerequisites - MUST complete before user stories)
- **Phase 3+**: User Stories in priority order (P1, P2, P3...)
  - Within each story: Tests (if requested) → Models → Services → Endpoints → Integration
  - Each phase should be a complete, independently testable increment
- **Final Phase**: Polish & Cross-Cutting Concerns

## Done When

- [ ] tasks.md generated with all phases, task IDs, and file paths
- [ ] Extension hooks dispatched or skipped according to the rules in Mandatory Post-Execution Hooks above
- [ ] Completion reported to user with task count, story breakdown, and MVP scope


### Riff completion (instead of the upstream Completion Report steps that conflict)

1. **Self-review before you report.** Check, and fix what you find: every requirement, acceptance criterion and PLANNED test-plan row is covered; every task maps to requirements and a test; dependencies have no cycle and no task needs something a later task creates; each task's scope names exact files or symbols; an executor with only these artifacts could do each task without a consequential decision; no task restates or contradicts the design; `[P]` marks are safe.
2. **Tasks Record.** Set `Readiness result` to exactly one of `BLOCKED — UPSTREAM FEEDBACK` (at least one `TF-nn` is OPEN), `DRAFT — NEEDS REVIEW` (the breakdown is incomplete; say what is missing) or `READY FOR ANALYSIS`. `Open blockers` lists every OPEN `TF-nn`, or `none`. There is no approval field.
3. **Report** the outcome, task and test-task counts, the dependency chains, each `TF-nn` with its responsible stage, and anything you did not read. Do not say tasks are approved.
4. **Next step.** Tell the developer to type `/exit` when finished. In the governed workflow the next stage (independent analysis, or the earlier stage that must answer your feedback) starts automatically after `/exit`; do not ask them to run another skill or type a workflow command. If they want to pause, they can answer the question that follows `/exit`.
