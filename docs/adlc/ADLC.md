# Riff Agentic Development Lifecycle — v0.1 (Frozen Blueprint)

**Status:** Frozen as a *workflow contract for the first experiment*, installed (Spec Kit CLI v1.4.5, Claude Code + Cursor skills) on the adoption branch but **proposed, pending maintainer review**; workflow automation and G1–G5 enforcement are not yet verified in `collection-view` (see `adoption-notes.md`). Authority: this file is the lifecycle contract; `AGENTS.md` and the KB remain the source for project facts. **Runtime:** developer's existing Claude Code / Cursor (and later Copilot), with GitHub Spec Kit as the process framework. **Task scope:** one change record in the `collection-view` repository. **Lab dependency:** none.

## Principles

1. **One workflow for every engineering change.** Small bug fixes use the same phases and gates, with proportionately short artifacts. No alternative lifecycle. Major discoveries return to the owning phase; they do not silently change an approved specification.
2. **Human-in-the-loop at decisions, agent-led routine work.** Goal: Level 2 autonomy. The agent advances phases and maintains artifacts; humans approve requirements, architectural trade-offs, implementation authorization, and delivery.
3. **Source and KB establish current behavior; approved requirements/decisions establish intended behavior.** Record their differences, as for B1.15 MVC. Do not convert source behavior into the desired contract by default.
4. **Progressive disclosure.** Follow root `AGENTS.md`, then relevant KB/constraints/standards and source. Do not load every document indiscriminately.
5. **Test plan complete; test execution incremental.** Track unit, integration, contract, manual/UAT, E2E, device/runtime, accessibility and nonfunctional coverage. For the first Riff change, require feasible UT + IT + manual evidence; list all other coverage as deferred, blocked or N/A with rationale and owner.
6. **Atomic tasks.** Each task has a bounded outcome, files or subsystem, relevant requirement/acceptance criterion, dependencies, verification and a completion checkpoint. No task should require a fresh agent to re-derive the architecture.
7. **No assumed enforcement.** Tool commands and code reviews do not equal actual runtime/device validation; record RUN/PASS/FAIL/NOT_RUN and known-red results. Current `CS-*` rules remain proposed until formally approved.

## Fixed sequence, interfaces and approval gates

| # | Phase / Spec Kit primitive | Required input | Produced artifact / result | Gate / next step |
|---|---|---|---|---|
| 0 | **Constitution setup** (`constitution`, once per repository) | Existing `AGENTS.md`, constraints, approved decisions, standards status | `.specify/memory/constitution.md`, avoiding duplicated authority | Maintainer reviews constitution before first feature |
| 1 | **Intake and specify** (`specify`) | Vague request, owner, task ID if known, existing project context, the [rubric](requirements-readiness.md) | `spec.md` v0: behavior goals, in/out scope, scenarios, Readiness table, explicit Open Decisions; `checklists/requirements.md` (generated requirements-quality checklist) | Proceed to clarification, not design |
| 2 | **Clarify and reassess** (`clarify`, repeatable) | `spec.md`, its requirements checklist, and the platform/domain requirements rubric | Revised `spec.md`, reassessed `checklists/requirements.md`, updated Open Decisions and G1 blockers | **G1: requirements provider approves testable requirements and exclusions** |
| 3 | **Investigate, design and test-plan** (`plan` + its research/contracts) | Approved `spec.md`, KB/source, standards, validation baseline | `plan.md`, optional `research.md`, `contracts/`, **Riff `test-plan.md`**, alternatives/risks | **G2: maintainer approves architecture, NFR trade-offs and complete test strategy** |
| 4 | **Decompose** (`tasks`) | Approved spec + plan + test plan | `tasks.md`, dependent/parallel tasks, requirement and verification mappings | Proceed to analysis |
| 5 | **Analyze and task-review** (`analyze`) | Spec, plan, test plan, tasks | Consistency report; corrected upstream artifacts if necessary | **G3: no material unresolved contradictions; maintainer authorizes bounded implementation** |
| 6 | **Implement in small batches** (`implement`) | Approved tasks, explicit file scope, applicable standards and test plan | Code changes, focused tests, actual verification log, completed task markers | Stop for new behavioral/architectural decisions; otherwise continue |
| 7 | **Verify, converge and independently review** (`converge` + review in fresh agent context) | Change diff, accepted spec, test matrix, executed-check logs | Coverage report, unresolved/deferred checks, independent review findings, remediation tasks | **G4: review and acceptance; no unacknowledged required failures** |
| 8 | **Integrate and deliver** (existing Git/PR/release tools) | Approved change, review and verification evidence | PR and approvals; merge/release/rollback/monitoring record as applicable | **G5: explicit delivery authorization** |

Spec Kit's built-in sequence is constitution → specify → clarify → plan → checklist → tasks → analyze → implement → converge. The G1 path is **`specify → clarify → generated requirements-quality checklist → G1`**: `specify` generates `checklists/requirements.md` (Spec Kit's built-in spec-quality checklist, here a short list of atomic yes/no checks derived from the Riff rubric) and `clarify` reassesses it after every change to the spec; clarification and reassessment may repeat until critical gaps are resolved. This is done by the project preset `riff-requirements` (`.specify/preset-src/riff-requirements/`, `strategy: wrap` over the upstream commands), not by new commands. The standalone `/speckit-checklist` skill is unchanged: it runs **after planning** for additional, focused requirements-quality reviews. M1 ends at G1. Initial enactment: developer or agent runs each command in the IDE; later a Spec Kit YAML workflow can orchestrate the same sequence and pause at gates.

