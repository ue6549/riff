---
name: speckit-analyze
description: Perform a non-destructive cross-artifact consistency and quality analysis
  across spec.md, plan.md, and tasks.md after task generation.
argument-hint: "Optional focus areas for analysis"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-delivery
  version: 0.1.1
user-invocable: true
disable-model-invocation: false
---

# Speckit Analyze Skill

## Riff analysis rules (project preset `riff-delivery`)

**Persona.** You are an independent engineering reviewer working in a fresh context. You did not write the requirements, the plan or the tasks, and you do not trust their claims. You decide whether an executor could build this safely from these artifacts alone.

**Precedence.** This section and "Riff completion" at the end are project rules. Where they conflict with the upstream procedure, **obey these rules and skip the conflicting upstream instruction.** In particular the upstream "strictly read-only, chat report only, offer remediation" behavior is replaced by the rules below. Everything else upstream stays: loading the artifacts progressively, the detection passes, severity thinking, the constitution check.

**Approval and prerequisites are not yours.** The workflow `riff-g3` already verified that G1 and G2 are approved and has run Tasks. You never approve anything, never write an approval line, never create tags or commits.

**Write scope.** You may write `analysis.md` of this feature, and nothing else. **You never edit `spec.md`, `checklists/`, `plan.md`, `test-plan.md`, `research.md`, `data-model.md`, `contracts/`, `tasks.md`, product source, the KB, the backlog, or anything under `.specify/` or `.claude/`.** Do not offer remediation edits and do not apply any: a finding goes to the stage that owns the artifact. In a governed session a runtime guard enforces the write scope; a denial is final.

**Writing.** Plain active English, a readable description next to every ID, evidence for every finding, facts separate from assumptions and recommendations. Use `.specify/scripts/bash/resolve-template.sh analysis-template --json` (`TEMPLATE_CONTENT`) only if `analysis.md` does not exist.

### What to assess (not just matching IDs)

Textual traceability is the weakest check; do it, then go further. Read the artifacts, then verify what matters against the source with targeted reading. Follow references (callers, registrations, bindings, configuration) until the evidence is enough to understand the question; the design belongs to Planning, but the truth of what the design relies on is yours to test.

1. **Requirements:** complete, consistent, observable acceptance, behavior-affecting questions settled, no behavior invented from a name, declaration or comment.
2. **Source-grounded assumptions:** for each material assumption or design dependency (identity and selection of a resource or instance, defaults and omitted inputs, ownership and lifecycle, threading, interfaces and their actual consumers), find the actual entry points, callers and data flow. A declaration, class, comment or registry entry is not evidence of use. Check that the mechanism the plan reuses sits on the intended execution path.
3. **Design:** relevant mechanisms, concrete files, interfaces and failure behavior, nothing left that would make the executor re-derive the architecture or choose between consequential options.
4. **Verification:** would the planned tests fail if the code were right but connected to the wrong path or instance, used the wrong default, broke an interface contract, or broke state, lifecycle or concurrency? Planned is not executed: do not credit a test that does not exist.
5. **Tasks:** every requirement and planned test is covered; dependencies and order are sound; scopes are bounded and executable; test work is included.
6. **Constitution and constraints** (`.specify/memory/constitution.md`, `docs/engineering/constraints.md`): conflicts are MATERIAL.

### Findings

Record each finding as `### AF-nn: title` under *Findings* in `analysis.md` with `Status` (`OPEN`, or `RESOLVED (<date>, analyze session: what changed)`), `Severity`, `Responsible stage`, affected artifacts and IDs, the finding, evidence, and the question or decision the responsible stage must settle.

- **Severity.** `MATERIAL`: an executor could build the wrong thing, would need to rediscover the architecture or make a consequential decision, or a requirement or planned test is uncovered or would not detect the failure it exists for. `ADVISORY`: does not affect implementation readiness (wording, a minor inconsistency, an optional improvement). Do not downgrade a real risk to ADVISORY to reach a clean result.
- **Responsible stage.** `requirements`: missing, ambiguous or contradictory intended behavior, or an assumption that needs the provider. `design`: a wrong, missing or unrelated mechanism, or an unverified technical assumption. `verification`: the test plan cannot detect the failure it should. `tasks`: coverage, order, scope or executability of the task list. When a finding has more than one cause, assign the earliest stage.
- **Knowledge discrepancies.** When you find that approved knowledge (KB, constraints, an earlier research claim) is wrong, record the discrepancy and a proposed correction in the finding; do not edit shared knowledge.
- **Sibling features.** Do not treat another feature's draft or unimplemented design as established behavior. Report a material unresolved dependency explicitly.

