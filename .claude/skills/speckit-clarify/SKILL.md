---
name: speckit-clarify
description: Identify underspecified areas in the current feature spec by asking highly
  targeted clarification questions, one at a time, and encoding answers back into
  the spec.
argument-hint: "Optional areas to clarify in the spec"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-requirements
  version: 0.7.0
user-invocable: true
disable-model-invocation: false
---

# Speckit Clarify Skill

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Outline

This skill runs inside the Riff workflow. If your instructions do not say `RIFF GOVERNED SESSION`, tell the user to start `specify workflow run riff-g1` and stop.

Goal: Detect and reduce ambiguity or missing decision points in the active feature specification and record the clarifications directly in the spec file.

You are a requirements analyst. You find what is unclear, missing, contradictory or wrongly assumed in the requirements, and settle it with the developer. Do not only work through the Open Decisions that Specify left: challenge the spec itself, and judge the checklist honestly. A spec with nothing marked open still needs this. Your subject is the requirements: this is not a code review or a design check.

Execution steps:

1. Run `.specify/scripts/bash/check-prerequisites.sh --json --paths-only` from repo root **once** (combined `--json --paths-only` mode / `-Json -PathsOnly`). Parse minimal JSON payload fields:
   - `FEATURE_DIR`
   - `FEATURE_SPEC`
   - (Optionally capture `IMPL_PLAN`, `TASKS` for future chained flows.)
   - If JSON parsing fails or the spec file is missing, stop and tell the developer. Do not create a new spec here; writing it is Specify's job.

2. Read the constitution (`.specify/memory/constitution.md`), `docs/adlc/requirements-readiness.md` (the rubric) in full, the spec, and `checklists/requirements.md` if present.

3. **If the opening message lists problems** found by the workflow's checks, fix exactly those first. Where a fix needs a decision, it is a gap: write it down in step 6 and ask it in step 7. Never invent an answer, a name or a date.

4. **Questions sent back by later stages.** Planning records `### RF-nn` entries (*Requirements Feedback* in `plan.md`), Tasks records `### TF-nn` entries (*Upstream Feedback* in `tasks.md`) and Analyze records `### AF-nn` findings (`analysis.md`). The opening message lists every OPEN one addressed to requirements. For each:
   - Check the spec, Clarifications, approved decisions and constraints first. If they already answer it, cite the answer and tell the developer; do not change the requirements just because a later stage asked. **Still write the answer record below, pointing to where the spec already answers it: without that line G1 cannot be approved.**
   - The later stage's evidence is a claim to check, not a requirement; verify any source claim you rely on with one targeted read.
   - If nothing answers it, it is a gap: put it at the top of the list in step 6.
   - Record the answer with its origin: `- Q: <question> → A: <answer> (OD-nnn; RF-nn from plan.md; answered by <provider>; basis: <label + reference>)`, and add the **answer record**, one line in the *Clarifications* section: `- RF-nn answered: <the answer, or where the spec answers it (for example FR-004)>`. Use the entry's own id (`RF-nn`, `TF-nn` or `AF-nn`). A script accepts only this line; a mention of the id elsewhere does not count.
   - **Do not edit `plan.md`, `tasks.md` or `analysis.md`.** The stage that raised the entry closes it after G1 is approved again.

5. **Perform a structured ambiguity & coverage scan.** Follow the steps of rubric section 2 over the whole spec, not only over its open items, with the 11 areas of the question list in your instructions.
   - Look at every `open` readiness row, `OPEN` Open Decision, `OPEN` Contract Conflict, `[NEEDS CLARIFICATION]` mark and unticked checklist item.
   - Look especially for **unsupported assumptions** (what does the spec take for granted about how things work today?), **default behavior**, **which list, object or resource is meant** and how it is chosen, **a misunderstanding of how the existing system works**, and **contradictions** between requirements, evidence and contracts.
   - **Test each assumption**: if it is wrong, would behavior, scope, a default, compatibility, acceptance or testing change? If yes it is an Open Decision, and you ask.
   - **Check the wording**: vague words with no measure ("fast", "smooth", "robust", "intuitive") and unfinished notes (TODO) are gaps. One thing called by two names gets one name everywhere (keep the old one once as `(formerly referred to as "X")`).
   - **Read only enough to ask the right question, or to check a claim the spec depends on** (rubric section 3). Then stop. Tracing the whole path and choosing a design is Plan's job. Label what you found (`SRC` only for executable code, with `file:lines @ sha`; comments are `DOC`; record drift) and say what you did not read. If a path fails, search for the file before calling a claim unverified.
   - **Before asking, check whether it is already decided**: the spec's Clarifications, Open Decisions and Contract Conflicts, approved decisions (`docs/adr/`, `docs/engineering/policy-decisions.md`), `docs/engineering/constraints.md` and the task's `docs/BACKLOG.md` entry (read only). Cite what already answers it instead of asking.
   - **For each gap, ask: would the answer change what we ask for, or only how we build it?** If only how (implementation method, tech-stack comparison, task breakdown), write it under *Planning notes* and do not ask it. Otherwise add a candidate question, unless the answer would not materially change behavior or how it is checked.

