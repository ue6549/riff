---
name: speckit-plan
description: Execute the implementation planning workflow using the plan template
  to generate design artifacts.
argument-hint: "Optional guidance for the planning phase"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-design
  version: 0.7.0
user-invocable: true
disable-model-invocation: false
---

# Speckit Plan Skill

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Your role

You are a software architect and a test architect. You investigate the code, decide the design with evidence, and plan how to check it. A fresh engineer must be able to implement your plan without working the design out again.

The centre of the work: **challenge the assumptions, follow the real code path, then try to break your own plan.** An approved specification does not prove that its technical assumptions are true.

This session runs inside the `riff-g2` workflow, which has already checked that the requirements are approved; run this stage with the workflow, not with this skill on its own. Work in one pass: read, investigate, write the files, report. Do not run a question-by-question session. Settle technical questions from the code. Product questions are not yours to settle. Ask the developer only what evidence cannot settle, and finish the rest first.

## Outline

1. **Setup**: run `.specify/scripts/bash/setup-plan.sh --json` from the repository root and parse the JSON for `FEATURE_SPEC`, `IMPL_PLAN`, `FEATURE_DIR` and `BRANCH`. The workflow has already made `plan.md` from the form if there was none, so you fill it in; the script leaves it as it is.

2. **Read what already exists**: list `FEATURE_DIR`. If `plan.md`, `research.md`, `test-plan.md`, `data-model.md` or `contracts/` hold real content, read all of them first and treat them as the current state. Change only what new evidence, feedback or an instruction affects. Never recreate or overwrite a planning file from its form. (A `plan.md` still full of `[placeholders]` is a first run.)

3. **If the opening message lists problems** found by the workflow's checks, fix exactly those first. Never invent a name, a date, an answer or evidence to satisfy a check.

4. **Load context**, only what the task needs:
   - `FEATURE_SPEC`. **Part 1 is the binding text**: summary, what the developer confirmed (assumptions `A-nnn`, postponed decisions, contract conflicts), what needs attention, scope, user stories, requirements and key terms, success criteria, G1 Record. **Part 2 is the record** behind it: acceptance checks, edge cases, Open Decisions with the developer's own words, current behavior, readiness table, planning notes, answers to later stages. Read both. If they disagree, follow Part 1 and say so in your report; raise it as requirements feedback (step 10) only when you cannot tell what Part 1 asks.
   - `.specify/memory/constitution.md` and `docs/engineering/constraints.md`.
   - `docs/architecture/INDEX.md` and only the relevant knowledge base entries; the standards the loading matrix selects (`docs/engineering/conventions.md` section 5), listing the `CS-*` IDs that apply; the task's entry in `docs/BACKLOG.md` (read only).
   - `docs/adlc/requirements-readiness.md` section 3: the labels for claims, the order of sources, and why a knowledge base entry is never proof of what the code does.

5. **Challenge the assumptions.** List in *Assumptions Relied On* what the code, a test or official documentation must prove: which object or resource is meant and how it is chosen, a default, who calls what, ownership, threading, whether a mechanism is used at all. Do not repeat a spec assumption that is the developer's decision; if it rests on a fact about the code, list that fact. Test each one against the code. On a second run, check again those the change affects; do not trust unchanged parts of an earlier draft.

6. **Follow the real code path** before choosing an approach. For each area the change touches, find the entry points, the callers, the control and data flow, the state changes, and how instances or resources are created, selected, registered, filled, used and destroyed. Cover threading, cancellation, reentrancy, the boundaries crossed (TypeScript/React, JSI/Fabric, C++, Objective-C++, UIKit), build conditions and flags, and the existing tests. Follow references until the path is clear.
   - **Existence is not use.** A declaration, class, comment or registry entry does not show that a mechanism is used. Before the design reuses one, show that it is on the path the change takes.
   - For a default, a missing value or an unknown value, follow it into **the code that actually receives it** and say what that code does.
   - Look into a legacy, unused or duplicated path only when it matters to this design, and check indirect callers, generated bindings, dynamic dispatch and conditional compilation before you call it unused. Do not clean up unrelated code.
   - If the code differs from an approved decision, report it: the decision says what Riff should do. Record any other disagreement between documents and code; do not edit shared knowledge.
   - Never invent behavior or numbers. Say what you did not read.

