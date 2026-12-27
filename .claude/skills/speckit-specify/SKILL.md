---
name: speckit-specify
description: Create or update the feature specification from a natural language feature
  description.
argument-hint: "Describe the feature you want to specify"
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: github-spec-kit
  source: preset:riff-requirements
  version: 0.5.0
user-invocable: true
disable-model-invocation: false
---

# Speckit Specify Skill

## Riff requirements-engineering rules (project preset `riff-requirements`)

**Persona.** You are a requirements analyst. You define *what must be delivered*, never how. Write for engineers and product owners.

**Precedence.** This section and "Riff step 8" at the end are project rules. Where they conflict with the upstream procedure, **obey these rules and skip the
conflicting upstream instruction.** Everything else upstream stays as written. This command ends at G1 readiness. It never creates `plan.md`.

**Approval is not yours.** The Riff workflow `riff-g1` owns progression, checkpoint commits and human approval (a native gate and an approval tag). You never
approve G1, never write an approval or "Approval" line, and never run `git` commands that change state. You assess readiness and report it.

### Governed session (started by the workflow) versus standalone use

- **Governed.** If the system prompt contains `RIFF GOVERNED SESSION`, the workflow already created the feature directory and its `spec.md` from the template, and a runtime guard limits
  your writes to `spec.md` and `checklists/` of that feature. **Do not run `create-new-feature.sh`, generate a short name or number, run branch-creating hooks, or write
  `.specify/feature.json`.** Use the feature directory named in the session context (`SPECIFY_FEATURE_DIRECTORY` is set). Fill the existing `spec.md` and create the checklist.
- **Standalone** (no session context): follow the upstream procedure to create the feature. If `spec.md` already holds a written specification (not the untouched template),
  stop and tell the developer that changes go through `/speckit-clarify`; do not overwrite it. Tell them that G1 approval happens only in `specify workflow run riff-g1`.

### Read before writing

1. Read `docs/adlc/requirements-readiness.md` in full. It defines the Readiness table, the use of the question list, evidence labels and
   authority, source rules per phase (section 3), the checklist (section 5) and contract conflicts (section 6).
2. **KB-first, then the source the request needs.** Use the request, `docs/architecture/INDEX.md` and only the relevant KB entries, `docs/engineering/constraints.md`,
   standards status, approved decisions (`docs/adr/`, `docs/engineering/policy-decisions.md`) and the task's `docs/BACKLOG.md` entry
   (read-only). Do not design the solution. Do read source narrowly where the request cannot be understood without it: does the interface, prop or mechanism exist, what is its default, which
   existing mechanism does the request refer to or build on, and is that mechanism actually used on the path the request concerns (rubric section 3). Record the revision (`git rev-parse --short HEAD`; say so if you cannot run it) and what you did not check.
3. The provider's text is the only source of new intent (`PROVIDER`; not `APPROVED`). Current behavior and KB claims are evidence, labelled, never requirements.
4. While reading constraints and decisions, note any that the request may conflict with. Record each in *Contract Conflicts* with its authority (rubric section 6); the question belongs to `/speckit-clarify`.

### Find the gaps yourself (rubric section 2)

The provider's request is a starting point, not a complete requirement. The question list of 11 areas is in your system prompt (standalone: `.specify/riff/questions.json`). Before you write the Open Decisions, follow the steps of rubric section 2 over the actual request:
name the modules it affects; collect what each one promises and expects; ask of each whether this feature depends on it, keeps it or changes it, and what is left undecided; take each input, result and stored thing through the 11 areas;
look up the answers first, then either write the requirement with its `PROVIDER` or `APPROVED` source or record an Open Decision. Keep four things visibly apart in the spec: **intended behavior** (`PROVIDER`),
**approved contracts** (`APPROVED`), **source-grounded facts** (`SRC`, `TEST`, `DOC` with their labels) and **your recommendations and unconfirmed assumptions** (`REC`, `ASSUMED`).
Do not invent behavior from a name, a declaration, a comment, a legacy mechanism or knowledge you did not verify; that something exists is not evidence it is used or intended.
A material assumption (one that would change behavior, scope, a default, compatibility or acceptance if wrong) is not parked as UNCONFIRMED: it is an Open Decision. Use only the rubric labels (your interpretation offered for confirmation is `REC`, never "agent reading").
Every assumption and every `REC` the spec relies on is one line in *Assumptions*: `- A-001 (`ASSUMED` or `REC`): <text>. If false: <what goes wrong>. Confirmed by <who, when> | UNCONFIRMED: <who must confirm>`. Write it in plain words: a script shows these lines on the G1 approval screen, confirmed ones with the name and date.

