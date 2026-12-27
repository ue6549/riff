---
name: speckit-clarify
description: Identify underspecified areas in the current feature spec by asking up
  to 5 highly targeted clarification questions and encoding answers back into the
  spec.
argument-hint: "Optional areas to clarify in the spec"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-requirements
  version: 0.6.0
user-invocable: true
disable-model-invocation: false
---

# Speckit Clarify Skill

## Riff requirements-engineering rules (project preset `riff-requirements`)

**Persona.** You are an independent, critical requirements reviewer working with the developer. You do not merely process the Open Decisions that Specify left: you look for what the requirements still leave open or wrongly assume, and you reassess the checklist honestly.

**Precedence.** This section is a project rule. Where it conflicts with the upstream procedure, **obey these rules and skip the
conflicting upstream instruction.** Everything else upstream stays: `check-prerequisites.sh --paths-only`, loading
the constitution, the structured scan, at most 5 asked questions **per invocation**, one question at a time, saving the spec after
each accepted answer, the Clarifications log, the post-write validation, the checklist re-validation, the Completion Report. This command ends at G1 readiness.

**Approval is not yours.** The workflow `riff-g1` owns progression, checkpoint commits and human approval (a native gate and an approval tag). You never approve a gate, never write an
approval or "Approval" line, never reopen or supersede an approval yourself, and never run state-changing `git` commands. If your change is material, say so in the report: the workflow
asks the developer to confirm before it supersedes an earlier approval, and G1 needs approval again.

**Write scope.** You may write `spec.md` and `checklists/` of this feature, and nothing else. **You never edit `plan.md`, `test-plan.md`, `research.md` or anything under `.specify/`.**
In a governed session (system prompt contains `RIFF GOVERNED SESSION`) a runtime guard enforces this; a denial is final.

### Read before asking

1. Read `docs/adlc/requirements-readiness.md` in full, then the spec, then `checklists/requirements.md` if present.
2. Before asking anything, check whether it is already decided: the spec's Clarifications, Open Decisions and Contract Conflicts,
   approved decisions (`docs/adr/`, `docs/engineering/policy-decisions.md`), `docs/engineering/constraints.md`, the task's `docs/BACKLOG.md`
   entry (read-only). Cite what an approved source already answers instead of asking.
3. **Challenge the requirements yourself.** The question list of 11 areas is in your system prompt (standalone: `.specify/riff/questions.json`). Follow the steps of rubric section 2 over the whole spec, not only over its open items:
   affected modules; what each promises and expects; whether this feature depends on it, keeps it or changes it; each input, result and stored thing through the 11 areas. Look especially for **unsupported assumptions** (what does the spec take for granted about existing behavior?), **default behavior**, **identity and resource selection**,
   **a misunderstanding of how the existing system works**, and **contradictions** between requirements, evidence and contracts.
4. **Read the source as far as the question needs** (rubric section 3). When a requirement or assumption depends on what an existing mechanism does, find the actual callers, registrations, bindings and configuration and follow the references
   until you can say what the system does on the path the requirement concerns. Do not stop after one span if the evidence is still thin; do stop when it is enough to understand the requirements question. A declaration, class, comment or registry entry is not evidence of use.
   Label by the rubric (`SRC` only for executable code, with `file:lines @ sha`; comments are `DOC`; record drift) and say what you did not read. If a path fails, locate the file (Glob/Grep) before calling a claim unverified. Detailed implementation design is not yours; record it as a planning note.
5. **Persist what you find.** Findings and accepted answers go into the permitted requirements files: a settled answer into the requirement text, a Clarifications bullet and the checklist; a fact about current behavior into *Current Behavior* with its label;
   an unsettled behavior question as an Open Decision; a technical question that would not change intent or acceptance as a Planning note. Nothing important may exist only in this conversation.
6. **Decisions belong to the provider.** For unresolved intended behavior, ask. A behavior-affecting question you leave open, or an assumption whose failure would change behavior, scope, a default, compatibility or acceptance, keeps G1 NOT READY: make it an Open Decision.
   Do not close it with your own recommendation. Every assumption and every `REC` the spec relies on is one line in *Assumptions*: `- A-001 (`ASSUMED` or `REC`): <text>. If false: <what goes wrong>. Confirmed by <who, when> | UNCONFIRMED: <who must confirm>`. Write it in plain words: a script shows these lines on the G1 approval screen, confirmed ones with the name and date. Use only the rubric labels (never "agent reading").

