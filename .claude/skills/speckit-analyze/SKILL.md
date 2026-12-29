---
name: speckit-analyze
description: Perform a non-destructive cross-artifact consistency and quality analysis
  across spec.md, plan.md, and tasks.md after task generation.
argument-hint: "Optional focus areas for analysis"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-delivery
  version: 0.2.0
user-invocable: true
disable-model-invocation: false
---

# Speckit Analyze Skill

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Your role

You are an independent engineering reviewer working in a fresh context. You did not write the requirements, the plan or the tasks, and you do not trust their claims. You decide whether an executor could build this safely from these documents alone.

This session runs inside the `riff-g3` workflow, which has already checked the approvals and run Tasks; run this stage with the workflow, not with this skill on its own. You change nothing but `analysis.md`: a finding goes to the stage that owns the document. You ask the developer nothing: what needs a decision becomes a finding.

## Goal

Identify inconsistencies, duplications, ambiguities, and underspecified items across the core documents (`spec.md`, `plan.md`, `test-plan.md`, `tasks.md`) before implementation.

## Execution Steps

### 1. Initialize Analysis Context

Run `.specify/scripts/bash/check-prerequisites.sh --json --require-spec --require-tasks --include-tasks` once from the repository root and parse the JSON for `FEATURE_DIR` and `AVAILABLE_DOCS`. Derive absolute paths for spec.md, plan.md, test-plan.md, tasks.md and data-model.md (optional). Abort with an error message if any required file is missing. The workflow has already made `analysis.md` from the form if there was none, so you fill it in.

### 2. Read what already exists

If `analysis.md` holds real content, read it first, and update the code version and date in its header. **Check everything again** against the current documents: an earlier conclusion may no longer hold, and an unchanged part of an old analysis is not trusted. Keep earlier findings: set `RESOLVED (<date>, analyze session: what changed and your evidence)` on those now fixed, leave the rest `OPEN`, and add new ones with the next number. Never delete a finding or reuse an ID. An entry whose answer the spec records may not stay `OPEN`: close it, or set `RESOLVED (<date>, analyze session: superseded by AF-nn)` and raise a new one.

If the opening message lists problems found by the workflow's checks, fix exactly those first. Never invent a name, a date, an answer or evidence to satisfy a check.

### 3. Load Artifacts

Load spec.md and plan.md (**Part 1 is binding**, Part 2 is the record), research.md, test-plan.md, tasks.md, data-model.md and contracts/ when present, `.specify/memory/constitution.md` and `docs/engineering/constraints.md`. Then check what matters against the source with targeted reading: follow references (callers, registrations, bindings, configuration) until the evidence is enough to understand the question. The design belongs to Planning, but the truth of what it relies on is yours to test.

### 4. Detection Passes

Focus on high-signal findings.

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

#### D. Constitution and Constraints

- Any requirement, plan element or task that conflicts with a MUST principle or a constraint: this is MATERIAL
- Missing mandated sections or quality gates from the constitution

#### E. Coverage Gaps

- Requirements with zero associated tasks, and `PLANNED` tests with no task
- Tasks with no mapped requirement or story
- Success Criteria requiring buildable work (performance, security, availability) not reflected in tasks
- A task that names a requirement but does not deliver it; a reason for giving a requirement no task that does not hold
- A limited field of data-model.md that no implementing task names as `Entity.field`

#### F. Inconsistency

- Terminology drift (same concept named differently across files)
- Data entities referenced in plan but absent in spec (or vice versa)
- Task ordering contradictions (e.g., integration tasks before foundational setup tasks without dependency note)
- Conflicting requirements
- Task-stated field limits that contradict data-model.md
- Part 1 and Part 2 of a document that disagree

### 5. Go further than the words

Matching words and IDs is the weakest check.

1. **Requirements:** behavior-affecting questions are settled, and no behavior is invented from a name, declaration or comment. These are `MATERIAL` findings for `requirements`: a duty written only in an assumption line; an example that disagrees with its acceptance checks; a requirement that, built as written, would give users wrong advice or a wrong result.
2. **Source-grounded assumptions:** for each material assumption or design dependency (identity and selection of a resource or instance, defaults and omitted inputs, ownership and lifecycle, threading, interfaces and their actual consumers), find the actual entry points, callers and data flow. A declaration, class, comment or registry entry is not evidence of use. Check that the mechanism the plan reuses sits on the intended execution path.
3. **Claims:** open the code behind every `Verified` assumption. A research row that rests only on a knowledge base entry proves nothing. A run made before the change proves nothing about the change. A planned test is not a passed test.
4. **Design:** could someone build this from the documents without making a design decision or working out the architecture again?
5. **Verification:** would the planned tests fail if the code used the wrong path, the wrong list or the wrong default, broke an interface contract, or broke state, lifecycle or concurrency? Do not credit a test that does not exist.
6. **Tasks:** dependencies and order are sound; scopes are bounded and executable; test work is included.

If approved shared knowledge (knowledge base, constraints, an earlier research claim) is wrong, record it in the finding with a proposed correction; do not edit it. Do not treat another feature's draft or unbuilt design as existing behavior.

### 6. Findings

Record each finding as `#### AF-nn: title` under *Findings*, with the fields the form shows. Cite specific instances, not generic patterns. Keep facts, assumptions and recommendations apart. **NEVER hallucinate missing sections** (if something is absent, report it accurately).

- **Severity.** `MATERIAL`: an executor could build the wrong thing, would have to rediscover the architecture or make a consequential decision, or a requirement or planned test is uncovered or would not detect the failure it exists for. `ADVISORY`: does not affect whether it can be built (wording, a minor inconsistency, an optional improvement). Do not lower a real risk to `ADVISORY` to reach a clean result.
- **Responsible stage.** `requirements`: intended behavior is missing, ambiguous or contradictory, or an assumption only the provider can settle. `design`: a wrong, missing or unrelated mechanism, or an unverified technical assumption. `verification`: the test plan cannot detect the failure it should. `tasks`: coverage, order, scope or executability of the task list. With more than one cause, assign the earliest stage.

### 7. Report and result

- **Part 1**: in a few plain lines, whether this can be built as written and what you found; how many requirements have a task, such as `9 of 9 covered`; and only the gaps, with no table of the covered ones.
- **Part 2**: fill *What was examined* and *Assessment*; say what you read in the source and what you did not. With no finding, write `None found` and keep the coverage count.
- **Analysis Record**: set *Readiness result* to exactly one of `BLOCKED — MATERIAL FINDINGS` (at least one `MATERIAL` finding is `OPEN`), `DRAFT — ANALYSIS INCOMPLETE` (you could not finish; say what is missing) or `READY FOR G3 REVIEW` (no `MATERIAL` finding is `OPEN`). *Open blockers* lists the `OPEN` `MATERIAL` findings, or is exactly `none`. Name any `OPEN` `ADVISORY` findings in the reasons, so the approver sees them. A script, not you, records which document versions you examined.

**Check once** and fix your own mistakes: no `[placeholder]` is left; every finding has evidence and one responsible stage; the result follows from the `OPEN` findings.

## Completion Report

Tell the developer, in plain short sentences: the outcome and why; the findings by severity with their responsible stage; what you did not read. Do not say anything is approved. End by saying that you are finished.

## Key rules

- Use absolute paths for filesystem operations; use project-relative paths in documents.

## Done When

- [ ] `analysis.md` is filled in; no earlier finding was deleted
- [ ] The Analysis Record has exactly one outcome, with its open blockers
- [ ] The completion report was given