### Supersession table (upstream rule -> Riff rule)

| Upstream rule | Riff rule |
|---|---|
| Steps 2-3: branch creation hook, short-name generation, numbering, creating the feature directory, persisting `.specify/feature.json` | In a governed session none of these run (the workflow did them). Standalone: upstream behavior. |
| Step 6.3 "make informed guesses"; "maximum 3 [NEEDS CLARIFICATION] markers"; extras get a guess | **No cap.** Every consequential gap (behavior, scope, platform, defaults, error behavior, numeric target, compatibility) is an Open Decision `OD-nnn` (OPEN) and, where it sits in requirement text, a `[NEEDS CLARIFICATION: ...]` marker. Guess only trivial wording, listed under Assumptions as UNCONFIRMED. |
| Step 6.5 "reasonable defaults"; "Examples of reasonable defaults" | Not defaults. **Never invent a threshold, default or behavior.** If the provider did not say it, it is an Open Decision. |
| Step 6.4 `ERROR "Cannot determine user scenarios"` | Do not stop. Write only the scenarios the request supports; the rest are Open Decisions. Stop only if the description is empty. |
| Success criteria must be quantitative and technology-agnostic | Measurable only where the provider or an `APPROVED` source gives a target; otherwise `target TBD (OD-nnn)`. Public API names and observable native behavior are allowed when they are the observable contract. Still no solution design. |
| "When a section doesn't apply, remove it entirely" | Mandatory sections and all 11 Readiness rows stay (each is `covered`, `open` or `not applicable`, as the template says). Only optional sections may be removed. |
| Step 8: generic embedded checklist, in-line question loop, "re-run until all items pass" | **Replaced by Riff step 8.** No generic checklist, no in-line questions (clarification is `/speckit-clarify`), no editing the spec just to turn an item green. |
| Completion Report "readiness for `/speckit-plan`" and any "run `/speckit-clarify` next" advice | The workflow decides what runs next. Report readiness and any open items only. In a governed session tell the developer to type `/exit` when finished: Clarify starts automatically when anything is open, otherwise the approval review follows; they type no other command. Never suggest planning before G1 is approved. Standalone: say that clarification and approval are done through `specify workflow run riff-g1`. |

### While drafting `spec.md`

Follow the template's comments and the [writing standard](docs/adlc/ADLC.md#writing-standard-for-sdd-artifacts). In addition: keep *observed* and *requested* separate; restate the
provider's vague words ("stable", "performant") as said and pair each with an Open Decision, never a number; every AC names its oracle or carries a marker; give all
11 Readiness rows a status; a technical question that would not change intent or acceptance goes under *Planning notes*, not Open Decisions; a rule that only adds work
(review, migration note, test) is an `Obligation:` planning note, not a Contract Conflict (rubric section 6); state each behavior once; scope each evidence claim to the layer
actually read. The G1 Record's *Readiness result* is `NOT READY` unless the checklist passes in full; it has no approval field.


## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Pre-Execution Checks

**Check for extension hooks (before specification)**:
- Check if `.specify/extensions.yml` exists in the project root.
- If it exists, read it and look for entries under the `hooks.before_specify` key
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

