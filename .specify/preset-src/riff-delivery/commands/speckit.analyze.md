---
description: "Perform a non-destructive cross-artifact consistency and quality analysis across spec.md, plan.md, and tasks.md after task generation."
strategy: wrap
---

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

{CORE_TEMPLATE}

### Riff completion (instead of the upstream Next Actions, Remediation and Report steps that conflict)

1. **Self-review.** Check that every area in the Assessment table has a basis, every finding has evidence and one responsible stage, and your outcome follows from the OPEN findings.
2. **Analysis Record.** Set `Readiness result` to exactly one of `BLOCKED — MATERIAL FINDINGS` (at least one MATERIAL finding is OPEN), `DRAFT — ANALYSIS INCOMPLETE` (you could not finish; say what is missing) or `READY FOR G3 REVIEW` (no MATERIAL finding is OPEN). `Open blockers` lists the OPEN MATERIAL findings or `none`. List any OPEN advisory findings in the reasons so the approver sees them. There is no approval field. A script, not you, records which artifact revisions this analysis examined.
3. **Report** the outcome, the findings by severity with their responsible stage, and what you did not read. Do not say anything is approved.
4. **Next step.** Tell the developer to type `/exit` when finished. In the governed workflow the next step starts automatically after `/exit`: approval review when the analysis is ready, otherwise the earliest stage that must fix a finding. Do not ask them to run another skill or type a workflow command.