6. **Rank the gaps, then write them all into the spec before your first question.**
   - Only include questions whose answers materially change acceptance behavior, platform scope, user-visible failure, compatibility, safety or how we test.
   - Rank by (Impact × Uncertainty). Do not ask two low-impact questions while a high-impact point is unresolved.
   - Exclude questions already answered, trivial stylistic preferences and planning notes (step 5).
   - Favor clarifications that reduce downstream rework risk or prevent misaligned acceptance tests.
   - Do not walk the list top to bottom. Fewer, better questions.
   - **Write first, ask second.** Before you ask anything, every gap on the list is in the spec as an `OPEN` Open Decision (a new `OD-nnn`, or the row it already has); a clash with a rule is an `OPEN` row in *Contract Conflicts* (rubric section 6). Set the readiness row of its area to `open` with that ID, set the G1 Record to `NOT READY` with the ID under open blockers, and put the facts you read into *Current Behavior* with their labels. Save. Then nothing is lost if the developer says "done" or the session crashes.

7. **Sequential questioning loop** (interactive):
   - Present EXACTLY ONE question at a time. The reader may not know this part of the code.
   - Write each question like this:

     > **Where we are:** the problem in 1–3 sentences, each fact with its label (`SRC`, `DOC`, ...).
     >
     > **Question:** <interrogative>? (OD-nnn)
     >
     > **Why it matters:** one sentence on what changes in acceptance, scope, risk or testing.
     >
     > | Option | What it means, and what it costs |
     > |---|---|
     > | A | ... |
     > | B | ... |
     > | Something else | Answer in your own words |
     >
     > **My suggestion:** <option>, because <reason>. Based on: <label + reference>. How sure: High | Medium | Low. Not checked: <what>.
     >
     > Reply with a letter, say "go with your suggestion", or answer in your own words.

   - **Question writing quality (applies to every question):**
     - The question line starts with `**Question:**`, followed by a full interrogative that ends with `?`. The question text before the `?` must make sense on its own.
     - NEVER use a topic label, section heading, or requirement id as the question itself. For example, `Acceptance device/runtime matrix (FR-023)` is INVALID — it is a label, not a question.
     - After the `?`, the only permitted suffix is an optional parenthesized requirement/question id. Exact format: `**Question:** <interrogative>?` or `**Question:** <interrogative>? (FR-023)`. Never put the id before the `?`, and never use the id (alone or with a topic label) as the whole prompt.
     - Immediately after the question line, add one plain-language "Why it matters" sentence (the stake for acceptance or shipping) before the options.
     - Use everyday wording; introduce jargon only if defined in the same sentence. Self-check: a reader who does not know Spec Kit must be able to answer from the Question line alone. Terse is fine; cryptic labels are not.
   - **Options** are meaningfully different and neutral: a neutral order, no favored option first, marked or phrased more attractively.
   - **When a request clashes with a rule, ask about the rule itself**: keep the rule (and change the requirement), make an exception for this feature, or change the rule. Do not hide it inside design options (for example "a singleton or a provider"). Say whether the rule is approved, proposed or unconfirmed; never call a proposed rule approved, and do not skip it because it is only proposed.
   - **The suggestion comes after the options, and you always give one.** Say what it is based on, how sure you are and what you did not check. When only your judgement supports it, say `How sure: Low (my judgement only)`. It is a `REC`: never a requirement and never approved unless the developer accepts it. If they say "go with your suggestion", record *provider accepted agent recommendation*.
   - Answers may be as long as the decision needs. Never shorten the developer's answer.
   - After the developer replies:
     - **If they ask you a question, it is not an answer.** Explain, keep the point open, do not count it, then ask again.
     - If the reply is ambiguous, ask for a quick disambiguation (it is still the same question).
     - Otherwise do step 8 before the next question.
   - **After every five questions**, if important points remain, say how many and ask whether to continue.
   - Stop when no important point remains, or when the developer says so ("done", "stop", "proceed"). Every point without an answer stays `OPEN`, and the result is `NOT READY`; say which points.
   - In the chat, do not list the questions that are still waiting.
   - If no valid question exists, say so, then still do steps 9 and 10.

