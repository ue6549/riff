---
name: speckit-specify
description: Create or update the feature specification from a natural language feature
  description.
argument-hint: "Describe the feature you want to specify"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-requirements
  version: 0.8.0
user-invocable: true
disable-model-invocation: false
---

# Speckit Specify Skill

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Outline

This skill runs inside the Riff workflow. If your instructions do not say `RIFF GOVERNED SESSION`, tell the user to start `specify workflow run riff-g1` and stop.

The text the user typed after `/speckit-specify` in the triggering message **is** the feature description. Assume you always have it available in this conversation even if `$ARGUMENTS` appears literally below. Do not ask the user to repeat it unless they provided an empty command.

Write the requirements: **what** must be delivered and **why**, never how to build it.

The feature directory and its `spec.md` already exist: the workflow made them from the template, and your session context names the directory. If `spec.md` already has content, correct it and keep what is right; do not start again. If your opening message lists problems that the checks found, fix exactly those.

Given that feature description, do this:

1. Read `docs/adlc/requirements-readiness.md` (the rubric) in full. It has the areas, the sources and labels, the checklist and the conflict rules.

2. Load `.specify/memory/constitution.md` for project principles and governance constraints.

3. Follow this execution flow:
    1. Parse user description from arguments
       If empty: ERROR "No feature description provided"
    2. Extract key concepts from description
       Identify: actors, actions, data, constraints
    3. The request is a starting point, not a complete requirement. Follow the steps of rubric section 2 with the question list in your session context. Look for each answer first (rubric section 3).
    4. For unclear aspects: **never invent behavior, a default or a number**, and do not fill a gap from industry habit. Rubric section 4 says which points are asked and which are assumed.
       - A point to ask is an **Open Decision** (`OD-nnn`, OPEN). Say why it matters, the options and what each one leads to. If an option makes the feature bigger than the request, say how much bigger. Do not choose the answer and do not recommend one.
       - Put `[NEEDS CLARIFICATION: question, OD-nnn]` on the same line as the requirement that has the open question.
       - A point to assume is one line in *Assumptions*, with an ID, the reason and "If false". It stays `UNCONFIRMED`.
       - There is no limit on the number of Open Decisions. Prioritize them by impact: scope > security/privacy > user experience > technical details.
    5. Ask the user no questions in this stage. Record them; the Clarify stage asks them.
    6. Write the user stories (Part 1) and their acceptance checks (Part 2)
       Write the scenarios the request supports; what it does not settle is an Open Decision or an assumption (rubric section 4)
    7. Generate Functional Requirements
       Each requirement must be testable
       Each one names its source: the provider's words or an approved decision
       Keep vague words ("stable", "fast") as said, and add an Open Decision for what they mean
       Document assumptions in Assumptions section
    8. Define Success Criteria (guidelines below)
    9. Identify Key Entities (if data involved)

4. Write the specification to `spec.md` using the template structure, replacing placeholders with concrete details derived from the feature description while preserving section order and headings. Follow the form's comments.
   - **Part 1 is what the developer approves and what Plan must follow.** Keep it short and plain. **Say everything once:** Part 2 adds detail and never restates Part 1.
   - Anything the developer should know before approving goes into Part 1 (*Points to look at*), not only into the chat.
   - Keep what the provider wants, approved contracts, facts from sources, and your suggestions visibly apart (rubric section 3).
   - Record a clash with an existing rule in *Contract Conflicts* (rubric section 6).
   - DO NOT create any checklists that are embedded in the spec.

5. **Specification Quality Validation**: create `checklists/requirements.md` in the feature directory as rubric section 5 says: short yes/no checks about `spec.md`. Check the spec against each item. Tick `[x]` only if the spec meets it now; an open question leaves the box unticked.

6. **Check once.** Re-read the spec and the checklist and fix your own mistakes. If a box needs a decision, leave it unticked. Ask yourself:
   - Does a requirement rest on what the code does today, or on your own suggestion?
   - Did you assume something that rubric section 4 says to ask?
   - Did you say how existing code behaves because of a name or a comment?

7. Fill the **G1 Record**. *Readiness result* is `READY FOR G1 REVIEW` only if every box is ticked and nothing is OPEN; otherwise `NOT READY`. *Open blockers* is exactly `none`, or the IDs that still block.

## Completion Report

Report to the user:
- the feature directory and the path of `spec.md`
- the unticked checklist items
- the Open Decisions, ranked by impact (do not invent answers)
- the assumptions and the points to look at
- the contract conflicts and the status of each rule
- what you could not check
- what you fixed when you checked
- the readiness result

Do not tell the user to run another command: the workflow decides what comes next. End by saying that you are finished.

## Quick Guidelines

- Focus on **WHAT** users need and **WHY**.
- Avoid HOW to implement (no tech stack, internal APIs, code structure, file names). A public API name is fine when the request needs it.
- **Think like a tester**: every vague requirement should fail the "testable and unambiguous" check.

### Success Criteria Guidelines

Success criteria must be:

1. **Measurable**: a result that can be seen or counted. Use a number (time, percentage, count, rate) only when the provider or an approved decision gives it; otherwise write `target TBD (OD-nnn)`. Include quantitative and qualitative measures.
2. **Observable, not how it is built**: what a user or developer can observe. Public API names are fine.
3. **User-focused**: describe outcomes from the user's or developer's view, not system internals.
4. **Verifiable**: can be tested without knowing implementation details.

**Good example**: "While the user scrolls through a section, its header stays at the top of the screen."

**Bad example**: "A new native view redraws the header on every scroll event." (It says how to build it.)
