# Riff Agentic Development Lifecycle — v0.1 (Frozen Blueprint)

**Status:** Frozen as a *workflow contract for the first experiment*, installed (Spec Kit CLI v1.4.5, upgraded to 1.5.1 on 2026-12-25; Claude Code + Cursor skills) on the adoption branch but **proposed, pending maintainer review**; workflows and deterministic enforcement exist for G1, G2 and G3 (`riff-g1`, `riff-g2`, `riff-g3` and the composed `riff-sdd`); G4 and G5 are not automated yet (see `adoption-notes.md` and the Spec Kit Adoption and ADLC section of `docs/BACKLOG.md`). Authority: this file is the lifecycle contract; `AGENTS.md` and the KB remain the source for project facts. **Runtime:** developer's existing Claude Code / Cursor (and later Copilot), with GitHub Spec Kit as the process framework. **Task scope:** one change record in the `collection-view` repository. **Lab dependency:** none.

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
| 4 | **Decompose** (`tasks`) | Approved spec + plan + test plan (+ research, contracts, data model) | `tasks.md`: execution-ready tasks with requirement, design and test mappings, dependencies, test work and validation steps; structured `TF-nn` feedback to earlier stages when it cannot be written | Proceed to analysis, or return the feedback to the stage that owns it |
| 5 | **Analyze and task-review** (`analyze`, independent fresh context) | Spec, plan, test plan, tasks, and the source the design relies on | `analysis.md`: findings (`AF-nn`) with severity, evidence and responsible stage; never edits upstream artifacts | **G3: the maintainer approves an analyzed, implementation-ready task breakdown (no material finding open)** |
| 6 | **Implement in small batches** (`implement`) | Approved tasks, explicit file scope, applicable standards and test plan | Code changes, focused tests, actual verification log, completed task markers | Stop for new behavioral/architectural decisions; otherwise continue |
| 7 | **Verify, converge and independently review** (`converge` + review in fresh agent context) | Change diff, accepted spec, test matrix, executed-check logs | Coverage report, unresolved/deferred checks, independent review findings, remediation tasks | **G4: review and acceptance; no unacknowledged required failures** |
| 8 | **Integrate and deliver** (existing Git/PR/release tools) | Approved change, review and verification evidence | PR and approvals; merge/release/rollback/monitoring record as applicable | **G5: explicit delivery authorization** |

Spec Kit's built-in sequence is constitution → specify → clarify → plan → checklist → tasks → analyze → implement → converge. The G1 path is **`specify → clarify → generated requirements-quality checklist → G1`**: `specify` generates `checklists/requirements.md` (Spec Kit's built-in spec-quality checklist, here a short list of atomic yes/no checks derived from the Riff rubric) and `clarify` reassesses it after every change to the spec; clarification and reassessment may repeat until critical gaps are resolved. This is done by the project preset `riff-requirements` (`.specify/preset-src/riff-requirements/`, `strategy: wrap` over the upstream commands), not by new commands. The standalone `/speckit-checklist` skill is unchanged: it runs **after planning** for additional, focused requirements-quality reviews. M1 ends at G1. G1 and G2 are enacted by native Spec Kit workflows that launch each interactive agent session, run the deterministic checks and pause at human gates (see *Who does what*).

**Who does what.** The gates above are the lifecycle contract. M2 enforces G1 and G2 with native Spec Kit workflows (`riff-g1`, `riff-g2`, and `riff-sdd`, which only calls the other two; sources in `.specify/riff/workflows/`, tooling in `.specify/riff/`):

| Component | Responsibility |
|---|---|
| Workflows | Sequence the stages, control progression and collect human approvals (native gates). |
| Agents | Research, reason, recommend, clarify requirements and write the engineering artifacts, including their own self-review. |
| Scripts | Perform deterministic operations (feature init, checkpoint commits, approval tags) and validate what is measurable: prerequisites, structure, references, consistency of recorded findings. They do not judge semantic completeness or technical correctness. |
| Runtime guard | A Claude Code `PreToolUse` hook and a sandbox write-deny list, both generated from one policy (`.specify/riff/policy.json`), prevent unauthorized agent writes and git or approval operations. Post-session scope checks are a second layer. |
| Templates | Define artifact structure. |
| Humans | Decide what needs judgement and approve the gates. |

