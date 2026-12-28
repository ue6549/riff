---
description: "Generate an actionable, dependency-ordered tasks.md for the feature based on available design artifacts."
strategy: wrap
---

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

{CORE_TEMPLATE}

### Riff completion (instead of the upstream Completion Report steps that conflict)

1. **Self-review before you report.** Check, and fix what you find: every requirement, acceptance criterion and PLANNED test-plan row is covered; every task maps to requirements and a test; dependencies have no cycle and no task needs something a later task creates; each task's scope names exact files or symbols; an executor with only these artifacts could do each task without a consequential decision; no task restates or contradicts the design; `[P]` marks are safe.
2. **Tasks Record.** Set `Readiness result` to exactly one of `BLOCKED — UPSTREAM FEEDBACK` (at least one `TF-nn` is OPEN), `DRAFT — NEEDS REVIEW` (the breakdown is incomplete; say what is missing) or `READY FOR ANALYSIS`. `Open blockers` lists every OPEN `TF-nn`, or `none`. There is no approval field.
3. **Report** the outcome, task and test-task counts, the dependency chains, each `TF-nn` with its responsible stage, and anything you did not read. Do not say tasks are approved.
4. **Next step.** Tell the developer to type `/exit` when finished. In the governed workflow the next stage (independent analysis, or the earlier stage that must answer your feedback) starts automatically after `/exit`; do not ask them to run another skill or type a workflow command. If they want to pause, they can answer the question that follows `/exit`.