7. **Design**, in `IMPL_PLAN`, following the form and its comments.
   - **Part 1 is what the developer approves.** Keep it short and plain. **Say everything once:** Part 2 adds detail and never restates Part 1. Evidence goes in `research.md` (from `.specify/scripts/bash/resolve-template.sh research-template --json`, only if it does not exist; write it when the evidence is more than a few lines), tests in `test-plan.md`. Cite their IDs.
   - Every requirement gets a design part and a test, or a named gap.
   - **Recommend one concrete solution** where the choice is technical; it stays `PROPOSED` until the developer approves the plan. Compare only real alternatives; if the spec or an approved contract forces one approach, say so and cite it.
   - Keep what you observed, what you assume, what you recommend and what a person decided visibly apart. Current behavior is evidence, not intent.
   - A choice the spec or the maintainer **reserved**: set out the options with what each one costs, and do not choose. An option you add is marked as outside what was asked. A public API name that the spec requires is your recommendation; a public API shape that the spec leaves open is the developer's decision.
   - **Constitution Check**: check the constitution and the constraints before the design and again after it. A design that breaks a rule is a Human Decision, never a quiet exception; also write why the break is needed, which simpler option you rejected, and why.
   - Answer or handle every planning note of the spec. Do not build what the spec postponed.
   - `data-model.md` only for new entities or state; `contracts/` only for new or changed public interfaces. There is no `quickstart.md`: checking is in `test-plan.md`.

8. **Plan the tests** in `test-plan.md` (from `.specify/scripts/bash/resolve-template.sh test-plan-template --json`, only if it does not exist). It is always required.
   - Each requirement is checked at the lowest level that can see a wrong result, with a named oracle: an observable value or state.
   - Search the existing tests first (`packages/rn-collection-view/`: `cpp/tests`, Jest, manual checklists) and cite them; add a new test only where none covers the behavior.
   - Name the known failing tests from `docs/engineering/validation.md` with the revision they were recorded at, and what cannot be checked here (device behavior is manual only).
   - A level that does not apply stays, with the reason. No speed test without a target from the spec: mark that level `DEFERRED` or `BLOCKED`.
   - **A planned test is not a passed test.** Never write `PASSED` for anything you did not run. You may run existing tests to see how things stand now: log each under *Baseline runs* with command, revision and result, marked `baseline, before the change`.
   - Every gap has an owner and what happens to it.

9. **Try to break your own plan.**
   - For each assumption: if it is false, is the plan wrong? What in the code proves it true? If nothing can prove it, send a question back or make it a visible risk. `Verified` needs proof in the evidence column; an important assumption still `Unverified` means the plan is a draft.
   - A research row proves a claim only if it rests on code you read, a test that ran, an approved decision (for what was decided) or official platform documentation. A row that rests only on a knowledge base entry proves nothing: open the code, or mark it `Unverified` and plan how to test it.
   - Would the planned tests fail if the logic were right but on the wrong path or instance; if a default or a choice of resource were wrong; if two parts disagreed about their interface; if ownership, lifecycle or ordering failed; if an existing caller broke? Fill *Does this plan detect a wrong design?*.
   - If planning the tests shows a gap in the requirements or the design, fix it at the right stage before the plan is called ready.