Agents may assess readiness and report findings. Scripts enforce progression from the recorded findings, prerequisites and measurable conditions. An agent stating READY is not sufficient. Skills run outside the workflows (for example `/speckit-plan` typed in a plain session) are **not governed**: nothing stops the stage or protects the artifacts, and no approval is recorded. Remaining bypasses and trust assumptions are listed in [`adoption-notes.md`](adoption-notes.md).

## Gate state and approval records

**Where approval lives.** A gate is approved only by a **local annotated git tag** that the workflow creates after a native human gate returns "approve" and every check passes:
`riff/approval/<feature-id>/g1`, `.../g2` and `.../g3`. The tag records the approver (`git config user.name`; self-asserted), the date, the workflow run, the checkpoint commit,
the exact artifacts with their blob ids, the watch set, and, for G2 and G3, the object id of the approval tag it depends on (G2 on G1, G3 on G2). `spec.md` (*G1 Record*) and `plan.md` (*G2 Record*) hold only the agent's
**readiness assessment**; they have no approval field. A legacy `Approval: APPROVED (...)` line written by an agent is **not** an approval, and the validators reject it. Workflow run state
(`.specify/workflows/runs/`) records one run; it is not the feature's approval record.

**Record format** (readiness only; checked by script against the artifacts):

```markdown
- **Readiness result**: READY FOR G1 REVIEW        <!-- or NOT READY. Reasons: ... -->
```

G2 uses the three planning outcomes below as its *Readiness result*. There is no session stamp: completion is judged from the artifacts and the session record (it ended normally, stayed in scope), not from a field the agent writes. **Division of checks:** scripts enforce workflow transitions, artifact ownership and approval conditions (a recognizable outcome, no open decisions, conflicts, feedback or unchecked items, upstream approval); the agent assesses engineering content (section layout, references, acceptance mapping, traceability, test matrix) with the rubric and its self-review; the human decides and approves. A valid incomplete outcome (not ready, draft, blocked) is a legitimate session result, not a failure. See `adoption-notes.md` C6. The session id is kept only as optional traceability.

**Rules.**
- **Readiness and approval are separate.** Readiness is the agent's assessment, verified for consistency by a script. Approval is a human decision at a native gate. READY never implies approved.
- **Agents never approve.** They cannot answer the gate (no `verdict_input` exists), and the session sandbox blocks writes to `.git`, `.specify` and the other protected paths, so tags, commits and workflow state cannot be changed from a governed session. A human's approval given in conversation is not recorded by anyone.
- **Authorized checkpoint.** Before review the workflow shows exactly which files will be committed and asks to authorize a checkpoint commit made with `git commit --only` on those paths. Your other local changes are not included. Nothing is pushed.
- **Approval consumes a revision.** `approve` runs only after the approval gate and re-checks entry conditions, that the artifacts still equal the checkpoint (an edit during review stops it), the upstream approval, and that no new watched file appeared.
- **Using an approval.** A later stage verifies the whole chain: every approved artifact still has its recorded content, no approved file is deleted, no new file appeared in the watch set (G1: `spec*.md`, `checklists/`; G2: `plan.md`, `test-plan.md`, `research.md`, `data-model.md`, `contracts/`), and G2's recorded G1 tag is still the current one. Downstream files (for example `plan.md` after G1) never invalidate an upstream approval. A mismatch stops the workflow and says what differs. **Nothing is checked out, restored or discarded.**
- **Going back.** Re-entering G1 on an approved feature asks first, then renames the G1 approval and any dependent G2 approval to `riff/superseded/<feature>/<gate>/<utc>` (history is kept; no tag is deleted). Re-entering G2 asks first and supersedes G2 only. A G2 approval stays invalid after G1 is approved again; planning re-enters and G2 is approved again. `riff-g1 --input revise=true` reopens requirements for clarification even when the spec is ready.
- **Any content change invalidates.** The check compares file content. A formatting-only edit also needs re-approval; scripts make no materiality judgement.
- **Limits.** Local tags and terminal gates guard against *accidental* unauthorized progression. They do not prove who approved (the name is the git configuration) and are not a security boundary: anyone with repository access can create or delete tags and edit run state. Tags are not pushed unless a human does it separately.
- **Planning never edits `spec.md`.** A requirements problem found while planning is recorded in `plan.md` (*Requirements Feedback*); the G1 workflow finds it.