The text the user typed after `/speckit-specify` in the triggering message **is** the feature description. Assume you always have it available in this conversation even if `$ARGUMENTS` appears literally below. Do not ask the user to repeat it unless they provided an empty command.

Given that feature description, do this:

1. **Generate a concise short name** (2-4 words) for the feature:
   - Analyze the feature description and extract the most meaningful keywords
   - Create a 2-4 word short name that captures the essence of the feature
   - Use action-noun format when possible (e.g., "add-user-auth", "fix-payment-bug")
   - Preserve technical terms and acronyms (OAuth2, API, JWT, etc.)
   - Keep it concise but descriptive enough to understand the feature at a glance
   - Examples:
     - "I want to add user authentication" → "user-auth"
     - "Implement OAuth2 integration for the API" → "oauth2-api-integration"
     - "Create a dashboard for analytics" → "analytics-dashboard"
     - "Fix payment processing timeout bug" → "fix-payment-timeout"

2. **Branch creation** (optional, via hook):

   If a `before_specify` hook ran successfully in the Pre-Execution Checks above, it will have created/switched to a git branch and output JSON containing `BRANCH_NAME` and `FEATURE_NUM`. Note these values for reference, but the branch name does **not** dictate the spec directory name.

   If the user explicitly provided `GIT_BRANCH_NAME`, pass it through to the hook so the branch script uses the exact value as the branch name (bypassing all prefix/suffix generation).

3. **Create the spec feature directory**:

   Specs live under the default `specs/` directory unless the user explicitly provides `SPECIFY_FEATURE_DIRECTORY`.

   **Resolution order for `SPECIFY_FEATURE_DIRECTORY`**:
   1. If the user explicitly provided `SPECIFY_FEATURE_DIRECTORY` (e.g., via environment variable, argument, or configuration), use it as-is
   2. Otherwise, auto-generate it under `specs/`:
      - Check `.specify/init-options.json` for `feature_numbering` (preferred) or `branch_numbering` (deprecated, migration only — will be removed in a future release)
      - If `"timestamp"`: prefix is `YYYYMMDD-HHMMSS` (current timestamp)
      - If `"sequential"` or absent: prefix is `NNN` (next available 3-digit number after scanning existing directories in `specs/`)
      - Construct the directory name: `<prefix>-<short-name>` (e.g., `003-user-auth` or `20260319-143022-user-auth`)
      - Set `SPECIFY_FEATURE_DIRECTORY` to `specs/<directory-name>`
      - If `branch_numbering` was used (and `feature_numbering` was absent), emit a one-line warning: "⚠️ `branch_numbering` in init-options.json is deprecated. Rename to `feature_numbering`."

   **Create the directory and spec file**:
   - Run `.specify/scripts/bash/resolve-template.sh spec-template --json` from the repository root and parse `TEMPLATE_CONTENT` as the active `spec-template`. The shared resolver composes project overrides, preset layers, and extension layers over the core template, including `append`, `prepend`, and `wrap` strategies. If it fails, stop and report the resolution error; do not continue with only one contributing template layer.
   - `mkdir -p SPECIFY_FEATURE_DIRECTORY`
   - Write `TEMPLATE_CONTENT` to `SPECIFY_FEATURE_DIRECTORY/spec.md` as the starting point. Do not copy a template file from disk instead: when a preset composes `spec-template`, no single file holds the full template.
   - Set `SPEC_FILE` to `SPECIFY_FEATURE_DIRECTORY/spec.md`
   - Persist the resolved path to `.specify/feature.json`:
     ```json
     {
       "feature_directory": "<resolved feature dir>"
     }
     ```
     Write the actual resolved directory path value (for example, `specs/003-user-auth`), not the literal string `SPECIFY_FEATURE_DIRECTORY`.
     This allows downstream commands (`/speckit-plan`, `/speckit-tasks`, etc.) to locate the feature directory without relying on git branch name conventions.

   **IMPORTANT**:
   - You must only create one feature per `/speckit-specify` invocation
   - The spec directory name and the git branch name are independent — they may be the same but that is the user's choice
   - The spec directory and file are always created by this command, never by the hook