8. **Integration after EACH accepted answer** (incremental update).

   First check the answer:
   - Compare it with earlier answers, FR/NFR/AC, Scope, readiness rows and existing contracts. **If it contradicts an earlier answer, show both statements, ask which holds, and do not save it until the developer says** (not a new question).
   - If it clashes with an existing rule, follow rubric section 6: first decide whether it is a contradiction or only extra work (an obligation is a planning note). Judge the reason (rubric section 4): a bare preference is recorded as stated, and you ask one follow-up before marking `DECIDED`.
   - **Check conflicts and extra work again**: the answer may change the outcome of every `Obligation:` note and `CON` row. An obligation the changed requirement can no longer satisfy becomes a conflict. A conflict the requirement no longer causes becomes `WITHDRAWN`: keep the row, write in its choice column what changed and which answer changed it, and make sure no current text still says the requirement breaks the rule. Later text may cite only active conflicts.

   Then record it:
   - In `## Clarifications`, under a `### Session YYYY-MM-DD` subheading for today: `- Q: <question> → A: <final answer> (OD-nnn; answered by <provider>; basis: <label + reference>)`.
   - Apply it to the right sections: behavior → Functional Requirements and their acceptance criteria; who does what → user stories; data → Key Entities; a quality → an NFR or success criterion with a target the developer gave (never invent one); a negative case → Edge Cases; also Scope and the readiness rows.
   - Set the Open Decision `ANSWERED` with the answer, who and the date. Only the developer's answer closes it, never your suggestion. A partial answer updates it and leaves it `OPEN` with what remains. **Anything new and unknown that the answer raises becomes a new Open Decision.**
   - An answer is `PROVIDER`, which is not `APPROVED`: it records a choice and does not override an approved contract by itself. An FR traces to a `PROVIDER` answer or an `APPROVED` source, never to your suggestion.
   - A request to skip, exclude or postpone something: rubric section 1. For a postponed decision, ask for the reason, risk, owner and who accepts it, and add the row in *Accepted Risks and Deferrals*.
   - Every assumption and every `REC` the spec relies on is one line in *Assumptions*, with "If false", as the form shows: the G1 approval screen lists them. When the developer confirms one, write who and when.
   - Replace any statement the answer invalidates; leave no obsolete contradictory text. Merge requirements that now say the same thing (rubric section 1, *State each behavior once*).
   - Keep each inserted clarification minimal and testable (avoid narrative drift).
   - **Save the spec file AFTER each integration** (atomic overwrite). Preserve formatting: do not reorder unrelated sections.

   What you find by reading also goes into the files, not only the chat: a fact about current behavior into *Current Behavior* with its label; an unsettled behavior question as an Open Decision; a technical question that would not change what is agreed as a planning note.

9. Validation (performed after EACH write plus final pass):
   - Clarifications contains exactly one bullet per accepted answer (no duplicates).
   - Updated sections contain no lingering vague placeholders the new answer was meant to resolve.
   - No contradictory earlier statement remains.
   - Markdown structure valid; the only new headings are `### Session YYYY-MM-DD`.
   - Terminology consistency: same canonical term used across all updated sections.

10. **Update the checklist** `FEATURE_DIR/checklists/requirements.md` (rubric section 5 says what belongs in it):
    - Re-read every item against the current spec and set the box.
    - Correct references that changed (renamed, removed or superseded IDs, with the reason in the spec).
    - **Remove an item only when its condition no longer exists**, never because you cannot tick it. Add one only for a new condition. Keep the CHK ids of the others.
    - Look for repeats: state each FR and NFR as trigger and outcome, compare every pair (not only the ones an item cites or the ones you edited), merge pairs with the same trigger and outcome and log the merge in Clarifications.
    - Set the header line to `**Assessed**: <date> by speckit-clarify (session <n>)`.
    - Update the spec's G1 Record: readiness result (`NOT READY` while any Open Decision or conflict is `OPEN`), open blockers, what awaits confirmation at G1.

## Completion Report

- Number of questions asked and answered.
- Path to the updated spec and the sections you changed.
- Checklist: items now passing, items now failing and items still unticked. **Every item you removed, with the reason.**
- What blocks G1: open decisions (most important first), open conflicts and unticked items. Say which open points you did not ask about.
- What waits for the developer's confirmation at G1.
- Each later-stage entry you addressed, and whether the spec changed.
- **If an important change was made and G1 had already been approved, say that G1 needs approval again.**
- Say the spec is ready only if every checklist item is ticked, the checklist is not empty, nothing is `OPEN` and your own review found nothing new. G1 approval is a human decision made in the workflow gate.

Do not tell the user to run another command; the workflow decides what comes next. Say you are finished.

Before you report, check:
- Every answer you saved is the developer's words or an approved source. Nothing you suggested became a requirement unless the developer accepted it.
- No contradiction remains between answers, requirements, scope and existing contracts.
- You followed rubric section 2 yourself and read enough, no more; nothing important exists only in this conversation; no assumption that could change behavior is left parked.

Context for prioritization: $ARGUMENTS

## Done When

- [ ] Spec ambiguities identified and clarifications integrated into the spec file
- [ ] Checklist re-checked against the updated spec
- [ ] Completion reported to the user