## Planning outcomes, requirements feedback and re-entry

**Planning is one-shot by default.** `/speckit-plan` (inside `riff-g2`) reads the approved requirements and engineering context, investigates the source on its own, recommends a design, writes or updates `plan.md`, `test-plan.md` and supporting files, and reports findings, key decisions, risks and next actions. It is not a question-by-question session like `/speckit-clarify`. It asks the human only when a consequential technical choice cannot be settled responsibly from evidence. The developer can give feedback in the same interactive session.

**Outcomes.** Every pass ends in exactly one outcome, written in the G2 Record *Readiness result*. Precedence: BLOCKED, then DRAFT, then READY. Scripts check the record against the artifacts.

| Outcome | Meaning | Script rule |
|---|---|---|
| `BLOCKED — REQUIREMENTS CLARIFICATION` | A requirements problem stops a reliable design. The investigation and draft files are kept. | At least one `RF-nn` is OPEN, and every OPEN RF forces this outcome. |
| `DRAFT — NEEDS REVIEW` | Design and test plan exist, but a consequential decision needs a human, the verification plan is incomplete, or a blocking technical question remains. | No OPEN RF. |
| `READY FOR G2 REVIEW` | Design and test plan are complete and every consequential decision is resolved. | No OPEN RF, no OPEN human decision, *Open blockers* says `none`, every requirement traced and covered, no test marked PASSED without an entry under Baseline runs, or later in the test report. |

Only `READY FOR G2 REVIEW` can reach the checkpoint and approval gates. The G2 stage stops on BLOCKED and DRAFT and prints the next action.

*Consequential* means the decision affects behavior, public interfaces, compatibility, architecture, the thread model or a test oracle. It is *resolved* when evidence supports a recommendation the plan records as `REC` with its rationale (the human reviews it at G2), or a human has decided. It is *unresolved* when it depends on product intent or maintainer preference; it goes to *Human Decisions Required* (`HD-nn`, status OPEN) and makes the outcome DRAFT. Technical design recommendations that stay within the approved requirements are planning decisions for G2 review, not requirements feedback.

**Requirements Feedback.** Planning never edits `spec.md`, the requirements checklist or the rubric. A gap, conflict or new requirement found during investigation goes in `plan.md` under *Requirements Feedback* as `RF-nn: <readable title>` with status (`OPEN` or `RESOLVED (...)`), affected FR/NFR/AC, finding, evidence, why it matters for the design, and the question. The stage then reports that planning is blocked and prints the next invocation: `specify workflow run riff-g1 --input feature=<id>`. That workflow finds every OPEN RF itself (a script lists them to the clarification session), asks the developer, and records the answer in the spec's *Clarifications* section with one explicit line, `- RF-nn answered: <answer, or where the spec answers it>`. Clarification does not edit the plan. **G1 approval is blocked while an OPEN RF has no `RF-nn answered:` line in the spec's Clarifications (mentioning the id elsewhere does not count)**; once the spec records the answer, G1 can be approved even though the RF entry in `plan.md` still awaits incorporation. After G1 is approved again, `riff-g2` re-enters: planning reuses valid work, checks each OPEN RF against the revised spec, marks it `RESOLVED` with a one-line note, revises what the answer affects and revalidates the whole plan against the new spec. A rejected gate triggers nothing automatically; the failure message gives the command to continue.

**Re-entry.** The agent reads the existing `plan.md`, `research.md`, `test-plan.md` and contracts first, keeps valid evidence and decisions, edits only the affected sections, and records each material decision change in *Revision History*. A withdrawn decision stays in the decisions table as `WITHDRAWN` with its reason: history, not an active conflict. Installed Spec Kit 1.4.5 `setup-plan.sh` does not overwrite an existing `plan.md` and never touches `test-plan.md`, `research.md` or `contracts/`; the loss risk is an agent regenerating a file from the template, which the skill forbids and the write guard cannot detect (the file is allowed), so it relies on the skill and the human reviewer.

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