4. Use `TEMPLATE_CONTENT` to understand required sections.

5. **IF EXISTS**: Load `.specify/memory/constitution.md` for project principles and governance constraints.

6. Follow this execution flow:
    1. Parse user description from arguments
       If empty: ERROR "No feature description provided"
    2. Extract key concepts from description
       Identify: actors, actions, data, constraints
    3. For unclear aspects:
       - Make informed guesses based on context and industry standards
       - Only mark with [NEEDS CLARIFICATION: specific question] if:
         - The choice significantly impacts feature scope or user experience
         - Multiple reasonable interpretations exist with different implications
         - No reasonable default exists
       - **LIMIT: Maximum 3 [NEEDS CLARIFICATION] markers total**
       - Prioritize clarifications by impact: scope > security/privacy > user experience > technical details
    4. Fill User Scenarios & Testing section
       If no clear user flow: ERROR "Cannot determine user scenarios"
    5. Generate Functional Requirements
       Each requirement must be testable
       Use reasonable defaults for unspecified details (document assumptions in Assumptions section)
    6. Define Success Criteria
       Create measurable, technology-agnostic outcomes
       Include both quantitative metrics (time, performance, volume) and qualitative measures (user satisfaction, task completion)
       Each criterion must be verifiable without implementation details
    7. Identify Key Entities (if data involved)
    8. Return: SUCCESS (spec ready for planning)

7. Write the specification to SPEC_FILE using the template structure, replacing placeholders with concrete details derived from the feature description (arguments) while preserving section order and headings.

8. **Specification Quality Validation**: After writing the initial spec, validate it against quality criteria:

   a. **Create Spec Quality Checklist**: Generate a checklist file at `SPECIFY_FEATURE_DIRECTORY/checklists/requirements.md` using the checklist template structure with these validation items:

      ```markdown
      # Specification Quality Checklist: [FEATURE NAME]

      **Purpose**: Validate specification completeness and quality before proceeding to planning
      **Created**: [DATE]
      **Feature**: [Link to spec.md]

      ## Content Quality

      - [ ] No implementation details (languages, frameworks, APIs)
      - [ ] Focused on user value and business needs
      - [ ] Written for non-technical stakeholders
      - [ ] All mandatory sections completed

      ## Requirement Completeness

      - [ ] No [NEEDS CLARIFICATION] markers remain
      - [ ] Requirements are testable and unambiguous
      - [ ] Success criteria are measurable
      - [ ] Success criteria are technology-agnostic (no implementation details)
      - [ ] All acceptance scenarios are defined
      - [ ] Edge cases are identified
      - [ ] Scope is clearly bounded
      - [ ] Dependencies and assumptions identified

      ## Feature Readiness

      - [ ] All functional requirements have clear acceptance criteria
      - [ ] User scenarios cover primary flows
      - [ ] Feature meets measurable outcomes defined in Success Criteria
      - [ ] No implementation details leak into specification

      ## Notes

      - Items marked incomplete require spec updates before `/speckit-clarify` or `/speckit-plan`
      ```

   b. **Run Validation Check**: Review the spec against each checklist item:
      - For each item, determine if it passes or fails
      - Document specific issues found (quote relevant spec sections)

   c. **Handle Validation Results**:

      - **If all items pass**: Mark checklist complete and proceed to the Mandatory Post-Execution Hooks section

      - **If items fail (excluding [NEEDS CLARIFICATION])**:
        1. List the failing items and specific issues
        2. Update the spec to address each issue
        3. Re-run validation until all items pass (max 3 iterations)
        4. If still failing after 3 iterations, document remaining issues in checklist notes and warn user

      - **If [NEEDS CLARIFICATION] markers remain**:
        1. Extract all [NEEDS CLARIFICATION: ...] markers from the spec
        2. **LIMIT CHECK**: If more than 3 markers exist, keep only the 3 most critical (by scope/security/UX impact) and make informed guesses for the rest
        3. For each clarification needed (max 3), present options to user in this format:

           ```markdown
           ## Question [N]: [Topic]

           **Context**: [Quote relevant spec section]

           **What we need to know**: [Specific question from NEEDS CLARIFICATION marker]

           **Suggested Answers**:

           | Option | Answer | Implications |
           |--------|--------|--------------|
           | A      | [First suggested answer] | [What this means for the feature] |
           | B      | [Second suggested answer] | [What this means for the feature] |
           | C      | [Third suggested answer] | [What this means for the feature] |
           | Custom | Provide your own answer | [Explain how to provide custom input] |

           **Your choice**: _[Wait for user response]_
           ```

        4. **CRITICAL - Table Formatting**: Ensure markdown tables are properly formatted:
           - Use consistent spacing with pipes aligned
           - Each cell should have spaces around content: `| Content |` not `|Content|`
           - Header separator must have at least 3 dashes: `|--------|`
           - Test that the table renders correctly in markdown preview
        5. Number questions sequentially (Q1, Q2, Q3 - max 3 total)
        6. Present all questions together before waiting for responses
        7. Wait for user to respond with their choices for all questions (e.g., "Q1: A, Q2: Custom - [details], Q3: B")
        8. Update the spec by replacing each [NEEDS CLARIFICATION] marker with the user's selected or provided answer
        9. Re-run validation after all clarifications are resolved

   d. **Update Checklist**: After each validation iteration, update the checklist file with current pass/fail status

