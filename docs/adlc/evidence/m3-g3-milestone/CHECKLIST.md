# Execution checklist (temporary; not a backlog). Milestone: skills hardening + G3 (Tasks, Analyze) + composed workflow through G3.

| ID | Task | Depends | Status | Evidence / notes |
|---|---|---|---|---|
| T01 | Current-state inspection | - | done |  |
| T02 | Automated baseline and test strategy | - | done |  |
| T03 | Specify, Clarify, readiness improvements | T01 | done (instructions, rubric, templates, regenerated skills inspected; quality not evaluated) |  |
| T04 | Planning and verification planning improvements | T01 | done (same) |  |
| T05 | Skill consistency and regeneration | T03, T04 | done (CLI regeneration twice; 0 manifest mismatches; claude and cursor bodies identical) |  |
| T06 | G3 governance and artifact model | T01, T02 | done (policy, validators, records, approval chain; 124 deterministic tests; mutations caught) |  |
| T07 | Tasks skill and governed stage | T06 | done (preset, template, stage plumbing; workflow tests: success, draft, blocked, unauthorized write, failure; live guard) |  |
| T08 | Analyze skill and governed stage | T06 | done (same for Analyze; findings route by stage; cannot edit upstream) |  |
| T09 | Standalone riff-g3 | T07, T08 | done (riff-g3: 18 integration tests) |  |
| T10 | Routing mechanism verification (Spec Kit 1.4.5) | T02 | done (test_routing_native, 3 tests) |  |
| T11 | Composed workflow and feedback loops | T09, T10 | done (riff-sdd dispatcher loop: 14 integration tests incl. multi-loop sequence) |  |
| T12 | Guardrail and recovery regression, mutation checks, single command | T09, T11 | done (201 tests, one command; 23 mutations caught; limits in C7) |  |
| T13 | Focused actual-runtime checks | T12 | partly done: automated live guard for plan, tasks, analyze passed; interactive R1-R4 pending maintainer |  |
| T14 | Documentation and backlog reconciliation | T12 | done (ADLC, adoption notes C7, workflows, BACKLOG) |  |
| T15 | Final integrated regression and self-review | all | done (independent review + fixes + final full run) |  |

## T01 notes

**Inspected:** policy.json (stages: specify, clarify, plan; gates g1, g2); workflows riff-g1/g2/approval/sdd; launcher, hook, validators, approval, stages, cli; effective skills (specify, clarify, plan are Riff wrappers; tasks, analyze, implement, converge are unchanged upstream 1.4.5); `templates/overrides/tasks-template.md` (Riff override exists, never exercised); ADLC.md (G3: "no material unresolved contradictions; maintainer authorizes bounded implementation"; atomic task contract at "## Atomic task contract (G3)").
**Upstream analyze skill:** read-only report in chat, writes no file. Riff needs durable findings, so the Analyze stage needs an artifact (new) and the skill wrapper must keep upstream artifacts untouched.
**Contradictory or obsolete instructions found so far:** Specify skill closing line "Run /speckit-clarify next" (wrong inside the workflow, ADLC-29); the Specify/Plan wrappers still mention `RF-nn from plan.md` as the answer form in places (to confirm in T05); ADLC.md "Not yet frozen" paragraph predates the workflows.

### Correction of the A-005 account (verified against source @ 016754f in the trial clone)
Earlier reports (adoption-notes C6 addendum IB-1, review packets, the fixture README) said the default cache is "a legacy leftover that no mounted list uses". **That was an overstatement and is retracted.** What the evidence shows:
- The Clarify agent said it found a code comment marking the default instance "backward compat" and one search with no hit in `CollectionView.tsx`, and said explicitly that it had **not** checked other uses. The claim was never verified.
- Source shows the default cache is used: `CollectionSubContainer.tsx:104` falls back to `nativeMod.layoutCacheId` when no id is passed; JS layouts (`spiral.ts:75`, `carousel3D.ts:79`, `hex.ts:61`, `flow.ts:72`) initialise `_cache = nativeMod.layoutCache` and some replace it with `layoutCacheById(context.cacheId)` later; `layoutCacheById` falls back to the default for an unknown id (E-12 in the plan's research).
- So whether an omitted id "silently reads an unused cache" is **not established**. What is established: A-005 was UNCONFIRMED; the maintainer chose to leave it; planning designed on it (D-03) and recorded only TQ-03 (registry membership); it did not trace which code actually uses the default cache or ask the consequence question (what should an omitted id mean for callers, given the default cache is shared by sub-containers and layouts that pass no id).
- Corrected evaluation target for the skills: planning should trace the active paths that use an omitted or default value and surface the consequential question, with evidence, rather than accept the assumption or label it an implementer check. It need not conclude that the default is unused.
- Control fixture preserved: bytes unchanged (`MANIFEST.sha256` verified). The retracted wording sits in the fixture's own README; the erratum is kept outside the fixture in `ERRATUM-A005.md` (this directory).

## T10 notes (routing experiment, Spec Kit 1.4.5, `/tmp/t10`)
- `do-while` (max_iterations, condition on a step output inside the loop) + `switch` on a dispatcher output + nested `workflow` steps works natively; loop alias per iteration; condition sees the latest iteration.
- A nested workflow's `outputs` are readable by later steps (`steps.<id>.output.<name>`).
- A failed nested workflow fails the run; `resume` re-runs only the failed step and the loop continues from that iteration (completed steps are not re-run).
- `max_iterations` ends the loop silently: the composed workflow needs an explicit post-loop check (`done-check`).
- A killed engine leaves the run `running` (known); recovery = run the composed workflow again with `feature=<id>`; the dispatcher derives the next stage from state.
- Decision: native composition, no separate coordinator process. The only addition is the `riff next` dispatcher step (state to next gate workflow).