**Policy versus enforcement.** The gates above are the lifecycle contract. At M1 they are enforced only by human practice and by the instructions in the wrapped `specify`/`clarify` skills and templates. Nothing deterministic blocks `speckit-plan` when G1 has not been approved by a human; that preflight, and enforcement of later gates, are M2 and later deliverables (see [`adoption-notes.md`](adoption-notes.md)).

## Requirements exit criteria (G1)

The requirements provider approves `spec.md` only when:
- Every behavior has stable IDs (FR-/NFR-/AC- etc.), explicit actor/trigger/outcome and observable acceptance criteria.
- The [Riff Requirements Readiness Rubric](requirements-readiness.md) has been assessed for applicability, including mobile/web/device and operating conditions.
- Every applicable major unknown is resolved or recorded as a **named, accepted risk/deferral**; the agent did not invent product decisions.
- Platform scope and any exclusions are explicit; non-optional project contracts cannot be waived by a casual exclusion.
- Diagnostics and operational observability are addressed even when the valid answer is “no new instrumentation required.”
- `checklists/requirements.md` was reassessed against the latest `spec.md`; every unchecked item is resolved or recorded as an accepted deferral. Every material conflict with an existing contract or constraint is recorded, with the developer's chosen resolution, and is confirmed explicitly at this gate; a conflict that arises only from a proposed design is left to G2 (rubric section 6). The checklist is evidence for this review, **not** approval, and G1 is always a human decision.

## Design and test exit criteria (G2)

`plan.md` must identify relevant source/KB evidence, affected TypeScript/React, C++ and ObjC++/UIKit boundaries, ownership/lifecycle, threading and thread-affinity assumptions, cancellation/reentrancy, failure modes, API/default compatibility, diagnostics and resource/performance implications.

`test-plan.md` must link every AC to an oracle and verification layer, specifying setup/data, expected result, environment/platform, planned automation, current implementation status, execution owner, and evidence. **A comprehensive plan does not mean comprehensive tests have already run.**

For exception/error policy, distinguish recoverable results, typed error categories and true programming errors. Select signaling mechanisms appropriate to each language and existing build settings; do not mandate native exceptions crossing JS/native boundaries without evidence of ABI/runtime support. Decide debug-time assertions at threading boundaries separately from runtime error reporting.

## Atomic task contract (G3)

Each `tasks.md` item should have: ID, desired observable outcome, mapped FR/AC/test IDs, required source files or subsystem, preconditions, explicit dependencies, allowed code scope, validation step, and done criterion. Prefer tasks independently executable by a fresh agent. Keep the task list ordered by user story or vertical functionality, then add subtasks within it. Parallelize only when files/state/interfaces do not conflict. Review tasks for underspecification, irrelevant refactors, missing tests and excessively broad scope.

Sample B1.15 breakdown (illustrative, **not authorized**): T001 characterize flag behavior and produce test oracle; T002 add failing C++ test for size-change false; T003 align native size-change behavior; T004 verify JS/spec/codegen default propagation; T005 run/record iOS manual insert/remove/resize cases; T006 independent review and update documentation. Exact split awaits the approved design.

## Verification gates and artifact rules

- **Test statuses:** PLANNED, IMPLEMENTED_NOT_RUN, PASSED, FAILED, BLOCKED, DEFERRED, NOT_APPLICABLE. Every deferral has reason, risk and owner.
- **Evidence:** actual command, revision, environment/device, exit/result, observed outcome; label inferred/untested claims.
- **Review:** for the first experiment, use a fresh developer-local Claude/Cursor agent after implementation. GitHub PR review/CI integration can follow, but is not a prerequisite for proving the workflow.
- **Canonical backlog:** `docs/BACKLOG.md` remains the system of record for project tasks and approvals; feature-local `tasks.md` is the implementation breakdown, not a replacement backlog.
- **Feature artifacts:** keep a single change-scoped directory (`specs/<feature>/` or whatever the initialized Spec Kit version generates): `spec.md`, `plan.md`, `tasks.md`, `test-plan.md`, reviewer checklists and evidence references. The exact location is subject to installation inspection.
- **No lab repository**, custom agent platform, LangChain server or mandatory custom safety launcher.

## What is actually frozen

**Frozen:** one sequence, phases and gate semantics, artifact ownership, completeness rubric requirement, test-plan coverage, small task contract, independence expectations and developer IDE-first operation.

**Not yet frozen:** exact installed Spec Kit adapter files, template override syntax for the chosen version, the YAML workflow implementation, test command health, and individual CS-* policy approvals. These are implementation/verification items, not reasons to redesign the lifecycle.

## Sources

- Spec Kit Agentic SDD: https://github.github.com/spec-kit/reference/agentic-sdd.html
- Existing project adoption: https://github.github.com/spec-kit/how-to/existing-projects.html
- Workflow engine and review gates: https://github.github.com/spec-kit/workflows/overview.html
- Task generation implementation: https://github.com/github/spec-kit/blob/main/templates/commands/tasks.md
- Customization: https://github.github.com/spec-kit/how-to/customization.html
