---
description: "Create or update the feature specification from a natural language feature description."
strategy: wrap
---

## Riff requirements-engineering rules (project preset `riff-requirements`)

**Precedence.** This section and "Riff step 8" at the end are project rules. Where they conflict with the upstream procedure, **obey
these rules and skip the conflicting upstream instruction.** Everything else upstream stays as written: extension hooks, short-name
generation, feature-directory creation and numbering, `resolve-template.sh`, writing `spec.md`, `.specify/feature.json`, one feature
per invocation, the Mandatory Post-Execution Hooks, the Completion Report. This command ends at G1. It never creates `plan.md` and
never approves G1.

### Read before writing

1. Read `docs/adlc/requirements-readiness.md` in full. It defines the applicability states, the 15 dimensions, evidence labels and
   authority, source rules per phase (section 3), the checklist (section 5) and contract conflicts (section 6).
2. **KB-first.** Use the request, `docs/architecture/INDEX.md` and only the relevant KB entries, `docs/engineering/constraints.md`,
   standards status, approved decisions (`docs/adr/`, `docs/engineering/policy-decisions.md`) and the task's `docs/BACKLOG.md` entry
   (read-only). Do not investigate implementation internals; at most a limited interface/contract lookup the request cannot be
   understood without (rubric section 3). Record the revision (`git rev-parse --short HEAD`; say so if you cannot run it) and what you did not check.
3. The provider's text is the only source of new intent (`PROVIDER`; not `APPROVED`). Current behavior and KB claims are evidence, labelled, never requirements.
4. While reading constraints and decisions, note any that the request may conflict with. Record each in *Contract Conflicts* with its authority (rubric section 6); the question belongs to `/speckit-clarify`.

### Supersession table (upstream rule -> Riff rule)

| Upstream rule | Riff rule |
|---|---|
| Step 6.3 "make informed guesses"; "maximum 3 [NEEDS CLARIFICATION] markers"; extras get a guess | **No cap.** Every consequential gap (behavior, scope, platform, defaults, error behavior, numeric target, compatibility) is an Open Decision `OD-nnn` (OPEN) and, where it sits in requirement text, a `[NEEDS CLARIFICATION: ...]` marker. Guess only trivial wording, listed under Assumptions as UNCONFIRMED. |
| Step 6.5 "reasonable defaults"; "Examples of reasonable defaults" | Not defaults. **Never invent a threshold, default or behavior.** If the provider did not say it, it is an Open Decision. |
| Step 6.4 `ERROR "Cannot determine user scenarios"` | Do not stop. Write only the scenarios the request supports; the rest are Open Decisions. Stop only if the description is empty. |
| Success criteria must be quantitative and technology-agnostic | Measurable only where the provider or an `APPROVED` source gives a target; otherwise `target TBD (OD-nnn)`. Public API names and observable native behavior are allowed when they are the observable contract. Audience: engineers and PMs. Still no solution design. |
| "When a section doesn't apply, remove it entirely" | Mandatory sections and all 15 Readiness rows stay (non-applicable rows are `NOT_APPLICABLE` with a feature-specific reason). Only optional sections may be removed. |
| Step 8: generic embedded checklist, in-line question loop, "re-run until all items pass" | **Replaced by Riff step 8.** No generic checklist, no in-line questions (clarification is `/speckit-clarify`), no editing the spec just to turn an item green. |
| Completion Report "readiness for `/speckit-plan`" | Next step is `/speckit-clarify`, or G1 review when the checklist passes in full. Never suggest planning before G1. |

### While drafting `spec.md`

Follow the template's comments. In addition: keep *observed* and *requested* separate; restate the provider's vague words ("stable",
"performant") as said and pair each with an Open Decision, never a number; every AC names its oracle or carries a marker; assess all
15 dimensions and the list-engine addendum; every technical question that would not change intent or acceptance goes under *Planning notes*,
not Open Decisions; a rule that only adds work (review, migration note, test) is an `Obligation:` planning note, not a Contract Conflict (rubric section 6); state each behavior once; scope each evidence claim to the layer actually read; G1 Record is `NOT READY` unless the checklist passes in full, Approval `PENDING`, no name or date as approver.

{CORE_TEMPLATE}

## Riff step 8: G1 requirements checklist (replaces upstream step 8)

Create `SPECIFY_FEATURE_DIRECTORY/checklists/requirements.md` as defined in rubric section 5: short atomic yes/no checks about
`spec.md`, the file layout given there, nothing else on each item line. The spec holds the reasoning; do not copy gaps, evidence,
Open Decision text or histories into the checklist.

1. Build the items from the baseline plus the conditional items for the dimensions the Readiness table marks `APPLICABLE`.
2. Assess each item by reading the spec content, once. Tick `[x]` only if the current spec satisfies the condition. An Open Decision
   or marker means the gap is known, not resolved: the item stays `[ ]`.
3. You may fix wording defects you introduced yourself (a missing ID reference). You may not invent a decision, default, number or
   platform behavior to close a gap, and you do not loop to make items pass.
4. Write the summary (n/N, readiness, open blockers, awaiting G1 confirmation) and the same result in the spec's G1 Record
   (rubric section 5 readiness rule).

### Completion Report additions

In addition to the upstream report: checklist passing count (n/N) and unchecked CHK IDs; Open Decisions ranked by impact (id and one
line each, no answers invented); contract conflicts and their authority; what you could not check; readiness result; next command
(`/speckit-clarify`). State that G1 is not approved and is a human decision.