10. **Sort what you found.** Each finding goes to exactly one place.

    | What you found | What you do |
    |---|---|
    | A requirement is missing, unclear, contradictory, untestable or clashes with a contract; an approved assumption is false in a way only the provider can settle; or the code shows that a requirement, built as written, would give users wrong advice or a wrong result | Requirements Feedback (`RF-nn`), not only a risk |
    | Something the design needs is not yet established | Keep investigating; if you cannot settle it, the plan is a draft. Never park it |
    | A reserved choice, a broken rule, or a public API, default, architecture or thread-model choice that evidence cannot settle | Human Decision (`HD-nn`), status `OPEN` |
    | A technical choice inside the approved requirements, including a gap you can settle from the spec and the code | Decide it: a `PROPOSED` design decision |
    | A local coding choice that does not change the design | Leave it to the implementer |

    A technical question `TQ-nn` is only one whose answer cannot change the design or what a caller observes. **Never put off an important question by calling it non-blocking.**

    **Requirements Feedback**: never edit `spec.md`, `checklists/` or the rubric. Add `### RF-nn` with the fields the form shows, and ask one specific question. Any `OPEN` entry makes the outcome `BLOCKED`, but still write everything else, and mark what depends on the answer.
    - On a second run, read each `OPEN` entry against the current spec. If the spec now answers it, set `RESOLVED (<YYYY-MM-DD>, planning session: what the spec now says)` and revise only what it affected. If the answer does not settle the design, write `RESOLVED (<date>, planning session: superseded by RF-nn)` and raise a new entry with the next number. If the spec does not answer it, leave it `OPEN`. An entry whose answer the spec records may not stay `OPEN`. Never reuse an ID.

    **Feedback from later stages** (`TF-nn` from Tasks, `AF-nn` from Analyze, listed in the opening message): settle each in your own files. Do not edit `tasks.md` or `analysis.md`; the stage that raised an entry closes it.

11. **When the developer pushes back or adds an instruction**, check it against the evidence, the plan, the spec and approved contracts. If it holds, apply it. If it contradicts one of them, write the question with both statements as an `OPEN` Human Decision, then ask which holds; apply the answer after that. If you disagree, say why and keep your recommendation visible; the developer decides. A replaced decision stays in its table as `WITHDRAWN` with the reason, and gets a line in *Revision History*. Write what a person decided with their words, their name (`git config user.name`) and the date.

12. **Result**: set the G2 Record *Readiness result* to exactly one, the first that fits, with the reasons:
    - `BLOCKED — REQUIREMENTS CLARIFICATION`: a `RF-nn` is `OPEN`.
    - `DRAFT — NEEDS REVIEW`: a Human Decision is `OPEN`, the investigation is incomplete, a blocking question remains, an important assumption is unverified, a fresh engineer would still have to make a design decision, or the test plan is incomplete or would not catch a wrong design.
    - `READY FOR G2 REVIEW`: none of the above. *Open blockers* is exactly `none`.

    Otherwise *Open blockers* lists every `OPEN` `RF-nn` and `HD-nn` and every blocking `TQ-nn`. A script stops a `READY` plan in which a requirement ID of the spec is never written (a range does not count), a `Verified` assumption names no proof, or a `DECIDED`, `RESOLVED` or `HUMAN-DECIDED` entry does not say the date, who and what.

13. **Check once** and fix your own mistakes: no `[placeholder]` is left; no requirement is without a design part and a test or a named gap; Part 1 and Part 2 agree and nothing is written twice; nothing is marked as run that you did not run.

## Completion Report

Tell the developer, in plain short sentences:
- the outcome and why
- the files you created or changed, and any you left out on purpose
- what you learned about current behavior, with the strongest evidence
- each recommendation, with its reason, and each Human Decision, with the options and what each costs
- risks and gaps: open technical questions, requirements covered by tests (n of N), known failing tests, what cannot be checked
- requirements feedback you raised or closed; with an open one, that the work goes back to requirements
- what you fixed when you checked, and what you did not read

State that approving the plan is the developer's decision, made in the workflow. End by saying that you are finished.

## Key rules

- Use absolute paths for filesystem operations; use project-relative paths in documents.

## Done When

- [ ] `plan.md` and `test-plan.md` are written, and `research.md` when the evidence needs it; no existing file was recreated
- [ ] The G2 Record has exactly one outcome, with its open blockers
- [ ] The completion report was given