G2 is approved at the `riff-g2` gate and recorded as the `riff/approval/<feature>/g2` tag (see *Gate state and approval records*); it covers `plan.md`, `test-plan.md` and any research, data model and contracts together. The plan distinguishes observed facts (`SRC`/`TEST`/`DOC`), assumptions, `REC` recommendations (proposed design decisions) and human decisions; a decision is Approved only when a human recorded it. `/speckit-plan` is produced by preset `riff-design`, which reads and never edits `spec.md`.

`test-plan.md` must link every AC to an oracle and verification layer, specifying setup/data, expected result, environment/platform, planned automation, current implementation status, execution owner, and evidence. **A comprehensive plan does not mean comprehensive tests have already run.**

For exception/error policy, distinguish recoverable results, typed error categories and true programming errors. Select signaling mechanisms appropriate to each language and existing build settings; do not mandate native exceptions crossing JS/native boundaries without evidence of ABI/runtime support. Decide debug-time assertions at threading boundaries separately from runtime error reporting.

## Atomic task contract (G3)

Each `tasks.md` item has: ID, desired observable outcome, mapped FR/AC, design decision and test IDs, the exact files, classes, functions or interfaces it touches, concrete instructions, the tests it creates or changes, preconditions, explicit dependencies, allowed code scope, validation step, and done criterion. Test work is part of the breakdown, not an afterthought. Tasks record the approved design and never invent a consequential decision. Prefer tasks independently executable by a fresh agent. Keep the task list ordered by user story or vertical functionality, then add subtasks within it. Parallelize only when files/state/interfaces do not conflict. Review tasks for underspecification, irrelevant refactors, missing tests and excessively broad scope.

Sample B1.15 breakdown (illustrative, **not authorized**): T001 characterize flag behavior and produce test oracle; T002 add failing C++ test for size-change false; T003 align native size-change behavior; T004 verify JS/spec/codegen default propagation; T005 run/record iOS manual insert/remove/resize cases; T006 independent review and update documentation. Exact split awaits the approved design.

## Tasks, analysis, G3 and the composed pipeline

**Artifacts and ownership.** The `tasks` stage writes only `tasks.md`; the `analyze` stage writes only `analysis.md`. Neither may edit the spec, checklist, plan, test plan, research, data model or contracts; runtime permissions, the Write/Edit hook and the post-session scope check enforce it exactly as for G1 and G2. `tasks.md` ends with a *Tasks Record* (`BLOCKED — UPSTREAM FEEDBACK`, `DRAFT — NEEDS REVIEW`, `READY FOR ANALYSIS`) and an *Upstream Feedback* section. `analysis.md` ends with an *Analysis Record* (`BLOCKED — MATERIAL FINDINGS`, `DRAFT — ANALYSIS INCOMPLETE`, `READY FOR G3 REVIEW`) and holds the findings. Neither record has an approval field.

**Structured feedback.** Every stage that cannot proceed records an entry the receiving stage is handed automatically: `RF-nn` (Plan, in `plan.md`, always requirements), `TF-nn` (Tasks, in `tasks.md`; responsible stage requirements, design or verification), `AF-nn` (Analyze, in `analysis.md`; severity MATERIAL or ADVISORY; responsible stage requirements, design, verification or tasks). Each has `Status: OPEN | RESOLVED (...)`. The stage that raised an entry closes it when it re-enters. Requirements feedback also needs an explicit answer record in the spec's Clarifications (`- <id> answered: ...`) before G1 can be approved; a mention of the id elsewhere does not count.

**Routing: earliest affected stage.** Requirements go to Clarify (G1); design and verification to Plan (G2); task findings to Tasks (G3). With several open findings the earliest stage runs first, then the later stages are repeated only where their inputs changed. Approvals follow the chain: re-approving G1 supersedes G2 and G3, G2 supersedes G3, G3 only itself; superseding asks the developer first and renames tags to `riff/superseded/...` (nothing is deleted).