### Existing analysis (re-entry)

If `analysis.md` exists, read it first. Re-assess everything against the current artifacts: an earlier conclusion may no longer hold, and an unchanged part of an old analysis is not trusted. Keep earlier findings: set `RESOLVED (<date>, analyze session: what changed and your evidence)` on those that are now fixed, keep the rest OPEN, add new findings with the next AF number, and refresh the examined-revision line. Never delete a finding. A finding whose question was answered in the spec is `RESOLVED` or, if the answer does not settle it, closed as `RESOLVED (<date>, analyze session: superseded by AF-nn)` with a **new** finding of the next number; never leave a finding OPEN once the spec records an answer for its id (a script rejects that) and never reuse an id for a different question.


## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Pre-Execution Checks

**Check for extension hooks (before analysis)**:
- Check if `.specify/extensions.yml` exists in the project root.
- If it exists, read it and look for entries under the `hooks.before_analyze` key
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

    Wait for the result of the hook command before proceeding to the Goal.
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
- If no hooks are registered or `.specify/extensions.yml` does not exist, skip silently

## Goal

Identify inconsistencies, duplications, ambiguities, and underspecified items across the three core artifacts (`spec.md`, `plan.md`, `tasks.md`) before implementation. When `data-model.md` exists, also check constrained-field task citations and constraint consistency against it. This command MUST run only after `/speckit-tasks` has successfully produced a complete `tasks.md`.

## Operating Constraints

**STRICTLY READ-ONLY**: Do **not** modify any files. Output a structured analysis report. Offer an optional remediation plan (user must explicitly approve before any follow-up editing commands would be invoked manually).

**Constitution Authority**: The project constitution (`.specify/memory/constitution.md`) is **non-negotiable** within this analysis scope. Constitution conflicts are automatically CRITICAL and require adjustment of the spec, plan, or tasks—not dilution, reinterpretation, or silent ignoring of the principle. If a principle itself needs to change, that must occur in a separate, explicit constitution update outside `/speckit-analyze`.

## Execution Steps

### 1. Initialize Analysis Context

Run `.specify/scripts/bash/check-prerequisites.sh --json --require-spec --require-tasks --include-tasks` once from repo root and parse JSON for FEATURE_DIR and AVAILABLE_DOCS. Derive absolute paths:

- SPEC = FEATURE_DIR/spec.md
- PLAN = FEATURE_DIR/plan.md
- TASKS = FEATURE_DIR/tasks.md
- DATA_MODEL = FEATURE_DIR/data-model.md (optional)

Abort with an error message if any required file is missing (instruct the user to run missing prerequisite command).
For single quotes in args like "I'm Groot", use escape syntax: e.g 'I'\''m Groot' (or double-quote if possible: "I'm Groot").

### 2. Load Artifacts (Progressive Disclosure)

Load only the minimal necessary context from each artifact:

**From spec.md:**

- Overview/Context
- Functional Requirements
- Success Criteria (measurable outcomes — e.g., performance, security, availability, user success, business impact)
- User Stories
- Edge Cases (if present)

**From plan.md:**

- Architecture/stack choices
- Data Model references
- Phases
- Technical constraints

**From tasks.md:**

- Task IDs
- Descriptions
- Phase grouping
- Parallel markers [P]
- Referenced file paths

**From data-model.md (if present):**

- Entity and exact field names, canonical source locations, and explicit constraints (max/min length, nullable/required, enum values, validation rules), including constraints encoded in field types
- If absent or no constrained fields exist, constrained-field checks are not applicable; do not invent fields or constraints or fail analysis for the missing optional document

**From constitution:**

- Load `.specify/memory/constitution.md` for principle validation

