# Analysis: [FEATURE NAME]

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Test plan**: [test-plan.md](test-plan.md) | **Tasks**: [tasks.md](tasks.md) | **Source revision examined**: [sha] | **Date**: [DATE]

<!--
  RIFF TEMPLATE (project-local). Every section and field in this form always stays; write `None` when there is nothing.
  A script records which document versions this analysis examined; any later change to them makes the analysis stale and it is redone.
  Labels as in docs/adlc/requirements-readiness.md section 3 (SRC only for executable code with `file:lines @ sha`).
-->

## Part 1: read and approve this

### Needs your attention

- [What it is]. Why it matters: [...]. You can: [...].

### Summary

[A few plain lines: can this be built as written, and what you found.]

- **Requirements with a task**: [n of n covered]
- **Gaps**: [only the gaps: a requirement or planned test with no task, a task with no requirement. Or `None`]

### Findings

<!-- One entry for each finding. MATERIAL blocks G3 until it is fixed by the stage that owns it. ADVISORY stays visible to the approver. -->

None found

<!-- Example entry (copy it out of this comment only when you have a real one):

#### AF-01: [short title]
- **Status**: OPEN
- **Severity**: [MATERIAL | ADVISORY]
- **Responsible stage**: [requirements | design | verification | tasks]
- **Affects**: [document sections and IDs]
- **Finding**: [what is wrong or missing]
- **Evidence**: [document section or `file:lines @ sha`; label]
- **Question or decision needed**: [what the responsible stage must settle]
-->

### Analysis Record

- **Readiness result**: [BLOCKED — MATERIAL FINDINGS | DRAFT — ANALYSIS INCOMPLETE | READY FOR G3 REVIEW]. Reasons: [...]
- **Open blockers**: [open material AF IDs, or exactly `none`]

## Part 2: the record

### What was examined

[One short paragraph per area: requirements, assumptions and execution paths, design, verification, tasks. Say what you read in the source and what you did not.]

### Assessment

| Area | Result | Basis |
|---|---|---|
| Requirements: complete, consistent, observable acceptance | [sound / issues: AF-nn] | [evidence] |
| Material assumptions checked against source and actual execution paths | [sound / issues: AF-nn] | [evidence] |
| Design: relevant mechanisms, buildable without working the architecture out again | [sound / issues: AF-nn] | [evidence] |
| Verification: would the planned tests catch a wrong path, list or default, and contract, state and lifecycle failures | [sound / issues: AF-nn] | [evidence] |
| Tasks: coverage of requirements and tests, dependencies, scope, executability | [sound / issues: AF-nn] | [evidence] |
| Constitution and constraints: no conflict | [sound / issues: AF-nn] | [evidence] |
| Would an executor have to make a design decision or rediscover the architecture? | [no / yes: AF-nn] | [evidence] |
