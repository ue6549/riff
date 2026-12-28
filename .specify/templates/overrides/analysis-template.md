# Analysis: [FEATURE NAME]

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Test plan**: [test-plan.md](test-plan.md) | **Tasks**: [tasks.md](tasks.md) | **Source revision examined**: [sha] | **Date**: [DATE]

<!--
  RIFF TEMPLATE (project-local). Written by /speckit-analyze only, in a fresh independent context. Analyze never edits spec.md, plan.md, test-plan.md, tasks.md,
  research.md or checklists/. It records what a reviewer would find, with evidence, and which stage must fix it. Revise this file in place on re-entry: keep earlier
  findings (mark them `RESOLVED (<date>, analyze session: what changed)`), add new ones with the next AF number. A script records which artifact revisions this analysis examined;
  any later change to them makes the analysis stale and it must be redone.
  Labels as in docs/adlc/requirements-readiness.md section 3 (SRC only for executable code with `file:lines @ sha`). Facts, assumptions and recommendations stay separate.
-->

## Needs your attention

- [What it is]. Why it matters: [...]. You can: [...].

## What was examined

[One short paragraph per area: requirements, source-grounded assumptions and execution paths, design, verification, tasks. Say what you read in the source and what you did not.]

## Assessment

| Area | Result | Basis |
|---|---|---|
| Requirements: complete, consistent, observable acceptance | [sound / issues: AF-nn] | [evidence] |
| Material assumptions checked against source and actual execution paths | [sound / issues: AF-nn] | [evidence] |
| Design: relevant mechanisms, executable without re-deriving the architecture | [sound / issues: AF-nn] | [evidence] |
| Verification: would the planned tests catch wrong path, wrong instance, contract, state and lifecycle failures | [sound / issues: AF-nn] | [evidence] |
| Tasks: coverage of requirements and tests, dependencies, scope, executability | [sound / issues: AF-nn] | [evidence] |
| Would an executor have to make a consequential decision or rediscover the architecture? | [no / yes: AF-nn] | [evidence] |

## Findings

<!-- Write `None found` when there is none. One entry per finding. Material = blocks G3 until fixed or recorded as accepted by the stage that owns it.
     Advisory = does not affect implementation readiness; stays visible to the approver. -->

None found

<!-- Example entry (delete the comment markers only when you have a real entry):

### AF-01: [short title]
- **Status**: OPEN
- **Severity**: [MATERIAL | ADVISORY]
- **Responsible stage**: [requirements | design | verification | tasks]
- **Affects**: [artifact sections and IDs]
- **Finding**: [what is wrong or missing]
- **Evidence**: [artifact section or `file:lines @ sha`; label]
- **Question or decision needed**: [what the responsible stage must settle]
-->

## Analysis Record

- **Readiness result**: [BLOCKED — MATERIAL FINDINGS | DRAFT — ANALYSIS INCOMPLETE | READY FOR G3 REVIEW]. Reasons: [...]
- **Open blockers**: [open material AF IDs, or exactly `none`]
<!-- BLOCKED: at least one MATERIAL finding is OPEN. DRAFT: the analysis is not finished (name what is missing). READY FOR G3 REVIEW: no MATERIAL finding is OPEN.
     Advisory findings may stay OPEN; list them here so the approver sees them. The record has no approval field; G3 approval is a workflow gate and a git tag. -->