**No stale analysis.** When an Analyze session ends, a script outside the agent's write scope records the git blob id of every artifact the analysis examined (`.git/riff/records/<feature>/analyze.json`). G3 entry checks, the checkpoint and the approval all re-check that record: if any examined artifact, or `analysis.md` itself, changed, the analysis is stale and nothing can be approved until Analyze runs again. Tasks and plan sessions have a similar record, used to skip a session whose inputs did not change (the G3 gate also refuses a task list no session produced from the current artifacts). The record is written only if every file it lists still matches what the session ended with, so a developer's edit before a `resume` cannot be blessed as examined. **Limit:** it covers the feature's artifacts plus `constraints.md` and the constitution; a later change to product source, the KB or other documents the analysis read is not detected, and G2's plan record is checked when routing, not again at checkpoint.

**G3 approval** binds `tasks.md` and `analysis.md` at their reviewed revisions to the G2 approval it depends on (and through it G1). Open advisory findings are listed at the checkpoint gate so the approver sees what they accept.

**The composed workflow.** `riff-sdd` is the single entry point (`--input new_feature_name=... --input description=...` for a new feature, `--input feature=<id>` for an existing one). It creates the feature once, then loops: a dispatcher (`riff next`) reads the approvals, the open feedback and the stage records and names the next gate workflow; the loop calls `riff-g1`, `riff-g2` or `riff-g3` and repeats until all three gates are approved. Forward progress (G1 approval starts Planning, G2 approval starts Tasks and Analyze) needs no extra step. A backward hop caused by feedback asks the developer first (continue or pause) and hands the receiving agent the findings; no feature id or workflow command is retyped. Work that is incomplete offers continue or pause inside the session loop. The loop stops with an explanation when the same state repeats (no progress), when a gate is rejected, or at its iteration limit. Each gate workflow stays independently usable; an engineering outcome that is not an approval (blocked by feedback, draft) ends a gate workflow as `completed` with an outcome, and only tooling or safety problems, rejections and pauses fail a run. Running the composed workflow again on an existing feature continues from the state it finds.

**What each kind of check establishes.** *Deterministic validation* checks workflow conditions only (a readable outcome, nothing open, upstream approvals valid, no stale analysis). *Automated workflow integration tests* run the real workflow engine, launcher, hook, validators, approval scripts and git with a simulated agent and scripted human answers; they show that the mechanics and guardrails work. *Actual agent runtime checks* run real Claude briefly for what a simulation cannot show (launch, permissions, terminal interaction, termination). *Engineering quality evaluations* judge whether real specifications, plans, tasks and analyses are good; they are separate, later work (backlog ADLC-03) and none of the other three proves them.

## Verification gates and artifact rules

- **Test statuses:** PLANNED, IMPLEMENTED_NOT_RUN, PASSED, FAILED, BLOCKED, DEFERRED, NOT_APPLICABLE. Every deferral has reason, risk and owner.
- **Evidence:** actual command, revision, environment/device, exit/result, observed outcome; label inferred/untested claims.
- **Review:** for the first experiment, use a fresh developer-local Claude/Cursor agent after implementation. GitHub PR review/CI integration can follow, but is not a prerequisite for proving the workflow.
- **Canonical backlog:** `docs/BACKLOG.md` remains the system of record for project tasks and approvals; feature-local `tasks.md` is the implementation breakdown, not a replacement backlog.
- **Feature artifacts:** keep a single change-scoped directory (`specs/<feature>/` or whatever the initialized Spec Kit version generates): `spec.md`, `plan.md`, `tasks.md`, `test-plan.md`, reviewer checklists and evidence references. The exact location is subject to installation inspection.
- **No lab repository**, custom agent platform, LangChain server or mandatory custom safety launcher.

## What is actually frozen

**Frozen:** one sequence, phases and gate semantics, artifact ownership, completeness rubric requirement, test-plan coverage, small task contract, independence expectations and developer IDE-first operation.

**Not yet frozen:** G4 and G5 workflows, engineering quality of the agent-written artifacts (never established by workflow tests), test command health, and individual CS-* policy approvals. These are implementation/verification items, not reasons to redesign the lifecycle.

## Sources

- Spec Kit Agentic SDD: https://github.github.com/spec-kit/reference/agentic-sdd.html
- Existing project adoption: https://github.github.com/spec-kit/how-to/existing-projects.html
- Workflow engine and review gates: https://github.github.com/spec-kit/workflows/overview.html
- Task generation implementation: https://github.com/github/spec-kit/blob/main/templates/commands/tasks.md
- Customization: https://github.github.com/spec-kit/how-to/customization.html