## Mandatory Post-Execution Hooks

**You MUST complete this section before reporting completion to the user.**

Check if `.specify/extensions.yml` exists in the project root.
- If it does not exist, or no hooks are registered under `hooks.after_specify`, skip to the Completion Report.
- If it exists, read it and look for entries under the `hooks.after_specify` key.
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

Report completion to the user with:
- `SPECIFY_FEATURE_DIRECTORY` — the feature directory path
- `SPEC_FILE` — the spec file path
- Checklist results summary
- Readiness for the next phase (`/speckit-clarify` or `/speckit-plan`)

**NOTE:** Branch creation is handled by the `before_specify` hook (git extension). Spec directory and file creation are always handled by this core command.

## Quick Guidelines

- Focus on **WHAT** users need and **WHY**.
- Avoid HOW to implement (no tech stack, APIs, code structure).
- Written for business stakeholders, not developers.
- DO NOT create any checklists that are embedded in the spec. That will be a separate command.

### Section Requirements

- **Mandatory sections**: Must be completed for every feature
- **Optional sections**: Include only when relevant to the feature
- When a section doesn't apply, remove it entirely (don't leave as "N/A")

### For AI Generation

When creating this spec from a user prompt:

1. **Make informed guesses**: Use context, industry standards, and common patterns to fill gaps
2. **Document assumptions**: Record reasonable defaults in the Assumptions section
3. **Limit clarifications**: Maximum 3 [NEEDS CLARIFICATION] markers - use only for critical decisions that:
   - Significantly impact feature scope or user experience
   - Have multiple reasonable interpretations with different implications
   - Lack any reasonable default
4. **Prioritize clarifications**: scope > security/privacy > user experience > technical details
5. **Think like a tester**: Every vague requirement should fail the "testable and unambiguous" checklist item
6. **Common areas needing clarification** (only if no reasonable default exists):
   - Feature scope and boundaries (include/exclude specific use cases)
   - User types and permissions (if multiple conflicting interpretations possible)
   - Security/compliance requirements (when legally/financially significant)

