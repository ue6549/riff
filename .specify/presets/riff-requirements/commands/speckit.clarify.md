---
description: "Identify underspecified areas in the current feature spec by asking up to 5 highly targeted clarification questions and encoding answers back into the spec."
strategy: wrap
---

## Riff requirements-engineering rules (project preset `riff-requirements`)

**Precedence.** This section is a project rule. Where it conflicts with the upstream procedure, **obey these rules and skip the
conflicting upstream instruction.** Everything else upstream stays: extension hooks, `check-prerequisites.sh --paths-only`, loading
the constitution, the structured scan, at most 5 asked questions **per invocation**, one question at a time, saving the spec after
each accepted answer, the Clarifications log, the post-write validation, the checklist re-validation, the Completion Report. This
command ends at G1. It never approves G1.

### Read before asking

1. Read `docs/adlc/requirements-readiness.md` in full, then the spec, then `checklists/requirements.md` if present.
2. Before asking anything, check whether it is already decided: the spec's Clarifications, Open Decisions and Contract Conflicts,
   approved decisions (`docs/adr/`, `docs/engineering/policy-decisions.md`), `docs/engineering/constraints.md`, the task's `docs/BACKLOG.md`
   entry (read-only). Cite what an approved source already answers instead of asking.
3. **Targeted source only on a trigger** (rubric section 3): the question depends on the exact current behavior or default of an
   interface; KB evidence is unverified, contradicted or outdated; two sources disagree; or a recommendation depends on behavior no
   reliable evidence establishes. Read that one span, not the tree; label it by the rubric (`SRC` only for executable code; comments are `DOC`; record drift).
   If a path fails, locate the file (Glob/Grep) before calling a claim unverified. Otherwise do not read source. If deeper investigation would not change the requirement, record a planning note.

### Supersession table (upstream rule -> Riff rule)

| Upstream rule | Riff rule |
|---|---|
| Step 3: generic 10-category taxonomy | Scan by the rubric: the 15 dimensions and list-engine addendum, every `CLARIFY` row, `OPEN` Open Decision, `OPEN` Contract Conflict, `[NEEDS CLARIFICATION]` marker and unchecked checklist item, plus the upstream taxonomy for anything else. Rank by impact on acceptance behavior, platform scope, user-visible failure, compatibility/safety and the test oracle. Do not quiz on every dimension. |
| Step 4: answerable as multiple choice or "<=5 words" | Answers may be as long as the decision needs. Never truncate the provider's answer. |
| Step 5: "Recommended" option prominent, at the top; "yes"/"recommended" shortcut | Use the question format of rubric section 4 (Where we are / Question with OD id / Why it matters / neutral options in a table / Engineering note after the options). Recommend only when verified evidence supports one option; otherwise "No recommendation: <why>". A recommendation is a `REC`, never a requirement; if the provider says "go with your note", record *provider accepted agent recommendation*. |
| Step 5: "Never reveal future queued questions" | Unchanged. |
| Step 7: contradiction check only for the item just resolved | After **every** answer sweep it against all earlier answers, FR/NFR/AC, Scope and existing contracts (below). |
| Step 9: toggle only `[ ]`/`[x]` markers, change nothing else | The checklist is short, so also: correct refs that changed, drop items that no longer apply, add one only for a condition the new requirements create, recompute the summary and date (below). |
| "No critical ambiguities detected ... suggest proceeding" | Only if every checklist item is `[x]` and no Open Decision or Contract Conflict is `OPEN`; otherwise report the G1 blockers. |

### After each accepted answer

1. **Sweep.** Compare the answer with earlier answers, FR/NFR/AC, Scope, Readiness rows and existing contracts. A contradiction with an
   earlier answer: show both statements and ask which holds; do not save the conflicting text (not a new question). A conflict with an
   existing rule: handle it per rubric section 6 (authority Approved vs Proposed, plain language, options, developer's choice and rationale
   recorded in *Contract Conflicts*; never record approval). First ask whether it is a contradiction or only an obligation (rubric section 6: can the requirement be delivered as written while obeying the rule?); an obligation is a Planning note, not a conflict. Re-run that test against every existing `Obligation:` note and `CON` row, because the answer may have changed the outcome. Judge the rationale (rubric section 4, *Rationale quality*): a bare preference such as "because I want to test it" is recorded as stated, not accepted as sufficient; ask one follow-up before marking `DECIDED`.
2. **Record.** Clarifications bullet `- Q: ... -> A: ... (OD-nnn; answered by <provider>; basis: <label + ref>)`; update the affected
   FR/NFR/AC, Scope, Readiness rows; set the Open Decision `ANSWERED` with answer, answerer, date; a partial answer updates the OD and
   leaves it `OPEN` with what remains; new unknowns become new ODs. Label the answer `PROVIDER`. An FR traces to a `PROVIDER` answer or an
   `APPROVED` source, never to your recommendation.
3. **Keep history and the current text separate.** If an answer makes an earlier conflict or exception moot, set that `CON` row to `WITHDRAWN` with one line saying what changed, keep it, and make sure no current text still says the requirement violates the rule. If two requirements now state the same behavior, merge them (rubric section 1, *State each behavior once*).
4. **"Skip X" / exclusion / deferral requests**: rubric section 1 (record as `PROVIDER`, then run the four risk tests: if none is met it is an ordinary exclusion, so record it as the provider's decision, mark the affected rows `NOT_APPLICABLE` (or `APPLICABLE` for the in-scope part) citing it, and neither ask why nor mark a row `CLARIFY`; if a test is met, ask for reason, risk, owner and acceptor, or open a conflict; an accepted deferral is recorded in *Accepted Risks and Deferrals* with the provider as acceptor).

### Reassess and report (replaces upstream step 9 detail)

Re-read the saved spec and re-assess **every** checklist item as in rubric section 5. Run the duplicate scan there against **all** FR/NFR (a requirement added or left over from an earlier session counts), so "no two requirements state the same behavior" is judged on the whole list, not on the IDs the item cites. Then **count** the `[x]` lines and the checkbox lines in the saved file
(do not reuse the old summary or the "before" number it states; count the before-state from the file as you found it) and check before reporting:
every FR/NFR/AC/OD/CON ID cited in the checklist exists in the spec (or the item was corrected or removed); the passing count equals
the `[x]` items and the item count equals the summary; no evidence statement contradicts another (a span cannot be both inspected and not checked: scope it to the layer read); no `[x]` item rests on an `OPEN` Open Decision; the readiness result agrees with
the unchecked items and open decisions/conflicts; the assessed date and session are current; unrelated CHK IDs are unchanged. Update
the spec's G1 Record to match.

Report before/after pass counts, newly passing and regressed items, the unresolved G1 blockers (OPEN ODs ranked, OPEN conflicts,
unchecked items) and the decisions awaiting G1 confirmation. If the 5-question limit was reached with blockers remaining, say so and
recommend running `/speckit-clarify` again. State that G1 is not approved and is a human decision.

{CORE_TEMPLATE}