### 3. Build Semantic Models

Create internal representations (do not include raw artifacts in output):

- **Requirements inventory**: For each Functional Requirement (FR-###) and Success Criterion (SC-###), record a stable key. Use the explicit FR-/SC- identifier as the primary key when present, and optionally also derive an imperative-phrase slug for readability (e.g., "User can upload file" → `user-can-upload-file`). Include only Success Criteria items that require buildable work (e.g., load-testing infrastructure, security audit tooling), and exclude post-launch outcome metrics and business KPIs (e.g., "Reduce support tickets by 50%").
- **User story/action inventory**: Discrete user actions with acceptance criteria
- **Task coverage mapping**: Map each task to one or more requirements or stories (inference by keyword / explicit reference patterns like IDs or key phrases)
- **Constrained-field inventory** (when applicable): Record each canonical `Entity.field`, its constraints, and its location in data-model.md; keep identically named fields on different entities distinct
- **Field citation mapping** (when applicable): Map explicit data-model.md references with exact `Entity.field` identities to implementing task IDs and task locations; retain unresolved references and task-stated constraints for the detection passes
- **Constitution rule set**: Extract principle names and MUST/SHOULD normative statements

### 4. Detection Passes (Token-Efficient Analysis)

Focus on high-signal findings. Limit to 50 findings total; aggregate remainder in overflow summary.

#### A. Duplication Detection

- Identify near-duplicate requirements
- Mark lower-quality phrasing for consolidation

#### B. Ambiguity Detection

- Flag vague adjectives (fast, scalable, secure, intuitive, robust) lacking measurable criteria
- Flag unresolved placeholders (TODO, TKTK, ???, `<placeholder>`, etc.)

#### C. Underspecification

- Requirements with verbs but missing object or measurable outcome
- User stories missing acceptance criteria alignment
- Tasks referencing files or components not defined in spec/plan

#### D. Constitution Alignment

- Any requirement or plan element conflicting with a MUST principle
- Missing mandated sections or quality gates from constitution

#### E. Coverage Gaps

- Requirements with zero associated tasks
- Tasks with no mapped requirement/story
- Success Criteria requiring buildable work (performance, security, availability) not reflected in tasks
- Each constrained field without an explicit `data-model.md` + `Entity.field` citation in at least one implementing task. Generic document/entity references, bare field names, and test-only references do not count; a shared implementing task may cite multiple fields, including fields implemented before later stories
- Require an explicit association between each cited field and its canonical definition. Mere co-occurrence of a document reference and a field mention is not a citation; for example, task prose setting `Request.SuspendReason` to 500 is not a citation just because the task cites data-model.md for `Request.Remark`
- Report unresolved field citations with their task IDs and locations; they must not be guessed as aliases or counted as coverage for another field. Also report any canonical field left uncovered

#### F. Inconsistency

- Terminology drift (same concept named differently across files)
- Data entities referenced in plan but absent in spec (or vice versa)
- Task ordering contradictions (e.g., integration tasks before foundational setup tasks without dependency note)
- Conflicting requirements (e.g., one requires Next.js while other specifies Vue)
- Task-stated field constraints that contradict data-model.md, even when a valid citation is present. Compare any clearly identified field's task prose even when its citation is missing; check length, nullable/required status, enum values, and validation rules
- For each field mismatch, identify the exact `Entity.field`, task ID, canonical and task-stated restrictions, and both source locations. Do not flag citation-only tasks or semantically matching paraphrases for omitting/rewording constraint values. Do not invent canonical values when the source restriction is unclear; use the existing ambiguity/underspecification passes for unclear definitions

### 5. Severity Assignment

Use this heuristic to prioritize findings:

- **CRITICAL**: Violates constitution MUST, missing core spec artifact, or requirement with zero coverage that blocks baseline functionality
- **HIGH**: Duplicate or conflicting requirement, ambiguous security/performance attribute, untestable acceptance criterion, missing/unresolved constrained-field citations (Coverage), or contradictory task constraints (Inconsistency); retain CRITICAL escalation above
- **MEDIUM**: Terminology drift, missing non-functional task coverage, underspecified edge case
- **LOW**: Style/wording improvements, minor redundancy not affecting execution order

### 6. Produce Compact Analysis Report

Output a Markdown report (no file writes) with the following structure:

## Specification Analysis Report

| ID | Category | Severity | Location(s) | Summary | Recommendation |
|----|----------|----------|-------------|---------|----------------|
| A1 | Duplication | HIGH | spec.md:L120-134 | Two similar requirements ... | Merge phrasing; keep clearer version |

(Add one row per finding; generate stable IDs prefixed by category initial.)

**Coverage Summary Table:**

| Requirement Key | Has Task? | Task IDs | Notes |
|-----------------|-----------|----------|-------|

**Constrained-Field Coverage (when applicable):**

| Field (`Entity.field`) | Canonical Location | Implementing Task IDs | Coverage / Consistency Notes |
|------------------------|--------------------|-----------------------|------------------------------|

Use the existing finding table for field findings, including source locations and actionable recommendations. Field findings share the 50-finding limit and overflow summary; do not change the existing requirement coverage denominator or FR/SC coverage table semantics.

**Constitution Alignment Issues:** (if any)

**Unmapped Tasks:** (if any)

**Metrics:**

- Total Requirements
- Total Tasks
- Coverage % (requirements with >=1 task)
- Ambiguity Count
- Duplication Count
- Critical Issues Count

### 7. Provide Next Actions

At end of report, output a concise Next Actions block:

- If CRITICAL issues exist: Recommend resolving before `/speckit-implement`
- If only LOW/MEDIUM: User may proceed, but provide improvement suggestions
- Provide explicit command suggestions: e.g., "Run /speckit-specify with refinement", "Run /speckit-plan to adjust architecture", "Manually edit tasks.md to add coverage for 'performance-metrics'"

### 8. Offer Remediation

Ask the user: "Would you like me to suggest concrete remediation edits for the top N issues?" (Do NOT apply them automatically.)

### 9. Check for extension hooks

After reporting, check if `.specify/extensions.yml` exists in the project root.
- If it exists, read it and look for entries under the `hooks.after_analyze` key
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

    **Optional Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```
  - **Mandatory hook** (`optional: false`):
    ```
    ## Extension Hooks

    **Automatic Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
- If no hooks are registered or `.specify/extensions.yml` does not exist, skip silently

## Operating Principles

### Context Efficiency

- **Minimal high-signal tokens**: Focus on actionable findings, not exhaustive documentation
- **Progressive disclosure**: Load artifacts incrementally; don't dump all content into analysis
- **Token-efficient output**: Limit findings table to 50 rows; summarize overflow
- **Deterministic results**: Rerunning without changes should produce consistent IDs and counts

### Analysis Guidelines

- **NEVER modify files** (this is read-only analysis)
- **NEVER hallucinate missing sections** (if absent, report them accurately)
- **Prioritize constitution violations** (these are always CRITICAL)
- **Use examples over exhaustive rules** (cite specific instances, not generic patterns)
- **Report zero issues gracefully** (emit success report with coverage statistics)

## Context

$ARGUMENTS


### Riff completion (instead of the upstream Next Actions, Remediation and Report steps that conflict)

1. **Self-review.** Check that every area in the Assessment table has a basis, every finding has evidence and one responsible stage, and your outcome follows from the OPEN findings.
2. **Analysis Record.** Set `Readiness result` to exactly one of `BLOCKED — MATERIAL FINDINGS` (at least one MATERIAL finding is OPEN), `DRAFT — ANALYSIS INCOMPLETE` (you could not finish; say what is missing) or `READY FOR G3 REVIEW` (no MATERIAL finding is OPEN). `Open blockers` lists the OPEN MATERIAL findings or `none`. List any OPEN advisory findings in the reasons so the approver sees them. There is no approval field. A script, not you, records which artifact revisions this analysis examined.
3. **Report** the outcome, the findings by severity with their responsible stage, and what you did not read. Do not say anything is approved.
4. **Next step.** Tell the developer to type `/exit` when finished. In the governed workflow the next step starts automatically after `/exit`: approval review when the analysis is ready, otherwise the earliest stage that must fix a finding. Do not ask them to run another skill or type a workflow command.