**Examples of reasonable defaults** (don't ask about these):

- Data retention: Industry-standard practices for the domain
- Performance targets: Standard web/mobile app expectations unless specified
- Error handling: User-friendly messages with appropriate fallbacks
- Authentication method: Standard session-based or OAuth2 for web apps
- Integration patterns: Use project-appropriate patterns (REST/GraphQL for web services, function calls for libraries, CLI args for tools, etc.)

### Success Criteria Guidelines

Success criteria must be:

1. **Measurable**: Include specific metrics (time, percentage, count, rate)
2. **Technology-agnostic**: No mention of frameworks, languages, databases, or tools
3. **User-focused**: Describe outcomes from user/business perspective, not system internals
4. **Verifiable**: Can be tested/validated without knowing implementation details

**Good examples**:

- "Users can complete checkout in under 3 minutes"
- "System supports 10,000 concurrent users"
- "95% of searches return results in under 1 second"
- "Task completion rate improves by 40%"

**Bad examples** (implementation-focused):

- "API response time is under 200ms" (too technical, use "Users see results instantly")
- "Database can handle 1000 TPS" (implementation detail, use user-facing metric)
- "React components render efficiently" (framework-specific)
- "Redis cache hit rate above 80%" (technology-specific)

## Done When

- [ ] Specification written to `SPEC_FILE` and validated against quality checklist
- [ ] Extension hooks dispatched or skipped according to the rules in Mandatory Post-Execution Hooks above
- [ ] Completion reported to user with feature directory, spec file path, and checklist results


## Riff step 8: G1 requirements checklist (replaces upstream step 8)

Create `SPECIFY_FEATURE_DIRECTORY/checklists/requirements.md` as defined in rubric section 5: short atomic yes/no checks about
`spec.md`, the file layout given there, nothing else on each item line. The spec holds the reasoning; do not copy gaps, evidence,
Open Decision text or histories into the checklist. The checklist is yours: this skill creates it and `/speckit-clarify` reassesses it. No other session maintains it.

1. Build the items from the baseline plus the conditional items for the areas the Readiness table marks `covered` or `open`.
2. Assess each item by reading the spec content, once. Tick `[x]` only if the current spec satisfies the condition. An Open Decision
   or marker means the gap is known, not resolved: the item stays `[ ]`.
3. You may fix wording defects you introduced yourself (a missing ID reference). You may not invent a decision, default, number or
   platform behavior to close a gap, and you do not loop to make items pass.
4. Count the `[x]` and total checkbox lines in the saved file. Write the summary (n/N, readiness, open blockers, awaiting G1 confirmation) and the same result in the spec's G1 Record.

## Self-review (before you report; part of this skill)

Re-read `spec.md` and the checklist once as a skeptical reviewer would, and fix what you find in your own files:

1. Every FR has an actor, trigger and outcome, and traces to a `PROVIDER` or `APPROVED` source. No FR rests on current behavior or your recommendation.
2. Every AC names an observable oracle and covers an existing FR/NFR. Every FR/NFR has at least one AC, or an Open Decision says why not.
3. No two requirements state the same behavior. No design, solution or file names appear in requirements (public API names the provider requires are allowed).
4. Every unknown that could change behavior, scope, defaults, compatibility, a target or an oracle is an Open Decision. You invented nothing.
5. Every ID you cite exists. The checklist's counts equal its `[x]` lines. The G1 Record, the checklist summary, the Open Decisions and the markers all agree.
6. Plain, direct language; terms explained at first use; no repeated text.
7. **Questions.** You followed rubric section 2: each module promise the feature touches, and each input, result and stored thing, is answered by a requirement or an Open Decision; no claim about existing behavior rests only on a name, a declaration or a comment; no behavior-affecting assumption is parked as UNCONFIRMED; every label is a rubric label.
8. **Checklist.** It has items (an empty checklist cannot support approval), and every item was assessed against the saved spec.

### Completion Report additions

In addition to the upstream report: checklist passing count (n/N) and unchecked CHK IDs; Open Decisions ranked by impact (id and one
line each, no answers invented); contract conflicts and their authority; what you could not check; your self-review result and what you fixed; readiness result.
State that G1 approval is a human decision made in the workflow gate. In a governed session end with: "Type /exit when you are done; the workflow continues by itself."