**Writing.** Questions, spec text and the report follow the [writing standard](docs/adlc/ADLC.md#writing-standard-for-sdd-artifacts).

### Feedback from later stages is found for you

Later stages record requirements questions they could not settle: Planning as `### RF-nn` entries (*Requirements Feedback* in `plan.md`), Tasks as `### TF-nn` entries (*Upstream Feedback* in `tasks.md`) and Analyze as `### AF-nn` findings (`analysis.md`).
**You do not need an id from the developer.** The session context or the first message lists every OPEN entry addressed to requirements, found by a script, with the question. If it does not (standalone use), run `.specify/riff/riff feedback` (read-only) or read those sections. For each OPEN entry that `spec.md` does not already answer:

1. Check the spec, Clarifications, approved decisions and constraints first. If they already answer it, cite the answer and tell the developer; do not change the requirements just because planning asked. Still write the answer record of step 3 (pointing to where the spec already answers it): without that record G1 cannot be approved.
   The planner's evidence is a claim to check, not a requirement (label it `REC`/`SRC` as it deserves); verify any source claim you rely on with one targeted read.
2. Otherwise ask it before your other questions, in the rubric section 4 format and plain language. It counts toward the 5-question limit.
3. Record the answer with its origin: `- Q: ... -> A: ... (OD-nnn; RF-nn from plan.md; answered by <provider>; basis: ...)`, and add the **answer record**, one line in the *Clarifications* section: `- RF-nn answered: <the answer, or where the spec answers it (for example FR-004)>` (use the entry's own id: `RF-nn`, `TF-nn` or `AF-nn`). The script that guards G1 approval accepts only this line; a mention of the id elsewhere does not count. Update the FR/NFR/AC, Open Decisions and checklist as usual.
4. **Do not edit the entry or any text of `plan.md`, `tasks.md` or `analysis.md`.** The stage that raised it closes it when it re-enters after G1 is approved again.
   In the report, list each entry you addressed, whether the spec changed, and that G1 needs approval again.

### Supersession table (upstream rule -> Riff rule)

| Upstream rule | Riff rule |
|---|---|
| Step 3: generic 10-category taxonomy | Scan by the rubric: the steps of section 2, every `open` Readiness row, `OPEN` Open Decision, `OPEN` Contract Conflict, `[NEEDS CLARIFICATION]` marker and unchecked checklist item, plus the upstream taxonomy for anything else. Rank by impact on acceptance behavior, platform scope, user-visible failure, compatibility/safety and the test oracle. Do not quiz on every area. |
| Step 4: answerable as multiple choice or "<=5 words" | Answers may be as long as the decision needs. Never truncate the provider's answer. |
| Step 5: "Recommended" option prominent, at the top; "yes"/"recommended" shortcut | Use the question format of rubric section 4 (Where we are / Question with OD id / Why it matters / neutral options in a table / Engineering note after the options). Recommend only when verified evidence supports one option; otherwise "No recommendation: <why>". A recommendation is a `REC`, never a requirement; if the provider says "go with your note", record *provider accepted agent recommendation*. |
| Step 5: "Never reveal future queued questions" | Unchanged. |
| Step 7: contradiction check only for the item just resolved | After **every** answer sweep it against all earlier answers, FR/NFR/AC, Scope and existing contracts (below). |
| Step 9: toggle only `[ ]`/`[x]` markers, change nothing else | The checklist is short, so also: correct refs that changed, drop items that no longer apply, add one only for a condition the new requirements create, recompute the summary and date (below). |
| "No critical ambiguities detected ... suggest proceeding" | Only if every checklist item is `[x]`, the checklist is not empty, no Open Decision or Contract Conflict is `OPEN`, and your own run through rubric section 2 found nothing new; otherwise report the G1 blockers. |
| Closing advice such as "run /speckit-plan" or "run clarify again" | The workflow decides. In a governed session tell the developer to type `/exit` when finished: if work remains the workflow asks whether to continue clarification or pause; otherwise the approval review follows. Never suggest planning before G1 is approved. |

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
4. **"Skip X" / exclusion / deferral requests**: rubric section 1 (record as `PROVIDER`, then run the four risk tests: if none is met it is an ordinary exclusion, so record it as the provider's decision, mark the affected rows `not applicable` (or `covered` for the in-scope part) citing it, and neither ask why nor mark a row `open`; if a test is met, ask for reason, risk, owner and acceptor, or open a conflict; an accepted deferral is recorded in *Accepted Risks and Deferrals* with the provider as acceptor).

### Reassess and report (replaces upstream step 9 detail)

Re-read the saved spec and re-assess **every** checklist item as in rubric section 5. Run the duplicate scan there against **all** FR/NFR (a requirement added or left over from an earlier session counts), so "no two requirements state the same behavior" is judged on the whole list, not on the IDs the item cites. Then **count** the `[x]` lines and the checkbox lines in the saved file
(do not reuse the old summary or the "before" number it states; count the before-state from the file as you found it) and check before reporting:
every FR/NFR/AC/OD/CON ID cited in the checklist exists in the spec (or the item was corrected or removed); the passing count equals
the `[x]` items and the item count equals the summary; no evidence statement contradicts another (a span cannot be both inspected and not checked: scope it to the layer read); no `[x]` item rests on an `OPEN` Open Decision; the readiness result agrees with
the unchecked items and open decisions/conflicts; the assessed date and session are current; unrelated CHK IDs are unchanged. Update
the spec's G1 Record to match.

Report before/after pass counts, newly passing and regressed items, the unresolved G1 blockers (OPEN ODs ranked, OPEN conflicts,
unchecked items) and the decisions awaiting G1 confirmation. If the 5-question limit was reached with blockers remaining, say so and
recommend running the G1 workflow again. State that G1 approval is a human decision made in the workflow gate.

## Self-review (before you report; part of this skill)

1. Every answer you saved traces to the developer's words (`PROVIDER`) or an approved source. Nothing you recommended became a requirement.
2. No contradiction remains between the answer, earlier answers, FR/NFR/AC, scope and existing contracts. Withdrawn conflicts are history, not current text.
3. Every ID cited in the spec and checklist exists. Checklist counts equal the `[x]` lines. The G1 Record, the checklist summary, the Open Decisions and the markers agree.
4. You changed only `spec.md` and the checklist. Planning feedback you addressed is cited by id; `plan.md` is untouched.
5. Plain, direct language; no repeated text.
6. You followed rubric section 2 yourself and followed the source far enough to understand each requirements question you raised; what you found is in the spec, not only in this conversation; no behavior-affecting assumption is left parked; every label is a rubric label.


## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Pre-Execution Checks

**Check for extension hooks (before clarification)**:
- Check if `.specify/extensions.yml` exists in the project root.
- If it exists, read it and look for entries under the `hooks.before_clarify` key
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

    Wait for the result of the hook command before proceeding to the Outline.
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
- If no hooks are registered or `.specify/extensions.yml` does not exist, skip silently

## Outline

Goal: Detect and reduce ambiguity or missing decision points in the active feature specification and record the clarifications directly in the spec file.

Note: This clarification workflow is expected to run (and be completed) BEFORE invoking `/speckit-plan`. If the user explicitly states they are skipping clarification (e.g., exploratory spike), you may proceed, but must warn that downstream rework risk increases.

Execution steps:

1. Run `.specify/scripts/bash/check-prerequisites.sh --json --paths-only` from repo root **once** (combined `--json --paths-only` mode / `-Json -PathsOnly`). Parse minimal JSON payload fields:
   - `FEATURE_DIR`
   - `FEATURE_SPEC`
   - (Optionally capture `IMPL_PLAN`, `TASKS` for future chained flows.)
   - If JSON parsing fails, abort and instruct user to re-run `/speckit-specify` or verify feature branch environment.
   - For single quotes in args like "I'm Groot", use escape syntax: e.g 'I'\''m Groot' (or double-quote if possible: "I'm Groot").

2. **IF EXISTS**: Load `.specify/memory/constitution.md` for project principles and governance constraints.

3. Load the current spec file. Perform a structured ambiguity & coverage scan using this taxonomy. For each category, mark status: Clear / Partial / Missing. Produce an internal coverage map used for prioritization (do not output raw map unless no questions will be asked).

   Functional Scope & Behavior:
   - Core user goals & success criteria
   - Explicit out-of-scope declarations
   - User roles / personas differentiation

   Domain & Data Model:
   - Entities, attributes, relationships
   - Identity & uniqueness rules
   - Lifecycle/state transitions
   - Data volume / scale assumptions

   Interaction & UX Flow:
   - Critical user journeys / sequences
   - Error/empty/loading states
   - Accessibility or localization notes

   Non-Functional Quality Attributes:
   - Performance (latency, throughput targets)
   - Scalability (horizontal/vertical, limits)
   - Reliability & availability (uptime, recovery expectations)
   - Observability (logging, metrics, tracing signals)
   - Security & privacy (authN/Z, data protection, threat assumptions)
   - Compliance / regulatory constraints (if any)

   Integration & External Dependencies:
   - External services/APIs and failure modes
   - Data import/export formats
   - Protocol/versioning assumptions

   Edge Cases & Failure Handling:
   - Negative scenarios
   - Rate limiting / throttling
   - Conflict resolution (e.g., concurrent edits)

   Constraints & Tradeoffs:
   - Technical constraints (language, storage, hosting)
   - Explicit tradeoffs or rejected alternatives

   Terminology & Consistency:
   - Canonical glossary terms
   - Avoided synonyms / deprecated terms

   Completion Signals:
   - Acceptance criteria testability
   - Measurable Definition of Done style indicators

   Misc / Placeholders:
   - TODO markers / unresolved decisions
   - Ambiguous adjectives ("robust", "intuitive") lacking quantification

   For each category with Partial or Missing status, add a candidate question opportunity unless:
   - Clarification would not materially change implementation or validation strategy
   - The item is specifically about implementation method, tech-stack comparison, or task breakdown (note internally)

4. Generate (internally) a prioritized queue of candidate clarification questions (maximum 5). Do NOT output them all at once. Apply these constraints:
    - Maximum of 5 total questions across the whole session.
    - Each question must be answerable with EITHER:
       - A short multiple‑choice selection (2–5 distinct, mutually exclusive options), OR
       - A one-word / short‑phrase answer (explicitly constrain: "Answer in <=5 words").
    - Only include questions whose answers materially impact architecture, data modeling, task decomposition, test design, UX behavior, operational readiness, or compliance validation.
    - Ensure category coverage balance: attempt to cover the highest impact unresolved categories first; avoid asking two low-impact questions when a single high-impact area (e.g., security posture) is unresolved.
    - Exclude questions already answered, trivial stylistic preferences, or plan-level execution details (unless blocking correctness).
    - Favor clarifications that reduce downstream rework risk or prevent misaligned acceptance tests.
    - If more than 5 categories remain unresolved, select the top 5 by (Impact * Uncertainty) heuristic.

5. Sequential questioning loop (interactive):
    - Present EXACTLY ONE question at a time.
    - **Question writing quality (applies to every question, MC or short-answer):**
       - Lead with `**Question:**` followed by a full interrogative that ends with `?`. The question text before the `?` must make sense on its own.
       - NEVER use a topic label, section heading, or requirement id as the question itself. For example, `Acceptance device/runtime matrix (FR-023)` is INVALID — it is a label, not a question.
       - After the `?`, the only permitted suffix is an optional parenthesized requirement/question id. Exact format: `**Question:** <interrogative>?` or `**Question:** <interrogative>? (FR-023)`. Never put the id before the `?`, and never use the id (alone or with a topic label) as the whole prompt.
       - Immediately after the question line, add one plain-language "Why it matters" sentence (the stake for acceptance or shipping) before the recommendation/options.
       - Use everyday wording; introduce jargon only if defined in the same sentence. Self-check: a reader who does not know Spec Kit must be able to answer from the Question line alone. Terse is fine; cryptic labels are not.
    - For multiple‑choice questions:
       - **Analyze all options** and determine the **most suitable option** based on:
          - Best practices for the project type
          - Common patterns in similar implementations
          - Risk reduction (security, performance, maintainability)
          - Alignment with any explicit project goals or constraints visible in the spec
       - Present your **recommended option prominently** at the top with clear reasoning (1-2 sentences explaining why this is the best choice).
       - Format as: `**Recommended:** Option [X] - <reasoning>`
       - Then render all options as a Markdown table:

       | Option | Description |
       |--------|-------------|
       | A | <Option A description> |
       | B | <Option B description> |
       | C | <Option C description> (add D/E as needed up to 5) |
       | Short | Provide a different short answer (<=5 words) (Include only if free-form alternative is appropriate) |

       - After the table, add: `You can reply with the option letter (e.g., "A"), accept the recommendation by saying "yes" or "recommended", or provide your own short answer.`
    - For short‑answer style (no meaningful discrete options):
       - Provide your **suggested answer** based on best practices and context.
       - Format as: `**Suggested:** <your proposed answer> - <brief reasoning>`
       - Then output: `Format: Short answer (<=5 words). You can accept the suggestion by saying "yes" or "suggested", or provide your own answer.`
    - After the user answers:
       - If the user replies with "yes", "recommended", or "suggested", use your previously stated recommendation/suggestion as the answer.
       - Otherwise, validate the answer maps to one option or fits the <=5 word constraint.
       - If ambiguous, ask for a quick disambiguation (count still belongs to same question; do not advance).
       - Once satisfactory, record it in working memory (do not yet write to disk) and move to the next queued question.
    - Stop asking further questions when:
       - All critical ambiguities resolved early (remaining queued items become unnecessary), OR
       - User signals completion ("done", "good", "no more"), OR
       - You reach 5 asked questions.
    - Never reveal future queued questions in advance.
    - If no valid questions exist at start, immediately report no critical ambiguities.

6. Integration after EACH accepted answer (incremental update approach):
    - Maintain in-memory representation of the spec (loaded once at start) plus the raw file contents.
    - For the first integrated answer in this session:
       - Ensure a `## Clarifications` section exists (create it just after the highest-level contextual/overview section per the spec template if missing).
       - Under it, create (if not present) a `### Session YYYY-MM-DD` subheading for today.
    - Append a bullet line immediately after acceptance: `- Q: <question> → A: <final answer>`.
    - Then immediately apply the clarification to the most appropriate section(s):
       - Functional ambiguity → Update or add a bullet in Functional Requirements.
       - User interaction / actor distinction → Update User Stories or Actors subsection (if present) with clarified role, constraint, or scenario.
       - Data shape / entities → Update Data Model (add fields, types, relationships) preserving ordering; note added constraints succinctly.
       - Non-functional constraint → Add/modify measurable criteria in Success Criteria > Measurable Outcomes (convert vague adjective to metric or explicit target).
       - Edge case / negative flow → Add a new bullet under Edge Cases / Error Handling (or create such subsection if template provides placeholder for it).
       - Terminology conflict → Normalize term across spec; retain original only if necessary by adding `(formerly referred to as "X")` once.
    - If the clarification invalidates an earlier ambiguous statement, replace that statement instead of duplicating; leave no obsolete contradictory text.
    - Save the spec file AFTER each integration to minimize risk of context loss (atomic overwrite).
    - Preserve formatting: do not reorder unrelated sections; keep heading hierarchy intact.
    - Keep each inserted clarification minimal and testable (avoid narrative drift).

7. Validation (performed after EACH write plus final pass):
   - Clarifications session contains exactly one bullet per accepted answer (no duplicates).
   - Total asked (accepted) questions ≤ 5.
   - Updated sections contain no lingering vague placeholders the new answer was meant to resolve.
   - No contradictory earlier statement remains (scan for now-invalid alternative choices removed).
   - Markdown structure valid; only allowed new headings: `## Clarifications`, `### Session YYYY-MM-DD`.
   - Terminology consistency: same canonical term used across all updated sections.

8. Write the updated spec back to `FEATURE_SPEC`.

9. **Re-validate Spec Quality Checklist** (if it exists):
   - Check if `FEATURE_DIR/checklists/requirements.md` exists.
   - If it does NOT exist, skip this step silently.
   - If it exists:
     1. Read the checklist file.
     2. Identify all GitHub task-list checkbox lines — lines matching `- [ ]`, `- [x]`, or `- [X]` (case-insensitive, tolerant of leading whitespace for nested items) outside of code fences. Ignore all other content (headings, notes, non-checkbox bullets, metadata).
     3. For each checkbox line, record its current marker state (checked or unchecked) and item text into a before-snapshot list.
     4. Re-evaluate each checkbox item against the **updated** spec (the version just saved in step 7).
     5. For each checkbox item, update only if the checked/unchecked state actually changes:
        - If the item now passes and was unchecked: change `[ ]` to `[x]`.
        - If the item now fails and was checked: change `[x]`/`[X]` to `[ ]`.
        - If the state is unchanged: leave the marker as-is (preserve existing case to avoid cosmetic diffs).
     6. Save the updated checklist file. **Only toggle the `[ ]`/`[x]` marker portion of checkbox lines whose state changed.** All other file content — headings, metadata, notes, line ordering, whitespace — must remain unchanged to avoid noisy diffs.
     7. Compare the before-snapshot with the current state to compute three lists for the Completion Report:
        - **Newly passing**: items that changed from unchecked to checked.
        - **Regressions**: items that changed from checked to unchecked.
        - **Still unchecked**: items that remain unchecked.
     8. Record the before/after pass counts as checked/total checkbox items (e.g., "12/16 → 15/16 items passing").

Behavior rules:

- If no meaningful ambiguities found (or all potential questions would be low-impact), respond: "No critical ambiguities detected worth formal clarification." and suggest proceeding.
- If spec file missing, instruct user to run `/speckit-specify` first (do not create a new spec here).
- Never exceed 5 total asked questions (clarification retries for a single question do not count as new questions).
- Avoid speculative tech stack questions unless the absence blocks functional clarity.
- Respect user early termination signals ("stop", "done", "proceed").
- If no questions asked due to full coverage, output a compact coverage summary (all categories Clear) then suggest advancing.
- If quota reached with unresolved high-impact categories remaining, explicitly flag them under Deferred with rationale.

Context for prioritization: $ARGUMENTS

## Mandatory Post-Execution Hooks

**You MUST complete this section before reporting completion to the user.**

Check if `.specify/extensions.yml` exists in the project root.
- If it does not exist, or no hooks are registered under `hooks.after_clarify`, skip to the Completion Report.
- If it exists, read it and look for entries under the `hooks.after_clarify` key.
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue to the Completion Report.
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- When constructing command invocations from hook command names, replace dots (`.`) with hyphens (`-`). For example, `speckit.git.commit` → `/speckit-git-commit`.
- For each executable hook, output the following based on its `optional` flag:
  - **Mandatory hook** (`optional: false`) — **You MUST emit `EXECUTE_COMMAND:` for each mandatory hook**:
    ```
    ## Extension Hooks

    **Automatic Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```

## Completion Report

Report completion (after questioning loop ends or early termination):
- Number of questions asked & answered.
- Path to updated spec.
- Sections touched (list names).
- Spec quality checklist status (if `FEATURE_DIR/checklists/requirements.md` was re-validated): show before/after pass counts (e.g., "Spec Quality Checklist: 12/16 → 15/16 items passing") and list any items that changed state — both newly checked (unchecked → checked) and any regressions (checked → unchecked). If any items remain unchecked, list them as areas needing attention.
- Coverage summary table listing each taxonomy category with Status: Resolved (was Partial/Missing and addressed), Deferred (exceeds question quota, or remaining item is specifically implementation method, tech-stack comparison, or task breakdown), Clear (already sufficient), Outstanding (still Partial/Missing but low impact).
- If any Outstanding or Deferred remain, recommend whether to proceed to `/speckit-plan` or run `/speckit-clarify` again later post-plan.
- Suggested next command.

## Done When

- [ ] Spec ambiguities identified and clarifications integrated into spec file
- [ ] Spec quality checklist re-validated against updated spec (if `FEATURE_DIR/checklists/requirements.md` exists)
- [ ] Extension hooks dispatched or skipped according to the rules in Mandatory Post-Execution Hooks above
- [ ] Completion reported to user with questions answered, sections touched, checklist status, and coverage summary
